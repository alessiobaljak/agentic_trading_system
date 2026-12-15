"""Riproduzione indipendente della prova 64 (revisore, 15 dicembre 2026). Non importa prova.py ne' campione.py: riscrive campione, piano e
conto da zero, con un conto in contanti (vendita allo scoperto incassata, valore di mercato delle gambe) invece delle quote del motore.
Legge solo i file di dati gia' scaricati dalla prova (stock/ricerca/dati/p64_*, SPY, QQQ, DTB3), tutti fino al 31/12/2024.

    PYTHONDONTWRITEBYTECODE=1 python3 stock/revisioni/repro_prova064.py
Scrive stock/revisioni/repro_prova064_esito.json e stampa al massimo 20 righe.
"""
from __future__ import annotations
import json, math, re, sys
from pathlib import Path
import numpy as np
import pandas as pd

RADICE = Path("/home/user/agentic_trading_system")
DATI = RADICE / "stock/ricerca/dati"
RIS = RADICE / "stock/ricerca/prova_064/risultati"
sys.path.insert(0, str(RADICE))
from stock.ricerca.prova_001 import esame as E        # l'esame dell'area (solo lettura)
from stock.ricerca.prova_018 import conto as C

FINE = pd.Timestamp("2024-12-31")
# lista scritta nelle regole (37 parole); ricostruita qui a mano per non importarla
PAROLE = ["robot", "artificial", "cloud", "cyber", "blockchain", "genom", "clean", "solar", "wind", "lithium", "battery", "electric vehicle",
          "autonomous", "cannabis", "marijuana", "space", "metaverse", "gaming", "esports", "fintech", "disruptive", "innovation", "internet",
          "digital", "hydrogen", "5g", "drone", "3d", "social", "next gen", "future", "thematic", "millennial", "ai ", "big data", "smart", "sustainable"]
NO = ["2x", "3x", "ultra", "bull", "bear", "short", "inverse", "leveraged", "daily", "volatility", "bitcoin strategy", "futures", "income", "buffer", "etn"]
FONDO = re.compile(r"\bETFs?\b|\bFund\b|\bETN\b|Exchange[- ]Traded|\bPortfolio\b", re.I)


def campione(solo_fondi=True):
    el = pd.read_csv(DATI / "p64_elenco.csv", dtype=str, keep_default_na=False)
    el = el[el.borsa.isin(["ARCA", "BATS", "NYSE", "NASDAQ", "AMEX"])]
    n = el.nome.str.lower()
    ok = n.map(lambda s: any(p in s for p in PAROLE) and not any(x in s for x in NO))
    el = el[ok]
    if solo_fondi:
        el = el[el.nome.map(lambda s: bool(FONDO.search(s)))]
    return el


def carica():
    spy = pd.read_csv(DATI / "SPY.csv", index_col=0, parse_dates=True).sort_index()
    cal = spy.index[(spy.index >= "2016-01-04") & (spy.index <= FINE)]
    ind = {}
    for k in ("QQQ", "SPY"):
        d = pd.read_csv(DATI / f"{k}.csv", index_col=0, parse_dates=True).sort_index().reindex(cal)
        ind[k] = {"O": (d.Open * d["Adj Close"] / d.Close).to_numpy(), "C": d["Adj Close"].to_numpy()}
    r = pd.read_csv(DATI / "p61_fred_DTB3.csv", index_col=0, parse_dates=True)["DTB3"]
    r = pd.to_numeric(r, errors="coerce")
    dtb3 = (r.reindex(r.index.union(cal)).ffill().reindex(cal) / 100).to_numpy()
    pr = pd.read_csv(DATI / "p64_prezzi.csv.gz", parse_dates=["ora"], dtype={"simbolo": str}, keep_default_na=False)
    return cal, ind, dtb3, pr


