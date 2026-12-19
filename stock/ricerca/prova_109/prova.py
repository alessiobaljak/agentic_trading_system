"""Prova 109: i raggruppamenti di azioni (reverse split) venduti allo scoperto e coperti con lo SPY. Regole: REGOLE.md (commit 951b648).

    python3 -m stock.ricerca.prova_109.prova --porta    # solo la porta di copertura (eventi con prezzi per anno), nessun rendimento
    python3 -m stock.ricerca.prova_109.prova            # porta + 7 varianti (registrate in varianti.csv, solo aggiunta) + accanto
Seme del controllo a caso: 109. Dati fino al 31/12/2024 (vault.taglia). Risultati completi in risultati/.
"""
from __future__ import annotations

import csv, hashlib, json, math, subprocess, sys, traceback
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import vault
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.dati_comuni import barre_alpaca
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_018 import conto as C

QUI = Path(__file__).resolve().parent
DATI = QUI / "dati"
RIS = QUI / "risultati"
REGISTRO = QUI / "varianti.csv"
COMMIT_REGOLE = "951b648"
SEME = 109
INIZIO = pd.Timestamp("2016-01-01")
PREZZO_MIN, VOLUME_MIN, FINESTRA_VOL, MIN_GIORNI_VOL = 2.0, 500_000.0, 20, 10
PESO, TETTO = 0.05, 20
COMM, SEC = 0.0005, 0.0000206
SPREAD_SPY = 0.0001
PRESTITO = 0.20
N_SCONTO, N_VICINE, N_TUTTE_PROVE, N_TUTTE_RIGHE = 7, 10, 108, 4326
N_CONTROLLI = 200
SCALA = ("giorni di borsa; ordine alla chiusura di D+1, uscita alla chiusura di D+1+H; conto su 252 giorni; prestito per giorno di calendario /365")
VARIANTI = {
    "V1": dict(descrizione="corto H=63 coperto SPY", H=63, hedge="SPY"),
    "V2": dict(descrizione="corto H=21 coperto SPY", H=21, hedge="SPY"),
    "V3": dict(descrizione="corto H=126 coperto SPY", H=126, hedge="SPY"),
    "V4": dict(descrizione="come V1 coperto IWM", H=63, hedge="IWM"),
    "V5": dict(descrizione="come V1 solo rapporto almeno 1 a 10", H=63, hedge="SPY", rapporto_min=10.0),
    "V6": dict(descrizione="come V1 solo titoli con -50% nei 126 giorni prima di D", H=63, hedge="SPY", calo126=-0.50),
    "V7": dict(descrizione="controllo a caso: stessi simboli di V1, entrata spostata di 250-750 giorni di borsa (seme 109)", H=63, hedge="SPY", controllo=True),
}
COLONNE = ["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "commit", "commit_regole", "seme", "giorni", "operazioni",
           "sharpe_oltre_contanti", "annuo_composto_oltre_contanti", "discesa_max", "t_robusto", "prob_sconto_N7", "prob_N10", "prob_Ntutte_prove", "prob_Ntutte_righe",
           "prob_battere_spy", "percentile_controllo", "anni_non_positivi", "quota_saltata_tetto", "costo_medio_per_evento", "esito", "note"]


# ------------------------------------------------------------------ dati
class Dati:
    pass


