"""Prova 145: seguire il giorno nell'ultima mezz'ora con gamma bassa (REGOLE.md; scelte in AMBIGUITA.md). Seme 145.
Lancio: python3 -W ignore -m stock.ricerca.prova_145.prova   (dopo scarica.py)"""
from __future__ import annotations

import csv
import hashlib
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_001.esame import esame, misure, sharpe
from stock.ricerca.vault import controlla_serie, taglia

QUI = Path(__file__).resolve().parent
RIC = QUI.parent
RIS = QUI / "risultati"
COSTO, SEC, SEME, ESTRAZIONI = 0.0002, 0.0000206, 145, 1000
VARIANTI = {"V1": "percentile 20 (fissata)", "V2": "GEX < 0", "V3": "percentile 40", "V4": "V1 + contrario sopra percentile 80",
            "V5": "solo la scommessa, contanti il resto", "V6": "controllo: tutti i giorni"}


def _ny(f):
    d = pd.read_csv(f, index_col=0)
    d.index = pd.to_datetime(d.index, utc=True).tz_convert("America/New_York")
    return d


def giorni() -> pd.DataFrame:
    """Una riga per seduta 2016-2024: ROD, rendimento da chiusura a chiusura, ultima mezz'ora, GEX di t-1 e soglie."""
    raw, adj = _ny(QUI / "dati" / "spy_minuti_raw.csv.gz"), _ny(QUI / "dati" / "spy_minuti_all.csv.gz")
    cal = pd.read_csv(QUI / "dati" / "calendario.csv", parse_dates=["date"]).set_index("date")
    y = taglia(pd.read_csv(RIC / "dati" / "yahoo_SPY.csv", index_col=0, parse_dates=True))
    g = _ny(QUI / "dati" / "alpaca_SPY_1Day_2016-01-01_2025-01-01_all.csv.gz").Close
    g.index = g.index.tz_localize(None).normalize()
    d = pd.DataFrame(index=cal.index)
    minuti = cal.close.str[:2].astype(int) * 60 + cal.close.str[3:5].astype(int)
    base = d.index.tz_localize("America/New_York")
    t29 = base + pd.to_timedelta(minuti.values - 31, unit="m")
    t30 = base + pd.to_timedelta(minuti.values - 30, unit="m")
    d["p1529_all"] = adj.Close.reindex(t29).values
    d["p1529_raw"] = raw.Close.reindex(t29).values
    d["o1530_raw"] = raw.Open.reindex(t30).values
    d["chiusura"] = y.Close.reindex(d.index)
    d["r_cc"] = y.AdjClose.pct_change().reindex(d.index)
    prec_all = g.shift(1).reindex(d.index)
    fattore = y.AdjClose / y.Close
    prec_yahoo = y.AdjClose.shift(1) / fattore                   # chiusura di t-1 nelle unita' del giorno t
    d["rod"] = d.p1529_all / prec_all - 1
    senza = prec_all.isna()
    d.loc[senza, "rod"] = d.p1529_raw[senza] / prec_yahoo.reindex(d.index)[senza] - 1
    d["rod_yahoo"] = d.p1529_raw / prec_yahoo.reindex(d.index) - 1
    d["r2"] = d.chiusura / d.o1530_raw - 1
    d["r1"] = (1 + d.r_cc) / (1 + d.r2) - 1
    d["mancante"] = d.p1529_all.isna() | d.o1530_raw.isna()

    gex = pd.read_csv(RIC / "prova_116" / "dati" / "DIX_raw.csv", parse_dates=["date"]).set_index("date").gex
    gex = taglia(gex.sort_index())
    tab = pd.DataFrame({"gex": gex})
    for q in (20, 40, 80):
        tab[f"q{q}"] = gex.rolling(252, min_periods=252).quantile(q / 100)
    precedente = pd.Series(y.index, index=y.index).shift(1).reindex(d.index)     # seduta di borsa t-1
    for c in tab.columns:
        d[c + "_prec"] = tab[c].reindex(precedente.values).values
    d["data_gex"] = precedente.where(precedente.isin(tab.index))
    return d


