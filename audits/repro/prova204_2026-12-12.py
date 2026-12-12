"""Audit della prova 204 (miscela F5 + tendenza solo in acquisto della 184, 80/20 e 65/35, ribilanciata il lunedi'), 12 dicembre 2026.

Solo periodo di sviluppo (fino al 31 dicembre 2024): ogni dato passa da `research/src/vault.py` (`pannello_sviluppo`, `ore_sviluppo`);
nessuna riga del periodo chiuso viene letta o stampata. Le funzioni delle prove si importano e si chiamano senza il loro `main`
(voce 11 del catalogo): nessun file fuori da `audits/` viene scritto.

Uso (dalla radice del repository):
  python3 -I audits/repro/prova204_2026-12-12.py <parte> [--cache <cartella>]
Parti:
  serie      rifa' la miscela dalle due serie salvate e le misure di risultati.json (confronto numero per numero)
  esame      rifa' l'esame com'e' nel codice (mazzo di oggi) e con le varianti: senza "204 F5" fra le nuove, senza 204 nel mazzo
  composto   settimana della 184 come somma dei giorni contro il composto dei giorni; miscela rifatta col composto
  costi      F5 a mercato (netto_mercato) e tendenza a limite; costo del ribilanciamento fra le due parti
  sensi      pesi di F5 da 0,60 a 1,00 (+-10% e +-20% di 0,80), condizioni scritte; t della differenza di Sharpe; anni
  misure     concentrazione (5 settimane e 3 mesi migliori), clima di Bitcoin, discesa e durata, esposizione
  rifai184   ricalcola la 184 A con il suo codice sul pannello di sviluppo e confronta giorni e settimane salvati
  dati       buchi, doppioni, volumi nulli, funding dei giorni tenuti dalla 184 A; uscite forzate dalla candela mancante
  minimi     la parte di tendenza a 1.000 USDT (20%): posizioni e ordini sotto i minimi veri (filtri_conto_vero.json)
  garanzia   esposizione lorda della miscela su un conto, compensazione fra le due parti sulla stessa moneta, perdita peggiore
  rifai186   ricalcola il riferimento F5 della 186 (ordini limite con le candele orarie di sviluppo) e confronta
  taglio186  prova del taglio sui pesi di F5 (10 lunedi' col pannello fermo alla domenica piu' l'apertura del lunedi')
  banale     la stessa miscela con Bitcoin sempre comprato e con le 20 monete sempre dentro; guadagno proprio della tendenza
  pari       «a pari esposizione»: miscela alla volatilita' e al lordo di F5, F5 alla volatilita' della miscela
Ordine: rifai184 e rifai186 prima (cache dei pesi), poi le altre.
Esiti: `audits/repro/prova204_2026-12-12_esito_<parte>.json`.
"""
from __future__ import annotations

import argparse
import json
import math
import pickle
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

QUI = Path(__file__).resolve().parent
RADICE = QUI.parents[1]
sys.path.insert(0, str(RADICE))
ARG = argparse.ArgumentParser()
ARG.add_argument("parte")
ARG.add_argument("--cache", default="/tmp/claude-0/-home-user-agentic-trading-system/9da12ffe-13c5-5904-8f7e-5ce576103042/scratchpad/cache_prova204")
A = ARG.parse_args()
CACHE = Path(A.cache)
CACHE.mkdir(parents=True, exist_ok=True)
assert "research/data" not in str(CACHE.resolve())

from research.programma6 import asticella as ast  # noqa: E402
from research.programma6 import terza as te  # noqa: E402
from research.src import vault  # noqa: E402

P7 = RADICE / "research/programma7"
F186 = P7 / "risultati_centottantaseiesima" / "settimane_riferimento.csv.gz"
F184 = P7 / "risultati_centottantaquattresima" / "settimane_A.csv.gz"
G184 = P7 / "risultati_centottantaquattresima" / "giorni_A.csv.gz"
L184 = P7 / "risultati_centottantaquattresima" / "settimane_A_limite.csv.gz"
R204 = P7 / "risultati_duecentoquattresima"
ULTIMO = vault.GIORNO_FINE - 6
FILTRI = RADICE / "bot/portafoglio/filtri_conto_vero.json"


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def salva(parte: str, out: dict) -> None:
    f = QUI / f"prova204_2026-12-12_esito_{parte}.json"
    f.write_text(json.dumps(out, indent=1, ensure_ascii=False, default=lambda o: o.item() if hasattr(o, "item") else str(o)))
    log("scritto", f.name)


def data(g: int) -> str:
    return str(pd.Timestamp("1970-01-01") + pd.Timedelta(days=int(g)))[:10]


def leggi() -> tuple:
    f5d = pd.read_csv(F186, index_col=0)
    f5 = f5d["netto"]
    tr = pd.read_csv(F184, index_col=0)["netto"]
    f5, f5d, tr = f5[f5.index <= ULTIMO], f5d[f5d.index <= ULTIMO], tr[tr.index <= ULTIMO]
    assert f5.index.equals(tr.index)
    vault.controlla_serie(f5, "settimane")
    vault.controlla_serie(tr, "settimane")
    return f5, tr, f5d


def misure(x: pd.Series) -> dict:
    v = x.to_numpy(float)
    eq = np.concatenate([[1.0], np.cumprod(1 + v)])
    comp = float(eq[-1] - 1)
    n = te.numeri_settimana(x)
    dd = eq / np.maximum.accumulate(eq) - 1
    # durata della discesa piu' lunga (settimane sotto il massimo precedente)
    sotto, lunga, cur = dd < -1e-12, 0, 0
    for s in sotto:
        cur = cur + 1 if s else 0
        lunga = max(lunga, cur)
    neg = v[v < 0]
    sortino = float(v.mean() / math.sqrt((np.minimum(v, 0) ** 2).mean()) * math.sqrt(52)) if len(neg) else float("nan")
    return {"settimane": len(v), "rendimento_composto": comp, "annuo_composto": float((1 + comp) ** (52 / len(v)) - 1),
            "discesa_max": float(dd.min()), "durata_discesa_max_settimane": int(lunga), "sharpe_52": n["sharpe"], "sortino_52": sortino,
            "per_anno_composto": ast.per_anno_composto(x), "per_anno_somma52": ast.per_anno(x), "settimane_positive": float((v > 0).mean())}


def bitcoin() -> pd.Series:
    p = vault.pannello_sviluppo()
    col = list(p["simboli"]).index("BTCUSDT")
    c = p["close"][:, col]
    t0 = int(p["t0"])
    f5, _, _ = leggi()
    return pd.Series([c[d + 6 - t0] / c[d - 1 - t0] - 1 for d in f5.index], index=f5.index)