def carica() -> Dati:
    d = Dati()
    ev = pd.read_csv(DATI / "eventi_reverse_split.csv", parse_dates=["ex_date"], dtype={"symbol": str}, keep_default_na=False)
    ev = vault.taglia(ev.set_index("ex_date")).reset_index()
    vault.controlla_serie(ev["ex_date"])
    ev["rapporto"] = ev["old_rate"] / ev["new_rate"]
    d.eventi_tutti = ev
    ev = ev[ev["rapporto"] >= 2.0 - 1e-9].sort_values(["ex_date", "symbol"]).reset_index(drop=True)
    d.ev = ev
    mat = {}
    for adj in ("raw", "split"):
        b = pd.read_csv(DATI / f"barre_{adj}.csv.gz", dtype={"simbolo": str}, keep_default_na=False)
        b = b[b["data"] != ""]
        b["data"] = pd.to_datetime(b["data"])
        b = vault.taglia(b.set_index("data")).reset_index()
        vault.controlla_serie(b["data"])
        mat[adj] = b.drop_duplicates(["data", "simbolo"]).set_index(["data", "simbolo"])
    spy = mat["raw"].xs("SPY", level="simbolo")
    cal = spy.index[spy.index >= pd.Timestamp("2015-06-01")]
    d.cal = pd.DatetimeIndex(cal)
    d.T = len(cal)
    d.T0 = int(cal.searchsorted(INIZIO))
    simboli = sorted(set(mat["raw"].index.get_level_values("simbolo")))
    d.col = {s: i for i, s in enumerate(simboli)}
    def piv(adj, campo):
        x = mat[adj][campo].unstack("simbolo").reindex(index=cal, columns=simboli)
        return x.to_numpy(float)
    d.Craw = piv("raw", "close")
    d.V = piv("raw", "volume")
    d.Csplit = piv("split", "close")
    valido = ~np.isnan(d.Craw) & ~np.isnan(d.Csplit)
    d.valido = valido
    d.Pf = pd.DataFrame(d.Csplit).ffill().to_numpy()      # prezzi aggiustati per i raggruppamenti, riportati avanti nei giorni senza barra
    d.primo = np.where(valido.any(0), valido.argmax(0), -1)
    d.ultimo = np.where(valido.any(0), d.T - 1 - valido[::-1].argmax(0), -1)
    d.dollari = d.Craw * d.V
    return d


# ------------------------------------------------------------------ il filtro (usa solo dati fino a D+1 = i1)
def filtro_entrata(Craw, dollari, valido, s, i1):
    """Ritorna (ok, motivo, valore medio scambiato 20 giorni prima di D, prezzo di chiusura a D+1). Guarda solo gli indici <= i1."""
    if i1 >= Craw.shape[0] or not valido[i1, s]:
        return False, "senza_barra_D+1", float("nan"), float("nan")
    px = Craw[i1, s]
    finestra = dollari[max(0, i1 - 1 - FINESTRA_VOL):i1 - 1, s]       # i giorni da D-20 a D-1 (D = i1-1)
    finestra = finestra[~np.isnan(finestra)]
    if len(finestra) < MIN_GIORNI_VOL:
        return False, "senza_storia_volumi", float("nan"), px
    dv = float(finestra.mean())
    if px < PREZZO_MIN:
        return False, "prezzo_sotto_2", dv, px
    if dv < VOLUME_MIN:
        return False, "volume_sotto_500k", dv, px
    return True, "ok", dv, px


def posizione_D(d: Dati, D) -> int:
    return int(d.cal.searchsorted(pd.Timestamp(D), side="left"))


def eventi_validi(d: Dati) -> pd.DataFrame:
    righe = []
    for r in d.ev.itertuples():
        s = d.col.get(r.symbol)
        p = posizione_D(d, r.ex_date)
        i1 = p + 1
        base = dict(symbol=r.symbol, D=r.ex_date, anno=r.ex_date.year, rapporto=r.rapporto, p=p, i1=i1)
        if s is None or d.primo[s] < 0:
            righe.append({**base, "ok": False, "motivo": "senza_barre_alpaca", "s": -1}); continue
        ok, mot, dv, px = filtro_entrata(d.Craw, d.dollari, d.valido, s, i1)
        calo = float("nan")
        j0, j1 = i1 - 2 - 126, i1 - 2          # giorno prima di D e 126 giorni di borsa prima
        if j0 >= 0 and not np.isnan(d.Pf[j1, s]) and not np.isnan(d.Pf[j0, s]):
            calo = d.Pf[j1, s] / d.Pf[j0, s] - 1
        righe.append({**base, "ok": ok, "motivo": mot, "s": s, "dollari": dv, "px1": px, "calo126": calo})
    return pd.DataFrame(righe)


