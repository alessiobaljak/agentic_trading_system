"""Prova 125: assicurazione di portafoglio a proporzione costante (CPPI e TIPP) sullo SPY, sulla serie 34 e su SSO.
Regole: REGOLE.md; letture scelte: AMBIGUITA.md. Solo dati fino al 31/12/2024. Seme 125.
Lancio dalla radice:  PYTHONDONTWRITEBYTECODE=1 python3 -m stock.ricerca.prova_125.prova
Scrive solo in stock/ricerca/prova_125/ (risultati/, varianti.csv, RISULTATI.md)."""
from __future__ import annotations

import csv
import hashlib
import json
import subprocess
import warnings
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import vault
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.dati_comuni import DATI
from stock.ricerca.prova_001 import esame as E

warnings.filterwarnings("ignore")
QUI = Path(__file__).parent
RIS = QUI / "risultati"
REGISTRO = QUI / "varianti.csv"
R = QUI.parent
SEME = 125
SC = 0.0002
DEBITO = 0.0675 / 360
BANDA = 0.10
N_MESC, BLOCCO = 200, 21
SCALA = "giorni di borsa; ordine all'apertura di t+1 con quota decisa alla chiusura di t; conto su 252 giorni"
# V: (rischio, tipo di pavimento, frazione, m, Lmax)
VARIANTI = {
    "V1": ("SPY", "anno", 0.80, 4, 2.0), "V2": ("SPY", "anno", 0.80, 6, 2.0), "V3": ("SPY", "tipp", 0.80, 4, 2.0),
    "V4": ("SPY", "anno", 0.90, 5, 2.0), "V5": ("S34", "anno", 0.80, 4, 2.0), "V6": ("SSO", "anno", 0.80, 3, 1.0),
}
DESCR = {"V1": "SPY, pavimento 80% anno, m4", "V2": "SPY, pavimento 80% anno, m6", "V3": "SPY, TIPP 80% del massimo, m4",
         "V4": "SPY, pavimento 90% anno, m5", "V5": "serie 34, pavimento 80% anno, m4", "V6": "SSO, pavimento 80% anno, m3, Lmax 1"}
COL_34 = "B premio|R=10|positivo|lungo_o_fuori"


# ------------------------------------------------------------------------------------------------ dati
def rischi_da_prezzi(d: pd.DataFrame, idx, c_adj="Adj Close", c_open="Open", c_close="Close"):
    """Notte (chiusura t-1 -> apertura t) e giorno (apertura -> chiusura) con prezzi aggiustati, sugli stessi giorni di idx."""
    C = d[c_adj].astype(float)
    O = (d[c_open] * d[c_adj] / d[c_close]).astype(float)
    Cp = C.shift(1).reindex(idx).to_numpy(float)
    O = O.reindex(idx).to_numpy(float); C = C.reindex(idx).to_numpy(float)
    ron = O / Cp - 1; rin = C / O - 1
    ron[0] = 0.0                      # il primo giorno comincia all'apertura
    manc = int(np.isnan(ron).sum() + np.isnan(rin).sum())
    return np.nan_to_num(ron), np.nan_to_num(rin), manc


def carica(fino=None, iniz="2016-01-01"):
    """Dati per le sei varianti. Ritorna dict con idx, c, gc, anni, ron/rin per SPY e SSO, serie 34, spy per il confronto."""
    y = pd.read_csv(DATI / "SPY.csv", index_col=0, parse_dates=True)
    y = vault.taglia(y)
    y = y[y.index >= iniz]
    idx = y.index
    c = contanti_giornalieri(idx).to_numpy(float)
    vault.controlla_serie(pd.Series(c, index=idx), prova=125)
    gc = np.r_[1, np.diff(idx.values).astype("timedelta64[D]").astype(int)].astype(float)
    spy_on, spy_in, m_spy = rischi_da_prezzi(y, idx)
    sso = pd.read_csv(DATI / "yahoo_SSO.csv", index_col=0, parse_dates=True)
    sso = vault.taglia(sso)
    sso_on, sso_in, m_sso = rischi_da_prezzi(sso, idx, "AdjClose")
    s34 = pd.read_csv(R / "prova_034/risultati/serie_nette.csv.gz", index_col=0, parse_dates=True)[COL_34]
    s34 = vault.taglia(s34)
    m34 = int((~idx.isin(s34.index)).sum())
    s34 = s34.reindex(idx).fillna(0.0).to_numpy(float)
    # confronto SPY: Adj Close chiusura-chiusura, il primo giorno apertura-chiusura
    cc = y["Adj Close"].astype(float).pct_change().to_numpy(float)
    cc[0] = spy_in[0]
    return {"idx": idx, "c": c, "gc": gc, "anno": idx.year.to_numpy(), "SPY": (spy_on, spy_in), "SSO": (sso_on, sso_in),
            "S34": (np.zeros(len(idx)), s34), "spy_conf": pd.Series(cc, index=idx),
            "mancanti": {"SPY": m_spy, "SSO": m_sso, "S34": m34}}


