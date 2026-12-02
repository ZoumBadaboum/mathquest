# MathQuest — mise en route

1. **Supabase** : crée un projet gratuit, ouvre *SQL Editor*, colle `supabase.sql`, Run. (Le script est rejouable sans risque : même commande pour une base neuve ou pour mettre à niveau une base existante, les joueurs sont conservés.)
2. *Project Settings > API* : copie l'URL et la clé **anon public** dans `index.html` (objet `SB`, en haut du script).
3. **GitHub** : crée un dépôt, dépose ces fichiers, *Settings > Pages* > branche `main`, dossier `/ (root)`. Le jeu est en ligne à l'adresse affichée.
   (Sans clés Supabase, le jeu marche en mode local pour tester.)

## Ajouter un chapitre
Dépose un fichier dans `content/` et ajoute son nom dans `content/index.json`.

## Niveaux (v1.15)
Chaque joueur a un niveau, choisi depuis son **profil** (clic sur l'avatar en haut à gauche, case « Mon niveau ») : **1ère** (par défaut, y compris pour tous les comptes existants) ou **ENIB 2A**. Un joueur ne voit que les chapitres de son niveau : les 1ère ne voient pas les cours ENIB et inversement. Pour l'instant, Exo express (Automatismes, QCM Bac) et Exos types bac sont réservés aux 1ère.

Pour rattacher un chapitre à un niveau, ajoute le champ `niv` dans son JSON (sans ce champ = `"p1"`, donc 1ère) :

```json
{"id":"en1","titre":"Titre","court":"Court","niveau":"ENIB 2A","niv":"enib2a","cartes":[ ... ]}
```
Choisis un `id` de chapitre unique (il préfixe les cartes dans la progression). Pour ajouter un autre niveau : l'ajouter dans la constante `NIVS` d'`index.html`.

Le niveau est stocké dans `progression._g.niv` : **aucune modification de la base Supabase** n'est nécessaire. Ce n'est qu'un filtre d'affichage, pas une protection : les fichiers de `content/` sont publics sur GitHub Pages. Le classement n'est pas modifié (il affiche les chapitres du niveau de celui qui le regarde).

```json
{"id":"xx","titre":"Titre","niveau":"1ère Spé","cartes":[
 {"id":"1","d":1,"q":"Question ($LaTeX$)","a":"Bonne réponse","p":["Piège 1","Piège 2","Piège 3"]}]}
```
`d` = difficulté 1 à 5 · `p` = mauvaises réponses plausibles (erreurs classiques). Dans le JSON, écris `\\` pour chaque `\` de LaTeX.

## Sécurité (v1.14)
- **Plus d'accès direct à la table `joueurs`** depuis le navigateur : tout passe par des fonctions SQL (`mq_register`, `mq_login`, `mq_resume`, `mq_save`, `mq_logout`). Les anciennes politiques ouvertes sont supprimées.
- **PIN vérifié côté serveur**, stocké en bcrypt, jamais renvoyé au navigateur. Après connexion, le navigateur garde un **jeton de session** (90 jours, révoqué à la déconnexion), pas le PIN. Modifier un compte exige le jeton de ce compte.
- **Création de compte** : PIN obligatoire de 4 chiffres, saisi deux fois (œil pour l'afficher). Les anciens comptes **sans PIN** continuent de fonctionner sans PIN ; les anciens PIN (SHA-256) sont convertis en bcrypt à la première connexion avec leur PIN (les élèves déjà connectés devront le retaper une fois).
- **Anti-essais en boucle** : 5 PIN faux sur un pseudo = blocage de 15 minutes pour ce pseudo (effet de bord : quelqu'un peut bloquer le compte d'un camarade pendant 15 min).
- **Classement** : lu via la vue `classement`, qui n'expose ni PIN, ni rubis, ni codes promo, ni historiques.
- `supabase_retour_arriere.sql` annule tout (à utiliser avec l'ancien `index.html`).

## Limites
- Un joueur peut encore modifier **son propre** score ou ses rubis (plafonds côté serveur et codes promo/rubis côté serveur : prochaine étape). Un compte sans PIN reste ouvert à qui connaît le pseudo.
- La création de comptes n'est pas limitée en nombre.
- Supabase gratuit met le projet en pause après ~7 jours sans activité (reprise en un clic dans le tableau de bord).

## Codes promo (rubis)
Les codes sont dans `content/codes.json` sous forme de **hachés** (le code lui-même n'est pas lisible) : `{"<hash du code>": nombre_de_rubis}`. Pour en créer un, ouvre le jeu, ouvre la console du navigateur (F12) et tape `await sha('MONCODE')` (en MAJUSCULES) ; copie le résultat dans `codes.json`. Un code ne peut être utilisé qu'une fois par compte. Code existant : KERLAN (50 rubis).

## QCM Bac et Exos types bac (annales)
`content/qcm_bac.json` (QCM) et `content/exos_bac.json` (exercices + corrections) sont **générés** à partir des annales en markdown :

```bash
pip install mistune
python tools/convert_annales.py annales_partie1.md annales_partie2.md
```
Le script lit les balises `2nde`, `Chapitre : …`, `Région : …`, les ✅ des QCM et les blocs `> **Correction.**` des exercices. Relance-le quand tu changes les annales, puis pousse les deux JSON.
Réglages dans `index.html` : `N2CH` = chapitres rangés sous « Niveau 2nde » dans le QCM Bac ; `ALIAS` = chapitres fusionnés (ex. « Probabilités » → « Probabilités conditionnelles »).

## Figures (graphiques des annales)
Les annales décrivent leurs figures en texte (`[Description du graphique] : …`). Le site les **dessine** en SVG à la place de la description : `content/figures.json` (clé = id de la question/de l'exo, valeur = liste des figures dans l'ordre d'apparition) + le moteur « Figures » de `index.html`. Sans figure connue pour un énoncé, la description texte reste affichée ; elle sert aussi de `aria-label` (lecteurs d'écran).

`content/figures.json` est **généré** par `python tools/make_figures.py` (le format d'une figure est documenté en tête du script : fenêtre `ax`, graduations `s`, quadrillage `g`, repère orthonormé `o`, éléments `C` courbe lissée, `L` droite, `P` polyligne, `O` cercle, `A` arc/secteur, `M` point, `T` texte). Il n'est pas écrasé quand tu relances `convert_annales.py`. Pour une nouvelle annale : relance `convert_annales.py`, puis ajoute dans `make_figures.py` une entrée `F['<id>'] = [dict(…)]` par figure.

## Exo express : Automatismes + QCM Bac
La section « Exo express » de l'accueil regroupe deux cartes : **Automatismes** (recueil de Première, séries de 10 QCM par thème) et **QCM Bac** (annales). Les deux utilisent le même moteur de série (XP, combo, série ×) mais ont des **historiques séparés** (`_x.ah` pour les automatismes, `_x.qh` pour le bac) ; les thèmes cochés sont mémorisés (`_x.ap`).

`content/automatismes.json` est **généré** par `python tools/convert_automatismes.py automatismes.md` à partir du recueil (markdown). Le `.md` ne contient pas les réponses : elles sont dans `tools/automatismes_cles.json` (id `<thème>.<n°>` → **position** de la bonne proposition, `a` = la 1re ; si un code de thème revient dans plusieurs semaines, l'id porte la semaine : `P2-S3.2`). La section `options` corrige ou retire une proposition fautive de la source (ex. `"E1.5": {"d": "$1,07$"}`, `"C4.1": {"e": null}`). Une question sans réponse dans la clé, tronquée, sans propositions ou avec des propositions en double est ignorée et signalée (⚠) — notamment toutes celles qui dépendent d'une figure absente du fichier (F1, S1, S3, F4, S4…). Un thème sans question s'affiche « bientôt ». Pour ajouter des questions : complète le `.md`, ajoute leurs réponses dans la clé, relance le script. Les réponses de la clé actuelle ont été recalculées indépendamment (fractions exactes, énumérations) avant publication.

**Questions à figure (automatismes).** Leurs graphiques et tableaux sont décrits dans `tools/make_figures_auto.py` (même moteur SVG que les annales ; format en tête de `make_figures.py`) → `python tools/make_figures_auto.py` écrit `tools/automatismes_figures.json`, que `convert_automatismes.py` recopie dans `automatismes.json` (champs `f` et `fa`). Une entrée `{tb:[[…]]}` est un tableau HTML. La section `enonces` de la clé remplace l'énoncé du `.md` quand l'énoncé complet vient d'un autre fichier. Une clé à plusieurs lettres (`"ac"`) fait une question à plusieurs bonnes réponses : l'élève doit toutes les cocher avant de valider. Règle suivie : d'après les données de la figure, **une seule** proposition doit être vraie ; sinon on retouche la formulation d'une proposition fausse (section `options` de la clé : S1.1, S3.3, F4.1, F4.3, S4.1) ou, si deux affirmations sont réellement justes, on déclare 2 bonnes réponses (clé à 2 lettres : P2-S2.3, S3.2, S4.5 ; l'appli prévient l'élève). Les 101 questions du recueil sont publiées.

## Corrections rédigées (exos types bac)
Les corrections des 33 exos sont rédigées « copie de bac » dans `tools/corrections_redigees.json` (identifiant d'exo → liste de textes markdown, dans l'ordre des boutons « Voir la correction »). Après toute régénération de `content/exos_bac.json` (script `convert_annales.py`), relance `python tools/apply_corrections.py` (pip install mistune) pour les réappliquer.

## Figures dans les flash cards (v1.16)
Une carte peut avoir deux champs optionnels : `f` (figures affichées **avec la question**, quand elles sont nécessaires pour répondre) et `fr` (figures **révélées après la réponse**, et au verso en mode Consulter). Chaque entrée est soit une figure complète (même format que les figures des annales : `ax`, `d`, …, ou `{"svg": "<svg…>"}` pour du SVG pré-dessiné), soit un **nom** qui renvoie à `figs[nom]` dans le fichier du chapitre, ce qui permet de partager une figure entre plusieurs cartes. Un champ `fa` donne le texte alternatif. Les éléments `P`, `A` et `O` acceptent `"dash":1` pour le trait pointillé.

Évite `<`, `>` et `$` dans les étiquettes des figures (le texte est nettoyé et KaTeX s'exécute sur la page).
