---
name: ios-restore
description: Restaurer / réinitialiser un iPhone ou iPad depuis Linux avec idevicerestore, y compris un appareil verrouillé (« iPhone indisponible », code oublié, écran noir). Couvre le mode récupération, le mode DFU, le mode restreint USB et le verrouillage d'activation. À utiliser dès qu'il s'agit de réinitialiser, restaurer, débloquer ou reflasher un appareil iOS/iPadOS depuis une machine Linux.
---

# Restauration iOS / iPadOS depuis Linux

## Vérification bloquante — à faire AVANT toute manipulation

**Le verrouillage d'activation.** Sur un appareil verrouillé, « Localiser » est forcément resté activé
(impossible de le désactiver sans déverrouiller). Après restauration, l'appareil exigera
**l'identifiant Apple et le mot de passe du compte auquel il est lié**. Sans eux, il reste bloqué
sur l'écran d'activation, définitivement — aucun outil ne contourne cela.

Demander explicitement à l'utilisateur s'il possède ces identifiants **avant** de lancer quoi que ce
soit. Une restauration sans eux transforme un appareil verrouillé mais intact en presse-papier.

Prévoir aussi un **accès réseau pour l'appareil** à la fin (Wi-Fi configurable dans l'assistant,
partage de connexion, ou données mobiles) : l'activation contacte les serveurs Apple.

## Installation (Ubuntu / Debian)

```bash
sudo apt update
sudo apt install -y libimobiledevice-1.0-6 libimobiledevice-utils usbmuxd idevicerestore irecovery
```

⚠️ Le paquet `libimobiledevice6` **n'existe pas** — c'est `libimobiledevice-1.0-6`. Beaucoup de
tutoriels en ligne donnent le mauvais nom. Vérifier avec `apt-cache policy` en cas de doute.

`irecovery` est indispensable au diagnostic : il montre si l'appareil dialogue réellement.

## Piège n°1 : le mode restreint USB

Depuis iOS 11.4.1, si l'appareil n'a pas été déverrouillé avec son code depuis plus d'une heure,
le connecteur **ne fait plus que charger** — les lignes de données sont coupées côté appareil.

Conséquence : **un appareil verrouillé n'apparaît JAMAIS dans `lsusb`** en mode normal. C'est
attendu, pas une panne.

Ne jamais diagnostiquer un câble ou un port avec l'appareil iOS lui-même : port mort et mode
restreint donnent un résultat identique. Tester un port avec un **périphérique non-Apple**
(souris, clé USB).

En mode récupération ou DFU, c'est le bootloader qui gère l'USB : le mode restreint ne s'applique
plus et l'appareil **doit** apparaître.

## Entrer en mode récupération

Garder le câble branché à l'ordinateur — sans ordinateur détecté au bout du fil, l'appareil
démarre normalement au lieu d'entrer en récupération.

**iPhone 8 et plus récent, iPad sans bouton Accueil :**
1. Volume **Haut** — presser et relâcher aussitôt (comme un clic)
2. Volume **Bas** — presser et relâcher aussitôt, enchaîné
3. Bouton **latéral / supérieur** — maintenir **sans relâcher**

**iPhone 7 / 7 Plus :** Volume Bas + bouton latéral maintenus ensemble.

**iPhone 6s et antérieur, iPad avec bouton Accueil :** bouton Accueil + bouton latéral maintenus ensemble.