def tabella(s: pd.Series, mov: pd.Series) -> dict:
    gr = {"rialzo_oltre_5": mov > 0.05, "ribasso_oltre_5": mov < -0.05, "altre": (mov >= -0.05) & (mov <= 0.05)}
    return {g: {"settimane": int(m.sum()), "guadagno_medio": float(s[m].mean()), "quota_positive": float((s[m] > 0).mean())} for g, m in gr.items()}


def condizioni(m: dict, mf: dict, t: dict, tf: dict) -> dict:
    c = {"sharpe_sopra_di_0_10": m["sharpe_52"] - mf["sharpe_52"] >= 0.10, "discesa_non_piu_profonda": m["discesa_max"] >= mf["discesa_max"],
         "rialzo_oltre_5_sale": t["rialzo_oltre_5"]["guadagno_medio"] > tf["rialzo_oltre_5"]["guadagno_medio"],
         "annuo_almeno_80_per_cento": m["annuo_composto"] >= 0.8 * mf["annuo_composto"]}
    c["promettente"] = all(c.values())
    c["delta_sharpe"] = m["sharpe_52"] - mf["sharpe_52"]
    c["quota_annuo"] = m["annuo_composto"] / mf["annuo_composto"]
    return c


# --------------------------------------------------------------------------------------------------------------------------------
def p_serie() -> None:
    f5, tr, _ = leggi()
    pub = json.loads((R204 / "risultati.json").read_text())
    mov = bitcoin()
    out = {"settimane": len(f5), "primo": data(f5.index[0]), "ultimo_lunedi": data(f5.index[-1]), "ultimo_giorno": data(f5.index[-1] + 6),
           "indice_lunedi": bool((f5.index % 7 == 4).all()), "doppioni": int(f5.index.duplicated().sum()),
           "settimane_mancanti": int(((np.diff(f5.index) != 7)).sum())}
    ser = {"F5": f5, "A": 0.8 * f5 + 0.2 * tr, "B": 0.65 * f5 + 0.35 * tr, "tendenza": tr}
    for n in ("A", "B"):
        sal = pd.read_csv(R204 / f"settimane_{n}.csv.gz", index_col=0)["netto"]
        out[f"diff_max_salvata_{n}"] = float((sal - ser[n]).abs().max())
    mis = {n: misure(s) for n, s in ser.items()}
    tab = {n: tabella(s, mov) for n, s in ser.items()}
    out["misure"] = mis
    out["tabella_bitcoin"] = tab
    out["condizioni"] = {n: condizioni(mis[n], mis["F5"], tab[n], tab["F5"]) for n in ("A", "B")}
    diffs = {}
    for n in ("F5", "A", "B"):
        for k in ("rendimento_composto", "annuo_composto", "discesa_max", "sharpe_52"):
            diffs[f"{n}.{k}"] = abs(mis[n][k] - pub["misure"][n][k])
        for g in ("rialzo_oltre_5", "ribasso_oltre_5", "altre"):
            diffs[f"{n}.{g}"] = abs(tab[n][g]["guadagno_medio"] - pub["tabella_bitcoin"][n][g]["guadagno_medio"])
    out["diff_max_con_pubblicato"] = max(diffs.values())
    out["correlazione_F5_tendenza"] = float(np.corrcoef(f5, tr)[0, 1])
    out["correlazione_F5_bitcoin"] = float(np.corrcoef(f5, mov)[0, 1])
    out["correlazione_tendenza_bitcoin"] = float(np.corrcoef(tr, mov)[0, 1])
    salva("serie", out)
    log("diff max", out["diff_max_con_pubblicato"], "salvate", out["diff_max_salvata_A"], out["diff_max_salvata_B"])
    for n in ser:
        m = mis[n]
        log(n, f"annuo {m['annuo_composto']:+.4f} sharpe {m['sharpe_52']:.4f} disc {m['discesa_max']:.4f} durata {m['durata_discesa_max_settimane']}")
    log(out["condizioni"])


def p_esame() -> None:
    f5, tr, _ = leggi()
    ser = {"F5": f5, "A": 0.8 * f5 + 0.2 * tr, "B": 0.65 * f5 + 0.35 * tr}
    info = {n: misure(s) for n, s in ser.items()}
    serie_m, soli = ast.mazzo(None)
    serie_m = {k: s[s.index <= ULTIMO] for k, s in serie_m.items()}
    out = {"nel_mazzo_di_oggi_204": [k for k in serie_m if k.startswith("204")],
           "nel_mazzo_186": [k for k in serie_m if k.startswith("186")], "nel_mazzo_184": [k for k in serie_m if k.startswith("184")],
           "nel_mazzo_F5": [k for k in serie_m if "F5" in k]}

    def cand(nomi):
        return {f"204 {n}": {**te.numeri_settimana(ser[n]), "annuo": info[n]["annuo_composto"], "per_anno": info[n]["per_anno_composto"]} for n in nomi}

    def riass(ex, nomi):
        r = {"famiglie": ex["in_vigore"]["famiglie"], "in_v": ex["in_vigore"]["in_v"], "dev_v": ex["in_vigore"]["deviazione_v"], "serie": ex["in_vigore"]["serie"]}
        for n in nomi:
            c = ex["candidate"][f"204 {n}"]
            iv = c["in_vigore"]
            r[n] = {"p": iv["probabilita"], "t": iv["t"], "eff": iv["settimane_efficaci"], "esito": iv["esito"], "gruppo_n": len(c["gruppo"]),
                    "gruppo_primi": c["gruppo"][:8], "p_regola_prima": c["non_ufficiali"]["regola_fino_al_27_novembre"]["probabilita"]}
        return r

    # 1) come il codice: nuove = F5, A, B
    ex = ast.esame({f"204 {n}": s for n, s in ser.items()}, cand(("F5", "A", "B")), base=(serie_m, soli))
    out["come_il_codice"] = riass(ex, ("F5", "A", "B"))
    pub = json.loads((R204 / "risultati.json").read_text())["esame"]
    out["pubblicato"] = {n: {"p": pub[n]["probabilita"], "t": pub[n]["t"]} for n in ("F5", "A", "B")}
    # 2) senza la copia di F5 fra le nuove
    ex2 = ast.esame({f"204 {n}": ser[n] for n in ("A", "B")}, cand(("A", "B")), base=(serie_m, soli))
    out["senza_204_F5"] = riass(ex2, ("A", "B"))
    # 3) mazzo senza le 204 lette dai file (come prima della modifica di asticella nello stesso commit)
    base3 = {k: s for k, s in serie_m.items() if not k.startswith("204")}
    ex3 = ast.esame({f"204 {n}": s for n, s in ser.items()}, cand(("F5", "A", "B")), base=(base3, soli))
    out["mazzo_senza_204_poi_nuove"] = riass(ex3, ("F5", "A", "B"))
    # 4) mazzo tagliato alla prova 186 (mazzo di quando F5 ... solo confronto) e alla 24 (scelta di F5): solo F5 e A
    for fino in (24, 56):
        sm, so = ast.mazzo(None, fino_alla=fino)
        sm = {k: s[s.index <= ULTIMO] for k, s in sm.items()}
        e4 = ast.esame({f"204 {n}": ser[n] for n in ("F5", "A")}, cand(("F5", "A")), base=(sm, so))
        out[f"mazzo_fino_alla_{fino}"] = riass(e4, ("F5", "A"))
    salva("esame", out)
    for k in ("come_il_codice", "senza_204_F5", "mazzo_senza_204_poi_nuove", "mazzo_fino_alla_24", "mazzo_fino_alla_56"):
        r = out[k]
        log(k, "N", r["famiglie"], {n: (round(r[n]["p"], 4), round(r[n]["t"], 3)) for n in ("F5", "A", "B") if n in r})
    log("pubblicato", out["pubblicato"])


