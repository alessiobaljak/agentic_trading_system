"""Prova 221 (DUECENTOVENTUNESIMA.md, regole 116bf4e): le vendite per le tasse di fine anno e il rimbalzo di gennaio fra le monete.
Eventi dello sviluppo: gennaio 2021, 2022, 2023, 2024 (segnale = anno solare precedente). Solo sviluppo (research/VAULT.md).

Uso:
    python3 -m research.programma7.duecentoventunesima universo     # solo conteggi dell'universo (nessun risultato)
    python3 -m research.programma7.duecentoventunesima prova        # la prova sullo sviluppo (descrittiva)
La misura in avanti di gennaio 2027 (`misura_avanti`) e' PRONTA MA SPENTA: rifiuta di girare prima del 1 febbraio 2027 e senza l'argomento
esplicito `avanti`; usa la stessa funzione `evento()` dello sviluppo, con il pannello intero e le ore intere (dati di gennaio 2027).
"""
from __future__ import annotations

import json
import sys
import time
import traceback
from datetime import date, datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_duecentoventunesima"
ID = "duecentoventunesima"
SEME = 221
QUOTA = 0.20
MIN_STORIA = 90
MIN_UNIVERSO = 25
N_UNIVERSO = 100
ORA_INGRESSO = 5
GIORNI = {"A": 7, "B": 14, "C": 14}
TAKER = 0.0005


def commit() -> str:
    import subprocess
    return subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()


def conv(o):
    if isinstance(o, np.integer):
        return int(o)
    if isinstance(o, np.floating):
        return float(o)
    if isinstance(o, np.bool_):
        return bool(o)
    if isinstance(o, np.ndarray):
        return o.tolist()
    return str(o)


def giorno_di(anno: int, mese: int = 1, g: int = 1) -> int:
    return (date(anno, mese, g) - date(1970, 1, 1)).days


def regolamenti(pan, ore_max_ms: int):
    """Funzione che per una colonna del pannello restituisce (ts_ms, tasso) dei regolamenti veri (archivio + interfaccia), rispettando i
    giorni [dal, al) della colonna; mai oltre `ore_max_ms` (per lo sviluppo: la fine del 31 dicembre 2024)."""
    from research.programma6 import seconda as sc
    cache = {}
    rilanci = pan.get("rilanci") or {}

    def f(nome):
        if nome in cache:
            return cache[nome]
        base, dal, al = sc.simbolo_base(nome, rilanci)
        try:
            arch, nuovi, _, _ = sc._regolamenti(base, True)
            df = pd.concat([arch, nuovi], ignore_index=True) if len(nuovi) else arch
            ts = df["ts"].to_numpy(np.int64)
            ta = df["tasso"].to_numpy(float)
            ok = ts < ore_max_ms
            if dal is not None:
                ok &= ts >= dal * 86_400_000
            if al is not None:
                ok &= ts < al * 86_400_000
            o = np.argsort(ts[ok])
            cache[nome] = (ts[ok][o], ta[ok][o])
        except Exception:
            cache[nome] = (np.array([], np.int64), np.array([], float))
        return cache[nome]
    return f


