"""Prova 114: la fine del silenzio dopo la quotazione (25 e 10 giorni di calendario), lunghi i titoli nuovi, corto lo SPY. Regole: REGOLE.md (commit 3294675).

    python3 -m stock.ricerca.prova_114.prova            # 7 varianti (registrate in varianti.csv, solo aggiunta) + accanto
Seme 114. Dati fino al 31/12/2024 (vault.taglia). Risultati completi in risultati/. Nessun dato nuovo oltre a quelli scaricati da scarica.py."""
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
QUOTAZIONI = QUI.parent / "prova_007" / "risultati" / "quotazioni_prese.csv"
BARRE = QUI.parent / "dati" / "prova007_giornalieri_candidati.csv.gz"
COMMIT_REGOLE = "3294675"
SEME = 114
INIZIO = pd.Timestamp("2016-01-04")
PESO, TETTO = 0.10, 10
COSTI = dict(comm=0.0005, nuova=0.0010, vecchia=0.0005, spy=0.0002, sec=0.0000206, prestito=0.03)
COSTI_META = dict(COSTI, comm=0.0002, nuova=0.0005, vecchia=0.00025, spy=0.0001)   # accanto: ordini con limite (meta' dello scarto)
MARG_LUNGO, MARG_CORTO, MARG_FISSO = 0.25, 0.30, 5.0
GIORNI_NUOVA = 30
N_CASO = 200
N_SCONTO = {"N=4": 4, "N=7": 7, "N=114": 114}
SHARPE_SPY = 0.73
SCALA = "giorni di borsa (SPY); ordini alla chiusura; E = giorno 1 + k giorni di calendario in avanti; conto su 252 giorni; prestito per giorno di calendario /365"
VARIANTI = {
    "V1": dict(descrizione="E25: entrata chiusura E-3, uscita chiusura E+1", k=25, pre=3, post=1),
    "V2": dict(descrizione="E25: entrata chiusura E-1, uscita chiusura E+2", k=25, pre=1, post=2),
    "V3": dict(descrizione="E10: come V1", k=10, pre=3, post=1),
    "V4": dict(descrizione="come V1, valore scambiato del giorno 1 almeno 100 milioni", k=25, pre=3, post=1, dv_min=100e6),
    "V5": dict(descrizione="controllo date A: come V1 con +17 giorni", k=17, pre=3, post=1),
    "V6": dict(descrizione="controllo date B: come V1 con +33 giorni", k=33, pre=3, post=1),
    "V7": dict(descrizione="controllo a caso: stessi titoli di V1, 4 notti, entrata a caso fra giorno di vita 30 e 120 (seme 114)", k=25, pre=3, post=1, controllo=True),
}
COLONNE = ["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "commit", "commit_regole", "seme", "giorni", "operazioni",
           "sharpe_oltre_contanti", "annuo_composto_oltre_contanti", "discesa_max", "t_robusto", "prob_N4", "prob_N7", "prob_N114", "prob_battere_spy",
           "anni_non_positivi", "quota_saltata_tetto", "costo_medio_per_evento", "esito", "note"]


# ------------------------------------------------------------------ calendario: nessun prezzo, solo date
def data_E(giorno1, k, cal) -> int:
    """Indice di E: primo giorno di borsa con data uguale o successiva a giorno 1 + k giorni di calendario (regole, chiarimento del 19 dicembre)."""
    return int(cal.searchsorted(pd.Timestamp(giorno1) + pd.Timedelta(days=int(k)), side="left"))