# ------------------------------------------------------------------------------------------------ motore
def cppi(ron, rin, c, gc, anno, m, lmax, frac, tipo, q_fissa=None):
    """Un conto CPPI (tipo 'anno' o 'tipp') o a quota fissa (q_fissa). Ritorna x (rendimento del conto), w (quota nel rischio dopo l'ordine),
    bloccato (il giorno è a quota zero per V <= F), tocchi (volte che il pavimento è toccato)."""
    n = len(ron)
    x = np.zeros(n); w = np.zeros(n); blocc = np.zeros(n, bool)
    V = 1.0; mass = 1.0; F = frac * V; wc = 0.0; tocchi = 0; bloccato = False
    qstar = q_fissa if q_fissa is not None else min(m * max(V - F, 0.0) / V, lmax)
    for i in range(n):
        V0 = V
        if q_fissa is not None:
            wn = qstar if (abs(qstar - wc) > BANDA or i == 0) else wc
        elif bloccato:
            wn = 0.0
        elif abs(qstar - wc) > BANDA or wc > lmax + 1e-12 or i == 0:
            wn = qstar
        else:
            wn = wc
        Vo = V0 * (1 + wc * ron[i])
        Vo -= SC * abs(wn - wc) * Vo
        wmax = max(wc, wn)
        extra = c[i] * max(0.0, 1 - wmax) - DEBITO * gc[i] * max(0.0, wmax - 1)
        Vc = Vo * (1 + wn * rin[i] + extra)
        x[i] = Vc / V0 - 1; w[i] = wn; blocc[i] = bloccato
        V = Vc
        den = 1 + wn * rin[i] + extra
        wc = wn * (1 + rin[i]) / den if den > 0 else 0.0
        if q_fissa is None:
            if tipo == "tipp":
                mass = max(mass, V); F = frac * mass
            elif i + 1 < n and anno[i + 1] != anno[i]:
                F = frac * V
            nuovo = V <= F
            if nuovo and not bloccato:
                tocchi += 1
            bloccato = nuovo
            qstar = 0.0 if bloccato else min(m * max(V - F, 0.0) / V, lmax)
    return x, w, blocc, tocchi


def misure(x, spy, c, idx):
    xs = pd.Series(x, index=idx)
    m = E.misure(xs); e = E.esame(xs, spy, contanti=pd.Series(c, index=idx))
    ms = E.misure(spy)
    crit = bool(m["annuo_composto"] > ms["annuo_composto"] and m["annuo_composto"] > 0.144
                and m["discesa_max"] >= ms["discesa_max"] and m["discesa_max"] >= -0.34)
    return {"giorni": len(x), "annuo": m["annuo_composto"], "discesa": m["discesa_max"], "sharpe": e["misure"]["sharpe"],
            "t": e["in_vigore"]["t_robusto"], "anni_neg": e["esame"]["anni_non_positivi"], "per_anno": e["per_anno_composto"],
            "p_spy": e["confronto_spy"]["probabilita_di_battere_lo_spy"], "passa": e["esame"]["passa_esame_e_confronto"],
            "motivi": e["esame"]["motivi"], "annuo_spy": ms["annuo_composto"], "discesa_spy": ms["discesa_max"],
            "criterio": crit, "conto_min": float(np.cumprod(1 + np.asarray(x)).min())}


