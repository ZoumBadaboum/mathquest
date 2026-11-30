-- MathQuest — RETOUR ARRIÈRE de la sécurisation (v1.14 -> ancien fonctionnement)
-- À n'utiliser qu'en cas de problème, ET en redéployant l'ancien index.html (celui d'avant la v1.14).
-- ATTENTION : cela rouvre la table à tout le monde (ancien comportement, non sécurisé).
-- Les comptes créés depuis la v1.14, ou dont le PIN a été migré à la connexion, ont un PIN en bcrypt :
-- l'ancien index.html ne sait pas le vérifier (ces joueurs ne pourront pas se connecter avec l'ancienne version).

drop view if exists public.classement;
drop function if exists public.mq_register(text,text,text);
drop function if exists public.mq_login(text,text);
drop function if exists public.mq_resume(text,text);
drop function if exists public.mq_save(text,text,int,int,text,jsonb);
drop function if exists public.mq_logout(text,text);
drop function if exists public._mq_session_ok(text,text);
drop function if exists public._mq_new_session(text);
drop table if exists public.sessions;
drop table if exists public.tentatives;

grant select, insert, update on table public.joueurs to anon, authenticated;
drop policy if exists "lecture" on joueurs;
drop policy if exists "ajout"   on joueurs;
drop policy if exists "maj"     on joueurs;
create policy "lecture" on joueurs for select using (true);
create policy "ajout"   on joueurs for insert with check (true);
create policy "maj"     on joueurs for update using (true) with check (true);
