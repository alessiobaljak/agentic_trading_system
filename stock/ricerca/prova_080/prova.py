"""Prova 80 (lettura A: 4 mercati): posizioni dei commerciali e dei fondi gestiti (CFTC) su oro, argento, petrolio, rame, fatte con GLD, SLV, USO, CPER.
Regole: REGOLE.md (con la correzione in coda); letture: VERIFICA.md.
    python3 -m stock.ricerca.prova_080.prova --controllo   # solo controllo dei dati (nessun rendimento)
    python3 -m stock.ricerca.prova_080.prova               # le 6 varianti, registrate in risultati/varianti.csv (solo aggiunta)
    python3 -m stock.ricerca.prova_080.prova --prova       # come sopra, senza registrare
Nessun caso casuale: nessun seme. Dati fino al 31/12/2024 (vault)."""
from __future__ import annotations

import functools, csv, hashlib, json, subprocess, sys, traceback, warnings
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
from pandas.tseries.holiday import USFederalHolidayCalendar

from stock.ricerca import vault
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_018 import conto as C
from stock.ricerca.prova_080 import scarica

warnings.filterwarnings("ignore")
QUI = Path(__file__).parent
RIS = QUI / "risultati"
REGISTRO = RIS / "varianti.csv"
COMMIT_REGOLE = "ecc07de"
MERCATI = list(scarica.MERCATI)
QUOTA = 1 / len(MERCATI)
COSTO_LATO, SCARTO, SCARTO_BUONO, SEC = 0.0005, 0.0002, 0.0001, 20.60 / 1e6
PRESTITO = 0.02
BUONO = {"GLD"}
INIZIO_GIUDIZIO, ULTIMO = "2016-01-04", "2024-12-30"
N_UFFICIALE = 9
BUCHI = [("2013-10-01", "2013-10-16"), ("2018-12-22", "2019-01-25")]
SCALA = "settimanale: rapporto del martedi' noto il venerdi'; ordine all'apertura del primo giorno di borsa dopo la pubblicazione; conto su giorni di borsa, 252 l'anno"
COLONNE = ["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "commit", "commit_regole", "seme", "giorni", "operazioni",
           "sharpe_oltre_contanti", "annuo_composto", "discesa_max", "t_robusto", "prob_sconto9", "prob_senza_sconto", "prob_battere_paniere", "prob_battere_placebo",
           "anni_non_positivi", "costo_annuo", "esito", "note"]
VARIANTI = {
    1: {"nome": "V1_commerciali_contro_la_folla", "serie": "C", "finestra": 156, "alto": 80, "basso": 20, "corti": True, "sfasa": 0},
    2: {"nome": "V2_solo_lunghi", "serie": "C", "finestra": 156, "alto": 80, "basso": 20, "corti": False, "sfasa": 0},
    3: {"nome": "V3_fondi_gestiti_affollati", "serie": "F", "finestra": 156, "alto": 10, "basso": 90, "corti": True, "sfasa": 0, "inverso": True},
    4: {"nome": "V4_accordo_dei_due", "serie": "CF", "finestra": 156, "alto": 75, "basso": 25, "corti": True, "sfasa": 0},
    5: {"nome": "V5_260_settimane_90_10", "serie": "C", "finestra": 260, "alto": 90, "basso": 10, "corti": True, "sfasa": 0},
    6: {"nome": "V6_placebo_sfasato_52", "serie": "C", "finestra": 156, "alto": 80, "basso": 20, "corti": True, "sfasa": 52},
}
MINIMO = 104
USCITA = (40, 60)


# ------------------------------------------------------------------ tempi
_FEST = USFederalHolidayCalendar()


@functools.lru_cache(maxsize=None)
def pubblicazione(data) -> pd.Timestamp:
    """Venerdi' della settimana di calendario del rapporto; se e' festa federale, il lunedi' dopo."""
    d = pd.Timestamp(data).normalize()
    v = d + pd.Timedelta(days=int((4 - d.dayofweek) % 7))
    return v + pd.Timedelta(days=3) if v in _FEST.holidays(start=v - pd.Timedelta(days=1), end=v + pd.Timedelta(days=1)) else v