def porta(d: Dati, ev: pd.DataFrame) -> dict:
    v = ev[ev["ok"] & (ev["D"] >= INIZIO)]
    per_anno = {int(a): int((v["anno"] == a).sum()) for a in range(2016, 2025)}
    tutti = {int(a): int((d.ev["ex_date"].dt.year == a).sum()) for a in range(2016, 2025)}
    ok = len(v) >= 200 and all(n >= 10 for n in per_anno.values())
    return {"eventi_scaricati": len(d.eventi_tutti), "con_rapporto_almeno_2": len(d.ev), "con_prezzi_e_filtri": len(v), "per_anno": per_anno,
            "rapporto_2_per_anno": tutti, "scartati_per_motivo": ev[~ev["ok"]]["motivo"].value_counts().to_dict(), "passa": bool(ok)}


# ------------------------------------------------------------------ il conto
def spread_stock(dv, extra=0.0):
    return (0.0010 if dv >= 5_000_000 else 0.0025) + extra


def seleziona(d: Dati, cand: list, H: int, tetto=TETTO) -> tuple[list, dict]:
    """cand: dict(s, i1, dv, ordine). Ordine = per D e simbolo (già in cand). Uscita = min(i1+H, ultima barra). Il tetto guarda solo date, non risultati."""
    scelti, aperti, st = [], [], {"candidati": 0, "oltre_2024": 0, "senza_uscita": 0, "saltati_tetto": 0, "chiusi_per_ritiro": 0}
    for c in cand:
        st["candidati"] += 1
        if c["i1"] + H > d.T - 1:
            st["oltre_2024"] += 1; continue
        ex = min(c["i1"] + H, int(d.ultimo[c["s"]]))
        if ex <= c["i1"]:
            st["senza_uscita"] += 1; continue
        aperti = [e for e in aperti if e > c["i1"]]
        if len(aperti) >= tetto:
            st["saltati_tetto"] += 1; continue
        aperti.append(ex)
        if ex < c["i1"] + H: st["chiusi_per_ritiro"] += 1
        scelti.append({**c, "ex": ex})
    return scelti, st


def simula(d: Dati, scelti: list, hedge: str, dirz=-1, prestito=PRESTITO, extra_spread=0.0, cont=None):
    """Conto giornaliero dal primo giorno del 2016. dirz = -1 corto sul titolo e lungo sul fondo; +1 il contrario (accanto)."""
    h = d.col[hedge]
    T0, T = d.T0, d.T
    c = cont if cont is not None else contanti_giornalieri(d.cal[T0:]).to_numpy()
    entrate: dict = {}
    for e in scelti: entrate.setdefault(e["i1"], []).append(e)
    uscite: dict = {}
    aperte = []
    Eq = 1.0
    x = np.zeros(T - T0)
    ev_out = []
    giorni_cal = np.diff(d.cal.values.astype("datetime64[D]")).astype(int)
    for t in range(T0, T):
        Eprec = Eq
        Eq = Eq * (1.0 + c[t - T0])
        costo_t = 0.0
        for p in aperte:
            s = p["s"]
            dp, dh = d.Pf[t, s] - d.Pf[t - 1, s], d.Pf[t, h] - d.Pf[t - 1, h]
            pnl = dirz * p["n"] * dp - dirz * p["nh"] * dh
            if dirz < 0:
                pnl -= prestito * giorni_cal[t - 1] / 365.0 * p["n"] * d.Pf[t - 1, s]
            Eq += pnl; p["pnl"] += pnl
        # uscite (alla chiusura di t), poi entrate
        for p in [q for q in aperte if q["ex"] == t]:
            s = p["s"]
            vs, vh = p["n"] * d.Pf[t, s], p["nh"] * d.Pf[t, h]
            cs = COMM * (vs + vh) + spread_stock(p["dv"], extra_spread) * vs + SPREAD_SPY * vh + SEC * (vh if dirz < 0 else vs)
            Eq -= cs; p["costo"] += cs
            ev_out.append(p); aperte.remove(p)
        for e in entrate.get(t, []):
            N0 = PESO * Eq
            s = e["s"]
            p = dict(e, n=N0 / d.Pf[t, s], nh=N0 / d.Pf[t, h], pnl=0.0, costo=0.0, N0=N0)
            cs = COMM * 2 * N0 + spread_stock(e["dv"], extra_spread) * N0 + SPREAD_SPY * N0 + SEC * N0
            Eq -= cs; p["costo"] += cs
            aperte.append(p)
        x[t - T0] = Eq / Eprec - 1.0
    for p in aperte:   # non dovrebbe succedere: le uscite sono tutte dentro il calendario
        ev_out.append(p)
    return pd.Series(x, index=d.cal[T0:]), ev_out