def p_composto() -> None:
    f5, tr, _ = leggi()
    g = pd.read_csv(G184, index_col=0)
    vault.controlla_serie(g["netto"], "giorni")
    lun = ast._lunedi(g.index)
    somma = g["netto"].groupby(lun).sum()
    comp = (1 + g["netto"]).groupby(lun).prod() - 1
    n = g["netto"].groupby(lun).size()
    ok = (n == 7) & (somma.index >= f5.index[0]) & (somma.index <= ULTIMO)
    somma, comp = somma[ok], comp[ok]
    assert somma.index.equals(tr.index)
    out = {"diff_somma_contro_salvata": float((somma - tr).abs().max()),
           "composto_giorni_tutti": float((1 + g["netto"]).prod() - 1),
           "giorni_prima_del_primo_lunedi": [data(x) for x in g.index[g.index < f5.index[0]]],
           "composto_giorni_prima_del_primo_lunedi": float((1 + g["netto"][g.index < f5.index[0]]).prod() - 1),
           "composto_giorni_dopo_ultima_settimana": float((1 + g["netto"][g.index > ULTIMO + 6]).prod() - 1),
           "composto_settimane_somma": float((1 + tr).prod() - 1), "composto_settimane_composte": float((1 + comp).prod() - 1),
           "media_differenza_settimanale_comp_meno_somma": float((comp - tr).mean()),
           "settimane_comp_sopra_somma": float((comp > tr).mean()), "diff_settimanale_max": float((comp - tr).abs().max())}
    mov = bitcoin()
    ser = {"F5": f5, "A_somma": 0.8 * f5 + 0.2 * tr, "A_composto": 0.8 * f5 + 0.2 * comp, "B_composto": 0.65 * f5 + 0.35 * comp,
           "tendenza_composta": comp}
    mis = {k: misure(s) for k, s in ser.items()}
    tab = {k: tabella(s, mov) for k, s in ser.items()}
    out["misure"] = mis
    out["condizioni_A_composto"] = condizioni(mis["A_composto"], mis["F5"], tab["A_composto"], tab["F5"])
    out["condizioni_B_composto"] = condizioni(mis["B_composto"], mis["F5"], tab["B_composto"], tab["F5"])
    salva("composto", out)
    log({k: out[k] for k in list(out)[:10]})
    for k, m in mis.items():
        log(k, f"annuo {m['annuo_composto']:+.4f} sharpe {m['sharpe_52']:.4f} disc {m['discesa_max']:.4f}")
    log("A composto", out["condizioni_A_composto"])


def p_costi() -> None:
    f5, tr, f5d = leggi()
    trl = pd.read_csv(L184, index_col=0)["netto"]
    trl = trl[trl.index <= ULTIMO]
    g = pd.read_csv(G184, index_col=0)
    mov = bitcoin()
    f5m = f5d["netto_mercato"]
    out = {"F5_spese_limite_anno": float(f5d["spese"].mean() * 52), "F5_spese_mercato_anno": float(f5d["spese_mercato"].mean() * 52),
           "F5_giro_medio": float(f5d["giro"].mean()), "F5_lordo_esposizione_media_somma_pesi": None,
           "tendenza_spese_anno": float(g["spese"].sum() / 4), "tendenza_spese_limite_anno": float(g["spese_limite"].sum() / 4),
           "tendenza_funding_anno": float(g["funding"].sum() / 4), "tendenza_lordo_anno": float(g["lordo"].sum() / 4),
           "tendenza_esposizione_media": float(g["esposizione"].mean()), "tendenza_giro_medio_giorno": float(g["giro"].mean())}
    casi = {"F5_limite": f5, "F5_mercato": f5m,
            "A_F5limite_TRmercato(pubblicato)": 0.8 * f5 + 0.2 * tr, "A_F5mercato_TRmercato": 0.8 * f5m + 0.2 * tr,
            "A_F5limite_TRlimite": 0.8 * f5 + 0.2 * trl}
    mis = {k: misure(s) for k, s in casi.items()}
    tab = {k: tabella(s, mov) for k, s in casi.items()}
    out["misure"] = {k: {kk: m[kk] for kk in ("annuo_composto", "sharpe_52", "discesa_max", "per_anno_composto")} for k, m in mis.items()}
    out["condizioni_A_tutto_a_mercato_contro_F5_mercato"] = condizioni(mis["A_F5mercato_TRmercato"], mis["F5_mercato"], tab["A_F5mercato_TRmercato"], tab["F5_mercato"])
    out["condizioni_A_tutto_a_mercato_contro_F5_limite"] = condizioni(mis["A_F5mercato_TRmercato"], mis["F5_limite"], tab["A_F5mercato_TRmercato"], tab["F5_limite"])
    # costo del ribilanciamento fra le due parti: al lunedi' la parte di F5 passa da w(1+rF)/(1+rM) a w (e la tendenza al resto);
    # ogni unita' di capitale spostata cambia i nozionali di F5 per la sua esposizione lorda (somma |pesi|, giro) e della tendenza per la
    # sua esposizione del lunedi'. Costo a mercato (0,05% + scarto 0,02%) e, per F5, a limite (0,02% + 0,02%).
    lordo_f5 = None
    try:
        W = pickle.loads((CACHE / "W5_rif.pkl").read_bytes())
        lordo_f5 = pd.Series(np.abs(W).sum(axis=1), index=f5.index)
    except Exception:  # noqa: BLE001
        lordo_f5 = pd.Series(2.0, index=f5.index)
    esp_tr = g["esposizione"].reindex(f5.index).fillna(g["esposizione"].mean())
    res = {}
    for nome, w in (("A", 0.8), ("B", 0.65)):
        rM = w * f5 + (1 - w) * tr
        quota_f5_fine = w * (1 + f5) / (1 + rM)
        spost = (quota_f5_fine - w).abs()                    # frazione del capitale spostata a fine settimana
        sp_merc = spost * (lordo_f5.shift(-1).fillna(2.0) * 0.0007 + esp_tr.shift(-1).fillna(esp_tr.mean()) * 0.0007)
        sp_lim = spost * (lordo_f5.shift(-1).fillna(2.0) * 0.0004 + esp_tr.shift(-1).fillna(esp_tr.mean()) * 0.0007)
        rMc = rM - sp_merc
        m0, m1 = misure(rM), misure(rMc)
        res[nome] = {"spostamento_medio_settimana": float(spost.mean()), "spostamento_massimo": float(spost.max()),
                     "costo_anno_mercato": float(sp_merc.mean() * 52), "costo_anno_F5limite": float(sp_lim.mean() * 52),
                     "sharpe_senza": m0["sharpe_52"], "sharpe_con_costo_mercato": m1["sharpe_52"], "annuo_senza": m0["annuo_composto"],
                     "annuo_con": m1["annuo_composto"]}
    out["ribilanciamento"] = res
    out["lordo_F5_dalla_cache"] = lordo_f5 is not None and not (lordo_f5 == 2.0).all()
    salva("costi", out)
    for k, m in out["misure"].items():
        log(k, f"annuo {m['annuo_composto']:+.4f} sharpe {m['sharpe_52']:.4f} disc {m['discesa_max']:.4f}")
    log("mercato contro mercato", out["condizioni_A_tutto_a_mercato_contro_F5_mercato"])
    log("ribilanciamento", res)


