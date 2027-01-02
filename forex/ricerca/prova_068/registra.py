"""Prova 068: aggiunge righe al registro delle varianti (sola aggiunta)."""
import csv, datetime, os, subprocess

F = "/home/user/agentic_trading_system/forex/ricerca/prova_068/varianti.csv"
CAMPI = "ora_utc commit versione lettura stato esame rendimento_annuo sharpe t_robusto probabilita discesa operazioni nota".split()


def registra(**k):
    nuovo = not os.path.exists(F)
    k["ora_utc"] = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M")
    k["commit"] = subprocess.run(["git", "-C", "/home/user/agentic_trading_system", "log", "-1", "--format=%h"], capture_output=True, text=True).stdout.strip()
    with open(F, "a", newline="") as f:
        w = csv.DictWriter(f, CAMPI)
        if nuovo: w.writeheader()
        w.writerow(k)