# ------------------------------------------------------------------ filtri nuovi
def simboli_non_quotazioni(azioni: dict, quot: pd.DataFrame) -> dict:
    """Simboli da togliere: simbolo nuovo di un cambio di nome o di uno scorporo (qualunque data 2016-2024); per le fusioni (nei dati Alpaca non c'e' un
    simbolo nuovo) il simbolo della societa' che incorpora quando la fusione e' entro 10 giorni di calendario dal giorno 1 (altrimenti una quotazione
    che compra un'altra societa' anni dopo sarebbe tolta). Ritorna simbolo -> motivo."""
    out = {}
    for r in azioni.get("name_change", []):
        out.setdefault(r["new_symbol"], "cambio di nome")
    for r in azioni.get("spin_off", []):
        out.setdefault(r["new_symbol"], "scorporo")
    g1 = dict(zip(quot["simbolo"], quot["ora"]))
    for tipo in ("stock_merger", "stock_and_cash_merger", "cash_merger"):
        for r in azioni.get(tipo, []):
            for campo in ("acquirer_symbol", "acquiree_symbol"):
                s = r.get(campo)
                if s in g1 and abs((pd.Timestamp(r["effective_date"]) - g1[s]).days) <= 10:
                    out.setdefault(s, "fusione")
    return out


def barre_mancanti(valido_col: np.ndarray, i1: int, n=40) -> int:
    """Giorni di borsa senza barra nei 40 giorni dopo il primo (indici i1+1 .. i1+40)."""
    f = valido_col[i1 + 1:i1 + 1 + n]
    return int(n - f.sum()) if len(f) == n else int(n - f.sum())


# ------------------------------------------------------------------ dati
class Dati:
    pass


def carica() -> Dati:
    d = Dati()
    q = pd.read_csv(QUOTAZIONI, parse_dates=["ora"], dtype={"simbolo": str}, keep_default_na=False)
    q = vault.taglia(q.set_index("ora")).reset_index()
    spy = barre_alpaca("SPY", "1Day", "2016-01-01", "2024-12-31", "all")
    spy.index = spy.index.tz_localize(None).normalize()
    spy = vault.taglia(spy); vault.controlla_serie(spy)
    spy = spy[spy.index >= INIZIO]
    d.cal = pd.DatetimeIndex(spy.index); d.T = len(d.cal)
    d.S = spy["Close"].to_numpy(float)
    b = pd.read_csv(BARRE, parse_dates=["ora"], dtype={"simbolo": str}, keep_default_na=False, na_values={"PrezzoMedio": [""]})
    b = vault.taglia(b.set_index("ora")).reset_index(); vault.controlla_serie(b["ora"])
    b = b[b["simbolo"].isin(set(q["simbolo"]))].drop_duplicates(["ora", "simbolo"])
    piv = b.pivot(index="ora", columns="simbolo", values="Close").reindex(d.cal)
    d.col = {s: i for i, s in enumerate(piv.columns)}
    d.valido = ~piv.isna().to_numpy()
    d.P = piv.ffill().to_numpy(float)
    d.ultimo = np.array([d.T - 1 - d.valido[::-1, j].argmax() if d.valido[:, j].any() else -1 for j in range(piv.shape[1])])
    d.q = q.sort_values(["ora", "simbolo"]).reset_index(drop=True)
    d.azioni = json.loads((DATI / "azioni_societarie.json").read_text())
    return d


def eventi_base(d: Dati) -> tuple[pd.DataFrame, dict]:
    """Quotazioni dopo i filtri nuovi (stesso insieme per tutte le varianti). Ritorna (tabella con s, i1; conti)."""
    fuori = simboli_non_quotazioni(d.azioni, d.q)
    righe, st = [], {"quotazioni": len(d.q), "tolti_cambio_di_nome": 0, "tolti_scorporo": 0, "tolti_fusione": 0, "tolti_barre_mancanti": 0, "senza_giorno1_nel_calendario": 0}
    for r in d.q.itertuples():
        if r.simbolo in fuori:
            st["tolti_" + fuori[r.simbolo].replace(" ", "_")] += 1; continue
        if r.ora not in d.cal or r.simbolo not in d.col:
            st["senza_giorno1_nel_calendario"] += 1; continue
        s, i1 = d.col[r.simbolo], int(d.cal.get_loc(r.ora))
        if barre_mancanti(d.valido[:, s], i1) > 3:
            st["tolti_barre_mancanti"] += 1; continue
        righe.append(dict(symbol=r.simbolo, s=s, giorno1=r.ora, i1=i1, dv=float(r.dollari)))
    st["restano"] = len(righe)
    return pd.DataFrame(righe), st