def fondi_tenuti(cal, pr, el):
    conta = el.groupby("simbolo").stato.nunique()
    doppi = set(conta[conta > 1].index)
    simboli = set(el.simbolo) - doppi
    out, motivi = [], {}
    for s, g in pr[pr.simbolo.isin(simboli)].groupby("simbolo"):
        g = g.drop_duplicates("ora").set_index("ora").sort_index()
        g = g[(g.Open > 0) & (g.Close > 0) & g.index.isin(cal)]
        if len(g) < 2:
            motivi[s] = "pochi prezzi"; continue
        rap = g.Close / g.Close.shift(1)
        if ((rap > 50) | (rap < 1 / 50)).any():
            motivi[s] = "salto"; continue
        primo = g.index[0]
        if primo <= pd.Timestamp("2016-01-11"):
            motivi[s] = "nato prima"; continue
        if primo >= pd.Timestamp("2023-12-31"):
            motivi[s] = "tardi"; continue
        o = g.Open.reindex(cal); c = g.Close.reindex(cal)
        cf = c.ffill(); of = o.fillna(cf.shift(1))
        hl = g[["High", "Low", "Close", "Volume"]].reindex(cal)
        out.append({"s": s, "L": cal.get_loc(primo), "U": cal.get_loc(g.index[-1]), "barra": o.notna().to_numpy(),
                    "O": of.to_numpy(), "C": cf.to_numpy(), "H": hl.High.to_numpy(), "Lo": hl.Low.to_numpy(), "V": hl.Volume.to_numpy(),
                    "Craw": c.to_numpy()})
    out.sort(key=lambda f: (f["L"], f["s"]))
    return out, doppi, motivi


def piano(fondi, n, S, H, maxpos=20, attesa=False):
    cand = []
    for f in fondi:
        e = f["L"] + S
        if e >= n:
            continue
        while e <= f["U"] and not f["barra"][e]:
            e += 1
        if e > f["U"]:
            continue
        x = f["L"] + S + H
        if x <= f["U"] and x < n:
            cand.append((e, x, "apertura", f))
        elif f["U"] >= n - 20:
            cand.append((e, min(f["U"], n - 1), "chiusura", f))
        else:
            cand.append((e, f["U"], "chiusura", f))
    cand.sort(key=lambda q: (q[0], q[3]["L"], q[3]["s"]))
    presi = []
    def occupato(a, t):          # posizione a occupa il posto all'apertura del giorno t
        e, x, m, _ = a
        return e <= t and (x > t if m == "apertura" else x >= t)
    for q in cand:
        e = q[0]
        if sum(occupato(a, e) for a in presi) < maxpos:
            presi.append(q)
        elif attesa:                 # altra lettura: entra appena c'e' posto (stessa uscita)
            t = e + 1
            while t < q[1] and sum(occupato(a, t) for a in presi) >= maxpos:
                t += 1
            if t < q[1] and q[3]["barra"][t]:
                presi.append((t, q[1], q[2], q[3]))
    return presi