def universo(pan, ore, anno_evento: int, log=print):
    """L'universo dell'evento di gennaio `anno_evento`. Restituisce un DataFrame (moneta, volume30, ytd, sigma, ore di ingresso/uscita) e note.
    Regola (scritta): le 100 monete con piu' volume in dollari dei 30 giorni al 31 dicembre, con almeno 90 giorni di storia al 1 gennaio."""
    from research.programma6 import ottava as ot
    t0 = int(pan["t0"])
    m = giorno_di(anno_evento) - t0                       # indice del 1 gennaio dell'evento
    ya = giorno_di(anno_evento - 1) - t0                  # 1 gennaio dell'anno del segnale
    sig = ot.sigma_30(pan, np.array([m]))[0]
    V = pan["quote_volume"]
    vol30 = np.nansum(V[m - 30:m], axis=0)
    nm = set(pan.get("non_monete", {}))
    h_in = giorno_di(anno_evento) * 24 + ORA_INGRESSO
    h_chiusura = (giorno_di(anno_evento) - 1) * 24 + 23
    righe = []
    for j, s in enumerate(pan["simboli"]):
        if s in nm or not np.isfinite(vol30[j]) or vol30[j] <= 0 or not np.isfinite(sig[j]):
            continue
        o = ore(s)
        if o is None or len(o) == 0:
            continue
        prima = int(o.index[0])
        if prima > giorno_di(anno_evento) * 24 - MIN_STORIA * 24:
            continue
        if h_chiusura not in o.index or h_in not in o.index:
            continue
        # apertura di inizio anno: ora 00:00 del 1 gennaio dell'anno del segnale, o la prima ora di dato se la moneta e' nata durante l'anno
        ora_a = giorno_di(anno_evento - 1) * 24
        sel = o.index[o.index >= ora_a]
        if len(sel) == 0:
            continue
        o_a = float(o.loc[int(sel[0]), "open"])
        c_f = float(o.loc[h_chiusura, "close"])
        # storia di almeno 90 giorni al 1 gennaio dell'evento, e almeno 90 giorni di dato nell'anno del segnale se la moneta e' nata nell'anno
        if not (np.isfinite(o_a) and np.isfinite(c_f) and o_a > 0 and c_f > 0):
            continue
        if int(sel[0]) > ora_a and (h_chiusura - int(sel[0])) < MIN_STORIA * 24:
            continue
        righe.append({"moneta": s, "vol30": float(vol30[j]), "ytd": float(np.log(c_f) - np.log(o_a)), "sigma30": float(sig[j]), "col": j})
    df = pd.DataFrame(righe)
    note = {"candidate_dopo_filtri": len(df)}
    if len(df):
        df = df.sort_values("vol30", ascending=False).head(N_UNIVERSO).reset_index(drop=True)
    note["universo"] = len(df)
    return df, note


def pesi(df, quota=QUOTA):
    """Pesi per variante: lungo il 20% con YTD piu' basso, corto il 20% piu' alto, inverso di sigma30, 100% per lato."""
    n = len(df)
    k = max(1, int(np.floor(quota * n)))
    o = df.sort_values("ytd", kind="mergesort")
    lun, cor = o.head(k), o.tail(k)
    wl = (1 / lun["sigma30"]) / (1 / lun["sigma30"]).sum()
    wc = (1 / cor["sigma30"]) / (1 / cor["sigma30"]).sum()
    return pd.concat([pd.Series(wl.to_numpy(), index=lun["moneta"]), pd.Series(-wc.to_numpy(), index=cor["moneta"])])


def conta_posizione(W: pd.Series, anno_evento: int, giorni: int, pan, ore, reg, costo_di, log_flag=None):
    """Conto netto (sul capitale) di una posizione con pesi con segno W, ingresso all'apertura 05:00 UTC del 1 gennaio, uscita all'apertura
    05:00 UTC `giorni` giorni dopo. Spese: commissione a mercato + scarto per ogni gamba, in ingresso e in uscita. Funding: i regolamenti veri
    con ingresso < tempo <= uscita; chi e' lungo paga il tasso, chi e' corto lo incassa. Restituisce (tabella per moneta, serie oraria del valore)."""
    h_in = giorno_di(anno_evento) * 24 + ORA_INGRESSO
    h_out = h_in + giorni * 24
    righe, path = [], None
    ore_idx = np.arange(h_in, h_out + 1)
    val = np.zeros(len(ore_idx))
    for s, w in W.items():
        o = ore(s)
        p0 = float(o.loc[h_in, "open"])
        if h_out in o.index:
            p1, flag = float(o.loc[h_out, "open"]), ""
        else:
            ult = o.index[o.index <= h_out]
            p1, flag = float(o.loc[int(ult[-1]), "close"]), "uscita_all_ultima_chiusura"
        r = p1 / p0 - 1
        ts, ta = reg(s)
        fm = (ts > h_in * 3_600_000) & (ts <= h_out * 3_600_000)
        fund = float(ta[fm].sum())
        n_reg = int(fm.sum())
        spese = abs(w) * 2 * costo_di(s)
        lordo = w * r
        fcost = w * fund
        netto = lordo - spese - fcost
        righe.append({"moneta": s, "lato": "lungo" if w > 0 else "corto", "peso": float(w), "rendimento_moneta": r, "lordo": lordo, "spese": spese,
                      "funding": fcost, "regolamenti": n_reg, "netto": netto, "nota": flag})
        c = o["close"].reindex(ore_idx).ffill()
        c = c.fillna(p0)
        c.iloc[0] = p0
        val += w * (c.to_numpy() / p0 - 1)
    return pd.DataFrame(righe), val