def giorno_ordine(pub, calendario: pd.DatetimeIndex):
    """Primo giorno di borsa STRETTAMENTE dopo la pubblicazione (None se oltre la fine)."""
    i = calendario.searchsorted(pd.Timestamp(pub).normalize(), side="right")
    return calendario[i] if i < len(calendario) else None


# ------------------------------------------------------------------ segnale
def serie_settimanali(d: pd.DataFrame) -> pd.DataFrame:
    """C e F di ogni rapporto; i rapporti dei periodi senza pubblicazione regolare (BUCHI) prendono l'ultimo valore noto (la settimana si conta)."""
    x = d.sort_values("data").drop_duplicates("data").set_index("data")
    oi = x["open_interest_all"].replace(0, np.nan)
    out = pd.DataFrame({"C": (x["prod_merc_positions_long"] - x["prod_merc_positions_short"]) / oi,
                        "F": (x["m_money_positions_long_all"] - x["m_money_positions_short_all"]) / oi})
    for a, b in BUCHI:
        m = (out.index >= a) & (out.index <= b)
        out.loc[m, ["C", "F"]] = np.nan
    out = out.ffill()
    out["buco"] = [any(a <= str(i.date()) <= b for a, b in BUCHI) for i in out.index]
    return out


def indice_percentile(x: pd.Series, finestra: int, minimo: int = MINIMO) -> pd.Series:
    """Rango (0-100) del valore fra gli ultimi `finestra` rapporti gia' noti (compreso l'ultimo): quota dei valori <= x. NaN con meno di `minimo` rapporti."""
    v = x.to_numpy(float); out = np.full(len(v), np.nan)
    for i in range(len(v)):
        w = v[max(0, i - finestra + 1): i + 1]
        if len(w) >= minimo and np.isfinite(v[i]):
            out[i] = 100.0 * float((w <= v[i]).mean())
    return pd.Series(out, index=x.index)


def punteggio(sw: pd.DataFrame, v: dict, finestra=None) -> pd.Series:
    f = finestra or v["finestra"]
    if v["serie"] == "CF":
        s = (indice_percentile(sw["C"], f) + (100 - indice_percentile(sw["F"], f))) / 2
    else:
        s = indice_percentile(sw[v["serie"]], f)
    return s.shift(v["sfasa"]) if v["sfasa"] else s


def stati(ind: pd.Series, v: dict) -> pd.Series:
    """Stato (+1, 0, -1) dopo ogni rapporto. V3 e' scritta come: corto se indice di F >= 90, lungo se <= 10 (alto = soglia del lungo, basso = soglia del corto, invertite).
    Si esce quando l'indice rientra fra 40 e 60; dall'estremo opposto si gira (con solo lunghi si esce)."""
    lungo_se = (lambda z: z <= v["alto"]) if v.get("inverso") else (lambda z: z >= v["alto"])
    corto_se = (lambda z: z >= v["basso"]) if v.get("inverso") else (lambda z: z <= v["basso"])
    s, out = 0, []
    for z in ind:
        if not np.isfinite(z):
            s = 0
        elif USCITA[0] <= z <= USCITA[1]:
            s = 0
        elif lungo_se(z):
            s = 1
        elif corto_se(z):
            s = -1 if v["corti"] else 0
        elif s == -1 and not v["corti"]:
            s = 0
        out.append(s)
    return pd.Series(out, index=ind.index)


def posizioni(sw: dict, v: dict, cal: pd.DatetimeIndex, inizio_ok: dict, finestra=None) -> pd.DataFrame:
    """Quota tenuta (QUOTA * stato) da ogni apertura di ordine in poi."""
    pos = pd.DataFrame(0.0, index=cal, columns=MERCATI)
    for m in MERCATI:
        st = stati(punteggio(sw[m], v, finestra), v)
        ordini = {}
        for data, s in st.items():
            g = giorno_ordine(pubblicazione(data), cal)
            if g is not None and g >= inizio_ok[m]:
                ordini[g] = s
        att = 0.0
        for g in sorted(ordini):
            pos.loc[g:, m] = QUOTA * ordini[g]
    return pos