# ------------------------------------------------------------------ selezione e conto
def candidati(d: Dati, ev: pd.DataFrame, p: dict) -> list:
    out = []
    for r in ev.itertuples():
        if p.get("dv_min") and r.dv < p["dv_min"]:
            continue
        e = data_E(r.giorno1, p["k"], d.cal)
        out.append(dict(symbol=r.symbol, s=r.s, i1=r.i1, dv=r.dv, E=e, en=e - p["pre"], ex=e + p["post"], anno=int(d.cal[min(e, d.T - 1)].year)))
    return sorted(out, key=lambda c: (c["en"], c["symbol"]))


def seleziona(d: Dati, cand: list, tetto=TETTO) -> tuple[list, dict]:
    """Ordine per data di entrata e simbolo; fuori posti oltre il tetto. Uscita = ultima barra se il titolo sparisce prima. Guarda solo date e barre fino all'uscita."""
    scelti, aperti = [], []
    st = {"candidati": 0, "oltre_2024": 0, "senza_barra_entrata": 0, "senza_uscita": 0, "saltati_tetto": 0, "chiusi_per_ritiro": 0, "entrata_prima_giorno1": 0}
    for c in cand:
        st["candidati"] += 1
        if c["ex"] > d.T - 1 or c["en"] < 0:
            st["oltre_2024"] += 1; continue
        if c["en"] <= c["i1"]:
            st["entrata_prima_giorno1"] += 1; continue
        if not d.valido[c["en"], c["s"]]:
            st["senza_barra_entrata"] += 1; continue
        ex = min(c["ex"], int(d.ultimo[c["s"]]))
        if ex <= c["en"]:
            st["senza_uscita"] += 1; continue
        aperti = [e for e in aperti if e > c["en"]]
        if len(aperti) >= tetto:
            st["saltati_tetto"] += 1; continue
        aperti.append(ex)
        if ex < c["ex"]: st["chiusi_per_ritiro"] += 1
        scelti.append(dict(c, ex_eff=ex))
    return scelti, st


def simula_conto(cal, P, S, cont, scelti, costi=COSTI, peso=PESO):
    """Conto giornaliero. P: prezzi (T x titoli, riportati avanti), S: SPY, cont: rendimento dei contanti. Ordini alla chiusura, costo pieno.
    Margine a fine giornata: lunghi 25%, SPY corto max(5 $ a quota, 30%); sotto il minimo chiude tutto alla chiusura. Conto mai sotto zero."""
    T = len(cal)
    entrate, aperte, ev_out = {}, [], []
    for e in scelti: entrate.setdefault(e["en"], []).append(e)
    gg = np.r_[1, np.diff(cal.values.astype("datetime64[D]")).astype(int)]
    Eq = 1.0
    x = np.zeros(T); lev = np.zeros(T); forzate = []
    def costo_lato(p, t, lato_titolo_vende):
        vita = t - p["i1"]
        sl = costi["nuova"] if vita < GIORNI_NUOVA else costi["vecchia"]
        vs, vh = p["n"] * P[t, p["s"]], p["nh"] * S[t]
        return costi["comm"] * (vs + vh) + sl * vs + costi["spy"] * vh + costi["sec"] * (vs if lato_titolo_vende else vh)
    def chiudi(p, t, forzata=False):
        nonlocal Eq
        c = costo_lato(p, t, True)
        Eq -= c; p["costo"] += c; p["forzata"] = forzata; ev_out.append(p)
    for t in range(T):
        Eprec = Eq
        if t > 0:
            Eq *= 1.0 + cont[t]
            for p in aperte:
                dp = P[t, p["s"]] - P[t - 1, p["s"]]; dh = S[t] - S[t - 1]
                pnl = p["n"] * dp - p["nh"] * dh - costi["prestito"] * gg[t] / 365.0 * p["nh"] * S[t - 1]
                Eq += pnl; p["pnl"] += pnl
        for p in [q for q in aperte if q["ex_eff"] == t]:
            chiudi(p, t); aperte.remove(p)
        for e in entrate.get(t, []):
            N0 = peso * max(Eq, 0.0)
            p = dict(e, n=N0 / P[t, e["s"]], nh=N0 / S[t], pnl=0.0, costo=0.0, N0=N0)
            c = costi["comm"] * 2 * N0 + (costi["nuova"] if (t - e["i1"]) < GIORNI_NUOVA else costi["vecchia"]) * N0 + costi["spy"] * N0 + costi["sec"] * N0
            Eq -= c; p["costo"] += c; aperte.append(p)
        if aperte:
            lungo = sum(p["n"] * P[t, p["s"]] for p in aperte); corto = sum(p["nh"] * S[t] for p in aperte)
            marg = MARG_LUNGO * lungo + sum(max(MARG_FISSO * p["nh"], MARG_CORTO * p["nh"] * S[t]) for p in aperte)
            lev[t] = (lungo + corto) / Eq if Eq > 0 else np.inf
            if Eq < marg:
                forzate.append(t)
                for p in list(aperte): chiudi(p, t, True)
                aperte = []
        if Eq < 0: Eq = 0.0
        x[t] = Eq / Eprec - 1.0 if Eprec > 0 else 0.0
    return pd.Series(x, index=cal), ev_out, dict(forzate=forzate, leva_max=float(np.nanmax(lev[np.isfinite(lev)])) if np.isfinite(lev).any() else 0.0,
                                                  leva_infinita=bool(np.isinf(lev).any()))


