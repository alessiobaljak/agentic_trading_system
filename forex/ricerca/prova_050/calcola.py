"""Prova 50: calcolo intero 2016-2024, una coppia alla volta. Scrive serie, operazioni, tabelle e il registro delle versioni (in sola aggiunta).
Uso: PYTHONPATH=. python3 forex/ricerca/prova_050/calcola.py"""
import gzip, json
from datetime import datetime, timezone
import numpy as np
import pandas as pd
from forex.ricerca import dati, esame as E
from forex.ricerca.coppie import INCROCI, PRINCIPALI, TUTTE
from forex.ricerca.prova_050 import motore as M

QUI = M.QUI
GRUPPO = PRINCIPALI + INCROCI
ALTRE = [c for c in TUTTE if c not in GRUPPO]
LETTURE = {"gruppo28": GRUPPO, "altre20": ALTRE, "tutte48": TUTTE}
PESO = {"gruppo28": 5 / 56, "altre20": 5 / 40, "tutte48": 5 / 96}
TRY = ("USDTRY", "EURTRY")
ORG = int(M.in_minuti([pd.Timestamp("2016-01-01")])[0]); LUNGO = int(M.in_minuti([pd.Timestamp("2025-01-03")])[0]) - ORG


def percorso(cp, df, path, cost, conto, w):
    """Aggiunge il conto minuto per minuto (dentro ogni giorno di scambio, dalle 17:00 di New York)."""
    t, c = cp.t, cp.c
    fine_giorno = {g: M.chiusura_di(g) for g in df.giorno_uscita.unique()}
    for r in df.itertuples():
        np.add.at(conto, [r.te - ORG, r.tu - ORG], [1, -1])
        pezzi = [(r.giorno, r.te, r.tu, 0.0, None, 0.0)] if r.giorno == r.giorno_uscita else M.tratti(cp, r)
        for g, da, a, v0, v1, n in pezzi:
            i, j = np.searchsorted(t, [da, a])
            if j > i:
                v = M.valore(r, c[i:j]) * r.fx - v0
                passi = np.diff(np.append(t[i:j], a))
                path[t[i] - ORG:a - ORG] += w * np.repeat(v, passi)
        v0 = pezzi[-1][3]; fin = w * (r.netto - r.notte - v0)
        cost[r.tu - ORG] += fin; cost[fine_giorno[r.giorno_uscita] - ORG] -= fin


def riga_variante(versione, lettura, n, es, nota=""):
    f = QUI / "varianti.csv"
    nuovo = not f.exists()
    with f.open("a") as h:
        if nuovo: h.write("ora_utc,versione,lettura,operazioni,rendimento_annuo,discesa_max,sharpe,t_robusto,probabilita,anni_in_perdita,esame,nota\n")
        h.write(f"{datetime.now(timezone.utc):%Y-%m-%d %H:%M},{versione},{lettura},{n},{es['rendimento_annuo']:.5f},{es['discesa_max']:.5f},{es['sharpe']:.3f},"
                f"{es['t_robusto']:.3f},{es['probabilita']:.4f},{' '.join(map(str, es['anni_in_perdita']))},{'passa' if es['passa'] else 'no'},{nota}\n")


