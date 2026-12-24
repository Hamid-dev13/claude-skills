# claude-skills

Mes skills et commandes [Claude Code](https://claude.com/claude-code) — les procédures que j'ai
extraites de sessions de travail réelles pour ne pas les repayer deux fois.

Ce dépôt n'est pas une collection d'astuces. C'est une méthode, et les skills en sont les
exemples.

---

## Le problème que ça résout

Un agent qui découvre une procédure la redécouvre à chaque fois. Il refait les mêmes détours,
retombe dans les mêmes pièges, et repart sur les mêmes fausses pistes — parce que rien de ce
qu'il a appris la fois précédente n'a été écrit quelque part.

Un skill, c'est ce quelque part. Un dossier, un fichier `SKILL.md`, un en-tête qui décrit quand
l'utiliser. Claude le charge tout seul quand le contexte s'y prête.

La partie intéressante n'est pas le format. C'est de savoir **ce qui mérite d'y figurer**.

## Quand un skill mérite d'exister

Ma règle tient en une phrase : **un skill naît d'une session qui a mal tourné.**

Pas d'une documentation qu'on recopie — elle existe déjà, et mieux écrite. Ce qui mérite d'être
encodé, c'est précisément ce qu'aucune documentation ne dit :

- **Le piège qui coûte une heure.** Le paquet dont le nom a changé, l'option qui n'accepte que
  les majuscules, le timeout que personne ne documente.
- **Le symptôme trompeur.** Le message d'erreur qui accuse le matériel alors que le vrai coupable
  est ailleurs. C'est le contenu le plus précieux : il évite les fausses pistes, qui coûtent bien
  plus cher que les vraies pannes.
- **Ce qu'il faut vérifier avant de commencer.** L'irréversible, le bloquant, ce qui transforme
  une manipulation de routine en dégât permanent.
- **Ce qu'il ne faut pas proposer.** Une bonne idée en apparence qui aggrave la situation.

Et symétriquement, ce qui n'a rien à y faire : ce que le modèle sait déjà, ce que le code raconte
mieux, et tout ce qui n'est vrai qu'une seule fois.

## Trois principes d'écriture

**Écrire le pourquoi, pas seulement le quoi.** Une instruction sans raison est une instruction
qu'on contourne dès que le contexte change d'un pouce. `vps-ops` consacre sa section la plus
longue à expliquer pourquoi un refus doit être rapporté plutôt que contourné — c'est ce
paragraphe qui tient, pas la liste d'interdictions.

**Nommer les symptômes, pas seulement les causes.** Un agent rencontre d'abord un message
d'erreur. Un skill utile part de ce message et remonte vers la cause, jamais l'inverse.

**Rester honnête sur la portée.** Un skill est une aide, pas une sécurité. Il vit du côté client,
c'est-à-dire du même côté que ce dont on se protège. L'écrire noir sur blanc évite de le
présenter pour ce qu'il n'est pas.

---

## Les skills

### [`vps-ops`](skills/vps-ops/) — diagnostiquer un serveur derrière un accès volontairement bridé

Un compte SSH qui n'autorise que trois commandes en lecture seule. Le skill décrit la méthode de
diagnostic — vue d'ensemble, puis inspection, les logs en dernier — et surtout la conduite à
tenir face à un refus.

*Ce qu'il illustre :* comment écrire une contrainte pour qu'elle soit respectée plutôt que
contournée. Un refus d'accès y est présenté comme une information de conception, pas comme un
obstacle : le service a été écarté parce que ses logs contiennent des identifiants. Le skill
ferme explicitement les trois échappatoires qu'un agent serviable trouverait tout seul — changer
de compte, élargir l'allowlist, passer par un chemin détourné.

Il contient aussi trois pièges de lecture qui m'ont déjà coûté du temps, dont celui-ci :
`unhealthy` ne veut pas dire en panne. Une sonde qui interroge `localhost` peut résoudre en IPv6
et échouer face à un service parfaitement sain lié en IPv4.

### [`ios-restore`](skills/ios-restore/) — restaurer un iPhone ou iPad verrouillé depuis Linux

Réinitialiser un appareil iOS sans Mac ni Windows, y compris bloqué sur « iPhone indisponible ».

*Ce qu'il illustre :* la condensation d'une session ratée en procédure fiable. Le diagnostic
d'origine est parti sur trois fausses pistes — le câble, le port USB, puis une VM Windows — avant
que la vraie cause apparaisse dans les traces : **le mode récupération d'iOS expire après une
dizaine de minutes sans commande.** Comme l'outil télécharge d'abord 8,7 Go de firmware,
l'appareil décrochait avant même le début de la restauration, et les erreurs remontées
(`Device is in an invalid state`, `Unable to get SHSH blobs`) accusaient le matériel ou Apple.

Le skill inverse l'ordre des opérations — télécharger d'abord, restaurer ensuite depuis le
fichier local — et documente le piège en amont qui brouillait tout : le mode restreint USB rend
un appareil verrouillé invisible, ce qui est indiscernable d'un port mort.

*Et ce qu'une seconde session lui a appris :* c'est le seul skill du dépôt que j'ai dû corriger
contre lui-même. Sa première version recommandait `idevicerestore -n -l` pour télécharger le
firmware sans toucher à l'appareil. Sauf que `-l` doit connaître le modèle, donc exige un appareil
connecté — or c'est précisément ce qu'un appareil verrouillé ne peut pas être. La procédure
tournait en rond, et il a fallu sortir le téléchargement de l'outil pour de bon. **Un skill écrit
après une session reste une hypothèse jusqu'à la deuxième.**

Deux pièges s'y sont ajoutés, tous deux du genre qui fait accuser le matériel :

- **Le `CPID` ne dit pas le modèle.** C'est le code du SoC, et plusieurs appareils le partagent.
  Un `CPID:8120` lu comme un A14 fait télécharger 10 Go d'IPSW inutilisable. Seul `irecovery -q`
  fait foi.
- **Le réseau doit tenir pendant tout le flash, pas seulement pendant le téléchargement.** Le
  ticket Cryptex1 est demandé aux serveurs Apple *après* que le système de fichiers est écrit à
  100 %. Une coupure de quelques secondes à cet instant laisse l'appareil figé sur une barre de
  progression — spectaculaire, et sans gravité : rien n'est cassé, et l'IPSW étant déjà sur disque,
  la reprise prend six minutes.

### [`recette-etape`](skills/recette-etape/) — vérifier qu'une étape est finie plutôt que le supposer

La recette au curl d'une feature backend qu'on vient de terminer : écrire les cas et leurs
résultats attendus, lancer, comparer, corriger, recommencer jusqu'à ce que tout passe.

*Ce qu'il illustre :* écrire une procédure contre un biais plutôt que contre un piège technique.
Les deux skills précédents encodent des pièges — un mode qui expire, une sonde qui résout en
IPv6. Celui-ci encode une façon de se tromper soi-même : **une fois qu'on a vu la réponse, on ne
peut plus juger honnêtement si elle est correcte.** On la trouve plausible, ce qui n'est pas la
même chose. D'où la règle qui structure tout le reste — les attendus s'écrivent avant de lancer
la première commande.

La contrainte qui justifie à elle seule son existence tient en une ligne : en cas d'écart, on
corrige le code, pas l'attendu. Modifier une attente n'est permis qu'en expliquant pourquoi elle
était fausse, et en le disant dans le rapport. C'est la dérive naturelle de toute recette laissée
à elle-même, et elle produit des étapes « validées » qui ne marchent pas.

Il ferme aussi la sortie la plus tentante : annoncer une étape terminée avec un cas rouge. Six
cas sur sept est une information ; « c'est bon » n'en est pas une.

### [`questionnaire`](skills/questionnaire/) — faire remplir ce qu'on ne peut pas trancher seul

Transforme une question hors de portée en document Markdown qu'on transmet à la personne qui
détient l'information, à remplir en asynchrone ou à deux en réunion.

*Ce qu'il illustre :* une inversion que je n'aurais pas trouvée seul — **il n'interroge que
l'envoi, jamais le sujet.** Le réflexe d'un agent à qui on annonce « je ne sais pas répondre à
ça », c'est de poser quinze questions sur le sujet : donc quinze questions sans réponse, puisque
c'est précisément le point aveugle. Ce skill n'en pose que deux, auxquelles on peut toujours
répondre — à qui ça part, et ce qu'il faut récupérer. Les questions du document visent ensuite
l'écart entre les deux.

Le reste est une leçon de mise en forme : une question porte une seule idée, le *pourquoi ça
compte* n'apparaît que là où la question pourrait être mal lue — partout ailleurs c'est du
remplissage — et le document énonce qu'un « je ne sais pas » est une réponse utile, ce qui est
ce qui fait revenir un questionnaire rempli plutôt qu'ignoré.

**Ce n'est pas ma méthode.** C'est l'adaptation française de
[`to-questionnaire`](https://github.com/mattpocock/skills) de Matt Pocock (MIT), et le seul skill
de ce dépôt que je n'ai pas écrit. La traduction n'est pas cosmétique : le modèle d'origine a ses
intitulés en dur en anglais, et un questionnaire part chez un destinataire réel qui, ici, ne lit
pas l'anglais. Un skill dont la sortie est un document à transmettre porte la langue de ce
document — c'est le seul cas où traduire un skill est autre chose qu'un caprice.

### [`reprise-crash`](skills/reprise-crash/) — rouvrir les discussions ouvertes quand le PC a planté

Retrouve les sessions Claude Code qui tournaient au moment du crash, les rouvre chacune dans son
onglet et leur envoie un message de reprise. Le script vise Linux et le terminal Ptyxis ; ailleurs,
`--commandes` affiche les commandes à lancer à la main.

*Ce qu'il illustre :* **la date d'un fichier ne dit pas ce qui était ouvert.** Le réflexe est de
relancer les sessions récentes, mais une discussion fermée juste avant le crash est plus récente
qu'une discussion ouverte depuis la veille. Le vrai critère est une entrée que Claude Code écrit
en se fermant et qui manque après une coupure. Sauf si le terminal tombe seul : chaque session a
alors le temps de se fermer « proprement », et c'est leur fermeture simultanée qui trahit le crash.

Le message envoyé compte aussi. Un « go » sec, sur une discussion qui s'était terminée par une
proposition, l'accepte sans qu'on l'ait relue.

---

## Les commandes

Un skill se déclenche tout seul quand le contexte s'y prête. Une commande, c'est l'inverse : elle
ne part que si je la tape. Ce n'est pas une nuance de format, c'est une différence de nature — un
skill encode une procédure, une commande encode une **posture de départ**.

Ce qui change les critères d'écriture. Un skill qui n'apprend rien au modèle est du bruit. Une
commande, elle, n'a jamais eu vocation à apprendre quoi que ce soit : son travail est de fixer le
cadre d'un tour de conversation, et le faire en cinq lignes vaut mieux qu'en cinquante.

### [`analyse`](commands/analyse.md) — comprendre avant de coder

Fait analyser l'architecture, la stack et l'organisation d'un projet, puis s'arrête. Prend en
argument optionnel un sujet à cibler.

*Ce qu'il illustre :* le seul contenu qui compte tient dans deux instructions —
`N'écris aucun code à cette étape` et `attends que je réagisse`. Tout le reste est du décor. Ce
que ça corrige n'est pas un manque de connaissance, c'est un réflexe : un agent à qui on décrit un
projet commence à l'implémenter, et une fois qu'il a produit du code, la discussion porte sur ce
code au lieu de porter sur le problème.

**C'est volontairement minimal, et c'est un choix, pas un brouillon.** Pas de méthode d'exploration
imposée, pas de liste de fichiers à lire en premier, pas de checklist de vérification. Chaque
contrainte ajoutée ici serait de la friction payée à chaque invocation, pour un gain qui dépend
entièrement du projet en face.

En contrepartie, cette commande **déporte la charge du cadrage sur le développeur**. Sans argument,
sur un dépôt un peu gros, elle produit un tour d'horizon tiède — vrai, mais sans intérêt. Elle ne
donne son plein effet que si on sait déjà nommer ce qu'on cherche : `/analyse la couche
d'authentification` vaut dix fois `/analyse`. Un outil qui ne compense pas une demande floue, et
qui l'assume.

---

## Installation

```bash
git clone https://github.com/Hamid-dev13/claude-skills.git
cp -r claude-skills/skills/<nom> ~/.claude/skills/      # skills
mkdir -p ~/.claude/commands
cp claude-skills/commands/<nom>.md ~/.claude/commands/  # commandes
```

`~/.claude/commands/` n'existe pas tant qu'on n'a jamais installé de commande, et `cp` vers un
dossier absent échoue — d'où le `mkdir -p`.

**Pas besoin de redémarrer Claude Code.** Un skill ou une commande posé pendant une session en
cours est détecté sans rien relancer ; un skill peut demander un tour de conversation de plus
qu'une commande avant d'apparaître. Inutile donc de conclure à un échec d'installation parce que
le `/` ne complète pas dans la seconde.

Les deux s'invoquent en tapant `/` suivi du nom, mais ils ne se ressemblent que là. Une commande
ne part **que** si on la tape. Un skill a une seconde porte d'entrée : sa `description` est ce que
Claude lit pour décider de le charger tout seul, et elle doit donc énumérer les situations
déclenchantes plutôt que résumer le contenu. Ajouter `disable-model-invocation: true` à l'en-tête
ferme cette porte automatique — c'est le cas de `questionnaire`, qui ne se déclenche que sur
`/questionnaire`.

Le nom vient du chemin, jamais de l'en-tête : `commands/analyse.md` donne `/analyse`,
`skills/vps-ops/SKILL.md` donne `/vps-ops`. Un `SKILL.md` se réduit à un en-tête YAML — `name` et
`description` — suivi du contenu en Markdown ; l'en-tête d'une commande accepte `description` et
`argument-hint`. Dans le corps d'une commande, `$ARGUMENTS` reçoit l'intégralité de ce qui suit
l'invocation, là où `$1` s'arrête au premier mot — une erreur qui passe inaperçue jusqu'au jour où
l'argument compte plus d'un mot.

### Installer pour un projet plutôt que pour soi

Les chemins ci-dessus valent pour tous les projets de la machine. Les mêmes dossiers placés à la
racine d'un dépôt — `.claude/skills/` et `.claude/commands/` — ne valent que pour ce projet, mais
se versionnent avec lui : l'équipe qui clone les a sans rien copier. C'est le bon endroit pour un
skill qui décrit une procédure propre à un projet plutôt qu'une méthode de travail personnelle.

Pour les skills qu'on écrit soi-même, remplacer la copie par un lien —
`ln -s "$PWD/skills/<nom>" ~/.claude/skills/<nom>` — évite la dérive silencieuse entre la version
installée et celle du dépôt, qui finit toujours par arriver quand on corrige un skill en pleine
session sans le reporter.

## Ce que ce dépôt ne contient pas

Mes skills et commandes liés à mon activité et à ma ligne éditoriale restent privés. Seuls
figurent ici ceux dont la méthode est transposable.

## Licence

MIT — voir [LICENSE](LICENSE).

Le skill `questionnaire` est dérivé de [mattpocock/skills](https://github.com/mattpocock/skills),
lui aussi sous MIT ; le crédit figure en pied du fichier.
