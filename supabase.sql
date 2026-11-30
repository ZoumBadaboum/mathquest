-- MathQuest — base de données sécurisée (v1.14)
-- À coller dans Supabase > SQL Editor > Run.
-- Ce script est IDEMPOTENT : il sert aussi bien pour une installation neuve que pour
-- mettre à niveau une base existante (les joueurs et leur progression sont conservés).
--
-- Principe : plus aucun accès direct à la table « joueurs » depuis le navigateur.
--   * connexion / création de compte / sauvegarde passent par des fonctions (mq_*) qui
--     vérifient le PIN (bcrypt, côté serveur) puis un jeton de session ;
--   * le classement passe par une vue qui n'expose que le strict nécessaire ;
--   * 5 PIN faux de suite sur un pseudo = blocage de 15 minutes pour ce pseudo.

create extension if not exists pgcrypto with schema extensions;

-- ───────────── Tables ─────────────
create table if not exists joueurs(
  pseudo text primary key check (char_length(pseudo) between 1 and 20),
  pin text not null default '',          -- '' = pas de PIN · '$2…' = bcrypt · autre = ancien haché SHA-256 (migré à la 1re connexion)
  xp int not null default 0,
  xp_semaine int not null default 0,
  semaine text not null default '',
  progression jsonb not null default '{}'
);