def evento(pan, ore, anno_evento: int, reg, costo_di, f5=None, log=print) -> dict:
    """Tutto un evento di gennaio. `f5` (facoltativo): funzione (anno_evento) -> (pesi F5 per moneta, S7 per moneta) per il cancello 0."""
    df, note = universo(pan, ore, anno_evento, log)
    out = {"anno": anno_evento, "universo": note, "saltato": False}
    if len(df) < MIN_UNIVERSO:
        out["saltato"] = True
        out["motivo"] = f"universo {len(df)} < {MIN_UNIVERSO}: evento saltato"
        return out
    out["df"] = df
    W = pesi(df)
    lung = W[W > 0]
    out["n_lungo"], out["n_corto"] = int((W > 0).sum()), int((W < 0).sum())
    var = {}
    for nome, w, g in (("A", W, 7), ("B", W, 14), ("C", lung, 14), ("opposto_di_A", -W, 7)):
        t, val = conta_posizione(w, anno_evento, g, pan, ore, reg, costo_di)
        var[nome] = {"tabella": t, "netto": float(t["netto"].sum()), "lordo": float(t["lordo"].sum()), "spese": float(t["spese"].sum()),
                     "funding": float(t["funding"].sum()), "peggiore_valore_orario": float(val.min()), "esposizione_lorda": float(w.abs().sum())}
    # BTC a pari esposizione di C (100% lungo, 14 giorni)
    tb, _ = conta_posizione(pd.Series({"BTCUSDT": 1.0}), anno_evento, 14, pan, ore, reg, costo_di)
    var["BTC_14g"] = {"tabella": tb, "netto": float(tb["netto"].sum()), "lordo": float(tb["lordo"].sum())}
    # controllo a meta' universo: le 50 piu' grandi
    d50 = df.head(N_UNIVERSO // 2)
    W50 = pesi(d50)
    for nome, w, g in (("A50", W50, 7), ("B50", W50, 14)):
        t, _ = conta_posizione(w, anno_evento, g, pan, ore, reg, costo_di)
        lo = float(t.loc[t["lato"] == "lungo", "lordo"].sum())
        co = float(t.loc[t["lato"] == "corto", "lordo"].sum())
        var[nome] = {"tabella": t, "netto": float(t["netto"].sum()), "lordo_lungo": lo, "lordo_corto": co, "lungo_meno_corto": lo + co}
    for nome in ("A", "B"):
        t = var[nome]["tabella"]
        var[nome]["lordo_lungo"] = float(t.loc[t["lato"] == "lungo", "lordo"].sum())
        var[nome]["lordo_corto"] = float(t.loc[t["lato"] == "corto", "lordo"].sum())
        var[nome]["lungo_meno_corto"] = var[nome]["lordo_lungo"] + var[nome]["lordo_corto"]
    out["var"] = var
    # cancello 0
    if f5 is not None:
        wf5, s7 = f5(anno_evento, df["moneta"].tolist())
        ba = W.index
        stesso = [np.sign(wf5.get(s, 0.0)) == np.sign(W[s]) and wf5.get(s, 0.0) != 0 for s in ba]
        out["quota_stesso_lato_F5"] = float(np.mean(stesso))
        u = df.assign(s7=[s7.get(s, np.nan) for s in df["moneta"]]).dropna(subset=["s7"])
        out["corr_ytd_con_F5_meno_S7"] = float(pd.Series(u["ytd"].to_numpy()).corr(pd.Series(-u["s7"].to_numpy()), method="spearman"))
    t0 = int(pan["t0"])
    m = giorno_di(anno_evento) - t0
    C = pan["close"]
    with np.errstate(all="ignore"):
        r28 = C[m - 1, df["col"].to_numpy()] / C[m - 29, df["col"].to_numpy()] - 1
    ok = np.isfinite(r28)
    out["corr_ytd_con_rendimento_28g"] = float(pd.Series(df["ytd"].to_numpy()[ok]).corr(pd.Series(r28[ok]), method="spearman"))
    return out


def prepara_sviluppo():
    from research.programma6 import ottava as ot, seconda as sc, sesta as se, terza as te, ventiquattresima as vq
    from research.src import vault
    pan = vault.pannello_sviluppo()
    cache = {}

    def ore(s):
        if s not in cache:
            cache[s] = vault.ore_sviluppo(s)
        return cache[s]
    ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)
    lun = ps["lunedi"] - pan["t0"]
    sig = ot.sigma_30(pan, lun)
    S7 = se.funding_7(pan, lun)
    W5 = vq.pesi_banda(np.where(np.isfinite(sig), -S7, np.nan), ps["U"], sig)
    return pan, ps, ore, S7, W5, sc.costi_moneta(pan["simboli"]) if False else None