def conto(presi, cal, ind, dtb3, indice="QQQ", modo="corto", scarto=0.001, prestito=0.03, prestito_su_mercato=False, scarti=None,
          peso=0.05, interessi_debito=False):
    n = len(cal)
    gcal = np.r_[0, np.diff(cal.values).astype("timedelta64[D]").astype(int)]
    Q = ind[indice]
    t0 = min(p[0] for p in presi)
    per_e = {}
    for i, p in enumerate(presi):
        per_e.setdefault(p[0], []).append(i)
    cassa, eq = 1.0, 1.0
    aperte = {}      # i -> dict(nf, qq, N)
    righe, contrib = [], np.zeros(len(presi))
    lordo_v = []
    max_lordo_espo, giorni_debito = 0.0, 0
    for t in range(t0, n):
        eq_prec = eq
        lunghe_prec = sum(a["qq"] * Q["C"][t - 1] if modo == "corto" else a["nf"] * presi[i][3]["C"][t - 1] for i, a in aperte.items())
        libero = eq_prec - lunghe_prec
        if t > t0:
            if libero > 0:
                cassa += libero * dtb3[t - 1] * gcal[t] / 360
            elif interessi_debito:
                cassa += libero * (dtb3[t - 1] + 0.01) * gcal[t] / 360
            if libero < 0:
                giorni_debito += 1
            if modo == "corto":
                for i, a in aperte.items():
                    base = a["nf"] * presi[i][3]["C"][t - 1] if prestito_su_mercato else a["N"]
                    cassa -= base * prestito * gcal[t] / 365
        for i in per_e.get(t, []):
            e, x, m, f = presi[i]
            N = peso * eq_prec
            sc = scarti[f["s"]] if scarti else scarto
            if modo == "corto":
                nf, qq = N / f["O"][t], N / Q["O"][t]
                cassa += N - N * (0.0005 + sc) - N * 0.0000206      # vendita allo scoperto incassata
                cassa -= N + N * 0.0001                               # compra l'indice
            else:
                nf, qq = N / f["O"][t], 0.0
                cassa -= N + N * (0.0005 + sc)
            aperte[i] = {"nf": nf, "qq": qq, "N": N, "v0": eq_prec}
        chiuse = []
        for i, a in aperte.items():
            e, x, m, f = presi[i]
            if t == x:
                pf = f["O"][t] if m == "apertura" else f["C"][t]
                pq = Q["O"][t] if m == "apertura" else Q["C"][t]
                sc = scarti[f["s"]] if scarti else scarto
                vf = a["nf"] * pf
                if modo == "corto":
                    cassa -= vf + vf * (0.0005 + sc)
                    vq = a["qq"] * pq
                    cassa += vq - vq * (0.0001 + 0.0000206)
                else:
                    cassa += vf - vf * (0.0005 + sc + 0.0000206)
                chiuse.append(i)
        for i in chiuse:
            a = aperte.pop(i)
        eq = cassa + sum((a["qq"] * Q["C"][t] - a["nf"] * presi[i][3]["C"][t]) if modo == "corto" else a["nf"] * presi[i][3]["C"][t]
                         for i, a in aperte.items())
        if modo == "corto" and aperte:
            espo = sum(a["qq"] * Q["C"][t] + a["nf"] * presi[i][3]["C"][t] for i, a in aperte.items()) / eq
            max_lordo_espo = max(max_lordo_espo, espo)
        righe.append((cal[t], eq / eq_prec - 1, len(aperte)))
    df = pd.DataFrame(righe, columns=["data", "netto", "pos"]).set_index("data")
    return df, {"max_esposizione_lorda": max_lordo_espo, "giorni_cassa_libera_negativa": giorni_debito}


def contributi(presi, cal, ind, indice="QQQ"):
    """Guadagno lordo di ogni posizione in quota della posizione (corto fondo + lungo indice), senza costi."""
    Q = ind[indice]; out = []
    for e, x, m, f in presi:
        pf = f["O"][x] if m == "apertura" else f["C"][x]
        pq = Q["O"][x] if m == "apertura" else Q["C"][x]
        out.append({"s": f["s"], "entrata": str(cal[e].date()), "uscita": str(cal[x].date()),
                    "r_fondo": pf / f["O"][e] - 1, "r_indice": pq / Q["O"][e] - 1, "guadagno": (pq / Q["O"][e] - 1) - (pf / f["O"][e] - 1)})
    return pd.DataFrame(out)


def esame_breve(x, confronto=None):
    ex = E.esame(x, confronto)
    m, iv = ex["misure"], ex["in_vigore"]
    t_tetto = m["sharpe"] * math.sqrt(min(iv["giorni_efficaci"], len(x)) / 252)
    d = {"sharpe": m["sharpe"], "annuo_composto": m["annuo_composto"], "discesa": m["discesa_max"], "t_robusto": iv["t_robusto"],
         "t_con_tetto": t_tetto, "giorni": len(x), "giorni_efficaci": iv["giorni_efficaci"], "anni_neg": ex["esame"]["anni_non_positivi"],
         "anni": {k: round(v, 4) for k, v in ex["per_anno_composto"].items()}, "asim": m["asimmetria"], "curt": m["curtosi"]}
    if confronto is not None:
        d["prob_battere"] = ex["confronto_spy"]["probabilita_di_battere_lo_spy"]; d["sharpe_confronto"] = ex["confronto_spy"]["misure"]["sharpe"]
    return d


