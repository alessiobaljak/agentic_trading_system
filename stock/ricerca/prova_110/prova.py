"""Prova 110: il debito di margine dei clienti (FINRA): fuori dalla borsa quando la leva dei risparmiatori si ritira. Regole: REGOLE.md.

    python3 -m stock.ricerca.prova_110.prova            # 7 varianti, registrate in varianti.csv (solo aggiunta), risultati/ e RISULTATI.md non scritto da qui
    python3 -m stock.ricerca.prova_110.prova --prova    # come sopra senza registrare
Periodo di sviluppo: nessun dato dopo il 31/12/2024 (vault.taglia). Seme 110. Ritardo del dato: il mese M si usa dal primo giorno di borsa
dopo la fine del mese M+1 (`data_uso`).
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
import subprocess
import sys
import traceback
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import vault
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_018 import conto as C

QUI = Path(__file__).parent
DATI = QUI / "dati"
RIS = QUI / "risultati"
REGISTRO = QUI / "varianti.csv"
SPY_CSV = QUI.parent / "dati" / "SPY.csv"
FINRA_CSV = DATI / "p110_finra_margine.csv"
SEME = 110
N_CASO = 1000
SFASAMENTO_MIN = 12
COMM_M, SCARTO = 0.0005, 0.0001          # per gamba, a mercato; solo quando lo stato cambia
COSTO = COMM_M + SCARTO
INIZIO, FINE = "2016-01-01", "2024-12-31"
INIZIO2, FINE2 = "1998-01-01", "2015-12-31"
GIORNI = 252
N_SCONTO = 7
N_ALTRI = {"N=10 (7 + vicine 75, 82, 28)": 10, "N=109 (tutte)": 109}
SCALA = "mesi (segnale a fine mese, ordine all'apertura del primo giorno di borsa del mese dopo); conto su giorni di borsa, 252 l'anno"
VARIANTI = {
    "V1": "fuori se DD <= -10%", "V2": "fuori se DD <= -5%", "V3": "fuori se G12 < 0", "V4": "fuori se G12 > +40%",
    "V5": "fuori se z di R > +1", "V6": "fuori se G12 < 0 o G12 > +40%",
    "V7": "controllo a caso: come la V1 con la sequenza dei mesi sfasata (1000 sfasamenti >= 12 mesi, seme 110)"}
COLONNE = ["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "commit", "seme", "giorni", "cambi_di_stato",
           "sharpe_oltre_contanti", "annuo_composto_oltre_contanti", "discesa_max", "t_robusto", "prob_sconto7", "prob_battere_spy",
           "anni_non_positivi", "sharpe_tendenza_10_mesi", "esito", "note"]


# ------------------------------------------------------------------ dati
def carica_spy() -> pd.DataFrame:
    d = pd.read_csv(SPY_CSV, index_col=0, parse_dates=True)
    d = vault.taglia(d.sort_index())
    vault.controlla_serie(d)
    return d


def carica_finra() -> pd.DataFrame:
    """Indice = mese (Period M). D = debito; F = saldi liberi (le due colonne sommate, dove esistono)."""
    d = pd.read_csv(FINRA_CSV)
    d.columns = ["m", "D", "F1", "F2"]
    d["m"] = pd.PeriodIndex(d["m"], freq="M")
    d = d.sort_values("m").set_index("m")
    out = pd.DataFrame({"D": d["D"].astype(float), "F": d["F1"].astype(float) + d["F2"].fillna(0.0)})
    mesi = pd.period_range(out.index[0], out.index[-1], freq="M")
    assert len(mesi) == len(out), "mesi mancanti nel file FINRA"
    return out


def data_uso(mesi: pd.PeriodIndex, giorni: pd.DatetimeIndex) -> pd.Series:
    """Per ogni mese M: il primo giorno di borsa dopo la fine del mese M+1 (NaT se il calendario non ci arriva)."""
    fine = np.array([(m + 1).end_time.normalize() for m in mesi], dtype="datetime64[ns]")
    pos = np.searchsorted(giorni.values, fine, side="right")
    ok = pos < len(giorni)
    uso = pd.Series(pd.NaT, index=mesi, dtype="datetime64[ns]")
    uso[ok] = giorni.values[pos[ok]]
    return uso


# ------------------------------------------------------------------ segnali (solo dati usabili)
def segnali_al_giorno(fin: pd.DataFrame, uso: pd.Series, giorno: pd.Timestamp) -> dict:
    """G12, DD, z di R al giorno `giorno` con i soli mesi la cui data d'uso e' <= giorno. Nessun altro dato entra."""
    h = fin[(uso <= giorno).reindex(fin.index).fillna(False).values]
    if len(h) == 0:
        return {"mese": None, "G12": np.nan, "DD": np.nan, "z": np.nan}
    D, F = h["D"].to_numpy(), h["F"].to_numpy()
    n = len(D)
    g12 = D[-1] / D[-13] - 1 if n >= 13 else np.nan
    dd = D[-1] / D[-12:].max() - 1 if n >= 12 else np.nan
    z = np.nan
    if n >= 61:
        R = D / F
        prima = R[-61:-1]                       # i 60 mesi prima di M, M escluso
        sd = prima.std(ddof=1)
        z = (R[-1] - prima.mean()) / sd if sd > 0 else np.nan
    return {"mese": h.index[-1], "G12": float(g12), "DD": float(dd), "z": float(z)}


def fuori(v: str, s: dict) -> bool:
    """True = contanti. Segnale mancante = dentro."""
    g, dd, z = s["G12"], s["DD"], s["z"]
    if v in ("V1", "V7"):
        return bool(dd <= -0.10)
    if v == "V2":
        return bool(dd <= -0.05)
    if v == "V3":
        return bool(g < 0)
    if v == "V4":
        return bool(g > 0.40)
    if v == "V5":
        return bool(z > 1.0)
    if v == "V6":
        return bool(g < 0 or g > 0.40)
    raise ValueError(v)


def mesi_di_applicazione(giorni: pd.DatetimeIndex) -> pd.DataFrame:
    """Per ogni mese A con giorni di borsa: primo giorno di A e ultimo giorno di borsa del mese prima (giorno del segnale)."""
    per = giorni.to_period("M")
    primo = pd.Series(giorni, index=giorni).groupby(per).first()
    ultimo = pd.Series(giorni, index=giorni).groupby(per).last()
    t = pd.DataFrame({"primo": primo})
    t["decisione"] = ultimo.shift(1)
    return t.dropna()


def stati_mensili(fin, uso, giorni, tendenza_dati) -> pd.DataFrame:
    """Tabella per mese di applicazione A: segnali, stati fuori di V1-V6, stato fuori della tendenza (10 mesi e 210 giorni)."""
    app = mesi_di_applicazione(giorni)
    righe = []
    for A, r in app.iterrows():
        s = segnali_al_giorno(fin, uso, r["decisione"])
        riga = {"A": A, "primo": r["primo"], "decisione": r["decisione"], "mese_dato": s["mese"], "G12": s["G12"], "DD": s["DD"], "z": s["z"]}
        for v in ("V1", "V2", "V3", "V4", "V5", "V6"):
            riga[v] = fuori(v, s)
        riga["T10"] = bool(tendenza_dati["t10"].get(r["decisione"], False))
        riga["T210"] = bool(tendenza_dati["t210"].get(r["decisione"], False))
        righe.append(riga)
    return pd.DataFrame(righe).set_index("A")


def tendenza(spy: pd.DataFrame) -> dict:
    """Fuori (True) se la chiusura corretta sta sotto la media: 10 chiusure di fine mese (compreso il mese) e, accanto, 210 giorni."""
    a = spy["Adj Close"]
    per = a.index.to_period("M")
    fine_mese = a.groupby(per).last()
    ultimo_giorno = pd.Series(a.index, index=a.index).groupby(per).last()
    media10 = fine_mese.rolling(10).mean()
    t10 = {ultimo_giorno[m]: bool(fine_mese[m] < media10[m]) for m in fine_mese.index if not np.isnan(media10[m])}
    m210 = a.rolling(210).mean()
    t210 = {d: bool(a[d] < m210[d]) for d in ultimo_giorno.values if not np.isnan(m210[d])}
    return {"t10": t10, "t210": t210}


# ------------------------------------------------------------------ simulazione
def ritorni_spy(spy: pd.DataFrame) -> pd.DataFrame:
    A, C_, O = spy["Adj Close"], spy["Close"], spy["Open"]
    o_adj = O * A / C_
    return pd.DataFrame({"cc": A.pct_change(), "f_in": A / o_adj, "f_out": o_adj / A.shift(1)})


def simula(pos: pd.Series, rit: pd.DataFrame, c: pd.Series) -> tuple[pd.Series, int]:
    """pos[t] in {0,1} = SPY tenuto durante il giorno t (dall'apertura). Ritorna rendimento giornaliero netto dei costi e numero di cambi.
    Il primo giorno non ha cambio (la posizione iniziale c'e' gia'). Cambio: ordine a mercato all'apertura, costo COSTO."""
    r = rit.reindex(pos.index)
    cc = c.reindex(pos.index).fillna(0.0)
    p = pos.to_numpy(float)
    prev = np.concatenate([[p[0]], p[:-1]])
    x = np.where((prev == 1) & (p == 1), r["cc"].to_numpy(),
        np.where((prev == 0) & (p == 0), cc.to_numpy(),
        np.where((prev == 1) & (p == 0), r["f_out"].to_numpy() * (1 + cc.to_numpy()) - 1,
                 r["f_in"].to_numpy() * (1 + cc.to_numpy()) - 1)))
    cambi = (prev != p)
    x = x - cambi * COSTO
    return pd.Series(x, index=pos.index), int(cambi.sum())


def posizione_giornaliera(stato_fuori: pd.Series, giorni: pd.DatetimeIndex) -> pd.Series:
    """stato_fuori indicizzato per mese A; la posizione (1 = SPY) vale per tutti i giorni del mese A."""
    per = giorni.to_period("M")
    s = stato_fuori.reindex(per)
    return pd.Series(1.0 - s.to_numpy(float), index=giorni)


def finestra(idx: pd.DatetimeIndex, a: str, b: str) -> pd.DatetimeIndex:
    return idx[(idx >= a) & (idx <= b)]


def controllo_a_caso(stato: pd.Series, giorni_fin: pd.DatetimeIndex, rit, c, n=N_CASO, seme=SEME):
    """Sfasamenti circolari della sequenza mensile degli stati di V1 (almeno 12 mesi, in entrambe le direzioni del cerchio)."""
    rng = np.random.default_rng(seme)
    L = len(stato)
    ks = rng.integers(SFASAMENTO_MIN, L - SFASAMENTO_MIN + 1, size=n)
    sh = np.empty(n)
    base = stato.to_numpy(bool)
    for i, k in enumerate(ks):
        sf = pd.Series(np.roll(base, int(k)), index=stato.index)
        x, _ = simula(posizione_giornaliera(sf, giorni_fin), rit, c)
        sh[i] = E.sharpe(x - c.reindex(x.index).fillna(0.0))
    return ks, sh


# ------------------------------------------------------------------ esame
def esame_variante(x: pd.Series, spy_r: pd.Series, c: pd.Series, tutti: list) -> dict:
    ex = E.esame(x, spy_r, contanti=c)
    m, iv = ex["misure"], ex["in_vigore"]
    n_eff = min(iv["giorni_efficaci"], m["giorni"])
    vl = C.v_simmetrica(tutti)
    sr_prove = vl if len(vl) >= 2 else [t["sharpe"] for t in tutti]
    p7 = C.sharpe_corretto(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"], sr_prove, N_SCONTO)
    altri = {k: C.sharpe_corretto(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"], sr_prove, nn) for k, nn in N_ALTRI.items()}
    msp = ex["confronto_spy"]["misure"]
    p_spy = ex["confronto_spy"]["probabilita_di_battere_lo_spy"]
    neg = ex["esame"]["anni_non_positivi"]
    motivi = []
    if not m["annuo_somma"] > 0:
        motivi.append("oltre i contanti non positivo")
    if neg:
        motivi.append("anni non positivi " + ",".join(map(str, neg)))
    if iv["t_robusto"] < E.SOGLIA_T:
        motivi.append(f"t robusto {iv['t_robusto']:.2f} sotto 3")
    if not p7 >= E.SOGLIA_PROBABILITA:
        motivi.append(f"probabilita' con sconto N=7 {p7:.2f} sotto 0,80")
    if not p_spy >= E.SOGLIA_PROBABILITA:
        motivi.append(f"non batte lo SPY (probabilita' {p_spy:.2f})")
    return {"giorni": m["giorni"], "sharpe": m["sharpe"], "annuo_composto_oltre": m["annuo_composto"], "discesa_max": m["discesa_max"],
            "t_robusto": iv["t_robusto"], "giorni_efficaci": n_eff, "prob_sconto7": p7, "prob_altri_N": altri, "prob_senza_sconto": iv["probabilita"],
            "prob_battere_spy": p_spy, "sharpe_spy": msp["sharpe"], "per_anno_somma": ex["per_anno"], "per_anno_composto": ex["per_anno_composto"],
            "anni_non_positivi": neg, "motivi": motivi, "asimmetria": m["asimmetria"], "curtosi": m["curtosi"]}


def perdita_finestra(x: pd.Series, a: str, b: str) -> float:
    return float((1 + x[(x.index >= a) & (x.index <= b)]).prod() - 1)


def discese_spy(spy: pd.DataFrame, a: str, b: str):
    """Massimo e minimo della chiusura corretta di SPY nella finestra (data del picco prima della data del fondo)."""
    s = spy["Adj Close"][a:b]
    picco_fino = s.cummax()
    dd = s / picco_fino - 1
    fondo = dd.idxmin()
    picco = s[:fondo].idxmax()
    return picco, fondo


# ------------------------------------------------------------------ registro
def impronta(v) -> str:
    return hashlib.sha1(json.dumps(v, sort_keys=True, default=str).encode()).hexdigest()[:10]


def commit() -> str:
    try:
        c = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=QUI).stdout.strip()
    except Exception:
        c = "?"
    return f"{c} (codice della prova non ancora committato)"


def _f(x):
    return "" if x is None or (isinstance(x, float) and not np.isfinite(x)) else (f"{x:.4f}" if isinstance(x, float) else x)


def registra(riga: dict) -> None:
    nuovo = not REGISTRO.exists()
    with REGISTRO.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLONNE)
        if nuovo:
            w.writeheader()
        w.writerow({k: _f(riga.get(k, "")) for k in COLONNE})


def mesi_fuori_per_anno(stati: pd.DataFrame, v: str, a: str, b: str) -> dict:
    s = stati[(stati["primo"] >= a) & (stati["primo"] <= b)]
    return {int(an): int(g[v].sum()) for an, g in s.groupby(s["primo"].dt.year)}


def esegui(registra_righe: bool = True) -> dict:
    RIS.mkdir(parents=True, exist_ok=True)
    spy = carica_spy()
    fin = carica_finra()
    giorni = spy.index
    # `uso` come serie per mese, con le sole date d'uso fino al 31/12/2024 (le altre restano NaT = non usabili)
    uso_m = data_uso(fin.index, giorni)
    uso_m[uso_m > vault.FINE_SVILUPPO] = pd.NaT
    fin_u = fin[uso_m.notna()]
    uso_m = uso_m[uso_m.notna()]
    rit = ritorni_spy(spy)
    c = contanti_giornalieri(giorni)
    td = tendenza(spy)
    stati = stati_mensili(fin_u, uso_m, giorni, td)
    stati = stati[stati["primo"] <= vault.FINE_SVILUPPO]
    spy_r = rit["cc"]
    ora = datetime.now(timezone.utc).isoformat(timespec="seconds")
    cm = commit()
    out = {"finestre": {}}
    esiti = {}
    for tag, (a, b) in (("2016-2024", (INIZIO, FINE)), ("1998-2015", (INIZIO2, FINE2))):
        gg = finestra(giorni, a, b)
        st = stati[(stati["primo"] >= gg[0])].copy()
        if tag == "1998-2015":
            st = st[st["mese_dato"].notna() & st["G12"].notna()]
            gg = gg[gg >= st["primo"].iloc[0]]
        st = st[st["primo"] <= gg[-1]]
        serie, cambi = {}, {}
        for v in ("V1", "V2", "V3", "V4", "V5", "V6", "T10", "T210"):
            pos = posizione_giornaliera(st[v], gg)
            serie[v], cambi[v] = simula(pos, rit, c)
        serie["SPY"] = spy_r.reindex(gg)
        serie["SPY"].iloc[0] = rit["cc"].iloc[rit.index.get_loc(gg[0])]
        vault.controlla_serie(pd.DataFrame(serie))
        out["finestre"][tag] = {"gg": gg, "st": st, "serie": serie, "cambi": cambi}
    # ---- finestra di giudizio
    W = out["finestre"]["2016-2024"]
    ser, camb, st = W["serie"], W["cambi"], W["st"]
    spy_w = ser["SPY"]
    cw = c.reindex(spy_w.index)
    # ---- V7: controllo a caso
    ks, sh_caso = controllo_a_caso(st["V1"], W["gg"], rit, c)
    p5, p50, p95 = (float(np.percentile(sh_caso, q)) for q in (5, 50, 95))
    # ---- misure
    nomi = ["V1", "V2", "V3", "V4", "V5", "V6"]
    tutti = [{"sharpe": E.sharpe(ser[v] - cw), "giorni": len(ser[v])} for v in nomi] + [{"sharpe": p50, "giorni": len(ser["V1"])}]
    ris = {v: esame_variante(ser[v], spy_w, c, tutti) for v in nomi}
    tend = {k: esame_variante(ser[k], spy_w, c, tutti) for k in ("T10", "T210")}
    sh_spy = E.sharpe(spy_w - cw)
    migliore = max(nomi, key=lambda v: ris[v]["sharpe"])
    # ---- seconda storia
    W2 = out["finestre"]["1998-2015"]
    s2 = W2["serie"]; c2 = c.reindex(W2["gg"])
    seconda = {v: {"sharpe": E.sharpe(s2[v] - c2), "annuo_composto": E.misure(s2[v] - c2)["annuo_composto"], "discesa_max": E.misure(s2[v] - c2)["discesa_max"],
                   "cambi": W2["cambi"].get(v)} for v in nomi + ["T10", "T210"]}
    seconda["SPY"] = {"sharpe": E.sharpe(s2["SPY"] - c2), "annuo_composto": E.misure(s2["SPY"] - c2)["annuo_composto"], "discesa_max": E.misure(s2["SPY"] - c2)["discesa_max"]}
    discese = {}
    for nome, (a, b) in {"2000-2002": ("2000-01-01", "2002-12-31"), "2007-2009": ("2007-01-01", "2009-12-31")}.items():
        picco, fondo = discese_spy(spy, a, b)
        pd_, pv1 = perdita_finestra(s2["SPY"], str(picco + pd.Timedelta(days=1))[:10], str(fondo)[:10]), perdita_finestra(s2["V1"], str(picco + pd.Timedelta(days=1))[:10], str(fondo)[:10])
        discese[nome] = {"picco": str(picco.date()), "fondo": str(fondo.date()), "spy": pd_, "v1": pv1, "evitata_meta": bool(pv1 >= 0.5 * pd_)}   # perdite negative: v1 >= meta' di spy
    # ---- accanto
    stato_t10 = st["T10"].astype(bool)
    corr_stato = {v: float(np.corrcoef(st[v].astype(float), stato_t10.astype(float))[0, 1]) if st[v].astype(float).std() > 0 and stato_t10.astype(float).std() > 0 else float("nan") for v in nomi}
    accanto = {"mesi_fuori_per_anno": {v: mesi_fuori_per_anno(st, v, INIZIO, FINE) for v in nomi + ["T10"]},
               "anni_2018_2020_2022": {v: {a: ris[v]["per_anno_composto"].get(a) for a in (2018, 2020, 2022)} for v in nomi},
               "anni_spy": {a: float((1 + (spy_w - cw)[spy_w.index.year == a]).prod() - 1) for a in (2018, 2020, 2022)},
               "correlazione_stato_fuori_con_tendenza10": corr_stato, "spy_sempre_tenuto_sharpe": sh_spy}
    # ---- esame scritto prima
    cond = {}
    for v in nomi:
        r = ris[v]
        cond[v] = {"esame_motivi": r["motivi"], "cambi_6": camb[v] >= 6, "sopra_p95_controllo": bool(r["sharpe"] > p95),
                   "batte_tendenza10": bool(r["sharpe"] > tend["T10"]["sharpe"]), "batte_tendenza210": bool(r["sharpe"] > tend["T210"]["sharpe"]),
                   "sharpe_piu_alto_spy": bool(r["sharpe"] > sh_spy)}
    v1_ok_seconda = any(d["evitata_meta"] for d in discese.values())
    esito = {v: bool(not cond[v]["esame_motivi"] and cond[v]["cambi_6"] and cond[v]["sopra_p95_controllo"] and cond[v]["batte_tendenza10"]
                     and cond[v]["sharpe_piu_alto_spy"]) for v in nomi}
    risultato = {"migliore": migliore, "ris": ris, "tendenza": tend, "p5_p50_p95_controllo": [p5, p50, p95], "controllo_sharpe": sh_caso.tolist(),
                 "cambi": camb, "seconda_storia": seconda, "discese": discese, "v1_evita_almeno_una_discesa": v1_ok_seconda,
                 "accanto": accanto, "condizioni": cond, "passa_per_variante": esito, "sharpe_spy": sh_spy}
    (RIS / "risultati.json").write_text(json.dumps(risultato, indent=1, ensure_ascii=False, default=float), encoding="utf-8")
    pd.DataFrame(ser).to_csv(RIS / "serie_giornaliere_2016_2024.csv.gz")
    st.to_csv(RIS / "stati_mensili_2016_2024.csv")
    # ---- registro
    if registra_righe:
        for v in nomi:
            r = ris[v]
            par = {"regola": VARIANTI[v], "costo": COSTO, "ritardo": "primo giorno di borsa dopo la fine di M+1"}
            registra({"ora_utc": ora, "prova": 110, "variante": v, "parametri": json.dumps(par, ensure_ascii=False), "impronta_parametri": impronta(par),
                      "scala_di_tempo": SCALA, "commit": cm, "seme": SEME, "giorni": r["giorni"], "cambi_di_stato": camb[v],
                      "sharpe_oltre_contanti": r["sharpe"], "annuo_composto_oltre_contanti": r["annuo_composto_oltre"], "discesa_max": r["discesa_max"],
                      "t_robusto": r["t_robusto"], "prob_sconto7": r["prob_sconto7"], "prob_battere_spy": r["prob_battere_spy"],
                      "anni_non_positivi": ",".join(map(str, r["anni_non_positivi"])), "sharpe_tendenza_10_mesi": tend["T10"]["sharpe"],
                      "esito": "calcolata", "note": "; ".join(r["motivi"]) + (" | supera tutte le condizioni" if esito[v] else " | non passa")})
        par = {"regola": VARIANTI["V7"], "sfasamenti": N_CASO, "minimo_mesi": SFASAMENTO_MIN, "seme": SEME}
        registra({"ora_utc": ora, "prova": 110, "variante": "V7", "parametri": json.dumps(par, ensure_ascii=False), "impronta_parametri": impronta(par),
                  "scala_di_tempo": SCALA, "commit": cm, "seme": SEME, "giorni": len(spy_w), "cambi_di_stato": "",
                  "sharpe_oltre_contanti": p50, "sharpe_tendenza_10_mesi": tend["T10"]["sharpe"], "esito": "calcolata",
                  "note": f"Sharpe mediano dei 1000 sfasamenti; 5%={p5:.3f} 50%={p50:.3f} 95%={p95:.3f}; V1 ={ris['V1']['sharpe']:.3f}"})
    return risultato


if __name__ == "__main__":
    reg = "--prova" not in sys.argv
    if reg and REGISTRO.exists():
        raise SystemExit("varianti.csv esiste gia': il registro e' in sola aggiunta; usa --prova per rifare i conti senza registrare")
    try:
        o = esegui(registra_righe=reg)
    except Exception as ex:
        if reg:
            registra({"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 110, "variante": "TUTTE", "seme": SEME,
                      "esito": "FALLITA", "note": (str(ex) + " | " + traceback.format_exc(limit=3).replace("\n", " | "))[:300]})
        raise
    L = [f"migliore {o['migliore']}; Sharpe SPY oltre i contanti {o['sharpe_spy']:.2f}; tendenza 10 mesi {o['tendenza']['T10']['sharpe']:.2f}, 210 giorni {o['tendenza']['T210']['sharpe']:.2f}",
         f"controllo a caso Sharpe 5/50/95%: " + " / ".join(f"{x:.2f}" for x in o["p5_p50_p95_controllo"])]
    for v, r in o["ris"].items():
        L.append(f"{v}: Sharpe {r['sharpe']:.2f} t {r['t_robusto']:.2f} cambi {o['cambi'][v]} anni neg {r['anni_non_positivi']} p7 {r['prob_sconto7']:.2f} pSPY {r['prob_battere_spy']:.2f} passa {o['passa_per_variante'][v]}")
    L.append(f"discese V1: {json.dumps(o['discese'])}")
    print("\n".join(L[:20]))