def nw_t(x: np.ndarray, ritardi: int = 4) -> float:
    x = np.asarray(x, float)
    n = len(x)
    m = x.mean()
    d = x - m
    v = d @ d / n
    for k in range(1, ritardi + 1):
        v += 2 * (1 - k / (ritardi + 1)) * (d[k:] @ d[:-k]) / n
    return float(m / math.sqrt(v / n))


def p_sensi() -> None:
    f5, tr, _ = leggi()
    mov = bitcoin()
    mf = misure(f5)
    tf = tabella(f5, mov)
    out = {"pesi": {}}
    for w in (0.60, 0.64, 0.65, 0.70, 0.72, 0.75, 0.80, 0.85, 0.88, 0.90, 0.95, 0.96, 1.0):
        s = w * f5 + (1 - w) * tr
        m = misure(s)
        t = tabella(s, mov)
        out["pesi"][f"{w:.2f}"] = {"sharpe": m["sharpe_52"], "annuo": m["annuo_composto"], "discesa": m["discesa_max"],
                                   "rialzo": t["rialzo_oltre_5"]["guadagno_medio"], "ribasso": t["ribasso_oltre_5"]["guadagno_medio"],
                                   "anni": m["per_anno_composto"], **condizioni(m, mf, t, tf)}
    # Sharpe migliore possibile col senno di poi
    ws = np.linspace(0, 1, 101)
    sh = [te.numeri_settimana(w * f5 + (1 - w) * tr)["sharpe"] for w in ws]
    out["peso_F5_con_sharpe_massimo"] = float(ws[int(np.argmax(sh))])
    out["sharpe_massimo"] = float(max(sh))
    # la differenza di Sharpe: miscela A contro F5. Rapporto di valutazione della tendenza rispetto a F5 (alfa / errore della regressione)
    x, y = f5.to_numpy(), tr.to_numpy()
    b = np.cov(y, x, ddof=1)[0, 1] / np.var(x, ddof=1)
    e = y - b * x
    alfa = e.mean()
    out["beta_tendenza_su_F5"] = float(b)
    out["rapporto_di_valutazione_annuo"] = float(alfa / e.std(ddof=1) * math.sqrt(52))
    out["t_alfa_semplice"] = float(alfa / (e.std(ddof=1) / math.sqrt(len(e))))
    out["t_alfa_newey_west_4"] = nw_t(e, 4)
    # bootstrap a blocchi (8 settimane) della differenza di Sharpe A - F5
    rng = np.random.default_rng(204)
    A_ = (0.8 * f5 + 0.2 * tr).to_numpy()
    n = len(x)
    diffs = []
    for _ in range(4000):
        idx = []
        while len(idx) < n:
            s0 = int(rng.integers(0, n))
            idx.extend([(s0 + k) % n for k in range(8)])
        idx = np.array(idx[:n])
        a_, f_ = A_[idx], x[idx]
        diffs.append(a_.mean() / a_.std(ddof=1) * math.sqrt(52) - f_.mean() / f_.std(ddof=1) * math.sqrt(52))
    diffs = np.array(diffs)
    out["bootstrap_blocchi_8"] = {"media": float(diffs.mean()), "quota_sotto_0": float((diffs < 0).mean()),
                                  "quota_sotto_0_10": float((diffs < 0.10).mean()), "p5": float(np.percentile(diffs, 5)), "p95": float(np.percentile(diffs, 95))}
    # per anno: Sharpe di F5 e di A
    anni = pd.to_datetime(f5.index.to_numpy() * 86400, unit="s").year
    pa = {}
    for a in sorted(set(anni)):
        m_ = anni == a
        fa, aa = f5[m_], (0.8 * f5 + 0.2 * tr)[m_]
        pa[int(a)] = {"sharpe_F5": te.numeri_settimana(fa)["sharpe"], "sharpe_A": te.numeri_settimana(aa)["sharpe"],
                      "corr_F5_tendenza": float(np.corrcoef(fa, tr[m_])[0, 1]), "tendenza_composto": float((1 + tr[m_]).prod() - 1)}
    out["per_anno"] = pa
    # senza il 2021 (l'anno di F5 piu' forte)
    m_ = anni >= 2022
    out["dal_2022"] = {"sharpe_F5": te.numeri_settimana(f5[m_])["sharpe"], "sharpe_A": te.numeri_settimana((0.8 * f5 + 0.2 * tr)[m_])["sharpe"]}
    salva("sensi", out)
    for w, r in out["pesi"].items():
        log(w, f"sh {r['sharpe']:.3f} d {r['delta_sharpe']:+.3f} annuo {r['annuo']:+.3f} q {r['quota_annuo']:.3f} disc {r['discesa']:.3f} rialzo {r['rialzo']:+.4f} prom {r['promettente']}")
    log({k: out[k] for k in ("peso_F5_con_sharpe_massimo", "sharpe_massimo", "beta_tendenza_su_F5", "rapporto_di_valutazione_annuo", "t_alfa_semplice", "t_alfa_newey_west_4")})
    log(out["bootstrap_blocchi_8"])
    log(out["per_anno"], out["dal_2022"])