# ------------------------------------------------------------------ conto
def simula(fondi: dict, pos: pd.DataFrame, cont: pd.Series, prestito: float = PRESTITO):
    cal = pos.index
    fl = {m: fondi[scarica.MERCATI[m]["fondo"]].reindex(cal) for m in MERCATI}
    notte = pd.DataFrame({m: fl[m]["AdjOpen"] / fl[m]["AdjClose"].shift(1) - 1 for m in MERCATI}).fillna(0.0)
    giorno = pd.DataFrame({m: fl[m]["AdjClose"] / fl[m]["AdjOpen"] - 1 for m in MERCATI}).fillna(0.0)
    p_new, p_old = pos, pos.shift(1).fillna(0.0)
    contr = p_old * notte + p_new * giorno
    delta = p_new - p_old
    sc = pd.Series({m: SCARTO_BUONO if scarica.MERCATI[m]["fondo"] in BUONO else SCARTO for m in MERCATI})
    c_scambi = delta.abs() * (COSTO_LATO + sc)
    c_sec = (-delta).clip(lower=0) * SEC
    gc = pd.Series(cal, index=cal).diff().dt.days.fillna(1)
    c_corto = (-p_old).clip(lower=0).mul(prestito * gc / 365, axis=0)
    costo = c_scambi + c_sec + c_corto
    liquidi = 1 - (p_old.abs().sum(axis=1) + p_new.abs().sum(axis=1)) / 2
    interessi = liquidi * cont
    netto = contr.sum(axis=1) + interessi - costo.sum(axis=1)
    return pd.DataFrame({"netto": netto, "lordo": contr.sum(axis=1), "costo": costo.sum(axis=1), "interessi": interessi,
                         "rotazione": delta.abs().sum(axis=1), "esposizione": p_new.abs().sum(axis=1)}), contr, costo


# ------------------------------------------------------------------ dati
def carica() -> dict:
    fondi = {scarica.MERCATI[m]["fondo"]: scarica.fondo(scarica.MERCATI[m]["fondo"]) for m in MERCATI}
    cal = fondi["GLD"].index
    cal = cal[cal <= ULTIMO]
    sw = {m: serie_settimanali(scarica.cftc(m)) for m in MERCATI}
    inizio_ok = {m: max(cal[0], fondi[scarica.MERCATI[m]["fondo"]].index[0] + pd.Timedelta(days=728)) for m in MERCATI}
    return {"fondi": fondi, "cal": cal, "sw": sw, "inizio_ok": inizio_ok}


def controllo_dati(d: dict) -> str:
    cal = d["cal"]
    R = ["# Prova 80: controllo dei dati (16 dicembre 2026, prima di ogni rendimento della strategia)", "",
         f"Calendario: giorni di GLD dal {cal[0].date()} al {cal[-1].date()} ({len(cal)} giorni). Niente dal 1/1/2025 (`vault`)."]
    for m in MERCATI:
        s = scarica.MERCATI[m]; r = scarica.cftc(m); x = d["fondi"][s["fondo"]]
        mancano = cal[cal >= x.index[0]].difference(x.index); extra = x.index.difference(cal)
        gc = x["AdjClose"].pct_change(fill_method=None).dropna(); nt = (x["AdjOpen"] / x["AdjClose"].shift(1) - 1).dropna()
        grandi = pd.concat([gc[gc.abs() > 0.15], nt[nt.abs() > 0.15]])
        sw = d["sw"][m]
        R.append(f"* **{m}** (CFTC {s['codice']}, {sorted(r['market_and_exchange_names'].unique())}; fondo {s['fondo']}): {len(r)} rapporti dal {r['data'].min().date()} al {r['data'].max().date()}, "
                 f"duplicati {int(r['data'].duplicated().sum())}, interesse aperto zero {int((r['open_interest_all']==0).sum())}, giorni non martedi' {int((r['data'].dt.dayofweek!=1).sum())}, "
                 f"rapporti nei buchi di pubblicazione {int(sw['buco'].sum())}; fondo {len(x)} righe {x.index[0].date()}-{x.index[-1].date()}, giorni del calendario senza il fondo (dal suo inizio) {len(mancano)}, "
                 f"fuori calendario {len(extra)}, vuoti {int(x[['Open','Close','AdjClose']].isna().sum().sum())}; salti oltre 15%: {len(grandi)}"
                 + ("" if not len(grandi) else " -> " + "; ".join(f"{i.date()} {v*100:.1f}%" for i, v in grandi.items())) + f"; primo giorno ammesso {d['inizio_ok'][m].date()}")
    R += ["", "Euro e yen non ci sono (lettura A della sessione principale). Nessun rendimento della strategia calcolato qui."]
    return "\n".join(R) + "\n"


