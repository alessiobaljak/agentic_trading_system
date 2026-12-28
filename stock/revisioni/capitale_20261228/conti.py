"""Proposta sul capitale del 28/12/2026: solo serie gia' salvate, nessuno scarico, nessun periodo nuovo.
Uso (dalla radice): PYTHONDONTWRITEBYTECODE=1 python3 -W ignore -m stock.revisioni.capitale_20261228.conti"""
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.prova_118 import prova as P, demo_cinque_leva2 as D
from stock.ricerca.prova_205 import misura as M205

QUI = Path(__file__).parent; R = P.R
PER = ("2016-2024", "2025-2026"); DEB = 0.0675 / 360


def leggi(f, col):
    s = pd.read_csv(R / f, index_col=0, parse_dates=True)[col].astype(float)
    s.index = pd.DatetimeIndex(s.index).tz_localize(None).normalize(); return s


def dati(per):
    """come nel_demo.py, piu' la 34."""
    if per == PER[0]:
        P.INIZIO_BASE = pd.Timestamp("2016-01-04"); S, c0, c, spy, co, lu, lo, ca, ins = P.carica()
        s34 = leggi("prova_034/risultati/serie_nette.csv.gz", "B premio|R=10|positivo|lungo_o_fuori")
    else:
        S, c0, c, spy, co, lu, lo, ca, ins = D.dati_2025_2026()
        s34 = leggi("prova_034/risultati/chiuso_2025_2026_giornaliero.csv", "netto")
    lu = dict(lu); lu[88] = lo[88].copy()
    idx = spy.dropna().index.intersection(c0); idx = idx[idx >= (pd.Timestamp("2016-01-04") if per == PER[0] else pd.Timestamp("2025-01-02"))]
    r = s34.reindex(c0).fillna(0.0); q = (r != 0).astype(float); z = q * 0
    co[34], lu[34], lo[34], ca[34], ins[34] = r, q, q, z, z
    return idx, c, spy, co, lu, lo, ca, ins


def gg(idx):
    return np.r_[1, np.diff(idx.values).astype("timedelta64[D]").astype(int)].astype(float)


def fondo(per, idx, n, co):
    """Parte n con SSO: la parte a leva 2 come sul conto finto, piu' la differenza (fondo - debito) della misura 205/121 sugli stessi giorni
    (la 205 toglie i giorni di sola entrata da tutti e due i lati: da sola non e' confrontabile con il conto finto). La 88 (IEF) resta a debito."""
    idx0, c, spy, co_, lu, lo, ca, ins = QUI_DATI[per]
    D.NOMI = [n]
    base = D.come_il_demo(co_, lu, lo, ca, ins, 2.0, idx0)
    if n == 88:
        return base
    if per == PER[0]:
        x = pd.read_csv(R / "prova_121/risultati/serie_giornaliere.csv.gz", parse_dates=["Date"]).set_index("Date")
        diff = x[f"{n}_V5"] - x[f"{n}_leva2"]
    else:
        sso = M205.chiusure(R / "prova_121/dati_chiuso/yahoo_SSO_2026-12-11.csv"); sp = M205.chiusure(R / "dati/chiuso_yahoo_SPY.csv")
        deb, fon, _ = M205.due(co_[n].reindex(idx0).fillna(0.0), sp, sso); diff = fon - deb
    return base + diff.reindex(idx0).fillna(0.0)


def gruppo(per, nomi, modo):
    """modo: 1 (leva 1), 'deb' (leva 2, debito del gruppo), 'sso'. Parti fisse, mai ribilanciate."""
    idx, c, spy, co, lu, lo, ca, ins = QUI_DATI[per]
    if modo == "sso":
        curva = sum((1 + fondo(per, idx, n, co)).cumprod() for n in nomi)
        t = np.r_[len(nomi), curva.to_numpy()]; return pd.Series(t[1:] / t[:-1] - 1, index=idx)
    D.NOMI = list(nomi)
    return D.come_il_demo(co, lu, lo, ca, ins, 1.0 if modo == 1 else 2.0, idx)


