#!/usr/bin/env python3
"""Retrouve les sessions Claude Code ouvertes au moment d'un crash et les relance.

  reprise.py                     liste les sessions, ne lance rien
  reprise.py --lancer            les rouvre (un onglet Ptyxis chacune) avec le message de reprise
  reprise.py --lancer --sauf ID  sans celle-ci (--seulement ID pour l'inverse, répétables)
  reprise.py --commandes         affiche les commandes à lancer à la main (autre terminal)
"""
import argparse, glob, json, os, shlex, shutil, subprocess, sys, time

BASE = os.environ.get("CLAUDE_CONFIG_DIR") or os.path.expanduser("~/.claude")
MESSAGE = (
    "Reprends. L'ordinateur a planté : les processus en arrière-plan sont morts et les fichiers "
    "de /tmp ont pu disparaître. Avant de refaire une action visible de l'extérieur (envoi, "
    "publication, déploiement), vérifie qu'elle n'est pas déjà partie. Si tu avais fini ou si tu "
    "attendais ma réponse, ne lance rien de nouveau : rappelle-moi en deux lignes où on en est."
)
ECART_GROUPE = 10  # secondes entre deux fermetures d'un même arrêt du terminal


def lire(f):
    s = {"id": os.path.basename(f)[:-6], "fichier": f, "mtime": os.path.getmtime(f), "titre": "",
         "cwd": None, "mode": None, "entree": None, "propre": False, "messages": 0}
    projet = os.path.basename(os.path.dirname(f))
    for ligne in open(f, errors="replace"):
        try:
            d = json.loads(ligne)
        except ValueError:
            continue  # la dernière ligne peut être tronquée par le crash
        if not isinstance(d, dict):
            continue
        t = d.get("type")
        s["titre"] = d.get("customTitle") or d.get("aiTitle") or s["titre"]
        s["mode"] = d.get("permissionMode") or s["mode"]
        s["entree"] = d.get("entrypoint") or s["entree"]
        c = d.get("cwd")
        # --resume ne trouve la session que depuis son dossier d'origine, pas depuis le dernier cd
        if c and not s["cwd"] and "".join(x if x.isalnum() else "-" for x in c) == projet:
            s["cwd"] = c
        if t in ("user", "assistant"):
            s["messages"] += 1
            s["propre"] = False
        elif t == "cost-state":  # écrit à la fermeture, jamais lors d'une coupure brutale
            s["propre"] = True
    return s


def actives():
    ids = {os.environ.get("CLAUDE_CODE_SESSION_ID")}
    for f in glob.glob(f"{BASE}/sessions/*.json"):
        try:
            d = json.load(open(f))
            cmd = open(f"/proc/{d['pid']}/cmdline").read()
        except (OSError, ValueError, KeyError):
            continue
        if "claude" in cmd:
            ids.add(d.get("sessionId"))
    return ids


def debut_demarrage(instant):
    """Début du démarrage de la machine pendant lequel `instant` se situe."""
    try:
        r = subprocess.run(["journalctl", "--list-boots", "-o", "json"],
                           capture_output=True, text=True, timeout=10)
        debuts = [b["first_entry"] / 1e6 for b in json.loads(r.stdout)]
        return max(d for d in debuts if d <= instant)
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError):
        return instant - 48 * 3600


def trouver(jours):
    vives, limite = actives(), time.time() - jours * 86400
    fichiers = [f for f in glob.glob(f"{BASE}/projects/*/*.jsonl")
                if os.path.getmtime(f) > limite and os.path.basename(f)[:-6] not in vives]
    ss = [s for s in map(lire, fichiers) if s["messages"] and s["entree"] in (None, "cli")]
    ss.sort(key=lambda s: s["mtime"])

    coupees = [s for s in ss if not s["propre"]]
    if coupees:
        debut = debut_demarrage(coupees[-1]["mtime"])
        coupees = [s for s in coupees if s["mtime"] >= debut]

    # Terminal tombé seul : chaque session reçoit un signal et se ferme « proprement », toutes ensemble.
    groupe = []
    for s in reversed([s for s in ss if s["propre"]]):
        if groupe and groupe[-1]["mtime"] - s["mtime"] > ECART_GROUPE:
            if len(groupe) > 1:
                break
            groupe = []
        groupe.append(s)
    groupe = groupe[::-1] if len(groupe) > 1 else []

    # Le crash est le dernier événement en date.
    if groupe and (not coupees or groupe[-1]["mtime"] > coupees[-1]["mtime"]):
        return "groupe", groupe
    return "coupees", coupees


