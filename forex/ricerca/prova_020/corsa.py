"""Prova 020: tutte le coppie, le tre versioni, i conti accanto; scrive serie, operazioni e tabelle. Uso: python3 -m forex.ricerca.prova_020.corsa"""
from __future__ import annotations
import datetime as dt, json, subprocess
from multiprocessing import Pool
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import dati, esame as es
from forex.ricerca.coppie import TUTTE, LEGATE, G10, EMERGENTI
from forex.ricerca.prova_020 import motore as m

QUI = Path(__file__).parent
TMP = QUI.parent / "dati" / "p020" / "tmp"
GRUPPI = {"45": [c for c in TUTTE if c not in LEGATE], "32": [c for c in TUTTE if {c[:3], c[3:]} <= G10], "emergenti": EMERGENTI}
CAL = dati.calendario()


def una(c: str):
    p = m.Coppia(c); ops = {v: [] for v in ("A", "B", "C", "A2")}; conti = []; percorsi = {}
    for r in m.segnali(p):
        info = dict(coppia=c, dom=r["dom"], manca=r["manca"], forza=r.get("forza", np.nan), c3=r.get("c3"), ie=r.get("ie") is not None)
        conti.append(info)
        if r["manca"] or not r["c3"] or r["ie"] is None or r["forza"] <= 0.5: continue
        for v, (soglia, ch) in m.VERSIONI.items():
            if r["forza"] > soglia: ops[v].append(m.operazione(p, r, ch))
        ops["A2"].append(m.operazione(p, r, "venerdi", molt=2.0))
        percorsi[r["dom"]] = m.percorso(p, ops["A"][-1])
    n = len(dati.giorni(c)); anni = sorted(set(p.utc.year))
    return c, ops, conti, percorsi, dict(coppia=c, minuti=len(p.utc), giorni=n, anni=len(anni), ultimo=str(p.utc[-1]))


def scelte(ops: list, coppie: list, quota: float, tetti: bool) -> list:
    ops = [t for t in ops if t["coppia"] in coppie]
    if not tetti: return ops
    out = []
    for dom in sorted({t["dom"] for t in ops}):
        somma, netto = 0.0, {}
        for t in sorted((t for t in ops if t["dom"] == dom), key=lambda t: (-t["forza"], t["coppia"])):
            a, b, q = t["coppia"][:3], t["coppia"][3:], quota * t["lato"]
            na, nb = netto.get(a, 0) + q, netto.get(b, 0) - q
            if somma + quota > 4 + 1e-9 or abs(na) > 2 + 1e-9 or abs(nb) > 2 + 1e-9: continue
            somma += quota; netto[a], netto[b] = na, nb; out.append(t)
    return out


def serie(ops: list, quota: float, campo: str = "valori") -> pd.Series:
    x = pd.Series(0.0, index=CAL)
    for t in ops:
        prima = 0.0
        for g, v in zip(t["giorni"], t[campo]):
            x[g] += quota * (v - prima); prima = v
    return x


def leva(ops, quota):
    return max((quota * n for n in pd.Series([t["dom"] for t in ops]).value_counts()), default=0.0)


def riassunto(x: pd.Series, ops: list, quota: float) -> dict:
    sett = pd.Series([quota * t["netto"] for t in ops], index=[t["dom"] for t in ops], dtype=float).groupby(level=0).sum()
    tot = float(sett.sum())
    f = lambda k: float(np.mean([t[k] for t in ops])) if ops else 0.0
    return dict(operazioni=len(ops), netto_somma=tot, fine_settimana=len(sett), leva_max=leva(ops, quota),
                lordo_medio=f("lordo"), netto_medio=f("netto"), differenza_media=f("differenza"), scarto_medio=f("scarto"),
                interessi_pagati_medi=f("int_pagati"), interessi_incassati_medi=f("int_incassati"),
                interessi_pagati_conto=float(sum(quota * t["int_pagati"] for t in ops)), interessi_incassati_conto=float(sum(quota * t["int_incassati"] for t in ops)),
                differenza_conto=float(sum(quota * t["differenza"] for t in ops)),
                dieci_migliori=float(sett.nlargest(10).sum()), senza_dieci_migliori=tot - float(sett.nlargest(10).sum()),
                modi={k: int(sum(t["modo"] == k for t in ops)) for k in ("obiettivo", "protezione", "tempo")})