def da_serie(per, f, col, somma_contanti=False):
    idx, c = QUI_DATI[per][0], QUI_DATI[per][1]
    s = leggi(f, col).reindex(idx)
    if somma_contanti:
        s = s + c.reindex(idx)
    return s.dropna()


def paper():
    a, b = PER; out = {}
    out["35"] = {a: da_serie(a, "prova_035/risultati/serie_nette.csv.gz", "A IBS|QQQ|soglia=0.1|uscita=t+2"), b: da_serie(b, "prova_035/risultati/chiuso_2025_2026_giornaliero.csv", "netto")}
    for v in ("V1", "V5"):
        out[f"60 {v}"] = {a: da_serie(a, "prova_060/risultati/rendimenti_giornalieri.csv", v), b: da_serie(b, f"prova_060/risultati/chiuso_{v}.csv", "netto")}
    for v, col in (("V1", "V1_252_lunghe_e_corte_r4_insieme"), ("V2", "V2_126_lunghe_e_corte_r4_insieme")):
        out[f"61 {v}"] = {a: da_serie(a, "prova_061/risultati/rendimenti_giornalieri.csv", col), b: da_serie(b, f"prova_061/risultati/chiuso_{v}.csv", "insieme")}
    out["153"] = {a: da_serie(a, "prova_153/risultati/rendimenti_giornalieri.csv", "V1_sul_conto"), b: da_serie(b, "prova_153/risultati/chiuso_2025_2026_V1.csv", "x")}
    out["13"] = {a: da_serie(a, "prova_013/risultati/serie_1.csv", "netto", True), b: da_serie(b, "prova_013/risultati/chiuso_2025_2026_serie.csv", "serie", True)}
    # 116: margine al 6,75% invece del 3% che la serie ha dentro
    d = {}
    for per, f, col in ((a, "prova_116/risultati/rendimenti_giornalieri.csv", "V5"), (b, "prova_116/risultati/chiuso_2025_2026_serie_completa.csv", "conto")):
        s = da_serie(per, f, col)
        q = (leggi("prova_116/risultati/posizioni.csv", "V5_quota") if per == a else leggi(f, "quota")).reindex(s.index).fillna(0)
        d[per] = s - (q - 1).clip(lower=0) * (DEB * gg(s.index) - 0.03 / 252)
    out["116"] = d
    t = pd.read_csv(R / "prova_197/risultati/serie.csv.gz"); t.columns = ["p", "k", "g", "r"]; t["g"] = pd.to_datetime(t.g)
    for nome, k in (("176 con spese vere", "176 (25)"), ("197 (10 per lato)", "V0"), ("197 netta", "V1")):
        out[nome] = {per: t[(t.p == p) & (t.k == k)].set_index("g").r for per, p in ((a, "sviluppo"), (b, "chiuso"))}
    return out


def misura(per, x):
    idx, c, spy = QUI_DATI[per][:3]
    x = x.dropna(); v = P.valuta(x, c, spy); s = P.conto_misure(spy.reindex(x.index))
    y = v["per_anno_conto"]
    return dict(annuo=v["annuo_conto"] * 100, discesa=v["discesa_max"] * 100, spy=s["annuo_conto"] * 100, spy_d=s["discesa_max"] * 100,
                sharpe=v["sharpe"], p=v["prob_spy"], neg=" ".join(str(k) for k, r in y.items() if r <= 0),
                ok=v["annuo_conto"] > s["annuo_conto"] and v["discesa_max"] >= s["discesa_max"], dal=x.index[0].date(), al=x.index[-1].date())


QUI_DATI = {p: dati(p) for p in PER}


