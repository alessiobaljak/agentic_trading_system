"""Prova 335: prezzi d'asta, casi eseguibili e conto giorno per giorno (le scelte in AMBIGUITA.md)."""
import glob
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_335.prepara import D, DATI

QUOTA, TETTO, COMM, SEC, FINRA, DEBITO = 0.10, 10, 0.0043, 20.6e-6, 0.000166, 0.0675


def carica():
    t = pd.read_pickle(D / "tavole.pkl"); K = t["K"]
    M = {"K": K, "ca": t["c_a"].to_numpy(float), "cr": t["c_r"].to_numpy(float), "col": {c: j for j, c in enumerate(t["c_a"].columns)}}
    aste, minuti = {}, {}
    for f in glob.glob(str(D / "aste" / "*.parquet")):
        x = pd.read_parquet(f); aste[Path(f).stem] = dict(zip(x.sim, x.ch))
    for f in glob.glob(str(D / "minuti" / "*.parquet")):
        x = pd.read_parquet(f); minuti[Path(f).stem] = dict(zip(x.sim, x.p))
    M["aste"] = [aste[str(g.date())] for g in K]; M["minuti"] = [minuti.get(str(g.date()), {}) for g in K]
    s = pd.read_csv(DATI / "SPY.csv", parse_dates=["Date"]).set_index("Date").reindex(K)
    M["spy_ret"] = s["Adj Close"].pct_change().fillna(0.0)
    ch = np.array([a.get("SPY") or np.nan for a in M["aste"]], float); yc = s.Close.to_numpy(float)
    manca = ~(np.abs(ch / yc - 1) <= 0.03); ch[manca] = yc[manca]
    M["spy_cr"] = ch; M["spy_ca"] = ch * (s["Adj Close"] / s.Close).to_numpy(float); M["spy_senza_asta"] = int(manca.sum())
    M["cont"] = contanti_giornalieri(K)
    tit = pd.read_csv(DATI / "titoli_alpaca.csv", keep_default_na=False)
    M["facili"] = set(tit.simbolo[tit.facile_prestito.astype(str) == "True"])
    return M


def prezzo(M, i, j, sim, conta=None):
    """(prezzo grezzo, prezzo corretto) all'asta di chiusura; None senza barra."""
    cr = M["cr"][i, j]
    if not cr > 0: return None
    p = M["aste"][i].get(sim)
    buono = p is not None and p > 0 and abs(p / cr - 1) <= 0.03
    if conta is not None: conta["aste_usate" if buono else "senza_asta_usata_la_barra"] += 1
    p = p if buono else cr
    return float(p), float(p * M["ca"][i, j] / cr)


def eseguibili(M, casi):
    """Aggiunge j e il motivo per cui un caso non si può fare (vuoto = si può). Solo dati noti all'ordine."""
    n = len(M["K"]); ca, cr = M["ca"], M["cr"]; motivi = []; J = [M["col"][c] for c in casi.col]
    for (g, ie, sim, j) in zip(casi.gamba, casi.ie, casi.simbolo, J):
        m = ""
        if not cr[ie, j] > 0: m = "senza barra"
        elif g == "dopo":
            p = M["minuti"][ie].get(sim); a = M["aste"][ie].get(sim)
            if ca[ie - 1, j] / ca[ie - 2, j] - 1 <= -0.10: m = "201 il giorno prima"
            elif p and (a is None or abs(a / cr[ie, j] - 1) <= 0.03) and p * ca[ie, j] / cr[ie, j] / ca[ie - 1, j] - 1 <= -0.10: m = "201 alle 15:45"
        motivi.append(m)
    return casi.assign(j=J, motivo=motivi)