def p_misure() -> None:
    f5, tr, f5d = leggi()
    mov = bitcoin()
    ser = {"F5": f5, "A": 0.8 * f5 + 0.2 * tr, "tendenza": tr}
    out = {}
    for n, s in ser.items():
        v = s.to_numpy()
        lr = np.log1p(v)
        tot = lr.sum()
        top5 = np.sort(lr)[-5:].sum()
        mesi = pd.Series(lr, index=pd.to_datetime(s.index.to_numpy() * 86400, unit="s")).groupby(lambda d: (d.year, d.month)).sum()
        top3m = mesi.sort_values().iloc[-3:]
        out[n] = {"quota_log_5_settimane_migliori": float(top5 / tot), "quota_log_3_mesi_migliori": float(top3m.sum() / tot),
                  "mesi_migliori": [f"{a}-{m:02d}" for a, m in top3m.index], "composto_senza_5_migliori": float(np.exp(tot - top5) - 1),
                  "settimana_peggiore": float(v.min()), "settimana_peggiore_lunedi": data(s.index[int(np.argmin(v))]),
                  "settimana_migliore": float(v.max())}
    # clima: Bitcoin sulle 13 settimane prima del lunedi' (rialzo > +15%, ribasso < -15%, laterale), definizione dell'audit
    p = vault.pannello_sviluppo()
    col = list(p["simboli"]).index("BTCUSDT")
    c = p["close"][:, col]
    t0 = int(p["t0"])
    m13 = pd.Series([c[d - 1 - t0] / c[d - 1 - 91 - t0] - 1 for d in f5.index], index=f5.index)
    clima = pd.Series(np.where(m13 > 0.15, "rialzo", np.where(m13 < -0.15, "ribasso", "laterale")), index=f5.index)
    out["clima_def"] = "Bitcoin dalla domenica di 13 settimane prima alla domenica prima del lunedi': rialzo > +15%, ribasso < -15%"
    out["clima"] = {}
    for k in ("rialzo", "ribasso", "laterale"):
        m_ = clima == k
        out["clima"][k] = {"settimane": int(m_.sum())}
        for n, s in ser.items():
            out["clima"][k][n] = {"media_52": float(s[m_].mean() * 52), "sharpe": te.numeri_settimana(s[m_])["sharpe"] if m_.sum() > 3 else None}
    # esposizione: F5 (giro e monete dalla serie) e tendenza (giorni)
    g = pd.read_csv(G184, index_col=0)
    out["tendenza_esposizione"] = {"media": float(g["esposizione"].mean()), "quota_giorni_in_contanti": float((g["esposizione"] < 1e-12).mean()),
                                   "massima": float(g["esposizione"].max()), "monete_medie": float(g["monete"].mean())}
    out["F5_monete_medie"] = float(f5d["monete"].mean())
    salva("misure", out)
    log(json.dumps(out, default=str)[:1500])


def p_rifai184() -> None:
    from research.programma7 import centottantaquattresima as c184
    pan = vault.pannello_sviluppo()
    assert pan["t0"] + pan["close"].shape[0] - 1 == vault.GIORNO_FINE
    lung, cor = c184.stati(pan)
    U, sigma = c184.universo_e_sigma(pan)
    r0 = c184.INIZIO - pan["t0"]
    W = c184.pesi(pan, lung, cor, U, sigma, False)
    d = c184.conto(pan, W, r0)
    s = c184.settimane(d)
    g = pd.read_csv(G184, index_col=0)
    tr = pd.read_csv(F184, index_col=0)["netto"]
    out = {"diff_giorni_netto_max": float((d["netto"] - g["netto"]).abs().max()), "diff_settimane_max": float((s - tr).abs().max()),
           "giorni": len(d), "settimane": len(s)}
    (CACHE / "W184.pkl").write_bytes(pickle.dumps({"W": W, "t0": int(pan["t0"]), "r0": int(r0), "simboli": list(pan["simboli"]), "U": U}))
    # sguardo nel futuro: il segnale del giorno t con le chiusure tagliate a t (prova del taglio) per 12 giorni a caso
    rng = np.random.default_rng(184)
    T = pan["close"].shape[0]
    giorni = sorted(rng.choice(np.arange(r0 + 30, T - 2), 12, replace=False).tolist())
    diffs = []
    for t in giorni:
        p2 = {k: (v[: t + 2].copy() if isinstance(v, np.ndarray) and v.ndim >= 1 and v.shape[0] == T else v) for k, v in pan.items()}
        # dopo t: tutto mancante tranne l'apertura di t+1 (serve solo per sapere se la candela del giorno dopo esiste)
        for k in ("close", "high", "low", "quote_volume", "funding"):
            if k in p2:
                p2[k][t + 1:] = np.nan if k != "funding" else 0.0
        l2, c2 = c184.stati(p2)
        U2, s2 = c184.universo_e_sigma(p2)
        W2 = c184.pesi(p2, l2, c2, U2, s2, False)
        diffs.append(float(np.abs(W2[t] - W[t]).max()))
    out["taglio_giorni"] = [data(pan["t0"] + t) for t in giorni]
    out["taglio_diff_max"] = max(diffs)
    salva("rifai184", out)
    log(out)