def f5_di(pan, ps, S7, W5):
    """Il peso di F5 della settimana che contiene il 1 gennaio 05:00 (l'ultimo lunedi' <= 1 gennaio), per moneta."""
    lun_g = ps["lunedi"]
    simboli = ps["simboli"]

    def f(anno_evento, _monete):
        g = giorno_di(anno_evento)
        k = int(np.flatnonzero(lun_g <= g)[-1])
        w = {s: float(W5[k, j]) for j, s in enumerate(simboli) if W5[k, j] != 0}
        s7 = {s: float(S7[k, j]) for j, s in enumerate(simboli) if np.isfinite(S7[k, j])}
        return w, s7
    return f


def main(modo: str) -> int:
    from research.programma6 import seconda as sc
    from research.src import prove, vault
    RIS.mkdir(parents=True, exist_ok=True)
    cm = commit()
    log = lambda s: print(s, flush=True)
    t0 = time.time()
    pan, ps, ore, S7, W5, _ = prepara_sviluppo()
    costo = dict(zip(pan["simboli"], sc.costi_moneta(pan["simboli"])))
    costo_di = lambda s: float(costo[s])
    reg = regolamenti(pan, (vault.GIORNO_FINE + 1) * 86_400_000)
    f5 = f5_di(pan, ps, S7, W5)
    anni = (2021, 2022, 2023, 2024)
    ev = {}
    for a in anni:
        ev[a] = evento(pan, ore, a, reg, costo_di, f5=f5, log=log)
        n = ev[a]["universo"]
        log(f"[{a}] candidate {n['candidate_dopo_filtri']} universo {n['universo']} saltato {ev[a]['saltato']}")
    if modo == "universo":
        return 0
    ok = [a for a in anni if not ev[a]["saltato"]]
    # ---------- file ----------
    gi = lambda a: giorno_di(a)
    for nome in ("A", "B", "C", "opposto_di_A", "A50", "B50"):
        rows, ops = [], []
        for a in ok:
            v = ev[a]["var"][nome]
            t = v["tabella"].copy()
            t.insert(0, "evento", a)
            t.index = [gi(a)] * len(t)
            t.index.name = "giorno"
            ops.append(t)
            rows.append({"giorno": gi(a), "evento": a, "netto": v["netto"], "lordo": float(t["lordo"].sum()), "spese": float(t["spese"].sum()),
                         "funding": float(t["funding"].sum()), "n_monete": len(t)})
        pd.concat(ops).to_csv(RIS / f"operazioni_{nome}.csv")
        e = pd.DataFrame(rows).set_index("giorno")
        e.to_csv(RIS / f"eventi_{nome}.csv")
        vault.controlla_serie(e["netto"], "giorni")
    rb = pd.DataFrame([{"giorno": gi(a), "evento": a, "netto": ev[a]["var"]["BTC_14g"]["netto"]} for a in ok]).set_index("giorno")
    rb.to_csv(RIS / "eventi_BTC_14g.csv")
    vault.controlla_serie(rb["netto"], "giorni")
    # ---------- cancello 0 ----------
    canc = {"per_evento": {}}
    for a in ok:
        e = ev[a]
        canc["per_evento"][a] = {k: e[k] for k in ("quota_stesso_lato_F5", "corr_ytd_con_F5_meno_S7", "corr_ytd_con_rendimento_28g")} | {"universo": e["universo"]["universo"],
                                                                                                                                   "n_lungo": e["n_lungo"], "n_corto": e["n_corto"]}
    mom = [canc["per_evento"][a]["corr_ytd_con_rendimento_28g"] for a in ok]
    canc["media_corr_rendimento_28g"] = float(np.mean(mom))
    canc["media_quota_stesso_lato_F5"] = float(np.mean([canc["per_evento"][a]["quota_stesso_lato_F5"] for a in ok]))
    canc["media_corr_con_F5"] = float(np.mean([canc["per_evento"][a]["corr_ytd_con_F5_meno_S7"] for a in ok]))
    canc["passa"] = bool(canc["media_corr_rendimento_28g"] <= 0.6)
    canc["alcuni_eventi_sopra_0_6"] = [a for a, m_ in zip(ok, mom) if m_ > 0.6]
    (RIS / "cancello0.json").write_text(json.dumps(canc, indent=1, default=conv))
    # ---------- condizioni ----------
    def per(nome, k="netto"):
        return np.array([ev[a]["var"][nome][k] for a in ok])
    A, B, Cc, BT = per("A"), per("B"), per("C"), per("BTC_14g")
    n_ev = len(ok)
    c1 = int((A > 0).sum()) >= 3 and int((B > 0).sum()) >= 3
    c2 = bool(A.mean() >= 0.02 and B.mean() >= 0.03)
    c2_per_esposizione_lorda = bool(A.mean() / 2 >= 0.02 and B.mean() / 2 >= 0.03)
    c3 = int(((Cc - BT) > 0).sum()) >= 3
    A50, B50 = per("A50"), per("B50")
    segno_netto = bool(np.sign(A50.mean()) == np.sign(A.mean()) and np.sign(B50.mean()) == np.sign(B.mean()))
    lm = lambda n: np.array([ev[a]["var"][n]["lungo_meno_corto"] for a in ok])
    segno_lati = bool(np.sign(lm("A50").mean()) == np.sign(lm("A").mean()) and np.sign(lm("B50").mean()) == np.sign(lm("B").mean()))
    c4 = bool(segno_netto and segno_lati)
    c5 = canc["passa"]
    cond = {"1_A_e_B_positivi_in_almeno_3_eventi_su_4": c1, "2_media_A>=2%_e_B>=3%": c2, "3_C_meno_BTC_positivo_in_3_su_4": c3, "4_ordine_dei_lati_con_le_50_piu_grandi": c4,
            "5_cancello0": c5}
    ok_tutte = n_ev == 4 and all(cond.values())
    verdetto = "da misurare in avanti (gennaio 2027)" if ok_tutte else "no (condizione non passata)"
    riass = {"commit": cm, "eventi_giudicati": ok, "eventi_saltati": [a for a in anni if a not in ok],
             "per_evento": {a: {n: {k: ev[a]["var"][n][k] for k in ev[a]["var"][n] if k not in ("tabella",)} for n in ev[a]["var"]} for a in ok},
             "universo": {a: ev[a]["universo"] for a in anni}, "A": {"media": float(A.mean()), "positivi": int((A > 0).sum())},
             "B": {"media": float(B.mean()), "positivi": int((B > 0).sum())}, "C": {"media": float(Cc.mean()), "positivi": int((Cc > 0).sum())},
             "C_meno_BTC": (Cc - BT).tolist(), "BTC_14g": BT.tolist(), "A50_media": float(A50.mean()), "B50_media": float(B50.mean()),
             "condizioni": cond, "condizione2_letta_per_unita_di_esposizione_lorda": c2_per_esposizione_lorda,
             "condizione4_solo_segno_netto": segno_netto, "condizione4_solo_segno_lungo_meno_corto": segno_lati, "verdetto": verdetto,
             "cancello0": canc, "tempo_s": time.time() - t0}
    (RIS / "risultati.json").write_text(json.dumps(riass, indent=1, default=conv))
    scala = "a eventi, 4 eventi (1 gennaio 05:00 UTC), uscita dopo 7 o 14 giorni, ordini a mercato"
    pc = {"universo": "100 monete per volume 30 giorni, storia >= 90 giorni", "quota": 0.2, "pesi": "inverso sigma30", "esposizione": "100% per lato", "spese": "0,05% + scarto", "periodo": "sviluppo"}
    par = {"A": pc | {"giorni": 7}, "B": pc | {"giorni": 14}, "C": pc | {"giorni": 14, "lati": "solo lungo"}, "opposto_di_A": pc | {"giorni": 7, "nota": "riferimento non giudicato"},
           "A50": pc | {"giorni": 7, "universo": "50 piu' grandi (controllo 4)"}, "B50": pc | {"giorni": 14, "universo": "50 piu' grandi (controllo 4)"},
           "BTC_14g": {"giorni": 14, "lato": "lungo 100%", "nota": "riferimento per la condizione 3"}}
    for n in par:
        try:
            mis = {"per_evento": {str(a): ev[a]["var"][n]["netto"] for a in ok}, "media": float(np.mean(per(n))), "positivi": int((per(n) > 0).sum())}
            es = verdetto if n in ("A", "B", "C") else "riferimento"
            prove.registra(ID, n, par[n], scala, len(ok), mis, es, note="solo sviluppo; funding vero per regolamento; uscita all'apertura", seme=SEME, commit=cm)
        except Exception as e:
            prove.registra(ID, n, par[n], scala, len(ok), {"errore": repr(e)}, "fallita", note=traceback.format_exc()[-300:], seme=SEME, commit=cm)
    prove.registra(ID, "cancello0", {"soglia_momento": 0.6}, scala, len(ok), canc, "passa" if c5 else "non_passa", seme=SEME, commit=cm)
    log(json.dumps({"verdetto": verdetto, "cond": cond, "A": riass["A"], "B": riass["B"], "C": riass["C"], "C-BTC": riass["C_meno_BTC"]}, default=conv)[:900])
    log(f"FINITA {time.time() - t0:.0f}s")
    return 0


