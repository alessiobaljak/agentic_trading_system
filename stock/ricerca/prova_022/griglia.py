"""Prova 22: l'elenco esatto delle varianti con dati che i prezzi non hanno (scritto prima di ogni calcolo, 12 dicembre 2026).
Non legge dati. Il numero e l'elenco per famiglia scritti in REGOLE.md vengono da qui. Non si allarga dopo aver visto i risultati."""
from __future__ import annotations

from itertools import product

QUOTE = (0.10, 0.20)          # il 10% o il 20% piu' alto comprato, il 10% o il 20% piu' basso venduto (universo: 500 azioni)
COPERTURE = ("pari", "spy")   # pari: lato corto = le azioni piu' basse; spy: lato corto = SPY

# (famiglia, sigla, parametri, tenute). Segnali in classifica; i dati e le date sono in REGOLE.md.
SEGNALI = [
    ("dopo gli utili (data vera)", "EAR", {"finestra": 1}, (21, 63)),      # rendimento in eccesso su SPY del solo giorno di reazione
    ("dopo gli utili (data vera)", "EAR", {"finestra": 3}, (21, 63)),      # dal giorno prima al giorno dopo la reazione
    ("sorpresa degli utili", "SUE", {"tipo": "stagionale"}, (21, 63)),     # (EPS - EPS di un anno prima) / dev. std. delle ultime 8 differenze
    ("sorpresa degli utili", "SUE", {"tipo": "su_prezzo"}, (21, 63)),      # (EPS - EPS di un anno prima) / prezzo
    ("qualita' dei bilanci", "ACCANTONAMENTI", {}, (21, 63)),              # Sloan 1996: (utile netto - flusso di cassa operativo) / attivo medio
    ("qualita' dei bilanci", "CRESCITA_ATTIVO", {}, (21, 63)),             # Cooper, Gulen e Schill 2008 JF
    ("qualita' dei bilanci", "REDDITIVITA", {}, (21, 63)),                 # Novy-Marx 2013 JFE: utile lordo / attivo
    ("riacquisti ed emissioni", "AZIONI_12M", {}, (21, 63)),               # Pontiff e Woodgate 2008 JF: meno la variazione % delle azioni in 12 mesi
    ("riacquisti ed emissioni", "RIACQUISTI", {}, (21, 63)),               # Ikenberry, Lakonishok e Vermaelen 1995; Grullon e Michaely 2004
    ("vendite allo scoperto (FINRA)", "GIORNI_COPERTURA", {}, (10, 21)),   # meno i giorni di copertura (Desai e altri 2002 JF)
    ("vendite allo scoperto (FINRA)", "CORTO_SU_AZIONI", {}, (10, 21)),    # meno posizione corta / azioni in circolazione (Asquith, Pathak e Ritter 2005)
    ("vendite allo scoperto (FINRA)", "CORTO_VARIAZIONE", {}, (10, 21)),   # meno la variazione % fra due pubblicazioni (Boehmer, Jones e Zhang 2008 JF)
    ("combinazione dei dati veri", "COMBI", {"parti": "EAR3+SUE_stagionale+ACCANTONAMENTI+AZIONI_12M"}, (21, 63)),
]
# Premio prima degli utili: non e' una classifica. Compra a pesi uguali tutte le azioni la cui data attesa cade nei prossimi W giorni.
PREMIO = [("premio prima degli utili", "PREMIO", {"W": W, "contro": c}) for W, c in product((3, 5), ("spy", "altre"))]


def griglia() -> list[dict]:
    g: list[dict] = []
    for (fam, sigla, p, tenute), q, cop in product(SEGNALI, QUOTE, COPERTURE):
        for H in tenute:
            nome = sigla + "|" + "|".join(f"{k}={v}" for k, v in p.items()) + f"|tenuta={H}|quota={q}|copertura={cop}"
            g.append({"famiglia": fam, "nome": nome, "segnale": sigla, "tenuta": H, "quota": q, "copertura": cop, **p})
    for fam, sigla, p in PREMIO:
        nome = sigla + "|" + "|".join(f"{k}={v}" for k, v in p.items())
        g.append({"famiglia": fam, "nome": nome, "segnale": sigla, **p})
    return g


if __name__ == "__main__":
    from collections import Counter

    g = griglia()
    for f, n in sorted(Counter(v["famiglia"] for v in g).items()):
        print(f"{f:35s} {n}")
    print("TOTALE", len(g), "nomi distinti", len({v['nome'] for v in g}), "famiglie", len({v['famiglia'] for v in g}))
