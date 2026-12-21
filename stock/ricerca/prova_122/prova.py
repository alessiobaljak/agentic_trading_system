"""Prova 122: la notte fra azioni con ordini normali (15:58 e 09:31) al posto delle aste. Regole: REGOLE.md (+ Chiarimenti del 21/12), scelte in fondo a RISULTATI.md.
Importa (senza modificare) il codice delle prove 6 e 13. Dalla radice:  python3 -m stock.ricerca.prova_122.prova [a|b|c|tutto]
  a = parte A (misura dei costi e dei prezzi al minuto, SENZA nessun rendimento di strategia) -> risultati/costi_minuto.csv
  b = parte B (le sei varianti) ; c = sezione «eseguibile su Alpaca»"""
import datetime
import json
import math
import sys
import traceback
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca.vault import controlla_serie
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_001.esame import esame, misure, per_anno, sharpe
from stock.ricerca.prova_006 import prova as p6
from stock.ricerca.prova_013 import prova as p13

QUI = Path(__file__).parent
RIS = QUI / "risultati"; RIS.mkdir(exist_ok=True)
DATI = QUI / "dati"
SEME = 122
PESO, SEC, PRESTITO = p6.PESO, p6.SEC, p6.PRESTITO
SP = {"top100": 0.0004, "altre": 0.0007}             # S_p per lato (0,02% + 0,02% ; 0,05% + 0,02%)
DEBITO = 0.0675 / 360
CONTO, LORDO = 40000.0, 80000.0


# ------------------------------------------------------------------ dati al minuto
def _leggi(tipo):
    pezzi = []
    for f in sorted(DATI.glob(f"p122_{tipo}_*.csv.gz")):
        d = pd.read_csv(f, dtype={"simbolo": str}, keep_default_na=False, na_values={"PrezzoMedio": [""]})
        if d.empty:
            continue
        d["giorno"] = pd.Timestamp(f.name.split("_")[2][:10]); pezzi.append(d)
    return pd.concat(pezzi, ignore_index=True)


def _aggrega(d, h1, h2):
    d = d.copy()
    d["ora"] = pd.to_datetime(d["ora"], utc=True).dt.tz_convert(p13.dc.NEW_YORK); d["hm"] = d["ora"].dt.strftime("%H:%M")
    d = d[(d["Volume"] > 0) & (d["Close"] > 0) & (d["High"] >= d["Low"])].sort_values(["giorno", "simbolo", "hm"])
    a = d[d["hm"] == h2].set_index(["giorno", "simbolo"])               # M1: la barra h2 (15:58 -> chiusura; 09:31 -> apertura)
    m1 = pd.DataFrame({"p1": a["Close"] if h2 == "15:58" else a["Open"], "s1": (a["High"] - a["Low"]) / a["Close"] / 2})
    e = d[d["hm"].isin(h1)].copy(); e["tp"] = (e["High"] + e["Low"] + e["Close"]) / 3; e["pv"] = e["tp"] * e["Volume"]
    g = e.groupby(["giorno", "simbolo"]).agg(pv=("pv", "sum"), v=("Volume", "sum"), H=("High", "max"), L=("Low", "min"), C=("Close", "last"))
    m2 = pd.DataFrame({"p2": g["pv"] / g["v"], "s2": (g["H"] - g["L"]) / g["C"] / 2})
    return m1.join(m2, how="outer")


def tabelle_minuto():
    ch = _aggrega(_leggi("ch"), ["15:58", "15:59"], "15:58")
    ap = _aggrega(_leggi("ap"), ["09:30", "09:31"], "09:31")
    g = _leggi("g"); g = g[(g["Open"] > 0) & (g["Close"] > 0)].set_index(["giorno", "simbolo"])[["Open", "Close"]].rename(columns={"Open": "rawO", "Close": "rawC"})
    return ch, ap, g