def misura_avanti(anno: int = 2027) -> int:
    """SPENTA. Misura in avanti del gennaio `anno` (da lanciare il 1 febbraio 2027 o dopo, con la sessione principale): stessa funzione `evento()` dello
    sviluppo, con il pannello intero e le ore intere; i risultati vanno in file che cominciano con `avanti_` (mai con i prefissi che l'esame legge)."""
    if datetime.now(timezone.utc).date() < date(anno, 2, 1):
        raise SystemExit(f"misura in avanti spenta: non prima del 1 febbraio {anno}")
    from research.programma6 import esecuzione as es, seconda as sc, sesta as se, terza as te, ottava as ot, ventiquattresima as vq
    pan = sc.pannello()
    cache = {}
    ore = lambda s: cache.setdefault(s, es.ore_di(s))
    ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)
    lun = ps["lunedi"] - pan["t0"]
    sig = ot.sigma_30(pan, lun)
    S7 = se.funding_7(pan, lun)
    W5 = vq.pesi_banda(np.where(np.isfinite(sig), -S7, np.nan), ps["U"], sig)
    costo = dict(zip(pan["simboli"], sc.costi_moneta(pan["simboli"])))
    reg = regolamenti(pan, 2**62)
    e = evento(pan, ore, anno, reg, lambda s: float(costo[s]), f5=f5_di(pan, ps, S7, W5))
    RIS.mkdir(parents=True, exist_ok=True)
    if e.get("saltato"):
        (RIS / f"avanti_{anno}.json").write_text(json.dumps({k: v for k, v in e.items() if k != "df"}, indent=1, default=conv))
        return 0
    out = {n: {k: v for k, v in e["var"][n].items() if k != "tabella"} for n in e["var"]}
    (RIS / f"avanti_{anno}.json").write_text(json.dumps(out | {"universo": e["universo"], "cancello0": {k: e[k] for k in e if k.startswith(("quota", "corr"))}}, indent=1, default=conv))
    for n in ("A", "B", "C"):
        e["var"][n]["tabella"].to_csv(RIS / f"avanti_operazioni_{n}_{anno}.csv")
    return 0


if __name__ == "__main__":
    arg = sys.argv[1] if len(sys.argv) > 1 else "prova"
    sys.exit(misura_avanti() if arg == "avanti" else main(arg))