def esegui(D, v, ron=None, rin=None):
    r, tipo, frac, m, lmax = VARIANTI[v]
    a, b = D[r]
    return cppi(a if ron is None else ron, b if rin is None else rin, D["c"], D["gc"], D["anno"], m, lmax, frac, tipo)


def mescola(D, v, rng):
    """Blocchi di 21 giorni non sovrapposti permutati (coda corta in fondo): le stesse permutazioni su notte e giorno."""
    r = VARIANTI[v][0]; a, b = D[r]; n = len(a)
    nb = n // BLOCCO
    ordine = rng.permutation(nb)
    pos = np.concatenate([np.arange(k * BLOCCO, (k + 1) * BLOCCO) for k in ordine] + [np.arange(nb * BLOCCO, n)])
    return a[pos], b[pos]


def controllo(D, v):
    rng = np.random.default_rng(SEME)
    ann, dis = [], []
    for _ in range(N_MESC):
        a, b = mescola(D, v, rng)
        x, *_ = esegui(D, v, a, b)
        eq = np.cumprod(1 + x)
        ann.append(eq[-1] ** (E.GIORNI / len(x)) - 1); dis.append(float((eq / np.maximum.accumulate(eq) - 1).min()))
    return np.array(ann), np.array(dis)


# ------------------------------------------------------------------------------------------------ registro
COL = ["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "commit", "seme", "giorni", "giorni_bloccati",
       "tocchi_pavimento", "quota_media", "annuo_conto", "discesa", "annuo_spy", "discesa_spy", "sharpe_oltre_contanti", "t_robusto",
       "anni_non_positivi", "prob_batte_spy", "criterio_proprietario", "esame", "controllo_blocchi", "esito", "note"]


def commit():
    c = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=QUI).stdout.strip()
    return f"{c} (REGOLE ae91471; codice non committato)"


def registra(r):
    nuovo = not REGISTRO.exists()
    with REGISTRO.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COL)
        if nuovo:
            w.writeheader()
        w.writerow({k: r.get(k, "") for k in COL})


def riga(v, par, giorni, m, bloc, toc, qm, ctrl, esito, note):
    return {"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 125, "variante": v,
            "parametri": json.dumps(par, sort_keys=True, default=str),
            "impronta_parametri": hashlib.sha1(json.dumps(par, sort_keys=True, default=str).encode()).hexdigest()[:10],
            "scala_di_tempo": SCALA, "commit": commit(), "seme": SEME, "giorni": giorni, "giorni_bloccati": bloc, "tocchi_pavimento": toc,
            "quota_media": qm, "annuo_conto": round(m["annuo"], 5) if m else "", "discesa": round(m["discesa"], 5) if m else "",
            "annuo_spy": round(m["annuo_spy"], 5) if m else "", "discesa_spy": round(m["discesa_spy"], 5) if m else "",
            "sharpe_oltre_contanti": round(m["sharpe"], 3) if m else "", "t_robusto": round(m["t"], 2) if m else "",
            "anni_non_positivi": ",".join(map(str, m["anni_neg"])) if m else "", "prob_batte_spy": round(m["p_spy"], 3) if m else "",
            "criterio_proprietario": m["criterio"] if m else "", "esame": m["passa"] if m else "", "controllo_blocchi": ctrl,
            "esito": esito, "note": note}