def p_dati() -> None:
    from research.programma6 import seconda as sc
    pan = vault.pannello_sviluppo()
    t0 = int(pan["t0"])
    pk = pickle.loads((CACHE / "W184.pkl").read_bytes())
    W, r0 = pk["W"], pk["r0"]
    sim = list(pan["simboli"])
    C, O, V = pan["close"], pan["open"], pan["quote_volume"]
    T, S = C.shape
    tenute = np.flatnonzero((np.abs(W[r0 - 1:]) > 0).any(axis=0))
    out = {"monete_tenute": len(tenute), "simboli_tenuti": [sim[j] for j in tenute]}
    buchi, zeri, fermi = [], [], []
    for j in tenute:
        ok = np.flatnonzero(np.isfinite(C[:, j]))
        dentro = ok[(ok >= r0 - 400)]
        if len(dentro) < 2:
            continue
        salti = np.flatnonzero(np.diff(dentro) > 1)
        for k in salti:
            a, b = dentro[k], dentro[k + 1]
            if b >= r0:
                buchi.append((sim[j], data(t0 + a + 1), int(b - a - 1)))
        for t in range(max(r0, dentro[0] + 1), dentro[-1] + 1):
            if np.isfinite(C[t, j]) and abs(W[t - 1, j]) > 0:
                if V[t, j] == 0:
                    zeri.append((sim[j], data(t0 + t)))
                if np.isfinite(C[t - 1, j]) and C[t, j] == C[t - 1, j] and V[t, j] == 0:
                    fermi.append((sim[j], data(t0 + t)))
    out["buchi_dopo_inizio"] = buchi
    out["giorni_tenuti_con_volume_zero"] = zeri
    out["giorni_tenuti_fermi"] = fermi
    # uscite forzate dalla candela mancante del giorno dopo (W messo a 0 da `domani`): peso tenuto il giorno prima e niente apertura dopo
    forz = []
    for t in range(r0, T - 1):
        for j in np.flatnonzero(np.abs(W[t - 1]) > 0):
            if not np.isfinite(O[t + 1, j]) and W[t, j] == 0:
                forz.append((sim[j], data(t0 + t), float(W[t - 1, j])))
    out["uscite_forzate_dal_buco"] = forz
    # ultimo giorno nel pannello delle monete tenute (tolte dal listino dentro lo sviluppo?)
    fine = {}
    for j in tenute:
        ok = np.flatnonzero(np.isfinite(C[:, j]))
        if ok[-1] < T - 1:
            fine[sim[j]] = data(t0 + ok[-1])
    out["monete_tenute_finite_prima_del_2025"] = fine
    # funding: giorni tenuti con funding esattamente zero (giorno senza regolamento) e con funding mancante
    F = pan["funding"]
    fz, fn = 0, 0
    tot = 0
    for t in range(r0, T):
        for j in np.flatnonzero(np.abs(W[t - 1]) > 0):
            tot += 1
            if not np.isfinite(F[t, j]):
                fn += 1
            elif F[t, j] == 0:
                fz += 1
    out["giorni_moneta_tenuti"] = tot
    out["funding_zero"] = fz
    out["funding_mancante"] = fn
    # ordine e orari: indice del pannello continuo
    out["pannello_giorni"] = int(T)
    out["pannello_primo"] = data(t0)
    out["pannello_ultimo"] = data(t0 + T - 1)
    # funding veri del simbolo: confronto con seconda.funding_giorni per BTC e 3 monete tenute (solo giorni di sviluppo)
    conf = {}
    for s_ in ["BTCUSDT"] + [sim[j] for j in tenute[:3]]:
        try:
            fg = sc.funding_giorni(s_)
            fg = fg[fg.index <= vault.GIORNO_FINE] if hasattr(fg, "index") else None
            j = sim.index(s_)
            col = pd.Series(F[:, j], index=np.arange(t0, t0 + T))
            com = col.reindex(fg.index).dropna()
            conf[s_] = {"giorni_confrontati": int(len(com)), "diff_max": float((com - fg.reindex(com.index)).abs().max())}
        except Exception as e:  # noqa: BLE001
            conf[s_] = repr(e)[:200]
    out["funding_confronto"] = conf
    salva("dati", out)
    log({k: (v if not isinstance(v, list) or len(v) < 12 else f"{len(v)} voci, prime {v[:6]}") for k, v in out.items()})


def p_minimi() -> None:
    pk = pickle.loads((CACHE / "W184.pkl").read_bytes())
    W, r0, sim, t0 = pk["W"], pk["r0"], pk["simboli"], pk["t0"]
    pan = vault.pannello_sviluppo()
    C = pan["close"]
    filt = json.loads(FILTRI.read_text())
    out = {"fonte_filtri": filt.get("fonte")}
    voci = filt["filtri"]

    def minimo(s):
        f = voci.get(s)
        if not f:
            return 5.0, None
        return float(f["valore_minimo"]), float(f["quantita_minima"])

    T, S = W.shape
    for cap in (1000.0, 3000.0):
        parte = 0.2 * cap
        pos, sotto_pos, ordini, sotto_ord, senza_filtro = 0, 0, 0, 0, set()
        val_sotto = 0.0
        val_tot = 0.0
        prev = np.zeros(S)
        for t in range(r0 - 1, T - 1):
            obj = W[t]
            d = obj - prev
            tratta = (np.abs(d) > 0.01) | ((obj == 0) & (prev != 0))
            for j in np.flatnonzero(tratta):
                mn, passo = minimo(sim[j])
                if sim[j] not in voci:
                    senza_filtro.add(sim[j])
                v = abs(d[j]) * parte
                q_min_val = (passo or 0) * (C[t, j] if np.isfinite(C[t, j]) else 0)
                ordini += 1
                val_tot += v
                chiusura = obj[j] == 0
                if v < max(mn, q_min_val) and not chiusura:
                    sotto_ord += 1
                    val_sotto += v
            for j in np.flatnonzero(obj != 0):
                pos += 1
                mn, passo = minimo(sim[j])
                if abs(obj[j]) * parte < mn:
                    sotto_pos += 1
            prev = np.where(tratta, obj, prev)
        out[f"capitale_{int(cap)}"] = {"parte_tendenza": parte, "ordini": ordini, "ordini_sotto_minimo_non_chiusure": sotto_ord,
                                      "quota_ordini_sotto": sotto_ord / ordini if ordini else None,
                                      "quota_valore_sotto": val_sotto / val_tot if val_tot else None,
                                      "posizioni_giorno": pos, "posizioni_sotto_minimo": sotto_pos, "quota_posizioni_sotto": sotto_pos / pos if pos else None}
    out["monete_senza_filtro_nel_file"] = sorted(senza_filtro)[:30]
    salva("minimi", out)
    log(out)


