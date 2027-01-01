"""Calcolo intero della prova 013: tre versioni, le tre letture, differenza normale e doppia."""
import csv, datetime, json, subprocess, traceback
import numpy as np, pandas as pd
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from forex.ricerca import dati, esame
from forex.ricerca.coppie import TUTTE, PRINCIPALI, INCROCI
from forex.ricerca.prova_013.motore import segnali, operazioni

QUI = Path("forex/ricerca/prova_013"); TMP = Path("forex/ricerca/dati/p013")
G28 = PRINCIPALI + INCROCI; G20 = [c for c in TUTTE if c not in G28]
CAL = dati.calendario()


def registra(versione, gruppo, differenza, stato, e=None, n=""):
    f = QUI / "varianti.csv"; nuovo = not f.exists()
    with f.open("a", newline="") as h:
        w = csv.writer(h)
        if nuovo: w.writerow("ora_utc commit versione gruppo differenza stato operazioni rendimento_annuo discesa sharpe t probabilita esito".split())
        commit = subprocess.run("git rev-parse --short HEAD".split(), capture_output=True, text=True).stdout.strip()
        w.writerow([datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M"), commit, versione, gruppo, differenza, stato, n]
                   + ([round(e[k], 5) for k in ("rendimento_annuo", "discesa_max", "sharpe", "t_robusto", "probabilita")] + [e["scritta"]] if e else [""] * 6))


def uno(c):
    m = dati.minuti(c); s = segnali(m); out = {}
    for v in ("ABC" if c in G28 else "A"):
        for dop in (1.0, 2.0):
            ops, gio = operazioni(c, m, s, v, dop)
            out[(v, dop)] = (ops, pd.DataFrame(gio, columns=["segnale", "giorno", "netto"]))
    # segnali per le quote: tutti quelli noti alle 16:00, anche se poi manca l'entrata
    return c, out, {v: s.index[s[v] & s.t_in.notna()] for v in "ABC"}


def al_calendario(g):
    i = np.minimum(CAL.searchsorted(pd.DatetimeIndex(g)), len(CAL) - 1)
    return CAL[i]


def serie_gruppo(res, coppie, v, dop):
    """quote: min(0,5; 4/segnali del giorno)."""
    n = pd.concat([pd.Series(1, index=res[c][1][v]) for c in coppie]).groupby(level=0).sum()
    w = np.minimum(0.5, 4 / n)
    pezzi = []
    for c in coppie:
        ops, gio = res[c][0][(v, dop)]
        if not len(ops): continue
        pezzi.append(pd.Series(gio.netto.values * w.reindex(gio.segnale).values, index=al_calendario(gio.giorno)))
    x = pd.concat(pezzi).groupby(level=0).sum().reindex(CAL, fill_value=0.0)
    return x, w, n


def main():
    with ProcessPoolExecutor(2) as p:
        res = {c: (o, s) for c, o, s in p.map(uno, TUTTE)}
    riass = {}
    for dop in (1.0, 2.0):
        S = {v: serie_gruppo(res, G28, v, dop)[0] for v in "ABC"}
        shs = [esame.sharpe(S[v]) for v in "ABC"]
        altre = serie_gruppo(res, G20, "A", dop)[0]; tutte = serie_gruppo(res, TUTTE, "A", dop)[0]
        casi = [(v, "28", S[v], shs, G28) for v in "ABC"]
        casi += [("A", "altre20_tre_versioni", altre, [esame.sharpe(altre), shs[1], shs[2]], G20),
                 ("A", "altre20_una_versione", altre, [esame.sharpe(altre)], G20),
                 ("A", "tutte48_solo_riporto", tutte, [esame.sharpe(tutte)], TUTTE)]
        for v, gr, x, lista, coppie in casi:
            try:
                e = esame.esame(x, lista)
                n = sum(len(res[c][0][(v, dop)][0]) for c in coppie)
                registra(v, gr, dop, "eseguita", e, n)
                riass[f"{v}|{gr}|{dop:g}"] = dict(e, operazioni=n, somma_netto=float(x.sum()))
            except Exception:
                registra(v, gr, dop, "errore " + traceback.format_exc()[-200:]); raise
        if dop == 1:
            for nome, x in [("A", S["A"]), ("B", S["B"]), ("C", S["C"]), ("altre20_A", altre), ("tutte48_A", tutte)]:
                x.rename("netto").rename_axis("giorno").to_csv(QUI / f"serie_{nome}.csv", float_format="%.10f")
        # una coppia alla volta, posizione 1 volta il conto
        X = {}
        for c in TUTTE:
            ops, gio = res[c][0][("A", dop)]
            X[c] = (pd.Series(gio.netto.values, index=al_calendario(gio.giorno)).groupby(level=0).sum().reindex(CAL, fill_value=0.0)
                    if len(ops) else pd.Series(0.0, index=CAL))
        shc = [esame.sharpe(X[c]) for c in TUTTE]; righe = []
        for c in TUTTE:
            e = esame.esame(X[c], shc); ops = res[c][0][("A", dop)][0]
            registra("A", c, dop, "eseguita", e, len(ops))
            righe.append(dict(coppia=c, gruppo="28" if c in G28 else "altre20", operazioni=len(ops),
                              medio_prima=ops.lordo.mean() if len(ops) else np.nan, medio_dopo=ops.netto.mean() if len(ops) else np.nan,
                              rendimento_annuo=e["rendimento_annuo"], discesa=e["discesa_max"], anni_in_perdita=" ".join(map(str, e["anni_in_perdita"])),
                              somma_netto=X[c].sum(), t=e["t_robusto"], probabilita=e["probabilita"], passa="si" if e["passa"] else "no"))
        pc = pd.DataFrame(righe)
        pc.to_csv(QUI / ("per_coppia.csv" if dop == 1 else "per_coppia_differenza_doppia.csv"), index=False, float_format="%.8f")
        if dop == 1:
            pd.DataFrame(X).rename_axis("giorno").to_csv(QUI / "serie_coppie_A.csv.gz", float_format="%.10f")
    for v in "ABC":
        coppie = TUTTE if v == "A" else G28
        o = pd.concat([res[c][0][(v, 1.0)][0] for c in coppie]).sort_values(["giorno", "coppia"])
        o["gruppo"] = np.where(o.coppia.isin(G28), "28", "altre20")
        o["quota_nel_gruppo"] = 0.0
        for gr, cc in (("28", G28), ("altre20", G20)):
            if v != "A" and gr != "28": continue
            w = serie_gruppo(res, cc, v, 1.0)[1]; m = o.gruppo == gr
            o.loc[m, "quota_nel_gruppo"] = w.reindex(o.giorno[m]).values
        o.to_csv(QUI / f"operazioni_{v}.csv.gz", index=False, float_format="%.8f")
    (TMP / "riassunto.json").write_text(json.dumps(riass, indent=1))
    for k, e in riass.items():
        print(k, f"n={e['operazioni']} r={e['rendimento_annuo']*100:.2f}% dd={e['discesa_max']*100:.1f} sh={e['sharpe']:.2f} t={e['t_robusto']:.2f} p={e['probabilita']:.2f} neg={e['anni_in_perdita']}")


if __name__ == "__main__":
    main()
