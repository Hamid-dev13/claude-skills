---
name: reprise-crash
description: Relance toutes les discussions Claude Code qui étaient ouvertes quand l'ordinateur ou le terminal a planté, chacune dans son onglet, avec un message de reprise. À utiliser dès que l'utilisateur dit « mon PC a crashé », « l'ordi a redémarré », « le terminal est tombé », « relance mes discussions », « relance mes sessions », ou tape /reprise-crash.
---

# Reprise après un crash

`reprise.py` est à côté de ce fichier. Il liste sans rien lancer ; `--lancer` rouvre.

## 1. Lister

```bash
python3 <dossier du skill>/reprise.py
```

La première ligne dit comment les sessions se sont arrêtées, et la suite en dépend.

- **« Coupées net »** : le PC a redémarré ou les processus ont été tués. Aucun doute, enchaîner
  sur l'étape 2 sans demander confirmation : l'appel du skill vaut accord.
- **« Fermées toutes ensemble »** : le terminal est tombé seul, ou l'utilisateur a fermé sa
  fenêtre. Les deux laissent la même trace. S'il vient de parler d'un crash et que l'heure
  correspond, enchaîner. Sinon, montrer la liste et demander.
- **« Aucune session »** : le dire, sans aller rouvrir de vieilles discussions pour compenser.

## 2. Relancer

```bash
python3 <dossier du skill>/reprise.py --lancer
```

Prévoir un délai d'au moins 90 s pour la commande. `--sauf ID` écarte une session, `--seulement ID` n'en garde qu'une (début
d'identifiant, répétables). Hors Ptyxis, `--commandes` affiche de quoi relancer à la main.

Ne pas raccourcir le message en « reprends » ou « go ». Une discussion qui avait fini se termine
souvent par une proposition (« je peux aussi supprimer… ») : un « go » sec l'accepte. Le message
par défaut demande aussi de vérifier qu'un envoi n'est pas déjà parti avant de le refaire.

## 3. Rendre compte

Donner la liste des discussions reparties, et celles marquées « À VÉRIFIER » ou « IGNORÉE ». Ne
pas relancer une session « À VÉRIFIER » sans regarder son onglet : elle y est peut-être ouverte,
et deux processus sur la même discussion la corrompent.

## Pièges

- **Un onglet reste vide, sans `claude`.** Le shell pose une question au démarrage, typiquement
  la mise à jour d'Oh My Zsh. Le script la désactive, une autre question du même genre bloquerait
  pareil.
- **`No conversation found`.** `--resume` cherche dans le projet du dossier courant. Il faut le
  dossier où la session a démarré, pas celui de son dernier `cd`.
- **La date des fichiers ne dit pas ce qui était ouvert.** Une discussion fermée juste avant le
  crash est plus récente qu'une discussion ouverte depuis la veille. Le critère est l'entrée
  `cost-state` : écrite à la fermeture (`/exit`, Ctrl+C, fenêtre fermée), absente après une coupure.
- **`~/.claude/sessions/` n'aide pas.** Claude Code y efface les sessions mortes dès qu'il
  redémarre, donc avant que ce skill puisse les lire.

Le format de ces fichiers est interne à Claude Code et peut changer. Si la liste paraît fausse,
comparer la fin d'une session fermée normalement et celle d'une session coupée.