def spread_ar(f, e, x):
    """Stima dello scarto denaro-lettera di Abdi e Ranaldo (2017) dai massimi, minimi e chiusure dei giorni di tenuta (solo giorni con barra)."""
    c, h, l = np.log(f["Craw"][e:x + 1]), np.log(f["H"][e:x + 1]), np.log(f["Lo"][e:x + 1])
    eta = (h + l) / 2
    s2 = 4 * (c[:-1] - eta[:-1]) * (c[:-1] - eta[1:])
    s2 = s2[np.isfinite(s2)]
    return float(np.sqrt(max(np.mean(s2), 0))) if len(s2) > 10 else float("nan")


def principale():
    cal, ind, dtb3, pr = carica()
    el = campione(); el_lettera = campione(False)
    fondi, doppi, motivi = fondi_tenuti(cal, pr, el)
    n = len(cal)
    esito = {"campione_nome_fondi": int(el.simbolo.nunique()), "campione_alla_lettera": int(el_lettera.simbolo.nunique()),
             "doppi": sorted(doppi), "tenuti": len(fondi), "scartati": pd.Series(motivi).value_counts().to_dict()}
    ufficiale = pd.read_csv(RIS / "rendimenti_giornalieri.csv", index_col=0, parse_dates=True)
    VAR = {1: (22, 252, "QQQ"), 2: (22, 252, "SPY"), 3: (22, 126, "QQQ"), 4: (22, 504, "QQQ"), 6: (63, 252, "QQQ")}
    nomi = {1: "V1", 2: "V2", 3: "V3", 4: "V4", 6: "V6"}
    esito["varianti"] = {}
    for v, (S, H, k) in VAR.items():
        presi = piano(fondi, n, S, H)
        x, info = conto(presi, cal, ind, dtb3, indice=k)
        b, _ = conto(presi, cal, ind, dtb3, indice=k, modo="tenuto")
        uf = ufficiale[nomi[v]].dropna()
        com = x.netto.reindex(uf.index)
        esito["varianti"][nomi[v]] = {**esame_breve(x.netto, b.netto), "n_pos": len(presi), **info,
                                      "diff_max_dal_motore": float((com - uf).abs().max()), "corr_col_motore": float(np.corrcoef(com.fillna(0), uf)[0, 1]),
                                      "giorni_uguali": bool(len(x) == len(uf))}
    # V3 a fondo
    presi = piano(fondi, n, 22, 126)
    x3, info3 = conto(presi, cal, ind, dtb3)
    b3, _ = conto(presi, cal, ind, dtb3, modo="tenuto")
    qqq = pd.Series(ind["QQQ"]["C"], index=cal).pct_change().reindex(x3.index)
    spy = pd.Series(ind["SPY"]["C"], index=cal).pct_change().reindex(x3.index)
    v3 = {"contro_qqq_tenuto": esame_breve(x3.netto, qqq), "contro_spy_tenuto": esame_breve(x3.netto, spy)}
    # concentrazione
    cb = contributi(presi, cal, ind)
    cb = cb.sort_values("guadagno", ascending=False)
    tot = cb.guadagno.sum()
    v3["somma_guadagni_posizioni"] = float(tot)
    v3["quota_5_migliori_posizioni"] = float(cb.guadagno.head(5).sum() / tot)
    v3["5_migliori"] = cb.head(5)[["s", "entrata", "r_fondo", "r_indice"]].round(3).to_dict("records")
    v3["5_peggiori"] = cb.tail(5)[["s", "entrata", "r_fondo", "r_indice"]].round(3).to_dict("records")
    v3["quota_posizioni_in_guadagno"] = float((cb.guadagno > 0).mean())
    mesi = (1 + x3.netto).groupby(x3.index.to_period("M")).prod() - 1
    lg = np.log1p(x3.netto).sum()
    v3["quota_3_mesi_migliori_log"] = float(np.log1p(mesi.sort_values(ascending=False).head(3)).sum() / lg)
    v3["quota_5_giorni_migliori_log"] = float(np.log1p(x3.netto.sort_values(ascending=False).head(5)).sum() / lg)
    v3["esposizione_tempo"] = float((x3.pos > 0).mean())
    # clima: mese del QQQ sopra +3% rialzo, sotto -3% ribasso, altrimenti laterale (definizione del revisore)
    qm = (1 + qqq.fillna(0)).groupby(x3.index.to_period("M")).prod() - 1
    clima = pd.cut(qm, [-1, -0.03, 0.03, 10], labels=["ribasso", "laterale", "rialzo"])
    v3["clima_media_mese"] = {str(k): float(mesi[clima == k].mean()) for k in ["ribasso", "laterale", "rialzo"]}
    v3["clima_n_mesi"] = {str(k): int((clima == k).sum()) for k in ["ribasso", "laterale", "rialzo"]}
    # sensibilita'
    sens = {}
    for S, H in [(22, 101), (22, 113), (22, 139), (22, 151), (18, 126), (20, 126), (24, 126), (26, 126)]:
        p_ = piano(fondi, n, S, H); xx, _ = conto(p_, cal, ind, dtb3)
        e_ = esame_breve(xx.netto); sens[f"S{S}_H{H}"] = {k: e_[k] for k in ("sharpe", "t_con_tetto", "anni_neg")} | {"2020": e_["anni"].get(2020)}
    p_ = piano(fondi, n, 22, 126, attesa=True); xx, _ = conto(p_, cal, ind, dtb3)
    sens["attesa_del_posto"] = {k: esame_breve(xx.netto)[k] for k in ("sharpe", "anni_neg")}
    v3["sensibilita"] = sens
    # costi piu' realistici
    xx, _ = conto(presi, cal, ind, dtb3, prestito_su_mercato=True); v3["prestito_sul_valore_di_mercato"] = esame_breve(xx.netto)["sharpe"]
    xx, _ = conto(presi, cal, ind, dtb3, interessi_debito=True); v3["con_interessi_sul_debito"] = esame_breve(xx.netto)["sharpe"]
    sc = {}
    dv = []
    for e, x_, m, f in presi:
        s_ = spread_ar(f, e, x_)
        sc[f["s"]] = s_ / 2 if np.isfinite(s_) else 0.005           # meta' scarto per lato
        vol = f["V"][max(f["L"], e - 21):e]; px = f["Craw"][max(f["L"], e - 21):e]
        dv.append({"s": f["s"], "dollari_giorno_mediana": float(np.nanmedian(vol * px)), "giorni_zero_scambi": float(np.nanmean(vol == 0)),
                   "scarto_stimato": s_})
    dv = pd.DataFrame(dv)
    v3["scarto_stimato_mediana"] = float(dv.scarto_stimato.median())
    v3["scarto_stimato_quartile_alto"] = float(dv.scarto_stimato.quantile(0.75))
    v3["dollari_giorno_mediana_prima_entrata"] = float(dv.dollari_giorno_mediana.median())
    v3["quota_fondi_sotto_100mila_dollari_giorno"] = float((dv.dollari_giorno_mediana < 1e5).mean())
    for pr_ in (0.03, 0.06, 0.10, 0.15):
        xx, _ = conto(presi, cal, ind, dtb3, scarti=sc, prestito=pr_, prestito_su_mercato=True)
        e_ = esame_breve(xx.netto)
        v3[f"scarto_stimato_prestito_{int(pr_*100)}"] = {"sharpe": e_["sharpe"], "annuo": e_["annuo_composto"], "anni_neg": e_["anni_neg"]}
    esito["V3"] = v3
    esito["V3_info"] = info3
    # date di lancio: buchi lunghi nelle barre dei fondi tenuti (indizio di simbolo riusato)
    buchi = []
    for f in fondi:
        idx = np.flatnonzero(f["barra"])
        if len(idx) > 1:
            g = int(np.max(np.diff(idx)))
            if g > 60:
                buchi.append({"s": f["s"], "buco_giorni": g, "primo": str(cal[f["L"]].date())})
    esito["fondi_con_buco_oltre_60_giorni"] = buchi
    esito["primi_giorni_noti"] = {f["s"]: str(cal[f["L"]].date()) for f in fondi if f["s"] in
                                  ("BOTZ", "BLOK", "DRIV", "KOMP", "METV", "ARKX", "UFO", "IDRV", "LIT", "CIBR", "HACK", "ESPO", "HERO", "CLOU", "WCLD", "QCLN", "ARKF", "MJ", "POTX", "HYDR", "BUG", "FINX", "SNSR", "AIQ", "ROBT", "BLCN", "THNQ", "ARKK")}
    (RADICE / "stock/revisioni/repro_prova064_esito.json").write_text(json.dumps(esito, indent=1, default=str, ensure_ascii=False))
    for k, d in esito["varianti"].items():
        print(k, f"sh {d['sharpe']:.3f} t {d['t_robusto']:.2f} tetto {d['t_con_tetto']:.2f} pB {d.get('prob_battere', float('nan')):.2f} neg {d['anni_neg']} "
              f"n {d['n_pos']} diffmax {d['diff_max_dal_motore']:.2e} corr {d['corr_col_motore']:.5f} espo {d['max_esposizione_lorda']:.2f}")