def cand_da(ev: pd.DataFrame, d: Dati, rapporto_min=None, calo126=None) -> list:
    v = ev[ev["ok"] & (ev["D"] >= INIZIO)]
    if rapporto_min: v = v[v["rapporto"] >= rapporto_min - 1e-9]
    if calo126 is not None: v = v[v["calo126"] <= calo126]          # calo non calcolabile (NaN) = fuori
    return [dict(s=int(r.s), i1=int(r.i1), dv=float(r.dollari), symbol=r.symbol, D=r.D, anno=int(r.anno)) for r in v.sort_values(["D", "symbol"]).itertuples()]


def cand_controllo(d: Dati, base: list, H: int, seme: int) -> tuple[list, dict]:
    """Stessi simboli e stessa data D; entrata spostata di 250-750 giorni di borsa (verso il futuro o il passato a caso; se esce dal 2016-2024 si prova
    l'altro verso, se non va l'evento cade). Filtri ricalcolati alla nuova data."""
    rng = np.random.default_rng(seme)
    out, st = [], {"spostati": 0, "caduti_calendario": 0, "caduti_filtri": 0}
    for c in base:
        k = int(rng.integers(250, 751)); sgn = 1 if rng.random() < 0.5 else -1
        nuovo = None
        for sg in (sgn, -sgn):
            i1 = c["i1"] + sg * k
            if i1 - 1 - FINESTRA_VOL >= 0 and d.T0 <= i1 and i1 + H <= d.T - 1:
                nuovo = i1; break
        if nuovo is None:
            st["caduti_calendario"] += 1; continue
        ok, _, dv, _ = filtro_entrata(d.Craw, d.dollari, d.valido, c["s"], nuovo)
        if not ok:
            st["caduti_filtri"] += 1; continue
        st["spostati"] += 1
        out.append(dict(c, i1=nuovo, dv=dv))
    out.sort(key=lambda z: (z["i1"], z["symbol"]))
    return out, st


# ------------------------------------------------------------------ esame
def misura(x, spy_r, cont):
    ex = E.esame(x, spy_r, contanti=cont)
    return ex


def registra(riga: dict) -> None:
    nuovo = not REGISTRO.exists()
    with REGISTRO.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLONNE)
        if nuovo: w.writeheader()
        w.writerow({k: riga.get(k, "") for k in COLONNE})


def commit() -> str:
    c = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=str(QUI)).stdout.strip()
    return f"{c} (codice della prova non committato)"