# ------------------------------------------------------------------ esame
def composto_annuo(x): return float((1 + x).prod() ** (252 / len(x)) - 1)


def episodi(pos: pd.DataFrame, contr: pd.DataFrame, costo: pd.DataFrame, delta_abs: pd.DataFrame, j0: str) -> pd.DataFrame:
    """Operazioni (tratti di quota costante non nulla) giudicate dal j0: rendimento lordo per posizione = contributo / quota; costo attribuito al tratto (scambi all'ingresso e all'uscita, prestito durante)."""
    righe = []
    for m in MERCATI:
        p = pos[m]; po = p.shift(1).fillna(0.0)
        gruppo = (p != po).cumsum()
        for g, blocco in p.groupby(gruppo):
            if blocco.iloc[0] == 0:
                continue
            idx = blocco.index
            ultimo = idx[-1]; ix_ult = pos.index.get_loc(ultimo)
            usc = pos.index[ix_ult + 1] if ix_ult + 1 < len(pos) else ultimo
            lordo = float(contr.loc[idx[0]:usc, m].sum() - (contr.loc[usc, m] - 0) * 0)   # include il giorno d'uscita (notte con la vecchia posizione)
            c = float(costo.loc[idx[0]:usc, m].sum())
            righe.append({"mercato": m, "anno": idx[0].year, "ingresso": idx[0], "uscita": usc, "lato": int(np.sign(blocco.iloc[0])), "giorni": len(idx),
                          "lordo_per_posizione": lordo / QUOTA, "costo_per_posizione": c / QUOTA})
    e = pd.DataFrame(righe)
    return e[e["ingresso"] >= pd.Timestamp(j0)] if len(e) else e