# ------------------------------------------------------------------------------------------------ main
def main():
    RIS.mkdir(exist_ok=True)
    D = carica()
    idx, c, spy = D["idx"], D["c"], D["spy_conf"]
    vault.controlla_serie(spy, prova=125)
    out, serie = [], {}
    for v, (r, tipo, frac, m, lmax) in VARIANTI.items():
        par = {"rischio": r, "pavimento": tipo, "frazione": frac, "m": m, "lmax": lmax, "banda": BANDA, "scarto": SC, "debito": DEBITO}
        try:
            x, w, bl, toc = esegui(D, v)
            ms = misure(x, spy, c, idx)
            ann, dis = controllo(D, v)
            p95a, p95d = float(np.percentile(ann, 95)), float(np.percentile(dis, 95))
            rango_a = float((ann < ms["annuo"]).mean()); rango_d = float((dis < ms["discesa"]).mean())
            ctrl = bool(ms["annuo"] > p95a and ms["discesa"] > p95d)
            serie[v] = pd.Series(x, index=idx)
            rr = {"variante": v, "descr": DESCR[v], **{k: ms[k] for k in ("annuo", "discesa", "sharpe", "t", "anni_neg", "p_spy", "passa", "criterio", "annuo_spy", "discesa_spy", "conto_min", "motivi")},
                  "giorni": len(x), "bloccati": int(bl.sum()), "a_zero": int((w == 0).sum()), "tocchi": toc, "quota_media": float(w.mean()),
                  "p95_annuo_mesc": p95a, "p95_discesa_mesc": p95d, "rango_annuo": rango_a, "rango_discesa": rango_d, "controllo": ctrl,
                  "per_anno": ms["per_anno"], "mancanti": D["mancanti"][r]}
            out.append(rr)
            registra(riga(v, par, len(x), ms, int(bl.sum()), toc, round(float(w.mean()), 4), ctrl, "ok",
                          f"{DESCR[v]}; a quota zero {int((w==0).sum())}; rango annuo {rango_a:.2f} discesa {rango_d:.2f}; giorni mancanti {D['mancanti'][r]}"))
        except Exception as e:                                 # variante fallita: si registra lo stesso
            registra(riga(v, par, 0, None, "", "", "", "", f"ERRORE {type(e).__name__}", str(e)[:200]))
            raise
    # accanto (non varianti)
    acc = []
    on, inn = D["SPY"]
    for nome, q in (("leva_fissa_1,5", 1.5), ("leva_fissa_2", 2.0)):
        x, w, bl, toc = cppi(on, inn, c, D["gc"], D["anno"], 0, 2.0, 0.0, "anno", q_fissa=q)
        ms = misure(x, spy, c, idx); serie[nome] = pd.Series(x, index=idx)
        acc.append({"variante": nome, **{k: ms[k] for k in ("annuo", "discesa", "sharpe", "t", "anni_neg", "p_spy", "criterio")}, "quota_media": float(w.mean())})
        registra(riga(nome, {"q_fissa": q, "banda": BANDA}, len(x), ms, 0, 0, round(float(w.mean()), 4), "", "ok", "accanto, non variante"))
    ms = misure(spy.to_numpy(float), spy, c, idx); serie["SPY_tenuto"] = spy
    acc.append({"variante": "SPY_tenuto", **{k: ms[k] for k in ("annuo", "discesa", "sharpe", "t", "anni_neg", "p_spy", "criterio")}, "quota_media": 1.0})
    registra(riga("SPY_tenuto", {}, len(spy), ms, 0, 0, 1.0, "", "ok", "accanto, non variante (senza costi)"))
    d118 = pd.read_csv(R / "prova_118/varianti.csv")
    d118 = d118[d118["variante"].isin(["base1_A", "base1_C", "base2_A", "base2_C"])]
    d118 = d118.drop_duplicates("variante", keep="first")
    pd.DataFrame(out).to_csv(RIS / "riepilogo.csv", index=False)
    pd.DataFrame(acc).to_csv(RIS / "accanto.csv", index=False)
    d118[["variante", "giorni", "sharpe_oltre_contanti", "annuo_sul_conto", "note"]].to_csv(RIS / "accanto_118_riportato.csv", index=False)
    pd.DataFrame(serie).to_csv(RIS / "rendimenti_giornalieri.csv")
    (RIS / "riepilogo.json").write_text(json.dumps(out, indent=1, default=str), encoding="utf-8")
    sp = pd.DataFrame(acc).set_index("variante").loc["SPY_tenuto"]
    L = []
    for r in out:
        L.append(f"{r['variante']} annuo {r['annuo']*100:+.1f}% disc {r['discesa']*100:.1f}% Sh {r['sharpe']:.2f} t {r['t']:.2f} negativi {r['anni_neg']} "
                 f"bloc {r['bloccati']} tocchi {r['tocchi']} crit {r['criterio']} esame {r['passa']} ctrl {r['controllo']}")
    L.append(f"SPY annuo {sp['annuo']*100:+.1f}% disc {sp['discesa']*100:.1f}%")
    print("\n".join(L))


if __name__ == "__main__":
    main()