**Repères de durée** (l'erreur la plus fréquente est de relâcher trop tôt) :
- ~10 s → écran noir puis logo Apple — **continuer à maintenir**, le logo n'est pas la fin
- ~25-30 s → le logo laisse place à l'icône de câble pointant vers un ordinateur → **relâcher**
- \> 40 s de logo Apple seul → c'est raté, recommencer

Vérifier immédiatement :

```bash
lsusb | grep -i 05ac        # 05ac:1281 = recovery | 05ac:1227 = DFU
sudo irecovery -q           # doit afficher CPID, ECID, MODE et surtout NONC
```

Si `NONC` est absent, l'appareil ne dialogue pas correctement : ne pas lancer la restauration.

## Piège n°2 : le mode récupération expire (cause d'échec la plus fréquente)

**Le mode récupération sort tout seul après ~10 minutes sans recevoir de commande.**

`idevicerestore -e -l` télécharge d'abord l'IPSW (8-10 Go, souvent > 8 min) *puis* interroge
l'appareil. Pendant le téléchargement, aucune commande n'est envoyée : l'appareil décroche et la
restauration échoue avec des messages trompeurs :

```
Device is in an invalid state
Device supports Image4: false
Getting ApNonce failed / Getting SepNonce failed
ERROR: Unable to send TSS request
Unable to get SHSH blobs for this device
```

Ces erreurs ne signalent **ni** un problème de câble, **ni** un refus d'Apple : l'appareil n'était
plus connecté.

**Toujours procéder en deux temps :**

```bash
# 1. Télécharger seulement (appareil non nécessaire) — -n = no-action
sudo idevicerestore -n -l

# 2. Mettre en mode récupération, vérifier avec irecovery -q, puis restaurer
#    depuis le fichier local : démarre en quelques secondes
sudo idevicerestore -e "/chemin/vers/iPhone11,8_18.7.10_22H374_Restore.ipsw"
```

⚠️ **Quoter le chemin** : les noms d'IPSW contiennent une virgule (`iPhone11,8`).

⚠️ La confirmation d'effacement n'accepte que **`YES`** en majuscules — `yes` est refusé.
Répondre vite, le compteur du mode récupération tourne.

## Pendant la restauration

- **Ne jamais débrancher.** Une coupure pendant l'écriture du firmware peut rendre l'appareil irrécupérable.
- Empêcher la veille : `systemd-inhibit --what=sleep:idle --why="restauration iOS" sleep 3600`
- L'appareil change plusieurs fois d'identifiant USB et se déconnecte brièvement : c'est normal.
- Durée typique : ~7 min d'écriture, puis 5-15 min de finalisation par l'appareil lui-même
  (seconde barre de progression, sans le PC).
- Fin attendue : `Done: restoring succeeded.` puis l'écran « Bonjour ».

Suivi utile en arrière-plan pendant l'opération :

```bash
while :; do
  printf '%s | %s\n' \
    "$(lsusb | grep -oiE '05ac:[0-9a-f]{4}' || echo absent)" \
    "$(pgrep -x idevicerestore >/dev/null && echo ACTIF || echo TERMINE)"
  sleep 10
done
```

## Ne pas proposer une VM Windows

Le passthrough USB en machine virtuelle est la cause classique d'échec des restaurations iOS :
l'appareil change d'identité USB trois ou quatre fois et la VM doit le recapturer à chaque
transition. Une restauration interrompue en plein flash est le vrai scénario de brique.

De plus, cela ne résout rien : un appareil verrouillé est tout aussi invisible sous Windows
(mode restreint USB). Si un autre système est nécessaire, orienter vers une **machine physique**
(Mac/Finder ou Windows/iTunes), ou un Apple Store.

## Diagnostic rapide

| Symptôme | Cause probable |
|---|---|
| Rien dans `lsusb`, appareil verrouillé, mode normal | Mode restreint USB — **normal**, passer en récupération |
| Rien dans `lsusb` **en mode récupération** | Câble sans fils de données, ou port mort — tester le port avec un périphérique non-Apple |
| Logo Apple puis retour à l'écran verrouillé | Bouton relâché trop tôt, ou aucun ordinateur détecté au bout du câble |
| `Device is in an invalid state`, `ApNonce failed` | L'appareil a quitté le mode récupération — retélécharger d'abord, restaurer ensuite |
| `Invalid input` sur la confirmation | Taper `YES` en majuscules |

Notes : l'IPSW n'est pas conservé par `-l` en mode « download on demand » selon les versions —
vérifier le répertoire courant. Un appareil en mode récupération s'énumère toujours en USB 2.0
(480 Mbps) : ce n'est pas un défaut, et le débit du port n'a aucune importance ici.