def analizza(v: int, df, contr, costo, pos, pan, cont, tutti, placebo_x, altri_n) -> dict:
    g = df.loc[INIZIO_GIUDIZIO:]
    x = g["netto"]; s = pan.reindex(g.index)
    ex = E.esame(x, s, contanti=cont)
    m, iv, cs = ex["misure"], ex["in_vigore"], ex["confronto_spy"]
    lista = C.v_simmetrica(tutti); usate_tutte = len(lista) < 2
    sr_prove = [t["sharpe"] for t in tutti] if usate_tutte else lista
    pN = C.sharpe_corretto(m["sharpe"], iv["giorni_efficaci"], m["asimmetria"], m["curtosi"], sr_prove, N_UFFICIALE)
    pAlt = {k: C.sharpe_corretto(m["sharpe"], iv["giorni_efficaci"], m["asimmetria"], m["curtosi"], sr_prove, n) for k, n in altri_n.items()}
    xp = placebo_x.reindex(g.index); sh_pl = E.sharpe(xp - cont.reindex(xp.index))
    p_pl = E.prob_non_fortuna(m["sharpe"], iv["giorni_efficaci"], m["asimmetria"], m["curtosi"], soglia_annua=sh_pl)
    p_pan = cs["probabilita_di_battere_lo_spy"]
    neg = ex["esame"]["anni_non_positivi"]
    anni = ex["per_anno"]; anni_pan, _ = E.per_anno(s - cont.reindex(s.index).fillna(0.0))
    larga = all(anni[a] > anni_pan[a] for a in neg)
    motivi = []
    if not m["annuo_somma"] > 0: motivi.append("netto non positivo")
    if neg: motivi.append("anni non positivi " + ",".join(map(str, neg)))
    if iv["t_robusto"] < E.SOGLIA_T: motivi.append(f"t robusto {iv['t_robusto']:.2f} sotto 3")
    if pN < E.SOGLIA_PROBABILITA: motivi.append(f"probabilita' con sconto N={N_UFFICIALE} {pN:.2f} sotto 0,80")
    if not (cs["sharpe_piu_alto"] and p_pan >= 0.8): motivi.append(f"non batte il paniere dei 4 fondi con probabilita' 0,80 ({p_pan:.2f})")
    if not (m["sharpe"] > sh_pl and p_pl >= 0.8): motivi.append(f"non batte il placebo con probabilita' 0,80 ({p_pl:.2f})")
    mesi = {}
    for a in (2018, 2020, 2021, 2022):
        z = x.loc[f"{a}-01-01":f"{a}-12-31"] - cont.reindex(x.loc[f"{a}-01-01":f"{a}-12-31"].index)
        mesi[a] = {int(k): float(w) for k, w in (1 + z).groupby(z.index.month).prod().sub(1).items()}
    ep = episodi(pos, contr, costo, None, INIZIO_GIUDIZIO)
    per_mercato = {mm: float(contr[mm].loc[INIZIO_GIUDIZIO:].sum() - costo[mm].loc[INIZIO_GIUDIZIO:].sum()) / (len(g) / 252) for mm in MERCATI}
    pre = df.loc["2009-01-01":"2015-12-31"]
    xpre = pre["netto"] - cont.reindex(pre.index)
    ops = {}
    if len(ep):
        ops = {"operazioni": int(len(ep)), "per_anno": {int(a): int(n) for a, n in ep.groupby("anno").size().items()},
               "per_mercato": {k: int(n) for k, n in ep.groupby("mercato").size().items()},
               "lordo_medio_per_posizione": float(ep["lordo_per_posizione"].mean()), "costo_medio_per_posizione": float(ep["costo_per_posizione"].mean()),
               "lordo_su_costo": float(ep["lordo_per_posizione"].mean() / ep["costo_per_posizione"].mean()) if ep["costo_per_posizione"].mean() > 0 else float("nan"),
               "tenuta_media_giorni": float(ep["giorni"].mean())}
    return {"variante": v, "nome": VARIANTI[v]["nome"], "giorni": len(x), "inizio": str(x.index[0].date()), "fine": str(x.index[-1].date()),
            "sharpe": m["sharpe"], "annuo_composto": composto_annuo(x), "annuo_composto_oltre_contanti": m["annuo_composto"], "discesa_max": m["discesa_max"],
            "t_robusto": iv["t_robusto"], "t_semplice": iv["t_semplice"], "giorni_efficaci": iv["giorni_efficaci"], "prob_senza_sconto": iv["probabilita"],
            "prob_sconto9": pN, "prob_altri_N": pAlt, "v_con_tutte": usate_tutte, "prob_battere_paniere": p_pan, "sharpe_paniere": cs["misure"]["sharpe"],
            "annuo_composto_paniere": composto_annuo(s), "prob_battere_placebo": p_pl, "sharpe_placebo": sh_pl,
            "anni_non_positivi": neg, "anni_non_positivi_lettura_larga_ok": bool(larga), "per_anno_eccesso": anni, "per_anno_eccesso_paniere": anni_pan,
            "mesi_speciali": mesi, "operazioni": ops, "per_mercato_netto_annuo": per_mercato, "mercati_positivi": int(sum(1 for z in per_mercato.values() if z > 0)),
            "costo_annuo": float(g["costo"].sum() / (len(g) / 252)), "esposizione_media": float(g["esposizione"].mean()), "rotazione_annua": float(g["rotazione"].sum() / (len(g) / 252)),
            "colonna_2009_2015": {"giorni": len(pre), "sharpe_oltre_contanti": E.sharpe(xpre) if len(pre) > 2 else None, "annuo_composto": composto_annuo(pre["netto"]) if len(pre) else None},
            "motivi": motivi, "passa": not motivi, "_x": x, "_s": s}


