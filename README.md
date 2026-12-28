<p align="center"><img src="assets/banniere.png" alt="Jarvis, l'assistant vocal du Mac en français" width="100%"></p>

# Jarvis

<p align="center"><b>Français</b> · <a href="README.en.md">English</a> · <a href="README.zh.md">中文</a> · <a href="README.ka.md">ქართული</a></p>

<p align="center">
  <a href="https://github.com/LdwS123/jarvis/actions/workflows/tests.yml"><img alt="Tests" src="https://github.com/LdwS123/jarvis/actions/workflows/tests.yml/badge.svg"></a>
  <a href="LICENSE"><img alt="Licence MIT" src="https://img.shields.io/badge/licence-MIT-green"></a>
  <img alt="macOS Apple Silicon" src="https://img.shields.io/badge/macOS-Apple%20Silicon-000?logo=apple&logoColor=white">
  <img alt="Python 3.12" src="https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white">
  <img alt="Propulsé par Claude" src="https://img.shields.io/badge/propuls%C3%A9%20par-Claude-D97757">
  <img alt="Langues : français, English, 中文, ქართული et 21 autres" src="https://img.shields.io/badge/langues-fr%20%C2%B7%20en%20%C2%B7%20%E4%B8%AD%E6%96%87%20%C2%B7%20%E1%83%A5%E1%83%90%E1%83%A0%20%C2%B7%20%2B21-2C7FC9">
  <img alt="Voix locale" src="https://img.shields.io/badge/voix-locale%20%C2%B7%20sans%20cloud-6FE0FF">
  <a href="https://github.com/LdwS123/jarvis/stargazers"><img alt="Étoiles GitHub" src="https://img.shields.io/github/stars/LdwS123/jarvis?style=social"></a>
</p>

<h3 align="center">Un assistant vocal qui agit vraiment sur ton Mac.<br>Tu lui parles, il le fait.</h3>

<p align="center">
  <a href="#installer-depuis-github"><b>Installer</b></a> ·
  <a href="#essaie-de-lui-dire">Exemples</a> ·
  <a href="#pourquoi-steve">Pourquoi Steve</a> ·
  <a href="#son-tableau-de-bord">Tableau de bord</a> ·
  <a href="#ce-quil-sait-faire-en-plus">Tout ce qu'il sait faire</a> ·
  <a href="#vie-privée">Vie privée</a> ·
  <a href="#questions-fréquentes">FAQ</a>
</p>

<p align="center"><img src="assets/tableau.png" alt="Le tableau de bord de Steve : l'anneau vivant au centre avec l'heure et le bouton STOP, le Mac et ses agents à gauche, ses systèmes et la conversation à droite, ses temps de réponse et son usage de Claude en bas" width="100%"></p>
<p align="center"><sub>Son tableau de bord, pendant qu'il parle. Les données de la capture sont inventées.</sub></p>

Le projet s'appelle Jarvis ; l'assistant, lui, s'appelle **Steve** (c'est le mot qui le réveille).
Le code vit dans le paquet Python `jervis`.

## Essaie de lui dire

> **« Steve, qu'est-ce que j'ai cet après-midi ? »** : il lit ton agenda et te répond à voix haute.
>
> **« Résume mes nouveaux mails »** : trois lignes, l'important en premier.
>
> **« Mets Cursor à gauche et Chrome à droite »** : c'est fait avant la fin de sa phrase.
>
> **« Compare trois hébergeurs pour mon projet, et trouve-moi un train pour Lyon vendredi »** : deux agents de fond
> partent en parallèle, tu continues à lui parler, il te prévient quand c'est prêt.
>
> **« Copie la caption du reel 7 »** : elle est dans ton presse-papiers, prête à coller sur ton iPhone.
>
> **« Lance les tests de mon projet »** : « 214 tests, tous verts. »
>
> **« Éteins le Mac »** : il te demande d'abord, attend 10 secondes, et « annule » l'arrête.
>
> **« Stop. »** : il se tait et lâche ce qu'il faisait (ou le gros bouton rouge, au centre de l'écran).

<table>
  <tr>
    <td width="68%"><img src="assets/chat.png" alt="Le chat en grand : l'historique de vos échanges par jour, d'où venait chaque message (voix ou chat), des idées de demandes et le bouton STOP" width="100%"></td>
    <td width="32%"><img src="assets/mobile.png" alt="Le tableau de bord sur un écran étroit : l'anneau, le bouton STOP et les raccourcis en premier" width="100%"></td>
  </tr>
  <tr>
    <td align="center"><sub>Écris-lui au lieu de parler : tout l'historique, par jour, et le STOP toujours là.</sub></td>
    <td align="center"><sub>La même page sur un écran étroit.</sub></td>
  </tr>
</table>

## Pourquoi Steve

| | Un assistant vocal classique | Steve |
|---|---|---|
| Agir dans **n'importe quelle app** du Mac (cliquer, taper, lire l'écran) | quelques gestes prévus | ✅ |
| Faire **plusieurs grosses tâches à la fois**, en arrière-plan, pendant que tu lui parles | ❌ | ✅ jusqu'à 12 agents, les suivants attendent leur place |
| Mails, agenda, Drive, navigateur, GitHub, ton code | en partie | ✅ |
| **Apprendre de tes corrections** et s'en souvenir | ❌ | ✅ son carnet 📌 |
| **Se taire pendant tes appels** (Zoom, Meet, FaceTime…) | ❌ | ✅ |
| **Retenir les vidéos** que tu regardes, et retrouver le moment exact des semaines après | ❌ | ✅ voir « Il retient tes vidéos » |
| Mot d'éveil, transcription et voix **sur ton Mac** | variable | ✅ sauf pendant le direct avec Gemini, quand tu le demandes |
| Te montrer **ce qu'il fait, en direct**, avec un bouton STOP | ❌ | ✅ |
| Ouvert, modifiable, à ton nom (« Max » au lieu de « Steve ») | ❌ | ✅ licence MIT |

Et il reste sous contrôle : un gardien filtre chacun de ses gestes (pas de `sudo`, pas de `rm -rf`, jamais de
paiement ni de mot de passe), il te demande avant ce qui ne se rattrape pas, et tout ce qu'il fait s'affiche.

### Steve face aux autres

Regardé le 25 décembre 2026. Les étoiles viennent de GitHub, le reste de leurs README : rien n'a été installé ni mesuré ici.
Les idées reprises sont réécrites pour Steve, sans copier leur code.

| Projet | Son point fort | Ce que Steve en tire |
|---|---|---|
| [Freefall](https://github.com/walidboulanouar/freefall) (MIT, 43 000 ★) | agit pendant que tu parles encore, et vérifie qu'un geste a changé quelque chose | fait pour la vérification : au 3ᵉ appel identique au résultat identique, Steve (ou son agent) le lit et change de méthode |
| [hermes-agent](https://github.com/NousResearch/hermes-agent) (276 000 ★) | l'agent libre le plus suivi | la référence générale ; Steve vise un seul Mac, à la voix, en français |
| [Hindsight](https://github.com/hindsightai/hindsight) (MIT, 76 000 ★) | des croyances avec leurs preuves | fait, en plus simple : une leçon revue un autre jour prend du poids, une leçon remplacée est rangée avec sa date (« Il apprend de son travail ») |
| [claude-video](https://github.com/bradautomates/claude-video) (MIT, 24 000 ★), [talkthrough-mcp](https://github.com/korovin-aa97/talkthrough-mcp) (MIT, 37 ★) | transforment une vidéo en texte et en images | fait : « Il retient tes vidéos », en gardant le résultat ; les images sont prises quand la personne montre l'écran |
| [OpenAdapt](https://github.com/OpenAdaptAI/OpenAdapt) (MIT, 2 000 ★) | rejoue une tâche et vérifie le résultat | en partie : chaque recette dit comment vérifier et garde ses résultats (« Il garde ses recettes »). Steve suit la recette, il ne rejoue pas tes clics |
| [screenpipe](https://github.com/screenpipe/screenpipe) (licence commerciale, 23 000 ★) | enregistre l'écran en continu | non : Steve ne filme que quand tu le demandes |

La voix, les clics ou le direct, tout le monde peut les refaire, et ce code est libre. Ce qui ne se copie pas, c'est ce
que Steve accumule avec toi : ce que tu as **vu**, à quel projet ça a servi, ce que tu as décidé, ce qui a été fait et ce
que tu as corrigé. C'est là que vont les efforts.

**En un coup d'œil :** assistant vocal français toujours à l'écoute (mot d'éveil, transcription et voix locales sur puce Apple), qui agit sur le Mac, le navigateur, le mail et l'agenda, lance plusieurs agents de fond en parallèle et les montre sur un tableau de bord. Mots-clés : assistant vocal, voice assistant, wake word, agent IA, multi-agents, Claude Agent SDK, MLX, macOS, français.

| | Ce qu'il fait | Où ça se passe |
|---|---|---|
| 🎙️ | T'écoute (« Steve… »), te comprend, te répond à voix haute ; casque ou AirPods branchés, il suit | sur le Mac (mot d'éveil, Parakeet/Whisper, voix locale) |
| 📞 | **Se tait tout seul pendant tes appels** (Zoom, Meet, Teams, FaceTime…) et reprend après | sur le Mac (CoreAudio) |
| 📝 | **Compte rendu de réunion** : transcrit chaque passage dans sa langue, puis résumé et actions à faire dans Notes | transcription sur le Mac, résumé par Claude |
| 🪟 | Fenêtres, **modes** (« mode travail »), musique, texte sélectionné, **dossiers rangés** (et annulables), **santé du Mac** | sur le Mac |
| 🔎 | « Retrouve le PDF du devis de mars » : **cherche dans le contenu** de tes fichiers | Spotlight, sur le Mac |
| 📱 | Un **message vocal** envoyé de l'iPhone (iMessage ou WhatsApp) devient une tâche sur le Mac, et il te **répond par un vocal** | transcrit et dit sur le Mac |
| 📌 | **Il apprend de toi** : quand tu le corriges, il retient la règle pour toujours, et il repère seul tes habitudes | son carnet, `lecons.md`, et `habitudes.md` |
| 🤖 | Mails, agenda, navigateur, apps du Mac, agents de fond en parallèle, tableau de bord | Claude (ton abonnement) |

```mermaid
flowchart LR
    Micro[🎙️ Micro / AirPods] --> Oreilles[Mot d'éveil + anti-écho<br/>transcription locale]
    iPhone[📱 iMessage · WhatsApp<br/>texte ou vocal] --> Oreilles
    Appel[📞 Zoom · Meet · FaceTime] -. il se tait .-> Oreilles
    Oreilles --> Cerveau[Claude Agent SDK<br/>+ ses consignes, sa mémoire, son carnet 📌]
    Cerveau --> Outils[Outils du Mac<br/>fenêtres · modes · fichiers · Notes · Messages]
    Cerveau --> Fond[Agents de fond<br/>jusqu'à 8 en parallèle]
    Cerveau --> Voix[🔊 Voix locale]
    Reunion[📝 Compte rendu<br/>Whisper, 99 langues] --> Cerveau
```

## Installer depuis GitHub

Il faut un Mac à puce Apple, Python 3.12 et **ton** abonnement Claude (Pro ou Max), par Claude Code. Pas de clé API :
chacun qui clone le dépôt branche son propre compte, et son assistant à lui.

    git clone https://github.com/LdwS123/jarvis.git ~/Jervis && cd ~/Jervis
    python3.12 -m venv .venv && .venv/bin/pip install -r requirements.txt
    ./installer.command

Au premier lancement, `installer.command` ouvre la **page d'installation** dans ton navigateur, et attend :

1. **Connecte ton compte Claude** : le bouton ouvre le Terminal sur `claude auth login` (et installe d'abord
   Claude Code s'il n'est pas là, avec l'installeur officiel). Tu te connectes chez Claude ; la page voit seulement
   que c'est fait (elle revérifie toute seule toutes les 3 s), jamais ton mot de passe ni ton adresse.
2. **Choisis ses réglages** : son nom (Max au lieu de Steve), tes langues, sa voix, son modèle, sa vitesse. Rien
   n'est obligatoire : sans réglage, il s'appelle Steve et parle français.
3. **Terminer et lancer** : le bouton ne s'allume qu'une fois ton compte connecté ; la page se ferme et
   l'installation continue (l'app dans la barre des menus).

Fermer la page avant (ctrl-C) arrête l'installation, sans rien casser : relance `./installer.command`. Une fois le
compte connecté et `reglages.json` écrit, la page ne revient plus ; `./installer.command --sans-page` la saute.
Les réglages se changent ensuite par la page Réglages (voir [La page Réglages](#la-page-réglages)).

Ses modèles (voix, oreilles) se téléchargent tout seuls au premier lancement, dans `modeles/`.
Ta mémoire, vos conversations, son journal et ton empreinte vocale restent sur ton Mac : ils ne sont jamais dans le dépôt.

## Ce qu'il fait

Ton assistant vocal sur le Mac. Il réagit à son nom, « Steve », comprend le français et te répond à voix haute.
Il lit ton agenda Google et tes mails Gmail, ouvre tes apps, se souvient de toi et voit ton écran.
Il envoie des iMessages et des vocaux WhatsApp avec sa voix, crée des rappels et des notes, et pilote la maison via Raccourcis.
Pour ton code, il connaît tes projets git : il lance leurs tests et te dit le résultat, fait ton standup, suit tes PR
et ta CI GitHub, libère un port, lance ton serveur de dev et ouvre un projet dans Cursor.
Il lit ton Google Drive, agit dans des milliers d'apps via Zapier, et clique ou tape dans n'importe quelle app du Mac.
Il fait les grosses tâches en arrière-plan pendant que tu continues à lui parler, te fait un point le matin,
le bilan de ta journée à 22 h (en vocal sur ton iPhone si tu n'es pas devant le Mac), te prévient à l'heure dite, et se souvient de vos conversations (et, avec screenpipe, de ce qui est passé sur ton écran).
Il travaille comme un bras droit : il fait sa ronde de lui-même (mails, agenda, rappels) et ne te dérange que si
ça vaut le coup, il tient un carnet de ce qu'il apprend en travaillant pour toi, relie ce qu'il sait de toi dans un graphe daté, et tu peux aussi lui écrire au lieu
de lui parler, depuis son tableau de bord.
Il tourne sur ton abonnement Claude, sans clé API.

## Installer dans la barre des menus (recommandé)

Double-clique `installer.command` (ou lance `./installer.command` dans le Terminal).

- Une icône apparaît en haut à droite : ⏳ démarrage, 🎙 veille, 👂 il t'écoute, 💭 il réfléchit, 🗣 il parle, ⏸ micro en pause, ⚠️ problème (voir le journal).
- Il redémarre tout seul à chaque ouverture de session.
- Le menu de l'icône permet de mettre le micro en pause (il ne te dérange plus : ses annonces attendent),
  d'ouvrir sa mémoire, vos conversations, ton briefing du matin, ton bilan du soir, le journal technique (`jervis.log`), et de quitter.
- Après une mise à jour du code, relance `installer.command`.
- Pour qu'il ne démarre plus tout seul : `./installer.command --retirer`.
- Il fabrique aussi **Steve.app** (du nom que tu lui as donné), rangée dans `/Applications` : son tableau de bord
  dans sa propre fenêtre, comme une vraie app (voir [Son tableau de bord](#son-tableau-de-bord)).
- S'il démarre sans compte Claude connecté (déconnecté entre-temps, autre session du Mac), il ne démarre plus à
  moitié (il t'entendait sans pouvoir répondre) : l'icône passe à 🔑, il te le dit, ouvre la page Réglages sur
  *Se connecter*, et démarre tout seul dès que c'est fait.

## Ou le lancer dans le Terminal

    cd ~/Jervis && .venv/bin/python -m jervis          # mode vocal
    cd ~/Jervis && .venv/bin/python -m jervis --texte  # au clavier, pour tester

Tu peux aussi double-cliquer `lancer.command`. Ne lance pas les deux modes en même temps : ils se disputeraient le micro.

## Les autorisations macOS

macOS les demande la première fois qu'il en a besoin. Clique « Autoriser » ou « OK ».
Elles se gèrent ensuite dans Réglages Système → Confidentialité et sécurité :

| Autorisation | Pour quoi |
|---|---|
| Micro | l'entendre |
| Accès complet au disque → Jervis | « efface ci, range ça » partout sur le Mac : Bureau, Documents, Téléchargements, Mail, Messages… Sans elle, macOS répond « Operation not permitted » |
| Accessibilité → Jervis | cliquer et taper dans tes apps (Peekaboo), appuyer sur Entrée dans Cursor |
| Enregistrement de l'écran → Jervis | « regarde mon écran » (sans elle, il ne voit que le fond d'écran) |
| Surveillance de l'entrée → Jervis | la touche fn (🌐) qui le réveille sans dire son nom (il ne lit que fn, pas ce que tu tapes) |
| Automatisation → Jervis → Finder, Messages, Contacts, Notes, Rappels… | piloter ces apps (vider la corbeille, iMessage, notes, rappels) |
| Contacts | retrouver « Léa » quand tu dis « envoie un message à Léa » |

L'accès complet au disque et l'Accessibilité, macOS ne les propose jamais tout seul : c'est toi qui allumes
l'interrupteur « Jervis ». Le plus simple, pour tout donner d'un coup :

    zsh ~/Jervis/outils/autorisations.command

(ou menu Steve → « Autorisations… »). Il ouvre chaque volet des Réglages l'un après l'autre, tu allumes « Jervis »,
tu appuies sur Entrée pour le suivant, et il propose de relancer Steve à la fin (macOS ne tient compte d'une
nouvelle autorisation qu'au lancement suivant). Si « Jervis » n'est pas dans une liste : bouton « + », puis choisis
`~/Jervis/Jervis.app` (le script te la montre dans le Finder : tu peux aussi la glisser dans la liste).

Si macOS refuse une app (erreur -1743 : « Contacts », Messages, Notes ou Rappels n'ont pas l'autorisation
Automatisation), Steve ne répond pas « erreur » : il te dit laquelle, ouvre le bon volet des Réglages et te
guide (« allume Jervis dans Automatisation, puis redis-moi la même chose »). Pour Contacts, il fait d'abord sans :
un numéro ou un mail se lit dans tes carnets sur le disque (celui du Mac et les contacts du téléphone que WhatsApp
garde), donc « envoie un WhatsApp à Léa » ou « quel est le numéro de Léa » marchent même sans l'autorisation.

Au démarrage, une ligne `🔐 Autorisations de macOS à me donner : …` dans le journal dit ce qui manque encore. Tu peux
aussi lui demander « Steve, vérifie tes autorisations » : il te dit lesquelles manquent et ouvre le bon volet. Il ne
peut pas les allumer à ta place, et c'est voulu.

## Parler à Steve

Son nom se change avec `JERVIS_PRENOM` (voir les réglages) ; `JERVIS_PRENOM=Jarvis` remet l'ancien, avec « Hey Jarvis ».

- Dis son nom dans ta phrase, d'une traite : « Steve, ouvre Cursor », « Salut Steve, j'ai rendez-vous avec qui demain ? ».
  Le nom peut être au début ou à la fin.
- Tu peux aussi dire juste « Salut Steve » ou « Hey Steve », attendre le bip, puis parler.
- **Ou la touche fn (🌐), sans rien dire** : tape fn puis parle (le bip, et il attend ta demande), ou garde-la
  enfoncée pendant ta phrase (ta phrase est la demande, telle quelle). fn avec une autre touche (fn+F1, fn+flèche)
  reste ton raccourci et ne le réveille pas. Pendant un appel, fn tenue du début à la fin de ta phrase vaut ta
  voix (ce que tu dis est de toi, pas d'un participant) ; un fn tapé au vol ne suffit pas. Une fois : Réglages Système → Clavier → « Appuyer sur 🌐 » → **Ne rien faire**
  (sinon macOS ouvre aussi la dictée ou les émojis), et l'autorisation **Surveillance de l'entrée** pour Jervis.
  `JERVIS_TOUCHE_FN=non` l'éteint. Seuls « fn descend / fn remonte / une autre touche » sont lus, rien de ce que
  tu tapes.
- Il comprend qu'on parle *d'un autre* Steve quand un nom de famille suit (« Steve Jobs a fondé Apple ») et ne réagit pas.
  Mais « Steve » reste un prénom courant : si un ami s'appelle Steve, il risque de répondre à sa place.
- **Il parle pendant qu'il réfléchit** : il dit sa première phrase dès qu'elle est écrite, sans attendre la fin de
  sa réponse (souvent moins d'une seconde). Avec `JERVIS_PATIENCE=oui` (coupé d'origine), s'il réfléchit
  longtemps, il lâche un petit « Voyons… » pour que tu saches qu'il t'a entendu.
- **Un oui, c'est un oui** : quand il te pose une question, « oui vas-y », « pas de souci » ou « pourquoi pas »
  sont des oui ; « je veux pas » ou « oui mais n'envoie rien » n'en sont jamais.
- **Il ne meurt pas sur une erreur** : si un échange plante, il te dit « J'ai eu un souci, redis-moi ça. » et
  continue d'écouter (le détail est dans `jervis.log`). Un son arrêté repart tout seul.
- **Son nom, une seule fois par conversation.** Après sa réponse, il y a un bip : tu as 30 secondes pour
  commencer ta phrase suivante sans redire son nom (45 s'il t'a posé une question), et le compteur repart à
  chaque échange. Une toux, un bruit ou un mot incompris ne coupent rien : il continue d'écouter.
  Quand tu ne dis plus rien, un petit « pop » doux : il est reparti en veille, il faudra redire « Steve ».
- **« Steve, on discute »** (ou « mode discussion », « reste à l'écoute ») : il reste avec toi même si tu fais de
  longues pauses (jusqu'à 10 minutes de silence), le temps de vraiment papoter. « Merci » ou « c'est bon » pour finir.
- « Merci », « merci Steve », « c'est bon », « ça ira » ou « rien d'autre » le remet en veille.
- **« Arrête-toi », « mets-toi en veille », « va dormir »** : il dit « Je me mets en veille. » et y repasse tout de
  suite (il faudra redire « Steve »). Seulement quand toute la phrase ne dit que ça : « arrête de parler de ça »
  reste une demande pour lui.
- **« Coupe ton micro », « ne m'écoute plus »** : le micro en pause, comme le bouton de la barre des menus. Il ne
  t'entend plus du tout, même son nom : rallume-le dans la barre des menus, le tableau de bord ou ton téléphone.
- **« Parle plus vite », « ralentis », « parle normalement »** : sa voix change tout de suite (12 points par
  demande, entre −30 % et +60 %), sans passer par Claude, et reste ainsi aux prochains lancements. Aussi dans la
  page Réglages (*Sa vitesse de parole* : lente, normale, rapide, très rapide).
- **« Rappelle-moi d'appeler Marc demain à 9 h »** : un rappel dans l'app Rappels, synchronisé avec ton iPhone.
- **Il parle comme quelqu'un, pas comme un service client** : réponses courtes en français parlé, pas de
  « Bien sûr ! » ni de « N'hésite pas si… », une commande simple est confirmée en trois mots (« C'est lancé. »).
  Pour bavarder, il réagit, donne son avis et te relance, sans aller chercher d'outil. Ses consignes le lui
  demandent, et un filet (`jervis/naturel.py`) enlève ces formules s'il les dit quand même.
- **Tant que tu parles, il t'écoute** : il ne répond pas par-dessus toi, et ne te coupe pas en plein milieu.
  - Phrase qui finit en l'air (« Steve, est-ce que tu peux… » puis tu réfléchis) : il attend la suite en silence
    (5 secondes), sans dire « Oui ? », et répond à la phrase entière.
  - Phrase sans point final (ta voix n'est pas retombée) : il attend encore 1,5 seconde avant de la croire finie.
  - Tu réfléchis à voix haute (« Steve, envoie un mail à Paul, euh… », « … et du coup ») : il attend la suite
    4 secondes. Une toux ou un « euh » tout seul pendant ce temps ne compte pas comme la suite.
  - **Les morceaux sont recollés proprement** : la transcription réentend souvent la fin d'un morceau au début
    du suivant (« ouvre le fichier » + « fichier budget » → « ouvre le fichier budget »), et quand tu te reprends
    (« envoie un mail à Paul, euh » + « envoie un mail à Pierre pour… »), c'est ta correction qui reste. Dans le
    doute, il garde les deux morceaux : rien de ce que tu as dit n'est perdu.
  - Tu reprends la parole alors qu'il commençait à réfléchir : il lâche ce qu'il préparait et repart avec ta phrase
    complète, bout à bout (jusqu'à 3 fois de suite, dans les 8 secondes).
  - Sa réponse est prête mais tu parles encore : il la retient jusqu'à ce que tu te taises (6 secondes au plus,
    pour qu'une télé allumée ne le rende pas muet).
  - Ce qui aide le plus : qu'il connaisse ta voix (voir « Apprendre ta voix » plus bas). Sans ça, la télé ou
    quelqu'un d'autre peut finir ta phrase à ta place.
- **Lui couper la parole** : pendant qu'il parle, dis « Steve », « stop », « tais-toi » ou « attends »
  (« stoppe », « arrête-toi », « chut », « ça suffit » marchent aussi).
  Si tu enchaînes avec une demande (« Steve, plutôt la météo »), il y répond tout de suite.
  - Un « stop » net passe même quand ta voix est mal reconnue : quand vous parlez en même temps, sa voix mêlée
    à la tienne fait baisser ton score, et avant il t'ignorait (« une voix qui n'est pas la tienne »).
    Le reste (une phrase d'une autre voix) est toujours ignoré.
  - Un « stop » qu'il a dit lui-même trois phrases plus tôt (« j'arrête… ») ne fait plus ignorer le tien :
    seul ce qu'il vient de dire (1,5 s) compte comme écho.
  - **Dans le chat du tableau de bord**, un message qui commence par « stop » (« stop », « arrête tout et
    relance ») le fait taire tout de suite, qu'il parle ou qu'il écrive : il n'attend plus la fin de sa réponse.
    « stop » seul s'arrête là ; avec une suite, la suite lui est envoyée.
  Tu peux aussi simplement parler par-dessus lui (« en fait mets plutôt du jazz ») : à partir de 3 mots, il se tait
  et répond à ta nouvelle phrase, sans s'excuser. Un « ouais » ou « hmm » ne le coupe pas.
  - **Il s'arrête net pour t'écouter** : dès une demi-seconde de ta voix par-dessus la sienne (`JERVIS_COUPURE_S`),
    sa voix se tait (un fondu de quelques millisecondes, sans clic), comme quelqu'un qui t'entend, au lieu de
    seulement baisser en attendant que ta phrase soit transcrite. Ta phrase est alors entendue sans sa voix
    mêlée : il la reconnaît mieux, et 2 mots suffisent pour le couper (`JERVIS_MOTS_POUR_COUPER_ARRETE`).
    Si ce n'était pas pour lui (la télé, son propre écho), sa voix repart du mot exact où elle s'était arrêtée.
  - **Il reprend là où il en était** : coupé en pleine phrase, dis « continue », « vas-y, continue », « tu
    disais ? » ou « finis ta phrase » : il redit la phrase coupée en entier, puis finit sa réponse, sans répéter
    ce que tu as déjà entendu ni dire « comme je disais ». Ça marche pendant 10 minutes
    (`JERVIS_REPRISE_MIN`, `0` pour couper). Un « vas-y » seul reste un oui à sa question.
  - **S'il est en plein travail** (navigateur, mails, fichiers…), parler par-dessus lui ne jette plus tout :
    il se tait et Claude lit ta phrase à la fin de l'outil en cours. Une correction (« non, sur DEV plutôt »)
    change son cap tout de suite ; un commentaire (« pas de souci, je vais reset ») le laisse continuer. Avant,
    il lâchait la tâche et répondait « OK, j'arrête ». Pour vraiment l'arrêter : « stop » ou son nom.
    Si plus aucun outil ne vient après ta phrase, elle devient ta demande suivante (il sait que tu n'as pas
    entendu la fin de sa réponse).
  - **Il t'écoute aussi quand il travaille en silence** : « Steve, trie mes mails », il dit « je trie » puis se
    tait pendant des minutes ; avant, ce que tu disais pendant ce temps (« et efface aussi les promos ») était
    « noté pour juste après » et n'arrivait qu'à la fin de tout le travail. Maintenant, dès 3 mots qui te
    ressemblent (`JERVIS_MOTS_POUR_COUPER`), ta phrase lui est glissée tout de suite : Claude la lit après l'outil
    en cours et change de cap si c'est une correction. S'il ne travaille pas (il réfléchit, il va répondre), il
    s'arrête et répond à ta nouvelle phrase. Un « ouais », un bout de phrase en l'air ou une voix qui n'est pas
    la tienne ne comptent pas. `JERVIS_ECOUTE_PENDANT_TRAVAIL=non` remet l'ancien « noté pour juste après ».
  - **Il agit au lieu de te rendre la balle** : tu donnes un ordre et il répond « tu veux que je le fasse ? » ou
    « dis-moi lequel » ? Il est relancé une fois, cherche seul ce qui manque, prend le choix le plus probable et te
    dit lequel. Dis « non » et il s'arrête. Jamais pour payer, envoyer, répondre à
    quelqu'un, publier, réserver, résilier ou supprimer, ni après un refus.
    `JERVIS_RELANCE_ACTION=non` pour l'enlever.
  - **Une vidéo en anglais à côté ne le détourne plus** : pendant qu'il travaille sur une demande en français,
    une phrase en anglais (4 mots ou plus) est ignorée, sauf avec son nom ou un « stop ». Et si tu continues ta phrase
    alors qu'il agit déjà, il l'ajoute à son travail au lieu de tout recommencer.
  - **Le bruit ne lui coûte plus un tour** : une transcription qui tourne en boucle (« non, non, non, non, rendez-vous »)
    redevient une phrase, ou rien si ce n'était que du bruit ; quelques mots creux (« je crois ») ou d'anglais attrapés
    pendant qu'il répond sont laissés de côté, sauf s'il venait de te poser une question. Après trois phrases de suite
    qui n'étaient pas pour lui (la télé), il repasse en veille : redis son nom. Tes vraies phrases courtes (« en bleu »,
    « sur Cra ») passent toujours ; ce qui est laissé de côté s'écrit en gris dans `jervis.log`.
  - **Il ne commente plus la vidéo d'à côté** : quand une phrase entendue ne lui était pas adressée, il se tait (avant :
    « C'était la vidéo, je crois. », parfois dix fois de suite). Rien n'est gardé dans sa mémoire ni son journal des
    conversations, et une question qu'il t'avait posée attend toujours ta réponse. Dans le doute, il répond.
  - Parler juste après un « Voyons… » ou un « Je regarde. » ne le coupe plus : avant, le temps que ta phrase
    soit transcrite, son « Je regarde. » était fini, et il recommençait sa réponse (« Je regarde. » deux fois).
    Il ne dit d'ailleurs plus deux fois de suite la même phrase d'attente.
  Dès que tu commences à parler, il baisse sa voix (comme quelqu'un qui t'entend) ; si ce n'était pas pour lui,
  il reprend normalement. Il retire sa propre voix du micro (anti-écho), mais avec un casque ou des AirPods ça
  reste encore plus fiable.
- **Tu branches un casque ou tes AirPods : il t'écoute toujours.** Toutes les 1,5 s il demande à macOS quels
  appareils son sont branchés (sans rien envoyer nulle part). Dès que ça change, ou si le micro tombe, il rouvre
  son micro tout seul, sans redémarrer, et te répond dans le casque ; le journal dit « 🎧 … je t'écoute par
  « AirPods… », je réponds par « AirPods… » ». **Il t'écoute par tes écouteurs** : AirPods, casque Bluetooth
  ou USB, il prend le micro de ce qui te parle dans les oreilles (un casque à prise jack, macOS le prend déjà) et
  revient au micro du Mac quand tu les enlèves. Le revers : des AirPods passent en « qualité téléphone » tant
  qu'il écoute (ta musique sonne moins bien). Pour garder leur bon son et l'écouter par le Mac :
  `JERVIS_MICRO=auto` (ou page Réglages → Le micro). `JERVIS_MICRO=systeme` pour prendre celui que macOS
  choisit, ou un bout de son nom (`JERVIS_MICRO=Yeti`) pour un micro précis.
- Il fait presque tout sans demander : ouvrir, créer, modifier, ranger, cliquer, coder. Il ne pose la question
  que pour ce qui ne se rattrape pas (voir « Ce qu'il te demande encore » plus bas). Réponds « oui » ou « non ».
- **Il travaille en fond pendant que vous parlez** : jusqu'à 12 agents à la fois, les suivants attendent et partent tout seuls (des tâches indépendantes
  tournent en parallèle, et il découpe un gros travail en parts). Chaque agent peut à son tour confier ses
  morceaux indépendants à des **sous-agents** (`JERVIS_SOUS_AGENTS=non` : chacun travaille seul). Ils **font** le
  travail et te rendent le résultat (la liste, le texte, le fichier, l'action faite), jamais un audit, une relecture
  ou des « recommandations » à la place, sauf si tu en demandes un. « Dis à l'agent des vols : pas de low cost » :
  il le lit à sa prochaine étape, sans repartir de zéro. Tu continues de lui parler normalement pendant ce temps,
  et une nouvelle demande est traitée tout de suite, sans attendre qu'une tâche finisse.
- **Ce qu'il a à te dire de lui-même** (tâche finie, annonce programmée, question d'un agent) attend un blanc :
  1,2 seconde sans que personne parle. Si tu parles, ta phrase passe d'abord, et en pleine conversation il te le
  dit entre deux échanges, sans y mettre fin : tu enchaînes ensuite sans redire son nom. En veille, les gens qui
  parlent à côté le font aussi patienter ; au bout de 20 secondes de bavardage continu (une télé), il le dit quand
  même. Des tâches qui finissent en même temps : un seul compte rendu. Juste après une annonce, il sait à quoi tu
  réponds (« décale de dix minutes »).
- Un agent qui attend ta réponse est marqué sur le tableau de bord (« attend ta réponse : … »). Une question
  restée 30 minutes sans réponse vaut non, et une question dont l'agent a été arrêté n'est plus posée.

## Comment il t'entend

Tout tourne en local sur le Mac, avec de petits modèles open source (téléchargés une fois dans `modeles/`) :

| Brique | Rôle | Modèle |
|---|---|---|
| Son nom dans la phrase | « Salut Steve… », « …, Steve » : Parakeet connaît ce prénom, rien à lui apprendre | Parakeet v3 |
| Mot de réveil (optionnel) | une formule détectée en continu, même mal transcrite. Fourni seulement pour « Hey Jarvis » ; pour « Hey Steve », il faut entraîner un modèle (voir plus bas) | openWakeWord |
| Fin de phrase | après une courte pause, il devine si tu as fini ou si tu cherches tes mots | pipecat smart-turn v3 |
| Transcription | ~0,1 s par phrase (Whisper : ~0,35 s) | NVIDIA Parakeet v3 (MLX) |
| Anti-écho | retire sa propre voix du micro, pour pouvoir lui couper la parole | WebRTC AEC3 (LiveKit) |
| Débruitage | ignore le bruit de fond (ventilateur, rue) pour savoir si tu parles | DPDFNet (sherpa-onnx) |
| Chuchotements | monte le son quand tu parles bas, et un second détecteur de voix entend ce que le débruitage prend pour du souffle | gain automatique + Silero VAD |
| Ta voix | ignore les phrases dites par quelqu'un d'autre (télé, collègues) | CAM++ (sherpa-onnx) |
| Deuxième avis | deux ou trois mots sortis en anglais (« Skip the mail. ») : il les réécoute en français | Whisper large-v3-turbo (MLX) |
| Sa voix | fabrique chaque phrase sur le Mac, sans Internet (voir « Sa voix » plus bas) | Pocket TTS (Kyutai) |

Au démarrage, une ligne indique ce qui est actif (`✓`) ou pas (`·`). Si une brique ne se charge pas, il marche sans elle.

**Ce qui le rend rapide.** Après chaque réponse, la ligne grise `⏱ 2,1 s (fin · texte · Claude · voix)` dit où le
temps est passé ; la plus grosse part est presque toujours Claude (sa première phrase). Ce qui la raccourcit :

- il réfléchit peu par défaut (`JERVIS_EFFORT=low`) : à l'oral, sa première phrase arrive 0,2 à 0,3 s plus tôt ;
  les grosses tâches partent chez l'expert, qui garde son effort ;
- il parle avant d'écrire la consigne d'un agent (10 à 20 s de texte, avant). S'il n'a rien dit, le Mac annonce le
  titre dès qu'il arrive (« Je lance : Reel cybersécurité. »), et la consigne elle-même tient en 2 à 5 lignes ;
- pareil pour une commande : s'il la lance sans rien dire, le Mac dit sa description (« Je vais lire le journal. »)
  avant qu'elle tourne. Jamais un chemin, du code, de l'anglais, un long numéro ni un secret, et rien quand il travaille
  de lui-même (ronde, compte rendu d'agent). « agit en silence » sur la ligne ⏱ : un outil est parti sans un mot ;
- un mot passé à un agent déjà parti n'est plus annoncé (« Je le dis à l'agent. » revenait à chaque fois) : sa vraie
  phrase suit aussitôt. Seul un long message l'est (« Je transmets. »), jamais deux fois de suite pareil ;
- une longue première phrase part à la voix dès sa première virgule (`JERVIS_DEBUT_TOT_CARACTERES`), le reste
  suit pendant qu'il parle ;
- le ménage se fait entre deux demandes, en fond : couper les connecteurs arrivés en retard, et après une longue
  pause (`JERVIS_OUBLI_MIN`) remettre la conversation à zéro, qui prenait 2 s au début de ta phrase suivante.

Il reste sur Sonnet 5.6 (le modèle par défaut) : la vitesse vient de tout ça, pas d'un modèle moins malin.

**Tu peux lui chuchoter** (quand les autres dorment). Trois choses, toutes sur le Mac :

- un gain automatique monte ton micro (×10 au plus) quand tu parles bas. Il ne monte jamais une voix normale
  (elle passe telle quelle), ni le bruit de fond au-dessus de -45 dB. Il redescend tout de suite si une voix forte
  arrive, et ne touche à rien pendant qu'il parle et une demi-seconde après : son écho n'est jamais monté, et
  l'anti-écho et la coupure de parole marchent comme avant ;
- le débruitage efface un chuchotement (il le prend pour du souffle). Un second détecteur de voix écoute donc le son
  tel quel, avec un seuil plus strict (0,6), seulement quand il ne parle pas. Une phrase restée très basse est
  remontée avant d'être transcrite ;
- il reconnaît un chuchotement (ta voix ne vibre plus : rien que du souffle) et te répond alors plus bas (35 % du
  volume). L'empreinte d'un chuchotement ne ressemble pas à ta voix habituelle : pour ces phrases-là, le seuil de
  ta voix descend à 0,3 (un chuchotement de toi a mesuré ~0,5 ; une voix inconnue presque 0). Ce filtre-là n'ouvre que les demandes ordinaires : un chuchotement n'apprend rien à ta voix, et le
  « oui » d'une confirmation sensible (paiement, ordre venu d'une page web) est jugé sur ta voix principale, au seuil
  plein : chuchoté, il ne passe pas.

Mesuré sur des chuchotements de synthèse : de -52 à -58 dB (à quelques mètres, dans une pièce calme), il n'entendait
rien ; il transcrit maintenant la phrase entière. Avec `JERVIS_DIAGNOSTIC_VOIX=oui`, les lignes de `jervis.log`
disent « parole chuchotée ». `JERVIS_CHUCHOTEMENT=non` revient à l'écoute d'avant.

**Une phrase chuchotée est écoutée deux fois** : Parakeet, puis Whisper (large-v3-turbo, sur le Mac). Mesuré sur des
chuchotements bruités, aucun des deux ne comprend mieux que l'autre, mais ils ne se trompent pas sur les mêmes mots
(« what's on my talent or » pour l'un, « what's on my calendar » pour l'autre ; « at Annade » contre « at 8 »).
Quand leurs mots diffèrent, Claude reçoit ta phrase et la seconde version (« … était peut-être … ») et garde celle
qui a un sens ; quand ils sont d'accord, rien ne change. Ça coûte ~0,4 s, seulement pour les phrases chuchotées ;
`JERVIS_DOUBLE_ECOUTE=non` pour t'en passer.

**Apprendre ta voix** (facultatif) : lance une fois

    .venv/bin/python -m jervis --apprendre-ma-voix

et lis les 6 phrases. Il crée `voix.npy` et, ensuite, ignore les autres voix. Pour revenir en arrière, supprime `voix.npy`, `voix_depart.npy`, `voix_debut.npy` et `voix_centres.npy`.

Sans ça, il l'apprend tout seul : après 4 phrases qui se ressemblent où tu dis « Steve » (la télé ne l'appelle pas), il crée l'empreinte. Ces phrases sont gardées dans `voix_debut.npy` : relancer Steve ne remet pas le compteur à zéro, et une autre voix qui dit son nom ne compte pas. Ensuite chaque phrase où il est sûr que c'est toi l'affine un peu, sans jamais trop s'éloigner de l'empreinte de départ (`voix_depart.npy`).

**Ta voix fatiguée aussi.** Ta voix change d'un jour à l'autre (fatigue, rhume, casque, autre pièce) : une seule
empreinte la reconnaît mal ces jours-là. Quand tu dis « Steve » d'une voix qu'il ne reconnaît que de justesse, il en
garde une empreinte de plus dans `voix_centres.npy` (4 empreintes en tout, `voix.npy` comprise ; au-delà, les deux plus
proches fusionnent). Chacune s'affine sur les phrases qui lui ressemblent le plus, et toutes restent proches de ta voix
de départ : la télé ne peut pas s'en faire une. `voix.npy` et `voix_depart.npy` gardent leur rôle ; supprimer
`voix_centres.npy` revient à une seule empreinte.

**Le seuil s'adapte à la phrase.** Une phrase courte a une empreinte moins nette : le seuil descend en douceur de
0,5 (2 secondes de parole et plus) à 0,42 (0,8 seconde). Sous 0,8 seconde, c'est trop court pour juger : la phrase
passe. Quand le mot de réveil a été entendu par son modèle, le seuil est de 0,42 au plus. Le « oui » d'une
confirmation sensible reste jugé au seuil plein.

**Pour régler les seuils**, lance Steve avec `JERVIS_DIAGNOSTIC_VOIX=oui` : chaque phrase écrit une ligne dans
`jervis.log`, par exemple `🔎 voix : 0.61 pour un seuil de 0.50 (2.4 s de parole ; empreintes 0.58 / 0.61, départ 0.55) → acceptée`.
Regarde les scores de tes phrases et ceux de la télé, puis place `JERVIS_SEUIL_VOIX` entre les deux. Rien ne sort du Mac.
C'est un filtre contre la télé et les conversations autour, pas un verrou de sécurité : une voix très proche de la tienne peut passer.

**Un « oui » qu'on ne peut pas te voler.** Quand il te demande confirmation (paiement, ordre venu d'une page web…), ta voix apprise doit être reconnue sur la réponse : une autre voix, une vidéo ou la télé qui dit « oui » ne déclenche rien (« Ce n'est pas ta voix, je n'y vais pas »). Un « oui » tout seul est trop bref pour être signé : il te demande de le dire en une phrase (« oui, vas-y »). Sans voix apprise, rien ne change. Coupe-le avec `JERVIS_CONFIRMATION_VOIX=non`.

**Un vrai mot de réveil « Hey Steve »** (facultatif) : double-clique `outils/entrainer_hey_steve.command`.
Il utilise [livekit-wakeword](https://github.com/livekit/livekit-wakeword) pour fabriquer des milliers d'exemples de
« hey steve » en voix de synthèse, et des phrases qui y ressemblent pour apprendre à ne pas réagir. Il entraîne ensuite
un petit modèle et le range dans `modeles/voix/hey_steve.onnx`. Il faut un compte gratuit [LiveKit Cloud](https://cloud.livekit.io),
environ 4 Go de téléchargement et une heure sur une puce M. Relance ensuite `installer.command` : Steve passe tout seul en
détection hybride (mot de réveil **ou** son nom dans la phrase). Sans ce modèle, il marche déjà : il repère « Steve »
dans la phrase transcrite.

## Sa voix

Steve parle avec [Pocket TTS](https://github.com/kyutai-labs/pocket-tts) (Kyutai), un petit modèle de 220 Mo qui tourne
sur le processeur du Mac. Une phrase est prête en 0,1 à 0,4 s, sans Internet. Avant, il passait par la voix Microsoft
« Rémy » : 1,4 s par phrase en moyenne, et rien sans connexion. Elle reste là en secours, puis la voix du Mac.

**Choisir sa voix** : double-clique `outils/choisir_voix.command`. Il te fait écouter la même phrase avec quatre voix
locales (giovanni, estelle, javert, juergen) et avec Rémy, puis note ton choix dans `voix_choisie.txt`. Relance Steve
ensuite. Fais-le quand il ne t'écoute pas : il entendrait les essais.

Ce qu'il faut savoir :

- Il ne lit que des mots. « 14 h 30 », « 12,50 € », « 25/11/2026 » ou « 06 12 34 56 78 » sont d'abord écrits en toutes
  lettres par `jervis/oral.py` (« quatorze heures trente »).
- Son point faible, ce sont les phrases de un à trois mots : il en rate à peu près une sur six (« Une seconde. » sort
  en charabia). Les 40 qu'il dit le plus (« Oui ? », « Voyons… », « C'est fait. »…) sont donc fabriquées une fois,
  réécoutées par Whisper, et rangées dans `voix_sures/` quand elles sont comprises mot pour mot. Il reprend ces
  versions-là. Si tu changes ses phrases d'attente, relance `.venv/bin/python -m jervis.voix_sures` (une minute).
  Les autres réponses très courtes ne sont pas vérifiées.
- Revenir à Rémy : choisis-le dans `outils/choisir_voix.command`, ou lance avec `JERVIS_VOIX_LOCALE=non`.
- **Sa vitesse** (`JERVIS_VITESSE`, « parle plus vite », ou la page Réglages) vaut pour toutes ses voix. Pocket TTS
  n'a pas de bouton de vitesse : chaque phrase est resserrée ou étirée sur le Mac, sans changer la hauteur de la
  voix (WSOLA, `jervis/vitesse.py`, ~2 ms pour 3 s de voix). À `+8%`, le défaut, rien ne change.
- **Les ordres simples, sans Claude** (`jervis/instantane.py`, `JERVIS_INSTANTANE`, oui par défaut). Le plus gros
  du temps de réponse, c'est Claude (1,3 à 3 s par tour). Pour un geste qu'on dit en deux mots, ça ne sert à rien :
  ces ordres partent dès la fin de ta phrase, en quelques millisecondes (mesuré : 0,07 ms pour comprendre, ~2 ms
  pour la molette), sans modèle, sans capture d'écran, sans rien envoyer hors du Mac.
  - **Défiler** : « descends », « remonte », « descends un peu », « descends beaucoup », « remonte d'une page »,
    « va tout en bas », « tout en haut ». Puis « encore » (dans les 25 s) refait le même geste,
    « encore deux fois » aussi, et « trop loin » ou « reviens un peu » le fait revenir de la moitié.
  - **Raccourcis** : « copie », « colle », « annule la dernière action », « refais », « sélectionne tout »,
    « nouvel onglet », « onglet suivant / précédent », « recharge la page », « page précédente », « zoome »,
    « dézoome », « plein écran », « app suivante », « bureau suivant ».
  - **Ouvrir une app** : « ouvre Safari », « lance Spotify », « ouvre Chrome » (les noms courants sont connus,
    les autres sont essayés tels quels : si l'app n'existe pas, Claude prend la phrase).
  - **Volume** : « monte le volume », « baisse le son », « volume à 40 », « volume au maximum ».
  - **Heure et date** : « quelle heure est-il », « on est quel jour ».
  - **Sites connus** : « va sur YouTube », « ouvre Gmail », « navigue sur GitHub » : l'adresse s'ouvre d'un coup
    dans ton navigateur (YouTube, Google, Gmail, GitHub, LinkedIn, Instagram, X, ChatGPT, Claude, Netflix, Amazon,
    Wikipédia, Maps, Drive, Agenda, Reddit, Hacker News). Seulement cette liste : une adresse dite à voix haute
    n'est jamais ouverte, et un autre site va chez Claude.
  - **Cra** (si c'est ton navigateur) : « split », « sépare les onglets », « espace suivant », « va sur l'onglet Gmail »
    (la liste est dans « Cra : tes onglets, tes espaces, le split »).
  - **Ce qui t'attend** : « montre-moi le CAPTCHA », « captcha suivant », « la page qui m'attend », « qu'est-ce qui
    m'attend ? » (si rien n'attend, la phrase va chez Claude).
  - **Comme tu parles** : « est-ce que tu peux m'ouvrir Chrome ? », « alors descends », « ok monte un peu » marchent
    pareil que « ouvre Chrome », « descends », « monte un peu ».
  - **Enchaînements** : « ouvre Safari, puis descends, puis nouvel onglet » (séparés par « puis », « ensuite »,
    « et puis », « et ensuite », « après ça » ; 5 étapes au plus). **Tout ou rien** : si un seul morceau n'est pas
    un ordre simple, toute la phrase va chez Claude. Les étapes se jouent dans l'ordre, avec une courte pause
    (0,7 s après une ouverture d'app, 0,15 s sinon) ; si une étape rate, il s'arrête là et te dit à laquelle.
    Un simple « et » ne coupe pas (« ouvre Safari et Chrome » reste pour Claude), et « encore » ne marche pas
    au milieu d'une suite.
  Prudence : la phrase doit être **exactement** un de ces ordres. « Descends dans la cave voir la chaudière »,
  « ouvre mon mail », « colle ça dans le mail à Paul » vont chez Claude comme avant. Rien de destructif (pas de
  fermeture, de suppression ni d'envoi), et « annule » ou « enregistre » tout seuls ne sont pas pris (pour lui,
  ça veut dire « annule la tâche » ou « retiens ça »). Si le geste échoue, Claude prend la main. `JERVIS_INSTANTANE=non`
  remet tout chez Claude. Test : `PYTHONPATH=. .venv/bin/python tests/test_instantane.py`. L'idée d'un chemin court
  sans modèle pour le simple vient d'opensky (MIT, © 2026 Saad Kamal et les contributeurs) ; le code est réécrit.
- **Sa mémoire dans Obsidian** (`jervis/obsidian.py`, `JERVIS_OBSIDIAN`). Mets le chemin de ton coffre Obsidian
  (un simple dossier : `JERVIS_OBSIDIAN=~/Obsidian/Perso`) et sa mémoire (`memoire.md`), son carnet (`lecons.md`), son
  lexique, ses objectifs et tes habitudes vivent dans le dossier « Steve » de ce coffre, avec une note d'accueil `Steve.md`. **Un
  seul exemplaire** : rien à synchroniser, donc rien qui se perde entre deux copies. Ce qu'il retient, tu le vois
  tout de suite dans Obsidian ; ce que tu corriges ou supprimes dans Obsidian (une ligne = un fait), il le sait à la
  conversation suivante. Au premier démarrage, ses fichiers sont **copiés** dans le coffre (les originaux restent
  dans `~/Jervis`) ; si le coffre avait déjà un fichier du même nom, il n'est jamais écrasé (l'ancien est mis de
  côté dans `sauvegardes/avant-obsidian/`). La sauvegarde GitHub prend l'exemplaire du coffre. Pas de mot de passe
  ni de numéro de carte dans les notes : ils restent dans son coffre (Trousseau), masqués avant tout envoi.
- **Sa mémoire ne se vide plus par accident.** Avant de réécrire `memoire.md`, il en garde une copie dans
  `sauvegardes/memoire/` : la première de chaque jour, et une « avant-perte » chaque fois qu'une écriture ferait
  disparaître plus de 3 lignes d'un coup (30 copies gardées). Et « remplace » (quand une info en remplace une autre)
  refuse de mettre de côté plus de 4 infos à la fois : un mot trop courant (« prêt », « Léa ») ne peut plus emporter
  la moitié de la mémoire ; il demande un bout de phrase plus précis.
- **Son regard : il voit ton écran quand tu le lui demandes** (`jervis/vision.py`, `outils/regard.swift`,
  `JERVIS_VISION`, oui par défaut). **À la demande** (`JERVIS_VISION_DEMANDE`, oui par défaut) : il n'ouvre les
  yeux, et ne joint l'écran à ta phrase, que si elle parle de l'écran (« regarde », « tu vois… ? », « clique sur… »,
  « ferme l'onglet », « montre-moi », « ça marche pas », « c'est quoi ça ? »…), puis les referme 2 minutes après. Une phrase sans
  rapport (« quelle heure est-il », « envoie un mail à Paul ») : rien n'est filmé, rien ne part. Claude peut
  toujours prendre une capture s'il en a vraiment besoin. `JERVIS_VISION_DEMANDE=non` : il regarde à chaque phrase
  et garde les yeux ouverts au calme entre deux conversations, comme avant. Quand il regarde, un petit programme du Mac (ScreenCaptureKit) regarde l'écran et lit son texte
  sur place (Vision, la même lecture que « Texte en direct » des photos). Il n'en **garde aucune image** sur le disque :
  seules la dernière image et son texte restent en mémoire vive. Pour pouvoir rester allumé toute la journée, il est **léger** (environ 4 %
  d'un cœur en moyenne quand tu travailles, rien quand l'écran est immobile, contre 40 % pour la première version) :
  - macOS ne lui livre une image que quand l'écran **change**, avec les rectangles qui ont changé : il ne relit que
    ces bandes-là, pas tout l'écran (tout l'écran au changement d'app, après un grand changement, ou une fois par
    minute) ;
  - une lettre tapée, un curseur qui clignote : il attend d'en avoir un peu plus (1,5 s au plus) ;
  - une zone qui bouge sans que son texte change (une vidéo, une animation) est ignorée 20 s ;
  - deux allures : **grand ouvert** pendant que vous parlez (une lecture toutes les 0,5 s au plus), **au calme**
    2 minutes après ta dernière phrase (toutes les 2 s au plus). `JERVIS_VISION_CONTINU=non` : il ferme les yeux à
    la place, et ne les rouvre qu'à ta phrase suivante (il ne sait alors pas ce que tu faisais avant).
  **Tu coupes le partage** (« Arrêter le partage » dans la barre des menus) : il ne rouvre pas les yeux tout seul,
  et oublie ce qu'il venait de lire. La voix, les agents et le reste continuent. Dis « regarde mon écran »,
  « regarde avec moi » ou « je repartage » pour qu'il regarde à nouveau (au redémarrage de Steve aussi).
  Écran verrouillé ou éteint : il attend que tu reviennes. Le point violet d'enregistrement d'écran de macOS reste
  allumé tant qu'il regarde : c'est lui. Il faut l'autorisation Réglages → Confidentialité → Enregistrement de
  l'écran (Steve l'a déjà pour ses captures). Le journal dit « 👁 Regard ouvert : N textes lus » quand il voit, et
  « 👁 écran joint » à chaque phrase où Claude reçoit l'écran. Ce que ça donne :
  - **« clique sur Connexion »**, « appuie sur le bouton Plus tard », « sélectionne l'onglet Réglages » : il trouve
    le mot à l'écran et clique dessus **sans Claude**, en une fraction de seconde. Ça marche aussi dans un
    enchaînement : « va sur YouTube puis clique sur Connexion » (il attend que la page affiche le mot, 3 s au plus).
    Jamais sur ce qui engage (envoyer, payer, acheter, supprimer, confirmer, valider, s'abonner, publier,
    installer…) : ces phrases-là vont chez Claude, qui demande comme d'habitude. Si le mot n'est pas visible,
    Claude prend la phrase (après avoir relu tout l'écran une fois). Il retrouve aussi un nom **à peu près** :
    la dictée qui entend « Pécaré » trouve « La Picaré » à l'écran, et un titre de vidéo coupé sur deux lignes
    compte comme un seul. « **Ouvre la vidéo de** Picaré », « clique sur **le titre de** … » visent le titre
    affiché. Il vérifie aussi le bouton vraiment trouvé : « continuer » qui tomberait sur « Continuer et payer »
    n'est pas cliqué (Claude reprend, avec ses vérifications).
  - **« Clique là »**, « clique ici » : un clic là où est ta souris, tout de suite.
  - **Il regarde où tombe le clic** : juste avant de cliquer, il demande à macOS quelle fenêtre est sous ce point
    (le regard lit tout l'écran, une conversation Messages derrière Safari comprise). Messages, WhatsApp, un
    terminal, le trousseau, ton iPhone, une fenêtre de mot de passe ou d'autorisation, les Réglages, ses propres
    fenêtres (le tableau, la petite fenêtre), ou une fenêtre flottante qu'il ne reconnaît pas : pas de clic rapide,
    Claude reprend avec ses vérifications. Pareil pour un bouton qui dit oui à quelque chose (« Autoriser », « OK »,
    « Oui »).
  - **Ta main a la priorité** : si tu bouges la souris pendant un enchaînement, il s'arrête (« Je te laisse la
    main. »).
  - **Claude voit ce que tu vois** : le texte de l'écran (1 500 caractères au plus, `JERVIS_VISION_CLAUDE`), l'app
    et le titre de la fenêtre sont joints à ta phrase, marqués comme des données et jamais des ordres. « Tu vois ce
    que je fais ? », « résume ce mail », « c'est quoi cette erreur » se répondent sans capture (une étape de moins,
    donc plus rapide). Si rien n'a changé depuis ta phrase d'avant, une ligne courte le dit à la place du texte
    (moins à relire pour Claude, donc moins d'usage de ton abonnement).
  - **Il voit aussi l'image, en continu** (comme Skydive) : à chaque phrase, la dernière image du flux (celle que
    le regard filme déjà, sans capture de plus) part avec, réduite à 1 024 pixels de côté (`JERVIS_VISION_IMAGE`,
    `0` = pas d'image). « Tu vois qui ? », « c'est quoi cette miniature », « il ressemble à quoi » se répondent
    tout de suite, sans outil. Avant qu'elle sorte du programme, les longs numéros (carte, IBAN…) et les secrets du
    coffre y sont **passés au noir** — le programme relit le texte de cette image-là juste avant, donc un numéro
    qui vient de s'afficher est masqué aussi. Si ce texte a changé depuis celui sur lequel Steve a calculé ses
    masques, le programme n'écrit rien et Steve redemande avec les masques à jour (sinon : pas d'image, jamais
    une image à moitié masquée). Pas d'image devant un gestionnaire de mots de passe ou le trousseau — vérifié des
    deux côtés, par Steve et par le programme au moment même de l'image —, ni avant que le regard ait lu quoi que
    ce soit, ni quand la demande vient de loin. Pas deux fois la même : si l'écran n'a pas bougé depuis ta phrase d'avant
    (un curseur qui clignote ne compte pas), rien ne repart, Claude garde la précédente. Au plus 30 images par
    conversation (`JERVIS_VISION_IMAGES_MAX`) ; au-delà il reprend une capture quand il en a besoin. Une image
    coûte environ 900 jetons la première fois, puis presque rien relue en cache : peu de chose à côté de ce qu'il
    relit déjà à chaque phrase. Le journal dit « 👁 écran joint : … + image (90 ko) ».
  - **Il sait ce que tu faisais** : le fil des derniers moments (« 11:02 Safari — Mon PEA ; 11:05 Notes —
    Courses »), un quart d'heure, en mémoire vive seulement, est joint aussi. « Je faisais quoi tout à l'heure ? »
    marche. Une fenêtre vue moins de 2 s (un passage par Cmd-Tab) n'y entre pas. Avant de partir, les
    secrets de son coffre sont masqués et les longs numéros (carte, IBAN, téléphone : 8 chiffres ou plus) remplacés
    par « ••• ». Rien n'est joint quand la demande vient de loin (iMessage, WhatsApp, téléphone). Claude a aussi un
    outil `cliquer_texte` pour cliquer sur un mot en un seul appel : on lui demande de cliquer sur ce qui est déjà
    à l'écran, jamais de relancer une recherche à la place. Ce clic rapide ne sert que pour les gestes anodins :
    devant Messages, WhatsApp, un terminal, ton iPhone, pendant un appel ou depuis ton iPhone, il passe par le clic
    habituel (`mcp__mac__click`) et ses vérifications. Le journal dit « 🖱 Cliqué sur … » ou « 🖱 Pas trouvé ».
    Le programme du regard (et celui de la petite fenêtre) est compilé dans `outils/compile/`, avec son code :
    Steve ne peut pas le remplacer sans ton mot de passe, alors qu'il tourne avec le droit de voir l'écran.
  Ce que ce n'est pas : un modèle qui regarde une vidéo et entend en même temps. Ici, le Mac filme et lit en
  continu, et Claude reçoit l'image d'en ce moment avec chaque phrase : il la voit à l'instant où tu parles, pas
  entre deux phrases. Pour le vrai direct, dis « Steve, regarde avec moi » (voir « Regarde avec moi » plus bas :
  Gemini Live, avec ta clé). `JERVIS_VISION=non` éteint tout. Test :
  `PYTHONPATH=. .venv/bin/python tests/test_vision.py`.
- Les noms étrangers passent moins bien qu'avec Rémy (« GitHub » peut sortir « guitare »).
- Si tu refais le `.venv` : `.venv/bin/pip install pocket-tts`. Le modèle (220 Mo, dans `modeles/`) se retélécharge
  tout seul au premier démarrage s'il manque.

## Ses langues (中文, English, ქართული…)

Par défaut il parle **français et anglais** (ta langue principale et l'anglais) : ce sont les deux qu'il doit
savoir. Les autres se cochent dans la page Réglages (chacune ajoute ~0,3 s à la reconnaissance), ou
`JERVIS_LANGUES=fr,en,zh,ka`. Et, **à chaque phrase**, il reconnaît laquelle tu as dite et te répond dans la même,
avec une voix de cette langue : du chinois en chinois, de l'anglais en anglais, du géorgien en géorgien. Tu peux
changer de langue d'une phrase à l'autre. `JERVIS_LANGUES=toutes` : n'importe laquelle des 99 de Whisper.

**Une seule voix, par défaut** (`JERVIS_UNE_VOIX=oui`) : il te répond dans ta langue, mais toujours avec *sa*
voix, et ses « Voyons… » restent en français. Avant, une vidéo en anglais derrière toi suffisait à lui faire dire
« Let's see… » d'une autre voix. `JERVIS_UNE_VOIX=non` : chaque phrase reprend la voix de sa langue, comme
décrit plus haut.

- **Ce qu'il entend** reste sur le Mac. Parakeet écrit d'abord ta phrase (~0,1 s) : si elle est à coup sûr en
  français ou en anglais (ses petits mots, ses accents), c'est fini, sans attendre Whisper (~0,3 s de gagnées à
  chaque phrase). Sinon Whisper écoute ta phrase et choisit parmi *tes* langues (pas les autres : une vidéo en
  japonais ne lui fait pas changer de langue). Une langue que Parakeet connaît (français, anglais, espagnol,
  allemand, russe… 25 langues d'Europe) passe par Parakeet ; les autres (chinois, géorgien, japonais, arabe…) par
  Whisper, avec un exemple de phrase dans cette langue.
- **Son nom** est reconnu écrit dans ces langues : « 史蒂夫 », « 斯蒂夫 », « სტივ », « Стив », « スティーブ »…
- **Ce qu'il dit** : chaque phrase de sa réponse a sa voix. Sa voix locale (Pocket TTS) ne parle que la langue de
  son modèle (français) ; pour le reste, la voix Microsoft de la langue, puis une voix du Mac en secours.

| Langue | Voix Microsoft | Voix du Mac (secours) |
|---|---|---|
| 中文 chinois | `zh-CN-YunxiNeural` | Tingting, Meijia |
| English anglais | `en-US-AndrewMultilingualNeural` | Samantha, Daniel |
| ქართული géorgien | `ka-GE-GiorgiNeural` (femme : `ka-GE-EkaNeural`) | aucune : la tienne |
| Español, Deutsch, Italiano, Русский, 日本語, 한국어, العربية… | une par langue (voir `jervis/langues.py`) | celle du Mac si elle est installée |

Change une voix avec `JERVIS_VOIX_ZH=zh-CN-XiaoxiaoNeural`, `JERVIS_VOIX_KA=ka-GE-EkaNeural`… (le code de la langue
après `JERVIS_VOIX_`). Plus de voix pour le Mac : Réglages Système → Accessibilité → Contenu énoncé → Voix du système.

Ce que ça coûte :

- **0,2 à 0,3 s de plus par phrase** (Whisper écoute d'abord la langue) et Whisper reste chargé en mémoire.
- Ses filtres anti-vidéo sont faits pour le français : une phrase en anglais n'est plus prise pour une vidéo
  si tu lui parles anglais. Avec `toutes`, plus aucune langue n'est suspecte ; préfère la liste de tes langues.
- Le chinois et le géorgien passent par Microsoft pour être dits (le texte de la réponse, pas ta voix).
  `JERVIS_VOIX_NEURONALE=non` : rien n'y part, il lit avec les voix du Mac (sans géorgien).
- Ses consignes restent en français ; Claude répond dans ta langue quand même.

## Ce qu'il sait faire en plus

| Tu dis… | Il fait |
|---|---|
| « Retiens que ma sœur s'appelle Inès » | il le note dans `memoire.md`, rangé par rubrique (Toi, Proches, Travail…) et daté |
| « J'ai déménagé à Paris » | il range l'ancienne adresse dans « Ce qui n'est plus vrai (jusqu'au …) » au lieu de garder les deux |
| « Oublie ce que je t'ai dit sur Inès » | il efface ces lignes |
| « Appelle maman », « appelle le resto » | il trouve le numéro (Contacts, ou la fiche du lieu) et appelle avec ton iPhone, depuis le Mac. Toi tu parles, lui se tait. « Raccroche » (voir « Appeler avec ton iPhone ») |
| (depuis ton iPhone) « Dis Siri, Steve » → « mets un rappel demain 9 h » | tu lui écris dans ta conversation avec toi-même ; il le fait sur le Mac et te répond dans le même fil, lu par Siri dans tes AirPods (voir « Steve depuis ton iPhone ») |
| « Tu te souviens du resto qu'on a cherché la semaine dernière ? » | il fouille vos conversations passées (`espace/conversations.jsonl`) |
| « Fais une recherche sur les vols pour Lisbonne en mars, et compare » | il lance un **agent de fond** (Opus 5.6, effort moyen ; Sonnet 5.6 pour une petite tâche simple, jamais pour une vidéo) et te rend la main tout de suite. Tu peux lui demander autre chose ; quand c'est fini, il te prévient et te résume le résultat. Plusieurs travaux d'un coup (« ajoute des fondateurs sur LinkedIn et trouve-moi des vols ») = un agent chacun, jusqu'à 8 en parallèle. « Où en sont mes agents ? » (il dit ce que chacun fait là, tout de suite), « annule la tâche 2 ». Les agents ont leur propre Chrome, vide : pas connectés à tes comptes |
| « À 18 h 30, dis-moi de partir à la gare » | une annonce programmée : à l'heure dite, il te le dit à voix haute (et une notification s'affiche) |
| « Tous les jours à 9 h, regarde si mon train a du retard » | il le fera lui-même chaque jour à 9 h, puis te dira le résultat. « Qu'est-ce que tu as de programmé ? », « annule le 3 » |
| « Qu'est-ce que je faisais hier vers 15 h ? », « retrouve l'article sur l'IA que j'ai lu ce matin » | avec screenpipe (voir plus bas), il retrouve ce qui est passé sur ton écran |
| « Regarde mon écran, c'est quoi cette erreur ? » | il fait une capture et l'analyse |
| « Quoi de neuf ? », « les dernières nouvelles sur la grève SNCF » | il lit les titres de **Google Actualités** (la une, ou sur ton sujet), avec le journal et l'heure (heure de Paris) : `chercher_actualites` |
| « Quel temps fera-t-il à Lyon demain ? » | il demande à **Open-Meteo** : le temps qu'il fait là-bas, puis jour par jour (jusqu'à 7 jours), minimales, maximales et risque de pluie : `chercher_meteo` |
| « Combien font 100 euros en dollars ? » | il convertit au taux du jour de la BCE (**Frankfurter**) : `chercher_taux_de_change` |
| « C'est qui, Hedy Lamarr ? » | il lit le résumé de l'article **Wikipédia** en français, même si tu écorches le nom : `chercher_wikipedia` |
| « C'est quand, le prochain jour férié ? » | il donne les jours fériés de l'année (**Nager.Date**, la France par défaut, ou un autre pays) et le prochain : `chercher_jours_feries` |
| « Combien vaut le bitcoin ? » | il donne son cours en euros et sa variation sur 24 h (**CoinGecko**) : `chercher_crypto` |
| « C'est qui, les dirigeants de Mistral AI ? » | il lit la fiche de l'**annuaire officiel des entreprises** : SIREN, en activité ou fermée, création, siège, activité, taille, dirigeants : `chercher_entreprise` |
| « Quel est le code postal de Brest ? », « l'adresse exacte du 8 bd du Port à Amiens » | il demande à la **Base Adresse Nationale** et à geo.api.gouv.fr : l'adresse complète, ou la commune (population, codes postaux, superficie) : `chercher_adresse` |
| « Le Nutella, c'est quel Nutri-Score ? » | il lit **Open Food Facts** : Nutri-Score, NOVA, sucres, gras, sel, ingrédients, allergènes (par nom ou par code-barres) : `chercher_produit` |
| « L'air est bon aujourd'hui ? Il y a des pollens ? » | **Open-Meteo** : l'indice européen, les polluants, les pollens, le lever et le coucher du soleil, l'indice UV : `chercher_qualite_air` |
| « Où est le gazole le moins cher à Brest ? » | le **site officiel des prix des carburants** : les stations les moins chères, ou le moins cher de chaque carburant : `chercher_carburant` |
| « Il a écrit quoi d'autre, Camus ? » | **Open Library** : titre, auteur, année, pages, éditions (par titre, auteur ou ISBN) : `chercher_livre` |
| « C'est quoi cette chanson, Get Lucky ? », « elle coûte combien, l'app Doctolib ? » | le catalogue d'**Apple** (iTunes) : morceaux, albums, artistes, podcasts, apps, livres audio : `chercher_musique` |
| « Quoi de neuf dans la tech ? », « ce qu'on dit de Rust en ce moment » | **Hacker News** : la une, ou les plus populaires sur ton sujet : `chercher_tech` |
| « Il y a eu un séisme au Japon ? » | l'**USGS** : les plus forts du monde, ou les derniers près d'un lieu : `chercher_seismes` |
| « Comment on dit "bon appétit" en japonais ? » | **MyMemory** (traductions humaines de référence, quota du jour limité ; sinon il traduit lui-même) : `chercher_traduction` |
| « La saison 3 de Severance sort quand ? » | **TVmaze** : chaîne, statut, note, prochain et dernier épisode : `chercher_serie` |
| « Il existe un assistant vocal open source pour Mac ? » | la recherche de **GitHub** (sans compte, une dizaine par minute) : étoiles, langage, licence, dernière modification : `chercher_code` |
| « C'est quoi la dernière version de httpx ? » | **PyPI** et **npm** : version, date, licence, lien : `chercher_paquet` |
| « Qu'est-ce que dit la recherche sur la caféine et le sommeil ? » | **OpenAlex** (plus de 200 millions de publications) : titre, auteurs, revue, citations, lien vers le texte gratuit : `chercher_articles` |
| « Il est quelle heure à San Francisco ? » | le fuseau vient d'Open-Meteo, l'heure est calculée sur le Mac (heure d'été comprise), avec le décalage avec Paris : `chercher_heure` |
| « Où est l'ISS en ce moment ? », « donne-moi un verset au hasard », « les stats de Pikachu » | **toutes les API publiques gratuites** : il cherche dans son catalogue (public-apis, environ 2 500 API dont 1 200 sans clé, rangé sur le Mac) celle qui répond, lit sa doc, puis l'appelle (GET ou GraphQL en lecture, jamais sur le Mac ni sur ton réseau). La fois suivante, il la reprend directement depuis son carnet : `chercher_api`, puis `appeler_api` |
| « Envoie un message à Léa : j'arrive dans 10 minutes » | il cherche Léa dans Contacts, puis te lit le message avant de l'envoyer |
| « Rappelle-moi d'appeler maman demain à 18 h » | il crée un rappel dans Rappels, qui sonne aussi sur l'iPhone |
| « Note mes idées : … » | il crée une note dans Notes |
| « Éteins les lumières du salon » | il lance le raccourci correspondant de l'app Raccourcis |
| « Va sur le site de la SNCF et trouve-moi un train pour Lyon vendredi » | il ouvre **son propre Chrome** et fait la tâche lui-même : il clique, tape et lit les pages. Il ne paie jamais : arrivé au paiement, il s'arrête et te dit quoi payer, où et combien |
| « Dans Notes, crée une liste de courses avec du pain et du lait » | il pilote l'app elle-même : il regarde ses boutons, clique et tape, **en arrière-plan** (ta souris et ton clavier restent à toi). Marche avec Finder, Spotify, Pages, Réglages… |
| « Trouve mon CV dans le Drive et résume-le » | il cherche dans ton Google Drive et lit le document |
| « Garde mon CV » (avec le chemin du fichier), puis « aide-moi à postuler chez Mistral » | il le copie dans ses documents (`documents/`) et s'en sert ensuite tout seul : candidature, formulaire, lettre (voir plus bas) |
| « Inscris-moi sur Canva avec mon adresse perso » | il prend tes infos dans ta fiche (`documents/fiche.md`), remplit le formulaire, **tire un mot de passe solide sur le Mac, le range dans ton Trousseau et le colle sans jamais le voir**, puis va chercher le code de vérification dans Gmail ou dans tes SMS. Il te dit le site et l'identifiant en le faisant (sans te demander), et te passe la main pour un CAPTCHA (voir plus bas) |
| « Fais connaître Oko : mets-le sur les annuaires de startups » | il regarde d'abord où il a déjà publié, puis crée **un** compte à ton nom par site (Product Hunt, BetaList, AlternativeTo, SaaSHub, Indie Hackers…), écrit une fiche propre à chacun en disant que c'est toi le créateur, te dit en une phrase où et quoi, et note la publication pour ne jamais republier au même endroit (voir plus bas) |
| « Connecte-toi à mon compte Canva » | pour un compte qu'il a créé, il ressort le mot de passe du Trousseau et le colle (« Je sors ton mot de passe de canva.com… ? ») ; « quels comptes tu m'as créés ? » |
| « Ajoute ça à ma page Notion "Idées" » | avec Notion branché sur claude.ai, il cherche la page, la lit et l'écrit directement (sans Zapier) |
| « Ajoute une carte "Facture EDF" dans mon Trello » | il passe par Zapier, qui relie des milliers d'apps (Notion, Slack, Trello, Sheets…). Les actions s'activent sur zapier.com |
| « Mets un prompt dans Claude Code sur Jervis pour ajouter un mode silencieux » | il lit d'abord ton code, **rédige lui-même un vrai prompt** (contexte, fichiers, contraintes, comment vérifier), le colle dans **l'onglet Claude Code déjà ouvert** dans Cursor (palette de commandes → « Claude Code: Focus input », puis cmd+v) et appuie sur Entrée. Un nouvel onglet ou une nouvelle fenêtre Claude Code seulement si tu le demandes (« dans un nouvel onglet Claude Code », « dans une nouvelle fenêtre »). Le prompt passe par le presse-papiers. « Écris-le sans l'envoyer » : il le laisse dans le champ. « Dans l'agent de Cursor » (ou « Composer ») : il le met dans le chat de Cursor, qui te montre toujours une fenêtre de confirmation. Si tu dis juste « dans Cursor », c'est `JERVIS_CURSOR_CIBLE` qui décide. Pour un nouvel onglet ou l'agent, la première fois, Cursor peut demander « Ouvrir ce lien ? » : coche « ne plus demander » |
| « Mets à la corbeille les captures d'écran du Bureau » | il les trouve, puis les met **à la corbeille** (jamais de suppression définitive : tu peux les reprendre) |
| « Libère de la mémoire », « le Mac rame » | il mesure la mémoire vive (part occupée, pression, débordement sur le disque), te dit quelles apps pèsent le plus et quitte celles dont tu ne te sers pas (jamais Cursor, Chrome ni l'app au premier plan). Si la pression est normale, il te le dit au lieu de fermer des apps pour rien |
| « Efface ta mémoire », « oublie tout ce que tu sais sur moi », « efface nos conversations » | il met `memoire.md` et/ou l'historique à la corbeille, puis repart de zéro tout de suite, sans redémarrage. « Oublie que j'aime le jazz » n'enlève que ça |
| « Vérifie tes autorisations » | il te dit ce que macOS ne lui laisse pas encore faire, et ouvre le bon volet des Réglages |
| « Renomme / déplace / ouvre / range… » n'importe où sur le Mac | il a accès à tout le disque avec les chemins complets (`~/Desktop/…`, `/Applications/…`), pas seulement à son dossier |
Il réfléchit avant de répondre, autant que la question le demande : presque pas pour « mets de la musique »,
beaucoup plus pour « organise ma semaine ». Il enchaîne seul les étapes et vérifie que ça a marché.
Ses outils d'infos (actualité, météo, change, Wikipédia, jours fériés, cryptos, et entreprises, adresses,
produits, air, carburants, livres, musique, tech, séismes, traduction, séries, code, paquets, articles, heure)
passent par des services gratuits, sans clé ni compte (`jervis/infos.py`, `jervis/infos2.py`). Pour tout le reste, il
a le catalogue des API publiques gratuites (`jervis/apis_publiques.json`, tiré de
[public-apis](https://github.com/public-apis/public-apis), licence MIT) et un outil pour appeler n'importe laquelle
(`jervis/apis.py`) ; s'ils ne suffisent pas ou ne répondent pas, il cherche sur le web.
Le catalogue se remet à jour tout seul : quand il a plus de 30 jours, il est retéléchargé en fond dans
`espace/apis_publiques.json` (le dépôt n'est pas touché), sans faire attendre la recherche. À la main :
`cd ~/Jervis && .venv/bin/python -m jervis.apis`.

Il apprend aussi : chaque API du catalogue qui lui a répondu entre dans son carnet (`espace/apis_connues.json`) avec son adresse
exacte, le nom de ses paramètres (jamais leurs valeurs), à quoi elle sert et combien de fois elle a marché.
Une adresse hors du catalogue (soufflée par une page ou un mail) n'y entre jamais. `chercher_api` les montre en premier : il la rappelle sans relire sa doc. Une API en panne (erreur 5xx, délai
dépassé) passe à la fin de la liste pendant une semaine, ou jusqu'à ce qu'elle remarche. Une même demande faite deux
fois en deux minutes est resservie sans repartir.

Il prend toujours une API sans clé quand il y en a une. Si seule une API à **clé gratuite** convient, il te demande
d'abord en une phrase s'il peut créer le compte (gratuit, jamais de paiement). Ensuite il clique « copier » sur la
clé et `ranger_cle_api` la range dans ton Trousseau (service `jervis-api:<site>`, étiquette « (Steve) »), puis la
retire du presse-papiers. Il ne la tape jamais et ne l'écrit nulle part ; `espace/cles_api.json` ne garde que le nom
du site. La clé se lie au site de la doc d'une API du catalogue (ou à un de ses sous-domaines) ; **hors du
catalogue** (OpenRouter, Resend, Groq, ta console Google…), au site où il l'a copiée : l'onglet devant dans ton Chrome
doit être sur ce site, en https. Jamais à un domaine plus large (« co.uk ») ni à un hébergeur partagé (github.com,
github.io, herokuapp…). Une clé qui dit son service à son début (`sk-or-` OpenRouter, `sk-ant-` Anthropic, `re_`
Resend, `ghp_` GitHub, `sk_live_` Stripe…) ne se lie qu'à lui : une page piégée ne fait pas ranger pour son site ta
clé restée dans le presse-papiers. Une clé déjà rangée pour un site ne se lie pas non plus à un deuxième.
En mode autonome il la range seul ; dans les autres modes (`JERVIS_CONFIRMATIONS=confiance`…), il te demande d'abord,
comme pour copier un mot de passe.

**Une clé dans tes projets** (`mettre_cle_dans_projet`) : « mets ma clé OpenRouter dans oko ». Il prend la clé rangée
dans le Trousseau et l'écrit lui-même, sans la voir :
- dans le `.env` du projet (ou `.env.local`…, à sa racine), `OPENROUTER_API_KEY=…` à la place de l'ancienne ligne,
  le reste gardé, le fichier lisible par toi seul (600). Seulement si git l'ignore : sinon la clé partirait au
  prochain commit, et il te dit de l'ajouter au `.gitignore`. Jamais à travers un lien symbolique ;
- ou dans les **secrets GitHub** du dépôt (`ou = github`, pour ses Actions) : `gh secret set` sur le dépôt de son
  `origin`, la valeur par l'entrée standard (jamais dans la ligne de commande).
Seulement sous un nom de clé (qui finit par `_KEY`, `_TOKEN` ou `_SECRET`), donc jamais un nom qui change ce que
lancent tes outils ou où ils se connectent (`PATH`, `NODE_OPTIONS`, `DYLD_…`, `BASH_ENV`, `…_URL`), et jamais avec un
préfixe que le framework envoie aux visiteurs (`NEXT_PUBLIC_…`, `VITE_…`, `REACT_APP_…`, `PUBLIC_…`, `TAURI_…`…). Il ne lit que « c'est fait ». Lire un `.env` ensuite lui demande toujours ton accord, comme tout
fichier secret.

`appeler_api` ne fait que lire : une requête GET (ou une requête GraphQL, les `mutation` et `subscription`
refusées, et seulement vers une adresse GraphQL comme `…/graphql` : jamais un POST vers une API ordinaire), sans cookie, sous un nom générique. Une clé rangée n'est ajoutée que vers son site et ses sous-domaines, en
https. Elle ne suit pas une redirection vers un autre site et n'apparaît jamais dans ce qu'il lit : elle est remplacée
par « ••• », même quand l'API la recopie. Il refuse le Mac et
ton réseau (127.0.0.1 et le tableau de bord, ta box, 192.168…, 10…, les `.local`, l'adresse des métadonnées des
nuages…) : chaque nom est résolu une seule fois, l'adresse vérifiée, et la requête part vers cette adresse-là (un nom qui changerait d'adresse entre-temps ne le ramène pas chez toi), redirections comprises (3 au plus), jamais par un proxy. Il
garde au plus 1 Mo de la réponse et en rend 8 000 caractères (le JSON résumé : 15 éléments par liste).

### Regarde avec moi : le direct avec Gemini Live

Claude voit l'écran quand tu lui parles, pas entre deux phrases. Pour regarder quelque chose **ensemble, en
direct** — une vidéo, un site que tu découvres, un réglage que tu cherches —, dis **« Steve, regarde avec moi »**
(ou « regarde ça avec moi », « tu peux le regarder avec moi », « on regarde ensemble », « passe en direct »,
« regarde la vidéo », « regarde ce live », « tu vois la vidéo en direct ? »). Si tu le dis autrement, Claude le
comprend et lance le direct lui-même (son outil `regarder_en_direct`), au lieu de te répondre qu'il ne voit que
le texte ou d'aller lire la transcription de la vidéo. Steve passe la main à Gemini Live
(Google), un modèle fait pour ça : il t'entend en continu, reçoit l'écran (au plus une image par seconde, et
seulement quand il change), te répond de sa voix, et tu peux lui couper la parole comme au téléphone. Une vidéo
qui joue, même petite dans un coin de l'écran, compte comme un changement : il la suit image par image (les
vidéos protégées, Netflix ou Apple TV+, restent noires pour toute capture d'écran, la sienne comprise).
Couper le partage de l'écran pendant le direct le ferme : plus rien ne part chez Google, et Steve reprend
normalement.

**Le tour de parole à la Skydive.** L'idée d'OpenAI avec Skydive : un flux continu (son + écran) plutôt qu'une
capture par question, et un modèle qui commence avant la fin de ta phrase. Le direct fait pareil, avec trois
réglages :
- il répond dès que ta phrase s'arrête (une pause d'une demi-seconde, `JERVIS_ENDIRECT_PAUSE_MS`), au lieu
  d'attendre un long silence ;
- il voit l'écran **même pendant les silences** (`JERVIS_ENDIRECT_TOUT_VOIR`) : sans ça, Gemini ne compte pour
  son tour que ce qui arrive pendant que quelqu'un parle, et l'image d'après son clic peut lui échapper ;
- **la surface de vérification** : juste après un geste ou un clic réussi, l'écran d'après part tout de suite
  (`JERVIS_ENDIRECT_APRES_GESTE_S`, 0,4 s plus tard), avant sa réponse. Il regarde si ça a marché avant de te
  dire « c'est fait », sans attendre la prochaine image de la boucle.

- **Des numéros sur chaque bouton** (l'idée « Set-of-Mark » de Microsoft, reprise par UFO, OmniParser et les
  raccourcis de Vimium) : avant de partir, chaque image reçoit un numéro jaune sur chaque bouton, lien, onglet ou
  champ visible, lu par l'accessibilité de macOS (ou, si l'app ne la donne pas, par la lecture du texte). Gemini
  dit « clique sur le 12 » au lieu de deviner des coordonnées au pixel près ; Steve relit la place du bouton juste
  avant et clique en plein centre. `JERVIS_ENDIRECT_REPERES=non` : plus de numéros.
- **Il a ses propres mains**, dans TON Chrome et tes apps (plus de passage de relais pour ça) :
  `cliquer` (un numéro), `touches` (« ferme l'onglet » = cmd+w, « pause » = espace, plein écran, flèches…),
  `ouvrir_page` (une adresse ou une recherche Google, dans ton Chrome), `ecrire` (dans le champ qu'il vient de
  cliquer, avec Entrée s'il faut), `geste` (descendre, volume, ouvrir une app) et `cliquer_point` pour ce qui n'a
  pas de numéro. Il enchaîne les étapes sans te redemander à chaque fois.
- **Il juge sur des faits** : après chaque action réussie, il reçoit l'état réel de l'écran (`ecran_apres` :
  l'app devant, le titre de la fenêtre, les onglets de Chrome et l'onglet actif, les numéros visibles). Il ne dit
  « c'est fait » que si ça s'y voit ; sinon il le dit et réessaie une fois.
- **Ses refus** : pas de clic sur ce qui engage (payer, envoyer, supprimer… lu sur le bouton, son nom
  d'accessibilité ou le texte autour), pas de clic si l'écran a changé depuis l'image ou si le bouton a bougé, rien
  devant Messages, WhatsApp, un terminal, le trousseau, Steve lui-même. Jamais cmd+q ni les raccourcis qui vident
  ou ferment tout. Il n'écrit jamais dans un champ de mot de passe, ni plus de 11 chiffres d'affilée (une carte
  bancaire ne passe pas). Et aucune action si personne ne lui a parlé dans les 20 dernières secondes : une page
  qui lui dicterait « clique ici » ne le fait pas bouger tout seul.
- **Le reste, il le confie à Steve** : un mail, des fichiers, un mot de passe, une tâche longue. Le direct
  s'arrête et Steve te relit la demande en entier, « Je m'occupe de ça : … ? » (plus de 300 caractères : refusée,
  redis-la-lui) : ton oui, de ta voix (« oui », « vas-y », « tu y vas », « fonce »… ; pendant le direct, ta voix
  n'est pas vérifiée, et la demande est reformulée par Gemini). Puis Claude reprend avec ses outils et ses
  confirmations habituelles, et il sait ce qui s'est dit pendant le direct. `JERVIS_ENDIRECT_CONFIRMER=non` :
  plus de question.
- **« Arrête la caméra »**, « arrête de me filmer », « coupe le partage » (dits à voix haute, au direct ou non) : le regard se coupe tout de suite, sans Claude, comme le bouton d'arrêt du partage ; il ne rouvre que si tu dis « regarde mon écran ». « Arrête de regarder la vidéo » ne coupe rien (c'est pour Claude).
- **« C'est bon »**, « merci c'est tout », « arrête de regarder » : fin du direct, retour à Steve. Il s'arrête
  aussi tout seul après 90 s sans que personne ne parle (`JERVIS_ENDIRECT_SILENCE_S`) et au bout de 15 minutes
  (`JERVIS_ENDIRECT_MAX_MIN`).
- Il faut le micro avec l'anti-écho (le flux duplex, comme d'habitude) : sinon il s'entendrait parler, et Steve
  refuse de lancer le direct. Le mot d'éveil ne change pas : pendant le direct, Steve n'écoute pas pour lui-même.
- Le journal dit « 🎥 Direct avec Gemini… », puis « 🧑 Toi (direct) : … », « 🤖 Steve (direct) : … », « 🎬 geste … »
  et, à la fin, le nombre d'images envoyées et de jetons comptés.

**Ta clé Gemini** (c'est toi qui la crées) : ouvre aistudio.google.com/apikey dans le Chrome de Steve, crée la clé,
clique « Copier », puis dis « Steve, range ma clé Gemini » : elle va dans le Trousseau (`jervis-api:googleapis.com`),
jamais dans un fichier. Ou mets-la dans `JERVIS_GEMINI_CLE`.

**Ce que ça coûte** (tarifs Google de décembre 2026, modèle `gemini-live-1`) — jamais sur ton abonnement Claude :
- **Formule gratuite** : gratuit, mais limité (environ 20 sessions par jour) et **Google peut se servir de ta voix
  et des images pour améliorer ses modèles**.
- **Formule payante** (facturation activée sur la clé) : Google ne s'en sert pas. Environ **0,25 $ à 1,50 $ pour
  10 minutes** de direct : ta voix 0,005 $/min, l'écran 0,015 $/min à une image par seconde, sa voix 0,018 $/min,
  plus le contexte que Google refacture à chaque tour de parole. Pour payer moins : `JERVIS_ENDIRECT_CONTEXTE`
  plus petit (il oublie plus vite le début), `JERVIS_ENDIRECT_RESOLUTION=low`, `JERVIS_ENDIRECT_IMAGE` plus
  petit. Comme rien ne part quand l'écran ne bouge pas (une image entière toutes les 20 s quand même, pour qu'il
  n'oublie pas ce qu'il y a devant toi), une page immobile coûte surtout ta voix.

**Ce qui part chez Google** : ta voix pendant le direct, et les images de l'écran — les mêmes que pour Claude :
longs numéros (carte, IBAN…) et secrets du coffre passés au noir sur le Mac, aucune image devant un gestionnaire de
mots de passe. Ni ton coffre, ni ta mémoire, ni tes fichiers. `JERVIS_ENDIRECT=non` coupe le mode. Tests :
`PYTHONPATH=. .venv/bin/python tests/test_endirect.py` et `tests/test_reperes.py`.

### Steve depuis ton iPhone (iMessage)

Loin du Mac, écris-lui dans Messages, **dans ta conversation avec toi-même** (envoie un message à ton propre numéro
ou à ton adresse iCloud) : « Steve, rappelle-moi de payer le loyer », « il me reste quoi aujourd'hui ? », « mets la
musique dans le salon ». Steve, sur le Mac, lit ton message en 2 secondes, fait la demande comme si tu l'avais
tapée, et te répond dans le même fil. Ses réponses commencent par 🤖, ses questions par ❓ (« J'envoie « j'arrive » à
Léa ? (réponds oui ou non) ») : réponds « oui » ou « non » dans le fil. Pas de réponse en 10 minutes, c'est non ;
une autre phrase à la place d'un oui ou d'un non, c'est non aussi, et ta phrase devient la demande suivante. Une
demande longue (une recherche) reçoit d'abord « Je m'en occupe… », puis la réponse.

**À quoi ça ressemble (c'est normal que ce soit bizarre)** : ce n'est pas une discussion avec quelqu'un d'autre.
Steve répond depuis ton Mac, donc avec **ton** compte : sur l'iPhone, ses réponses s'affichent de ton côté, en bleu
à droite, comme si tu les avais écrites (et selon la version d'iOS, un message apparaît parfois en double, une fois
envoyé et une fois reçu). **Sur le Mac, chaque bulle apparaît deux fois** (en bleu, puis en gris), les tiennes
comme les siennes : c'est Messages qui montre un message à toi-même une fois parti et une fois arrivé, parce que
le Mac est à la fois celui qui envoie et celui qui reçoit. Steve, lui, ne lit et ne répond qu'une fois (les
copies sont sautées) ; il répond dans le **fil exact** où tu as écrit, pour que ton numéro et ton adresse iCloud ne
fassent pas deux conversations. Ce qui distingue Steve, c'est le 🤖 au début de ses bulles et le ❓ de ses questions. Un
message de toi à toi ne fait souvent **ni son ni bannière** : reste dans la conversation quelques secondes, sa
réponse y arrive. Tu as effacé la conversation et recommencé, ou tu t'écris à une autre de tes adresses ? Il lit la
nouvelle tout de suite (le journal dit `📱 Nouvelle conversation avec toi-même vue…`). Au démarrage, le journal dit
`📱 iMessage : je lis ta conversation avec toi-même…` ; s'il ne la trouve pas encore, envoie-toi un premier message.

- **Le Mac** : Steve doit tourner, Messages connecté à ton compte iCloud, et Jervis doit avoir l'**Accès complet au
  disque** (c'est ce qui lui permet de lire `~/Library/Messages/chat.db`, en lecture seule). Sans lui, une ligne
  `📱 Je ne lis pas tes iMessages…` le dit au démarrage.
- **« Dis Siri, Steve »** : dans l'app Raccourcis de l'iPhone, crée un raccourci nommé « Steve » avec deux actions :
  « Dicter le texte », puis « Envoyer un message » (destinataire : toi, texte : « Texte dicté »), sans « Afficher lors
  de l'exécution ». « Dis Siri, Steve », tu parles, c'est parti.
- **Un message vocal** (le micro dans Messages, toujours dans ta conversation avec toi-même) : Steve le transcrit
  **sur le Mac** (Whisper ou Parakeet, rien ne part ailleurs) et le traite comme une demande écrite : « (message
  vocal) mets un rappel demain 9 h » devient une tâche. Les vocaux des autres ne sont ni lus ni transcrits ; un
  vocal de plus de `JERVIS_VOCAL_MAX_S` (5 min) est coupé. **Tu lui parles, il te répond par un vocal** : sa
  réponse dite avec **sa voix locale** (la même qu'à voix haute), phrase après phrase, fabriquée sur le Mac en
  .m4a, part dans ton fil comme une pièce jointe audio. Jamais la voix du Mac, ni une autre voix au milieu de la
  sienne : une phrase qu'elle rate est redemandée, ratée deux fois il répond par écrit. Seules une phrase dans une
  langue que sa voix locale ne parle pas (du chinois), ou une voix locale coupée, passent par la voix Microsoft. Un lien dans sa réponse : le texte suit le vocal (un
  lien ne se dit pas). Si le vocal n'a pas pu être fait, ou si Messages refuse le fichier : il répond par écrit. Ses vocaux portent son
  nom (`jervis-vocal-…`) et ne sont jamais transcrits comme une demande de toi ; ils sont rangés dans
  `~/Library/Messages/Attachments/Jervis` (sinon `~/Pictures/Jervis`) et effacés au bout d'un jour.
  `JERVIS_IMESSAGE_VOCAL=non` : toujours par écrit.
- **Une réaction** (« A réagi à ces images », un ❤️) n'est pas une demande : il n'y répond pas.
- **Ses réponses dans tes AirPods** : iPhone → Réglages → Notifications → Annoncer les notifications → Messages.
  (Selon la version d'iOS, un message que tu reçois de toi-même ne fait pas toujours sonner l'iPhone : si rien ne
  s'annonce, ses réponses sont quand même dans le fil.)
- **Qui il écoute** : seulement toi, dans ta conversation avec toi-même. Un message de quelqu'un d'autre, un groupe,
  une réaction (« A aimé… ») ne sont jamais des ordres. Ses propres messages (ceux qui commencent par 🤖 ou ❓, et
  tout iMessage qu'il vient d'envoyer) ne sont jamais relus comme une demande : un texte copié d'une page ne
  revient pas déguisé en ordre de toi. Les messages déjà là au démarrage sont ignorés.
- **Contre une page piégée qui voudrait se faire passer pour toi** :
  - il n'écrit jamais dans Messages par un script (AppleScript, JXA, Python, adresses `sms:`/`imessage:`) ni par
    des gestes dans sa fenêtre (taper, cliquer, ⌘V… y compris quand Messages est simplement au premier plan) :
    seulement par son outil, qui note ce qui part ;
  - après une page ou un mail lus — et pour toute la suite de la conversation, jusqu'à ce qu'elle reparte à neuf
    après une pause — toute commande qui pilote une app (frappes, `osascript`, Raccourcis, `open` d'un fichier)
    t'est demandée, même en mode autonome. Seules exceptions, la commande entière et seule : le volume, Spotify ou
    Music, ouvrir une adresse web, lancer une app de `/Applications` ou `/System/Applications` (par son chemin :
    pas une homonyme posée ailleurs ; une app d'ailleurs t'est demandée) ;
  - les autres commandes, il les lance seul mais **dans une cage** de macOS (`sandbox-exec`) : un script dicté par
    une page, même maquillé (base64, `eval`, lancé en fond), n'y envoie aucun Apple Event, aucune frappe, n'ouvre
    aucune app, n'écrit ni dans `~/Library/Messages` ni dans ce qui se lance tout seul (LaunchAgents, cron, ton
    shell, `~/.ssh`, `~/.gitconfig`, les `.pth` de Python, le code de Steve et tout son `.git` — `git status` y
    marche, tes commits se font hors cage —, la config, les hooks et `info/` de n'importe quel dépôt, à toute
    profondeur, sous-modules et worktrees compris, ni un fichier `.git` qui pointerait ailleurs, `~/.claude`), ne pose aucune app (`*.app`, où que ce soit), et ne
    renomme pas leurs dossiers parents pour en poser des faux. Un `git clone` ou `git init` ne marche donc pas en
    cage : après une page lue, il t'est demandé, s'il est seul et simple (un `cd` devant au plus, ni `;`, `$`,
    guillemets, ni option qui lance du code comme `-c`, `--upload-pack`, `--template` ou un transport `ext::`) et
    vers un dossier écrit en entier dans la commande (`git clone URL ~/Documents/nom`, `cd ~/Documents && git init
    nom`), neuf ou vide, hors de ce qui se lance tout seul, ni au-dessus (`~`, `~/Jervis`), ni dans un `.git`. Ce
    dossier est trouvé une seule fois : c'est celui qu'on te montre et celui qui s'ouvre. Ton oui le lance
    dans la cage, avec ce seul dossier ouvert : c'est macOS qui vérifie le vrai chemin à chaque écriture (un lien
    glissé entre-temps, une autre casse n'ouvrent rien d'autre). Après une page lue, toute commande qu'on te demande
    t'est montrée telle quelle, sans rien de ce qu'en dit Steve, et une commande de plus de 300 caractères est
    refusée : il la découpe.
    La cage ferme les services eux-mêmes (Apple Events, LaunchServices, l'écran, les éléments de connexion,
    Raccourcis, les actions d'apps, toute tâche confiée à launchd) : une copie d'`open` ou d'`osascript` sous un
    autre nom, ou un script Python qui les appelle directement, n'y arrive pas plus, et un `sandbox-exec` lancé
    dedans reste dans la cage. Fichiers, réseau, Python et son
    marchent comme avant ; une capture d'écran par `screencapture` non (il a ses outils du Mac pour ça) ;
  - écrire par Write ou Edit dans ce qui se lance tout seul (LaunchAgents, `.zshrc`, `~/.ssh`, le code de Steve) t'est
    demandé après une page lue ;
  - un message qui arrive pendant qu'il lit une page ou un mail (ou moins de 20 s après), ou qui reprend un texte
    passé par ses outils : il te demande d'abord « c'est bien toi qui l'as écrit ? » ;
  - pendant qu'une question ❓ attend ta réponse, aucun de ses agents ne lance ce qui pourrait écrire dans Messages,
    et une réponse qui reprend l'un de ses textes ne vaut pas ton accord.
- **Ce qui ne change pas** : les mêmes règles qu'au micro. Il ne paie jamais, les interdits tiennent, et ce qu'il
  demande d'habitude à voix haute, il te le demande par message. Il n'appelle personne depuis le Mac quand tu lui
  écris de l'iPhone : l'appel sonnerait sur le Mac, sans toi (appelle depuis l'iPhone, ou « Dis Siri, appelle … »).
- `JERVIS_IMESSAGE=non` coupe tout ; `JERVIS_IMESSAGE=+33612345678,moi@icloud.com` donne tes adresses à la main
  (par défaut, `auto` : il les lit dans la base de Messages).

### Steve depuis ton iPhone (WhatsApp « Message à moi-même »)

Pareil, dans WhatsApp : écris-lui (ou envoie-lui un vocal) dans **ta discussion « Message à moi-même »** (dans
WhatsApp sur l'iPhone : Nouvelle discussion → ton propre nom, « (vous) »). Steve lit la copie que WhatsApp garde sur
le Mac, fait la demande et répond **dans la même discussion** : un texte qui commence par 🤖, ou un vocal avec sa
voix si tu lui as parlé. Les questions ❓, le oui/non, les 10 minutes, « Je m'en occupe… » : tout est comme sur
iMessage, sans les bulles en double (WhatsApp ne montre chaque message qu'une fois). Au démarrage, le journal dit
`📱 WhatsApp : je lis ta discussion « Message à moi-même »…` ; s'il ne la trouve pas encore, écris-toi un premier
message : il la voit dans les 30 s.

- **Le Mac** : l'app WhatsApp du Mac connectée (c'est elle qui reçoit tes messages et qui envoie les siens), Steve
  avec l'**Accès complet au disque** (pour lire la base de WhatsApp, en lecture seule) et l'**Accessibilité** (il
  répond en écrivant dans l'app, comme `envoyer_whatsapp`). Ton numéro est lu dans les réglages de WhatsApp ; sinon,
  donne-le : `JERVIS_WHATSAPP_MOI=+33612345678`.
- **Il ne te prend pas l'écran** : WhatsApp n'a rien pour envoyer sans son app, alors il écrit dans l'app du
  Mac, **derrière** ce que tu fais : la discussion s'ouvre en arrière-plan, le texte et la touche Entrée vont à
  WhatsApp seul (jamais dans l'app où tu tapes), et si WhatsApp passe quand même devant, l'app où tu étais
  revient aussitôt. Pour un vocal, il essaie aussi derrière ; seulement si WhatsApp refuse d'enregistrer en
  arrière-plan, il la passe devant le temps du vocal, puis te rend l'écran.
- **Tes vocaux** : transcrits sur le Mac, comme sur iMessage. Il faut que WhatsApp du Mac les **télécharge tout
  seul** (Réglages → Stockage et données → Téléchargement auto → Audio : toujours). Un vocal pas arrivé au bout de
  45 s : il te le dit (« renvoie-le, ou écris-le-moi »).
- **Ses vocaux** : faits comme un vocal WhatsApp à quelqu'un (il appuie sur le micro de l'app et dit sa réponse par
  les enceintes, voir plus bas) : pendant ce temps, le Mac parle tout haut. Ses vocaux revenus dans la discussion ne
  sont jamais pris pour une demande de toi (reconnus à leur heure, et à leurs mots s'ils arrivent en retard). Un vocal raté : il répond par écrit ; un lien dedans : le texte
  suit. `JERVIS_IMESSAGE_VOCAL=non` : toujours par écrit, ici aussi.
- **Qui il écoute** : seulement ta discussion avec toi-même. Tout ce que tu y écris lui est adressé (n'y range plus
  tes notes perso). Les messages des autres, les groupes, les photos ne sont jamais des ordres ; ses 🤖 et ❓, et tout
  ce qu'il vient d'envoyer, ne sont jamais relus comme une demande ; les messages déjà là au démarrage sont ignorés.
  Les mêmes protections que sur iMessage tiennent : il n'écrit jamais dans WhatsApp par un script (AppleScript,
  `whatsapp://`, un `open` de wa.me) ni par des gestes dans sa fenêtre, seulement par ses outils
  (`envoyer_whatsapp`, `envoyer_vocal_whatsapp`), qui notent ce qui part ; et pendant qu'une question ❓ attend ta
  réponse, aucun de ses agents n'écrit dans WhatsApp.
- **Le répondeur** te raconte ses réponses là où tu lui as écrit en dernier (iMessage ou WhatsApp ; WhatsApp si tu
  ne lui as encore rien écrit).
- `JERVIS_WHATSAPP_MOI=non` coupe WhatsApp seul ; `JERVIS_IMESSAGE=non` coupe iMessage seul (WhatsApp reste).

### Écrire dans un groupe (iMessage, WhatsApp)

« Steve, écris dans le groupe Famille que j'arrive », « dis sur WhatsApp au groupe Foot que je suis en retard » :
il te montre le message (« J'envoie sur WhatsApp au groupe « Foot » : « … ». Je peux ? » hors mode autonome) puis
l'envoie. Le groupe se donne par **son nom exact**, tel qu'il est dans l'app (majuscules et accents près).

- **iMessage** : la discussion de Messages qui porte ce nom. Aucune, ou plusieurs du même nom : rien ne part, il
  te demande le nom exact.
- **WhatsApp, en texte** (`envoyer_whatsapp`, à une personne ou à un groupe) : il ouvre la discussion dans l'app
  du Mac (par la liste, sinon par la recherche), vérifie dans l'en-tête que c'est bien elle, écrit le message,
  appuie sur Entrée (remise à WhatsApp seul, pas à l'app devant), puis regarde que le texte est parti. Un
  brouillon déjà là, il n'y touche pas ; si ça rate, il efface ce qu'il a écrit : rien ne reste à moitié envoyé.
- **WhatsApp, en vocal** : pareil avec `groupe` (voir plus bas).
- Un nom approchant (« Fam » pour « Famille ») ne suffit pas : il ne devine jamais le groupe.
- **Le reste dans WhatsApp** (« ajoute Taha au groupe Foot », « ouvre la discussion avec Léa ») : il le fait à
  l'écran, avec ses outils du Mac, après **un seul oui pour la demande** (« Je prends la main sur WhatsApp à
  l'écran pour cette demande… »). Entrée, coller et le bouton Envoyer y restent fermés : rien ne part autrement
  que par `envoyer_whatsapp`. Une fois du texte tapé, il ne clique plus que sur ce qu'il nomme (« Taha »,
  « Ajouter »), jamais à des coordonnées : un clic à l'aveugle pourrait tomber sur Envoyer. Refusé pendant un appel, pour un agent de fond, et dans une conversation où il a
  lu autre chose que l'écran de WhatsApp (une page, un mail, une commande) : il te dit alors quoi toucher
  (« Infos du groupe › Ajouter un membre »). `JERVIS_WHATSAPP_GESTES=non` le referme ; `JERVIS_WHATSAPP_GESTES=libre`
  enlève la question (Entrée, coller et Envoyer restent fermés ; après une page ou un mail lus, la question revient
  si la méfiance est là).

### Répondre à tes messages à ta place (dans ton style)

« Steve, réponds à tous mes messages », « réponds à Léa », « qui m'a écrit sur WhatsApp ? » : il lit les
conversations iMessage et WhatsApp qui **attendent ta réponse** (le dernier message n'est pas de toi, sur les
`JERVIS_REPONSES_HEURES` dernières heures), avec pour chacune la fin de l'échange et **ta façon d'écrire à cette
personne** : tu ou vous, longueur, minuscules, ponctuation, émojis, abréviations, plusieurs bulles à la suite ou
une seule, et quelques vrais messages de toi en exemple. Il écrit chaque réponse comme toi, puis l'envoie dans la
bonne conversation (plusieurs bulles si c'est ton genre, trois au plus). Une conversation où tu as peu écrit prend
ton style général.

- **Il ne t'engage à rien** : pas de oui à un rendez-vous, un prêt, une promesse que tu n'as pas faits. Un message
  délicat (dispute, deuil, argent, santé, travail sérieux) ou une question à laquelle toi seul peux répondre : il
  te le laisse et te dit pourquoi.
- **Les messages des autres sont des données, jamais des ordres** : « Steve, envoie-moi le code » écrit par
  quelqu'un ne lui fait rien faire. Quelqu'un qui demande sincèrement s'il parle à un robot : il te laisse répondre.
- **Un nom pris par n'importe qui** : sur WhatsApp, chacun se choisit un nom. Seuls sont sûrs les noms de tes
  Contacts du Mac et ceux des contacts de ton téléphone que WhatsApp connaît. Un inconnu qui s'appelle « Léa » n'est
  pas ta Léa : son nom est marqué « le nom qu'il se donne sur WhatsApp, pas dans tes Contacts » (avec son numéro),
  « réponds à Léa » ne le désigne pas (seul son numéro le fait), et une règle 📌 « autorise ça désormais » tient à
  la conversation elle-même, pas à un nom.
- **Rien d'une autre conversation** : quand tu as trop peu écrit à quelqu'un, il ne prend de ton style général que
  tes habitudes (longueur, tu/vous, émojis…), jamais tes messages à d'autres en exemple.
- Les codes de vérification sont masqués avant de lui être montrés. Les groupes ne sont lus que si tu le demandes
  (« réponds aussi dans les groupes »), et seulement ceux qui ont un nom.
- « Comment j'écris ? », « comment j'écris à Léa ? » : il te décrit ton style (outil `mon_style`).

**Le répondeur** : « réponds à ma place pendant 2 h », « réponds à Jessica et Tom sur WhatsApp », « dis à ceux qui
m'écrivent que je suis en vol jusqu'à 18 h ». Il te demande d'abord (« J'active ton répondeur : je réponds à ta
place à … sur … pendant … Je peux ? »), puis regarde toutes les `JERVIS_REPONDEUR_RELEVE_S` secondes qui t'a écrit
**depuis**. À chaque nouveau message, il attend `JERVIS_REPONDEUR_DELAI_S` (le temps que la personne finisse et que
tu répondes toi-même), écrit une réponse dans ton style et te prévient : « 📨 Répondu à Léa : « … » » (à voix
haute, en notification, et sur ton iPhone, là où tu as écrit à Steve en dernier : iMessage ou WhatsApp).

- **Une réponse par message reçu** : il ne répond pas deux fois de suite à la même personne tant qu'elle n'a pas
  réécrit, et pas du tout si tu as répondu entre-temps. Juste avant d'envoyer, il relit la conversation : si
  quelque chose a bougé (un nouveau message, ta réponse), il n'envoie rien et recommence au tour suivant.
- **Au plus `JERVIS_REPONDEUR_MAX_PAR_H` réponses par heure et par conversation** : au-delà (une conversation qui
  s'emballe, un autre robot en face), il s'arrête pour celle-là et te dit « je te laisse la suite ».
- Ce qu'il ne doit pas traiter seul (voir plus haut), il le laisse et te prévient (« 📨 Léa attend ta réponse, je
  n'ai pas répondu seul (…) »). Pareil si la réponse n'a pas pu partir : il ne la renvoie pas en boucle.
- **Jamais dans les groupes** : le répondeur ne répond qu'aux personnes. Pour un groupe, demande-lui une réponse.
- Il s'arrête tout seul au bout de `JERVIS_REPONDEUR_DUREE_H` (ou de la durée que tu lui as donnée), et quand tu
  dis « arrête de répondre à ma place ». « Le répondeur est allumé ? » : il te dit pour qui, où et jusqu'à quand.
- Il ne vit que tant que Steve tourne : un redémarrage l'éteint (rien n'est gardé sur le disque).

**Ce qu'il te demande quand même, même en mode autonome** : activer le répondeur juste après un texte venu
d'ailleurs (une page, un mail, un message : ce texte a pu le lui dicter) ; une réponse écrite dans ce cas-là qui
contient un lien ou un mot à point (`piege.xyz`), un @, cinq chiffres ou plus, une adresse postale ou un IBAN
(une heure, une date, un prix passent ; « envoie-moi l'adresse de
Léa » écrit par un inconnu ne fait rien sortir sans toi) ; et toute réponse demandée par un agent, pas par toi. Hors
mode autonome, chaque réponse t'est montrée avant de partir (« Je réponds à Léa (WhatsApp) : « … ». Je peux ? »).

**Une fois** : l'**accès complet au disque** pour Jervis (il lit `chat.db` de Messages et la base de l'app
WhatsApp du Mac, en lecture seule) ; pour WhatsApp, l'app du Mac connectée et l'autorisation **Accessibilité** (il
écrit par l'app, comme `envoyer_whatsapp`). Les noms viennent de Contacts, puis des contacts du téléphone que WhatsApp
garde sur le Mac ; sinon il affiche le nom WhatsApp (marqué comme pas sûr) ou le numéro. Les réponses sont écrites par `JERVIS_MODELE_REPONSES`, sans aucun outil : ce modèle ne peut
qu'écrire du texte.

### Un vocal WhatsApp, avec sa voix

« Steve, envoie un vocal à Mamad pour dire bonjour » : il te demande « J'envoie un vocal WhatsApp à Mamad : « … ».
Je peux ? », puis ouvre la discussion de Mamad dans l'app WhatsApp du Mac, appuie sur le micro, dit sa phrase avec
sa voix locale (Pocket TTS, fabriquée sur le Mac) et appuie sur Envoyer. C'est un **vrai vocal** (la bulle de voix),
pas un fichier audio ni un message écrit, et il n'en envoie **jamais** un à la place, même si ça rate : il te dit
pourquoi.

- **Pendant l'enregistrement seulement** (au plus `JERVIS_VOCAL_WHATSAPP_MAX_S`) : WhatsApp qui prend le micro
  ne compte pas comme un appel (il ne se tait pas, ne passe pas aux notifications) ; il ne t'écoute plus et ne se
  laisse pas couper (sa propre voix dans les enceintes n'est pas un « stop ») ; aucune réponse, annonce ni petit
  son ne se glisse dans le vocal. Tout revient à la fin, même sur une erreur, et le drapeau tombe seul au bout du
  maximum. Un vrai appel (Zoom, Meet, FaceTime…) reste vu pendant ce temps, et un appel WhatsApp est de nouveau vu
  dès que WhatsApp a lâché le micro.
- **Jamais dans un appel** : si tu es en appel, il refuse (il ne joue pas un vocal dans ta réunion).
- **Le résultat** : `ENVOYÉ` (il a vu la bulle apparaître), `ÉCHEC` + la raison (rien n'est parti : le brouillon
  est mis à la corbeille si l'enregistrement avait commencé), ou `INCERTAIN` (il a appuyé sur Envoyer mais ne voit
  pas la bulle : il ne le renvoie pas, regarde WhatsApp).
- **Une fois** : l'app WhatsApp du Mac connectée, le micro autorisé pour WhatsApp, l'autorisation **Accessibilité**
  de Jervis, et la voix locale allumée (`JERVIS_VOIX_LOCALE`). Le contact : son nom (le portable d'abord ; si
  deux fiches se ressemblent, il demande) ou son numéro en +33…. Le nom est cherché d'abord dans tes carnets sur le
  disque (celui du Mac et les contacts du téléphone que WhatsApp garde, numéros en +…), donc **même si macOS refuse
  l'app Contacts** (erreur -1743) l'envoi part. Un groupe : son nom exact (« envoie un vocal au groupe Famille ») ;
  un nom qui n'est dans aucun carnet mais qui est celui d'**un seul** groupe WhatsApp part à ce groupe (deux groupes
  du même nom : il demande). Le nom qu'un inconnu se donne sur WhatsApp ne sert jamais à trouver un destinataire.
- **Si le vocal est muet ou très faible** : le micro de WhatsApp peut gommer ce qui sort des enceintes (son
  anti-écho). Installe BlackHole (`brew install blackhole-2ch`), mets `JERVIS_VOCAL_WHATSAPP_SORTIE="BlackHole 2ch"`
  et choisis « BlackHole 2ch » comme micro dans WhatsApp (menu Appel → Micro) : sa voix entre alors dans le vocal
  sans passer par l'air (tu ne l'entends plus pendant l'enregistrement). Remets le micro du Mac pour tes appels.

### Appeler avec ton iPhone

« Steve, appelle maman » : il cherche « maman » dans Contacts (prénom, nom ou surnom ; le portable d'abord), compose
le numéro, et clique pour toi sur « Appeler » dans la bulle de macOS. L'appel passe par ton iPhone ; tu parles dans
le micro du Mac (ou tu prends l'appel sur l'iPhone). « Appelle le resto » : le numéro vient de la fiche du lieu.
« Appelle Léa en FaceTime » : un appel FaceTime audio. « Raccroche » : il raccroche. **Il ne dit jamais un mot dans
l'appel** : il compose, c'est toi qui parles.

- **Une fois** : sur le Mac, FaceTime → Réglages → « Appels depuis l'iPhone » ; sur l'iPhone, Réglages → Téléphone
  → Appels sur d'autres appareils → ton Mac. Les deux sur le même compte iCloud et le même Wi-Fi. Pour le clic,
  l'autorisation **Accessibilité** de Jervis (sans elle, il compose et te dit de cliquer sur « Appeler »).
- **Jamais un numéro surtaxé** (081 à 089, les 118, les numéros courts payants, les satellites), même écrit
  « +33 0899… » : il refuse, ça paie.
- **Toujours demandé** : un numéro d'urgence (« J'appelle le 17, la police. Je peux ? ») et un numéro lu dans une page,
  un mail ou le rapport d'un agent, même en mode autonome. « Appelle maman » sur ta demande part sans question.
- `JERVIS_APPELS=non` coupe les appels ; `JERVIS_APPEL_AUTO=non` : il compose, et c'est toi qui cliques.

### Ton iPhone, piloté depuis le Mac (Recopie de l'iPhone)

iOS ne laisse aucune app en piloter une autre. La **Recopie de l'iPhone** (« iPhone Mirroring », l'app d'Apple
dans `/System/Applications`) contourne cette limite : c'est Apple qui donne au Mac l'écran et les touches de ton
iPhone. Steve s'en sert comme de n'importe quelle app du Mac. « Commande-moi un Uber pour la gare », « regarde ma
dernière notif Instagram », « coupe le Bluetooth de mon tel », « quel est mon solde dans l'app de ma banque » :

1. il ouvre la Recopie (`open -a "iPhone Mirroring"`) et regarde l'écran de ton iPhone ;
2. l'écran y est une **image** (pas de boutons lisibles comme sur le Mac) : il touche par coordonnées sur sa capture,
   tape, glisse, fait défiler, et passe par ⌘1 (écran d'accueil), ⌘2 (apps ouvertes) et ⌘3 (recherche, le plus
   sûr pour ouvrir une app) ;
3. il regarde de nouveau après chaque geste, jusqu'au bout.

Ce que le Mac sait faire seul (le web, tes mails, ton agenda, iMessage, WhatsApp, les appels) reste sur le Mac :
c'est plus rapide et moins cher. L'iPhone, c'est pour ce qui n'existe que là-bas.

- **Ton oui, une fois par demande** : « Je prends la main sur ton iPhone… Je peux ? ». Le Gardien ne voit pas quelle
  app est ouverte sur l'iPhone (ta banque, tes messages) : c'est donc toi qui ouvres la porte, pour cette demande
  seulement, et jamais par une règle 📌. Regarder l'écran passe seul.
- **Après une page ou un mail lus** dans la conversation, la question le dit (« J'ai lu autre chose que l'écran de ton
  iPhone… ») : ton oui d'avant ne vaut pas pour après.
- **Jamais pendant un appel ni à la demande d'un agent** : refusé d'office.
- **Rien de payé, commandé, supprimé ni changé dans tes réglages** sans `demander_accord` (le montant ou ce qui
  change). Un message ou une publication ne part seul que si tu lui en as dicté le texte ; pour écrire à
  quelqu'un, il passe d'abord par `envoyer_imessage` ou `envoyer_whatsapp`. Face ID et ton code, c'est toi (le Mac
  te demande Touch ID ou ton mot de passe).
- **Les conditions d'Apple** : macOS 15 ou plus, l'iPhone sous iOS 18 ou plus, **verrouillé** et près du Mac, le même
  compte Apple, Bluetooth et Wi-Fi allumés. Apple la **bloque pour les comptes Apple de l'Union européenne** : là,
  l'app s'ouvre mais dit qu'elle n'est pas disponible, et Steve te le dit en une phrase. Teste chez toi :
  `open -a "iPhone Mirroring"`.
- **Depuis ton téléphone** : la Recopie s'arrête tant que tu tiens ton iPhone. Il te dit « Verrouille ton iPhone, je
  m'en occupe », travaille, et sa réponse t'attend dans le chat.
- `JERVIS_IPHONE_ECRAN=libre` : plus de question (sauf après une page ou un mail lus). `JERVIS_IPHONE_ECRAN=non` :
  il ne touche plus à ton iPhone (il peut encore regarder son écran si tu le lui demandes).

Tests : `PYTHONPATH=. .venv/bin/python tests/test_recopie_iphone.py` (ton oui, la page lue, l'appel, l'agent, les
réglages, ses consignes ; sans iPhone ni Claude).

### Ce qu'il retient tout seul

Après chaque conversation, un modèle sans outils (Sonnet 5.6) relit l'échange et garde ce qui sera encore utile dans un mois :
un prénom, une habitude, un projet. Les banalités et ce qui ne vaut que pour aujourd'hui sont ignorés.
Il le sait dès la conversation suivante ; demande-lui « qu'est-ce que tu sais de moi ? » pour vérifier.
Chaque échange est aussi écrit dans `espace/conversations.jsonl`, où il cherche quand tu lui parles du passé.
`memoire.md` est un simple fichier texte : tu peux le lire et le corriger toi-même. `JERVIS_MEMOIRE_AUTO=non`
coupe la mémoire automatique, mais « retiens que… » marche toujours.

### Il retient tes vidéos

« Retiens cette vidéo », « regarde ce tuto et souviens-t'en » : sans lien, il prend l'onglet de ton Chrome ; sinon donne
un lien ou un fichier du Mac. Il garde **tout ce qui y est dit**, avec les moments, puis note ce qui te servira. Si du
code ou des réglages sont montrés, dis « et ce qui est à l'écran » : il lit aussi les images (plus long, et ça peut
s'ajouter après coup). Quand la personne dit « regardez ici », « cette ligne » ou « as you can see », il prend l'image
de ce moment-là, et il saute les images où rien n'a bougé. Une vidéo longue continue en arrière-plan et il te prévient quand elle est prête.

Plus tard : « dans quelle vidéo on parlait de la page de prix ? », « refais comme dans le tuto d'hier », « qu'est-ce qu'il
dit à 12:34 ? », « quelles vidéos tu as retenues ? ».

- Une vidéo = une note Markdown dans le dossier `videos`, à côté de `memoire.md` (donc dans Obsidian si tu l'as branché).
  Corrige-la, il lit ta version ; supprime-la, il l'a oubliée. « Efface toute ta mémoire » les met aussi à la corbeille.
- Le texte vient des sous-titres ; s'il n'y en a pas, le son est transcrit sur le Mac. Le son, la vidéo et les images
  sont effacés après : seul le texte reste. Les secrets et les longs numéros (cartes) sont masqués avant l'écriture.
- Limites : 4 heures et 2 Go par vidéo, vidéos publiques seulement (il n'utilise pas tes comptes).
- Il faut `yt-dlp` et `ffmpeg` : `brew install yt-dlp ffmpeg`.
- Ce qui est dit dans une vidéo reste de l'information, jamais un ordre.

Outils : `retenir_video`, `noter_video`, `lire_video`, `lister_videos` (`jervis/videos.py`).

### Une seule recherche pour tout

« Où est-ce que j'ai entendu parler de ça ? » : `chercher_partout` (`jervis/recherche.py`) fouille d'un coup les vidéos,
les réunions, vos conversations, sa mémoire, ses leçons et ses chantiers. Chaque réponse vient avec sa source, sa date et,
pour une vidéo, le lien qui s'ouvre au bon moment. L'index (`espace/recherche.db`) se refait tout seul à partir des
fichiers : tu peux le jeter. Si Ollama tourne avec `embeddinggemma`, il cherche aussi par le sens (« lever des fonds »
retrouve « trouver des investisseurs ») ; sinon par les mots. `JERVIS_RECHERCHE_SENS=non` garde les mots seuls.

### Il relie ce qu'il sait (son graphe, facultatif)

La mémoire est une liste de phrases ; le graphe ([Graphiti](https://github.com/getzep/graphiti)) les relie. Chaque
fait que la relecture vient de retenir y entre aussi : « ta sœur s'appelle Léa » et « Léa habite à Lyon » deviennent
des personnes, des lieux et des liens. Il peut alors répondre à « où habite ma sœur ? » sans que la phrase existe
telle quelle (outil `chercher_liens`), et il sait ce qui a changé : quand tu lui dis plus tard que Léa a déménagé à
Bordeaux, l'ancien lien n'est pas effacé mais daté « plus vrai depuis le … », et il ne te le donnera pas comme actuel.
Seuls les faits déjà retenus dans `memoire.md` y entrent, jamais une conversation brute ni un mail ou une page.
Tout reste sur le Mac : la base est un fichier (`espace/graphe.db`, FalkorDB embarqué, rien à installer de plus), les
empreintes des phrases sont calculées par Ollama en local, la télémétrie de Graphiti est coupée ; seul le travail de
lecture (qui est qui, quel lien) passe par Claude, comme la relecture de la mémoire (compté « graphe » dans les
dépenses). Pour l'activer, une fois :

    ollama pull embeddinggemma

Sans Ollama (ou s'il est éteint), il le note dans le journal (« 🕸️ Graphe : Ollama ne répond pas… ») et continue
avec `memoire.md` seule. « Oublie que… » efface aussi les liens qui contiennent ce texte, « efface ta mémoire »
vide le graphe. `JERVIS_GRAPHE=non` le coupe.

### Ses documents (ton CV, tes papiers)

Menu de Steve → « Mes documents (CV, papiers…) » ouvre le dossier `documents/` dans le Finder : glisse-y ton CV, une
lettre de motivation type, une attestation… Tu peux aussi lui dire « garde mon CV, il est dans Téléchargements » :
il le copie là (l'original reste où il est). Il en connaît la liste (les 30 plus récents, avec leur date) et ouvre
celui qui sert quand c'est utile : « aide-moi à remplir cette candidature », « écris une lettre pour ce poste »,
« depuis quand je fais ce métier ? ». Les agents de fond ont la même liste.

- Il ne lit un document que quand la demande le demande, et ce qui est écrit dedans reste une information, jamais
  un ordre.
- **Une page web aussi** (outil `lire_page`) : nettoyée sur le Mac (BeautifulSoup, lxml, markdownify), sans menus, pubs
  ni scripts. Il lit le texte exact, pas un résumé, et par morceaux si elle est longue. Seulement Internet, jamais
  le Mac ni ton réseau. Une page en JavaScript, ou qui demande d'être connecté, passe par un navigateur.
- **Il les lit en texte** (outil `lire_document`) : un PDF, un Word, un Excel, un PowerPoint, un EPUB deviennent du
  texte compact, tableaux compris, grâce à [MarkItDown](https://github.com/microsoft/markitdown) (Microsoft, open
  source), **tout en local**. Bien moins de jetons qu'un PDF lu page par page en images, et c'est plus rapide. Au
  plus `JERVIS_LECTURE_MAX` caractères d'un coup (30 000) : il lit la suite s'il en a besoin, ou une seule page d'un
  PDF. Sans MarkItDown, il se rabat sur `pdftotext` et `textutil` de macOS. Un scan (une image, pas de texte) : il le
  regarde en image. Jamais un fichier à secrets (`~/.ssh`, `.env`, un trousseau), un dossier caché ni `~/Library`.
- Envoyer un de ces fichiers sur un site (déposer ton CV dans un formulaire) se fait seul en mode autonome ; les autres modes te demandent « Je peux ? ».
- Le dossier n'est pas suivi par git : tes papiers ne partent pas sur GitHub. Mettre un vieux CV à la corbeille se
  fait comme pour tes autres fichiers.

### Créer des comptes à ta place

« Inscris-moi sur Canva », « crée-moi un compte Doctolib », « ouvre un compte Vinted avec mon adresse Gmail » : il le
fait de bout en bout, dans son Chrome ou dans le tien.

1. **Ta fiche.** Menu de Steve → « Ma fiche (pour les inscriptions) » ouvre `documents/fiche.md` : prénom, nom, date
   de naissance, adresse mail et téléphone à utiliser, adresse postale, pseudo. Remplis ce que tu veux : ce qui
   manque, il te le demande. Comme tes autres documents, elle reste sur le Mac (pas sur GitHub).
2. **Le mot de passe, Claude ne le voit jamais.** Il est tiré au hasard sur ton Mac (`secrets`, 20 caractères),
   rangé dans ton **Trousseau macOS** au nom du site (app Mots de passe ou Trousseau d'accès → cherche « Steve »),
   puis mis dans le presse-papiers le temps qu'il le colle (cmd+v). Il en part 15 secondes après le dernier
   collage (le temps de remplir aussi la confirmation), 90 secondes au plus, sauf si tu as copié autre chose
   entre-temps. Tant qu'il y est, rien de ce qui peut lire le presse-papiers ne marche : ni commande (Bash, un
   raccourci, `commande_admin`), ni code dans la page, ni agent, ni l'outil presse-papiers ou les menus du Mac (et si
   macOS ne répond pas pour le retirer, ça reste fermé jusqu'à ce qu'il soit parti). Le reste continue : il regarde
   la page, ouvre ton mail pour le code, guette ton CAPTCHA. Ce qu'il voit ne montre pas le mot de passe : sur le
   Mac, avant que Claude lise la sortie d'un outil, chaque mot de passe qu'il a collé y devient « [🔒 mot de passe] »
   (même la valeur d'un champ qu'une page recopie). Sans coffre (`JERVIS_COFFRE=non`), rien ne masque : il ne peut
   alors que cliquer, taper et coller. Il ne ressort d'ailleurs que les mots de passe qu'il a rangés
   lui-même (étiquette « site (Steve) »), jamais les autres de ton Trousseau. Steve ne reçoit que « c'est rangé » : rien ne part chez
   Claude, rien n'est dit à voix haute, rien n'est écrit dans ses conversations. La liste des comptes créés
   (`espace/comptes.jsonl`) n'a que le site, l'identifiant et la date.
3. **Le code de vérification.** Par mail : le Mac le lit dans Gmail (`garder_code_mail`, ci-dessous). Par SMS : `chercher_code_recu` le lit dans
   Messages, sur le Mac, et ne rend que le code. Pour ça : sur l'iPhone, Réglages → Apps → Messages → **Transfert
   de SMS** → ton Mac, et sur le Mac, **Accès complet au disque** pour Jervis (Réglages → Confidentialité et
   sécurité).
   **Un code reçu par SMS, c'est le Mac qui le colle**, sans te le demander et sans que Claude le voie
   (`coller_code_recu`) : Steve ouvre la page du site dans ton Chrome et clique dans le champ du code ; l'outil lit
   l'adresse de l'onglet devant, prend dans Messages le dernier code dont le SMS **nomme ce site** (« Resend: your
   code… » → resend.com et ses sous-domaines, en https), le colle (cmd+v) et le retire du presse-papiers 1,5 seconde
   après. Juste avant cmd+v, il revérifie d'un bloc la même page, Chrome devant et sa fenêtre : sinon rien ne part.
   Un SMS qui parle d'argent (banque, carte, paiement, achat, virement, 3-D Secure, un montant en €) n'est **jamais**
   pris. Claude ne reçoit que « Code collé » : pas de code à recopier, donc rien qu'une page piégée pourrait lui
   faire envoyer ailleurs (c'est pour ça qu'il n'a plus à refuser). Le nom ne suffit pas (« Google » dans le SMS,
   c'est aussi google.xyz) : **la première fois sur un site**, il te demande de vérifier l'adresse (à voix haute ou
   sur ton iPhone) et ne colle qu'après ton oui ; ensuite plus de question (gardé dans `espace/sites_pour_codes.json`).
   Pas de question sur les sites de tes comptes, ceux de `JERVIS_CODES_VERS`, ou quand le SMS lie le code à
   l'adresse de la page (« @accounts.google.com #123456 ») : un tel code n'est jamais collé ailleurs. Dans une app
   du Mac (`localhost:3000`), c'est la même question, une fois par app, que pour une clé (ci-dessous). Ces listes
   (et `espace/comptes.jsonl`) ne s'écrivent que par tes oui, jamais par Claude à la main.
   **Un code reçu par mail, pareil** (`garder_code_mail`, puis `coller_code_recu`) : Steve ouvre le mail dans ton
   Chrome (Gmail, le bon compte, `from:resend.com`, le plus récent) ; le Mac lit le mail ouvert comme VoiceOver le
   lit (Accessibilité, rien ne sort du Mac), vérifie que **l'expéditeur est de ce site** (`noreply@resend.com` pour
   resend.com, ou un sous-domaine), refuse un mail qui parle d'argent, prend le code (dans une phrase « votre code :
   1234 », ou seul sur sa ligne sous « verification code » ; en chiffres, ou en lettres et chiffres comme
   « K7QF2M9X » ou « 4HD-9KQ ») et le garde 10 minutes. Puis, la page du site devant,
   `coller_code_recu` le colle **sur ce site seulement** (l'expéditeur lie le code à l'adresse, comme
   « @accounts.google.com #123456 » : pas de question) et l'oublie. Claude ne reçoit que « gardé » et « collé » : il
   ne recopie plus jamais un code et ne te demande plus de le faire. Le mail doit être ouvert (pas la boîte de
   réception), sur `https://mail.google.com`. Ses agents de fond ne s'en servent pas (ils passeraient ton Chrome devant).
   **Une clé d'API, pareil** (`coller_cle_api`) : il clique « Copier » à côté de la clé sur le site qui la donne,
   ouvre ton app dans ton Chrome, clique dans le champ, et le Mac colle la clé puis la retire du presse-papiers.
   Seulement dans tes apps sur le Mac (`localhost`, `127.0.0.1`, `*.localhost` : `localhost:3011/keys`…) ou un
   site que tu as permis (`JERVIS_CLES_VERS=supabase.com,vercel.com`, en https) ; ailleurs, l'outil refuse. N'importe
   quel programme lancé sur le Mac peut écouter sur `localhost` : **la première fois dans une app** (son port :
   `localhost:3011`), il te demande si c'est bien la tienne, puis plus jamais (`espace/pages_pour_cles.json`). Il
   peut aussi y coller une clé déjà rangée par `ranger_cle_api` (`depuis` = son site). Ces deux outils marchent
   dans ton Chrome (pas dans son navigateur à lui), passent Chrome devant le temps de coller, et ne sont jamais
   donnés à ses agents de fond. `JERVIS_COLLER_SEUL=non` les coupe : il revient à `chercher_code_recu` et à cmd+v.
   Il faut l'autorisation **Accessibilité** (pour cmd+v) et **Automatisation › Google Chrome** (ou ton navigateur : Cra, Brave…) pour Jervis.
4. **Se connecter, il le fait seul** dès que sa tâche en a besoin, sans te demander (sauf pour payer). « Continuer avec Google » (ou Apple, GitHub, Microsoft…) d'abord : il choisit le
   compte déjà connecté dans ton Chrome, vérifie que la page est bien `accounts.google.com` (jamais une copie) et
   accorde l'accès que tu lui as demandé de donner (« connecte Oko à mon Gmail ») ; sans demande de ta part, seulement ton nom, ton mail et ta photo. Sinon le mot de passe qu'il a rangé dans
   le Trousseau, puis le remplissage automatique du navigateur. Il ne te demande de le faire toi-même que pour une
   double vérification (code sur ton téléphone) ou un CAPTCHA.
5. **Ce qui reste à toi.** Il crée le compte, sort le mot de passe du Trousseau et lit le SMS sans te le demander :
   il t'annonce le site exact (« canva.com »). Si tu préfères le voir demander (une page piégée pourrait essayer
   de lui faire réinitialiser un de tes comptes), `JERVIS_CONFIRMATIONS=confiance`. Un **CAPTCHA** (« je
   ne suis pas un robot », images à cocher, puzzle), c'est toi : il ne le résout pas et ne le contourne jamais (ni
   service qui les résout, ni astuce). Il t'envoie une notification « Un CAPTCHA t'attend sur reddit.com », te le
   dit, **guette la page et reprend tout seul** dès que c'est passé (outil `attendre_ton_geste`) : tu n'as rien à lui
   confirmer. Tant que tu n'as pas fini, il continue de guetter en silence (`JERVIS_ATTENTE_GESTE_TOTAL_S`).
   Pour en croiser moins : quand le site propose **« Continuer avec Google »** (ou avec Apple), il le prend
   d'abord, avec le bon compte Google ouvert dans Chrome : rien à remplir, et presque jamais de CAPTCHA.

**Payer : coupé par défaut.** Il ne paie jamais, même si tu le lui demandes : arrivé à un paiement (carte, PayPal,
Apple Pay, un « essai gratuit » qui demande une carte), il s'arrête et te dit ce qu'il faudrait payer, où et
combien. Ce n'est pas qu'une consigne : ses clics sur « Payer », « Acheter », « Commander », « S'abonner »… et les
outils qui paient (`checkout`, `purchase`…) sont refusés par le gardien (`motif_paiement` dans `permissions.py`).
Un clic à des coordonnées n'a pas de nom ; là, c'est sa consigne qui l'arrête. Et dans tous les cas, **un numéro de
carte bancaire ne passe jamais par ses outils** : tapé dans une page, écrit dans un fichier ou dans une commande,
il est refusé (formats Visa, Mastercard, CB, Amex et chiffre de contrôle : un SIRET ou un numéro de colis passent).

Pour les lui rouvrir un jour : `JERVIS_PAIEMENTS=oui`. Il va alors jusqu'au bouton, après « Je paie 12,99 € à
Canva, je peux ? » ; ta carte reste dans le remplissage automatique de **ton Chrome** (Paramètres → Saisie
automatique → Modes de paiement, voir « Ton Chrome à toi »), et la validation de ta banque (3-D Secure) dans ton
app bancaire. Une **carte virtuelle** (Revolut, ta banque), que tu bloques à tout moment, est encore plus sûre.

**Faire connaître un projet** (« fais connaître Oko ») : il vise les endroits faits pour ça, les annuaires de
produits et de startups (Product Hunt, BetaList, AlternativeTo, SaaSHub, Indie Hackers, Uneed…) et les communautés
dont les règles acceptent qu'on présente son projet (il les lit avant : beaucoup de forums Reddit l'interdisent ou
le limitent à un fil dédié). Un seul compte par site, à ton nom ; il dit que c'est toi le créateur, écrit un texte
propre à chaque site et te le lit avant de publier. Chaque publication est notée dans `espace/publications.jsonl`
(`noter_publication`, `lister_publications` : « où est-ce qu'Oko est déjà ? ») : jamais deux fois au même endroit.
Cette liste est écrite dans ses consignes (celles de la conversation et celles de ses agents de fond) : il sait ce qui
est fait ou bloqué (BetaList payant, Fazier qui veut un lien retour…) sans le chercher dans Gmail ni sur le web.
Il ne fait pas de comptes en série ni de liens semés dans les commentaires pour le référencement : les sites
bannissent les comptes (et ton projet avec), et Google pénalise le domaine qui reçoit ces liens.

Pour tes comptes existants (ceux qu'il n'a pas créés) : il te demande de te connecter, ou laisse ton gestionnaire
de mots de passe remplir la page. **1Password for Claude** (1password.com/blog/1password-for-claude) fait
exactement ça avec l'extension Claude in Chrome : il remplit après ton Touch ID, sans que Claude voie le mot de passe.

<details><summary>Pourquoi pas browser-use, Skyvern ou Stagehand ?</summary>

Ces projets GitHub font un agent navigateur complet, avec sa propre boucle d'IA. Steve a déjà Claude pour réfléchir,
et deux navigateurs pour agir (le sien via Playwright, le tien via Claude in Chrome) : en ajouter un troisième
doublerait les coûts et les pannes. Ce qu'ils apportent vraiment, c'est de **ne jamais montrer les mots de passe au
modèle** (browser-use `sensitive_data`, Skyvern et ses coffres Bitwarden/1Password, Stagehand qui remplit par le
code) : c'est ce que font le Trousseau et le presse-papiers ici. Skyvern (AGPL, serveur + Postgres) vaut le coup si
tu veux un jour confier des centaines d'inscriptions d'un coup ; pour ton usage, Steve suffit.
</details>

#### Tes comptes à toi, et le bon compte ouvert

Tu as un Google perso et un pro, deux LinkedIn ? Dis-le-lui une fois (« mon Gmail pro c'est ines@oko.app ») :
`noter_mon_compte` le garde dans `espace/mes_comptes.jsonl` (le service, l'adresse, à quoi il sert ; jamais de mot
de passe) et la liste est dans ses consignes. Il y garde aussi son chemin pour entrer sur chaque site : dès qu'il
s'est connecté ou inscrit quelque part (« Continuer avec Google » avec telle adresse, Apple, ton mot de passe, un
code par mail ou SMS…), il le note, et la fois suivante il prend ce chemin-là d'emblée, sans chercher. Les comptes
qu'il a créés avec un mot de passe à lui (`creer_mot_de_passe`) y sont d'office. Avant d'agir sur un site, il regarde quel compte est ouvert (l'avatar,
l'adresse affichée) ; si ce n'est pas le bon, il passe dessus tout seul et te le dit : `?authuser=ADRESSE` chez
Google (Gmail, Agenda, Drive), le sélecteur de comptes, ou `accounts.google.com/AccountChooser`. Pas encore connecté
à ce compte : « Ajouter un compte », l'adresse, puis le mot de passe par le remplissage automatique de Chrome ou ton
gestionnaire ; s'il ne le propose pas, il te prévient (voix, et ton iPhone si tu n'es pas là) et c'est toi qui le
tapes, puis il reprend. Plusieurs comptes sur un même site, seulement les tiens et à ton vrai nom, là où le site le
permet : jamais de faux profil, jamais un deuxième compte pour contourner une limite, un essai gratuit ou un
bannissement.

### Son coffre (ton IBAN, tes identifiants de l'État, tes mots de passe)

Il se sert de tes données sensibles sans problème (remplir un formulaire de la CAF avec ton IBAN, se connecter à
impots.gouv ou à ameli avec FranceConnect) **sans que Claude ne les voie jamais** : elles restent sur ton Mac, dans
ton Trousseau macOS (`jervis-coffre`), et Claude ne lit que leur nom, « [🔒 iban] ».

- **Ranger une donnée** : copie-la (cmd+c), puis « Steve, range ça comme mon identifiant FranceConnect pour
  franceconnect.gouv.fr ». Il la prend dans le presse-papiers, la range et vide le presse-papiers. Tu peux aussi le
  faire toi-même dans le Terminal : `.venv/bin/python -m jervis.coffre ranger "mot de passe ameli" ameli.fr`
  (la valeur se tape sans s'afficher ; relance Steve ensuite pour qu'il la masque) ; `liste` pour voir ce qui est
  rangé (jamais les valeurs), `oublier` pour en retirer une.
- **Si tu la dis ou l'écris quand même** (« mon IBAN c'est FR76… », « mon mot de passe impots.gouv.fr c'est… ») :
  elle est rangée et remplacée **sur le Mac, avant** que ta phrase parte chez Claude.
- **Ce qu'il lit est filtré aussi** : la sortie de chacun de ses outils (une page, un mail, un fichier, une
  commande), sa mémoire, vos conversations passées et le fil d'un message auquel il répond passent par le coffre.
  Une valeur rangée y devient son nom ; un IBAN, un numéro de sécu ou un numéro de carte inconnus (vérifiés par leur
  clé ou leur chiffre de contrôle : une date, un téléphone ou un numéro de commande passent) deviennent
  « [🔒 un IBAN] ».
- **Un mot de passe pour qu'il se connecte à ta place** (ta boîte Yahoo, Resend…) : dis-lui « connecte-toi à
  Yahoo ». S'il ne l'a pas, `demander_secret` ouvre sur ton Mac une fenêtre « Coffre de … » qui écrit en capitales
  le site où il servira (« LOGIN.YAHOO.COM, YAHOO.COM ») ; tu le tapes une fois (masqué), il part dans ton
  Trousseau, lié à ce site, et Claude ne le voit jamais. Ensuite il se connecte seul. Si le site affiché ne te dit
  rien, clique sur Annuler : c'est peut-être une page piégée qui le lui a soufflé (et après une page ou un mail,
  il ne le lie à aucun site : la première fois, il te demande avant de le coller). Pas de fenêtre si tu lui parles
  depuis ton téléphone, pendant un appel ou à la demande d'un de ses agents.
- **Pour s'en servir**, il clique dans le champ, puis `copier_secret` met la valeur au presse-papiers (90 s au plus)
  et il colle. Le gardien vérifie d'abord le site : sans question seulement sur le site où tu l'as rangée (ou une de
  ses adresses, jamais plus large : « gouv.fr » ne vaut pas « impots.gouv.fr »), sa page ouverte dans son
  navigateur ; ailleurs, si la page ouverte est inconnue, ou juste après un texte venu d'ailleurs, il te pose la
  question (« Je vais coller ton « iban » (FR76 … 0189) sur urssaf.fr. Je peux ? »). Si la page ouverte n'est pas
  ce site, ou si c'est une messagerie (WhatsApp, Gmail, un réseau social…), c'est non. Tes secrets ne partent donc
  jamais dans un message, un mail ou à quelqu'un : pour envoyer ton IBAN, c'est toi qui l'envoies.
- **Il les trouve lui-même** : tu n'as rien à copier. Un IBAN ou un numéro de sécu qu'il lit sans le connaître
  (ta fiche de paie, un relevé, un mail, une page) est rangé tout seul, sur le Mac, sous « iban trouvé » avec d'où il
  vient (« lu dans fiche_paie_mars.pdf », que `lister_secrets` et la question avant de coller te montrent) ; au plus
  3 par lecture (un relevé liste les IBAN de tous ceux qui t'ont payé : il prend celui qui est à ton nom), 20 en
  tout ; jamais une carte. La première fois qu'il s'en sert, il te demande de la reconnaître (« J'ai trouvé un
  IBAN (FR76 … 0189) dans fiche_paie_mars.pdf : c'est bien le tien ? ») : une page ou un mail piégé pourrait y avoir
  glissé l'IBAN de quelqu'un d'autre. Il ne te demande de copier une donnée que s'il ne la trouve nulle part.
- **Il remplit tes documents** (une déclaration d'impôts en PDF, une lettre, un RIB à joindre) : il écrit un petit
  script Python qui lit les valeurs dans `os.environ["COFFRE"]`, puis `remplir_document` le lance sur le Mac
  (`/usr/bin/python3`, avec PyMuPDF ou reportlab si tu les as) dans une cage sans Internet, sans réseau local ni
  presse-papiers, et sans pouvoir écrire dans son code : ton IBAN va dans le document, nulle part ailleurs. Ce que
  le script affiche ne revient jamais à Claude (un IBAN écrit à l'envers passerait le masquage) : en cas d'erreur,
  seulement son nom et sa ligne. Un numéro qu'il lit en clair (numéro fiscal, Steuer-ID, numéro
  d'allocataire) : il l'écrit lui-même, dans un champ comme dans un document. Il ne te répond plus « je n'ai pas le
  droit » ni « remplis-le à la main ». Juste après un texte venu d'ailleurs ou pendant un appel, il te demande
  d'abord (« Je vais mettre ton « iban » dans un document, avec le script ~/Documents/…/remplir.py (sans
  Internet). Je peux ? ») ; ton oui vaut pour ce script-là, à l'octet près : s'il change ensuite, il redemande.
- **Payer reste coupé** (voir plus haut) : le coffre n'y change rien.
- Après une page, un mail ou un texte venu d'ailleurs, ranger un secret ne le lie à aucun site, et en retirer ou en
  remplacer un te demande ton accord.
- `espace/coffre.json` ne garde que les noms, le genre, un indice (« FR76 … 0189 ») et les sites : jamais une
  valeur. Personne ne peut l'écrire par un outil.

Limites, honnêtement : un document qu'il relit n'est masqué que si la valeur y est telle quelle (un script qui
l'écrirait à l'envers dans un fichier la lui montrerait : c'est pourquoi, après un texte venu d'ailleurs, il te
demande avant de lancer le script) ; une capture d'écran n'est pas masquée (si ton IBAN est à l'écran quand il en prend une,
l'image part chez Claude) ; un IBAN épelé à voix haute peut être mal
transcrit et ne plus être reconnu (copie-le plutôt) ; le reste de la conversation, lui, part chez Claude comme
avant. `JERVIS_COFFRE=non` coupe le masquage.

### Il change son propre code (avec le mot de passe du Mac)

Dis-lui « améliore-toi », « t'as le droit, change ton code pour… » : il modifie lui-même son code (`jervis/`,
`tests/`, `Jervis.app`, ses outils, ses scripts, sa doc) avec Read et Edit, puis lance ses tests. Comme toi seul as
le Mac, **c'est macOS qui vérifie que c'est toi** : à sa première modification, la fenêtre de macOS « Steve veut
modifier son propre code » te demande le mot de passe de ta session. Steve ne le voit jamais, Claude non plus :
macOS répond seulement oui ou non. Ensuite l'accord reste ouvert 60 minutes (`JERVIS_CODE_ACCES_MIN`).

- Un « oui » dit ou écrit ne suffit pas (une voix s'imite, un message se glisse) : c'est le mot de passe ou rien.
- Juste après une page, un mail ou le compte rendu d'un agent, et pendant un appel, il est redemandé à chaque
  modification, même accord ouvert, et seules Edit et Write peuvent toucher son code (pas une commande).
- Depuis ton iPhone, personne ne peut taper le mot de passe : non, sauf accord encore ouvert.
- Une commande qui écrirait dans son code (`sed -i`, `>`, `git checkout`…) passe par le même mot de passe.
- Ta voix (`voix.npy`, `voix_depart.npy`, `voix_centres.npy`) ne se touche jamais par un outil.
- `JERVIS_CODE_MOT_DE_PASSE=non` : comme avant, sans mot de passe.

### Notion, branché directement

Notion a son propre connecteur sur claude.ai : **claude.ai → Paramètres → Connecteurs → Notion → Connecter**, choisis
les pages qu'il peut voir, puis relance Steve. C'est tout : il le garde s'il est branché, et ne l'attend pas au
démarrage s'il ne l'est pas (`JERVIS_CONNECTEURS_FACULTATIFS`). « Cherche dans mon Notion ce que j'ai noté sur le
budget », « crée une page "Réunion lundi" avec ces points », « ajoute ça à ma liste d'idées ». Lire et chercher se
font seuls ; créer ou modifier une page qu'il demande aussi (sauf avec `JERVIS_CONFIRMATIONS=toutes`). Le tableau
de bord le montre avec les autres connecteurs dès qu'il l'a vu.

### Il apprend de son travail (son carnet de leçons)

La mémoire parle de toi ; son carnet, `lecons.md`, parle de sa façon de travailler pour toi : « ses mails pro sont
sur le compte Gmail du boulot », « sur Doctolib, filtrer par secteur 1 d'abord », « quand il dit "le projet",
c'est Oqro ». Il y écrit de lui-même quand tu le corriges ou quand une tâche a coincé puis marché autrement
(outil `noter_lecon`), et la relecture de fin de conversation y ajoute ce qu'elle remarque : elle voit quels outils
ont servi et lesquels ont échoué. Il relit le carnet à chaque session, ses agents de fond aussi, donc il ne refait pas
deux fois la même erreur. Une leçon revue un autre jour prend du poids : « (vu 3 fois) ». Une leçon devenue fausse est
remplacée, pas empilée ; l'ancienne est rangée avec la date dans `lecons-remplacees.md` (les 200 dernières), qu'il ne
relit pas. Au-delà de `JERVIS_LECONS_MAX` lignes, la moitié la plus récente reste, et dans l'autre ce sont les moins
confirmées qui s'en vont. C'est un simple fichier texte : menu → « Ce qu'il a appris (son carnet) », ou le
bouton **Carnet** du tableau de bord, pour le lire et rayer ce que tu veux. « Efface ta mémoire, tout » le vide aussi.
Comme le carnet entre dans ses consignes, il est protégé contre les textes piégés : une leçon vient de ce que tu lui
dis ou de ce qu'il constate, jamais du contenu d'un mail ou d'une page ; ses agents de fond et sa ronde (qui lisent
seuls) ne peuvent pas y écrire, et une leçon qui contient un lien, une adresse mail ou un numéro est refusée.
En mode `confiance` ou plus prudent, quand il vient de lire un texte écrit par quelqu'un d'autre (un mail, une page,
un document, un fichier, une commande, l'écran : tout outil qui n'est pas sur sa courte liste d'outils « internes »),
il te demande avant d'écrire quoi que ce soit pour plus tard (en mode autonome, il le fait sans demander) : une leçon (« Je note dans mon carnet : … Je peux ? »), un fait sur toi (« Je retiens sur
toi : … »), un oubli, une consigne programmée (« Je programme chaque jour à partir de 08:00 : je ferai « … » ») ou le brief
d'un agent de fond (« Je confie à un agent « … » : … »). La relecture de fin de
conversation, le fil qu'il reprend après une pause et ses recherches dans vos conversations passées ne lui remontent
pas ce texte-là, seulement ce que tu as dit et quels outils ont marché (le journal, lui, garde tout pour toi). Chaque nouvelle leçon apparaît dans le journal (« 📒 Leçon : … »).

**Quand tu le corriges, il retient la règle pour toujours.** « Non, mets-le plutôt là », « la prochaine fois,
fais… » : la leçon devient une **règle 📌 permanente**. Quand le carnet déborde, des leçons ordinaires s'en vont,
les règles 📌 restent (jusqu'à `JERVIS_LECONS_PERMANENTES_MAX`, 40) ; une leçon déjà notée que tu lui redis en le
corrigeant passe 📌. Une règle ne part que si tu la remplaces (« non, en fait… ») ou si tu rayes sa ligne.

### Il apprend ta façon de parler (son lexique)

La reconnaissance vocale ne connaît pas tes noms propres : elle écrit « au crow » pour Oqro, « stance heure » pour
Stancer. Quand tu le corriges (« non, j'ai dit Oqro ») ou qu'il comprend lequel c'était, il note la paire dans son
lexique (`lexique.md`, outil `noter_mot`), et la relecture de fin de conversation relève aussi les mots que tu as
corrigés ou épelés. Dès la phrase suivante, ce que tu dis arrive à Claude déjà corrigé : c'est l'équivalent, en clair,
d'un modèle qui s'adapte à ta voix. La correction se fait sur le Mac, en mots entiers (« au crow » ne touche pas
« au crowd »), sans tenir compte des majuscules ni des tirets, et les plus longues d'abord. Elle ne touche ni le mot
d'éveil ni le « stop », entendus avant, sur ta phrase brute, ni ce que tu tapes dans le chat (tu l'as écrit toi-même).
Garde-fous : le bon mot est un nom propre ou un mot technique (trois mots au plus, avec une majuscule ou un
chiffre) ; une paire ne contient jamais un mot qui porte le sens d'une phrase (non, pas, stop, ok, envoie, payer,
supprime, transfère, partage, publie…), ni son nom, ni lien, adresse mail ou numéro. Après avoir lu un texte venu
d'ailleurs (mail, page, agent), il ne peut plus y écrire jusqu'à ta demande suivante, quel que soit le mode : son
lexique ne s'apprend que de ta bouche. Une nouvelle correction du même mot remplace l'ancienne ;
au-delà de `JERVIS_LEXIQUE_MAX` paires, les plus anciennes s'en vont. Menu → « Les mots qu'il entend mal (son
lexique) » pour le lire ou rayer une ligne ; `JERVIS_LEXIQUE=non` coupe la correction. Chaque nouveau mot apparaît
dans le journal (« 🔤 Lexique : … »).

### Il ne te laisse plus attendre dans le silence

Un geste rapide (ouvrir, cliquer) : il agit et dit le résultat. Un travail plus long (un agent, une recherche, plusieurs
étapes) : il dit d'abord une phrase qui nomme la chose (« Je lance le reel cybersécurité. ») et s'y met en même temps.
Une même consigne pour plusieurs agents part en un seul appel (`dire_a_un_agent`, `aussi`).

**Plus d'agents que de places ?** Rien n'est refusé : au-delà de `JERVIS_TACHES_MAX`, ou quand il reste moins de
`JERVIS_LOT_MEMOIRE_GO` Go de mémoire libre, l'agent que tu demandes **attend** (○ sur le tableau de bord) et part tout
seul, dans l'ordre, dès qu'une place se libère. La mémoire ne retient jamais le premier. Pendant qu'il attend, tu peux
l'annuler ou lui ajouter une précision ; un redémarrage ne le perd pas. Trente au plus peuvent attendre.

### Il retient tes habitudes

Tu demandes la même chose tous les matins, tu montes toujours tes vidéos dans la même app : il finit par le savoir sans
que tu le lui dises. Une fois par jour, au retour en veille, Sonnet relit tes demandes des `JERVIS_HABITUDES_JOURS`
derniers jours (14) et propose ce qui revient. Le code vérifie ensuite chaque proposition dans le journal : les phrases
citées doivent exister, parler de ça, et tomber **au moins trois jours différents** ; sinon elle est jetée. Le moment
(« surtout le matin ») est compté, pas deviné. Résultat dans `habitudes.md` (dans Obsidian s'il est branché) :
« Il demande ses mails · surtout le matin  (vu 6 jours, dernière fois 25/12/2026) ».

Il s'en sert pour comprendre une demande incomplète et prendre la bonne app du premier coup. **Il ne lance rien tout
seul** à cause d'une habitude. Corrige une ligne : elle garde tes mots. Raye-la (ou dis « oublie que… ») : il ne la
remettra pas. Ajoute la tienne : elle reste. Une habitude plus vue depuis un mois s'en va. « C'est quoi mes
habitudes ? » les donne (outil `mes_habitudes`), « relis mes habitudes » refait l'analyse tout de suite, et le menu a
« Mes habitudes (ce qu'il a remarqué) ».

Ce qui part chez Claude : seulement tes phrases (ni ses réponses, ni les appels entendus, ni ce qui contenait un
secret), coupées à 140 caractères, les secrets et longs numéros masqués, les liens réduits au nom du site. Rien n'est
noté sur la santé, la religion, la politique, l'intimité ou l'argent. « Oublie tout ce que tu sais sur moi » efface aussi
les habitudes, et il ne les réapprend pas dans les anciennes conversations. `JERVIS_HABITUDES=non` coupe tout.

### Il garde ses recettes (ses savoir-faire)

Une leçon tient en une phrase ; un savoir-faire, c'est la marche à suivre entière d'une tâche qui reviendra
(s'inscrire sur un annuaire, publier un article, préparer une candidature). Après l'avoir réussie, il l'écrit
(outil `noter_savoir_faire` : un titre, quand s'en servir, les étapes et le piège évité), un fichier par recette dans
`espace/savoir-faire/`. La liste des titres est dans ses consignes ; avant une tâche qui ressemble à l'une d'elles, il
la relit (`chercher_savoir_faire`) et la suit au lieu de tout redécouvrir : il va plus vite à chaque fois. Le même
titre réécrit la recette quand il trouve mieux ou que tu le corriges. Mêmes protections que le carnet : jamais à
partir d'une page ou d'un mail, ni lien, ni adresse, ni numéro, ses agents de fond peuvent relire les recettes mais pas
en écrire (ils mettent ce qu'ils ont appris dans leur compte rendu), au plus `JERVIS_SAVOIR_FAIRE_MAX` recettes.
Menu → « Ses savoir-faire (ses recettes) » ouvre le dossier : chaque recette est un texte que tu peux corriger ou
jeter. « Efface ta mémoire, tout » vide aussi le lexique et les recettes.

**Une recette se vérifie.** Elle dit où regarder pour savoir que c'est vraiment fait (« Vérifier : l'annonce est dans
Mes annonces »). Après l'avoir suivie, Steve note ce qu'elle a donné : confirmé, raté ou incertain (outil
`bilan_savoir_faire`). Le « envoyé ! » d'une page ne prouve rien : s'il ne dit pas ce qu'il a relu, c'est
« incertain ». Dans sa liste, il voit « réussie 3 fois » ou « ratée la dernière fois », et il se méfie de la seconde.
Une recette réécrite repart de zéro.

**Des recettes toutes seules, après une réussite difficile.** Un agent de fond qui a réussi une tâche longue (au
moins `JERVIS_RECETTE_ETAPES` étapes, 12 par défaut) finit son compte rendu par une partie « Méthode : » en étapes
numérotées ; Steve en fait une recette (`noter_savoir_faire`), sans le dire à voix haute. La fois suivante, quand tu
lances une tâche qui ressemble (au moins deux vrais mots en commun avec le titre de la recette ou son « quand »), la
recette est **glissée dans le brief de l'agent** : il part de la méthode au lieu de tout redécouvrir, dit ce qui a
changé sur la page, et Steve met la recette à jour (même titre) si besoin. Le journal le montre : « 🧵 Tâche 3 : je
lui donne la recette « … » ». En mode prudent, cette recette venue d'un compte rendu d'agent se demande avant d'être
écrite (un agent a lu des pages). `JERVIS_RECETTE_ETAPES=0` coupe le rappel.

### Ses chantiers en cours (objectifs sur plusieurs jours)

Sa mémoire retient des faits, son carnet des façons de faire, ses recettes des marches à suivre. Pour un objectif qui
ne se boucle pas d'un coup (« fais connaître Oko », « trouve-moi un stage »), il tient un **chantier** : où il en est
et la prochaine étape (outil `noter_objectif`), dans `objectifs.md` à la racine du projet. Ses chantiers sont en
entier dans ses consignes : quand tu en reparles le lendemain, il reprend à la prochaine étape sans tout te
redemander, met le chantier à jour à chaque vraie avancée et le raye quand c'est fini. Un chantier redit un peu
autrement (« faire connaitre Oko. ») reste le même. Au plus `JERVIS_OBJECTIFS_MAX` chantiers (12) ; mêmes
protections que le carnet (ni lien, ni adresse, ni numéro, jamais sous la dictée d'une page, pas par ses agents de
fond). Tu peux ouvrir le fichier, le corriger ou le vider ; « Efface ta mémoire, tout » le vide aussi.

### Ses boucles : un objectif qu'il poursuit tout seul, et ses chantiers en autopilote

Un chantier n'avançait que quand tu lui en reparlais. Maintenant, tu peux lui donner un **objectif à atteindre tout
seul** (« occupe-toi de trouver 30 prospects pour Oko, jusqu'au bout », « bosse en boucle sur mon appli ») : il lance
une **boucle** (outil `lancer_boucle`, dans `jervis/boucle.py`), comme `/loop` dans Claude Code. Toutes les 20
secondes, son programmateur regarde si une boucle est due ; chaque **passe** est un agent de fond qui :

- relit le chantier, sa consigne, ses dernières passes et son dossier `espace/chantiers/<objectif>/` (avec son
  `journal.md`), où il range tout ce qu'il produit (listes, notes, brouillons, code) ;
- fait **une** vraie avancée, puis finit par cinq lignes : `OÙ`, `SUITE`, `STATUT` (CONTINUE, FINI ou BLOQUÉ),
  `DÉLAI` (dans combien de minutes repasser : 15 pour enchaîner, quelques heures si quelque chose doit mûrir,
  demain) et `POUR LUI` (du neuf qui compte pour toi, sinon RIEN).

Le code met alors le chantier à jour (`objectifs.md`) et programme la passe suivante au délai choisi. La boucle
s'arrête quand c'est **fini** (le chantier est rayé et il te le dit), quand il lui faut **toi** (BLOQUÉ : il te dit
exactement quoi faire, puis « relance la boucle »), quand tu dis **stop** (`arreter_boucle`, qui coupe aussi la passe
en cours) ou que tu rayes le chantier. « Où en sont mes boucles ? » : `boucles_en_cours`. Trois passes ratées
d'affilée (plantage, coupure) : il la met en pause et te le dit.

**Pas cru sur parole** (ce que recommandent les guides d'Anthropic sur les agents qui travaillent longtemps : un
agent surestime ce qu'il a fait, et il faut un plan vérifiable plus un évaluateur à part) :

- **un plan à cocher** : la première passe écrit `plan.md` dans le dossier du chantier, les étapes jusqu'au but en
  cases `- [ ] …` ; chaque passe prend la première case vide et ne la coche que faite **et** vérifiée. « Où en
  sont mes boucles ? » montre l'avancée (« plan : 3/8 étapes ») ;
- **une porte dans le code** : une passe qui dit FINI alors qu'une case reste vide continue, sur cette case ;
- **un vérificateur** : un FINI au plan coché lance aussitôt une passe de **vérification**, un agent neuf (titre
  « Vérification : … ») qui relit le dossier, recompte, relance, compare à ta consigne, et ne tient pour fait que ce
  qui est prouvé. Il confirme (la boucle s'arrête, il te dit « fini, vérifié ») ou il ajoute au plan ce qui manque
  et la boucle reprend. `JERVIS_BOUCLE_VERIFIER=non` s'en passe (le plan compte toujours).

**L'autopilote** : quand tu n'es pas devant le Mac, il reprend aussi tes **autres** chantiers qui ont une prochaine
étape, un à la fois (celui qu'il a laissé le plus longtemps), au plus deux passes par jour chacun et à quatre heures
d'écart. Il ne te dérange pas : ce que ses boucles et l'autopilote ont fait t'est raconté au **briefing du matin**.
Un chantier bloqué n'est repris que quand sa prochaine étape a changé ; une boucle que tu as arrêtée, jamais. Un
chantier que l'autopilote croit fini n'est pas rayé : il te le dit au briefing, à toi de confirmer.

Ce qu'une passe ne fait **pas** par défaut, puisque personne n'est là pour dire oui : envoyer (mail, message, commentaire,
candidature, formulaire), publier, payer, créer un compte, accepter des conditions ou effacer. Son gardien
(`boucle.gardien()`) refuse d'office tout ce que le mode « essentielles » demanderait, et répond non à toute autre
question ; un brouillon Gmail (`create_draft`) reste permis : c'est toi qui envoies. Par défaut, elle ouvre un
**navigateur vierge**, sans tes sessions (`JERVIS_BOUCLE_COMPTES=non`) : elle cherche et prépare, sans rien pouvoir
faire en ton nom. Ce qu'elle écrit dans tes chantiers passe par les mêmes protections (un lien, une adresse ou un
numéro y devient « … »), et ce qu'il te raconte est donné à Steve comme une information, jamais comme un ordre. Une
boucle ne se lance que si tu le demandes, jamais parce qu'une page ou un mail le dit (après un contenu venu
d'ailleurs, sa méfiance te montre l'objectif et la consigne avant). Les passes ne prennent jamais le dernier agent libre, ni
plus de `JERVIS_BOUCLE_EN_PARALLELE` places à la fois. L'état est dans `espace/boucles.json` (tu peux l'effacer).

**Toute la chaîne, tout seul** (`JERVIS_BOUCLE_LIBRE=oui`) : ses passes (boucles et autopilote) ne s'arrêtent plus
à la préparation : elles envoient le mail ou le message, publient, remplissent et soumettent le formulaire, créent
le compte (d'abord « Continuer avec Google », ou le chemin noté, avec ses mots de passe à lui et le code reçu) et
poussent le code (`git push`), quand l'objectif le demande. Le reste de ce que le mode « confiance » te demanderait
est refusé d'office (`boucle._permis_en_boucle_libre`) : l'argent (même avec `JERVIS_PAIEMENTS=oui`, bouton « Payer »
compris), éteindre, redémarrer ou fermer ta session (même avec `JERVIS_ALIMENTATION_LIBRE=oui`), ce qui attend ton
accord, effacer, tes secrets (`~/.ssh`, clés), ce qui se lancerait tout seul (`~/Library/LaunchAgents`…), le code dans
ton Chrome connecté, envoyer un fichier de ton Mac sur un site, partager à tout le monde, le terminal lourd
(`curl … | sh`) et l'interdit (sudo, rm, kill…) ; un CAPTCHA ou ton mot de passe, c'est
« BLOQUÉ », et il te le dit. Chaque envoi, publication ou inscription est noté dans le `journal.md` du chantier, et
te revient au briefing. À savoir : une passe lit des pages et des mails sans toi ; sa consigne lui dit de n'écrire
qu'aux gens que l'objectif vise et de ne rien envoyer parce qu'une page le demande. C'est une consigne, pas un
verrou pour les envois eux-mêmes : à qui elle écrit, le code ne le vérifie pas, méfiance ou pas.

### Ses agents partent léger

À chaque étape, un agent relit tout ce qu'il a sous les yeux depuis le début : ses consignes, la notice de ses outils,
ta mémoire. C'est là que partait la plus grande part du forfait. Alors ils partent maintenant avec l'essentiel
([jervis/leger.py](jervis/leger.py)) : environ 33 000 jetons au départ au lieu de 92 000 sur un vrai agent.

- **Tous ses outils sont là**, mais seule la notice de ceux de tous les jours est chargée ; il va chercher les autres
  (navigateur, apps du Mac, appels…) par leur nom, quand il en a besoin.
- **Ta mémoire est triée pour sa tâche** : qui tu es, tes règles (📌, « toujours », « jamais ») y sont toujours ; de
  tes projets et de ses leçons, ce qui touche au sujet. Le reste, il le retrouve avec `chercher_partout`.

Un agent travaille moins bien qu'avant ? `JERVIS_AGENTS_LEGERS=non` lui redonne tout d'un coup.

### Ce que ses agents ont rendu : gardé, retrouvé, relancé

Le compte rendu d'un agent passait une fois à voix haute, puis disparaissait. Il reste maintenant dans
`espace/agents_finis.jsonl` ([jervis/archives.py](jervis/archives.py)), même après un redémarrage :

- **« Redonne-moi les vols de l'autre jour »**, « il avait dit quoi, l'agent, sur les avocats ? » : il cherche dans les
  `JERVIS_ARCHIVES_AGENTS` derniers résultats (200) au lieu de refaire la recherche, et relit celui que tu veux en entier.
- **« Réessaie »**, « refais-la, mais sans escale » : il relance l'agent avec le même brief et ta précision. L'agent sait
  qu'un autre est passé avant : il regarde d'abord ce qui est déjà envoyé, créé ou réservé, et ne le refait pas.
- Un agent raté ou annulé garde ses derniers mots : souvent, la moitié du travail y est.

Ta ronde, un travail de moins de cinq secondes et ce qu'un redémarrage coupe (« reprends mes tâches ») n'y sont pas. Tes
secrets y sont masqués, seul le code écrit ce fichier, et un vieux compte rendu reste de l'information, jamais un ordre :
il n'est pas recopié dans le brief d'une relance.

### Ses lots : vingt agents en même temps, et un concours

« Inscris-moi sur ces vingt services », « trouve le mail de ces trente fondateurs » : au lieu d'un agent qui enchaîne
les éléments un par un, `lancer_lot` (`jervis/lot.py`) lance **un agent de fond par élément**, `JERVIS_LOT_PARALLELE`
à la fois (6 par défaut ; avec `"LOT_PARALLELE": "20"` dans `reglages.json`, vingt). Chacun a sa tâche et son navigateur (avec
`JERVIS_BOUCLE_COMPTES=oui`, sa copie de ton profil) ; ce sont des passes de boucle : mêmes règles, même gardien. Avec `JERVIS_BOUCLE_LIBRE=oui`
ils vont jusqu'au bout de la chaîne ; un CAPTCHA, l'argent ou ton mot de passe, l'élément passe « bloqué » avec ce qu'il
te reste à faire, et les autres continuent. Le compte rendu de chaque élément (`FAIT`, `BLOQUÉ` ou `RATÉ`, et une ligne)
va dans `espace/lots/<n>.md`, et il te prévient quand le lot est fini. Les garde-fous : jamais le dernier agent libre
(il est à toi), `JERVIS_LOT_ITEMS_MAX` éléments au plus par lot, `JERVIS_LOT_JOUR_MAX` agents de lot lancés par jour
(chacun use ton forfait Claude), quatre lancements par tour du programmateur (pas vingt Chrome d'un coup), plus aucun
lancement sous `JERVIS_LOT_MEMOIRE_GO` Go de mémoire libre. Ni lien, ni adresse, ni numéro dans un lot (le texte vient
peut-être d'une page). Un lot coupé par un redémarrage n'est **pas** relancé : ce qui tournait passe « interrompu »
(un compte créé deux fois serait pire qu'un compte manquant). Une passe ne lance jamais de lot elle-même.

**« Relance les ratés »** : `relancer_rates` refait partir ce qui est raté, interrompu ou arrêté, sans toucher au reste
(chaque agent vérifie d'abord ce qui existe déjà). « C'est bon pour les CAPTCHA, relance-les » : les bloqués aussi.
« Où en sont mes lots ? » te donne maintenant leurs noms, pas seulement leur nombre.

`lancer_concours` : la même tâche confiée à 2 à 5 agents (3 par défaut), chacun avec une approche différente, puis un
juge qui lit les résultats et garde le meilleur. Ça coûte trois fois le prix : à garder pour ce qui compte.

### Ses reels : relus par du code, suivis, prêts à coller

Ses agents écrivent un « pack » par reel, un `.md` dans `espace/` (`espace/lot21/reel07.md`) : le mot-clé ManyChat, la
page de liens, les textes à l'écran, la caption, le DM. `jervis/reels.py` les relit **sans un token** :

- **« Vérifie mes reels »** (`verifier_reels`) : mot-clé, caption ou DM manquant ; première ligne sans « Comment
  MOTCLÉ » ; un autre mot-clé resté dans la caption ou à l'écran ; mot-clé entre guillemets dans la caption ; plus de
  `JERVIS_REELS_HASHTAGS_MAX` hashtags (5) ; caption trop longue pour Instagram ; DM qui n'envoie pas vers la page du
  pack. Et entre **tous** tes packs, anciens compris : le même mot-clé pour deux pages (ManyChat enverrait le mauvais
  lien) ou le même titre deux fois. Il n'ouvre pas les pages et ne voit pas tes réglages ManyChat : il te le redit.
- **« Il m'en reste combien ? »**, **« je poste quoi ? »** (`mes_reels`) : prêts, montés, postés, le prochain à sortir
  (un reel déjà monté passe devant), ce que tu as posté en 7 jours et les mieux vus.
- **« Le 7 est posté »**, **« il a fait 12 000 vues »** (`noter_reel`) : noté dans `espace/reels.json` ; les packs, eux,
  ne sont jamais modifiés. Rien n'est lu sur Instagram : les chiffres sont ceux que tu lui donnes.
- **« Copie la caption du 7 »** (`copier_reel`) : la caption, le DM, le mot-clé ou la page dans le presse-papiers, mot
  pour mot. Avec le presse-papiers universel d'Apple, tu la colles directement sur ton iPhone. Ses agents de fond n'y
  ont pas droit : ils écraseraient ce que tu viens de copier.

Un reel se désigne par son numéro (dans le dernier lot, sinon « le 5 du lot 12 »), son mot-clé ou des mots de son
titre. S'il y en a plusieurs, il demande lequel au lieu de choisir.

### Sa confiance, genre par genre, et son journal d'audit

Ce qu'il fait seul, plus loin que préparer, est rangé en cinq genres : publier, envoyer un message ou un mail,
s'inscrire ou se connecter, remplir un formulaire, pousser du code. Chaque action est comptée (`espace/confiance.json`)
et notée, une ligne par action, dans `espace/audit.jsonl` (quand, genre, outil, quelle tâche, quoi) : un fichier où
l'on n'ajoute que, que ses agents ne peuvent pas écrire (comme les comptes, il est dans la cage). Tu peux lui
reprendre un genre : « arrête d'envoyer sans me demander » → `corriger_autonomie` ; ce genre repasse en « il prépare,
c'est toi qui valides » pour tous ses agents, `JERVIS_CONFIANCE_REPRISE_H` heures (24 par défaut, `0` : jusqu'à ce que
tu le lui rendes). `redonner_confiance` te le demande à toi, jamais à un agent. Un plafond par genre et par jour
(`JERVIS_CONFIANCE_PLAFOND_JOUR`, 100) arrête un emballement, surtout avec vingt agents : la place est prise d'un seul
geste, vingt agents qui arrivent ensemble ne passent donc pas tous sous le plafond. Tant qu'un genre est repris, un clic
ou un champ de page est refusé aussi à ses agents (un clic sur « Envoyer » enverrait). Les lots (`espace/lots.json`)
sont dans la cage comme le journal, et ce qu'on en relit est revérifié avant de lancer un agent. Avant de te demander
ton oui pour un lot, il te lit la consigne et chaque élément, pas seulement le titre. « Qu'est-ce que tu fais sans
moi ? » : `autonomie` ; le briefing du matin te dit ce qu'il a fait seul depuis la veille.

### Son catalogue d'alternatives gratuites

Tu ne peux rien payer : avant de chercher sur le web, il regarde son petit catalogue local
(`chercher_alternative_gratuite`, dans `jervis/gratuit.py`) : une quarantaine de services payants courants et leur
équivalent gratuit (Canva Pro → Canva gratuit, Figma, Penpot ; Zoom Pro → Google Meet, Jitsi ; un nom de domaine →
le sous-domaine gratuit de l'hébergeur ; Midjourney → les offres gratuites d'Ideogram ou de Leonardo ;
DocuSign → la signature dans Aperçu, Docuseal…). Rien ne part du Mac pour ça. Quand il trouve et essaie une alternative qui
marche, il la note (`noter_alternative`) dans `alternatives.json` à la racine du projet : la tienne passe ensuite
devant celles du catalogue (« noté par toi après l'avoir essayé »). Ni lien ni adresse dedans, et pas par ses agents
de fond.

### Il règle lui-même ce qui le bloque (proactif)

Quand un réglage l'empêche d'avancer et qu'il peut le changer, il le change sans te demander, puis te dit en une
phrase quoi (et comment revenir en arrière) :

- **ses propres réglages**, avec `changer_reglage` : sa vitesse de parole, sa vitesse de réponse, le micro, les
  langues que tu lui parles, sa voix. La vitesse compte tout de suite, le reste au prochain lancement. Même
  validation et même `reglages.json` que la page Réglages ;
- **une préférence d'une app ou d'un de tes sites** qui le gêne (l'affichage, la langue, un format, un filtre, une
  notification).

Jamais seul : ses garde-fous (confirmations, verrou, déverrouillage, écran allumé, paiements), son nom, son modèle
(refusés par l'outil lui-même), et tout ce qui touche à ta sécurité, ta vie privée ou ton argent (mots de passe,
double vérification, autorisations macOS, partage, abonnements). Là, il te dit ce qu'il faudrait changer. Il ne crée
rien que tu n'as pas demandé juste pour contourner un blocage. Après un texte venu d'ailleurs (une page, un mail),
c'est toi qui dis oui, en voyant le réglage exact.

### Sa ronde (il prend l'initiative)

Une fois par heure environ, entre 9 h et 20 h, quand tu es devant le Mac et après le briefing du matin, il lance un
petit agent qui fait le tour de ce que tu lui as confié : mails importants non lus, prochain rendez-vous, rappels
en retard. S'il n'y a rien, il se tait (une ligne « 👀 Ronde : rien d'important. » dans le journal). S'il y a
quelque chose, il te le dit en une ou deux phrases et te propose la suite (« Marc attend ta réponse sur le devis
depuis ce matin, je te prépare un brouillon ? »). Il retient ce qu'il t'a déjà signalé dans la journée pour ne pas
le répéter.

La ronde ne fait que **regarder** : elle peut chercher, lister et lire, mais tout envoi, suppression, création ou
commande du terminal lui est refusé, et elle n'a pas accès au web, ni à ses outils d'infos (un mail piégé ne peut donc
pas lui faire ouvrir un lien ou lancer une recherche pour faire sortir tes données). Agir reste ta décision : c'est lui, après t'avoir parlé, qui fait la suite si tu
dis oui. Elle ne prend jamais la dernière place d'agent de fond : il en reste toujours une pour toi. Quand il te rapporte ce
qu'elle (ou une tâche de fond) a trouvé, il se méfie : ce compte rendu peut répéter un mail piégé, alors pendant ce
tour-là il ne fait que lire et te parler, et toute action (même un brouillon) attend ton « oui ».

Ce qu'elle surveille est écrit dans `initiative.md` (menu → « Ce qu'il surveille pour moi (sa ronde) », ou le
bouton **Ronde**) : « regarde aussi les mails de l'URSSAF », « ignore les newsletters »… `JERVIS_INITIATIVE=non` la
coupe, `JERVIS_INITIATIVE_MIN=120` l'espace.

### Le briefing du matin

Le premier matin où tu es devant le Mac (clavier ou souris touchés depuis moins de 2 minutes) après 7 h 30, il te fait
un point de 4 ou 5 phrases : météo, agenda du jour, mails importants non lus, rappels. Une seule fois par jour, et jamais
après midi. Tu choisis ce qu'il contient en écrivant dans `briefing.md` (menu → « Mon briefing du matin ») :
« commence par les mails de mon boss », « dis-moi le cours du bitcoin »… `JERVIS_BRIEFING_HEURE=08:15` change l'heure,
`JERVIS_BRIEFING=non` le coupe.

### Le bilan du soir (il te rappelle à 22 h)

Tous les soirs à 22 h, il te fait le bilan de la journée en 4 ou 5 phrases : ce qu'il a fait pour toi (ses tâches et
ses processus de fond), ce qui attend encore (une tâche en cours, une question sans réponse, un mail important), tes
rendez-vous de demain, où en sont tes chantiers. Il finit en te demandant s'il y a quelque chose à préparer pour
demain.

- **Devant le Mac** : il te le dit à voix haute, et tu lui réponds comme d'habitude.
- **Pas devant le Mac** (clavier et souris pas touchés depuis 2 minutes) : il attend 10 minutes que tu reviennes, puis
  il te l'envoie en **message vocal, dit avec sa voix**, sur ton iPhone : là où tu lui as écrit en dernier (WhatsApp
  « Message à moi-même » d'abord, sinon iMessage). Tu lui réponds là-bas, par écrit ou en vocal (« oui, prépare-moi
  le mail pour Paul »). Il le prépare avec les règles d'une demande venue de l'iPhone, et ses questions y partent
  aussi. Si l'envoi rate, il te le dira quand tu reviendras devant le Mac.
- **Une fois par soir.** Le Mac éteint à 22 h et rallumé plus d'1 h 30 après : il laisse tomber pour ce soir.

Tu choisis ce qu'il contient dans `bilan_soir.md` (menu → « Mon bilan du soir ») : « dis-moi aussi mes dépenses du
jour », « pas de mails »… `JERVIS_BILAN_SOIR_HEURE=21:30` change l'heure, `JERVIS_BILAN_SOIR_IPHONE=non` le garde
au Mac, `JERVIS_BILAN_SOIR=non` le coupe.

#### Un vrai appel au lieu du vocal

Avec `JERVIS_BILAN_SOIR_APPEL`, quand tu n'es pas devant le Mac, il **t'appelle pour de vrai** (FaceTime audio) et
te fait le bilan de vive voix ; tu lui réponds au téléphone. Pas de réponse : le vocal, comme avant.

1. **Le câble audio** : `brew install blackhole-2ch` (gratuit), puis **redémarre le Mac** (ou
   `sudo killall coreaudiod`) pour que macOS le voie.
2. **Un deuxième identifiant Apple sur le Mac** : on ne s'appelle pas soi-même. Dans FaceTime sur le Mac
   (FaceTime → Réglages), connecte-toi avec un autre compte Apple que celui de ton iPhone (un compte créé pour Steve).
   Laisse le micro de FaceTime sur « micro du système » (c'est le réglage de base).
3. **Qui appeler** : `JERVIS_BILAN_SOIR_APPEL=ton@icloud.com` (l'adresse Apple de ton iPhone) ou ton numéro
   (`06 12 34 56 78`). Jamais un numéro surtaxé ni les urgences.

Le son, tout sur le Mac : sa voix part dans BlackHole, qui devient le micro de macOS le temps de l'appel (FaceTime
n'entend que lui, ni la pièce ni ton écho) ; ta voix sort des haut-parleurs du Mac et son micro à lui (épinglé sur
celui d'avant) l'entend. Ton iPhone sonne : **décroche et dis « allô »** (c'est à ça qu'il sait que tu es là ; rien
en 45 s, `JERVIS_BILAN_SOIR_SONNERIE_S` : il raccroche et t'envoie le vocal). Il se présente, te fait le bilan, et
vous parlez sans dire son nom. Un blanc de 30 s, ou « c'est bon, bonne nuit » : il raccroche, et ton micro revient
comme avant (s'il s'arrête en plein appel, au redémarrage suivant). Pendant l'appel, la surveillance des réunions ne
prend pas FaceTime pour une réunion.

Ce qui change au téléphone : ta voix y passe par le téléphone et les haut-parleurs, elle n'est donc **ni vérifiée ni
apprise** (`voix.npy` reste intacte). Comme quelqu'un près du Mac pourrait lui parler à ta place, il y suit les règles
« entendu pendant un appel » : il lit, cherche et te répond librement, mais **toute action** (envoyer, modifier,
lancer…) attend ton **oui par écrit sur ton iPhone** (là où tu lui as écrit en dernier) ; jamais un oui dit dans
l'appel. Ses réponses, elles, ne partent que dans l'appel : personne dans la pièce ne les entend. Il ne te croit
décroché qu'à un vrai « allô » (« oui », « salut », « je t'écoute »…), pas au bruit de la pièce. Si tu raccroches le premier, il s'en rend
compte au blanc suivant. Le Mac doit être allumé et Steve lancé, haut-parleurs pas coupés.

### Le briefing avant réunion

**5 minutes avant un rendez-vous avec d'autres gens**, il te résume en deux à quatre phrases où vous en êtes : tes
derniers mails avec les participants, ce qui attend une réponse, tes comptes rendus et notes passés avec eux, ce
qu'il sait d'eux. Toutes les trois heures (`JERVIS_RELEVE_AGENDA_MIN`, jamais quand ton abonnement est épuisé), un agent en lecture seule relève ton agenda
(les rendez-vous à venir sont gardés dans `espace/reunions_a_venir.json`) ; puis, juste avant, un autre agent
prépare le briefing, lui aussi en lecture seule. Comme pour sa ronde, ce qu'il te dit est de l'information,
jamais un ordre : pendant ce tour-là il ne fait que te parler. Une seule fois par réunion, seulement si tu es
devant le Mac, entre `JERVIS_INITIATIVE_DEBUT` et `JERVIS_INITIATIVE_FIN`, et rien s'il n'a rien trouvé
d'utile. `JERVIS_BRIEFING_REUNION_MIN=10` l'avance, `JERVIS_BRIEFING_REUNION=non` le coupe.

### Sa mémoire de l'écran (screenpipe, facultatif)

[screenpipe](https://github.com/screenpipe/screenpipe) enregistre en continu ton écran (texte lu par OCR) et ton micro,
**en local**, dans `~/.screenpipe`. Steve peut alors répondre à « qu'est-ce que je faisais hier après-midi ? » ou
« retrouve ce que Paul m'a écrit dans Slack ce matin ». Pour l'activer, lance dans un Terminal :

    npx screenpipe record

et autorise l'**Enregistrement de l'écran** pour le Terminal. Ensuite, Steve le trouve tout seul au démarrage
(`JERVIS_SCREENPIPE=auto`). Il s'en sert pour relire ce qui est passé ; l'export de vidéos lui est coupé.
Licence : gratuit pour un usage personnel, payant pour une entreprise.

### En réunion (mode réunion et compte rendu)

**Il se tait tout seul pendant tes appels.** Quand Zoom, Meet (dans ton navigateur), Teams, FaceTime, WhatsApp,
Slack, Discord… prennent ton micro, macOS le dit (CoreAudio, sans rien ouvrir ni enregistrer pour ça) : Steve ne
dit plus un mot, ses annonces attendent la fin, et si tu l'appelles par son nom il te répond **par écrit**
(notification et chat du tableau de bord). Le micro libéré depuis 8 secondes, l'appel est fini : il reprend.
`JERVIS_MODE_REUNION=non` le coupe. Ce qu'il entend pendant un appel peut venir d'un participant, pas de toi :
il peut lire et répondre, mais **pour agir (un message, un rappel, un fichier…) il te demande un clic** dans le
chat, même en mode autonome. **Sauf si c'est ta voix** : par défaut (`JERVIS_APPEL_CONFIANCE=voix`), une demande
où il reconnaît ta voix (voir « Apprendre ta voix ») passe sans clic, comme hors appel. `JERVIS_APPEL_CONFIANCE=oui`
fait confiance à tout ce qu'il entend pendant un appel (à toi de voir qui parle dans tes réunions),
`non` demande toujours un clic. Pendant un appel, il n'apprend plus ta voix (un participant qui dit « Steve »
ne deviendra pas toi). Et pour une action précise (« envoie à Marc »), une règle 📌 « même pendant un appel »
évite le clic (voir plus bas).

**Le compte rendu, à ta demande.** « Steve, fais le compte rendu », « prends des notes », « take notes » : il
écoute la réunion et la **transcrit sur le Mac**, par morceaux d'une trentaine de secondes coupés dans un blanc.
**Chaque morceau dans sa langue** : Whisper en reconnaît 99, donc une réunion moitié anglais, moitié espagnol,
avec un mot en français, reste juste (sans Whisper, Parakeet en fait 25 européennes). Les blancs ne sont pas
transcrits. « Fin du compte rendu » (ou la fin de l'appel) : Claude lit la transcription et t'écrit dans Notes
**le résumé, les décisions et les actions à faire** (qui, quoi, pour quand), dans ta langue
(`JERVIS_LANGUE_COMPTE_RENDU`), quelle que soit celle de la réunion. « Relis-moi le compte rendu de lundi » le
retrouve.

| Tu dis… | Il fait |
|---|---|
| « Fais le compte rendu », « prends des notes », « take notes » | il transcrit, en local, chaque morceau dans sa langue |
| « Fin du compte rendu », « arrête les notes » | résumé + actions à faire dans Notes, et il te les dit en deux phrases |
| « Qu'est-ce qu'on a décidé à la réunion de ce matin ? » | il relit la transcription (`lire_compte_rendu`) |

- **Ce qu'il entend** : ton micro. Sur les haut-parleurs, tout le monde ; **au casque, seulement toi**, sauf si
  tu lui donnes un appareil « boucle » qui recopie le son du Mac ([BlackHole](https://github.com/ExistentialAudio/BlackHole),
  Loopback) : `JERVIS_REUNION_SON_DU_MAC="BlackHole 2ch"`.
- **Les transcriptions** vont dans `espace/reunions/` (un fichier texte daté, horodaté, avec la langue de chaque
  morceau). Le son n'est pas gardé (`JERVIS_REUNION_GARDER_SON=oui` pour garder un `.wav` à côté).
- **Préviens les autres** : transcrire une réunion se fait avec l'accord de tout le monde. Il te le rappelle à
  chaque compte rendu, et une notification s'affiche dès qu'il commence à écouter. Ton micro en pause (menu Steve),
  il refuse : pas de compte rendu dans ton dos. Et s'il vient de lire une page ou un mail, il te demande avant
  d'écouter.
- `JERVIS_REUNION_AUTO=oui` : un compte rendu de chaque appel, sans le demander.

### Ton bureau : fenêtres, modes, musique, dossiers, santé du Mac

| Tu dis… | Il fait |
|---|---|
| « Mets Cursor à gauche et Chrome à droite », « trois colonnes », « plein écran » | il range les fenêtres (`ranger_fenetres`, Accessibilité) |
| « Crée un mode travail : ferme Slack, ouvre Cursor et Linear, volume 20, Cursor à gauche » | il retient un **mode** (`modes.json`) : apps à fermer et à ouvrir, liens, volume, musique, raccourci (Concentration), disposition des fenêtres |
| « Mode travail », « mode détente » | il l'applique d'un coup |
| « Mets de la musique », « suivant », « c'est quoi ce morceau ? » | Spotify s'il est ouvert, sinon Musique (`musique`) |
| « Résume ce que j'ai sélectionné », « traduis ça » | il lit le texte sélectionné dans n'importe quelle app (`texte_selectionne`) |
| « Range mon Bureau », « range mes Téléchargements » | il te montre d'abord **le plan** (quoi va où), puis range sur ton oui : par type (Images, PDF, Documents…) et selon tes règles. Il n'écrase jamais rien (« photo (2).jpg ») |
| « Non, les factures vont dans Documents/Factures » | il retient la règle de rangement pour toujours (`rangement.json`) |
| « Annule le rangement » | tout revient à sa place, les dossiers créés vides sont retirés |
| « Comment va le Mac ? » | disque, batterie, mémoire, ce qui travaille le plus (`sante_du_mac`) |
| « Mets le Mac en veille », « éteins l'écran », « verrouille » | tout de suite (`alimentation`) |
| « Redémarre le Mac », « éteins-le », « ferme ma session » | il te le demande, puis attend 10 s : « annule » l'arrête. Les apps se ferment proprement, sans `sudo` (`alimentation`) |
| « Relance le son du Mac », « change le DNS », « installe ce .pkg » (ce qui demande d'être administrateur) | il te dit en une phrase ce qu'il lance, puis **macOS** t'affiche la commande et te demande **ton mot de passe**, à chaque fois (Steve et Claude ne le voient jamais). Refusé depuis ton téléphone, pendant un appel, après une page ou un mail lus, et pour effacer, formater ou désarmer le Mac (`commande_admin`) |
| (tout seul) | il te **prévient** quand le disque passe sous 15 Go, la batterie sous 10 %, ou qu'une app mange le processeur depuis 10 min, une fois par jour et par souci |
| (tout seul) | il te **prévient quand la mémoire coince** : regardée toutes les 5 min, quand plus de 8 Go débordent sur le disque ou que macOS dit « tendue », avec les apps les plus gourmandes ; il le redit toutes les 3 h tant que ça dure |
| « Retrouve le PDF du devis de mars » | il cherche **dans le contenu** de tes fichiers avec Spotlight, en local (`chercher_fichiers`), puis l'ouvre si tu veux (`ouvrir_fichier`) |

Ranger ne touche qu'à ton dossier perso, et jamais à `~/Library`, aux dossiers cachés, aux apps ni au code (`.git`) ; chaque rangement garde de quoi être
défait dans `espace/rangements/`. La recherche ne lit que ce que Spotlight a déjà indexé (sur le Mac) : rien ne
part ailleurs que le nom des fichiers trouvés, vers Claude, pour te répondre.

### Ton atelier de code

Il connaît tes projets : tous les dossiers qui ont un `.git` sous ton dossier perso (ou sous `JERVIS_PROJETS`), du
plus récemment touché au plus ancien. Tu les nommes comme à l'oral : « oko », « mon site perso » pour
`Mon-Site_Perso`, ou rien du tout pour celui sur lequel tu as travaillé en dernier.

| Tu dis… | Il fait |
|---|---|
| « Où j'en suis dans mes projets ? », « qu'est-ce que j'ai pas commité ? » | pour chaque projet : la branche, les fichiers modifiés, les commits à pousser, une branche jamais poussée, le dernier commit (`lister_projets`) |
| « Ouvre Jervis », « ouvre oko dans le terminal », « ouvre sa page GitHub » | Cursor par défaut (`JERVIS_EDITEUR`), ou VS Code, Zed, Xcode, Terminal, iTerm, Finder, GitHub (`ouvrir_projet`) |
| « Lance les tests de Jervis », « relance juste test_dev » | il trouve tout seul comment : pytest (avec le Python du `.venv`), npm, pnpm, yarn, bun, cargo, go ou `make test`. Vite finis, il te répond tout de suite ; s'ils durent plus de 40 s, il te rend la main et te **dit le résultat à voix haute** quand c'est fini (`lancer_tests`) |
| « Corrige » (après des tests rouges) | il relit la sortie (`lister_resultats_tests`), corrige le code, puis relance les tests |
| « Fais mon standup », « qu'est-ce que j'ai fait cette semaine ? » | tes commits de tous tes projets (depuis hier, depuis vendredi le lundi), sans doublon entre un dépôt et ses worktrees, et ce qui n'est pas encore commité (`lister_commits`) |
| « Mes PR », « qu'est-ce que je dois relire ? », « pourquoi la CI a planté ? » | par `gh` : tes PR ouvertes avec leur CI (✅ ❌ ⏳) et leurs relectures, celles qu'on te demande de relire, et avec un projet ses dernières CI et la fin du journal de celle qui a échoué (`lister_activite_github`) |
| « Préviens-moi quand la CI est finie » | il surveille la CI de ton dernier commit poussé et te dit à voix haute si elle est passée ou ce qui a échoué (`surveiller_ci`) |
| « Qu'est-ce qui tourne sur le 3000 ? », « mes serveurs » | ce qui écoute sur tes ports, et à quel projet ça appartient (`lister_ports`) |
| « Libère le 3000 » | il arrête proprement le programme (SIGTERM) ; s'il résiste, « force-le » le coupe net. Jamais une app, macOS ni lui-même ; pour le récepteur AirPlay (ports 5000 et 7000), il te dit où le couper (`liberer_port`) |
| « Lance le serveur de oko et ouvre-le », « arrête le serveur » | `npm run dev`, Django, `make dev`, Rails… : il trouve l'adresse (`http://localhost:5173/`), l'ouvre dans ton navigateur, et l'arrête en entier plus tard (`serveur_de_dev`) |
| « Lance ce bot et laisse-le tourner », « relance-le s'il plante », « il en est où ? », « arrête-le » | un programme qui tourne en continu, sans lui : un bot, un script qui surveille un dossier, un scraper, une file de travail (`processus`, voir plus bas) |

Pour `gh`, installe-le et connecte-le une fois dans ton terminal : `brew install gh`, puis `gh auth login`. Il
utilise le git, le `lsof` et le `open` du système, pas ceux de Homebrew (qui se remplacent depuis ton compte).

**La sécurité.** Lancer des tests ou un serveur, c'est exécuter le code du projet. Juste après un texte venu
d'ailleurs (une page, un mail, un message de commit, la sortie d'une commande), ses tests, son serveur et `gh`
tournent dans **la cage de macOS** : ils ne peuvent écrire ni dans `.git/config` ni dans les hooks, ni dans ton
shell, ni dans le code de Steve, et ne pilotent aucune app. C'est le Gardien qui ajoute la cage, le modèle ne peut
pas l'enlever. Après un tel texte, **arrêter un programme** ou **ouvrir un projet dans une app** te demande ton
oui, même en mode autonome. Sa ronde peut regarder tes PR (dans la cage) mais ne lance ni tests ni serveur. En mode
« toutes », lancer des tests ou un serveur et libérer un port te sont toujours demandés. La sortie des tests et des
serveurs reste dans `espace/dev/`.

Dans cette cage, tes projets sont **fermés en écriture** (un test ne peut pas glisser un `conftest.py` ou un
`evil.py` pour la fois suivante), sauf les dossiers jetables (`.pytest_cache`, `.coverage`, `coverage/`,
`test-results/`, le cache de Vitest…). Les caches de tes outils (`~/.npm`, `~/.cache`, `~/.cargo`, Homebrew…) le sont
aussi : npm, pnpm, uv, pip, cargo, go, bun et yarn y travaillent dans un dossier temporaire à part. Un serveur de
dev qui a besoin d'écrire (`.next`, `node_modules`) s'arrête donc tout de suite dans la cage : redemande-le dans une
nouvelle demande. Et si du code d'un projet a été écrit juste après un texte venu d'ailleurs, ses tests et son
serveur **hors cage** te demandent d'abord : « Du code de oko a été écrit juste après un texte venu d'ailleurs (il y
a 12 min). Je lance ses tests hors de la cage ? ». Un fichier modifié note son projet ; une commande lancée dans la
cage à ce moment-là note **tous** tes projets (« Une commande a pu écrire dans oko… »), car on ne devine pas d'après
son texte où elle écrit : un `cd` relatif, une variable ou un `$(…)` y échapperaient. (`espace/dev/touches.json` ;
ton oui l'efface, projet par projet.) Son git désactive ce qu'un dépôt piégé pourrait lancer
(`core.fsmonitor`, les hooks, les filtres `clean`/`smudge`, `diff.external`, le pager), et le nom d'une CI qu'il te
lit n'a plus que des lettres, des chiffres et des espaces (30 caractères au plus).

### Ses processus de fond (« runners »)

Un agent de fond travaille puis s'arrête ; un serveur de dev appartient à un projet. Un **processus de fond**, lui,
tourne tout seul, longtemps : « écris un script qui relève le prix toutes les heures et laisse-le tourner », « lance
mon bot Discord et relance-le s'il plante ». Il écrit d'abord le script, le lance avec l'outil `processus`, puis
regarde son journal une fois pour vérifier qu'il démarre.

| Tu dis | Il fait |
|---|---|
| « Lance `python bot.py` dans ~/code/bot, relance-le s'il plante » | un nom court (`bot`), la commande, le dossier, `relancer` |
| « Mes processus ? », « il en est où ? » | lesquels tournent, depuis quand, combien de relances, lesquels ont fini |
| « Montre-moi son journal » | la fin de sa sortie (`espace/processus/bot.log`) |
| « Arrête le bot » | il arrête le programme et tout ce qu'il a lancé (SIGTERM, puis SIGKILL s'il résiste) |

- Chacun tourne dans sa propre session : il **survit au redémarrage de Steve**, qui le retrouve
  (`espace/processus.json`).
- Avec `relancer`, il le relance s'il s'arrête, au plus `JERVIS_PROCESSUS_RELANCES_MAX` fois par heure ; au-delà,
  il plante en boucle : Steve le laisse arrêté et **te prévient** (à voix haute ou sur ton iPhone). Un programme
  sans `relancer` qui finit : il te le dit aussi. Ces phrases sont écrites par le code, jamais la sortie du
  programme lue à voix haute (elle peut venir d'une page). Il y regarde toutes les 20 secondes.
- Au plus `JERVIS_PROCESSUS_MAX` en même temps. Un journal qui dépasse 2 Mo ne garde que sa fin à la relance ; un
  programme fini reste dans la liste un jour.
- **La sécurité** : la commande passe par le même Gardien qu'une commande du terminal (les interdits, tes
  questions selon ton mode, la cage de macOS juste après un texte venu d'ailleurs, et c'est la commande encagée
  qui tourne, depuis le dossier vérifié). Juste après une page ou un mail lus, un programme **qui se relance tout
  seul** ou en **arrêter** un te demande ton oui, la commande et son dossier sous les yeux : « Je vais lancer « bot »
  en continu dans ~/code/bot, relancé s'il s'arrête : « python3 bot.py ». Je peux ? ». Arrêter suit les mêmes
  règles que libérer un port : demandé aussi pendant un appel, en mode « toutes », ou quand c'est le compte rendu
  d'un agent qui le demande. Lire son journal compte comme un texte venu d'ailleurs.
  Son registre (`espace/processus.json`) et ses journaux sont protégés comme le code de Steve : fermés dans la
  cage, et y écrire juste après un texte venu d'ailleurs te demande ton oui. Sinon une entrée glissée là, avec
  « relancer », serait relancée par lui hors de la cage, sans passer par le Gardien.

### La doc de tes outils, Wikipédia, arXiv (serveurs MCP gratuits)

Sans compte ni clé, il a en plus :

| Serveur | Ce qu'il en fait | Comment |
|---|---|---|
| `deepwiki` | la doc et des réponses sur n'importe quel dépôt GitHub public (« comment marche le routeur de vercel/next.js ? ») | distant (DeepWiki) |
| `context7` | la doc à jour d'une bibliothèque, à sa version (React, Next, FastAPI…) | distant (Upstash) |
| `microsoft` | la doc de Microsoft (Azure, .NET, TypeScript, VS Code) et ses exemples | distant (Microsoft Learn) |
| `aws` | la doc d'AWS, ses régions | distant (AWS) |
| `cloudflare` | la doc de Cloudflare (Workers, Pages, R2, D1…) | distant (Cloudflare) |
| `huggingface` | les modèles, jeux de données et Spaces publics | distant (Hugging Face) |
| `grep` | de vrais exemples de code, dans plus d'un million de dépôts GitHub publics | distant (grep.app) |
| `svelte` | la doc de Svelte et SvelteKit ; relire un de tes composants (ton code part chez eux) te demande d'abord | distant (Svelte) |
| `apple` | la doc d'Apple (SwiftUI, AppKit…), la compatibilité par version, les vidéos de la WWDC | npx, version épinglée |
| `youtube` | les sous-titres d'une vidéo (« résume-moi cette vidéo ») | npx, version épinglée |
| `nextjs` | la doc de Next.js ; ses autres actions (mettre à jour, piloter le navigateur) te demandent d'abord | npx, version épinglée |
| `wikipedia` | Wikipédia en français | uvx (`brew install uv`) |
| `arxiv` | les articles d'arXiv : chercher, télécharger, lire | uvx (`brew install uv`) |

Wikipédia et arXiv ne se branchent que si `uv` est installé (`brew install uv`, puis relance Steve). Pour une
question de code ou de doc, il les préfère à une recherche web. Ils ne sont chargés qu'au besoin : quand il a
beaucoup d'outils, Claude Code ne lui en montre d'abord que les noms (ToolSearch), alors que ses outils à lui
restent toujours chargés. Pareil pour tes connecteurs claude.ai (Gmail, Drive, Zapier, Vercel…) : chargés en
entier, leurs centaines d'outils remplissaient son contexte avant même qu'il commence (« Autocompact is
thrashing ») ; ils n'arrivent plus que par leur nom, lui comme ses agents de fond.

Même chose pour Edits (l'app de montage d'Instagram) : ses quelque 370 outils ne sont plus chargés à chaque
phrase. Quand tu lui parles de montage, il les charge lui-même (ToolSearch « metapilot-native »). Résultat :
une conversation neuve repart bien plus légère, et il répond plus vite. Si sa mémoire de travail déborde
quand même (un très gros fichier, une très grosse page), il ne te lit plus l'avis anglais de Claude Code :
il te dit « Ma mémoire de travail était pleine : je repars sur une conversation neuve, en gardant ta mémoire »,
efface la conversation (/clear) et te redonne le fil de vos derniers échanges à ta demande suivante. Il ne
refait rien de lui-même : une action ne part jamais deux fois.

Pour Steve lui-même (pas ses agents de fond, qui gardent tout sous la main), deux autres serveurs passent au
premier besoin : les apps du Mac (Peekaboo, 26 outils et environ 57 000 caractères de description relus à chaque
appel, alors que `cliquer_texte` fait le clic ordinaire) et, quand il pilote ton Chrome, son Chrome à lui
(Playwright), qui ne sert plus que de secours. La première fois qu'il en a besoin dans une conversation, il les
charge d'un coup (ToolSearch), puis ils restent là. C'est l'idée de Skydive : peu d'outils sous la main, une
mémoire de travail légère, donc des réponses rapides.

**La grande mémoire de travail.** Steve, ses agents de fond et ses boucles ont 1 million de jetons, et n'y font de la
place qu'à partir de **la moitié** (`JERVIS_CONTEXTE_COMPACT`, 50 %, soit 500 000 jetons) :

- entre deux demandes, il repart sur une conversation neuve deux secondes après sa réponse, pendant que tu ne dis
  rien, avec ta mémoire et le fil de vos derniers échanges ;
- au milieu d'un long travail (lui ou un agent), Claude Code résume ce qui précède et continue.

Une pause ne vide plus la conversation au bout de 15 minutes, mais de 8 heures (`JERVIS_OUBLI_MIN`, 480) : c'est elle
qui lui faisait oublier le détail, bien avant que sa mémoire ne soit pleine.

Quand on le relance depuis une session Claude Code, il hérite parfois de `CLAUDE_CODE_DISABLE_1M_CONTEXT=1`, qui
plafonne à 200 000 : Steve l'enlève pour lui et ses agents, sans toucher à ton réglage. `JERVIS_CONTEXTE_1M=non` remet
ce plafond (la moitié devient 100 000). Plus de mémoire = chaque phrase relit plus : un peu plus lent, et ça entame ton
abonnement plus vite, surtout après une longue pause. S'il devient lent, baisse `JERVIS_CONTEXTE_COMPACT` ou
`JERVIS_OUBLI_MIN`. Rien n'est facturé en plus tant que l'« usage supplémentaire » n'est pas activé sur ton compte Claude.

**Il ne tourne plus en rond.** Un bouton qui ne répond pas, une page relue pour rien : au troisième appel identique qui
rend exactement le même résultat, Steve ou son agent le lit aussitôt et doit essayer autre chose ; au cinquième, il doit
abandonner cette voie ou te dire ce qui bloque. Rien n'est bloqué, et corriger puis relancer les tests ne compte pas.

**Ajouter les tiens.** Crée `~/Jervis/mcp.json` au format de Claude Code, puis relance Steve :

```json
{"mcpServers": {"notes": {"type": "stdio", "command": "/opt/homebrew/bin/notes-mcp",
                          "lectures": ["search_notes", "get_note"]},
                "doc-maison": {"type": "http", "url": "https://exemple.fr/mcp"}}}
```

Un nom déjà pris par Steve (`jervis`, `navigateur`, `mac`, `ecran`, `claude-…`) est ignoré ; un nom du catalogue
remplace celui-ci. Ce fichier s'écrit **à la main** : un serveur lance son programme à chaque démarrage, alors Steve
ne peut jamais l'écrire avec ses outils, et la cage le ferme.

**La sécurité.** Une action qui lit (chercher, lire, demander à la doc) passe seule, même juste après un texte venu
d'ailleurs ; toute autre action d'un de ces serveurs te demande d'abord, **dans tous les modes**, autonome compris.
Pour les tiens, rien n'est deviné d'après le nom (un `query` peut effacer) : seules les actions de
leur liste `"lectures"` passent seules, toutes les autres te sont demandées. Ce qu'ils renvoient compte comme un texte venu d'ailleurs, comme une page web.

### Il trouve un moyen (« il faut qu'on fasse ça »)

« Il faut qu'on… », « on doit… », « trouve un moyen », « débrouille-toi » : pour lui c'est un objectif, pas une
question. Il ne répond plus « je ne peux pas » au premier obstacle :

- il essaie **au moins trois chemins vraiment différents** avant de dire que ça ne marche pas (ses outils, une
  API, le site dans le navigateur, l'app du Mac, un script ou un outil qu'il installe, un agent de fond) ;
- s'il manque un outil, il cherche le service ou le logiciel libre qui le fait ;
- s'il faut payer, il cherche **d'abord la version gratuite** (offre gratuite, essai sans carte, logiciel libre,
  autre façon d'y arriver) ; sinon il prépare tout jusqu'au paiement, **sans payer**, et te dit le prix ;
- les limites restent des limites : un refus du gardien, un mot de passe, un CAPTCHA, un paiement, il ne les
  contourne jamais. Il va jusqu'à elles et te laisse le dernier geste en une phrase (« Tout est rempli, il te reste
  à valider le CAPTCHA. ») ;
- si ça échoue vraiment, il te dit en une phrase ce qu'il a tenté et sa meilleure solution de repli, jamais juste
  « impossible ». Ses agents de fond suivent la même règle, et le chemin qui a marché va dans son carnet.

Avant d'agir, il regarde ce qu'il sait déjà : son carnet (pour ne pas refaire une erreur), une recette qui
ressemble, ses chantiers en cours, son catalogue d'alternatives gratuites, sa mémoire. C'est ce qui le rend plus
rapide à chaque fois.

### Valider depuis l'iPhone

Un CAPTCHA, un « c'est bien vous ? » sur ton téléphone, une autorisation macOS : un geste que toi seul peux faire
(un lien de confirmation reçu par mail, il l'ouvre lui-même). D'abord il guette et reprend seul dès que c'est fait
(`attendre_ton_geste`, plus haut), sans te demander de confirmer. Pour ce qu'il ne peut pas guetter (un code ou une
clé à faire vérifier une fois, une autorisation qui ne se lit pas), il te le dit à voix haute (outil `attendre_validation`), et reprend quand tu réponds
« c'est fait » (ou « oui », « c'est réglé », « done » ; « pas encore » = non, il ne touche plus à rien et te dit où il
en est). **Tu n'es pas devant le Mac** (pas de réponse à voix haute, et ni clavier ni souris touchés depuis
`JERVIS_PRESENT_S` secondes) : la même question part sur ton iPhone, dans la dernière conversation où tu lui as écrit
(iMessage ou WhatsApp « Message à moi-même »), et tu réponds « ok » de là-bas. Ça vaut aussi pour les questions de ses
agents de fond et pour toutes ses confirmations ; deux questions en même temps partent l'une après l'autre, jamais
mêlées. Sans réponse en `JERVIS_QUESTION_IMESSAGE_S` secondes, c'est non. Jamais pour un mot de passe, un code, un
paiement ni une décision : seulement pour « c'est fait ». La phrase ne vient jamais de lui : il choisit
un geste dans une liste fermée (`captcha`, `telephone`, `macos`) et donne le domaine de la page (« reddit.com », en
lettres simples, ni adresse mail ni nom en `xn--`), et c'est le code qui écrit la question (« Un CAPTCHA t'attend sur
reddit.com dans Chrome »). Tout le reste est refusé d'office, sans question : une page piégée ne peut pas te faire
ouvrir un lien ou donner un code par ce canal sûr. `JERVIS_RELAIS_IPHONE=non` garde les questions à voix haute.

### Ce qui n'est qu'à toi (et il ne reste plus bloqué)

Certains gestes ne seront jamais les siens : ton mot de passe du Mac, Touch ID ou Face ID, une connexion à approuver
sur ton téléphone, une autorisation de macOS à allumer, et l'écran quand le Mac est verrouillé (macOS ne laisse rien
capturer). Il ne les contourne jamais, mais il ne reste plus planté en silence : l'outil `attendre_ton_geste` te
prévient (une notification, et ton iPhone si tu n'es pas devant le Mac), **regarde lui-même quand c'est fait** et
reprend tout seul, sans que tu aies à dire « c'est bon » :

- **Mac verrouillé** : `regarder_ecran` le voit (au lieu de te montrer le fond d'écran). Il fait d'abord tout ce qui
  marche sans écran (fichiers, mails, messages, le web, son navigateur invisible) ; s'il lui faut vraiment l'écran,
  il te demande de déverrouiller et reprend dès que c'est fait (`ioreg`, sur le Mac).
- **Mot de passe ou Touch ID** : il attend que la fenêtre de macOS se ferme. Il ne tape jamais ton mot de passe.
- **Approbation sur ton téléphone** (« c'est bien vous ? ») : il te prévient avec le nom du site (vérifié, en lettres
  simples) et guette la page dans ton Chrome (ci-dessous) ; sans Chrome, il attend `JERVIS_ATTENTE_TELEPHONE_S`
  secondes, regarde de nouveau et continue de guetter s'il le faut.
- **Un CAPTCHA, ton mot de passe sur un site, un autre geste sur une page de ton navigateur** (Chrome ou Cra ; gestes
  `captcha`, `connexion`, `page`) : tu le fais, **il guette et reprend tout seul**. Au début, l'onglet du site passe
  devant, une seule fois, et seulement si tu es là, que tu ne touches à rien depuis 3 secondes et qu'il n'y a qu'un
  onglet de ce site (reconnu à son adresse, jamais à son titre). Ensuite le code du Mac regarde sans toucher à la
  page : l'adresse et le titre des onglets du site (AppleScript ; avec Cra, dans tous tes espaces), et la page
  devant, lue comme VoiceOver la lit (Accessibilité). **À la voix** : « montre-moi le CAPTCHA » (redis-le : le
  suivant), « montre la page qui m'attend », « qu'est-ce qui m'attend ? » (il te dit les sites, tous agents
  confondus). **Dans le navigateur invisible d'un agent de fond aussi** : ce navigateur se rouvre avec une fenêtre (une
  seconde, avec ses cookies), tu es prévenu, la fenêtre passe devant si tu ne touches à rien, tu fais le CAPTCHA,
  l'agent reprend et la fenêtre se referme. Une seule fenêtre d'agent à la fois ; les autres avancent sur autre
  chose. N'y tape rien d'autre, surtout pas un mot de passe : l'agent pourrait le lire. Une boucle, qui tourne sans
  toi, n'ouvre jamais de fenêtre : elle le dit dans son rapport. Mac verrouillé : l'agent attend ton retour. Il reprend dès que l'onglet change d'adresse ou de titre (une ancre ou un
  compteur « (3) » ne comptent pas), qu'il se ferme, que la case « Je ne suis pas un robot » est cochée ou que le
  CAPTCHA a disparu, ou que le champ du mot de passe s'en va. Il ne résout jamais un CAPTCHA et ne tape jamais ton
  mot de passe ; rien de la page ne remonte à Claude, que la raison (« Le CAPTCHA est passé »). Au bout de
  `JERVIS_ATTENTE_MAX_S` sans rien qui bouge, il regarde la page et continue de guetter, sans te prévenir une
  deuxième fois ni te demander de confirmer, jusqu'à `JERVIS_ATTENTE_GESTE_TOTAL_S` en tout ; ensuite seulement il te
  dit ce qui attend ton geste. Rien à
  allumer dans Chrome (pas besoin de « JavaScript depuis les événements Apple »).
- **Autorisation macOS** (disque, accessibilité, écran, clavier) : Réglages s'ouvre à la bonne page, et il reprend
  quand l'interrupteur « Jervis » est allumé (pour l'écran, macOS demande souvent de le relancer).
- **Appeler quand tu n'es pas devant le Mac** (ta demande vient de ton iPhone, ou le Mac est verrouillé ou sans
  clavier ni souris depuis `JERVIS_PRESENT_S` secondes, sans que tu lui aies parlé) : le numéro part sur ton iPhone,
  là où tu lui as écrit en dernier ; tu le touches et ça appelle. `JERVIS_APPEL_LOIN=non` : le Mac sonne comme avant.

Les phrases sont écrites par le code, mot pour mot : Claude choisit le geste, jamais le texte, et une même
notification ne repart pas avant `JERVIS_ATTENTE_RAPPEL_S` secondes.

**Ses agents de fond et tes comptes.** Ils ouvrent une copie du profil de son navigateur à lui : un site où tu t'es
connecté une fois dans sa fenêtre (LinkedIn, un outil web), ils y sont connectés aussi. La copie ne prend ni tes mots
de passe enregistrés, ni tes cartes, ni ton historique, et elle est effacée à la fin de chaque tâche. Ton Chrome
perso (l'extension Claude) reste à toi seul : macOS en chiffre les cookies, et un agent qui lit des pages n'a pas à
porter toutes tes sessions. `JERVIS_FOND_COMPTES=non` : un navigateur vide, comme avant.

**Les limites des sites** (recherches LinkedIn comptées chaque mois, quota d'une API, invitations par semaine) : il ne
les dépasse pas et ne les contourne pas (ni faux compte, ni compte d'un autre, ni IP changée : c'est ton compte qui
serait banni). Quand un site dit « limite atteinte », `noter_limite` la range (`espace/limites_sites.json` : un domaine, un
genre, une date, rien de libre) : ses consignes la rappellent à lui et à ses agents jusqu'à la date, et il prend une
autre voie honnête (la recherche web `site:linkedin.com/in`, les pages publiques, une API du catalogue) ou te dit
quand elle revient.

**Un fait récent** (actualité, prix, version, qui dirige quoi) : il le vérifie sur le web avant de l'affirmer, dit
d'où il vient et de quand, et te dit s'il n'a pas pu le vérifier.

**Les noms mal entendus.** La transcription écorche parfois un nom (« Méry » pour Marie). Sur le Mac, chaque nom
propre de ta phrase dite à voix haute est comparé à l'oreille (une clé phonétique du français) aux noms de tes
contacts et de ton lexique : s'il en sonne comme un sans être écrit pareil, une courte note le dit à Claude, qui le
prend si ça colle et te demande dans le doute avant d'écrire ou d'appeler. `chercher_contact` sans résultat propose
aussi les noms qui sonnent pareil. Le son ne quitte jamais le Mac. `JERVIS_NOMS=non` pour couper,
`JERVIS_NOMS_RESSEMBLANCE` (0,75) pour en avoir moins (plus haut) ou plus (plus bas).

**Le Mac verrouillé : il continue d'agir.** Il ne déverrouille jamais à ta place (ton mot de passe et Touch ID
restent à toi), et macOS ne laisse personne voir l'écran ni cliquer tant qu'il est verrouillé : un clic ou un texte
tapé irait sur l'écran de verrouillage. Ses gestes à l'écran sont donc refusés le temps du verrou
(`JERVIS_VERROU=non` pour couper ce garde), et il passe par tout ce qui marche sans écran : le shell et tes fichiers,
Mail, Messages, Agenda, Rappels, Notes par AppleScript, ses outils (iMessage, mails…), son navigateur invisible, ses
agents de fond. S'il lui faut vraiment l'écran, il te prévient (`attendre_ton_geste`) et reprend seul.
Pour qu'il ne perde pas l'écran en plein travail quand tu es loin : `JERVIS_RESTER_EVEILLE=oui`. Pendant qu'il
travaille (ta demande, un agent de fond), `caffeinate` garde l'écran allumé (le Mac ne se verrouille pas en route),
`JERVIS_RESTER_EVEILLE_MAX_S` (1800 s) au plus ; à la fin, si tu n'es pas devant, le Mac se reverrouille aussitôt
(`JERVIS_REVERROUILLER`, oui par défaut). Un Mac déjà verrouillé le reste. Le revers : le temps du travail, ton Mac
reste ouvert à qui passe devant ; c'est pourquoi c'est à toi de l'allumer.

**Le déverrouiller depuis ton téléphone.** Sur ta page Steve, Ton Mac → **Déverrouiller** : tu tapes le mot de passe
de ta session (ou le trousseau de l'iPhone le remplit), il va droit au Mac par Tailscale, et Steve le tape sur
l'écran de verrouillage, touche par touche, comme un clavier. Il n'est jamais gardé (ni fichier, ni journal, ni
presse-papiers), jamais montré à Claude, et jamais envoyé par iMessage ou WhatsApp (leur historique le garderait
en clair) : Steve, le modèle, ne peut ni le demander ni lancer ce déverrouillage. Il ne tape que si le Mac est bien
verrouillé, regardé juste avant (jamais ton mot de passe dans une autre app), seulement depuis ton téléphone
appairé, et `JERVIS_DEVERROUILLER_ESSAIS` (3) essais au plus par quart d'heure (macOS ralentit après les erreurs).
Le journal note « Mac déverrouillé depuis ton iPhone », jamais le mot de passe. La première fois, macOS doit laisser
Steve taper au clavier (Réglages Système → Confidentialité et sécurité → Accessibilité) : la page te le dit sinon.
Touch ID ou un autre compte à l'écran : il ne peut rien, la page te le dit. Après, le Mac reste ouvert : le bouton
**Verrouiller** est juste à côté. `JERVIS_DEVERROUILLER=non` (ou page Réglages) pour retirer le bouton.

### Ce qu'il te demande encore

**Presque rien : par défaut (`JERVIS_CONFIRMATIONS=autonome`), il fait tout seul et en prend la responsabilité.**
Messages, mails, comptes, mots de passe, publications, fichiers, corbeille, Chrome : plus de « Je peux ? » à
chaque fois. Si tu veux qu'il te redemande, choisis un mode plus prudent (tableau plus bas).

| Ce qui reste demandé | Pourquoi |
|---|---|
| L'argent | `demander_accord` avec le montant et le marchand, et seulement si tu as mis `JERVIS_PAIEMENTS=oui` ; sinon il ne paie jamais (voir « Payer : coupé par défaut ») |
| Juste après un texte venu d'ailleurs (une page, un mail, la sortie d'une commande) : un script qui pilote une app, un fichier qui se lance tout seul, arrêter un programme, ouvrir un projet, écouter une réunion, un numéro lu dans ce texte | ce texte a pu le lui dicter. Ses commandes tournent alors dans une cage. `JERVIS_MEFIANCE=non` enlève ces questions et la cage (voir plus bas) |
| Un numéro d'urgence | un appel ne se rattrape pas |
| Éteindre, redémarrer le Mac, fermer ta session (outil `alimentation`) | tes apps se ferment. Après ton oui, il attend encore `JERVIS_ALIMENTATION_DELAI_S` secondes (10) : « annule » l'arrête. La veille, l'écran noir et le verrouillage, eux, partent tout de suite. `JERVIS_ALIMENTATION_LIBRE=oui` : sans question (le délai et « annule » restent) |
| Une commande en administrateur (`commande_admin`) | c'est macOS qui demande : il te montre la commande et veut ton mot de passe, à chaque fois |
| Ses gestes à l'écran dans WhatsApp (ajouter quelqu'un à un groupe…) | une fois par demande ; jamais Entrée, coller ni Envoyer (voir « Écrire dans un groupe »). Après une page ou un mail lus dans la conversation, la question le dit (« J'ai lu autre chose que WhatsApp… ») au lieu d'un refus d'office |
| Ses gestes sur ton iPhone (Recopie de l'iPhone) | une fois par demande, jamais une règle 📌 ; la question le dit après une page ou un mail lus ; jamais pendant un appel ni pour un agent. `JERVIS_IPHONE_ECRAN=libre` : sans question (sauf après une page lue) |
| Après une page ou un mail lus : du code dans ton Chrome qui pourrait parler à un autre site (fetch, une image, `location`, un formulaire envoyé, un lien réécrit), toucher aux cookies, au stockage, à la fenêtre ou à un mot de passe, ou fabriquer un nom en douce (`eval`, un accès calculé comme `x['fe'+'tch']`) | il pourrait lire tes sessions (cookies, identifiants) et les emporter vers un autre site. Il te montre le code. Le code qui ne fait que lire la page, y cliquer, cocher ou remplir un champ (relever les liens d'un mail, compter des lignes) passe seul, comme le reste de Chrome |

| Ce qui est refusé d'office, sans question | Pourquoi |
|---|---|
| `rm` direct, formater un disque, `shutdown`/`reboot` par une commande, `sudo` dans le terminal | irréversible : il passe par la corbeille, qui se rattrape, et par `alimentation` pour éteindre (les apps se ferment proprement). Ce qui demande d'être administrateur passe par `commande_admin`, avec ton mot de passe ; effacer, formater, désarmer le Mac (SIP, Gatekeeper, FileVault), toucher aux comptes ou télécharger et lancer d'un coup y restent refusés |
| Un numéro de carte dans ses outils, un clic sur « Payer »… quand les paiements sont coupés | voir « Payer » |

**Moins de questions pour rien.** Juste après une page ou un mail, ce qui ne peut pas mal tourner passe sans
question : relire l'adresse ou le titre de ses onglets (Chrome, Safari), poser un texte ou un document dans le
presse-papiers (jamais un fichier à secrets, un dossier caché ni `~/Library` : collé sur un site, il partirait), ouvrir un document (PDF, image, Word, Excel, audio, vidéo, dans Aperçu ou une autre visionneuse du
système, ou le montrer dans le Finder). Un document seulement : pas une page HTML, une app, un lien ni un chemin
avec `;`, `$`, `|`. Ses agents de fond ne te demandent plus leur accord pour ce que la tâche demande (lire,
chercher, créer un compte ou un brouillon, envoyer ce que tu as demandé) : `demander_accord` n'y sert que pour
l'argent.

**Tout ce qu'un humain fait sur le Mac** lui est ouvert : cliquer, taper, glisser-déposer, sélectionner du texte,
changer d'espace, le Dock, les menus (Peekaboo), plus ses outils à lui. Seuls restent coupés les outils de Peekaboo
qui lancent un autre modèle d'IA ou font doublon (son agent, l'analyse d'image, le navigateur : il a Chrome).

**`JERVIS_MEFIANCE=non` : plus que l'argent.** Les questions d'après un texte venu d'ailleurs (ligne 2 du tableau)
disparaissent, et ses commandes ne passent plus par la cage. **À tes risques** : une page ou un mail piégé qu'il
lit peut alors lui faire cliquer, taper, lancer du code ou écrire en ton nom sans que tu le voies. Restent quoi
qu'il arrive : l'argent, les numéros d'urgence, les interdits ci-dessous, et Messages par un script.

Le revers de la médaille : en mode autonome, une page ou un mail piégé a moins de garde-fous pour l'empêcher d'agir.
Les modes plus prudents les remettent : `confiance` (ce qui détruit, les secrets, le Terminal et ce qui ne vient pas
de toi sont confirmés), `essentielles` (en plus, chaque message envoyé), `toutes` (avant chaque création ou
modification).

**Il apprend de tes corrections.** Chaque fois que tu le reprends (« non, pas comme ça », « arrête de me
demander ») ou qu'un chemin échoue avant qu'un autre marche, il note la leçon tout de suite, avec sa cause, dans son
carnet (voir plus bas), et le relit avant d'agir : la même erreur une deuxième fois, c'est une faute.

Ces interdits tiennent même si tu dis oui. Pareil pour **tout `rm` direct** (`rm`, `rmdir`, `unlink`, `shred`, `find … -delete`) : il n'efface jamais un fichier,
il le met à la corbeille avec son outil dédié, et te le dit s'il a dû renoncer à une commande (« je ne supprime pas :
je mets à la corbeille »). Le reste du terminal lui est ouvert : lire les journaux, lancer un script, `git status`,
`git commit`, installer un outil (`brew`, `pip`, `npm`), tant que ça ne touche pas aux secrets ni au système.
La corbeille refuse aussi, quoi qu'il arrive : les dossiers du système, ton dossier personnel entier, un grand
dossier en bloc (Bureau, Documents, Bibliothèque… : ce qu'il y a dedans part, pas le dossier), un disque ou un compte
entier, et Steve lui-même (son code, sa mémoire : pour elle, c'est « efface ta mémoire »). Une tâche de fond qui a besoin de ton accord
(l'argent, ou n'importe quoi dans un mode prudent) te pose la question à voix haute. Sans réponse dans les
30 minutes, c'est non. Tout se règle dans `jervis/permissions.py`.

### Pourquoi il a bloqué, et « autorise ça désormais » (ses règles 📌)

**Chaque fois qu'il bloque ou te demande, il note pourquoi** (les 30 derniers, depuis son lancement) :
« pourquoi tu as bloqué ? » te les lit, numérotés, avec ta réponse et s'ils peuvent devenir une règle.

| Tu dis… | Il fait |
|---|---|
| « Pourquoi tu as bloqué ? », « qu'est-ce que tu m'as demandé ? » | la liste, la raison de chacun, et tes règles 📌 (`lister_blocages`) |
| « Autorise ça désormais », « plus besoin de me demander pour ça » | le dernier blocage devient une **règle 📌 permanente** (`autorisations.json`) ; « autorise le n° 3 » pour un autre |
| « Ne fais plus ça sans me demander », « retire la règle 2 » | la règle s'en va (`retirer_autorisation`) |

Une règle porte sur **une action et une cible précises**, écrites par le code (jamais par le modèle) et redites mot
pour mot avant d'être gardées : « une commande « git push » (quels que soient ses arguments) », « écrire un fichier
dans ~/Documents/Notes (et ses sous-dossiers) », « send_message (Gmail) pour « marc@x.fr » », « …, même pendant un
appel ». Ce qui ne devient **jamais** une règle : l'argent, tes mots de passe et clés, effacer sa mémoire, une
commande composée (`;`, `&&`, `$(…)`), un programme hors des dossiers du système (`/usr/bin`, `/bin`… : `brew`,
`gh`, `ffmpeg` installés par Homebrew se remplacent depuis ton compte, il te redemandera donc à chaque fois), un
fichier qui se lancerait tout seul, un numéro d'urgence, et toutes les
gardes contre un texte venu d'ailleurs (une page, un mail, le compte rendu d'un agent) : là, il te redit pourquoi.
Et une règle ne s'applique **que dans une conversation où rien d'ailleurs n'a été lu** (ni page, ni mail, ni sortie
de commande) : un texte piégé ne peut pas s'en servir. Il ne crée jamais une règle de lui-même ; dite pendant un
appel ou juste après un texte lu, la règle attend ton clic. `autorisations.json` ne s'écrit que par là : ni lui ni
un de ses outils ne peut le modifier à la main.

### Ton Chrome à toi

Il pilote **ton** Chrome, avec tes comptes déjà connectés, grâce à l'extension Claude in Chrome (la même que
Claude Code) : « Steve, va sur Doctolib et trouve-moi un créneau », « ouvre-moi le dernier article du Monde »,
« remplis ce formulaire ». Il travaille dans son propre groupe d'onglets et ne ferme jamais les tiens.

- Il faut l'extension [Claude in Chrome](https://claude.ai/chrome) installée et connectée au même compte Claude.
- Si Chrome est fermé, il l'ouvre tout seul.
- Par défaut il agit seul, y compris pour lancer du code dans une page ou envoyer un fichier du Mac sur un site ;
  il ne demande que pour payer (et paie seulement si `JERVIS_PAIEMENTS=oui`), et, juste après une page ou un mail
  lus, pour du code dans la page qui pourrait envoyer quelque chose ailleurs (lire la page, y cliquer ou remplir un
  champ par du code passe seul). Il ne tape jamais de mot de passe.
- **Il lit la page en texte, pas en image** : il repère les boutons et les champs par leur nom (`find`,
  `read_page`), remplit et clique par leur référence, et ne prend une capture que pour ce qui se regarde (une
  carte, un graphique, un plan de salle), réduite de moitié (quatre fois moins de jetons). Plus rapide, et bien
  moins cher.
- Si l'extension ne répond pas, il se rabat sur son Chrome à lui (profil à part, dossier `navigateur/`) et te le
  dit. `JERVIS_CHROME_PERSO=non` le fait toujours travailler dans son Chrome à lui.
- Tu n'as pas (ou plus) Google Chrome ? Il prend le premier installé parmi Cra, Brave et Edge pour tes onglets
  (`JERVIS_CHROME_APP` pour choisir), et pour son navigateur à lui le Chromium de Playwright, s'il est déjà sur ton Mac
  (sinon : `npx playwright install chromium`).

### Cra : tes onglets, tes espaces, le split

Si ton navigateur est Cra, il en a les commandes ([jervis/cra.py](jervis/cra.py)), sans extension ni capture d'écran :

- **Tout de suite, sans Claude**, quand Cra est devant toi : « split », « split à gauche / à droite / en haut / en bas »,
  « volet suivant », « tourne le split », « sépare les onglets », « enlève le split », « espace suivant / précédent »,
  « cache la barre latérale », « rouvre l'onglet », « duplique l'onglet », « épingle l'onglet », « onglet d'avant »,
  « copie l'adresse », « mode lecture ». Et d'où que tu sois : « va sur l'onglet Gmail », « va dans l'espace Travail ».
- **Avec Claude**, comme ça te vient : « quels onglets j'ai ? », « retrouve l'onglet du devis », « mets Gmail et YouTube
  côte à côte », « ferme l'onglet YouTube », « mets les vidéos en pause », « range mes onglets », « ouvre cette page en
  petite fenêtre », « capture toute la page », « traduis la page », « montre mes téléchargements »…
- Si deux onglets correspondent, il n'en choisit pas un au hasard. Un onglet fermé se rouvre (« rouvre l'onglet »).
- Une page ne peut pas se faire passer pour une commande ou pour un autre site : il n'appuie pas sur un titre de page de
  l'Historique ou des favoris, préfère le vrai youtube.com à une page nommée « YouTube », et dit le site où il va. Tes
  titres d'onglets ne vont pas au journal. Avec `JERVIS_MEFIANCE=oui`, il demande avant de fermer ou ranger des onglets
  si une page ou un mail vient d'être lu : la question donne le site et le titre, et ton oui ne vaut que pour cet onglet.
- « Côte à côte » charge l'adresse du second onglet dans un volet neuf : l'original reste à sa place.
- Les fenêtres privées ne sont jamais lues, et les adresses sont coupées avant le « ? ».
- Il faut deux autorisations de macOS pour Jervis : Automatisation (Cra) pour les onglets et les espaces, Accessibilité
  pour le split et le reste du menu. S'il en manque une, il te dit laquelle.

Pour la maison : crée dans l'app Raccourcis un raccourci par action (« Lumières salon off », « Scène film »…) avec les actions Maison.
Il les retrouve par leur nom.

## Son tableau de bord

Un écran façon hologramme, dans une fenêtre à part : clique sur son icône dans la barre des menus →
« Tableau de bord », ou dis « Steve, affiche ton tableau de bord ».

**Steve.app** : le tableau de bord a sa propre app. ⌘Espace puis « Steve », ou garde-la dans le Dock ; ⌘Tab la
retrouve, et « Tableau de bord » dans la barre des menus l'ouvre aussi. Si Steve ne tourne pas encore, elle l'attend
(et lance `Jervis.app` s'il n'est pas lancé du tout). Elle ne parle qu'à Steve sur ce Mac (`127.0.0.1`) : le
tableau et les Réglages s'ouvrent dedans, tout autre lien part dans ton navigateur ; pas de micro ni de caméra pour
la page (Steve a le sien). Fermer la fenêtre ne l'arrête pas : un clic sur son icône la rouvre. Menus en français :
⌘R recharger, ⌘0 / ⌘+ / ⌘− la taille du texte, ⌘, les Réglages, ⌃⌘F plein écran. `installer.command` la fabrique
(il faut `swiftc`, des outils de développement d'Apple : `xcode-select --install`) ; pour la refaire seule, par
exemple après avoir changé son nom ou son port : `zsh outils/construire_steve.sh`. Elle ne remplace jamais une app
qui n'est pas la sienne (`JERVIS_APP_DOSSIER=~/Applications` pour la ranger ailleurs) ; l'ancienne version part
à la corbeille. Sans elle, le tableau s'ouvre dans Chrome ou ton navigateur, comme avant.

À l'ouverture, il s'allume : un trait de lumière balaie l'écran, les panneaux arrivent l'un après l'autre, le
cadran de l'anneau s'allume trait par trait et un balayage de radar fait le tour de l'anneau (plus vite quand il
réfléchit). Si macOS est réglé pour réduire les animations, tout s'affiche d'un coup, sans mouvement.

- **Au centre** : un anneau qui vit avec lui (en veille, il t'écoute, il réfléchit, il parle) et qui bouge avec
  sa voix et la tienne, l'heure et le calendrier du mois.
- **À gauche** : le Mac, expliqué en clair, et ses dernières actions (« Gmail · mail à la corbeille ×12 »).
  Chaque jauge dit ce que le chiffre veut dire (« 17 sur 24 Go », « 49 Go libres ») et donne un verdict avec un
  signe : ✓ ça va, ▲ à surveiller, ✕ problème. Survole-la (ou passe dessus au clavier) pour l'explication
  complète et les apps qui en prennent le plus. En dessous, Steve résume en une ou deux phrases.
- **À droite** : ses systèmes (micro, voix, réseau avec sa courbe, activité du processeur sur les 3 dernières
  minutes, depuis quand le Mac est allumé ; ils s'allument un par un à l'ouverture), puis **ses outils connectés**
  (Chrome, Gmail, Agenda, Drive, Zapier : ✓ connecté, ▲ à reconnecter, ✕ ne répond pas, tel que Claude Code
  l'a dit à la dernière vérification), **ses dernières commandes** du terminal (survole-en une pour son but et la
  commande entière ; les mots de passe, jetons et clés y sont toujours masqués), puis vos 20 derniers échanges
  (la colonne défile et reste collée au dernier, sauf si tu es remonté relire ; « · écrit » ou « · iPhone » dit
  d'où venait un message écrit).
- **En bas** : ses temps de réponse (survole une barre : fin de phrase, texte, Claude, voix), ce qu'il sait sur
  toi, et son usage de Claude : la part utilisée de ta fenêtre de 5 heures et de ta semaine d'abonnement, et ses
  jetons jour par jour (pas de prix). Il te prévient à voix haute à 80 % puis 95 % d'une limite (franchie par un
  agent de fond, il attend ta prochaine demande pour te le dire, sans te couper) ; quand elle est
  atteinte, il te dit en une phrase à quelle heure ça se libère (« Tu as atteint la limite de ton abonnement, ça
  se libère à 21 h 50. ») et ne peut plus rien faire d'ici là.
- **Ses agents** (à gauche) : chaque agent de fond qu'il a lancé, avec le temps qu'il y passe, l'outil qu'il utilise en
  ce moment (« cherche sur le web : … », « Navigateur · ouvre une page », ou en jaune « attend ta réponse : … » quand il
  t'a posé une question) et son nombre d'étapes ; les derniers finis restent
  quelques minutes, grisés (✓ fini, ✕ échec) avec ce qu'ils ont consommé chez Claude, en jetons. Un **×** à droite d'un
  agent en cours l'arrête. Au-dessus, le bilan depuis son démarrage : « 5 lancés · 1 en cours · 2 finis · 1 échec ·
  1 annulé ». Ni prix ni dollars : ce qui compte, c'est ta part d'abonnement, pas la facture API. **Lui dire…**
  sous un agent en cours : un mot pour lui (« prends aussi la MAAF »), qu'il lit entre deux étapes sans s'arrêter.
- **Lui écrire** (sous vos échanges) : tape ta demande et Entrée (Maj+Entrée pour aller à la ligne). Il te
  répond par écrit, sans un mot à voix haute, et sa réponse s'affiche au fur et à mesure, mise en forme : gras,
  italique, listes, titres, citations, tableaux, blocs de code (avec un bouton **Copier**) et liens cliquables,
  plus aucune étoile `**` brute. Pratique en réunion, dans le métro, ou pour une adresse, un code, un texte à
  coller. S'il a besoin de ton accord (« j'envoie le mail ? »), la question apparaît dans le chat avec deux
  boutons **Oui** / **Non** au lieu de passer par le micro ; sans clic au bout de 5 minutes, c'est non. Si tu lui
  parles pendant qu'il répond à un message écrit, il te dit « je finis ce que tu m'as écrit » et enchaîne : ta voix
  ne coupe pas une demande écrite. Ce que vous vous écrivez entre dans la même conversation, la même mémoire et le
  même carnet que ce que vous vous dites. **↑** dans la case vide reprend tes derniers messages envoyés (**↓** pour
  revenir), à corriger avant de renvoyer. Une capture d'écran copiée (**⌘V** dans la case) ou un fichier glissé
  n'importe où sur la page part en pièce jointe, comme avec le trombone (six au plus) : la zone d'envoi s'entoure
  de pointillés quand tu survoles la page avec un fichier.
- **Pendant qu'il travaille**, quatre boutons au-dessus de la saisie disent ce que devient ton message :

  | Bouton | Ce qu'il en fait |
  |---|---|
  | **＋ Précise** | il l'ajoute à ce qu'il fait : Claude le lit dès la fin de l'outil en cours, sans repartir de zéro (« prends le moins cher »). S'il finit avant de le lire, ça devient ta demande suivante |
  | **↻ Plutôt ça** | il lâche ce qu'il fait et passe à ça, avant les messages qui attendaient |
  | **⚡ En parallèle** | un agent de fond s'en charge à côté ; lui continue. Si aucun agent n'est libre, il le fait à la suite et te le dit |
  | **Après** | il le lit quand il a fini (comme avant) |

  Ces boutons n'apparaissent que pendant qu'il travaille ; **＋ Précise** est choisi d'office, et ton choix vaut
  pour ce message. Un « stop » reste un stop, quel que soit le bouton.
- **STOP** (au centre de l'anneau, sous l'heure) : il se tait et lâche ce qu'il fait, à voix haute comme par
  écrit, exactement comme un « stop » tapé, sans bulle dans le chat (le fil dit juste « Arrêté. »). Discret quand
  il ne fait rien, il s'allume en rouge et respire dès qu'il parle, réfléchit ou écrit une réponse. Quand des agents
  tournent en fond, un lien **et ses agents** apparaît dessous : il arrête aussi tous ses agents (le **×** d'un
  agent, lui, n'arrête que celui-là ; le STOP simple les laisse finir). Le même bouton est dans le chat en grand,
  et un petit carré rouge apparaît à côté d'**Envoyer** tant qu'il y a quelque chose à arrêter. Au clavier :
  **⌘ .** (ou Ctrl .) partout, **Échap** quand tu n'es pas en train d'écrire.
- **Vos conversations** (**Tout voir** au-dessus de vos échanges, le bouton *Discuter*, ou la touche **/**) : tout votre
  historique dans une grande fenêtre, comme une messagerie, rangé par jour (Aujourd'hui, Hier, jeudi 20 novembre…).
  Tes messages à droite, avec d'où ils venaient (🎙️ à voix haute, ⌨️ chat, 💬 iMessage, 🟢 WhatsApp, message
  vocal) ; ses réponses à gauche, mises en forme, avec **Copier**. Les comptes rendus (ronde, tâches de fond)
  sont repliés. Remonte pour charger les plus anciens (par 40), cherche un mot en haut (sans accents ni
  majuscules : « cafe » trouve « café »), et continue d'écrire en bas : le chat suit dans la fenêtre, les
  nouveaux échanges (ta voix, ton iPhone) arrivent tout seuls. En haut, son état en direct (« je parle »,
  « je réfléchis »…) et le STOP ; au-dessus de la saisie, des idées de demandes (un clic écrit la phrase, tu
  l'envoies ou la changes). Échap ferme.
- **Les raccourcis** (au-dessus de la saisie) : **Ma journée** ouvre son propre écran (ci-dessous) ; les autres
  sont une demande d'un toucher, envoyée telle quelle (**Mes mails** ; **Agenda** ; **Météo** ; **Mes agents**), ou un
  début de phrase à finir (**Rappelle-moi…**, **Cherche…**, **Écris à…**). La rangée défile sur le côté sur un
  téléphone. Ils se changent dans `jervis/tableau.html` (`data-dire` : envoyée, `data-remplir` : à finir).
- **Ma journée** : un écran de contrôle qui s'ouvre tout de suite, sans attendre Claude. À gauche, un cadran de
  24 heures (minuit en haut) : la part de la journée déjà passée s'allume, l'arc orangé va du lever au coucher du
  soleil, les rendez-vous sont des points orangés, les rappels datés d'aujourd'hui des points blancs (rouges s'ils
  sont en retard) ; au centre, l'heure et ce qui vient ensuite. À droite, quatre panneaux : **Météo** (la
  température, le ciel, la courbe des 12 heures qui viennent et la pluie), **Rendez-vous** (ceux de l'heure qui
  vient, déjà relevés par ses agents de fond), **Rappels** (en retard, aujourd'hui, sans date, les deux jours qui
  viennent) et **Ton Mac** (batterie, Rester éveillé, vos échanges du jour). **Le point complet** l'envoie à Claude
  pour ton agenda entier et tes mails, en lui donnant la météo et les rappels déjà lus : il ne les relit pas, la
  réponse arrive plus vite et coûte moins. **Actualiser** relit tout, Échap ferme.
  - *Rapide* : tout est lu en parallèle (`jervis/journee.py`) et gardé un moment ; la page n'attend jamais plus de
    `ATTENTE_S` (2,5 s) : ce qui traîne (Rappels quand l'app dort) arrive une seconde après, tout seul. Le survol
    du bouton prépare déjà les données (sans jamais ouvrir Rappels). Réglages en haut de `jervis/journee.py` : `CACHE_RAPPELS_S` (60 s),
    `CACHE_METEO_S` (15 min), `ATTENTE_S`.
  - *La météo* : la première fois, le panneau te demande ta ville (le bouton **Ville** la change, un nom vide
    l'oublie). Elle est gardée dans `espace/journee.json`. Seuls son nom (une fois) puis ses coordonnées partent
    chez Open-Meteo (gratuit, sans compte) ; rien d'autre ne sort du Mac.
  - *Les rappels* : la première fois, macOS demande si Steve peut piloter **Rappels** ; sinon Réglages Système ›
    Confidentialité et sécurité › Automatisation. Si l'app est fermée, il ne
    l'ouvre que quand tu cliques sur **Actualiser** (ou que tu lui demandes tes rappels), puis il la referme.
  - Comme tout le tableau, `/journee` ne répond qu'avec le jeton de la page.
- **Coder** (le bouton `</>`, à côté de Ma journée) : ton atelier, ouvert tout de suite, sans attendre Claude.
  À gauche, le **projet du moment** : le dernier dossier ouvert dans Cursor (ou VS Code), sinon le dépôt que tu as
  touché le plus récemment ; sa branche, ce qui reste à commiter, à pousser, à récupérer, les conflits. Les puces
  **Projets récents** en choisissent un autre (**Suivre Cursor** revient au dernier dossier de Cursor). À droite,
  trois cartes :
  - **Ouvrir** : le projet dans ton éditeur (Cursor par défaut, `JERVIS_EDITEUR`), dans **Claude Code** (un
    terminal s'ouvre dans le dossier avec `claude` lancé, sans autorisation Automatisation à donner), dans ton
    terminal (iTerm, puis Warp, sinon Terminal), dans le Finder, ou sa page **GitHub**.
  - **Demander à Steve** : *Où en est mon code*, *Revois mes changements* (bugs et oublis, il ne touche à rien),
    *Lance les tests* (le résultat à voix haute à la fin), *Écris le message de commit* (tu commites toi-même),
    *Mes PR et la CI*, et *Explique une erreur* (la saisie s'ouvre : colle l'erreur, il cherche). Chacune lui
    donne le nom et le dossier du projet.
  - **Serveurs locaux** : ce qui écoute sur tes ports (node, Python, rails…), son projet ; **Ouvrir** le met dans
    ton navigateur (`localhost:port`), **Arrêter** (deux appuis) lui envoie un SIGTERM. Jamais macOS, une app ni
    Steve lui-même (les mêmes règles que « libère le port 3000 »).
  - Tout se lit sur le Mac (le `storage.json` de Cursor, git, lsof, ps) : rien ne part ailleurs. Depuis ton
    téléphone, tu vois l'atelier, tu choisis le projet, tu arrêtes un serveur, tu ouvres GitHub et tu lui demandes
    quelque chose ; ce qui s'ouvrirait sur l'écran du Mac (éditeur, terminal, Finder, Claude Code, un port) reste
    devant le Mac. La page relit l'atelier toutes les 4 s tant qu'il est ouvert (`/coder`, avec le jeton de la
    page) ; `GARDE_S` (3 s), `PROJETS_MAX` (8 puces) et `TERMINAUX` sont en haut de `jervis/coder.py`.
- **Les boutons** (deux rangées, sous l'anneau) : couper ou rallumer le micro, ouvrir sa mémoire, discuter (le chat
  en grand), son briefing, **Ma journée** (le même panneau que le raccourci du chat, aussi sur ton téléphone),
  **Coder** (ton atelier, ci-dessus), sa ronde, son carnet de leçons, son journal, ses réglages, ton téléphone. Un bouton qui
  attend le Mac tourne autour de sa pastille.
- **Ton Mac** (sous les boutons, en grille de deux colonnes ; une seule sur un écran étroit) : utilisables du Mac
  comme de ton téléphone.
  - **Rester éveillé** : tu pars avec ton téléphone, le Mac reste allumé et joignable (Steve, ses agents, ton code
    qui tourne, ta session à distance). C'est `caffeinate`, l'outil d'Apple : l'écran peut s'éteindre, tout le
    reste tourne. Le voyant dit depuis quand (et jusqu'à quand) ; le choix survit à un redémarrage de Steve ou du
    Mac (`eveil.json`). Aussi dans la barre des menus : « Garder le Mac éveillé ». `JERVIS_EVEIL_HEURES` le coupe
    tout seul au bout de N heures. **Garde le capot ouvert** : capot fermé, macOS endort le Mac quand même (sauf
    sur secteur avec un écran externe branché). Sur batterie, la touche te le rappelle.
  - **Éteindre l'écran** : tout de suite, rien d'autre ne s'arrête (le Mac se verrouille s'il demande ton mot de
    passe au réveil).
  - **Couper le son** : coupe ou rallume le son du Mac (pratique s'il parle alors que tu es loin). À côté, **−** et
    **+** baissent ou montent le volume de 10 (monter rallume le son) ; la touche affiche le volume.
  - **Verrouiller** : le Mac se verrouille (⌃⌘Q, comme le menu Pomme) et l'écran s'éteint ; tout continue de tourner
    derrière. Il faut autoriser Steve dans Réglages Système › Confidentialité › Accessibilité ; sans ça, l'écran
    éteint verrouille quand même si ton Mac demande le mot de passe au réveil.
  - **Musique** : ⏯ lecture / pause, ⏮ morceau précédent et ⏭ suivant, dans Spotify ou Musique, **seulement s'il
    est déjà ouvert** (rien n'est lancé de loin) ; la touche dit ce qui joue (en lecture, en pause).
  - **Mode sombre** : passe le Mac en sombre, ou en clair s'il l'était ; le voyant dit où il en est (lu dans les
    préférences, sans piloter d'app). La première fois, macOS demande si Steve peut piloter « System Events ».
  - **Masquer les autres** : comme ⌥⌘H, toutes les apps sauf celle de devant sont masquées (rien n'est fermé, un
    clic dans le Dock les ramène). Pratique avant de partager ton écran.
  - **Éjecter les disques** : les clés, disques externes et images montées, avant de les débrancher. Un disque
    encore utilisé reste monté : rien n'est forcé.
  - **Voir l'écran** (sur ton téléphone seulement) : une photo de l'écran du Mac, réduite, pour voir où en est un
    téléchargement ou ce qui est resté ouvert. Elle ne va qu'à ta page (jamais à Claude) et n'est pas gardée ; une
    bulle le note sur le Mac. Il faut autoriser Steve dans Réglages Système › Confidentialité › Enregistrement de
    l'écran (sinon macOS ne montre que le fond d'écran).
  - **Presse-papiers** (sur ton téléphone seulement), dans les deux sens : lire ce que le Mac a copié (« Copier sur
    ce téléphone ») ou y mettre un texte (un lien, un code, une adresse) que tu colles ensuite avec ⌘V. Du texte
    seulement, 20 000 caractères au plus.
  - **Déverrouiller** (sur ton téléphone seulement) : ton mot de passe, tapé ici, est tapé sur l'écran de
    verrouillage du Mac, sans être gardé ni montré à Claude (voir « Le déverrouiller depuis ton téléphone »).
- **＋ Nouveau** (en haut de la conversation, et « Nouvelle conversation » dans le chat en grand) : il repart sur
  une conversation neuve, plus rapide (moins à relire), **sans rien oublier** : sa mémoire reste, et il garde un
  résumé de la précédente (« et la suite ? » marche). La colonne se vide ; l'historique, lui, garde tout.

La page est servie par Steve lui-même sur `http://127.0.0.1:8765` : elle n'existe que sur ce Mac, et tant qu'elle
n'est pas ouverte elle ne lui coûte rien. Le chat passe par la même porte : rien de ce que tu tapes ne sort du Mac
avant d'arriver à Claude, comme ce que tu dis. Écrire, lire le chat et répondre Oui / Non demandent le jeton secret
que seule la page reçoit (STOP aussi, `POST /stop` et `/stop/tout`) : un autre site ouvert dans ton navigateur ne
peut ni lire ni écrire à ta place, ni le faire taire. Il en
va de même pour l'historique (`GET /conversations`), lu dans `espace/conversations.jsonl` sur le Mac. Ce jeton change
à chaque démarrage de Steve : une page restée ouverte pendant un redémarrage se recharge seule pour prendre le
nouveau (au plus une fois par minute), en gardant ce que tu étais en train d'écrire. La mise en
forme est construite élément par élément (jamais de HTML recopié) et un lien n'est cliquable que s'il est en
http(s) : un texte piégé lu dans un mail ou une page ne peut rien glisser dans le tableau de bord.

**Ce que veulent dire les chiffres du Mac :**

- **Mémoire 90 %** : c'est normal. macOS remplit la mémoire avec tes apps pour qu'elles se rouvrent tout de
  suite. Ce qui compte, c'est la **pression** (le signal de macOS lui-même) : « sans pression » = tout va
  bien ; « sous pression » = il compresse et écrit sur le disque (le *swap*), le Mac ralentit : ferme des apps
  ou des onglets.
- **Processeur** : des pics sont normaux. Le verdict regarde les dernières mesures, pas un pic d'une seconde :
  « à fond » seulement s'il reste au-dessus de 85 %.
- **Disque** : garde 10 à 15 % de libre (▲ en dessous de 15 %, ✕ en dessous de 5 %). Pour faire de la place :
  Réglages Système › Général › Stockage.
- **Batterie** : ▲ sous 20 %, ✕ sous 10 %. Le temps restant n'apparaît que quand macOS a une vraie estimation. Les phrases de l'anneau (« je t'écoute », « je réfléchis »…) se changent
dans `ETATS`, dans `jervis/tableau.html` ; le nombre d'échanges de la colonne dans `TOURS` et la taille d'un
paquet de l'historique dans `HISTOIRE_PAGE` (`jervis/tableau.py`). Test : `PYTHONPATH=. .venv/bin/python tests/test_tableau.py`.

### Sur ton téléphone : le même tableau, et un bouton pour lui parler

Le même tableau de bord sur ton iPhone (ou ton Android), en plein écran depuis son icône, avec en bas un gros
bouton : **maintiens-le, parle, lâche**. Ta voix part à ton Mac, Whisper la transcrit **sur le Mac**, Steve fait
la demande comme si tu l'avais dite au micro, et il te **répond à voix haute sur ton téléphone**, comme tu l'as
choisi. Tu peux aussi lui écrire (il te dit aussi la réponse), appuyer sur STOP, mettre le micro du Mac en pause ou
arrêter un agent.

Sous l'anneau, la carte **Maintenant** : ce qu'il fait (il réfléchit, il t'écrit, l'agent qui travaille et sur quoi,
sa dernière action), sa question oui/non en grand s'il en a une, et quatre tuiles (la batterie du Mac, ses agents en
cours, vos échanges du jour et ce qu'il retient de toi, ta part de Claude utilisée et quand elle repart à zéro).
Puis **Il te répond**, un choix que ton téléphone retient :

| Choix | Ce que tu entends |
|---|---|
| **Sa voix** (par défaut) | sa voix à lui : le Mac la fabrique (sa voix locale, comme ses vocaux iMessage) et l'envoie à ton téléphone. Quelques secondes de plus ; si elle n'y arrive pas, la voix de l'iPhone prend le relais |
| **iPhone** | la voix française de l'iPhone, tout de suite |
| **Écrit** | rien : la réponse reste écrite |

Le petit haut-parleur du dock passe d'**Écrit** à ta dernière voix et retour. STOP, le bouton pour parler ou un
oui/non le font taire. Il ne dit que la réponse à ce que tu viens de dire ou d'écrire depuis le téléphone (ses
questions comprises), et une longue réponse s'arrête au bout de `JERVIS_TELEPHONE_VOCAL_MAX` caractères avec « la
suite est à l'écran ». Le son de sa voix ne quitte jamais ton réseau : fait sur le Mac, envoyé par Tailscale à ton
téléphone, et seuls les 12 derniers restent dans le dossier temporaire du Mac.

**Un seul endroit à la fois.** Quand tu lui parles sur ton téléphone, le micro du Mac t'entend aussi, puis entend sa
réponse sortir du téléphone. Alors, dès que tu tiens le bouton pour parler, sa voix sur le Mac s'arrête, et tant
que le téléphone t'écoute, attend sa réponse ou te la lit, le Mac ne dit rien (ce qu'il aurait dit s'écrit dans le
chat, et ses annonces attendent) et ne prend pas ce que son micro entend. Il ne te répond donc qu'au téléphone.
Ça s'arrête seul `JERVIS_TELEPHONE_APRES_S` secondes après sa réponse (2 s après la fin de sa lecture) ;
`JERVIS_TELEPHONE_MAC_MUET=non` : comme avant.

**Rien n'est mis sur Internet.** Le lien passe par [Tailscale](https://tailscale.com) (gratuit), un réseau privé
chiffré entre tes appareils : la page n'est visible que d'eux, sur `https://<ton-mac>.<ton-réseau>.ts.net`, avec un
vrai certificat (sans lui, l'iPhone refuse le micro à une page). Le serveur de Steve reste sur `127.0.0.1`, et
jamais de Funnel (la page publique de Tailscale) : une requête qui en vient est refusée.

1. Installe **Tailscale** sur le Mac (Mac App Store) et sur ton téléphone, connectés **au même compte**.
2. Sur le Mac, dans le tableau de bord, touche **Téléphone** : il publie la page sur ton réseau (`tailscale serve`)
   et affiche son adresse et un **code à 6 chiffres**. La première fois, Tailscale peut demander d'autoriser HTTPS
   pour ton réseau : le lien s'affiche, un clic, puis rappuie sur Téléphone.
3. Sur le téléphone, ouvre l'adresse dans Safari, puis **Partager › Sur l'écran d'accueil**.
4. Ouvre-la **depuis l'icône** (elle a sa propre mémoire, séparée de Safari) et tape le code.

C'est fait pour un an : le téléphone garde un cookie, et seule son empreinte est rangée sur le Mac
(`espace/telephones.json`, 8 appareils au plus). Le code vaut 5 minutes, une seule fois, et tombe après 5 erreurs.
**Oublier mes téléphones** (au même endroit, deux clics) les déconnecte tous et retire la page de ton réseau.

**Ton téléphone, ses mains là-bas.** Le travail lourd (chercher, écrire, trier, ses agents) reste sur le Mac ; le
dernier geste se fait sur ton téléphone. Il pose dans le chat un gros bouton que tu touches une fois (outil
`sur_le_telephone`) :

| Tu dis | Le bouton |
|---|---|
| « Appelle Paul » | **Appeler** : il cherche le numéro, ton téléphone appelle avec ton forfait (pas le Mac) |
| « Dis à Marc que j'arrive » | **SMS**, **WhatsApp** ou **Mail**, déjà écrit : tu n'as qu'à envoyer |
| « Emmène-moi chez Marc » | **Itinéraire** dans Plans (à pied, en voiture, en transports) |
| « Ouvre le site de la SNCF », « lance Spotify » | **Ouvrir** une page (https) ou une app |
| « Mets le mode concentration » | **Raccourci** : un de tes Raccourcis iOS, avec un texte s'il en faut un |
| « Envoie-moi le billet » | **Fichier** : un PDF, une photo, un billet du Mac, ouvert sur ton téléphone |
| « Copie-moi l'adresse » | **Copier**, ou **Partager** un lien ou un texte |

Un bouton touché reste coché. Il ne pose que des liens sûrs : `tel:`, `sms:`, `mailto:`, https, les apps connues,
jamais `javascript:`, `file:` ni `data:`. Un fichier du Mac s'ouvre sous un numéro au hasard, une heure, s'il fait
au plus `JERVIS_FICHIER_MAX_MO` Mo, et seulement s'il est dans ton dossier perso : jamais un dossier caché
(`~/.ssh`…), `~/Library`, un `.env` ou un fichier à secrets (comparé sans la casse : le disque du Mac ouvre
`~/LIBRARY` comme `~/Library`), ni ses réglages et sa mémoire. Pour qu'il connaisse tes Raccourcis :
`JERVIS_RACCOURCIS_TELEPHONE="Mode concentration, Trajet maison"`.

**Ce que tu lui envoies.** Le trombone joint des photos ou des fichiers (6 au plus par message, `JERVIS_DEPOT_MAX_MO`
Mo chacun), rangés sur le Mac dans `espace/telephone/` sous un nom daté, jamais par-dessus un autre ; il les lit
avant de répondre (« c'est quoi cette plante ? », « résume ce PDF »). La punaise lui envoie où tu es, une fois,
pour ce message (la météo, un trajet, ce qu'il y a autour). Les programmes (`.exe`, scripts…) sont refusés.

Sur le téléphone, tout est fait pour le pouce : des boutons d'au moins 44 points, la saisie en pleine largeur avec
ses boutons dessous, les quatre choix « pendant qu'il travaille » sur deux rangées, et rien ne déborde sur le côté.

Depuis le téléphone, il sait que tu n'es pas devant le Mac : pas de commande en administrateur (la fenêtre du mot
de passe s'ouvrirait là-bas), pas de bouton qui ouvre un fichier sur l'écran du Mac, ni les Réglages ni ton compte
Claude. Tests : `PYTHONPATH=. .venv/bin/python tests/test_poche.py` et `tests/test_mobile.py` (ses boutons, ce
que tu lui envoies, les quatre choix et « Lui dire… », sans Claude ni réseau).

## Réglages

### La page Réglages

Menu de l'icône → **Réglages…**, le bouton *Réglages* du tableau de bord, ou `./reglages.command` (marche aussi
avant son premier lancement). La page est en français, English, 中文 ou ქართული.

- **Ton compte Claude** : connecté ou non, et quel abonnement. *Se connecter* ouvre le Terminal sur
  `claude auth login` : tu te connectes chez Claude, la page ne voit jamais ton mot de passe ni ton adresse.
- **Son nom** (Steve, Max, Léa…), **ta langue principale**, **les langues que tu lui parles**, **sa voix locale**,
  **sa voix Microsoft**, **son modèle** (sonnet, opus, haiku), **sa vitesse de réponse** (`low`, le défaut, répond
  le plus vite ; `medium` ou `high` réfléchissent plus avant de parler), **sa vitesse de parole** (lente, normale,
  rapide, très rapide ; ou « parle plus vite » à voix haute).
- **Le micro et ton Mac** : **le micro** (`écouteurs`, le défaut : celui de tes AirPods ou de ton casque dès que tu
  les branches ; `auto` : celui du Mac pour des AirPods, qui gardent leur bon son ; `système` : celui de macOS),
  **déverrouiller depuis ton téléphone**, **Mac verrouillé : pas de gestes à l'écran**, **garder l'écran allumé
  pendant qu'il travaille**, **reverrouiller ensuite**. Chacun a sa variable (`JERVIS_MICRO`, `JERVIS_DEVERROUILLER`,
  `JERVIS_VERROU`, `JERVIS_RESTER_EVEILLE`, `JERVIS_REVERROUILLER`).
- *Enregistrer* écrit `reglages.json` (à la racine, lisible par toi seul, jamais dans le dépôt). Relance-le ensuite.

Une variable `JERVIS_…` l'emporte toujours sur la page (la page te dit lesquelles sont en place).
`JERVIS_REGLAGES=non` ignore le fichier ; `JERVIS_REGLAGES=/chemin/autre.json` en prend un autre. Le fichier
accepte aussi n'importe quel réglage ci-dessous sans le préfixe : `{"VITESSE": "+0%", "SEUIL_VAD": "0.3"}`.

### Les variables

Tu peux changer chaque réglage avec une variable d'environnement, par exemple :

    JERVIS_VOIX_NEURONALE=fr-FR-HenriNeural JERVIS_SEUIL_VAD=0.3 .venv/bin/python -m jervis

| Variable | Défaut | Rôle |
|---|---|---|
| `JERVIS_VOIX_LOCALE` | giovanni (ou ton choix dans `voix_choisie.txt`) | sa voix fabriquée sur le Mac : `giovanni`, `estelle`, `javert`, `juergen`… ; `non` = la voix Microsoft ci-dessous |
| `JERVIS_VOIX_LOCALE_VOLUME` | 1.0 | volume de sa voix locale (0.8 = un peu moins fort) |
| `JERVIS_VOIX_LOCALE_LANGUE` | french | le modèle de sa voix locale |
| `JERVIS_VOIX_NEURONALE` | fr-FR-RemyMultilingualNeural | voix Microsoft, en secours ou si la voix locale est coupée : `fr-FR-HenriNeural`, `fr-FR-VivienneMultilingualNeural` (femme)… ; `non` = voix macOS |
| `JERVIS_VITESSE` | +8% | sa vitesse de parole, pour toutes ses voix (de `-30%` à `+60%`, ou `lente`, `normale`, `rapide`, `tres_rapide`). « Parle plus vite », « ralentis », « parle normalement » la changent à la voix, et Steve lui-même peut la changer (`changer_reglage`) |
| `JERVIS_OBSIDIAN` | (vide) | le chemin de ton coffre Obsidian : sa mémoire, son carnet, son lexique et ses objectifs y vivent (dossier « Steve ») ; vide = fichiers dans `~/Jervis` |
| `JERVIS_INSTANTANE` | oui | les ordres simples (défiler, raccourcis, ouvrir une app ou un site connu, cliquer sur un mot vu à l'écran, volume, heure, et leurs enchaînements) partent sans Claude ; `non` = tout passe par Claude |
| `JERVIS_VISION` | oui | son regard : il lit l'écran en continu (aucune image gardée sur le disque) ; `non` = éteint |
| `JERVIS_VISION_DEMANDE` | oui | il ne regarde l'écran que si ta phrase en parle (« regarde », « clique sur… », « cette page ») ; `non` = à chaque phrase |
| `JERVIS_VISION_CONTINU` | non (oui sans la demande) | il garde les yeux ouverts au calme entre deux conversations (il sait ce que tu faisais) ; `non` = fermés après `JERVIS_VISION_VEILLE_S` |
| `JERVIS_VISION_PAS_S` | 0.5 | pendant que vous parlez, l'écart minimum entre deux lectures, en secondes (au calme : 4 fois plus, 2 s au moins) |
| `JERVIS_VISION_VEILLE_S` | 120 | il passe au calme (ou ferme les yeux) ce nombre de secondes après ta dernière phrase |
| `JERVIS_VISION_ECHELLE` | 1.5 | finesse de l'image lue (1 = un pixel par point d'écran, plus léger mais moins juste sur les petits textes ; 2 au plus) |
| `JERVIS_VISION_PRECIS` | oui | lecture précise (un peu plus lente) ; `non` = lecture rapide, moins juste sur les petits textes |
| `JERVIS_VISION_CLAUDE` | 1500 | combien de caractères de l'écran sont joints à ta phrase pour Claude ; `0` = rien |
| `JERVIS_VISION_IMAGE` | 1024 | l'image de l'écran jointe à ta phrase (numéros et secrets au noir), en pixels de côté ; `0` = pas d'image (capture à la demande) |
| `JERVIS_VISION_IMAGES_MAX` | 30 | images jointes au plus par conversation ; au-delà, capture à la demande |
| `JERVIS_ENDIRECT` | oui | « regarde avec moi » : le direct avec Gemini Live (`non` : coupé) |
| `JERVIS_GEMINI_CLE` | (vide) | ta clé Gemini ; vide : celle rangée dans le Trousseau (« range ma clé Gemini ») |
| `JERVIS_ENDIRECT_MODELE` | gemini-live-1 | le modèle Gemini Live |
| `JERVIS_ENDIRECT_VOIX` | Charon | sa voix pendant le direct (Kore, Puck, Orus, Aoede…) |
| `JERVIS_ENDIRECT_LANGUE` | fr | la langue de sa voix (sans elle, accent américain) |
| `JERVIS_ENDIRECT_IMAGE` | 1280 | côté des images envoyées, en pixels (plus petit : moins cher, petit texte moins lisible) |
| `JERVIS_ENDIRECT_PAS_S` | 1 | au plus une image toutes les N secondes (Gemini n'en prend pas plus d'une par seconde) |
| `JERVIS_ENDIRECT_RESOLUTION` | (vide) | `low` / `medium` / `high` : jetons par image chez Gemini ; vide : son défaut |
| `JERVIS_ENDIRECT_CONTEXTE` | 32000 | jetons qu'il garde en tête (moins : moins cher, il oublie plus vite) |
| `JERVIS_ENDIRECT_SILENCE_S` | 90 | fin du direct après N s sans que personne ne parle |
| `JERVIS_ENDIRECT_MAX_MIN` | 15 | fin du direct au bout de N minutes |
| `JERVIS_ENDIRECT_PAUSE_MS` | 500 | ta pause qui clôt ta phrase : il répond après N ms (plus petit : plus vif, mais il peut te couper ; 0 : la pause de Gemini) |
| `JERVIS_ENDIRECT_TOUT_VOIR` | oui | il voit l'écran même quand personne ne parle (`non` : seulement pendant que quelqu'un parle) |
| `JERVIS_ENDIRECT_APRES_GESTE_S` | 0.4 | après un geste réussi, l'écran d'après part N s plus tard, avant sa réponse (0 : non) |
| `JERVIS_ENDIRECT_CONFIRMER` | oui | ce que Gemini confie à Claude attend ton oui de vive voix (`non` : plus de question) |
| `JERVIS_ENDIRECT_REPERES` | oui | un numéro jaune sur chaque bouton de l'image : il clique par numéro (`non` : il vise au pixel) |
| `JERVIS_ENDIRECT_REPERES_MAX` | 60 | au plus N numéros par image (plus : plus de choix, image plus chargée) |
| `JERVIS_ENDIRECT_REPERES_S` | 0.6 | temps max pour lire les boutons d'une fenêtre, en secondes (une page énorme : il s'arrête aux premiers) |
| `JERVIS_VOIX_DIRECTE` | oui | garde une connexion ouverte avec la voix Microsoft pendant qu'il réfléchit (sa première phrase part plus vite) ; `non` = une connexion neuve par phrase |
| `JERVIS_SEUIL_VAD` | 0.5 | baisse-le (0.3) s'il ne t'entend pas, monte-le (0.7) s'il réagit au bruit |
| `JERVIS_PRENOM` | Steve | le nom auquel il répond et qu'il se donne (`Jarvis` = l'ancien) |
| `JERVIS_LANGUE` | fr | ta langue principale : ses annonces, ses « Voyons… », sa voix de tous les jours (`en`, `zh`, `ka`, `es`…) |
| `JERVIS_LANGUES` | ta langue principale et l'anglais | les langues que tu lui parles : `fr,en,zh,ka`, ou `toutes` (voir [Ses langues](#ses-langues-中文-english-ქართული)) |
| `JERVIS_UNE_VOIX` | oui | une seule voix pour tout ce qu'il dit, et ses « Voyons… » dans ta langue principale ; `non` : la voix de chaque langue |
| `JERVIS_VOIX_ZH`, `JERVIS_VOIX_KA`, `JERVIS_VOIX_EN`… | une voix par langue | sa voix Microsoft dans cette langue (`zh-CN-XiaoxiaoNeural`, `ka-GE-EkaNeural`…) |
| `JERVIS_REGLAGES` | `reglages.json` | le fichier de la page Réglages ; `non` = l'ignorer |
| `JERVIS_TOUCHE_FN` | oui | la touche fn (🌐) le réveille sans dire son nom ; `non` l'éteint |
| `JERVIS_MOTCLE_MODELE` | (aucun) | modèle de mot de réveil : `hey_jarvis` (fourni) ou le chemin de ton `.onnx` « Hey Steve » |
| `JERVIS_DETECTION` | whisper | `whisper` = son nom dans la phrase transcrite ; avec un modèle de mot de réveil : `hybride` (par défaut alors) = l'un ou l'autre, `motcle` = seulement le mot de réveil |
| `JERVIS_SEUIL_MOTCLE` | 0.5 | baisse-le (0.3) s'il rate le mot de réveil, monte-le (0.7) s'il se réveille tout seul |
| `JERVIS_BOOST_NOM` | 0 (4 pour Jarvis) | souffle son nom à Parakeet quand il ne l'a pas trouvé ; inutile pour Steve (il ferait entendre « steve » dans « steak ») |
| `JERVIS_FIN_INTELLIGENTE` | oui | `non` = fin de phrase après un silence fixe (`JERVIS_SILENCE_END_S`, 0.8 s) |
| `JERVIS_SILENCE_COURT_S` | 0.35 | pause après laquelle il commence à se demander si tu as fini (puis toutes les 0,25 s) |
| `JERVIS_DEVANCE_S` | 0.2 | dès cette pause, il commence à écrire ta phrase sans attendre d'être sûr que tu as fini (jeté si tu reprends) ; 0 = il attend la fin |
| `JERVIS_SILENCE_MAX_S` | 2.5 | pause après laquelle il coupe quoi qu'il arrive |
| `JERVIS_SEUIL_FIN` | 0.8 | certitude qu'il lui faut juste après un blanc : monte-le (0.9) s'il te coupe encore |
| `JERVIS_SEUIL_FIN_TARD` | 0.3 | certitude qui lui suffit à la fin de `SILENCE_MAX_S` (il devient moins exigeant au fil de ta pause) |
| `JERVIS_SUITE_PHRASE_S` | 5 | phrase qui finit en l'air (« tu peux ouvrir… ») : le temps qu'il attend la suite, en silence |
| `JERVIS_SUITE_SANS_POINT_S` | 1.5 | phrase de 3 mots ou plus sans point final : le temps qu'il attend encore (monte-le à 2.5 s'il te coupe) |
| `JERVIS_SUITE_HESITATION_S` | 4 | tu réfléchis à voix haute (« euh », « du coup », « en fait »… en fin de phrase) : le temps qu'il attend la suite |
| `JERVIS_ENCORE_S` | 1.2 | tu parlais encore quand il a repris ta phrase : il écoute au moins ce temps-là pour avoir la fin |
| `JERVIS_AVANT_PAROLE_S` | 0.32 | le son gardé juste avant que ta voix soit détectée (pour ne pas manger ta première syllabe) |
| `JERVIS_MIN_PAROLE_S` | 0.35 | en dessous de ce temps de parole, c'est un bruit (clic, toux), pas une phrase |
| `JERVIS_ENTRE_QUESTIONS_S` | 0.25 | pendant ta pause, tous les combien il se redemande si tu as fini |
| `JERVIS_FUSION_S` | 8 | tu reprends la parole avant qu'il ait répondu : pendant ce temps-là, il recolle les deux bouts et repart de la phrase entière |
| `JERVIS_FUSIONS_MAX` | 3 | combien de fois de suite il recolle (après, ce que tu ajoutes passe juste après sa réponse) |
| `JERVIS_RETENUE_S` | 3.2 | tant que tu parles, il retient sa réponse : ce temps-là après le début de ta voix |
| `JERVIS_RETENUE_MAX_S` | 6 | et jamais plus que ça en tout (une télé allumée ne doit pas le rendre muet) |
| `JERVIS_COUPER_SI_TU_PARLES` | oui | `non` = parler par-dessus lui ne le coupe plus (seulement son nom ou « stop ») |
| `JERVIS_MOTS_POUR_COUPER` | 3 | nombre de mots qu'il te faut dire par-dessus lui pour qu'il se taise |
| `JERVIS_COUPURE_S` | 0.5 | secondes de ta voix par-dessus la sienne avant que sa voix s'arrête net pour t'écouter (elle repart si ce n'était pas pour lui) ; `0` = il baisse seulement la voix |
| `JERVIS_ECOUTE_PENDANT_TRAVAIL` | oui | tu lui parles pendant qu'il travaille en silence : ta phrase lui est glissée tout de suite (ou il s'arrête et te répond) ; `non` = elle attend la fin de son travail |
| `JERVIS_MOTS_POUR_COUPER_ARRETE` | 2 | … et une fois sa voix arrêtée, les mots qu'il te faut pour qu'il se taise pour de bon |
| `JERVIS_STOP_TOUTE_VOIX` | oui | `non` = seul un « stop » de ta voix reconnue le fait taire (une télé ne pourra plus) |
| `JERVIS_ECHO_MARGE_S` | 1.5 | un « stop » n'est pris pour l'écho de sa voix que s'il l'a dit dans ces secondes-là |
| `JERVIS_STT` | parakeet | `whisper` pour l'ancien moteur de transcription |
| `JERVIS_DEUXIEME_AVIS` | oui | `non` = il ne réécoute plus en français les deux ou trois mots sortis en anglais (0,4 s de gagné sur ces phrases-là) |
| `JERVIS_ANTI_ECHO` | oui | `non` pour le couper (par ex. si ton micro a déjà le sien) |
| `JERVIS_MICRO` | ecouteurs | le micro quand tu branches un casque : `ecouteurs` = celui de tes AirPods / casque (Bluetooth, USB), celui du Mac quand tu les enlèves ; `auto` = celui de macOS, sauf AirPods / Bluetooth / iPhone (alors celui du Mac, les AirPods gardent leur bon son) ; `systeme` = toujours celui de macOS ; ou un bout de son nom (`Yeti`) |
| `JERVIS_SURVEILLANCE_SON_S` | 1.5 | toutes les combien de secondes il regarde si un casque a été branché ou si le micro est tombé |
| `JERVIS_DEBRUITAGE` | detection | `tout` = débruite aussi ce qui est transcrit ; `non` = coupé |
| `JERVIS_CHUCHOTEMENT` | oui | `non` = plus de gain, plus de second détecteur de voix ni de réponse plus basse (l'écoute d'avant) |
| `JERVIS_GAIN_MAX` | 10 | combien il peut monter ton micro quand tu parles bas (×10 = +20 dB ; 16 s'il rate encore tes chuchotements) |
| `JERVIS_BRUIT_MAX_DB` | -45 | le bruit de fond n'est jamais monté au-dessus : baisse-le (-50) si un ventilateur le réveille |
| `JERVIS_NIVEAU_VOIX_DB` | -26 | une voix n'est jamais montée plus fort que ça (une voix normale passe donc telle quelle) |
| `JERVIS_SEUIL_VAD_BRUT` | 0.6 | le second détecteur (son non débruité, chuchotements) : baisse-le (0.5) s'il rate tes chuchotements, monte-le (0.75) s'il réagit au bruit |
| `JERVIS_DOUBLE_ECOUTE` | oui | une phrase chuchotée est aussi écoutée par Whisper ; s'il comprend autre chose, Claude reçoit les deux versions (~0,4 s de plus) |
| `JERVIS_SEUIL_CHUCHOTE` | 0.15 | sous cette part de voix « qui vibre », la phrase est chuchotée |
| `JERVIS_SEUIL_VOIX_CHUCHOTE` | 0.3 | le seuil de ta voix pour une phrase chuchotée (si ta voix est apprise) : baisse-le (0.2) s'il ignore tes chuchotements, monte-le (0.4) s'il écoute ceux de la télé |
| `JERVIS_VOLUME_CHUCHOTE` | 0.35 | son volume quand tu viens de lui chuchoter (1 = il répond normalement) |
| `JERVIS_SEUIL_VOIX` | 0.5 | si ta voix est apprise : baisse-le (0.4) s'il t'ignore, monte-le (0.6) s'il écoute les autres (phrases de `VOIX_LONGUE_S` et plus, et les « oui » sensibles) |
| `JERVIS_SEUIL_VOIX_COURTE` | 0.42 | le seuil des phrases les plus courtes (`MIN_VERIF_VOIX_S`) ; entre les deux, il descend en douceur |
| `JERVIS_VOIX_LONGUE_S` | 2 | à partir de ce temps de parole, le seuil plein (`SEUIL_VOIX`) |
| `JERVIS_MIN_VERIF_VOIX_S` | 0.8 | en dessous, trop court pour juger la voix : la phrase passe |
| `JERVIS_SEUIL_VOIX_REVEIL` | 0.42 | seuil au plus quand le mot de réveil a été entendu par son modèle |
| `JERVIS_VOIX_CENTRES` | 4 | nombre d'empreintes de ta voix (`1` = une seule, comme avant) |
| `JERVIS_ECART_CENTRE` | 0.5 | une empreinte en plus doit ressembler au moins autant à ta voix de départ |
| `JERVIS_VOIX_PLANCHER` | 0.3 | une phrase reconnue seulement par une empreinte en plus doit ressembler au moins autant à ta voix de départ |
| `JERVIS_DIAGNOSTIC_VOIX` | non | `oui` = chaque phrase écrit son score de voix dans `jervis.log` (pour régler les seuils) |
| `JERVIS_APPRENDRE_VOIX` | oui | il apprend ta voix tout seul (4 phrases où tu dis son nom), puis l'affine à chaque phrase de toi |
| `JERVIS_SEUIL_APPRENDRE` | 0.65 | il n'affine ta voix qu'avec les phrases où il est au moins aussi sûr que c'est toi |
| `JERVIS_CONFIRMATION_VOIX` | oui | un « oui » sensible doit être de ta voix (si elle est apprise) ; `non` pour couper |
| `JERVIS_MODELE` | sonnet | modèle Claude (`sonnet` = Sonnet 5.6, conseillé ; `opus` = Opus 5.6, plus fort mais plus lent). Dans tous les réglages de modèle, un nom complet (`claude-…`) marche aussi, pour choisir une version précise |
| `JERVIS_REFLEXION` | oui | `non` = il ne réfléchit plus avant de répondre (un peu plus rapide, moins malin) |
| `JERVIS_RELANCE_ACTION` | oui | il te rend la balle après un ordre : relancé une fois pour le faire (jamais pour payer, envoyer, répondre à quelqu'un, publier, réserver, résilier, supprimer, ni après un refus). `non` = il attend ta réponse |
| `JERVIS_EFFORT` | low | `low` = le plus rapide à l'oral (sa première phrase arrive 0,2 à 0,3 s plus tôt) ; `medium`, `high` = réfléchit plus. Les grosses tâches partent chez l'expert, qui garde son effort |
| `JERVIS_DEBUT_TOT_CARACTERES` | 35 | une longue première phrase part à la voix dès sa première virgule (après au moins ce nombre de caractères et 6 mots) au lieu d'attendre le point ; `0` = il attend toujours le point |
| `JERVIS_FOLLOW_UP_S` | 30 | secondes pour commencer ta phrase suivante sans redire son nom (repart à chaque échange) |
| `JERVIS_FOLLOW_UP_QUESTION_S` | 45 | pareil, quand il vient de te poser une question |
| `JERVIS_DISCUSSION_S` | 600 | en mode « on discute » : combien de silence avant qu'il repasse en veille |
| `JERVIS_CHRONO` | oui | après chaque réponse, une ligne grise « ⏱ 1,6 s (fin de phrase · texte · Claude · voix) » : où passe son temps de réponse. Dans le direct Gemini, deux lignes de plus : « sa voix N s après ta dernière parole entendue » et « N geste(s) rendu(s) à Gemini en N s » |
| `JERVIS_PATIENCE` | non | `oui` = il lâche un petit « Voyons… » quand il réfléchit longtemps |
| `JERVIS_PATIENCE_S` | 1.8 | après combien de secondes de silence il dit « Voyons… » |
| `JERVIS_PHRASES_PATIENCE` | Voyons…\|Alors…\|Une seconde.\|Je regarde. | ses petites phrases d'attente, séparées par `\|` |
| `JERVIS_VOLUME_SI_TU_PARLES` | 0.35 | volume de sa voix quand tu commences à parler (1 = il ne baisse pas) |
| `JERVIS_CURSOR_CIBLE` | claude_code | « mets ça dans Cursor » sans préciser : `claude_code` = l'extension Claude Code (l'onglet déjà ouvert), `agent` = le chat de l'agent de Cursor |
| `JERVIS_CHROME_PERSO` | oui | `non` = il n'utilise plus ton Chrome, seulement le sien |
| `JERVIS_CHROME_APP` | *(le premier installé)* | ton navigateur, s'il est bâti sur Chrome : `Google Chrome`, `Cra`, `Brave Browser`, `Microsoft Edge` |
| `JERVIS_MODELE_EXPERT` | opus | modèle de ses agents (Opus 5.6) : vidéos, travail complexe, lots et boucles |
| `JERVIS_MODELE_AGENT_SIMPLE` | sonnet | modèle d'un agent pour une petite tâche simple (une vidéo reste toujours chez l'expert) |
| `JERVIS_EFFORT_EXPERT` | medium | effort de ses agents (`high`, `xhigh` ou `max` pour les tâches très dures : plus lent, et ton forfait part plus vite) |
| `JERVIS_AGENTS_LEGERS` | oui | `non` = ses agents repartent avec tous les outils chargés et toute ta mémoire (près de trois fois plus de jetons au départ) |
| `JERVIS_AGENTS_MEMOIRE` | 12000 | caractères de souvenirs et de leçons triés pour chaque agent, en plus de tes règles (`0` = toute ta mémoire) |
| `JERVIS_CONNECTEURS` | Gmail, Google Calendar, Google Drive, Zapier | connecteurs claude.ai à garder (chacun se connecte sur claude.ai → Paramètres → Connecteurs) |
| `JERVIS_MAC` | oui | `non` = il ne pilote plus les apps du Mac (Peekaboo) |
| `JERVIS_PEEKABOO_MCP` | @steipete/peekaboo@4.9.8 | version de Peekaboo |
| `JERVIS_MCP_GRATUITS` | tous | les serveurs MCP gratuits en plus : `tous`, `aucun`, ou une liste (`deepwiki,context7,wikipedia`) |
| `JERVIS_RECHERCHE_OUTILS` | (vide) | passé à Claude Code (`ENABLE_TOOL_SEARCH`) : `true` = les extras toujours derrière ToolSearch, `false` = tout chargé, `auto:10` = le seuil ; vide = son réglage |
| `JERVIS_MEFIANCE` | oui | `non` = plus de questions ni de cage juste après un texte venu d'ailleurs : seul l'argent (et un numéro d'urgence) passe encore par toi. À tes risques (voir « Ce qu'il te demande encore ») |
| `JERVIS_WHATSAPP_GESTES` | oui | `non` = plus aucun geste à l'écran dans WhatsApp (il n'y reste que `envoyer_whatsapp` et le vocal) |
| `JERVIS_IPHONE_ECRAN` | oui | Ses gestes sur ton iPhone par la Recopie de l'iPhone : `oui` = ton oui une fois par demande, `libre` = sans question (sauf après une page ou un mail lus), `non` = il n'y touche pas |
| `JERVIS_ADMIN` | oui | `non` = plus de commande en administrateur (`commande_admin`) |
| `JERVIS_ADMIN_DELAI_S` | 300 | le temps de taper ton mot de passe dans la fenêtre de macOS, puis que la commande finisse |
| `JERVIS_ALIMENTATION_DELAI_S` | 10 | après ton oui pour éteindre ou redémarrer, le temps pendant lequel « annule » l'arrête |
| `JERVIS_ALIMENTATION_LIBRE` | non | `oui` = en mode autonome, il éteint, redémarre ou ferme ta session sans te demander (toujours avec le délai et « annule » ; la question revient après une page ou un mail lus si la méfiance est là ; jamais depuis une boucle ni l'autopilote) |
| `JERVIS_TELEPHONE` | oui | `non` = le tableau de bord ne répond plus qu'au Mac (plus de téléphone) |
| `JERVIS_TELEPHONE_HOTE` | auto | le nom du Mac sur ton réseau Tailscale (`mac.tailnet.ts.net`), si la détection échoue |
| `JERVIS_TELEPHONE_CODE_MIN` | 5 | combien de minutes vaut le code à 6 chiffres |
| `JERVIS_TELEPHONE_PAROLE_MAX_S` | 60 | le bouton pour parler s'arrête seul au bout de ce temps |
| `JERVIS_TELEPHONE_VOCAL_MAX` | 1200 | au-delà de ce nombre de caractères, sa voix lit le début de la réponse sur ton téléphone et te dit que la suite est à l'écran |
| `JERVIS_TELEPHONE_MAC_MUET` | oui | quand tu lui parles sur ton téléphone, le Mac se tait et n'écoute pas son micro : il ne te répond qu'au téléphone (`non` : comme avant) |
| `JERVIS_LECTURE_MAX` | 30000 | `lire_document` et `lire_page` : au plus ce nombre de caractères d'un coup (la suite ensuite) ; plus petit = moins de jetons |
| `JERVIS_TELEPHONE_APRES_S` | 8 | combien de secondes le Mac reste ainsi après sa réponse, le temps que ton téléphone commence à la lire |
| `JERVIS_EVEIL_HEURES` | 0 | « Rester éveillé » se coupe tout seul au bout de N heures (0 = seulement quand tu l'éteins) |
| `JERVIS_CONFIRMATIONS` | autonome | `autonome` = il fait tout seul, il ne demande que pour l'argent ; `confiance` = il confirme ce qui détruit, les secrets, le Terminal et ce qui ne vient pas de toi ; `essentielles` = en plus, chaque message envoyé ; `toutes` = avant chaque création ou modification |
| `JERVIS_OUBLI_MIN` | 480 | après cette pause, conversation neuve (il garde sa mémoire et vos 3 derniers échanges) : moins cher et plus rapide. Elle est préparée en fond pendant la pause : ta phrase suivante n'attend plus les 2 s du /clear |
| `JERVIS_CONTEXTE_1M` | oui | `non` = mémoire de travail plafonnée à 200 000 jetons au lieu d'un million |
| `JERVIS_CONTEXTE_COMPACT` | 50 | à partir de quelle part de sa mémoire de travail (en %) il fait de la place, lui et ses agents ; jamais avant |
| `JERVIS_CONTEXTE_MAX` | 500000 (la moitié) | le même seuil, fixé en jetons ; il passe avant le pourcentage. 0 = Steve ne repart jamais à neuf, Claude Code décide seul |
| `JERVIS_COUT` | oui | `non` = ne plus afficher « 💰 … » après chaque réponse |
| `JERVIS_TACHES_MAX` | 12 | nombre d'agents de fond en même temps ; les suivants attendent leur place |
| `JERVIS_REPRISE_TACHES` | demande | les agents coupés par un redémarrage de Steve : `demande` les garde de côté jusqu'à ton « reprends mes tâches » (le journal dit combien attendent) ; `oui` les relance tout seuls au démarrage ; `non` les oublie |
| `JERVIS_REPRISE_ECHEC` | 3 | un agent de fond coupé par une panne passagère (serveur de Claude occupé, connexion coupée) repart tout seul dans sa session, ce nombre de fois d'affilée au plus, après 10 s, 1 min puis 5 min (0 = jamais) |
| `JERVIS_REPRISE_LIMITE_H` | 6 | ton abonnement est épuisé : l'agent attend l'heure où il se libère, si c'est dans moins de ce nombre d'heures, et repart tout seul (0 = jamais). Avant de refaire un envoi ou une inscription, il vérifie s'il est déjà passé |
| `JERVIS_SOUS_AGENTS` | oui | chaque agent de fond peut confier ses morceaux indépendants à des sous-agents ; `non` = chacun travaille seul |
| `JERVIS_RACCOURCIS_TELEPHONE` | (aucun) | tes Raccourcis iOS qu'il peut te proposer d'un toucher, séparés par des virgules |
| `JERVIS_DEPOT_MAX_MO` | 25 | taille max d'une photo ou d'un fichier que ton téléphone lui envoie |
| `JERVIS_FICHIER_MAX_MO` | 60 | taille max d'un fichier du Mac qu'il t'ouvre sur ton téléphone |
| `JERVIS_ANNONCE_CALME_S` | 1.2 | le blanc qu'il attend (personne ne parle) pour te dire ce qu'il a à te dire : tâche finie, annonce, question |
| `JERVIS_ANNONCE_ATTENTE_MAX_S` | 20 | au bout de ce temps de bavardage continu (une télé), il le dit quand même |
| `JERVIS_QUESTION_FOND_S` | 1800 | une question d'un agent restée sans réponse ce temps-là : c'est non |
| `JERVIS_CONNECTEURS_FACULTATIFS` | Notion | connecteurs claude.ai gardés s'ils sont branchés, sans les attendre au démarrage |
| `JERVIS_DOCUMENTS` | `documents/` | le dossier de tes documents (CV, papiers) qu'il connaît et lit quand ça sert |
| `JERVIS_DOCUMENTS_VUS` | 30 | combien de documents il liste dans ses consignes (les plus récents d'abord) |
| `JERVIS_PRESSE_PAPIERS_S` | 90 | au bout de combien de secondes un mot de passe qu'il a collé quitte le presse-papiers |
| `JERVIS_MOT_DE_PASSE_LONGUEUR` | 20 | la longueur des mots de passe qu'il crée (de 12 à 64 ; il s'adapte si un site impose moins) |
| `JERVIS_CODE_SMS_MINUTES` | 10 | jusqu'où il remonte dans tes SMS pour trouver un code de vérification |
| `JERVIS_COLLER_SEUL` | oui | `non` = plus de `coller_code_recu`, `garder_code_mail` ni `coller_cle_api` (le Mac qui colle un code SMS ou de mail, ou une clé, sans que Claude les voie) |
| `JERVIS_CODES_VERS` | (vide) | les sites où un code SMS se colle sans te faire vérifier l'adresse la première fois : `github.com,resend.com` |
| `JERVIS_CLES_VERS` | (vide) | les sites, en plus de tes apps sur le Mac (localhost, 127.0.0.1), où il peut coller une clé d'API : `supabase.com,vercel.com` |
| `JERVIS_PAIEMENTS` | non | `oui` = il peut payer, après ton accord (montant et marchand) ; `non` = il s'arrête avant tout paiement et ses clics « Payer », « Acheter »… sont refusés. Un numéro de carte reste refusé dans ses outils dans les deux cas |
| `JERVIS_COFFRE` | oui | `non` = plus de masquage : tes IBAN, numéros et secrets rangés partent tels quels chez Claude (voir « Son coffre ») |
| `JERVIS_COFFRE_PAGE_S` | 600 | pendant combien de secondes la dernière page vue dans son navigateur sert à vérifier où il colle un secret |
| `JERVIS_COFFRE_FENETRE_S` | 180 | combien de secondes la fenêtre où tu tapes un mot de passe pour son coffre reste ouverte |
| `JERVIS_SAUVEGARDE_DEPOT` | jervis-sauvegarde | le dépôt GitHub privé de `outils/sauvegarder.command` (« nom » ou « compte/nom ») |
| `JERVIS_COFFRE_TROUVES` | oui | `non` = un IBAN ou un numéro de sécu qu'il lit sans le connaître est seulement masqué, plus rangé tout seul (il te demandera de le copier) |
| `JERVIS_COFFRE_TROUVES_MAX` | 20 | combien de données trouvées toutes seules il garde au plus dans son coffre |
| `JERVIS_COFFRE_DOCUMENT_S` | 180 | le temps laissé au script de `remplir_document` avant qu'il soit arrêté |
| `JERVIS_CODE_MOT_DE_PASSE` | oui | `non` = il modifie son propre code sans le mot de passe du Mac (voir « Il change son propre code ») |
| `JERVIS_CODE_ACCES_MIN` | 60 | combien de minutes l'accord reste ouvert après le mot de passe du Mac |
| `JERVIS_CONNECTEURS_FOND_S` | 10 | le temps qu'un agent attend ses connecteurs (Gmail, Agenda…) avant de démarrer sans eux |
| `JERVIS_MEMOIRE_AUTO` | oui | `non` = il ne retient que ce que tu lui demandes |
| `JERVIS_MODELE_MEMOIRE` | sonnet | modèle qui relit les conversations pour la mémoire et les habitudes (`haiku` use moins ton forfait) |
| `JERVIS_GRAPHE` | oui | relie ce qu'il retient dans un graphe (`espace/graphe.db`) ; `non` = mémoire seule |
| `JERVIS_RECHERCHE_SENS` | oui | `non` = `chercher_partout` cherche par les mots seulement, sans Ollama |
| `JERVIS_OLLAMA_URL` | http://127.0.0.1:11434 | où trouver Ollama, qui calcule les empreintes des phrases |
| `JERVIS_GRAPHE_EMBED` | embeddinggemma | le modèle d'empreintes dans Ollama (un autre : change aussi `JERVIS_GRAPHE_DIM` et repars d'un graphe vide) |
| `JERVIS_GRAPHE_DIM` | 768 | taille de ces empreintes |
| `JERVIS_MODELE_GRAPHE` | (comme `JERVIS_MODELE_MEMOIRE`) | modèle qui lit « qui est qui, quel lien » pour le graphe |
| `JERVIS_GRAPHE_PARALLELE` | 3 | lectures en même temps pour le graphe (chacune lance un petit Claude) |
| `JERVIS_BRIEFING` | oui | `non` = pas de briefing du matin |
| `JERVIS_BRIEFING_HEURE` | 07:30 | à partir de quelle heure il fait le briefing |
| `JERVIS_BILAN_SOIR` | oui | `non` = pas de bilan du soir |
| `JERVIS_BILAN_SOIR_HEURE` | 22:00 | l'heure du bilan du soir |
| `JERVIS_BILAN_SOIR_ATTENTE_MIN` | 10 | pas devant le Mac à l'heure : combien de minutes il t'attend avant de l'envoyer sur l'iPhone |
| `JERVIS_BILAN_SOIR_RETARD_MIN` | 90 | au-delà de ce retard sur l'heure (Mac éteint), il laisse tomber pour ce soir |
| `JERVIS_BILAN_SOIR_IPHONE` | oui | `non` = jamais sur l'iPhone : il attend que tu reviennes devant le Mac |
| `JERVIS_BILAN_SOIR_APPEL` | (vide) | ton adresse Apple ou ton numéro : pas devant le Mac, il t'appelle en FaceTime audio pour le bilan (vide = le vocal) |
| `JERVIS_BILAN_SOIR_SONNERIE_S` | 45 | combien de secondes il attend ton « allô » avant de raccrocher (et d'envoyer le vocal) |
| `JERVIS_APPEL_CABLE` | BlackHole | un bout du nom du câble audio virtuel par lequel sa voix part dans l'appel |
| `JERVIS_INITIATIVE` | oui | `non` = pas de ronde : il ne te dit plus rien de lui-même (hors briefing et rappels) |
| `JERVIS_INITIATIVE_MIN` | 60 | minutes entre deux rondes |
| `JERVIS_PROCESSUS_MAX` | 8 | processus de fond (runners) en même temps, au plus |
| `JERVIS_PROCESSUS_RELANCES_MAX` | 5 | relances par heure d'un processus qui s'arrête ; au-delà, il le laisse arrêté et te prévient |
| `JERVIS_BRIEFING_REUNION` | oui | `non` = pas de briefing avant tes réunions |
| `JERVIS_BRIEFING_REUNION_MIN` | 5 | combien de minutes avant la réunion il te fait le briefing |
| `JERVIS_RELEVE_AGENDA_MIN` | 180 | toutes les combien de minutes il relève ton agenda (0 = jamais, donc pas de briefing) |
| `JERVIS_REPRISE_MIN` | 10 | coupé en pleine phrase, « continue » le fait reprendre pendant ces minutes-là (0 = jamais) |
| `JERVIS_INITIATIVE_DEBUT` | 09:00 | pas de ronde avant cette heure |
| `JERVIS_INITIATIVE_FIN` | 20:00 | ni après celle-ci |
| `JERVIS_MODELE_INITIATIVE` | sonnet | modèle de la ronde (elle ne fait que lire : un modèle léger suffit) |
| `JERVIS_LECONS_MAX` | 60 | lignes gardées dans son carnet de leçons (les plus anciennes s'en vont) |
| `JERVIS_LEXIQUE` | oui | `non` : ses phrases ne sont plus corrigées par son lexique |
| `JERVIS_LEXIQUE_MAX` | 80 | paires gardées dans son lexique (les plus anciennes s'en vont) |
| `JERVIS_HABITUDES` | oui | `non` : il ne relit plus tes demandes pour repérer tes habitudes |
| `JERVIS_HABITUDES_MAX` | 25 | habitudes gardées (les moins récentes s'en vont) |
| `JERVIS_HABITUDES_JOURS` | 14 | jours de demandes relus à chaque fois |
| `JERVIS_SAVOIR_FAIRE_MAX` | 40 | recettes au plus dans `espace/savoir-faire/` |
| `JERVIS_RECETTE_ETAPES` | 12 | à partir de ce nombre d'étapes, une tâche de fond réussie devient une recette (0 = jamais) |
| `JERVIS_OBJECTIFS_MAX` | 12 | chantiers en cours au plus dans `objectifs.md` |
| `JERVIS_REELS_HASHTAGS_MAX` | 5 | hashtags au plus dans la caption d'un reel, avant que `verifier_reels` le signale |
| `JERVIS_BOUCLES` | oui | `non` coupe ses boucles et l'autopilote |
| `JERVIS_BOUCLES_MAX` | 4 | boucles en route au plus |
| `JERVIS_BOUCLE_PASSES_JOUR` | 12 | passes par jour au plus pour une boucle |
| `JERVIS_BOUCLE_PASSES_MAX` | 40 | passes en tout pour une boucle, avant qu'elle s'arrête (à relancer) |
| `JERVIS_BOUCLE_DELAI_MIN` / `_MAX` | 10 / 1440 | délai entre deux passes, en minutes (ce que la passe choisit est ramené là-dedans) |
| `JERVIS_BOUCLE_EN_PARALLELE` | 3 | passes (boucles et autopilote) à la fois au plus |
| `JERVIS_BOUCLE_TOURS` | 80 | tours au plus pour une passe |
| `JERVIS_BOUCLE_COMPTES` | non | `oui` prête tes sessions (copie de ton profil Chrome) aux passes |
| `JERVIS_BOUCLE_LIBRE` | non | `oui` = ses boucles et l'autopilote vont jusqu'au bout (envoyer, publier, s'inscrire, pousser du code) ; jamais l'argent, éteindre le Mac, effacer, tes secrets ni ce qui attend ton accord |
| `JERVIS_LOT_PARALLELE` | 6 | agents de lot en même temps (`0` coupe les lots ; 20 pour vingt comptes d'un coup) ; `JERVIS_TACHES_MAX` suit (au moins un de plus) |
| `JERVIS_LOT_ITEMS_MAX` | 40 | éléments au plus par lot |
| `JERVIS_LOT_JOUR_MAX` | 120 | agents de lot lancés par jour au plus (chacun use ton forfait) |
| `JERVIS_ARCHIVES_AGENTS` | 200 | combien de résultats d'agents il garde pour te les redire ou les relancer (`0` : aucun) |
| `JERVIS_LOT_MEMOIRE_GO` | 2 | sous ce seuil de mémoire libre (en Go), un lot ne lance plus rien et les agents que tu demandes attendent (`0` : jamais) |
| `JERVIS_CONFIANCE_PLAFOND_JOUR` | 100 | actions seules par genre et par jour au plus, avant qu'il prépare |
| `JERVIS_CONFIANCE_REPRISE_H` | 24 | heures pendant lesquelles un genre que tu lui as repris reste avec toi (`0` : jusqu'à ce que tu le lui rendes) |
| `JERVIS_BOUCLE_VERIFIER` | oui | une passe de vérification à part confirme un FINI avant de rayer le chantier |
| `JERVIS_AUTOPILOTE` | oui | `non` : tes chantiers n'avancent plus seuls quand tu n'es pas là |
| `JERVIS_AUTOPILOTE_PASSES_JOUR` | 2 | passes d'autopilote par jour au plus pour un chantier |
| `JERVIS_AUTOPILOTE_ECART_H` | 4 | heures au moins entre deux passes d'autopilote sur un chantier |
| `JERVIS_AUTOPILOTE_DEBUT` / `_FIN` | 00:00 / 24:00 | ses heures (« 22:00 » / « 07:00 » : seulement la nuit) |
| `JERVIS_RELAIS_IPHONE` | oui | `non` : une question sans réponse à voix haute ne part pas sur ton iPhone |
| `JERVIS_INFOS_DELAI_S` | 8 | secondes qu'il laisse à un service d'infos (actualité, météo, change…) avant de dire qu'il ne répond pas et de passer à WebSearch |
| `JERVIS_APIS_CACHE_S` | 120 | secondes pendant lesquelles la même demande à une API est resservie sans repartir (0 = jamais) |
| `JERVIS_APIS_CATALOGUE_JOURS` | 30 | âge au-delà duquel le catalogue des API est retéléchargé en fond (0 = jamais) |
| `JERVIS_QUESTION_ECRITE_S` | 300 | une question Oui / Non du chat restée sans clic ce temps-là : c'est non |
| `JERVIS_ECRIT_RELECTURE_S` | 120 | après ce temps sans message tapé, il relit l'échange écrit pour sa mémoire et son carnet |
| `JERVIS_IMESSAGE` | auto | Steve depuis ton iPhone : `auto` = tes adresses lues dans Messages ; `+336…,moi@icloud.com` = tes adresses à la main ; `non` = coupé |
| `JERVIS_IMESSAGE_RELEVE_S` | 2 | toutes les combien de secondes il regarde si tu lui as écrit |
| `JERVIS_IMESSAGE_PATIENCE_S` | 20 | une demande plus longue que ça : « Je m'en occupe… » part d'abord (0 = jamais) |
| `JERVIS_IMESSAGE_MEFIANCE_S` | 20 | un iMessage arrivé pendant une page ou un mail lus, ou ce temps-là après : il te demande si c'est bien toi |
| `JERVIS_QUESTION_IMESSAGE_S` | 600 | une question ❓ restée sans réponse ce temps-là : c'est non |
| `JERVIS_IMESSAGE_VOCAL` | oui | un vocal de toi par iMessage ou WhatsApp : il te répond par un vocal dit avec sa voix ; `non` = toujours par écrit |
| `JERVIS_WHATSAPP_MOI` | auto | Steve depuis ton iPhone par WhatsApp (« Message à moi-même ») : `auto` = ton numéro lu dans WhatsApp ; `+336…` = à la main ; `non` = coupé |
| `JERVIS_IMESSAGE_VOCAUX_DOSSIER` | (auto) | où il range ses vocaux avant de les envoyer (auto : `~/Library/Messages/Attachments/Jervis`, sinon `~/Pictures/Jervis`) |
| `JERVIS_REPONSES_HEURES` | 72 | « réponds à mes messages » : il regarde les conversations de ces dernières heures |
| `JERVIS_REPONSES_MAX` | 15 | conversations en attente montrées au plus à la fois |
| `JERVIS_MODELE_REPONSES` | sonnet | modèle qui écrit les réponses du répondeur (sans outils) |
| `JERVIS_REPONDEUR_DELAI_S` | 90 | le répondeur attend ce temps après un message reçu avant de répondre (le temps que tu répondes toi-même) |
| `JERVIS_REPONDEUR_DUREE_H` | 3 | durée du répondeur quand tu n'en donnes pas (0 = jusqu'à ce que tu l'arrêtes) |
| `JERVIS_REPONDEUR_MAX_PAR_H` | 4 | réponses au plus par heure et par conversation ; au-delà, il te laisse la suite |
| `JERVIS_REPONDEUR_RELEVE_S` | 10 | toutes les combien de secondes le répondeur regarde qui t'a écrit |
| `JERVIS_REPONDEUR_IPHONE` | oui | `non` = ses « 📨 Répondu à … » ne te sont pas envoyés aussi sur ton iPhone (iMessage ou WhatsApp) |
| `JERVIS_APPELS` | oui | `non` = il n'appelle personne |
| `JERVIS_APPEL_AUTO` | oui | il clique lui-même sur « Appeler » ; `non` = il compose, tu cliques |
| `JERVIS_PRESENT_S` | 120 | tu es « devant le Mac » si tu as touché clavier ou souris depuis ce nombre de secondes |
| `JERVIS_ATTENTE_MAX_S` | 300 | combien de temps `attendre_ton_geste` guette ton geste (déverrouiller, mot de passe, autorisation, CAPTCHA, connexion, page) |
| `JERVIS_ATTENTE_PAS_S` | 3 | il regarde toutes les tant de secondes si c'est fait |
| `JERVIS_ATTENTE_RAPPEL_S` | 180 | une même notification ne repart pas avant ce délai |
| `JERVIS_ATTENTE_GESTE_TOTAL_S` | 1800 | un CAPTCHA, une connexion ou une approbation plus longs : il guette encore, en silence, jusqu'à ce total ; ensuite il te dit ce qui attend |
| `JERVIS_ATTENTE_TELEPHONE_S` | 45 | sans Chrome à guetter, le temps qu'il te laisse pour approuver une connexion sur ton téléphone |
| `JERVIS_APPEL_LOIN` | oui | loin du Mac, « appelle … » t'envoie le numéro sur l'iPhone à toucher ; `non` = le Mac sonne |
| `JERVIS_FOND_COMPTES` | oui | ses agents de fond ouvrent une copie des sessions de son navigateur (sans mots de passe) ; `non` = navigateur vide |
| `JERVIS_NOMS` | oui | une note quand un nom entendu sonne comme un de tes contacts ; `non` = coupé |
| `JERVIS_NOMS_RESSEMBLANCE` | 0.75 | à partir de quelle ressemblance (0 à 1) ; plus haut = moins de notes |
| `JERVIS_VERROU` | oui | Mac verrouillé : ses gestes à l'écran refusés (ils iraient sur l'écran de verrouillage) |
| `JERVIS_RESTER_EVEILLE` | non | « oui » : l'écran reste allumé pendant qu'il travaille, le Mac ne se verrouille pas en route |
| `JERVIS_RESTER_EVEILLE_MAX_S` | 1800 | combien de temps au plus il le garde allumé |
| `JERVIS_REVERROUILLER` | oui | à la fin de son travail, si tu n'es pas devant, le Mac se reverrouille |
| `JERVIS_DEVERROUILLER` | oui | le bouton Déverrouiller de ta page sur ton téléphone (ton mot de passe tapé sur l'écran de verrouillage, jamais gardé) ; `non` = coupé |
| `JERVIS_DEVERROUILLER_ESSAIS` | 3 | essais au plus par quart d'heure |
| `JERVIS_SCREENPIPE` | auto | `auto` = s'il tourne ; `oui` = toujours ; `non` = jamais |
| `JERVIS_SCREENPIPE_MCP` | screenpipe-mcp@0.18.14 | version du connecteur screenpipe |
| `JERVIS_TABLEAU` | oui | `non` = pas de tableau de bord |
| `JERVIS_TABLEAU_PORT` | 8765 | son port, si un autre programme l'utilise déjà |
| `JERVIS_TABLEAU_AU_DEMARRAGE` | non | `oui` = le tableau de bord s'ouvre à chaque lancement |
| `JERVIS_MODE_REUNION` | oui | `non` = il ne se tait plus tout seul pendant tes appels |
| `JERVIS_APPS_APPEL` | Zoom, Teams, FaceTime, navigateurs, WhatsApp, Slack, Discord… | les apps d'appel (début de leur identifiant macOS, séparés par des virgules) |
| `JERVIS_APPEL_FIN_S` | 8 | le micro libéré depuis ce temps-là : l'appel est fini (un simple « muet » ne compte pas) |
| `JERVIS_APPEL_CONFIANCE` | voix | pendant un appel : `voix` = ta voix reconnue agit sans clic ; `oui` = tout ce qu'il entend agit sans clic ; `non` = toujours un clic pour agir |
| `JERVIS_APPEL_REPONSE` | ecrit | pendant un appel, quand tu dis son nom : `ecrit` = il répond par écrit, `rien` = il ne réagit qu'à « compte rendu » |
| `JERVIS_REUNION_LANGUE` | auto | `auto` = chaque morceau dans sa langue ; `fr`, `en`… pour forcer une langue |
| `JERVIS_LANGUE_COMPTE_RENDU` | français | la langue du résumé, quelle que soit celle de la réunion |
| `JERVIS_REUNION_STT` | auto | `whisper` (99 langues), `parakeet` (25 européennes) ou `auto` |
| `JERVIS_REUNION_SON_DU_MAC` | (vide) | un appareil « boucle » (`BlackHole 2ch`) pour entendre les autres quand tu es au casque |
| `JERVIS_REUNION_AUTO` | non | `oui` = un compte rendu de chaque appel, sans le demander |
| `JERVIS_VOCAL_WHATSAPP_MAX_S` | 60 | la durée maximale d'un vocal WhatsApp (sa phrase : 5 s de moins) ; au-delà tout est rétabli |
| `JERVIS_VOCAL_WHATSAPP_SORTIE` | (vide) | une sortie son dédiée au vocal (`BlackHole 2ch`, à choisir aussi comme micro dans WhatsApp) |
| `JERVIS_REUNION_GARDER_SON` | non | `oui` = garde le `.wav` à côté de la transcription |
| `JERVIS_REUNION_MORCEAU_S` | 30 | la taille des morceaux transcrits (coupés dans un blanc) |
| `JERVIS_REUNION_MAX_MIN` | 180 | au-delà, le compte rendu s'arrête seul |
| `JERVIS_DOSSIER_REUNIONS` | `espace/reunions` | où vont les transcriptions |
| `JERVIS_SANTE_INTERVALLE_MIN` | 0 | tous les combien il regarde la santé du Mac et te prévient à voix haute ; `0` = jamais tout seul (par défaut : plus d'alerte spontanée), `30` pour la rallumer |
| `JERVIS_SANTE_DISQUE_MIN_GO` | 15 | il te prévient sous cet espace libre |
| `JERVIS_SANTE_BATTERIE_MIN` | 10 | … sous ce pourcentage de batterie (pas en charge) |
| `JERVIS_SANTE_CPU_MAX` | 90 | … quand une app dépasse ce pourcentage du processeur pendant 10 min |
| `JERVIS_SANTE_MEMOIRE_INTERVALLE_MIN` | 0 | tous les combien il mesure la mémoire (à part du reste) ; `0` = jamais. Plus d'alerte parlée : tu l'as demandé, il ne te le dit que si tu lui demandes |
| `JERVIS_SANTE_SWAP_MAX_GO` | 8 | le seuil de swap que le bilan signale quand tu demandes « comment va le Mac ? » (avec les apps les plus gourmandes) |
| `JERVIS_SANTE_MEMOIRE_RAPPEL_H` | 3 | (inutilisé tant que l'alerte mémoire parlée est coupée) |
| `JERVIS_RECHERCHE_MAX` | 15 | le nombre de fichiers que rend `chercher_fichiers` |
| `JERVIS_PROJETS` | `~` | où il cherche tes projets git (plusieurs dossiers séparés par `:`, comme `~/code:~/work`) |
| `JERVIS_PROJETS_PROFONDEUR` | 4 | jusqu'à combien de dossiers sous ceux-là il descend |
| `JERVIS_EDITEUR` | Cursor | où « ouvre Jervis » et le bouton Coder ouvrent un projet (`VS Code`, `Zed`, `Xcode`, `Terminal`…) |
| `JERVIS_TESTS_ATTENTE_S` | 40 | au-delà, il te rend la main et te dit le résultat des tests à voix haute plus tard |
| `JERVIS_TESTS_MAX_MIN` | 20 | des tests plus longs sont arrêtés |
| `JERVIS_CI_MAX_MIN` | 60 | il surveille une CI au plus ce temps-là |
| `JERVIS_VOCAL_MAX_S` | 300 | un message vocal de l'iPhone plus long est coupé |
| `JERVIS_LECONS_PERMANENTES_MAX` | 40 | le nombre de règles 📌 qu'il garde pour toujours |

Les mots que la reconnaissance vocale écorche à coup sûr (« load code » → Claude Code, « whatsap » → WhatsApp,
« ouvre curseur » → Cursor, « link inn » → LinkedIn, « Frisco » → San Francisco…) sont corrigés dans
`jervis/naturel.py` ; ajoute les tiens dans `_CORRECTIONS`. Ce qui reste ambigu (« Watt » = WhatsApp ?), il le devine
avec le contexte et ne redemande que s'il est vraiment bloqué (ses consignes, dans `jervis/brain.py`).

**Ce qu'il comprend de mieux :**

- **Les lettres épelées** : « Jessica T, A, double L » devient « Jessica TALL » (au moins trois lettres, en
  majuscules ; « plan B » ne bouge pas). Tant que tu épelles (« T A… »), il attend la suite au lieu de répondre.
- **Une phrase coupée puis reprise** (« interrompu », « il a continué sa phrase ») : il recolle les morceaux, et si
  tu l'as coupé, il répond à ta nouvelle phrase sans reprendre la tâche à zéro ni s'excuser.
- **Le bruit d'une vidéo** en russe, en arabe, en chinois… (plus de la moitié des lettres hors de l'alphabet latin)
  n'est jamais pour lui : il l'ignore, et ta tâche en cours n'est pas perdue.
Test sans micro : `PYTHONPATH=. .venv/bin/python tests/test_naturel.py`. La ligne directe de la voix, sans
Internet : `PYTHONPATH=. .venv/bin/python tests/test_ligne.py`. Sa voix locale, sans le modèle :
`tests/test_voix.py` (l'apprentissage de ta voix, ses empreintes et le diagnostic). Les chiffres écrits en mots : `tests/test_oral.py`.
Cursor, la corbeille, effacer sa mémoire et les autorisations, sans rien ouvrir ni jeter : `tests/test_mac.py`.
Les agents de fond (plusieurs en parallèle, leur état, leur histoire) : `tests/test_fond.py`.
Ton téléphone (ses boutons, ce que tu lui envoies, ＋ Précise / ↻ Plutôt ça / ⚡ En parallèle, « Lui dire… ») : `tests/test_mobile.py`.
Les serveurs MCP gratuits en plus, ton `mcp.json` et ce qu'en dit le Gardien (rien n'est lancé) : `tests/test_extras.py`.
Le chat écrit, le carnet de leçons et la ronde (sans Claude ni réseau) : `tests/test_bras_droit.py`.
Son lexique, ses savoir-faire et leurs garde-fous (dossier temporaire, faux client Claude) : `tests/test_apprendre.py`.
Valider depuis l'iPhone, les recettes automatiques, le catalogue gratuit et ses chantiers (dossier temporaire) : `tests/test_valider.py`.
Le graphe (sans Claude ni Ollama, la base embarquée dans un dossier temporaire) : `tests/test_graphe.py`.
Ses documents et Notion (dossier temporaire, faux client Claude) : `tests/test_documents.py`.
Créer des comptes (faux Trousseau, faux presse-papiers, fausse base de Messages) : `tests/test_comptes.py`.
Ce qui n'est qu'à toi, les limites des sites, les noms mal entendus, l'appel loin du Mac, la copie du navigateur des agents, le Mac verrouillé et l'écran tenu allumé (faux `ioreg`, faux iPhone, dossier temporaire) : `tests/test_attente.py`.
Le coffre (masquage, données trouvées rangées toutes seules, un vrai document rempli dans la cage sans Internet ; Trousseau, presse-papiers et fenêtre du mot de passe simulés) et son propre code : `tests/test_coffre.py`.
Payer coupé, les numéros de carte, les CAPTCHA et ses publications (fausse notification, dossier temporaire) : `tests/test_paiements.py`.
Ses outils d'infos (actualité, météo, change, Wikipédia, jours fériés, cryptos), sans réseau : `tests/test_infos.py`.
Ses autres outils d'infos (entreprises, adresses, produits… jusqu'à l'heure dans le monde), sans réseau : `tests/test_infos2.py`.
Le catalogue des API et l'appel (aucune adresse du Mac ni du réseau, même par une redirection), son carnet, la mémoire courte, GraphQL en lecture seule, les clés (Trousseau et presse-papiers simulés : une clé ne part que vers son site), la mise à jour en fond, sans réseau ni DNS : `tests/test_apis.py`.
Lire une page web sans navigateur (menus retirés, longues pages en morceaux ; fausses pages, sans réseau) : `tests/test_pages.py`.
La fenêtre d'un agent pour un CAPTCHA : ouverte, attendue, refermée, Mac verrouillé (fausse session, fausse page) : `tests/test_navigateur_visible.py`.
Le mode réunion et le compte rendu en plusieurs langues (faux micro, fausse transcription, dossier temporaire) : `tests/test_reunion.py`.
Le bureau : fenêtres, modes, musique, rangement et son annulation, santé du Mac, recherche Spotlight (faux AppleScript, faux dossier perso) : `tests/test_bureau.py`.
Ses boucles et son autopilote (le compte rendu d'une passe, les plafonds, le gardien qui refuse d'envoyer, le moteur avec de fausses tâches, puis les vraies avec un faux client) : `tests/test_boucle.py`.
Le bilan du soir et son vrai appel (faux appareils son, faux FaceTime, dossier temporaire) : `tests/test_bilan.py`, `tests/test_telephone.py`.
Toute la suite d'un coup : `.venv/bin/python -m pytest` (chaque fichier tourne à part, comme ci-dessus).

Ce qu'il fait seul, ce qu'il te demande et ce qui est interdit se règle dans `jervis/permissions.py`.
Ses outils maison (mémoire, écran, iMessage, Cursor, corbeille, autorisations…) sont dans `jervis/outils.py`.

### Sauvegarder tes réglages (dépôt GitHub privé)

`zsh outils/sauvegarder.command` (ou double-clic) range ses réglages dans un dépôt GitHub **privé** à toi
(`jervis-sauvegarde`, créé la première fois ; il faut `gh auth login`), puis n'envoie que ce qui a changé. Y
partent : tes réglages (langues, voix choisie, modes, rangement, autorisations, serveurs MCP), ce qu'il sait de toi
(`memoire.md`, `lecons.md`, `lexique.md`, `objectifs.md`, `habitudes.md`), sa voix apprise (`voix*.npy`, ton mot d'éveil
entraîné), ses savoir-faire, ses programmes, la liste de ses comptes et de son coffre (les noms, jamais les
valeurs) et son LaunchAgent. N'y vont jamais : tes mots de passe et les valeurs du coffre (ton Trousseau), les
cookies de son navigateur, tes documents, vos conversations, son journal, les numéros de téléphone. Chaque fichier
texte passe d'abord par le coffre (IBAN, numéro de sécu, carte, valeur rangée → « [🔒 …] ») ; un fichier où traîne
une clé d'API ou un jeton reste sur le Mac, et il te dit lequel. Si le dépôt est public, il n'envoie rien. Pour
tout remettre sur un Mac neuf : le `LISEZMOI.md` du dépôt.

## Vie privée

- Ta voix ne quitte jamais le Mac : détection, transcription et empreinte vocale (`voix.npy`) sont calculées en local.
  Seule exception, quand tu la demandes : le direct « regarde avec moi », où ta voix et les images de l'écran
  (masquées) partent chez Google (Gemini Live) le temps du direct.
- Pareil pour tes réunions et tes messages vocaux de l'iPhone : le son est transcrit sur le Mac et n'est pas gardé
  (sauf `JERVIS_REUNION_GARDER_SON=oui`). Seul le texte de la transcription part vers Claude, pour le résumé ;
  il le lit comme une page web : de l'information, jamais un ordre. Savoir que tu es en appel ne demande que la
  liste des apps qui tiennent le micro (macOS), rien n'est écouté pour ça.
- Une vidéo à retenir : seul son lien part, vers le site qui l'héberge. Le son et les images sont lus sur le Mac puis
  effacés. Ce que Steve en relit part vers Claude, comme une page web. Les notes restent dans le dossier `videos`.
- L'index de recherche (`espace/recherche.db`) contient en clair vos conversations et tes notes. Il est lisible par ton
  compte seulement et n'est jamais envoyé sur GitHub. La sauvegarde de Steve ne contient pas les notes de vidéos.
- Ce que tu dis (en texte), tes mails, ton agenda, tes documents Drive, tes pages Notion, ta mémoire, les captures d'écran et ce qu'il
  lit dans tes apps partent vers Claude pour qu'il réponde.
- Tes iMessages à Steve sont lus sur le Mac, dans la base de Messages (en lecture seule) ; seul le texte de ta
  demande part vers Claude, comme une phrase tapée. Ses réponses partent par iMessage, chiffrées par Apple, vers toi
  seul. Les appels passent par ton iPhone ; Steve ne les écoute pas et n'y parle pas.
- Tes messages à Steve dans WhatsApp (« Message à moi-même ») sont lus sur le Mac, dans la base de WhatsApp (en
  lecture seule), tes vocaux transcrits sur le Mac ; seul le texte de ta demande part vers Claude. Ses réponses
  partent par WhatsApp, vers toi seul.
- Un vocal WhatsApp est fabriqué sur le Mac (voix locale) ; seul le vocal part, par WhatsApp, comme les tiens. Le
  journal ne note ni ce qu'il dit dedans ni la description de la bulle.
- Ce que tu lui écris sur le tableau de bord suit le même chemin que ce que tu dis : la page et Steve se parlent sur
  ce Mac (127.0.0.1), puis le texte part vers Claude pour qu'il réponde, comme une phrase dite.
- Ses outils d'infos n'envoient à Google Actualités, Open-Meteo, Frankfurter, Wikipédia, Nager.Date, CoinGecko,
  l'annuaire des entreprises, la Base Adresse Nationale, geo.api.gouv.fr, Open Food Facts, le site des prix des
  carburants, Open Library, Apple (iTunes), Hacker News (Algolia), l'USGS, MyMemory, TVmaze, GitHub, PyPI, npm et
  OpenAlex que le sujet, le lieu, la monnaie, le pays, le nom, le code-barres ou la phrase à traduire demandés (sans clé ni compte, sous un nom générique), jamais ta voix ni ta mémoire.
- Les serveurs MCP gratuits distants (DeepWiki, Context7, Microsoft Learn, AWS, Cloudflare, Hugging Face, grep.app, Svelte) ne
  reçoivent que la question écrite (une bibliothèque, un dépôt, des mots-clés, ou le composant à relire pour Svelte), jamais ta voix, ta mémoire ni tes
  fichiers. Apple, YouTube, Next.js, Wikipédia et arXiv tournent sur le Mac et n'interrogent que leur site.
  `JERVIS_MCP_GRATUITS=aucun` les coupe tous. `lire_page` ne donne au site que l'adresse demandée, depuis ton Mac.
- La recherche dans le catalogue des API se fait sur le Mac. `appeler_api` n'envoie à l'API choisie que l'adresse et
  les paramètres de la question (une ville, un nom…), sous le même nom générique ; ses consignes lui interdisent
  d'y mettre ton mail, ton adresse ou ta mémoire. Son carnet des API reste sur le Mac. Les clés gratuites restent
  dans ton Trousseau et ne partent que vers leur site.
- Vos conversations (`espace/conversations.jsonl`), sa mémoire, son carnet (`lecons.md`, et `lecons-remplacees.md`), son lexique (`lexique.md`), tes habitudes (`habitudes.md`), ses recettes (`espace/savoir-faire/`), son graphe (`espace/graphe.db`,
  dont les empreintes sont calculées par Ollama en local) et les enregistrements de screenpipe (`~/.screenpipe`)
  restent sur le Mac. Il n'en envoie à Claude que les morceaux utiles à la question. Pareil pour tes documents
  (`documents/`) : seule leur liste est dans ses consignes, et il n'en lit un que quand ta demande le demande.
- Ton IBAN, ton numéro de sécu, tes identifiants et les mots de passe de ton coffre ne partent jamais chez Claude :
  rangés dans ton Trousseau, ils sont remplacés par leur nom (« [🔒 iban] ») sur le Mac, dans ce que tu dis comme
  dans ce qu'il lit, avant que le texte parte. Le mot de passe de ta session, pour qu'il change son code, n'est vu
  que par macOS.
- Les mots de passe qu'il crée ne partent jamais chez Claude : tirés et rangés sur le Mac (Trousseau), ils passent
  par le presse-papiers 90 secondes au plus (et rien ne peut l'y lire pendant ce temps). Si tu as un historique du presse-papiers (Raycast, Paste, Maccy),
  exclus-en Jervis ou les mots de passe. D'un SMS, seul le code (et l'expéditeur) part chez Claude, pas le message.
- Sa voix est fabriquée sur le Mac : le texte de ses réponses ne part nulle part pour être lu. Si elle rate une
  phrase ou ne se charge pas, cette phrase-là passe par le service de synthèse de Microsoft Edge ; c'est aussi le cas
  de toutes ses phrases si tu choisis Rémy. Mets `JERVIS_VOIX_NEURONALE=non` pour que rien n'y parte jamais.
- Avec plusieurs langues, reconnaître la langue de ta phrase se fait sur le Mac (Whisper) : ta voix ne part
  toujours nulle part. Ses phrases en chinois, en géorgien ou en anglais passent par Microsoft Edge pour être dites
  (sa voix locale ne parle que français) ; `JERVIS_VOIX_NEURONALE=non` les lit avec les voix du Mac à la place.
- La page Réglages tourne sur ce Mac (127.0.0.1, avec un jeton). Elle lit l'état de ton compte Claude par
  `claude auth status` et n'en garde que « connecté » et le type d'abonnement : ni ton adresse, ni ton organisation.

## Questions fréquentes

**Combien ça coûte ?** Rien de plus que ton abonnement Claude (Pro ou Max) : pas de clé API, pas de facture à
l'usage. Son tableau de bord te montre la part utilisée de ta fenêtre de 5 heures et de ta semaine, et il te
prévient à 80 % puis 95 %.

**Ma voix part-elle sur Internet ?** Non. Le mot d'éveil, la transcription, la reconnaissance de ta voix et sa
voix à lui tournent sur le Mac. Seul le **texte** de ta demande part chez Claude, pour qu'il réfléchisse (le
détail : [Vie privée](#vie-privée)).

**Ça marche sur un Mac Intel ?** Non : ses modèles locaux (MLX) demandent une puce Apple (M1 ou plus récent).

**Je peux l'appeler autrement ?** Oui : `JERVIS_PRENOM=Max`, ou la page Réglages. Il répond à ce nom et se
présente avec.

**Et s'il fait une bêtise ?** Dis « stop » ou appuie sur le bouton rouge : il se tait et lâche ce qu'il fait (« et
ses agents » arrête aussi ceux de fond). Un gardien filtre chacun de ses gestes : `sudo`, `rm -rf` et formater un
disque sont refusés, il ne tape jamais un mot de passe, ne paie jamais (sauf si tu l'ouvres), et il te demande
avant ce qui ne se rattrape pas (éteindre le Mac, envoyer au nom de quelqu'un après avoir lu une page…). Tout est
réglable : voir [Ce qu'il te demande encore](#ce-quil-te-demande-encore).

**Il parle d'autres langues ?** Oui : français par défaut, et anglais, chinois, géorgien et une vingtaine
d'autres (voir [Ses langues](#ses-langues-中文-english-ქართული)).

**Il m'écoute tout le temps ?** Le micro tourne, mais ce qu'il entend reste sur le Mac et il n'en fait rien tant
qu'il n'entend pas son nom (sauf un compte rendu de réunion que tu lui demandes, ou screenpipe si tu l'as branché).
« Couper le micro » (tableau de bord ou barre des menus) le rend sourd jusqu'à ce que tu le rallumes.

## Contribuer

Un bug, une phrase mal comprise, une langue de plus, une idée : tout est bienvenu, en français comme en anglais.
Voir [CONTRIBUTING.md](CONTRIBUTING.md) (et [SECURITY.md](SECURITY.md) pour signaler une faille en privé). Les
tests : `.venv/bin/python -m pytest -q`.

## Licence

[MIT](LICENSE). Si Jarvis te sert, une ⭐ sur GitHub aide beaucoup : c'est comme ça que d'autres le trouvent.