def costruisci_casi():
    P, spy, notte, elig, scambi, cal, sg, el, sc = p13.segnale_e_gruppi()
    cols = list(notte.columns); righe = []
    for i in range(len(cal) - 1):
        p = p13.posizioni_di(i, el, sc, sg)
        if p is None:
            continue
        T = p13.top_di(i, el, sc)
        for lato, ins in ((1, p[0]), (-1, p[1])):
            for j in sorted(ins):
                for sh in (0, 1):
                    if i + 1 + sh < len(cal):
                        righe.append((i, sh, lato, "top100" if j in T else "altre", cols[j], cal[i + sh], cal[i + 1 + sh]))
    c = pd.DataFrame(righe, columns=["i", "shift", "lato", "gruppo", "simbolo", "g_ent", "g_usc"])
    ch, ap, g = tabelle_minuto()
    c = c.join(ch.rename(columns={"p1": "ent1", "s1": "sEnt1", "p2": "ent2", "s2": "sEnt2"}), on=["g_ent", "simbolo"])
    c = c.join(ap.rename(columns={"p1": "usc1", "s1": "sUsc1", "p2": "usc2", "s2": "sUsc2"}), on=["g_usc", "simbolo"])
    c = c.join(g[["rawC"]].rename_axis(["g_ent", "simbolo"]), on=["g_ent", "simbolo"]).join(g[["rawO"]].rename_axis(["g_usc", "simbolo"]), on=["g_usc", "simbolo"])
    n = notte.stack(future_stack=True) if hasattr(notte, "stack") else notte.stack()
    n.index.names = ["g_usc", "simbolo"]; c = c.join(n.rename("notte13"), on=["g_usc", "simbolo"])
    return c, cal


def valida(c, M):
    e, u = c[f"ent{M}"], c[f"usc{M}"]
    return e.notna() & u.notna() & c["rawC"].notna() & c["rawO"].notna() & c["notte13"].notna() & (e > 0) & (u > 0)


# ------------------------------------------------------------------ parte A
def parte_a():
    c, cal = costruisci_casi()
    c.to_csv(RIS / "casi_minuto.csv.gz", index=False)
    c0 = c[c["shift"] == 0].copy(); c0["anno"] = c0["g_ent"].dt.year; c0["mese"] = c0["g_ent"].dt.to_period("M")
    righe = []
    for M in (1, 2):
        for gr in ("top100", "altre"):
            x = c0[c0["gruppo"] == gr]
            val = valida(x, M)
            righe.append({"prezzi": f"M{M}", "gruppo": gr, "lato": "notte", "stat": "quota_senza_prezzo", "periodo": "tutti", "valore": float(1 - val.mean()), "n": len(x)})
            for lato, col_p, col_s in (("entrata_15:58", f"ent{M}", f"sEnt{M}"), ("uscita_09:31", f"usc{M}", f"sUsc{M}")):
                ok = x[col_p].notna()
                righe.append({"prezzi": f"M{M}", "gruppo": gr, "lato": lato, "stat": "quota_con_barra", "periodo": "tutti", "valore": float(ok.mean()), "n": len(x)})
                for per, xx in [("tutti", x)] + [(str(a), x[x["anno"] == a]) for a in sorted(x["anno"].unique())]:
                    s = xx[col_s].dropna()
                    for st, v in (("S_m_mediana", s.median()), ("S_m_media", s.mean())):
                        righe.append({"prezzi": f"M{M}", "gruppo": gr, "lato": lato, "stat": st, "periodo": per, "valore": float(v) if len(s) else np.nan, "n": len(s)})
            for lato in ("entrata_15:58", "uscita_09:31"):
                righe.append({"prezzi": f"M{M}", "gruppo": gr, "lato": lato, "stat": "S_p_fisso", "periodo": "tutti", "valore": SP[gr], "n": 0})
    # lettura (b), solo informazione (M1): mezza ampiezza meno la mediana del mese prima dello stesso titolo e stessa barra, minimo zero
    ch, ap, _ = tabelle_minuto()
    for lato, tab, col, gcol in (("entrata_15:58", ch, "sEnt1", "g_ent"), ("uscita_09:31", ap, "sUsc1", "g_usc")):
        t = tab["s1"].dropna().reset_index(); t["mese"] = t["giorno"].dt.to_period("M")
        med = t.groupby(["simbolo", "mese"])["s1"].median(); med.index = pd.MultiIndex.from_arrays([med.index.get_level_values(0), med.index.get_level_values(1) + 1])
        cc = c0.assign(mm=c0[gcol].dt.to_period("M")).join(med.rename("med"), on=["simbolo", "mm"])
        sb = (cc[col] - cc["med"].fillna(0.0)).clip(lower=0.0)
        for gr in ("top100", "altre"):
            s = sb[(cc["gruppo"] == gr) & cc[col].notna()]
            righe.append({"prezzi": "M1", "gruppo": gr, "lato": lato, "stat": "S_b_info_mediana", "periodo": "tutti", "valore": float(s.median()), "n": len(s)})
            righe.append({"prezzi": "M1", "gruppo": gr, "lato": lato, "stat": "S_b_info_media", "periodo": "tutti", "valore": float(s.mean()), "n": len(s)})
    out = pd.DataFrame(righe); out.to_csv(RIS / "costi_minuto.csv", index=False)
    # affidabilita': oltre 10% senza prezzo in un gruppo
    q = out[out["stat"] == "quota_senza_prezzo"]
    print(q[["prezzi", "gruppo", "valore", "n"]].round(4).to_string(index=False))
    print(out[(out["stat"].isin(["S_m_mediana", "S_m_media"])) & (out["periodo"] == "tutti")].round(6)[["prezzi", "gruppo", "lato", "stat", "valore"]].to_string(index=False))
    return out