def commande(s, message):
    claude = shutil.which("claude") or "claude"
    c = [claude]
    if s["mode"] == "bypassPermissions":
        c.append("--dangerously-skip-permissions")
    elif s["mode"] and s["mode"] != "default":
        c += ["--permission-mode", s["mode"]]
    return shlex.join(c + ["--resume", s["id"], message])


def ouvrir(s, message):
    shell = os.environ.get("SHELL") or "/bin/bash"
    # DISABLE_AUTO_UPDATE : sinon Oh My Zsh peut demander « mettre à jour ? » et bloquer l'onglet.
    subprocess.Popen(
        ["ptyxis", "--tab", "-d", s["cwd"], "-T", s["titre"] or s["id"][:8], "--",
         "env", "DISABLE_AUTO_UPDATE=true", shell, "-ic", f"{commande(s, message)}; exec {shell}"],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)


def repartie(s):
    """Vrai si un nouveau message figure dans la conversation depuis la relance."""
    return s["id"] in actives() and lire(s["fichier"])["messages"] > s["messages"]


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--lancer", action="store_true")
    p.add_argument("--commandes", action="store_true")
    p.add_argument("--sauf", action="append", default=[], metavar="ID")
    p.add_argument("--seulement", action="append", default=[], metavar="ID")
    p.add_argument("--message", default=MESSAGE)
    p.add_argument("--jours", type=float, default=7, help="ancienneté maximale (défaut : 7)")
    a = p.parse_args()

    genre, ss = trouver(a.jours)
    if a.seulement:
        ss = [s for s in ss if s["id"].startswith(tuple(a.seulement))]
    if a.sauf:
        ss = [s for s in ss if not s["id"].startswith(tuple(a.sauf))]
    if not ss:
        print("Aucune session à relancer.")
        return 0

    print({"coupees": "Coupées net (PC redémarré ou processus tués) :",
           "groupe": "Fermées toutes ensemble (terminal tombé, ou fenêtre fermée exprès) :"}[genre])
    for s in ss:
        quand = time.strftime("%d/%m %H:%M", time.localtime(s["mtime"]))
        print(f"  {s['id'][:8]}  {quand}  {s['titre'] or '(sans titre)'}  [{s['cwd'] or 'dossier inconnu'}]")

    perdues = [s for s in ss if not s["cwd"] or not os.path.isdir(s["cwd"])]
    for s in perdues:
        print(f"IGNORÉE {s['id'][:8]} : son dossier d'origine n'existe plus.")
    ss = [s for s in ss if s not in perdues]

    if a.commandes:
        for s in ss:
            print(f"cd {shlex.quote(s['cwd'])} && {commande(s, a.message)}")
        return 0
    if not a.lancer:
        return 0
    if not shutil.which("ptyxis"):
        print("Ptyxis introuvable : utiliser --commandes.", file=sys.stderr)
        return 1

    for s in ss:
        ouvrir(s, a.message)
        time.sleep(1)  # évite de charger toutes les sessions au même instant
    attente, fin = list(ss), time.time() + 40
    while attente and time.time() < fin:
        time.sleep(1)
        attente = [s for s in attente if not repartie(s)]
    print(f"\n{len(ss) - len(attente)}/{len(ss)} reparties.")
    for s in attente:
        print(f"À VÉRIFIER {s['id'][:8]} {s['titre']} : pas de reprise constatée, regarder l'onglet.")
    return 1 if attente or perdues else 0


if __name__ == "__main__":
    sys.exit(main())