def conto(M, casi, prestito=0.03, scarto=0.0, solo_facili=False, interessi_netti=False):
    """casi: gamba, ie, iu, j, simbolo, priorita, anticipo (solo eseguibili). Rende la serie dei rendimenti e i conteggi."""
    K = M["K"]; n = len(K); ca = M["ca"]; cont = M["cont"].to_numpy(float); giorni = np.r_[0, np.diff(K.values).astype("timedelta64[D]").astype(int)]
    per = {}
    for r in casi.sort_values(["ie", "priorita"], ascending=[True, False], kind="stable").itertuples(index=False): per.setdefault(r.ie, []).append(r)
    cassa, E = 10000.0, 10000.0; P = []; q_spy = 0.0; ret = np.zeros(n)
    S = dict(operazioni_prima=0, operazioni_dopo=0, oltre_il_tetto=0, troppo_cari=0, gia_in_posizione=0, non_facili=0, uscite_anticipate=0, uscite_senza_barra=0,
             aste_usate=0, senza_asta_usata_la_barra=0, margine_violato=0, commissioni=0.0, tasse=0.0, prestito=0.0, debito=0.0, interessi=0.0, scarto=0.0,
             lordo_max=0.0, guadagno_prima=0.0, guadagno_dopo=0.0, guadagno_spy=0.0, corto_ottenuto=0.0, corto_voluto=0.0, giorni_con_titoli=0, lungo_medio=0.0, corto_medio=0.0)

    def spese(quote, valore, vendita):
        c = COMM * quote; t = (SEC * valore + min(FINRA * quote, 8.30)) if vendita else 0.0; s = scarto * valore
        S["commissioni"] += c; S["tasse"] += t; S["scarto"] += s
        return c + t + s

    for i in range(n):
        E0 = E
        if i:
            L = sum(p["val"] for p in P if p["lato"] > 0) + max(q_spy, 0) * M["spy_ca"][i - 1]
            C = sum(p["val"] for p in P if p["lato"] < 0) + max(-q_spy, 0) * M["spy_ca"][i - 1]
            inter = cont[i] * max(0.0, E0 - L - (C if interessi_netti else 0.0)); deb = DEBITO * giorni[i] / 360 * max(0.0, L - E0); pre = prestito * giorni[i] / 360 * C
            cassa += inter - deb - pre; S["interessi"] += inter; S["debito"] += deb; S["prestito"] += pre
            S["guadagno_spy"] += q_spy * (M["spy_ca"][i] - M["spy_ca"][i - 1])
        for p in P:
            v = ca[i, p["j"]]
            if v > 0: nuovo = p["q"] * v; S["guadagno_" + p["gamba"]] += p["lato"] * (nuovo - p["val"]); p["val"] = nuovo
        mosso = False
        for p in [p for p in P if p["iu"] <= i]:
            x = prezzo(M, i, p["j"], p["sim"], S)
            if x is None:
                S["uscite_senza_barra"] += 1; val = p["val"]; raw = p["raw"]
            else:
                raw = x[0]; val = p["q"] * x[1]; S["guadagno_" + p["gamba"]] += p["lato"] * (val - p["val"])
            cassa += p["lato"] * val - spese(val / raw, val, p["lato"] > 0); P.remove(p); mosso = True
        E = cassa + sum(p["lato"] * p["val"] for p in P) + q_spy * M["spy_ca"][i]
        quota = QUOTA * E
        for r in per.get(i, []):
            if any(p["sim"] == r.simbolo and p["gamba"] == r.gamba for p in P): S["gia_in_posizione"] += 1; continue
            lato = 1 if r.gamba == "prima" else -1
            if lato < 0 and solo_facili and r.simbolo not in M["facili"]: S["non_facili"] += 1; continue
            if sum(p["gamba"] == r.gamba for p in P) >= TETTO: S["oltre_il_tetto"] += 1; continue
            x = prezzo(M, i, r.j, r.simbolo, S)
            raw, adj = x
            quote = quota / raw
            if lato < 0:
                S["corto_voluto"] += quota; quote = np.floor(quote)
                if quote < 1: S["troppo_cari"] += 1; continue
                S["corto_ottenuto"] += quote * raw
            val = quote * raw
            cassa -= lato * val + spese(quote, val, lato < 0)
            P.append(dict(j=r.j, sim=r.simbolo, gamba=r.gamba, lato=lato, q=val / adj, val=val, iu=r.iu, raw=raw)); mosso = True
            S["operazioni_" + r.gamba] += 1; S["uscite_anticipate"] += int(r.anticipo)
        if mosso:
            lung = sum(p["val"] for p in P if p["lato"] > 0); cor = sum(p["val"] for p in P if p["lato"] < 0)
            voluto = (cor - lung) / M["spy_cr"][i]
            if voluto < 0: voluto = -np.round(-voluto)
            attuali = q_spy * M["spy_ca"][i] / M["spy_cr"][i]; d = voluto - attuali
            if abs(d) > 1e-9:
                val = abs(d) * M["spy_cr"][i]
                cassa -= d * M["spy_cr"][i] + spese(abs(d), val, d < 0); q_spy = voluto * M["spy_cr"][i] / M["spy_ca"][i]
        spy_v = q_spy * M["spy_ca"][i]
        E = cassa + sum(p["lato"] * p["val"] for p in P) + spy_v
        L = sum(p["val"] for p in P if p["lato"] > 0); C = sum(p["val"] for p in P if p["lato"] < 0)
        lordo = (L + C + abs(spy_v)) / E; S["lordo_max"] = max(S["lordo_max"], lordo)
        S["giorni_con_titoli"] += bool(P); S["lungo_medio"] += L / E / n; S["corto_medio"] += C / E / n
        minimo = 0.25 * L + 0.30 * abs(spy_v)
        for p in P:
            if p["lato"] < 0:
                q = p["val"] / p["raw"]
                minimo += max(5 * q, 0.30 * p["val"]) if p["raw"] >= 5 else max(2.5 * q, p["val"])
        if E < minimo or E <= 0: S["margine_violato"] += 1
        ret[i] = E / E0 - 1
    S["conto_finale"] = E
    return pd.Series(ret, index=K), S