def main():
    cal = dati.calendario(); giorni = pd.bdate_range("2016-01-01", "2024-12-31")
    tab = {v: {} for v in M.VERSIONI}; serie = {v: {} for v in M.VERSIONI}; extra = {v: {} for v in M.VERSIONI}
    alt = {v: {k: {} for k in ("doppia", "lira", "londra", "newyork")} for v in M.VERSIONI}
    path = {v: np.zeros(LUNGO) for v in M.VERSIONI}; cost = {v: np.zeros(LUNGO + 5000) for v in M.VERSIONI}; conto = {v: np.zeros(LUNGO, np.int32) for v in M.VERSIONI}
    saltate, controlli = [], []
    conteggio = pd.read_csv(QUI / "conteggio.csv")
    for coppia in TUTTE:
        cp = M.carica(coppia); cambio = dati.in_dollari(coppia[3:])
        bad = int((~((cp.l <= cp.o + 1e-9) & (cp.o <= cp.h + 1e-9) & (cp.l > 0))).sum())
        for v in M.VERSIONI:
            df, sal = M.operazioni(cp, v, giorni)
            df = M.spese_di(cp, df, cambio=cambio)
            if not np.isfinite(df[["netto", "lordo"]].to_numpy()).all(): raise ValueError(f"{coppia} {v}: numeri non finiti")
            saltate += [(coppia, v, g.year, s) for g, s in sal]
            serie[v][coppia] = M.sul_calendario(M.giornaliero(cp, df), cal)
            d2 = M.spese_di(cp, df[["sessione", "lato", "te", "tu", "E", "X", "motivo"]], doppia=2.0, cambio=cambio)
            alt[v]["doppia"][coppia] = M.sul_calendario(M.giornaliero(cp, d2), cal)
            for s, nome in enumerate(("londra", "newyork")):
                alt[v][nome][coppia] = M.sul_calendario(M.giornaliero(cp, df[df.sessione == s]), cal)
            lira = serie[v][coppia].copy(); notti_try = 0
            if coppia in TRY:
                f = df[(df.giorno != df.giorno_uscita) & (df.lato > 0)]
                for r in f.itertuples():
                    gg = pd.date_range(r.giorno, r.giorno_uscita - pd.Timedelta(days=1))
                    n = sum(3 if x.dayofweek == (3 if coppia == "USDTRY" else 2) else 1 for x in gg if x.dayofweek < 5); notti_try += n
                    lira += M.sul_calendario(pd.Series([-0.20 / 360 * n], index=[r.giorno]), cal)
            alt[v]["lira"][coppia] = lira
            if coppia in GRUPPO: percorso(cp, df, path[v], cost[v], conto[v], PESO["gruppo28"])
            tab[v][coppia] = df
            extra[v][coppia] = {"fine_dati": int((df.motivo == "fine dati").sum()), "notti_try": notti_try, "prezzi_strani": bad}
            if coppia in GRUPPO and v in "AB":
                for s, nome in enumerate(("londra", "newyork")):
                    atteso = conteggio[(conteggio.coppia == coppia) & (conteggio.fascia == nome + ("60" if v == "A" else "30"))].rotture_anno.iloc[0] * 9
                    controlli.append((coppia, v, nome, int((df.sessione == s).sum()), round(atteso)))
        print(coppia, end=" ", flush=True)
        del cp
    print()
    diversi = [x for x in controlli if x[3] != x[4]]
    (dati.DATI / "p050").mkdir(parents=True, exist_ok=True)
    pd.DataFrame(controlli, columns=["coppia", "versione", "sessione", "operazioni", "conteggio"]).to_csv(QUI / "controllo_conteggi.csv", index=False)
    pd.DataFrame(saltate, columns=["coppia", "versione", "anno", "sessione"]).value_counts().rename("saltate").reset_index().sort_values(["versione", "coppia", "anno", "sessione"]).to_csv(QUI / "saltate.csv", index=False)

    ris = {"conteggi_diversi": diversi[:20], "n_conteggi_diversi": len(diversi), "versioni": {}}
    es = {}
    for lettura, coppie in LETTURE.items():
        x = {v: sum(serie[v][c] for c in coppie) * PESO[lettura] for v in M.VERSIONI}
        sh = [E.sharpe(x[v].to_numpy()) for v in M.VERSIONI]
        for v in M.VERSIONI:
            e = E.esame(x[v], sh); es[(lettura, v)] = e
            n = int(sum(len(tab[v][c]) for c in coppie)); riga_variante(v, lettura, n, e)
            ops = pd.concat([tab[v][c].assign(coppia=c) for c in coppie])
            anno = ops.giorno.dt.year.clip(upper=2024); w = PESO[lettura]
            r = {"esame": e, "operazioni": n, "lordo_medio": float(ops.lordo.mean()), "netto_medio": float(ops.netto.mean()),
                 "c_diff_medio": float(ops.c_diff.mean()), "c_scarto_medio": float(ops.c_scarto.mean()), "notte_media": float(ops.notte.mean()),
                 "operazioni_notte": int((ops.giorno != ops.giorno_uscita).sum()), "motivi": ops.motivo.value_counts().to_dict(),
                 "per_anno_somme": {k: {int(a): float(z) for a, z in (s * w).groupby(anno).sum().items()} for k, s in
                                    (("lordo", ops.lordo), ("diff", ops.c_diff), ("scarto", ops.c_scarto), ("notte_pagata", ops.notte.clip(upper=0)), ("notte_incassata", ops.notte.clip(lower=0)), ("netto", ops.netto))},
                 "operazioni_anno": {int(a): int(z) for a, z in ops.groupby(anno).size().items()}}
            for k in ("doppia", "lira", "londra", "newyork"):
                y = sum(alt[v][k][c] for c in coppie) * w; ey = E.esame(y, sh)
                r[k] = {q: ey[q] for q in ("rendimento_annuo", "discesa_max", "sharpe", "t_robusto", "per_anno", "anni_in_perdita", "scritta")}
            m = x[v]
            r["giorni_da_ricordare"] = {g: float(m.get(pd.Timestamp(g), np.nan)) for g in ("2016-10-07", "2019-01-03", "2024-08-05")}
            r["peggiori_giorni"] = {str(k.date()): float(z) for k, z in m.nsmallest(3).items()}
            ordin = m.sort_values(ascending=False)
            r["netto_somma"] = float(m.sum()); r["senza_10_migliori_giorni"] = float(ordin.iloc[10:].sum())
            valute = {}
            for c in coppie:
                z = float(tab[v][c].netto.sum()) * w
                for q in (c[:3], c[3:]): valute[q] = valute.get(q, 0.0) + z / 2
            r["valute"] = dict(sorted(valute.items(), key=lambda q: -q[1]))
            ris["versioni"].setdefault(v, {})[lettura] = r
            if lettura == "gruppo28":
                m.rename("netto").rename_axis("giorno").to_csv(QUI / f"serie_{v}.csv", float_format="%.8f")
    for v in M.VERSIONI:
        p = path[v] + np.cumsum(cost[v])[:LUNGO]; k = int(p.argmin())
        ris["versioni"][v]["peggiore_nel_giorno"] = [float(p[k]), str(M.istanti([k + ORG])[0])]
        ris["versioni"][v]["leva_massima"] = float(np.cumsum(conto[v]).max() * PESO["gruppo28"])

    righe = []
    for v in M.VERSIONI:
        sing = {c: serie[v][c] * 0.5 for c in TUTTE}; sh = [E.sharpe(sing[c].to_numpy()) for c in TUTTE]
        for c in TUTTE:
            e = E.esame(sing[c], sh); d = tab[v][c]; riga_variante(v, c, len(d), e, "coppia da sola")
            righe.append({"versione": v, "coppia": c, "operazioni": len(d), "rendimento_annuo": e["rendimento_annuo"], "discesa_max": e["discesa_max"], "sharpe": e["sharpe"],
                          "t_robusto": e["t_robusto"], "probabilita": e["probabilita"], "anni_in_perdita": len(e["anni_in_perdita"]), "mesi_in_guadagno": e["mesi_in_guadagno"],
                          "lordo_medio": d.lordo.mean(), "netto_medio": d.netto.mean(), "differenza_media": d.c_diff.mean(), "scarto_medio": d.c_scarto.mean(),
                          "notte_pagata": d.notte.clip(upper=0).sum() * .5, "notte_incassata": d.notte.clip(lower=0).sum() * .5, **extra[v][c], "esame": e["scritta"]})
        if v == "A":
            pd.DataFrame(sing).rename_axis("giorno").to_csv(QUI / "serie_coppie_A.csv.gz", float_format="%.7f")
        o = pd.concat([tab[v][c].assign(coppia=c) for c in TUTTE])
        out = pd.DataFrame({"entrata": M.istanti(o.te), "uscita": M.istanti(o.tu), "coppia": o.coppia.to_numpy(), "sessione": o.sessione.map({0: "L", 1: "N"}).to_numpy(),
                            "lato": o.lato.to_numpy(), "lordo": o.lordo.to_numpy(), "netto": o.netto.to_numpy(), "notte": o.notte.to_numpy()})
        out.to_csv(QUI / f"operazioni_{v}.csv.gz", index=False, float_format="%.6f", date_format="%y%m%d%H%M")
    pd.DataFrame(righe).to_csv(QUI / "per_coppia.csv", index=False, float_format="%.6f")
    (QUI / "riassunto.json").write_text(json.dumps(ris, indent=1, default=str))


if __name__ == "__main__":
    main()