def quote(d: pd.DataFrame) -> dict[str, pd.Series]:
    """Quota alle 15:30 di ogni variante (V1-V4, V6: 1 = niente da fare; V5: 0 = in contanti)."""
    segno = np.sign(d.rod).fillna(0.0)
    ok = ~d.mancante
    bassa = {"V1": d.gex_prec < d.q20_prec, "V2": d.gex_prec < 0, "V3": d.gex_prec < d.q40_prec, "V6": pd.Series(True, index=d.index)}
    q = {v: 1 + segno.where(m & ok, 0.0) for v, m in bassa.items()}
    alta = (d.gex_prec > d.q80_prec) & ok
    q["V4"] = q["V1"] - segno.where(alta, 0.0)
    q["V5"] = segno.where(bassa["V1"] & ok, 0.0)
    return {v: q[v] for v in VARIANTI}


def rendimenti(d: pd.DataFrame, q: pd.Series, contanti: pd.Series, solo_scommessa: bool) -> pd.Series:
    r2 = d.r2.fillna(0.0)
    if solo_scommessa:       # contanti + q volte la mezz'ora; una vendita per operazione
        vendita = np.where(q > 0, q * (1 + r2), -q)
        return contanti + q * r2 - COSTO * q.abs() - SEC * vendita
    r1 = d.r1.where(~d.mancante, d.r_cc)
    r2 = r2.where(~d.mancante, 0.0)
    vendita = np.maximum(1 - q, 0) + np.maximum(q - 1, 0) * (1 + r2)
    costo = np.where(q != 1, COSTO * (q - 1).abs() + SEC * vendita, 0.0)
    return (1 + r1) * (1 + q * r2 - costo) - 1


def annuo(x):
    return float((1 + x).prod() ** (252 / len(x)) - 1)


def discesa(x):
    e = (1 + x).cumprod()
    return float((e / np.maximum(e.cummax(), 1.0) - 1).min())


def riga(x, spy, c):
    """Misure su una finestra: conto, SPY, esame."""
    e = esame(x, confronto=spy, contanti=c)
    iv = e["in_vigore"]
    cov = np.cov(x - c, spy - c)
    return {"giorni": len(x), "annuo_conto": annuo(x), "discesa": discesa(x), "sharpe_oltre": sharpe(x - c), "t_robusto": iv["t_robusto"],
            "rapporto_t": iv["rapporto"], "t_con_tetto": iv["t_semplice"] * min(1.0, iv["rapporto"]) ** 0.5,
            "prob_non_fortuna": iv["probabilita"], "prob_batte_spy": e["confronto_spy"]["probabilita_di_battere_lo_spy"],
            "anni_non_positivi": e["esame"]["anni_non_positivi"], "passa_esame": e["esame"]["passa_esame_e_confronto"],
            "motivi": e["esame"]["motivi"], "beta": float(cov[0, 1] / cov[1, 1]),
            "spy_annuo": annuo(spy), "spy_discesa": discesa(spy), "spy_sharpe_oltre": sharpe(spy - c),
            "criterio_proprietario": bool(annuo(x) > annuo(spy) and discesa(x) >= discesa(spy))}


def caso(d, q, c, v, spy):
    """1000 estrazioni di giorni a caso, stesso numero per lato (basso e alto), stessa regola sul segno di ROD."""
    rng = np.random.default_rng(SEME)
    segno = np.sign(d.rod).fillna(0.0)
    basso = {"V1": d.gex_prec < d.q20_prec, "V2": d.gex_prec < 0, "V3": d.gex_prec < d.q40_prec,
             "V4": d.gex_prec < d.q20_prec, "V5": d.gex_prec < d.q20_prec}[v] & ~d.mancante
    nb = int(basso.sum())
    na = int(((d.gex_prec > d.q80_prec) & ~d.mancante).sum()) if v == "V4" else 0
    disponibili = np.flatnonzero((~d.mancante).to_numpy())
    vero = rendimenti(d, q, c, v == "V5")
    ris = []
    for _ in range(ESTRAZIONI):
        scelti = rng.choice(disponibili, nb + na, replace=False)
        verso = np.zeros(len(d))
        verso[scelti[:nb]] = 1
        verso[scelti[nb:]] = -1
        qq = segno * verso + (0 if v == "V5" else 1)
        x = rendimenti(d, qq, c, v == "V5")
        ris.append((annuo(x), sharpe(x - c)))
    a = np.array(ris)
    return {"estrazioni": ESTRAZIONI, "annuo_mediano": float(np.median(a[:, 0])), "annuo_95": float(np.quantile(a[:, 0], 0.95)),
            "quota_con_annuo_piu_alto": float((a[:, 0] >= annuo(vero)).mean()),
            "quota_con_sharpe_piu_alto": float((a[:, 1] >= sharpe(vero - c)).mean())}