# ------------------------------------------------------------------ parte B
def serie_da_casi(c, cal, M, modo, shift=0, info_b=None):
    x = c[c["shift"] == shift].copy()
    ok = valida(x, M); x = x[ok]
    r = (1 + x["notte13"]) * (x[f"usc{M}"] / x["rawO"]) / (x[f"ent{M}"] / x["rawC"]) - 1
    if modo == "m":
        cost = x[f"sEnt{M}"] + x[f"sUsc{M}"]
    else:
        cost = x["gruppo"].map(SP) * 2
    x = x.assign(r=r, sg=x["lato"] * r, cost=cost, corto=(x["lato"] < 0).astype(float), uno=1.0)
    a = x.groupby("i").agg(sg=("sg", "sum"), cost=("cost", "sum"), n=("uno", "sum"), nc=("corto", "sum"))
    idx = [cal[i + 1 + shift] for i in a.index]
    giorni = np.array([(cal[i + 1 + shift] - cal[i + shift]).days for i in a.index])
    lordo = PESO * a["sg"].to_numpy(); fisso = SEC * PESO * a["n"].to_numpy() + PRESTITO * giorni * PESO * a["nc"].to_numpy()
    df = pd.DataFrame({"lordo": lordo, "netto": lordo - PESO * a["cost"].to_numpy() - fisso, "tasse": lordo - fisso, "gc": giorni, "n_pos": a["n"].to_numpy()}, index=pd.DatetimeIndex(idx, name="giorno"))
    return df


def conto_L(x, cc, gc, L, debito):
    y = L * x
    if debito:
        y = y - DEBITO * gc * 0.5 * L
    return y + cc


def mis_conto(conto):
    eq = np.cumprod(1 + np.asarray(conto, float))
    if (eq <= 0).any():
        return float("nan"), -1.0
    return float(eq[-1] ** (252 / len(eq)) - 1), float((eq / np.maximum.accumulate(eq) - 1).min())


def valuta(df, spy_cc, spy_n, cc_tutti, col="netto"):
    x = df[col]; cc = cc_tutti.reindex(x.index); sp = spy_cc.reindex(x.index)
    e = esame(x + cc, sp, contanti=cc)            # la serie è già oltre i contanti (tipo E): conto = contanti + serie; esame toglie i contanti UNA volta
    e["beta_spy_giorno"] = p6.regressione(x, spy_cc); e["beta_spy_notte"] = p6.regressione(x, spy_n)
    e["beta_ok"] = bool(all(abs(e[b]["beta"]) <= 0.3 for b in ("beta_spy_giorno", "beta_spy_notte")))
    e["peggiori_5_anni"] = sorted(per_anno(x)[0].items(), key=lambda t: t[1])[:5]
    e["ultimi_5_anni"] = misure(x[x.index.year >= 2020])
    gc = df["gc"] if "gc" in df else pd.Series(1.0, index=x.index)
    cr = {}
    for L in (1, 2):
        for deb in (False, True):
            if deb and L == 1:
                continue
            ann, dd = mis_conto(conto_L(x, cc, gc, L, deb))
            sp_x = L * sp - (DEBITO * gc * (L - 1) if deb else 0.0)
            sa, sd = mis_conto(sp_x)
            cr[f"L{L}{'_debito' if deb else ''}"] = {"annuo": ann, "discesa": dd, "spy_annuo": sa, "spy_discesa": sd,
                                                      "criterio": bool(ann == ann and ann > sa and dd >= sd), "mai_sotto_zero": bool(ann == ann)}
    e["conto"] = cr
    e["criterio"] = bool(cr["L1.0" if "L1.0" in cr else "L1"]["criterio"] and cr["L2"]["criterio"])
    return e


