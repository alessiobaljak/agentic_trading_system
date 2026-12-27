"""Prova 203: costruisce universo.csv (prova, file, colonna, tipo, dentro, motivo) guardando solo nomi, date e giorni pieni.
Nessun rendimento calcolato. Letture: AMBIGUITA.md. Lancio dalla radice:
PYTHONDONTWRITEBYTECODE=1 python3 -m stock.ricerca.prova_203.universo"""
import csv, fnmatch, re
from pathlib import Path

import pandas as pd

from stock.ricerca.vault import taglia
from stock.ricerca.prova_119 import prova as P119

QUI = Path("/home/user/agentic_trading_system/stock/ricerca/prova_203")
R = QUI.parent
NOMI = ["serie_nette*.csv.gz", "serie_giornaliere*.csv.gz", "serie_V*.csv", "serie.csv"]
RIPIEGO = ["rendimenti*.csv", "rendimenti*.csv.gz"]
ESCLUSE = {6: "solo aste", 12: "solo aste", 13: "solo aste", 117: "solo aste", 122: "solo aste", 140: "la 13 rifatta: solo aste",
           21: "corti non prestabili", 39: "corti non prestabili", 22: "errore sui frazionamenti", 56: "dichiarata sbagliata", 109: "dichiarata sbagliata",
           76: "miscela di altre serie", 118: "leva su altre serie", 119: "leva su altre serie", 120: "miscela di altre serie", 121: "miscela e leva su altre serie"}
V15 = ["V1", "V2", "V3", "V4", "V5"]
V16 = V15 + ["V6"]
S, E = "sul conto", "oltre"
# prove dalla 78: (file, colonne buone, tipo). {v} nel nome del file = una colonna per file.
NUOVE = {
    78: ("rendimenti_giornalieri.csv", V15, S), 80: ("rendimenti_giornalieri.csv", ["V1_commerciali_contro_la_folla", "V2_solo_lunghi", "V3_fondi_gestiti_affollati", "V4_accordo_dei_due", "V5_260_settimane_90_10"], S),
    81: ("rendimenti_giornalieri.csv", V15, S), 82: ("rendimenti_giornalieri_conto.csv", V15, S), 83: ("rendimenti_giornalieri_conto.csv", ["V1", "V2", "V3", "V4"], S),
    85: ("rendimenti_giornalieri_conto.csv", ["V1", "V2", "V3", "V4"], S), 86: ("rendimenti_giornalieri.csv", ["V1", "V2", "V3", "V4"], S),
    87: ("rendimenti_giornalieri.csv", [f"oltre_contanti_V{i}" for i in range(1, 5)], E), 88: ("rendimenti_giornalieri.csv", [f"V{i}_sul_conto" for i in range(1, 5)], S),
    89: ("rendimenti_giornalieri.csv", [f"V{i}_netto_oltre_contanti" for i in (1, 3, 4)], E),
    90: ("rendimenti_giornalieri.csv", [f"oltre_contanti_V{i}" for i in range(1, 6)], E),
    **{p: ("rendimenti_giornalieri.csv", [f"oltre_contanti_V{i}" for i in range(1, 6)], E) for p in (91, 92, 93, 94, 97, 98, 99, 100)},
    95: ("rendimenti_giornalieri.csv", [f"V{i}_sul_conto" for i in range(1, 6)], S), 96: ("rendimenti_giornalieri.csv", V15, S),
    101: ("rendimenti_giornalieri.csv", V15, S), 102: ("rendimenti_giornalieri.csv", V15, S), 103: ("rendimenti_giornalieri.csv", ["V1", "V2", "V3", "V5"], S),
    104: ("rendimenti_giornalieri.csv", [f"V{i}_sul_conto" for i in (1, 3, 4, 5)], S), 105: ("rendimenti_giornalieri.csv", ["V1", "V2", "V3", "V5"], S),
    106: ("rendimenti_giornalieri.csv", ["V1", "V2", "V4", "V5"], S), 108: ("rendimenti_giornalieri.csv", V16, S),
    110: ("serie_giornaliere_2016_2024.csv.gz", V16, S), 111: ("serie_{v}.csv", V16, S),
    112: ("rendimenti_giornalieri.csv", [f"oltre_contanti_V{i}" for i in (1, 2, 3, 4, 6)], E), 113: ("rendimenti_giornalieri.csv", V16, S),
    115: ("serie_{v}.csv", V15, S), 116: ("rendimenti_giornalieri.csv", V16, S), 123: ("serie_giornaliere.csv.gz", V16, S), 124: ("serie_{v}.csv", V16, E),
    125: ("rendimenti_giornalieri.csv", V16, S), 126: ("serie_{v}.csv", V16, E), 127: ("serie_{v}.csv", V16, E), 128: ("rendimenti_giornalieri.csv", V16, S),
    129: ("rendimenti_giornalieri.csv", V16, S), 131: ("rendimenti_giornalieri.csv", V16, S), 133: ("rendimenti_giornalieri.csv", V16, S),
    **{p: ("rendimenti_giornalieri.csv", V16, S) for p in (134, 135, 136, 137, 138, 141, 142, 143, 151)},
    **{p: ("rendimenti_giornalieri.csv", V15, S) for p in (144, 145, 146, 148, 149, 150, 152, 155, 157)},
    153: ("rendimenti_giornalieri.csv", [f"V{i}_sul_conto" for i in range(1, 6)], S),
    154: ("serie.csv", [f"V{i} 2016-2024" for i in range(1, 6)], S), 158: ("rendimenti_2016_2024.csv", V15, S), 159: ("serie.csv", V15, S),
}
# fino alla 75: il tipo della 76, con le correzioni
CONTRARI = {51: ("13_", "14_"), 54: ("4",), 59: ("4",)}
CORREZIONI = {54: E, 57: E, 64: S, 66: S, 67: S}