def correlazioni(x: pd.DataFrame) -> dict:
    fonti = {"13": ("prova_013/risultati/serie_1.csv", "netto"),
             "20": ("prova_020/risultati/serie_nette.csv.gz", "CAL|calendario=vigilia di festa|entrata=-5|uscita=5|strumento=SPY|segno=lungo"),
             "50": ("prova_050/risultati/serie_nette.csv.gz", "B3_VIX9D_sopra_VIX_fuori"),
             "56": ("prova_056/risultati/rendimenti_giornalieri.csv", "4"),
             "88": ("prova_088/risultati/rendimenti_giornalieri.csv", "V3_sul_conto"),
             "96": ("prova_096/risultati/rendimenti_giornalieri.csv", "V4"),
             "116": ("prova_116/risultati/rendimenti_giornalieri.csv", "V5")}
    fuori = {}
    for p, (f, col) in fonti.items():
        try:
            s = pd.read_csv(RIC / f, index_col=0, parse_dates=True)
            nomi = [k for k in s.columns if k == col or k.replace(" ", "") == col.replace(" ", "")]
            s = taglia(s[nomi[0]]).astype(float)
            s.index = pd.DatetimeIndex(s.index).tz_localize(None).normalize()
            j = x.join(s.rename("altra"), how="inner").dropna()
            fuori[p] = {v: float(j[v].corr(j.altra)) for v in VARIANTI} | {
                "giorni": len(j), **{v + "_oltre_spy": float((j[v] - j.SPY).corr(j.altra - j.SPY)) for v in ("V1",)}}
        except Exception as e:
            fuori[p] = {"errore": f"{type(e).__name__}: {e}"[:120]}
    return fuori


def registra(v, q, m, impronta_dati, n_operazioni):
    par = {"variante": v, "costo": COSTO, "sec": SEC, "dati": impronta_dati}
    imp = hashlib.md5(json.dumps(par, sort_keys=True).encode()).hexdigest()[:10]
    f = QUI / "varianti.csv"
    nota = (f"impronta {imp}; seme {SEME}; scala 1 minuto/giorno; commit {COMMIT}; 2016-2024; annuo {m['annuo_conto']:.4f} contro SPY "
            f"{m['spy_annuo']:.4f}; discesa {m['discesa']:.4f} contro {m['spy_discesa']:.4f}; Sharpe oltre contanti {m['sharpe_oltre']:.3f}; "
            f"t robusto {m['t_robusto']:.2f}; prob batte SPY {m['prob_batte_spy']:.3f}; giorni con operazione {n_operazioni}; "
            f"passa esame {m['passa_esame']}; criterio proprietario {m['criterio_proprietario']}; limite: gamma 2016-2020 non dimostrata")
    if f"impronta {imp};" in f.read_text():
        return
    esito = "PASSA" if m["passa_esame"] and m["criterio_proprietario"] else "NON PASSA"
    with f.open("a", newline="") as h:
        csv.writer(h).writerow([v, VARIANTI[v], f"{esito} (eseguita {datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC)", m["giorni"], nota])


COMMIT = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=QUI, capture_output=True, text=True).stdout.strip()