def registra(variante, parametri, giorni, sh, annuo1, annuo2, esito, note=""):
    f = QUI / "varianti.csv"
    r = pd.DataFrame([{"ora_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), "prova": 122, "variante": variante,
                       "parametri": parametri, "seme": SEME, "giorni": giorni, "sharpe_oltre_contanti": sh, "annuo_conto_L1": annuo1,
                       "annuo_conto_L2": annuo2, "esito": esito, "note": note}])
    r.to_csv(f, mode="a", header=not f.exists(), index=False)


def parte_b():
    assert (RIS / "costi_minuto.csv").exists(), "prima la parte A"
    c = pd.read_csv(RIS / "casi_minuto.csv.gz", parse_dates=["g_ent", "g_usc"], dtype={"simbolo": str}, keep_default_na=False,
                    na_values={k: [""] for k in ("ent1", "ent2", "usc1", "usc2", "sEnt1", "sEnt2", "sUsc1", "sUsc2", "rawC", "rawO", "notte13")})
    P, spy, notte, elig, scambi, cal, sg, el, sc = p13.segnale_e_gruppi()
    spy_cc = (spy["Close"] / spy["Close"].shift(1) - 1).dropna(); spy_n = (spy["Open"] / spy["Close"].shift(1) - 1).dropna()
    cc = contanti_giornalieri(cal); controlla_serie(cc)
    tassi = p13.tassi_da_costi()["1 C_posizioni"]
    s5, _ = p13.serie_notte(tassi, notte, elig, scambi)
    v13 = pd.read_csv(p13.RIS / "serie_1.csv", index_col="giorno", parse_dates=True)
    cfg = {"1 M1 S_m": dict(M=1, modo="m"), "2 M2 S_m": dict(M=2, modo="m"), "3 M1 S_p": dict(M=1, modo="p"), "4 M2 S_p": dict(M=2, modo="p"),
           "5 riferimento aste (la 13 rifatta)": None, "6 controllo notti spostate di un giorno (M1 S_m)": dict(M=1, modo="m", shift=1)}
    ris, serie = {}, {}
    for nome, k in cfg.items():
        try:
            if k is None:
                df = pd.DataFrame(s5); df["gc"] = [(cal[cal.get_loc(d)] - cal[cal.get_loc(d) - 1]).days for d in df.index]; df["n_pos"] = 100
            else:
                df = serie_da_casi(c, cal, k["M"], k["modo"], k.get("shift", 0))
            for col in ("lordo", "netto", "tasse"):
                controlla_serie(df[col], prova=122)
            df.to_csv(RIS / f"serie_{nome.split()[0]}.csv", index_label="giorno"); serie[nome] = df
            r = {"netto": valuta(df, spy_cc, spy_n, cc), "senza_costi": valuta(df, spy_cc, spy_n, cc, "lordo"),
                 "costo_medio_giorno": float((df["lordo"] - df["netto"]).mean()), "posizioni_medie": float(df["n_pos"].mean()),
                 "spy_stessi_giorni": misure(spy_cc.reindex(df.index))}
            if k is None:
                d = (df["netto"] - v13["netto"].reindex(df.index)).abs()
                r["controllo_13"] = {"scarto_massimo": float(d.max()), "giorni_diversi": int(len(set(df.index) ^ set(v13.index))),
                                     "scarto_sharpe_serie": float(abs(sharpe(df["netto"]) - sharpe(v13["netto"])))}
            ris[nome] = r
            e = r["netto"]; m = e["misure"]; cr = e["conto"]
            motivi = e["esame"]["motivi"] + ([] if e["beta_ok"] else ["beta fuori da ±0,3"]) + ([] if e["confronto_spy"]["sharpe_piu_alto"] else ["Sharpe non più alto dello SPY"]) \
                + ([] if e["confronto_spy"]["probabilita_di_battere_lo_spy"] >= 0.8 else ["probabilità di battere lo SPY sotto 0,80"]) + ([] if e["criterio"] else ["criterio del conto non soddisfatto"])
            esito = "CONTROLLO (non passa e non fa passare)" if nome[0] in "56" else ("PASSA esame+criterio (eseguibilità a parte)" if not motivi else "NON PASSA: " + "; ".join(motivi))
            registra(nome, json.dumps(k), m["giorni"], round(m["sharpe"], 3), round(cr["L1"]["annuo"], 4), round(cr["L2"]["annuo"], 4), esito)
        except Exception as ex:
            traceback.print_exc(); registra(nome, json.dumps(k), 0, "", "", "", "FALLITA: " + repr(ex))
    json.dump(ris, open(RIS / "risultati.json", "w"), indent=1, default=str)
    for n, r in ris.items():
        e = r["netto"]; m = e["misure"]; cr = e["conto"]
        print(f"{n[:2]} | g {m['giorni']} | Sh {m['sharpe']:.2f} | t {e['in_vigore']['t_robusto']:.2f} | p {e['in_vigore']['probabilita']:.2f} | pSPY {e['confronto_spy']['probabilita_di_battere_lo_spy']:.2f} | neg {e['esame']['anni_non_positivi']} | "
              f"conto L1 {cr['L1']['annuo']*100:.1f}%/dd {cr['L1']['discesa']*100:.0f}% (SPY {cr['L1']['spy_annuo']*100:.1f}/{cr['L1']['spy_discesa']*100:.0f}) | L2 {cr['L2']['annuo']*100:.1f}%/dd {cr['L2']['discesa']*100:.0f}% (SPY {cr['L2']['spy_annuo']*100:.1f}/{cr['L2']['spy_discesa']*100:.0f}) | beta {e['beta_spy_giorno']['beta']:.2f}/{e['beta_spy_notte']['beta']:.2f} | crit {e['criterio']}")
    if "controllo_13" in ris.get("5 riferimento aste (la 13 rifatta)", {}):
        print("V5 contro 13:", ris["5 riferimento aste (la 13 rifatta)"]["controllo_13"])
    return ris