def main():
    RIS.mkdir(exist_ok=True)
    d = carica()
    ev = eventi_validi(d)
    ev.drop(columns=["p"]).to_csv(RIS / "eventi.csv", index=False)
    pt = porta(d, ev)
    (RIS / "porta.json").write_text(json.dumps(pt, indent=1, default=str), encoding="utf-8")
    print("PORTA", "PASSA" if pt["passa"] else "NON PASSA", "eventi con prezzi e filtri", pt["con_prezzi_e_filtri"], "per anno", pt["per_anno"])
    print("rapporto>=2 per anno", pt["rapporto_2_per_anno"], "scartati", pt["scartati_per_motivo"])
    if "--porta" in sys.argv or not pt["passa"]:
        if not pt["passa"]:
            for v, p in VARIANTI.items():
                registra({"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 109, "variante": v, "parametri": json.dumps(p, ensure_ascii=False),
                          "scala_di_tempo": SCALA, "commit": commit(), "commit_regole": COMMIT_REGOLE, "seme": SEME, "esito": "NON MISURABILE", "note": "porta di copertura non passata"})
        return
    spy_all = barre_alpaca("SPY", "1Day", "2016-01-01", "2024-12-31", "all")
    spy_all.index = spy_all.index.tz_localize(None).normalize(); vault.controlla_serie(spy_all)
    x_idx = d.cal[d.T0:]
    spy_r = spy_all["Close"].reindex(x_idx).pct_change()
    spy_r.iloc[0] = np.nan
    cont = contanti_giornalieri(x_idx)
    cn = cont.to_numpy()
    iwm_r = pd.Series(d.Pf[:, d.col["IWM"]], index=d.cal).pct_change().reindex(x_idx)
    spyc = pd.Series(d.Pf[:, d.col["SPY"]], index=d.cal).pct_change().reindex(x_idx)

    risultati, serie, eventi_per_var = {}, {}, {}
    # --- varianti 1-6 e 7 (la 7 per ultima: serve la base della V1)
    base_v1 = cand_da(ev, d)
    for nome, p in VARIANTI.items():
        try:
            if p.get("controllo"):
                cand, stc = cand_controllo(d, base_v1, p["H"], SEME)
                note_extra = f"controllo: {stc}"
            else:
                cand = cand_da(ev, d, p.get("rapporto_min"), p.get("calo126")); note_extra = ""
            scelti, st = seleziona(d, cand, p["H"])
            x, evo = simula(d, scelti, p["hedge"], cont=cn)
            serie[nome] = x; eventi_per_var[nome] = evo
            risultati[nome] = dict(st=st, n=len(scelti), note=note_extra)
        except Exception as e:
            traceback.print_exc()
            registra({"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 109, "variante": nome, "parametri": json.dumps(p, ensure_ascii=False),
                      "scala_di_tempo": SCALA, "commit": commit(), "commit_regole": COMMIT_REGOLE, "seme": SEME, "esito": "ERRORE", "note": repr(e)[:300]})
            risultati[nome] = None
    # --- 200 controlli a caso per il percentile (la V7 ufficiale è il seme 109)
    sh_ctrl = []
    for k in range(N_CONTROLLI):
        cand, _ = cand_controllo(d, base_v1, 63, SEME + 1 + k)
        sc, _ = seleziona(d, cand, 63)
        xk, _ = simula(d, sc, "SPY", cont=cn)
        sh_ctrl.append(E.misure(xk - cont)["sharpe"])
    # --- esame
    tutti = []
    for nome, x in serie.items():
        m = E.misure(x - cont); tutti.append({"sharpe": m["sharpe"], "giorni": m["giorni"]})
    vl = C.v_simmetrica(tutti); sr_prove = vl if len(vl) >= 2 else [t["sharpe"] for t in tutti]
    sh_v1 = E.misure(serie["V1"] - cont)["sharpe"] if "V1" in serie else float("nan")
    perc = float((np.array(sh_ctrl) < sh_v1).mean())
    p95 = float(np.percentile(sh_ctrl, 95))
    for nome, x in serie.items():
        p = VARIANTI[nome]
        cf = iwm_r if p["hedge"] == "IWM" else spyc
        ex = E.esame(x, spy_r, contanti=cont)
        m, iv = ex["misure"], ex["in_vigore"]
        n_eff = min(iv["giorni_efficaci"], m["giorni"])
        pr = {k: C.sharpe_corretto(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"], sr_prove, n) for k, n in
              (("N7", N_SCONTO), ("N10", N_VICINE), ("Ntutte_prove", N_TUTTE_PROVE), ("Ntutte_righe", N_TUTTE_RIGHE))}
        evo = eventi_per_var[nome]; st = risultati[nome]["st"]
        n_ev = len(evo)
        costo_ev = float(np.mean([e["costo"] / e["N0"] for e in evo])) if n_ev else float("nan")
        lordo = float(np.mean([e["pnl"] / e["N0"] for e in evo])) if n_ev else float("nan")
        netto = float(np.mean([(e["pnl"] - e["costo"]) / e["N0"] for e in evo])) if n_ev else float("nan")
        quota = st["saltati_tetto"] / max(1, st["saltati_tetto"] + n_ev)
        # correlazione con SPY e IWM (rendimento oltre i contanti)
        xe = (x - cont)
        corr_spy = float(xe.corr(spyc)); corr_iwm = float(xe.corr(iwm_r))
        motivi = []
        if not m["annuo_somma"] > 0: motivi.append("oltre i contanti non positivo")
        if ex["esame"]["anni_non_positivi"]: motivi.append("anni non positivi " + ",".join(map(str, ex["esame"]["anni_non_positivi"])))
        if iv["t_robusto"] < E.SOGLIA_T: motivi.append(f"t robusto {iv['t_robusto']:.2f} sotto 3")
        if pr["N7"] < 0.80: motivi.append(f"probabilita' con sconto N=7 {pr['N7']:.2f} sotto 0,80")
        pspy = ex["confronto_spy"]["probabilita_di_battere_lo_spy"]
        if not (pspy >= 0.80 and ex["confronto_spy"]["sharpe_piu_alto"]): motivi.append(f"non batte lo SPY (probabilita' {pspy:.2f})")
        if nome == "V1" and not sh_v1 > p95: motivi.append(f"V1 sotto il 95° percentile del controllo ({perc:.2f}; soglia Sharpe {p95:.2f})")
        if quota > 0.40: motivi.append(f"eventi saltati per il tetto {quota*100:.0f}% (oltre 40%)")
        if nome == "V7": motivi = ["controllo (non giudicato)"]
        risultati[nome].update(dict(sharpe=m["sharpe"], annuo_composto=m["annuo_composto"], discesa=m["discesa_max"], giorni=m["giorni"], t=iv["t_robusto"],
                                    t_semplice=iv["t_semplice"], giorni_efficaci=n_eff, prob=pr, prob_spy=pspy, sharpe_spy=ex["confronto_spy"]["misure"]["sharpe"],
                                    anni=ex["per_anno"], anni_neg=ex["esame"]["anni_non_positivi"], quota_saltata=quota, costo_medio=costo_ev, lordo=lordo, netto=netto,
                                    corr_spy=corr_spy, corr_iwm=corr_iwm, motivi=motivi, passa=(not motivi) and nome != "V7", operazioni=n_ev,
                                    per_anno_composto=ex["per_anno_composto"], per_anno_eventi={int(a): int(sum(1 for e in evo if e["anno"] == a)) for a in range(2016, 2025)}))
        r = risultati[nome]
        esito = "PASSA L'ESAME" if r["passa"] else ("CONTROLLO" if nome == "V7" else "NON PASSA: " + "; ".join(motivi))
        parametri = json.dumps({**p, "peso": PESO, "tetto": TETTO, "prestito": PRESTITO, "comm": COMM, "sec": SEC}, ensure_ascii=False, sort_keys=True)
        registra({"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 109, "variante": nome, "parametri": parametri,
                  "impronta_parametri": hashlib.sha1(parametri.encode()).hexdigest()[:10], "scala_di_tempo": SCALA, "commit": commit(), "commit_regole": COMMIT_REGOLE,
                  "seme": SEME, "giorni": m["giorni"], "operazioni": n_ev, "sharpe_oltre_contanti": round(m["sharpe"], 4), "annuo_composto_oltre_contanti": round(m["annuo_composto"], 4),
                  "discesa_max": round(m["discesa_max"], 4), "t_robusto": round(iv["t_robusto"], 3), "prob_sconto_N7": round(pr["N7"], 4), "prob_N10": round(pr["N10"], 4),
                  "prob_Ntutte_prove": round(pr["Ntutte_prove"], 4), "prob_Ntutte_righe": round(pr["Ntutte_righe"], 4), "prob_battere_spy": round(pspy, 4),
                  "percentile_controllo": round(perc, 3) if nome == "V1" else "", "anni_non_positivi": ",".join(map(str, r["anni_neg"])), "quota_saltata_tetto": round(quota, 3),
                  "costo_medio_per_evento": round(costo_ev, 5), "esito": esito, "note": r["note"] + f" | {st}"})
        xe.to_csv(RIS / f"giornaliero_{nome}.csv", header=["rendimento_oltre_contanti"])
        pd.DataFrame([{k: e[k] for k in ("symbol", "D", "anno", "i1", "ex", "dv", "N0", "pnl", "costo")} for e in evo]).to_csv(RIS / f"eventi_{nome}.csv", index=False)

    # --- accanto: V1 al contrario, sensibilità (non sono varianti)
    acc = {}
    scelti1, _ = seleziona(d, base_v1, 63)
    def riga(nome, x, evo):
        ex = E.esame(x, spy_r, contanti=cont); m = ex["misure"]
        acc[nome] = dict(sharpe=m["sharpe"], annuo_composto=m["annuo_composto"], discesa=m["discesa_max"], t=ex["in_vigore"]["t_robusto"], anni_neg=ex["esame"]["anni_non_positivi"],
                         eventi=len(evo), per_anno=ex["per_anno"])
    x, evo = simula(d, scelti1, "SPY", dirz=+1, cont=cn); riga("V1_lungo_invece_di_corto", x, evo)
    for pr_ in (0.08, 0.40):
        x, evo = simula(d, scelti1, "SPY", prestito=pr_, cont=cn); riga(f"V1_prestito_{int(pr_*100)}", x, evo)
    x, evo = simula(d, scelti1, "SPY", extra_spread=0.0010, cont=cn); riga("V1_scarti_piu_0,10", x, evo)
    rng = np.random.default_rng(SEME); tieni = rng.random(len(base_v1)) >= 1 / 3     # un terzo non prestabile: tolto prima del tetto
    sc3, _ = seleziona(d, [c for c, t in zip(base_v1, tieni) if t], 63)
    x, evo = simula(d, sc3, "SPY", cont=cn); riga("V1_un_terzo_non_prestabile", x, evo)
    out = {"porta": pt, "varianti": risultati, "accanto": acc, "controlli_sharpe": sh_ctrl, "p95_controllo": p95, "percentile_V1": perc, "V": sr_prove,
           "sharpe_spy_tenuto": E.misure(spy_r.dropna() - cont.reindex(spy_r.dropna().index))["sharpe"],
           "eventi_per_anno_V1": risultati["V1"]["per_anno_eventi"] if risultati.get("V1") else None}
    (RIS / "risultati.json").write_text(json.dumps(out, indent=1, default=str), encoding="utf-8")
    for nome in VARIANTI:
        r = risultati.get(nome)
        if r: print(f"{nome}: eventi {r['operazioni']} sharpe {r['sharpe']:.2f} t {r['t']:.2f} pN7 {r['prob']['N7']:.2f} spy {r['prob_spy']:.2f} anni neg {r['anni_neg']} -> {'passa' if r['passa'] else 'no'}")
    print("controllo p95", round(p95, 2), "percentile V1", perc)


if __name__ == "__main__":
    main()