if __name__ == "__main__" and "--intrusi" not in sys.argv:
    principale()


def senza_intrusi():
    """V3 (e V1) togliendo le serie che non sono del fondo nominato: societa' e SPAC con il simbolo poi riusato da un fondo (SDC = SmileDirectClub,
    HLTH = Cue Health, STRN = Stran & Company, CAPA = HighCape, SPAC), poi anche HACK (fondo del 2014, primo prezzo Alpaca 2016), AIVC (lancio da
    verificare) e i fondi chiusi AIO e NBXG."""
    cal, ind, dtb3, pr = carica()
    fondi, _, _ = fondi_tenuti(cal, pr, campione())
    n = len(cal); out = {}
    for nome, via in (("tutti", set()), ("senza_4_societa", {"SDC", "HLTH", "STRN", "CAPA"}),
                      ("senza_8", {"SDC", "HLTH", "STRN", "CAPA", "HACK", "AIVC", "AIO", "NBXG"})):
        ff = [f for f in fondi if f["s"] not in via]
        for v, (S, H, k) in {"V3": (22, 126, "QQQ"), "V1": (22, 252, "QQQ"), "V6": (63, 252, "QQQ")}.items():
            p_ = piano(ff, n, S, H); x, _ = conto(p_, cal, ind, dtb3, indice=k); b, _ = conto(p_, cal, ind, dtb3, indice=k, modo="tenuto")
            q = pd.Series(ind["QQQ"]["C"], index=cal).pct_change().reindex(x.index)
            e_ = esame_breve(x.netto, b.netto); eq_ = esame_breve(x.netto, q)
            out[f"{nome}_{v}"] = {"sharpe": round(e_["sharpe"], 3), "annuo": round(e_["annuo_composto"], 4), "t_robusto": round(e_["t_robusto"], 2),
                                  "t_con_tetto": round(e_["t_con_tetto"], 2), "anni_neg": e_["anni_neg"], "2020": e_["anni"].get(2020),
                                  "prob_paniere": round(e_["prob_battere"], 3), "prob_qqq": round(eq_["prob_battere"], 3), "n": len(p_)}
    p = RADICE / "stock/revisioni/repro_prova064_esito.json"
    d = json.loads(p.read_text()); d["senza_intrusi"] = out; p.write_text(json.dumps(d, indent=1, default=str, ensure_ascii=False))
    for k, v in out.items():
        print(k, v)


if __name__ == "__main__" and "--intrusi" in sys.argv:
    senza_intrusi()