def cand_controllo(d: Dati, ev: pd.DataFrame, seme: int, base_p: dict) -> list:
    """Stessi titoli di V1 (dopo i filtri nuovi), entrata a caso al giorno di vita 30-120 (giorni di borsa), 4 notti: uscita = entrata + 4."""
    rng = np.random.default_rng(seme)
    out = []
    for r in ev.itertuples():
        vita = int(rng.integers(30, 121))
        if base_p.get("dv_min") and r.dv < base_p["dv_min"]: continue
        en = r.i1 + vita
        out.append(dict(symbol=r.symbol, s=r.s, i1=r.i1, dv=r.dv, E=en + base_p["pre"], en=en, ex=en + base_p["pre"] + base_p["post"],
                        anno=int(d.cal[min(en, d.T - 1)].year)))
    return sorted(out, key=lambda c: (c["en"], c["symbol"]))


# ------------------------------------------------------------------ accanto
def beta_prima(d: Dati, e: dict) -> float:
    a, b = max(e["i1"], e["en"] - 20), e["en"]
    if b - a < 6: return float("nan")
    rs = d.P[a + 1:b + 1, e["s"]] / d.P[a:b, e["s"]] - 1; rm = d.S[a + 1:b + 1] / d.S[a:b] - 1
    v = rm.var()
    return float(np.cov(rs, rm)[0, 1] / v) if v > 0 else float("nan")