# ------------------------------------------------------------------ sezione eseguibile (V1: M1, S_m, quote intere)
def parte_c():
    c = pd.read_csv(RIS / "casi_minuto.csv.gz", parse_dates=["g_ent", "g_usc"], dtype={"simbolo": str}, keep_default_na=False,
                    na_values={k: [""] for k in ("ent1", "ent2", "usc1", "usc2", "sEnt1", "sEnt2", "sUsc1", "sUsc2", "rawC", "rawO", "notte13")})
    P, spy, notte, elig, scambi, cal, sg, el, sc = p13.segnale_e_gruppi()
    cc = contanti_giornalieri(cal); spy_cc = (spy["Close"] / spy["Close"].shift(1) - 1).dropna(); spy_n = (spy["Open"] / spy["Close"].shift(1) - 1).dropna()
    x = c[c["shift"] == 0].copy(); ok = valida(x, 1)
    x["valida"] = ok
    x["quote"] = np.where(ok, np.floor(PESO * LORDO / x["ent1"].where(ok, 1.0)), 0.0)
    x["eseg"] = x["quote"] >= 1
    x["valore"] = x["quote"] * x["ent1"].where(ok, 0.0)
    r = (1 + x["notte13"]) * (x["usc1"] / x["rawO"]) / (x["ent1"] / x["rawC"]) - 1
    x["r"] = r.where(ok, 0.0); x["cost"] = (x["sEnt1"] + x["sUsc1"]).where(ok, 0.0)
    x["anno"] = x["g_usc"].dt.year; x["corto"] = x["lato"] < 0
    x["lordo_ret"] = x["lato"] * x["valore"] * x["r"]; x["costo_d"] = x["valore"] * x["cost"]; x["venduto"] = x["valore"]; x["corto_val"] = x["valore"].where(x["corto"], 0.0)
    a = x.groupby("i").agg(n_eseg=("eseg", "sum"), n_eseg_l=("eseg", lambda s: s[x.loc[s.index, "lato"] > 0].sum()), n_eseg_c=("eseg", lambda s: s[x.loc[s.index, "lato"] < 0].sum()),
                           n_valide=("valida", "sum"), lordo_r=("lordo_ret", "sum"), costo=("costo_d", "sum"), val=("venduto", "sum"), corto=("corto_val", "sum"), g_usc=("g_usc", "first"), g_ent=("g_ent", "first"))
    gg = (a["g_usc"] - a["g_ent"]).dt.days
    a["ridotta"] = (a["lordo_r"] - a["costo"] - SEC * a["val"] - PRESTITO * gg * a["corto"]) / CONTO
    a["contanti_pct"] = 1 - a["val"] / LORDO
    a = a.set_index("g_usc"); a.index.name = "giorno"
    a["anno"] = a.index.year
    per = a.groupby("anno").agg(media_posizioni=("n_eseg", "mean"), p5_posizioni=("n_eseg", lambda s: s.quantile(0.05)), media_lunghe=("n_eseg_l", "mean"), media_corte=("n_eseg_c", "mean"),
                                quota_notti_sotto_80=("n_eseg", lambda s: (s < 80).mean()), contanti_pct=("contanti_pct", "mean"))
    tot = pd.DataFrame([{"media_posizioni": a["n_eseg"].mean(), "p5_posizioni": a["n_eseg"].quantile(0.05), "media_lunghe": a["n_eseg_l"].mean(), "media_corte": a["n_eseg_c"].mean(),
                         "quota_notti_sotto_80": (a["n_eseg"] < 80).mean(), "contanti_pct": a["contanti_pct"].mean()}], index=["tutti"])
    pd.concat([per, tot]).to_csv(RIS / "eseguibilita_per_anno.csv", index_label="anno")
    v1 = pd.read_csv(RIS / "serie_1.csv", index_col="giorno", parse_dates=True)["netto"]
    idx = a.index.intersection(v1.index); ccx = cc.reindex(idx)
    comp = mis_conto(ccx + 2 * v1.reindex(idx)); rid = mis_conto(ccx + a["ridotta"].reindex(idx))
    out = {"posizioni_a_quote_intere_media": float(a["n_eseg"].mean()), "p5": float(a["n_eseg"].quantile(0.05)), "quota_notti_sotto_80": float((a["n_eseg"] < 80).mean()),
           "completa_L2": {"annuo": comp[0], "discesa": comp[1], "sharpe": sharpe(2 * v1.reindex(idx))},
           "ridotta": {"annuo": rid[0], "discesa": rid[1], "sharpe": sharpe(a["ridotta"].reindex(idx))},
           "quota_annuo_ridotta_su_completa": float(rid[0] / comp[0]) if comp[0] > 0 else float("nan"), "contanti_pct_del_lordo": float(a["contanti_pct"].mean())}
    out["eseguibilita_passa"] = bool(out["posizioni_a_quote_intere_media"] >= 90 and comp[0] > 0 and rid[0] >= 0.9 * comp[0])
    a[["n_eseg", "n_eseg_l", "n_eseg_c", "ridotta", "contanti_pct"]].to_csv(RIS / "serie_eseguibile.csv")
    json.dump(out, open(RIS / "eseguibilita.json", "w"), indent=1)
    print(json.dumps(out, default=float)[:900]); print(pd.concat([per, tot]).round(3).to_string())
    return out


if __name__ == "__main__":
    cosa = sys.argv[1] if len(sys.argv) > 1 else "tutto"
    if cosa in ("a", "tutto"):
        parte_a()
    if cosa in ("b", "tutto"):
        parte_b()
    if cosa in ("c", "tutto"):
        parte_c()