def numero(p):
    return int(str(p).split("->")[0])


def tipi76():
    u = pd.read_csv(R / "prova_076/universo.csv", dtype=str)
    out = {}
    for r in u.itertuples():
        if r.prova == "SPY":
            continue
        n = numero(r.prova)
        out[(n, r.colonna)] = E if r.tipo == "E" else S
    return out


def combacia(nome, modelli):
    return any(fnmatch.fnmatchcase(nome, m) for m in modelli)


_cache = {}


def leggi(f):
    if f not in _cache:
        d = pd.read_csv(R / f, index_col=0, parse_dates=True)
        d = taglia(d)
        _cache[f] = d[d.index >= "2016-01-01"]
    return _cache[f]


def costruisci():
    cal = P119.spy_rend().loc["2016-01-01":"2024-12-31"].index
    soglia = 0.95 * len(cal)
    t76 = tipi76()
    righe = []

    def metti(n, f, col, tipo, motivo=""):
        dentro = not motivo
        giorni = primo = ultimo = ""
        if dentro:
            d = leggi(f)
            assert col in d.columns, (n, f, col, list(d.columns)[:8])
            x = pd.to_numeric(d[col], errors="coerce")
            x = x[x.index.isin(cal)].dropna()
            giorni = len(x)
            primo, ultimo = (str(x.index[0].date()), str(x.index[-1].date())) if len(x) else ("", "")
            if not len(x) or x.index[0] > pd.Timestamp("2016-12-31"):
                motivo = "comincia dopo il 2016"
            elif x.index[-1] < pd.Timestamp("2024-12-30"):
                motivo = "non arriva al 31/12/2024"
            elif len(x) < soglia:
                motivo = f"meno del 95% dei giorni di borsa ({len(x)} su {len(cal)})"
        righe.append(dict(prova=n, file=f, colonna=col, tipo=tipo, dentro="no" if motivo else "si", motivo=motivo, giorni=giorni, primo=primo, ultimo=ultimo))

    for n in range(1, 160):
        d = R / f"prova_{n:03d}"
        file = sorted(p for p in d.rglob("*") if p.is_file() and "dati" not in p.parts[len(d.parts)] and not p.name.startswith("chiuso")
                      and combacia(p.name, NOMI + RIPIEGO)) if d.is_dir() else []
        rel = [str(p.relative_to(R)) for p in file]
        if n in ESCLUSE:
            for f in rel or [""]:
                righe.append(dict(prova=n, file=f, colonna="*", tipo="", dentro="no", motivo=ESCLUSE[n], giorni="", primo="", ultimo=""))
            continue
        nominati = [f for f in rel if combacia(Path(f).name, NOMI)]
        buoni = nominati or [f for f in rel if combacia(Path(f).name, RIPIEGO)]
        if not buoni:
            righe.append(dict(prova=n, file="", colonna="*", tipo="", dentro="no", motivo="nessun file con i nomi ammessi", giorni="", primo="", ultimo=""))
            continue
        if n >= 78:
            if n not in NUOVE:
                for f in buoni:
                    righe.append(dict(prova=n, file=f, colonna="*", tipo="", dentro="no", motivo="nessuna serie da usare (vedi AMBIGUITA)", giorni="", primo="", ultimo=""))
                continue
            modello, colonne, tipo = NUOVE[n]
            usati = []
            for col in colonne:
                if "{v}" in modello:
                    f = f"prova_{n:03d}/risultati/{modello.format(v=col)}"
                    nome = pd.read_csv(R / f, nrows=0).columns[1]
                    d_ = leggi(f)
                    if col not in d_.columns:
                        _cache[f] = d_.rename(columns={nome: col})
                else:
                    f = f"prova_{n:03d}/risultati/{modello}"
                usati.append(f)
                metti(n, f, col, tipo)
            for f in rel:
                if "{v}" in modello:
                    if f not in usati:
                        righe.append(dict(prova=n, file=f, colonna="*", tipo="", dentro="no", motivo="controllo, costo alternativo o confronto", giorni="", primo="", ultimo=""))
                elif f in usati:
                    for c in pd.read_csv(R / f, nrows=0).columns[1:]:
                        if c not in colonne:
                            righe.append(dict(prova=n, file=f, colonna=c, tipo="", dentro="no", motivo="controllo, confronto, diagnosi o colonna accessoria", giorni="", primo="", ultimo=""))
                else:
                    righe.append(dict(prova=n, file=f, colonna="*", tipo="", dentro="no", motivo="altro file (diagnosi, altro periodo o nome non ammesso)", giorni="", primo="", ultimo=""))
            continue
        # fino alla 75
        for f in rel:
            if f not in buoni or f.endswith("serie_nette_A.csv.gz") or "_1559" in f or "prima_della" in f:
                righe.append(dict(prova=n, file=f, colonna="*", tipo="", dentro="no", motivo="altro file (stadio intermedio, diagnosi o nome non ammesso)", giorni="", primo="", ultimo=""))
                continue
            colonne = list(pd.read_csv(R / f, nrows=0).columns[1:])
            for col in colonne:
                if (n, col) in t76:
                    tipo = CORREZIONI.get(n, t76[(n, col)])
                elif n == 48 and col.startswith("V"):
                    tipo = S
                elif n in (61, 73) and col.endswith("_insieme"):
                    tipo = S
                else:
                    tipo = None
                if n in (61, 73):
                    if not (col.endswith("_insieme") and not col.startswith("V6")):
                        metti(n, f, col, tipo or "", "diagnosi (gamba sola), controllo o confronto")
                        continue
                    tipo = S
                if tipo is None:
                    metti(n, f, col, "", "controllo, confronto, colonna accessoria o fuori dall'elenco della 76")
                elif n in CONTRARI and (col in CONTRARI[n] or col.startswith(tuple(c for c in CONTRARI[n] if c.endswith("_")) or ("\0",))):
                    metti(n, f, col, tipo, "direzione contraria di controllo")
                elif col.endswith("LIMITE"):
                    metti(n, f, col, tipo, "copia con ordine limite (costo alternativo)")
                else:
                    metti(n, f, col, tipo)
    return pd.DataFrame(righe)


if __name__ == "__main__":
    u = costruisci()
    u.to_csv(QUI / "universo.csv", index=False, quoting=csv.QUOTE_MINIMAL)
    d = u[u.dentro == "si"]
    print("colonne dentro", len(d), "prove", d.prova.nunique(), "tipi", d.tipo.value_counts().to_dict())
    print(sorted(d.prova.unique()))
    print(u[u.dentro == "no"].motivo.str.replace(r" \(\d+ su \d+\)", "", regex=True).value_counts().to_string())
    cov = u[u.motivo.str.startswith("meno del 95")]
    print("sotto 95%:", cov.groupby("prova").size().to_dict())