def p_garanzia() -> None:
    f5, tr, f5d = leggi()
    pk = pickle.loads((CACHE / "W184.pkl").read_bytes())
    Wt, r0, sim, t0 = pk["W"], pk["r0"], pk["simboli"], pk["t0"]
    W5 = pickle.loads((CACHE / "W5_rif.pkl").read_bytes())
    sim5 = pickle.loads((CACHE / "W5_simboli.pkl").read_bytes())
    assert list(sim5) == list(sim)
    out = {}
    lordo, netto_c, comp = [], [], []
    for k, lun in enumerate(f5.index):
        t = lun - t0 - 1                       # pesi della tendenza decisi la domenica sera (per il lunedi')
        a = 0.8 * W5[k] + 0.2 * Wt[t]
        lordo.append(np.abs(0.8 * W5[k]).sum() + np.abs(0.2 * Wt[t]).sum())
        netto_c.append(np.abs(a).sum())
        both = (W5[k] != 0) & (Wt[t] != 0)
        comp.append(int(both.sum()))
    lordo, netto_c = np.array(lordo), np.array(netto_c)
    out["lordo_somma_due_parti"] = {"media": float(lordo.mean()), "massimo": float(lordo.max())}
    out["lordo_compensato_un_conto"] = {"media": float(netto_c.mean()), "massimo": float(netto_c.max())}
    out["monete_in_comune_lunedi_media"] = float(np.mean(comp))
    out["F5_lordo_medio_lunedi"] = float(np.abs(W5).sum(axis=1).mean())
    out["F5_peso_moneta_massimo"] = float(np.abs(W5).max())
    v = (0.8 * f5 + 0.2 * tr).to_numpy()
    out["settimana_peggiore_A"] = float(v.min())
    out["settimana_peggiore_F5"] = float(f5.min())
    # limite prudente sul giorno: tutti i lunghi della tendenza al minimo e (F5) ogni moneta al caso peggiore fra minimo e massimo della settimana
    pan = vault.pannello_sviluppo()
    O, H, L = pan["open"], pan["high"], pan["low"]
    peggio = []
    for k, lun in enumerate(f5.index):
        a = lun - t0
        o = O[a]
        hi = np.nanmax(H[a:a + 7], axis=0) / o - 1
        lo = np.nanmin(L[a:a + 7], axis=0) / o - 1
        w = 0.8 * W5[k] + 0.2 * Wt[a - 1]
        pe = np.where(w > 0, lo, hi)
        pe = np.where(np.isfinite(pe), pe, 0.0)
        peggio.append(float(w @ pe))
    peggio = np.array(peggio)
    out["perdita_prudente_settimana_peggiore"] = float(peggio.min())
    out["perdita_prudente_lunedi"] = data(f5.index[int(np.argmin(peggio))])
    out["settimane_prudenti_sotto_meno_50"] = int((peggio < -0.5).sum())
    salva("garanzia", out)
    log(out)


def p_rifai186() -> None:
    from research.programma6 import ottava as ot
    from research.programma6 import seconda as sc
    from research.programma6 import sesta as se
    from research.programma6 import ventiquattresima as vq
    from research.programma7 import centosettantaquattresima as b
    from research.programma7 import centottantaseiesima as c186
    t_ = time.time()
    pan = vault.pannello_sviluppo()
    ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)
    lun = ps["lunedi"] - pan["t0"]
    sig = ot.sigma_30(pan, lun)
    S7 = se.funding_7(pan, lun)
    cache = {}

    def ore(s):
        if s not in cache:
            cache[s] = vault.ore_sviluppo(s)
        return cache[s]

    ctx = {"pan": pan, "ps": ps, "R": ps["R"], "F": ps["F"], "simboli": ps["simboli"], "costo": sc.costi_moneta(ps["simboli"]),
           "lunedi": ps["lunedi"], "ore": ore}
    righe = np.flatnonzero(ps["lunedi"] >= se.INIZIO)
    sg = c186.segnali(ctx, S7, sig)
    W = vq.pesi_banda(sg["riferimento"], ps["U"], sig)
    (CACHE / "W5_rif.pkl").write_bytes(pickle.dumps(W[righe]))
    (CACHE / "W5_simboli.pkl").write_bytes(pickle.dumps(list(ps["simboli"])))
    log("pesi pronti", time.time() - t_)
    d = b.conta(dict(ctx, W5=W), 1.0)
    d = d.loc[d.index >= se.INIZIO]
    sal = pd.read_csv(F186, index_col=0)
    out = {"settimane": len(d), "diff_netto_max": float((d["netto"] - sal["netto"]).abs().max()),
           "diff_netto_mercato_max": float((d["netto_mercato"] - sal["netto_mercato"]).abs().max()),
           "ordini": d.attrs.get("ordini"), "composto_rifatto": float((1 + d["netto"]).prod() - 1),
           "composto_salvato": float((1 + sal["netto"]).prod() - 1), "secondi": time.time() - t_}
    salva("rifai186", out)
    log(out)