def main():
    RIS.mkdir(exist_ok=True)
    d = giorni()
    c = contanti_giornalieri(d.index)
    spy = d.r_cc.rename("SPY")
    qq = quote(d)
    x = pd.DataFrame({v: rendimenti(d, q, c, v == "V5") for v, q in qq.items()})
    x["SPY"], x["contanti"] = spy, c
    controlla_serie(x, prova=145)
    uscita = x.join(pd.DataFrame(qq).add_prefix("quota_")).join(d[["rod", "rod_yahoo", "r2", "gex_prec", "q20_prec"]])
    uscita.index.name = "data"
    uscita.to_csv(RIS / "rendimenti_giornalieri.csv", float_format="%.10g")
    impronta = hashlib.md5(x.round(10).to_csv().encode()).hexdigest()[:8]
    out = {"controlli": {"giorni": len(d), "mancanti": int(d.mancante.sum()), "gex_t1_mancante": int(d.gex_prec.isna().sum()),
                         "rod_zero": int((d.rod == 0).sum()),
                         "segno_rod_diverso_con_yahoo": int((np.sign(d.rod) != np.sign(d.rod_yahoo)).sum()),
                         "segno_diverso_nei_giorni_V1": int(((np.sign(d.rod) != np.sign(d.rod_yahoo)) & (qq["V1"] != 1)).sum())},
           "varianti": {}, "anni": {}, "fette_V1": {}}
    for v, q in qq.items():
        m = riga(x[v], spy, c)
        attivi = q != (0 if v == "V5" else 1)
        verso = q - (0 if v == "V5" else 1)
        lordo = verso * d.r2 * (1 if v == "V5" else (1 + d.r1))
        netto = x[v] - (c if v == "V5" else spy)
        m.update(operazioni=int(attivi.sum()), lordo_pb=float(lordo[attivi].mean() * 1e4), netto_pb=float(netto[attivi].mean() * 1e4),
                 costo_medio_pb=float((lordo - netto)[attivi].mean() * 1e4), costo_annuo=float((lordo - netto).sum() / len(d) * 252),
                 t_giorni_attivi=float(netto[attivi].mean() / netto[attivi].std() * np.sqrt(attivi.sum())),
                 vinte=float((netto[attivi] > 0).mean()))
        crollo = spy < -0.02
        m["giorni_spy_sotto_2"] = {"n": int(crollo.sum()), "media_variante": float(x[v][crollo].mean()), "media_spy": float(spy[crollo].mean())}
        if v != "V6":
            m["caso"] = caso(d, q, c, v, spy)
        out["varianti"][v] = m
        registra(v, q, m, impronta, m["operazioni"])
    for a, s in x.groupby(x.index.year):
        out["anni"][int(a)] = {k: float((1 + s[k]).prod() - 1) for k in [*VARIANTI, "SPY", "contanti"]} | {
            "giorni_V1": int((qq["V1"][s.index] != 1).sum()),
            "oltre_contanti_composto": {v: float((1 + s[v] - s.contanti).prod() - 1) for v in VARIANTI}}
    for nome, a, b in (("2016-2020", "2016", "2020"), ("2021-2024", "2021", "2024")):
        s = x.loc[a:b]
        m = riga(s.V1, s.SPY, s.contanti)
        att = qq["V1"].loc[a:b] != 1
        m.update(operazioni=int(att.sum()), netto_pb=float((s.V1 - s.SPY)[att].mean() * 1e4),
                 lordo_pb=float(((qq["V1"] - 1) * d.r2 * (1 + d.r1)).loc[a:b][att].mean() * 1e4))
        out["fette_V1"][nome] = m
    out["correlazioni"] = correlazioni(x)
    out["spy"] = {"annuo": annuo(spy), "discesa": discesa(spy), "sharpe_oltre": sharpe(spy - c), "misure": misure(spy)}
    (RIS / "risultati.json").write_text(json.dumps(out, indent=1, default=float))
    print(out["controlli"])
    for v, m in out["varianti"].items():
        print(f"{v} n={m['operazioni']} annuo {m['annuo_conto']:.2%} dd {m['discesa']:.1%} sh {m['sharpe_oltre']:.2f} t {m['t_robusto']:.2f} "
              f"pSPY {m['prob_batte_spy']:.2f} neg {m['anni_non_positivi']} netto {m['netto_pb']:.1f}pb esame {m['passa_esame']} "
              f"crit {m['criterio_proprietario']}")
    print(f"SPY annuo {out['spy']['annuo']:.2%} dd {out['spy']['discesa']:.1%} sh {out['spy']['sharpe_oltre']:.2f}")
    for k, m in out["fette_V1"].items():
        print(f"V1 {k}: annuo {m['annuo_conto']:.2%} / SPY {m['spy_annuo']:.2%}; dd {m['discesa']:.1%}/{m['spy_discesa']:.1%}; "
              f"sh {m['sharpe_oltre']:.2f}/{m['spy_sharpe_oltre']:.2f}; netto {m['netto_pb']:.1f}pb n={m['operazioni']}")


if __name__ == "__main__":
    main()