def controllo30(d: Dati, ev: pd.DataFrame) -> dict:
    """Controllo a mano su 30 titoli a caso (seme 114): giorno 1 contro prima barra (qui coincidono per costruzione: i dati in casa non hanno la data vera di
    quotazione), piu' segnali di quotazione falsa: simbolo gia' esistente (vecchio simbolo di un cambio di nome o sorgente di uno scorporo), prezzo aggiustato oltre
    10.000 $, salto oltre il 60% in un giorno nei 40 giorni dopo il primo. Elenco su file per il controllo a mano; la quota sbagliata stimata e' quella dei segnali."""
    rng = np.random.default_rng(SEME)
    scelti = ev.iloc[sorted(rng.choice(len(ev), 30, replace=False))]
    vecchi = {r["old_symbol"] for r in d.azioni["name_change"]} | {r["source_symbol"] for r in d.azioni["spin_off"]}
    def segnali(r):
        p = d.P[r.i1:r.i1 + 41, r.s]; sg = []
        if r.symbol in vecchi: sg.append("simbolo gia' esistente")
        if np.nanmax(p) > 10000: sg.append("prezzo oltre 10000")
        if len(p) > 1 and np.nanmax(np.abs(p[1:] / p[:-1] - 1)) > 0.60: sg.append("salto oltre 60%")
        return "; ".join(sg)
    righe = [dict(symbol=r.symbol, giorno1=str(r.giorno1.date()), chiusura_giorno1=float(d.P[r.i1, r.s]), segnali=segnali(r)) for r in scelti.itertuples()]
    pd.DataFrame(righe).to_csv(RIS / "controllo_30_titoli.csv", index=False)
    tutti = [segnali(r) for r in ev.itertuples()]
    return dict(sbagliati_su_30=sum(1 for x in righe if x["segnali"]), segnali_su_tutti=sum(1 for x in tutti if x), tutti=len(tutti),
                elenco_segnali=[r.symbol + ":" + t for r, t in zip(ev.itertuples(), tutti) if t][:40])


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
    ev, st_f = eventi_base(d)
    ev.to_csv(RIS / "eventi_dopo_filtri.csv", index=False)
    per_anno_g1 = ev.groupby(ev["giorno1"].dt.year).size().to_dict()
    cont = contanti_giornalieri(d.cal).to_numpy()
    cont_s = pd.Series(cont, index=d.cal)
    spy_r = pd.Series(d.S, index=d.cal).pct_change()
    spy_r.iloc[0] = np.nan
    spy_ok = spy_r.copy()
    risultati, serie, evv, sttv = {}, {}, {}, {}
    cand_v1 = None
    for nome, p in VARIANTI.items():
        try:
            if p.get("controllo"):
                cand = cand_controllo(d, ev, SEME, VARIANTI["V1"])
            else:
                cand = candidati(d, ev, p)
            scelti, st = seleziona(d, cand)
            x, evo, cx = simula_conto(d.cal, d.P, d.S, cont, scelti)
            serie[nome], evv[nome], sttv[nome] = x, evo, (st, cx, len(cand))
        except Exception as e:
            traceback.print_exc()
            registra({"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 114, "variante": nome, "parametri": json.dumps(p, ensure_ascii=False),
                      "scala_di_tempo": SCALA, "commit": commit(), "commit_regole": COMMIT_REGOLE, "seme": SEME, "esito": "ERRORE", "note": repr(e)[:300]})
    # 200 controlli a caso (la V7 ufficiale e' il seme 114 sopra; qui seme 114 + k)
    sh_ctrl = []
    for k in range(N_CASO):
        sc, _ = seleziona(d, cand_controllo(d, ev, SEME + 1 + k, VARIANTI["V1"]))
        xk, _, _ = simula_conto(d.cal, d.P, d.S, cont, sc)
        sh_ctrl.append(E.misure(xk - cont_s)["sharpe"])
    sh_v1 = E.misure(serie["V1"] - cont_s)["sharpe"]
    p95 = float(np.percentile(sh_ctrl, 95)); perc = float((np.array(sh_ctrl) < sh_v1).mean())
    tutti = [{"sharpe": E.misure(serie[n] - cont_s)["sharpe"], "giorni": len(serie[n])} for n in ("V1", "V2", "V3", "V4")]
    gr = C.gruppi({n: serie[n] - cont_s for n in ("V1", "V2", "V3", "V4")})
    vl = C.v_simmetrica(gr); sr_prove = vl if len(vl) >= 2 else [t["sharpe"] for t in tutti]
    sh_spy = E.misure(spy_r.dropna() - cont_s.reindex(spy_r.dropna().index))["sharpe"]
    for nome, x in serie.items():
        p = VARIANTI[nome]; st, cx, ncand = sttv[nome]; evo = evv[nome]
        ex = E.esame(x, spy_r, contanti=cont_s)
        m, iv = ex["misure"], ex["in_vigore"]
        n_eff = min(iv["giorni_efficaci"], m["giorni"])
        pr = {k: C.sharpe_corretto(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"], sr_prove, n) for k, n in N_SCONTO.items()}
        n_ev = len(evo)
        costo_ev = float(np.mean([e["costo"] / e["N0"] for e in evo])) if n_ev else float("nan")
        lordo_bp = float(np.mean([((d.P[e["ex_eff"], e["s"]] / d.P[e["en"], e["s"]] - 1) - (d.S[e["ex_eff"]] / d.S[e["en"]] - 1)) * 1e4 for e in evo])) if n_ev else float("nan")
        netto_bp = float(np.mean([(e["pnl"] - e["costo"]) / e["N0"] * 1e4 for e in evo])) if n_ev else float("nan")
        quota = st["saltati_tetto"] / max(1, st["saltati_tetto"] + n_ev)
        per_anno_ev = {int(a): int(sum(1 for e in evo if e["anno"] == a)) for a in range(2016, 2025)}
        pspy = ex["confronto_spy"]["probabilita_di_battere_lo_spy"]
        r_x = x.reindex(d.cal)
        minmax = (float(r_x.min()), float(r_x.max()), cx["leva_max"])
        motivi = []
        if not m["annuo_somma"] > 0: motivi.append("oltre i contanti non positivo")
        if ex["esame"]["anni_non_positivi"]: motivi.append("anni non positivi " + ",".join(map(str, ex["esame"]["anni_non_positivi"])))
        if iv["t_robusto"] < E.SOGLIA_T: motivi.append(f"t robusto {iv['t_robusto']:.2f} sotto 3")
        if pr["N=4"] < 0.80: motivi.append(f"probabilita' N=4 {pr['N=4']:.2f} sotto 0,80")
        if not (pspy >= 0.80 and ex["confronto_spy"]["sharpe_piu_alto"]): motivi.append(f"non batte lo SPY (probabilita' {pspy:.2f})")
        if n_ev < 150: motivi.append(f"solo {n_ev} eventi (meno di 150: non misurabile)")
        if len(cx["forzate"]) > 1: motivi.append(f"{len(cx['forzate'])} chiusure forzate")
        if lordo_bp < 44: motivi.append(f"lordo per evento {lordo_bp:.0f} punti base sotto i costi (44)")
        if nome == "V1" and not sh_v1 > p95: motivi.append(f"V1 sotto il 95° percentile del controllo (percentile {perc:.2f}, soglia Sharpe {p95:.2f})")
        if nome in ("V5", "V6", "V7"): motivi = ["controllo (non giudicato)"]
        giud = nome in ("V1", "V2", "V3", "V4")
        r = dict(sharpe=m["sharpe"], annuo_composto=m["annuo_composto"], discesa=m["discesa_max"], giorni=m["giorni"], t=iv["t_robusto"], prob=pr, prob_spy=pspy,
                 sharpe_spy=ex["confronto_spy"]["misure"]["sharpe"], anni=ex["per_anno"], anni_neg=ex["esame"]["anni_non_positivi"], quota=quota, costo=costo_ev,
                 lordo_bp=lordo_bp, netto_bp=netto_bp, eventi=n_ev, per_anno_ev=per_anno_ev, motivi=motivi, passa=bool(giud and not motivi), min_max_leva=minmax,
                 forzate=len(cx["forzate"]), st=st, ncand=ncand)
        risultati[nome] = r
        esito = "PASSA L'ESAME" if r["passa"] else ("CONTROLLO" if not giud else "NON PASSA: " + "; ".join(motivi))
        parametri = json.dumps({**p, "peso": PESO, "tetto": TETTO, **COSTI}, ensure_ascii=False, sort_keys=True)
        registra({"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 114, "variante": nome, "parametri": parametri,
                  "impronta_parametri": hashlib.sha1(parametri.encode()).hexdigest()[:10], "scala_di_tempo": SCALA, "commit": commit(), "commit_regole": COMMIT_REGOLE,
                  "seme": SEME, "giorni": m["giorni"], "operazioni": n_ev, "sharpe_oltre_contanti": round(m["sharpe"], 4), "annuo_composto_oltre_contanti": round(m["annuo_composto"], 4),
                  "discesa_max": round(m["discesa_max"], 4), "t_robusto": round(iv["t_robusto"], 3), "prob_N4": round(pr["N=4"], 4), "prob_N7": round(pr["N=7"], 4),
                  "prob_N114": round(pr["N=114"], 4), "prob_battere_spy": round(pspy, 4), "anni_non_positivi": ",".join(map(str, r["anni_neg"])),
                  "quota_saltata_tetto": round(quota, 3), "costo_medio_per_evento": round(costo_ev, 5), "esito": esito, "note": f"{st} | forzate {len(cx['forzate'])} leva max {cx['leva_max']:.2f}"})
        (x - cont_s).to_csv(RIS / f"giornaliero_{nome}.csv", header=["rendimento_oltre_contanti"])
        x.to_csv(RIS / f"conto_{nome}.csv", header=["rendimento_conto"])
        pd.DataFrame([{k: e[k] for k in ("symbol", "anno", "i1", "en", "ex_eff", "dv", "N0", "pnl", "costo", "forzata")} for e in evo]).to_csv(RIS / f"eventi_{nome}.csv", index=False)
    # accanto (non varianti): V1 a meta' costi, 2016-2019 contro 2020-2024, beta prima, SPY tenuto sugli stessi giorni
    acc = {}
    scelti1, _ = seleziona(d, candidati(d, ev, VARIANTI["V1"]))
    xm, evm, _ = simula_conto(d.cal, d.P, d.S, cont, scelti1, costi=COSTI_META)
    em = E.esame(xm, spy_r, contanti=cont_s); acc["V1_costi_meta"] = dict(sharpe=em["misure"]["sharpe"], t=em["in_vigore"]["t_robusto"], anni_neg=em["esame"]["anni_non_positivi"])
    xv1 = serie["V1"] - cont_s
    for nome, lo, hi in (("V1_2016_2019", 2016, 2019), ("V1_2020_2024", 2020, 2024)):
        z = xv1[(xv1.index.year >= lo) & (xv1.index.year <= hi)]
        e1 = [e for e in evv["V1"] if lo <= e["anno"] <= hi]
        acc[nome] = dict(sharpe=E.misure(z)["sharpe"], eventi=len(e1),
                         lordo_bp=float(np.mean([((d.P[e["ex_eff"], e["s"]] / d.P[e["en"], e["s"]] - 1) - (d.S[e["ex_eff"]] / d.S[e["en"]] - 1)) * 1e4 for e in e1])) if e1 else float("nan"))
    bs = [beta_prima(d, e) for e in scelti1]; acc["beta_20_giorni_prima_V1"] = dict(media=float(np.nanmean(bs)), mediana=float(np.nanmedian(bs)), n=int(np.isfinite(bs).sum()))
    # SPY tenuto sugli stessi giorni (giorni in cui V1 ha almeno una posizione aperta)
    att = np.zeros(d.T, bool)
    for e in scelti1: att[e["en"] + 1:e["ex_eff"] + 1] = True
    spy_att = (spy_r - cont_s)[att]
    acc["SPY_tenuto_sugli_stessi_giorni_di_V1"] = dict(giorni=int(att.sum()), annuo=float(spy_att.mean() * 252), sharpe=E.misure(spy_att)["sharpe"] if att.sum() > 2 else float("nan"),
                                                       tutto_il_periodo_sharpe=sh_spy)
    out = {"filtri": st_f, "eventi_per_anno_dopo_filtri_giorno1": per_anno_g1, "varianti": risultati, "accanto": acc, "controlli_sharpe": sh_ctrl, "p95_controllo": p95,
           "percentile_V1": perc, "V": sr_prove, "gruppi": [g["membri"] for g in gr], "sharpe_spy_tenuto": sh_spy}
    (RIS / "risultati.json").write_text(json.dumps(out, indent=1, default=str), encoding="utf-8")
    print("filtri", st_f); print("eventi per anno (giorno 1)", per_anno_g1)
    for n, r in risultati.items():
        print(f"{n}: ev {r['eventi']} sharpe {r['sharpe']:.2f} t {r['t']:.2f} pN4 {r['prob']['N=4']:.2f} spy {r['prob_spy']:.2f} anniNeg {r['anni_neg']} forz {r['forzate']} "
              f"min/max/leva {r['min_max_leva'][0]:.3f}/{r['min_max_leva'][1]:.3f}/{r['min_max_leva'][2]:.2f} -> {'passa' if r['passa'] else 'no'}")
    print("p95 controllo", round(p95, 2), "percentile V1", perc)


if __name__ == "__main__":
    main()