def main():
    righe = []
    def agg(nome, leva, per, x):
        righe.append({"riga": nome, "leva": leva, "periodo": per, **misura(per, x)})
    G = {"20": [20], "50": [50], "88": [88], "96": [96], "34": [34], "conto finto oggi 20+50+88+96": [20, 50, 88, 96],
         "20+50+96": [20, 50, 96], "20+50+88+96+34": [20, 50, 88, 96, 34], "controllo senza 20: 50+88+96": [50, 88, 96]}
    for nome, g in G.items():
        for modo, et in ((1, "1"), ("deb", "2 debito"), ("sso", "2 SSO")):
            for per in PER:
                agg(nome, et, per, gruppo(per, g, modo))
    for nome, d in paper().items():
        for per in PER:
            agg(nome, "tavolino", per, d[per])
    # la 88 sopra le altre, senza parte sua (quanto una parte: un terzo), debito 6,75% nei giorni dentro
    for per in PER:
        idx, c, spy, co, lu, lo, ca, ins = QUI_DATI[per]
        extra = lo[88].reindex(idx).fillna(0) * (co[88].reindex(idx).fillna(0) - DEB * gg(idx))
        for w, et in ((1 / 3, "un terzo"), (1.0, "tutto il conto")):
            agg(f"20+50+96 con la 88 sopra ({et})", "1", per, gruppo(per, [20, 50, 96], 1) + w * extra)
    for per in PER:      # aggiunto dopo la prima tabella: la parte della 88 sostituita da contanti fermi (stesso freno, senza IEF)
        idx, c = QUI_DATI[per][:2]
        for leva, et in ((2.0, "2 debito"),):
            D.NOMI = [20, 50, 96]; co, lu, lo, ca, ins = QUI_DATI[per][3:8]
            tre = (1 + D.come_il_demo(co, lu, lo, ca, ins, leva, idx)).cumprod() * 3
            t = np.r_[4, (tre + (1 + c.reindex(idx)).cumprod()).to_numpy()]
            agg("20+50+96 + un quarto in contanti", et, per, pd.Series(t[1:] / t[:-1] - 1, index=idx))
    for per in PER:
        idx, lo = QUI_DATI[per][0], QUI_DATI[per][5]
        d = sum(lo[n].reindex(idx).fillna(0).gt(0).astype(int) for n in (20, 50, 96)); w = lo[88].reindex(idx).fillna(0).gt(0)
        print(per, "nei giorni della 88 le altre tre tutte dentro:", round(float(d[w].eq(3).mean()), 2), "| in media dentro su 3:", round(float(d[w].mean()), 2))
    T = pd.DataFrame(righe); T.to_csv(QUI / "tabella.csv", index=False)
    pd.set_option("display.width", 250)
    for (n, l), g in T.groupby(["riga", "leva"], sort=False):
        print(f"{n} | {l} | " + " | ".join(f"{r.annuo:.1f}/{r.discesa:.1f} spy {r.spy:.1f}/{r.spy_d:.1f} S{r.sharpe:.2f} p{r.p:.2f} {'SI' if r.ok else 'no'} neg[{r.neg}]" for r in g.itertuples()))
    # somiglianza e tempo dentro
    for per in PER:
        idx, c, spy, co, lu, lo = QUI_DATI[per][:6]
        S = pd.DataFrame({n: gruppo(per, [n], 1) for n in (20, 50, 88, 96, 34)}); S["SPY"] = spy.reindex(idx)
        p = paper()
        for n in ("116", "153", "197 (10 per lato)"):
            S[n] = p[n][per].reindex(idx)
        C = S.corr(); C.to_csv(QUI / f"correlazioni_{per}.csv"); print(per); print(C.round(2).to_string())
        print("tempo dentro:", {n: round(float(lo[n].reindex(idx).fillna(0).gt(0).mean()), 2) for n in (20, 50, 88, 96, 34)})
        # notte accanto al conto finto
        base = gruppo(per, [20, 50, 88, 96], "deb"); n197 = p["197 (10 per lato)"][per]; i = base.index.intersection(n197.index)
        for w in (0.25,):
            cur = (1 - w) * (1 + base.loc[i]).cumprod() + w * (1 + n197.loc[i]).cumprod()
            t = np.r_[1, cur.to_numpy()]; m = misura(per, pd.Series(t[1:] / t[:-1] - 1, index=i))
            print("tre quarti conto finto leva 2 + un quarto 197:", {k: (round(v, 2) if isinstance(v, float) else v) for k, v in m.items()})
            m = misura(per, base.loc[i]); print("  conto finto leva 2 stessi giorni:", round(m["annuo"], 1), round(m["discesa"], 1))


if __name__ == "__main__":
    main()