def main():
    TMP.mkdir(parents=True, exist_ok=True)
    with Pool(2) as pool: tutto = pool.map(una, TUTTE, chunksize=1)
    ops = {v: [t for r in tutto for t in r[1][v]] for v in ("A", "B", "C", "A2")}
    conti = pd.DataFrame([x for r in tutto for x in r[2]]); conti.to_csv(TMP / "segnali.csv", index=False)
    pd.DataFrame([r[4] for r in tutto]).to_csv(TMP / "dati_letti.csv", index=False)
    commit = subprocess.run(["git", "log", "-1", "--format=%h"], capture_output=True, text=True).stdout.strip()
    ora = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M")
    righe, ris = [], {}

    def registra(versione, lettura, e, r):
        righe.append(dict(ora=ora, commit=commit, versione=versione, lettura=lettura, operazioni=r["operazioni"], rendimento_annuo=e["rendimento_annuo"],
                          discesa_max=e["discesa_max"], sharpe=e["sharpe"], t_robusto=e["t_robusto"], probabilita=e["probabilita"],
                          versioni_contate=e["versioni"], mesi_in_guadagno=e["mesi_in_guadagno"], esito=e["scritta"]))

    # gruppi
    for nome, coppie in GRUPPI.items():
        sc = {v: scelte(ops[v], coppie, 0.5, True) for v in ops}
        sx = {v: serie(sc[v], 0.5) for v in sc}; sh = [es.sharpe(sx[v]) for v in m.VERSIONI]
        for v in ("A", "B", "C", "A2"):
            e = es.esame(sx[v], sh); r = riassunto(sx[v], sc[v], 0.5)
            ris[f"{nome}_{v}"] = {**e, **r, "esclusi_dai_tetti": len([t for t in ops[v] if t["coppia"] in coppie]) - len(sc[v])}
            registra(v if v != "A2" else "A con differenza doppia", f"gruppo {nome}", e, r)
            lira = serie(sc[v], 0.5, "valori_lira")
            if v != "A2":
                el = es.esame(lira, [es.sharpe(serie(sc[k], 0.5, "valori_lira")) for k in m.VERSIONI])
                ris[f"{nome}_{v}"]["lira"] = {k: el[k] for k in ("scritta", "sharpe", "t_robusto", "probabilita", "rendimento_annuo")}
                registra(v + " con lira +20 punti", f"gruppo {nome}", el, r)
            if nome == "45" and v != "A2":
                sx[v].rename("netto").rename_axis("giorno").to_csv(QUI / f"serie_{v}.csv")
                pd.DataFrame([{k: t[k] for k in ("coppia", "entrata", "uscita", "lato", "modo", "notti", "netto", "lordo", "differenza", "scarto", "int_pagati", "int_incassati")}
                              for t in sorted(sc[v], key=lambda t: (t["entrata"], t["coppia"]))]).to_csv(QUI / f"operazioni_{v}.csv.gz", index=False, float_format="%.7f")
        if nome == "45":
            voci = {}
            for v in m.VERSIONI:
                pc, pv = {}, {}
                for t in sc[v]:
                    pc[t["coppia"]] = pc.get(t["coppia"], 0) + 0.5 * t["netto"]
                    for val in (t["coppia"][:3], t["coppia"][3:]): pv[val] = pv.get(val, 0) + 0.5 * t["netto"]
                voci[v] = {"coppie": pc, "valute": pv}
            ris["per_coppia_e_valuta_gruppo"] = voci
            ris["giorni_da_ricordare"] = {g: float(sx["A"].get(pd.Timestamp(g), 0.0)) for g in ("2016-10-07", "2019-01-03", "2024-08-05")}
            # perdita peggiore dentro il giorno, minuto per minuto, rispetto al valore delle 17:00 precedenti
            peggio, quando = 0.0, None
            perc = {(r[0], d): s for r in tutto for d, s in r[3].items()}
            for dom in sorted({t["dom"] for t in sc["A"]}):
                tab = pd.concat([perc[(t["coppia"], dom)] for t in sc["A"] if t["dom"] == dom], axis=1).sort_index().ffill().fillna(0).sum(axis=1) * 0.5
                giorno = (tab.index + 7 * m.H).normalize(); base = 0.0
                for g, s in tab.groupby(giorno):
                    d = float(s.min() - base)
                    if d < peggio: peggio, quando = d, str(g.date())
                    base = float(s.iloc[-1])
            ris["perdita_peggiore_nel_giorno"] = [peggio, quando]
            # esclusi i giorni di dato mancante
            fs = sx["A"]; ris["netto_per_anno_somma"] = {int(a): float(v) for a, v in fs.groupby(fs.index.year).sum().items()}
    # coppie da sole
    alone = {}
    for c in TUTTE:
        for v in ("A", "B", "C"):
            s = scelte(ops[v], [c], 1.0, False); alone[(c, v)] = (serie(s, 1.0), s)
    sh48 = [es.sharpe(x) for x, _ in alone.values()]
    per = []
    for c in TUTTE:
        x, s = alone[(c, "A")]; e = es.esame(x, sh48); r = riassunto(x, s, 1.0)
        xl = serie(s, 1.0, "valori_lira")
        per.append(dict(coppia=c, operazioni=len(s), netto_somma=r["netto_somma"], rendimento_annuo=e["rendimento_annuo"], discesa_max=e["discesa_max"],
                        sharpe=e["sharpe"], t_robusto=e["t_robusto"], probabilita=e["probabilita"], anni_in_perdita=len(e["anni_in_perdita"]),
                        mesi_in_guadagno=e["mesi_in_guadagno"], lordo_medio=r["lordo_medio"], netto_medio=r["netto_medio"],
                        differenza_media=r["differenza_media"], interessi_pagati=r["interessi_pagati_conto"], interessi_incassati=r["interessi_incassati_conto"],
                        netto_somma_lira=float(xl.sum()), esito=e["scritta"]))
        for v in ("A", "B", "C"):
            x2, s2 = alone[(c, v)]; registra(v, f"coppia {c}", es.esame(x2, sh48), {"operazioni": len(s2)})
    pd.DataFrame(per).sort_values("netto_somma", ascending=False).to_csv(QUI / "per_coppia.csv", index=False, float_format="%.6f")
    pd.DataFrame({c: alone[(c, "A")][0] for c in TUTTE}).rename_axis("giorno").to_csv(QUI / "serie_coppie_A.csv.gz", float_format="%.8f")
    reg = QUI / "varianti.csv"
    pd.DataFrame(righe).to_csv(reg, mode="a", header=not reg.exists(), index=False, float_format="%.6f")
    (TMP / "risultati.json").write_text(json.dumps(ris, indent=1, default=str))
    print("fatto", len(righe), "righe di registro;", {v: len(ops[v]) for v in ops})


if __name__ == "__main__":
    main()