create table if not exists sessions(
  token_hash text primary key,            -- SHA-256 du jeton (le jeton lui-même n'est jamais stocké)
  pseudo text not null references joueurs(pseudo) on delete cascade on update cascade,
  cree timestamptz not null default now()
);
create index if not exists sessions_pseudo_idx on sessions(pseudo);

create table if not exists tentatives(
  pseudo text primary key,                -- pseudo en minuscules
  n int not null default 0,
  debut timestamptz not null default now()
);

-- ───────────── Verrouillage des tables ─────────────
alter table joueurs    enable row level security;
alter table sessions   enable row level security;
alter table tentatives enable row level security;

-- anciennes politiques ouvertes à tous : supprimées
drop policy if exists "lecture" on joueurs;
drop policy if exists "ajout"   on joueurs;
drop policy if exists "maj"     on joueurs;

revoke all on table joueurs, sessions, tentatives from public, anon, authenticated;

-- ───────────── Fonctions internes (non appelables depuis le navigateur) ─────────────
create or replace function public._mq_session_ok(p_pseudo text, p_token text)
returns boolean language sql stable security definer set search_path = public, extensions as $$
  select p_token is not null and exists(
    select 1 from sessions
    where token_hash = encode(digest(p_token,'sha256'),'hex')
      and pseudo = p_pseudo
      and cree > now() - interval '90 days');
$$;

create or replace function public._mq_new_session(p_pseudo text)
returns text language plpgsql security definer set search_path = public, extensions as $$
declare tok text := encode(gen_random_bytes(24),'hex');
begin
  insert into sessions(token_hash, pseudo) values (encode(digest(tok,'sha256'),'hex'), p_pseudo);
  delete from sessions where pseudo = p_pseudo and cree < now() - interval '90 days';
  return tok;
end $$;

-- ───────────── Fonctions appelées par le jeu ─────────────

-- Création de compte : PIN obligatoire, 4 chiffres.
create or replace function public.mq_register(p_pseudo text, p_pin text, p_semaine text)
returns jsonb language plpgsql security definer set search_path = public, extensions as $$
declare tok text;
begin
  p_pseudo := btrim(coalesce(p_pseudo,''));
  if char_length(p_pseudo) not between 1 and 20 then return jsonb_build_object('ok',false,'err','pseudo'); end if;
  if p_pseudo ~ '[<>&"''\\[:cntrl:]]' then return jsonb_build_object('ok',false,'err','pseudo_car'); end if;
  if p_pin is null or p_pin !~ '^[0-9]{4}$' then return jsonb_build_object('ok',false,'err','pin_format'); end if;
  if exists(select 1 from joueurs where lower(pseudo) = lower(p_pseudo)) then
    return jsonb_build_object('ok',false,'err','pris');
  end if;
  begin
    insert into joueurs(pseudo, pin, semaine)
    values (p_pseudo, crypt(p_pin, gen_salt('bf', 8)), left(coalesce(p_semaine,''), 20));
  exception when unique_violation then
    return jsonb_build_object('ok',false,'err','pris');
  end;
  tok := public._mq_new_session(p_pseudo);
  return jsonb_build_object('ok',true,'token',tok,
    'player', jsonb_build_object('pseudo',p_pseudo,'xp',0,'xp_semaine',0,'semaine',left(coalesce(p_semaine,''),20),'progression','{}'::jsonb));
end $$;

-- Connexion. Ne lève JAMAIS d'erreur sur un mauvais PIN : le compteur d'essais doit être enregistré.
create or replace function public.mq_login(p_pseudo text, p_pin text default null)
returns jsonb language plpgsql security definer set search_path = public, extensions as $$
declare
  r joueurs%rowtype;
  k text; v_n int; v_debut timestamptz; ok boolean := false; tok text;
  maxn constant int := 5;
  fen  constant interval := interval '15 minutes';
begin
  p_pseudo := btrim(coalesce(p_pseudo,''));
  if p_pseudo = '' or char_length(p_pseudo) > 20 then return jsonb_build_object('ok',false,'err','inconnu'); end if;

  select * into r from joueurs where pseudo = p_pseudo;
  if not found then select * into r from joueurs where lower(pseudo) = lower(p_pseudo) order by pseudo limit 1; end if;
  if not found then return jsonb_build_object('ok',false,'err','inconnu'); end if;
  k := lower(r.pseudo);

  -- blocage temporaire après trop d'échecs
  select n, debut into v_n, v_debut from tentatives where pseudo = k;
  if found and v_debut > now() - fen and v_n >= maxn then
    return jsonb_build_object('ok',false,'err','verrou',
      'reste', greatest(1, ceil(extract(epoch from (v_debut + fen - now())) / 60)::int));
  end if;

  if r.pin = '' then
    ok := true;                                         -- compte sans PIN (ancien compte)
  elsif p_pin is null or p_pin = '' then
    ok := false;
  elsif r.pin like '$2%' then
    ok := crypt(p_pin, r.pin) = r.pin;                  -- bcrypt
  else                                                  -- ancien haché SHA-256(pseudo en minuscules + PIN)
    ok := r.pin in (encode(digest(lower(r.pseudo) || p_pin,'sha256'),'hex'),
                    encode(digest(lower(p_pseudo) || p_pin,'sha256'),'hex'));
    if ok then update joueurs set pin = crypt(p_pin, gen_salt('bf', 8)) where pseudo = r.pseudo; end if;
  end if;

  if not ok then
    insert into tentatives(pseudo, n, debut) values (k, 1, now())
    on conflict (pseudo) do update set
      n     = case when tentatives.debut < now() - fen then 1 else tentatives.n + 1 end,
      debut = case when tentatives.debut < now() - fen then now() else tentatives.debut end;
    return jsonb_build_object('ok',false,'err','pin');
  end if;

  delete from tentatives where pseudo = k;
  tok := public._mq_new_session(r.pseudo);
  return jsonb_build_object('ok',true,'token',tok,
    'player', jsonb_build_object('pseudo',r.pseudo,'xp',r.xp,'xp_semaine',r.xp_semaine,'semaine',r.semaine,'progression',r.progression));
end $$;

-- Reconnexion automatique avec le jeton gardé par le navigateur.
create or replace function public.mq_resume(p_pseudo text, p_token text)
returns jsonb language plpgsql security definer set search_path = public, extensions as $$
declare r joueurs%rowtype;
begin
  if not public._mq_session_ok(p_pseudo, p_token) then return jsonb_build_object('ok',false,'err','session'); end if;
  select * into r from joueurs where pseudo = p_pseudo;
  if not found then return jsonb_build_object('ok',false,'err','session'); end if;
  return jsonb_build_object('ok',true,'token',p_token,
    'player', jsonb_build_object('pseudo',r.pseudo,'xp',r.xp,'xp_semaine',r.xp_semaine,'semaine',r.semaine,'progression',r.progression));
end $$;

-- Sauvegarde : ne modifie que le compte du jeton présenté.
create or replace function public.mq_save(p_pseudo text, p_token text, p_xp int, p_xp_semaine int, p_semaine text, p_progression jsonb)
returns jsonb language plpgsql security definer set search_path = public, extensions as $$
begin
  if not public._mq_session_ok(p_pseudo, p_token) then return jsonb_build_object('ok',false,'err','session'); end if;
  if p_progression is null or jsonb_typeof(p_progression) <> 'object' or length(p_progression::text) > 500000 then
    return jsonb_build_object('ok',false,'err','donnees');
  end if;
  update joueurs set
    xp = greatest(coalesce(p_xp,0),0),
    xp_semaine = greatest(coalesce(p_xp_semaine,0),0),
    semaine = left(coalesce(p_semaine,''),20),
    progression = p_progression
  where pseudo = p_pseudo;
  return jsonb_build_object('ok',true);
end $$;

-- Déconnexion : invalide le jeton.
create or replace function public.mq_logout(p_pseudo text, p_token text)
returns void language sql security definer set search_path = public, extensions as $$
  delete from sessions where pseudo = p_pseudo and token_hash = encode(digest(p_token,'sha256'),'hex');
$$;

-- ───────────── Classement (étape 1.4) ─────────────
-- Vue en lecture seule : pseudo, XP, et une « progression » réduite à ce que le tableau affiche
-- (niveau de boîte par carte, notes de DS, avatar, série). Jamais le PIN, les rubis ni les codes promo.
create or replace view public.classement as
select j.pseudo, j.xp,
  coalesce((select jsonb_object_agg(e.k, jsonb_build_object('b', coalesce(e.v->'b','0'::jsonb)))
            from jsonb_each(j.progression) as e(k,v)
            where e.k !~ '^_' and jsonb_typeof(e.v) = 'object'), '{}'::jsonb)
  || jsonb_build_object(
       '_ev', coalesce((select jsonb_agg(jsonb_build_object('s', x->'s'))
                        from jsonb_array_elements(case when jsonb_typeof(j.progression->'_ev') = 'array' then j.progression->'_ev' else '[]'::jsonb end) as x), '[]'::jsonb),
       '_g',  jsonb_build_object('av', coalesce(j.progression #> '{_g,av}', '{}'::jsonb),
                                 's',  jsonb_build_object('st', coalesce(j.progression #> '{_g,s,st}', 'null'::jsonb)))
     ) as progression
from joueurs j;
comment on view public.classement is 'Vue volontairement en security definer : expose le classement public sans ouvrir la table joueurs.';

-- ───────────── Droits ─────────────
revoke all on function public._mq_session_ok(text,text)       from public, anon, authenticated;
revoke all on function public._mq_new_session(text)           from public, anon, authenticated;
revoke all on function public.mq_register(text,text,text)     from public, anon, authenticated;
revoke all on function public.mq_login(text,text)             from public, anon, authenticated;
revoke all on function public.mq_resume(text,text)            from public, anon, authenticated;
revoke all on function public.mq_save(text,text,int,int,text,jsonb) from public, anon, authenticated;
revoke all on function public.mq_logout(text,text)            from public, anon, authenticated;

grant execute on function public.mq_register(text,text,text)     to anon, authenticated;
grant execute on function public.mq_login(text,text)             to anon, authenticated;
grant execute on function public.mq_resume(text,text)            to anon, authenticated;
grant execute on function public.mq_save(text,text,int,int,text,jsonb) to anon, authenticated;
grant execute on function public.mq_logout(text,text)            to anon, authenticated;

revoke all on public.classement from public, anon, authenticated;
grant select on public.classement to anon, authenticated;

-- Supprimer un joueur : Table Editor > joueurs > supprimer la ligne (ses sessions partent avec).