def impronta(v) -> str: return hashlib.sha1(json.dumps(v, sort_keys=True).encode()).hexdigest()[:10]


def commit() -> str:
    c = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=QUI).stdout.strip()
    return f"{c} (codice della prova non ancora committato)"


def _f(x): return "" if x is None or (isinstance(x, float) and not np.isfinite(x)) else (f"{x:.4f}" if isinstance(x, float) else x)


def registra(riga: dict) -> None:
    RIS.mkdir(exist_ok=True)
    nuovo = not REGISTRO.exists()
    with REGISTRO.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLONNE)
        if nuovo: w.writeheader()
        w.writerow({k: riga.get(k, "") for k in COLONNE})


def riga_da(v: int, r, errore=None) -> dict:
    par = VARIANTI[v]
    base = {"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 80, "variante": par["nome"], "parametri": json.dumps(par, ensure_ascii=False),
            "impronta_parametri": impronta(par), "scala_di_tempo": SCALA, "commit": commit(), "commit_regole": COMMIT_REGOLE, "seme": "nessuno"}
    if r is None:
        return {**base, "esito": "FALLITA", "note": (errore or "")[:300]}
    riga = {**base, **{k: _f(r[k]) for k in ("giorni", "annuo_composto", "discesa_max", "t_robusto", "prob_sconto9", "prob_senza_sconto", "prob_battere_paniere", "prob_battere_placebo", "costo_annuo")}}
    riga["sharpe_oltre_contanti"] = _f(r["sharpe"]); riga["operazioni"] = r["operazioni"].get("operazioni", 0)
    riga["anni_non_positivi"] = ",".join(map(str, r["anni_non_positivi"]))
    riga["esito"] = ("controllo (placebo)" if r["variante"] == 6 else ("passa esame" if r["passa"] else "non promettente"))
    riga["note"] = "; ".join(r["motivi"])
    return riga


def conta_varianti_registrate() -> int:
    n = 0
    for p in sorted((QUI.parent).glob("prova_0*/varianti.csv")) + sorted((QUI.parent).glob("prova_0*/risultati/varianti.csv")):
        num = int(p.parts[-2 if p.name == "varianti.csv" and p.parent.name != "risultati" else -3].split("_")[1])
        if num <= 79:
            n += max(0, sum(1 for _ in open(p, encoding="utf-8", errors="ignore")) - 1)
    return n


def corri(d, v, finestra=None, prestito=PRESTITO):
    cont = contanti_giornalieri(d["cal"])
    pos = posizioni(d["sw"], v, d["cal"], d["inizio_ok"], finestra)
    df, contr, costo = simula({s: d["fondi"][s] for s in d["fondi"]}, pos, cont, prestito)
    vault.controlla_serie(df)
    return df, contr, costo, pos