def p_banale() -> None:
    """La versione banale della tendenza (voce 30 del catalogo): stessa miscela con (1) Bitcoin sempre comprato, (2) le stesse 20 monete
    sempre dentro (quota 1, pesi dall'inverso della volatilita', tetto 25%), conto e spese della 184."""
    from research.programma6 import seconda as sc
    from research.programma7 import centottantaquattresima as c184
    f5, tr, _ = leggi()
    mov = bitcoin()
    pan = vault.pannello_sviluppo()
    U, sigma = c184.universo_e_sigma(pan)
    r0 = c184.INIZIO - pan["t0"]
    T, S = pan["close"].shape
    nove = np.full((T, S), len(c184.ORIZZONTI), np.int8)
    W = c184.pesi(pan, nove, np.zeros((T, S), np.int8), U, sigma, False)
    d = c184.conto(pan, W, r0)
    sempre = c184.settimane(d)
    j = list(pan["simboli"]).index("BTCUSDT")
    Wb = np.zeros((T, S))
    Wb[:, j] = 1.0
    Wb[-1, j] = 0.0
    db = c184.conto(pan, Wb, r0)
    btc = c184.settimane(db)
    assert sempre.index.equals(f5.index) and btc.index.equals(f5.index)
    mf, tf = misure(f5), tabella(f5, mov)
    out = {}
    for nome, x in (("tendenza_184A", tr), ("sempre_dentro_20", sempre), ("bitcoin_comprato", btc)):
        mx = misure(x)
        out[nome] = {"da_sola": {k: mx[k] for k in ("annuo_composto", "sharpe_52", "discesa_max", "per_anno_composto")},
                     "corr_F5": float(np.corrcoef(f5, x)[0, 1])}
        for w in (0.8, 0.65):
            s_ = w * f5 + (1 - w) * x
            m_ = misure(s_)
            t_ = tabella(s_, mov)
            out[nome][f"miscela_{w:.2f}"] = {"sharpe": m_["sharpe_52"], "annuo": m_["annuo_composto"], "discesa": m_["discesa_max"],
                                            "rialzo": t_["rialzo_oltre_5"]["guadagno_medio"], **condizioni(m_, mf, t_, tf)}
        # quanto aggiunge la tendenza sopra la banale: alfa della 184 A sulla banale e su F5
        X = np.column_stack([np.ones(len(f5)), f5.to_numpy(), x.to_numpy()])
    X = np.column_stack([np.ones(len(f5)), f5.to_numpy(), sempre.to_numpy()])
    b, *_ = np.linalg.lstsq(X, tr.to_numpy(), rcond=None)
    e = tr.to_numpy() - X @ b
    out["tendenza_su_F5_e_sempre_dentro"] = {"beta_F5": float(b[1]), "beta_sempre": float(b[2]), "alfa_annuo": float(b[0] * 52),
                                             "t_alfa_nw4": nw_t(e + b[0], 4)}
    salva("banale", out)
    for nome in ("tendenza_184A", "sempre_dentro_20", "bitcoin_comprato"):
        r = out[nome]
        log(nome, "da sola", {k: (round(v, 3) if isinstance(v, float) else v) for k, v in r["da_sola"].items() if k != "per_anno_composto"}, "corr F5", round(r["corr_F5"], 3))
        for w in ("0.80", "0.65"):
            m_ = r[f"miscela_{w}"]
            log("   ", w, f"sh {m_['sharpe']:.3f} d {m_['delta_sharpe']:+.3f} annuo {m_['annuo']:+.3f} q {m_['quota_annuo']:.3f} disc {m_['discesa']:.3f} rialzo {m_['rialzo']:+.4f} prom {m_['promettente']}")
    log(out["tendenza_su_F5_e_sempre_dentro"])


def p_taglio186() -> None:
    """Prova del taglio (voce 19) sul riferimento F5 della 186: i pesi di un lunedi' con il pannello fermo alla domenica piu'
    l'apertura del lunedi' (e 7 giorni vuoti) contro i pesi del calcolo intero."""
    from research.programma6 import ottava as ot
    from research.programma6 import sesta as se
    from research.programma6 import ventiquattresima as vq
    from research.programma7 import centottantaseiesima as c186
    pan = vault.pannello_sviluppo()
    t0, T = int(pan["t0"]), pan["close"].shape[0]

    def pesi_di(p):
        ps = te.pannello_settimane(p, log=lambda x: None, indicatori_si=False)
        lun = ps["lunedi"] - p["t0"]
        sig = ot.sigma_30(p, lun)
        S7 = se.funding_7(p, lun)
        ctx = {"ps": ps}
        sg = c186.segnali(ctx, S7, sig)
        return ps["lunedi"], vq.pesi_banda(sg["riferimento"], ps["U"], sig)

    lun_t, W = pesi_di(pan)
    rng = np.random.default_rng(186)
    scelti = sorted(rng.choice(np.flatnonzero(lun_t >= se.INIZIO), 10, replace=False).tolist())
    out = {"lunedi": [], "diff_max": 0.0}
    for k in scelti:
        m = int(lun_t[k] - t0)
        p2 = {}
        for kk, v in pan.items():
            if isinstance(v, np.ndarray) and v.ndim >= 1 and v.shape[0] == T:
                a = v[: m + 8].astype(float).copy() if v.dtype.kind == "f" else v[: m + 8].copy()
                if len(a) < m + 8:
                    pad = np.full((m + 8 - len(a),) + a.shape[1:], np.nan)
                    a = np.vstack([a, pad])
                if kk in ("close", "high", "low", "quote_volume"):
                    a[m:] = np.nan
                elif kk == "open":
                    a[m + 1:] = np.nan
                elif kk == "funding":
                    a[m:] = 0.0
                elif a.dtype.kind == "f":
                    a[m:] = np.nan
                p2[kk] = a
            else:
                p2[kk] = v
        l2, W2 = pesi_di(p2)
        k2 = int(np.flatnonzero(l2 == lun_t[k])[0])
        d = float(np.abs(W2[k2] - W[k]).max())
        out["lunedi"].append((data(lun_t[k]), d, int((W[k] != 0).sum())))
        out["diff_max"] = max(out["diff_max"], d)
    salva("taglio186", out)
    log(out)


def p_pari() -> None:
    """«A pari esposizione di F5» letto in due altri modi: la miscela A riscalata alla volatilita' di F5 e all'esposizione lorda media
    di F5 (200%); e F5 riscalata alla volatilita' di A (il confronto di rischio uguale)."""
    f5, tr, _ = leggi()
    mov = bitcoin()
    a = 0.8 * f5 + 0.2 * tr
    g = pd.read_csv(G184, index_col=0)
    lordo_a = 0.8 * 2.0 + 0.2 * float(g["esposizione"].mean())
    casi = {"A_alla_vol_di_F5": a * (f5.std() / a.std()), "A_al_lordo_200": a * (2.0 / lordo_a), "F5_alla_vol_di_A": f5 * (a.std() / f5.std())}
    mf, tf = misure(f5), tabella(f5, mov)
    ma, ta = misure(a), tabella(a, mov)
    out = {"lordo_medio_A": lordo_a, "rapporto_vol": float(f5.std() / a.std())}
    for k, x in casi.items():
        m, t = misure(x), tabella(x, mov)
        out[k] = {"sharpe": m["sharpe_52"], "annuo": m["annuo_composto"], "discesa": m["discesa_max"], "rialzo": t["rialzo_oltre_5"]["guadagno_medio"]}
        if k.startswith("A_"):
            out[k]["condizioni_contro_F5"] = condizioni(m, mf, t, tf)
        else:
            out[k]["condizioni_A_contro_F5_riscalata"] = condizioni(ma, m, ta, t)
    salva("pari", out)
    log(out)


PARTI = {"pari": p_pari, "taglio186": p_taglio186, "banale": p_banale, "serie": p_serie, "esame": p_esame, "composto": p_composto, "costi": p_costi, "sensi": p_sensi, "misure": p_misure,
         "rifai184": p_rifai184, "dati": p_dati, "minimi": p_minimi, "garanzia": p_garanzia, "rifai186": p_rifai186}

if __name__ == "__main__":
    PARTI[A.parte]()