def principale(registrare=True):
    RIS.mkdir(exist_ok=True)
    d = carica()
    (RIS / "controllo_dati.md").write_text(controllo_dati(d), encoding="utf-8")
    cal = d["cal"]; cont = contanti_giornalieri(cal)
    rend = pd.DataFrame({m: d["fondi"][scarica.MERCATI[m]["fondo"]]["AdjClose"].reindex(cal).pct_change(fill_method=None) for m in MERCATI})
    pan = rend.mean(axis=1, skipna=True)                                   # paniere: fondi disponibili a pesi uguali, ribilanciato ogni giorno, senza costi
    sim, falliti = {}, {}
    for v in VARIANTI:
        try: sim[v] = corri(d, VARIANTI[v])
        except Exception as ex: falliti[v] = f"{ex!r} | {traceback.format_exc(limit=2)}".replace("\n", " | ")
    tutti = [{"sharpe": E.sharpe(sim[v][0].loc[INIZIO_GIUDIZIO:, "netto"] - cont.loc[INIZIO_GIUDIZIO:ULTIMO]), "giorni": len(sim[v][0].loc[INIZIO_GIUDIZIO:])} for v in sim]
    altri = {"N=6 (solo le 6 varianti)": 6, "N=tutte le varianti registrate fino alla 79": conta_varianti_registrate() + 6}
    R, out = {}, []
    placebo_x = sim[6][0]["netto"] if 6 in sim else None
    for v in VARIANTI:
        if v in falliti:
            out.append({"variante": v, "errore": falliti[v]})
            if registrare: registra(riga_da(v, None, falliti[v]))
            continue
        try:
            df, contr, costo, pos = sim[v]
            r = analizza(v, df, contr, costo, pos, pan, cont, tutti, placebo_x, altri)
        except Exception as ex:
            e = f"{ex!r} | {traceback.format_exc(limit=3)}".replace("\n", " | ")
            out.append({"variante": v, "errore": e})
            if registrare: registra(riga_da(v, None, e))
            continue
        R[v] = r; out.append(r)
        if registrare: registra(riga_da(v, r))
    # accanto, senza giudicare: V1 con 104 e 208 settimane; prestito 0% e 5% per V1 e per la migliore (1-5)
    migl = max((v for v in R if v != 6), key=lambda k: R[k]["sharpe"]) if R else None
    accanto = {}
    def misura(v, **kw):
        df, *_ = corri(d, VARIANTI[v], **kw); x = df.loc[INIZIO_GIUDIZIO:, "netto"]; ex = E.esame(x, pan.reindex(x.index), contanti=cont)
        return {"sharpe": ex["misure"]["sharpe"], "annuo_composto": composto_annuo(x), "t_robusto": ex["in_vigore"]["t_robusto"], "anni_non_positivi": ex["esame"]["anni_non_positivi"]}
    for w in (104, 208): accanto[f"V1_finestra_{w}"] = misura(1, finestra=w)
    for vv in {1, migl}:
        for pr in (0.0, 0.05): accanto[f"V{vv}_prestito_{int(pr*100)}%"] = misura(vv, prestito=pr)
    pub = lambda r: {k: val for k, val in r.items() if not k.startswith("_")}
    (RIS / "varianti.json").write_text(json.dumps({"varianti": [pub(r) if "errore" not in r else r for r in out], "accanto": accanto, "migliore": migl, "altri_N": altri}, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    tab = {"paniere": pan.reindex(cal)}
    for v in sim: tab[VARIANTI[v]["nome"]] = sim[v][0]["netto"]
    pd.DataFrame(tab).to_csv(RIS / "rendimenti_giornalieri.csv"); vault.controlla_serie(pd.read_csv(RIS / "rendimenti_giornalieri.csv", index_col=0, parse_dates=True))
    print("giudizio dal", INIZIO_GIUDIZIO, "falliti", list(falliti), "migliore", migl, "N altri", altri)
    for v, r in R.items():
        print(f"V{v}: Sharpe {r['sharpe']:.2f} (paniere {r['sharpe_paniere']:.2f}, placebo {r['sharpe_placebo']:.2f}) annuo {r['annuo_composto']*100:.1f}% t {r['t_robusto']:.2f} p9 {r['prob_sconto9']:.2f} "
              f"vsPan {r['prob_battere_paniere']:.2f} vsPlac {r['prob_battere_placebo']:.2f} neg {r['anni_non_positivi']} op {r['operazioni'].get('operazioni')} -> {'PASSA' if r['passa'] else 'no'}")
    return out


if __name__ == "__main__":
    if "--controllo" in sys.argv:
        RIS.mkdir(exist_ok=True); (RIS / "controllo_dati.md").write_text(controllo_dati(carica()), encoding="utf-8")
        print((RIS / "controllo_dati.md").read_text(encoding="utf-8")[:5000])
    else:
        principale(registrare="--prova" not in sys.argv)
