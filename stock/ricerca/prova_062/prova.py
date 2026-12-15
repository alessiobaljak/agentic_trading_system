"""Prova 62: la posizione corta totale della borsa (FINRA, due volte al mese) per dosare la leva sullo SPY. Regole: REGOLE.md; letture: VERIFICA.md.

    python3 -m stock.ricerca.prova_062.prova            # 4 varianti, registrate in risultati/varianti.csv (solo aggiunta)
    python3 -m stock.ricerca.prova_062.prova --prova    # senza registrare
Dati: file FINRA gia' scaricati da scarica.py (dati/p62_finra), tassi FRED DFF e DTB3, SPY. Nessun caso casuale: nessun seme. Dati fino al 31/12/2024 (vault).
"""
from __future__ import annotations

import csv
import hashlib
import json
import subprocess
import sys
import traceback
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import vault
from stock.ricerca.dati_comuni import DATI
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_018 import conto as C
from stock.ricerca.prova_054 import prova as P54

QUI = Path(__file__).parent
RIS = QUI / "risultati"
REGISTRO = RIS / "varianti.csv"
CARTELLA = DATI / "p62_finra"
COMMIT_REGOLE = "096bedc"
COSTO_LATO, TASSA_SEC = 0.0001, 0.0000206
MEDIA_DATE = 24                 # date di liquidazione prima di k per la media di x
RITARDO_BORSA = 9               # ordine all'apertura del 9o giorno di borsa dopo la data di liquidazione (dopo l'ottavo)
SPREAD_PRESTITO = 0.01
BASE_GIORNI = 360
N_PROVE = 6                     # 4 + le due famiglie vicine (51 e 46), VERIFICA.md 11
N_ALTRI = {"4+14 (varianti della 51)": 18, "4+603 (righe della 46)": 621}
FINE = vault.FINE_SVILUPPO
SCALA = "due volte al mese (una quota nuova per data FINRA, usata dal 9o giorno di borsa dopo la liquidazione, all'apertura); conto sui giorni di borsa (252)"
COLONNE = P54.COLONNE

VARIANTI = {
    1: {"nome": "V1_1.5_0.5", "se_z_basso": 1.5, "se_z_alto": 0.5, "regola": "z<=0 -> 1,5; z>0 -> 0,5"},
    2: {"nome": "V2_1.25_0.75", "se_z_basso": 1.25, "se_z_alto": 0.75, "regola": "z<=0 -> 1,25; z>0 -> 0,75"},
    3: {"nome": "V3_1.0_0", "se_z_basso": 1.0, "se_z_alto": 0.0, "regola": "z<=0 -> 1,0; z>0 -> 0 (dentro o fuori)"},
    4: {"nome": "V4_1.5_1.0", "se_z_basso": 1.5, "se_z_alto": 1.0, "regola": "z<=0 -> 1,5; z>0 -> 1,0 (la leva sola)"},
}


# ------------------------------------------------------------------ segnale
def date_liquidazione() -> list:
    s = pd.read_csv(CARTELLA / "stato.csv")
    return sorted(pd.Timestamp(x) for x in s["data_usata"].dropna())


def livello_x(d: pd.Timestamp, simboli: set) -> float:
    """x_k = ln(somma posizione corta / somma volume medio giornaliero) sui simboli dell'elenco presenti nel file."""
    f = pd.read_csv(CARTELLA / f"{d:%Y%m%d}.csv.gz", dtype={"symbolCode": str}, keep_default_na=False)
    f = f[f["symbolCode"].isin(simboli)]
    return float(np.log(f["currentShortPositionQuantity"].sum() / f["averageDailyVolumeQuantity"].sum()))


def z_da_x(x: pd.Series, n: int = MEDIA_DATE) -> pd.Series:
    """z_k = x_k - media(x sulle n date PRIMA di k, k escluso); vuoto se le date prima sono meno di n."""
    v = x.to_numpy(float)
    z = np.full(len(v), np.nan)
    for k in range(n, len(v)):
        z[k] = v[k] - v[k - n:k].mean()
    return pd.Series(z, index=x.index)


def giorno_ordine(d: pd.Timestamp, giorni: pd.DatetimeIndex, ritardo: int = RITARDO_BORSA):
    """Giorno di borsa il cui ordine all'apertura puo' usare il file di liquidazione d: il ritardo-esimo giorno di borsa dopo d."""
    i = giorni.searchsorted(d, side="left")        # d e' un giorno di borsa: i e' la sua posizione
    j = i + ritardo
    return giorni[j] if j < len(giorni) else None


def segnale(giorni: pd.DatetimeIndex) -> pd.DataFrame:
    """Una riga per data di liquidazione con z disponibile: x, z, giorno_ordine (None se oltre il 31/12/2024)."""
    elenco = u_elenco()
    date = date_liquidazione()
    x = pd.Series([livello_x(d, elenco) for d in date], index=pd.DatetimeIndex(date))
    z = z_da_x(x)
    s = pd.DataFrame({"x": x, "z": z})
    s["giorno_ordine"] = [giorno_ordine(d, giorni) for d in s.index]
    return s


def u_elenco() -> set:
    from stock.ricerca.dati_comuni import universo_mensile
    u = universo_mensile(500)
    return set(u[u["mese"] == "2019-01-01"]["simbolo"])


# ------------------------------------------------------------------ dati
def prezzi_spy() -> pd.DataFrame:
    return P54.prezzi_spy()


def tasso(nome: str) -> pd.Series:
    d = vault.taglia(pd.read_csv(DATI / f"p62_fred_{nome}.csv", index_col=0, parse_dates=True)).sort_index()
    vault.controlla_serie(d)
    return d[nome].ffill() / 100.0


def quota_da_z(v: int, z: float) -> float:
    p = VARIANTI[v]
    return p["se_z_basso"] if z <= 0 else p["se_z_alto"]


def quote_giornaliere(v: int, sig: pd.DataFrame, giorni: pd.DatetimeIndex) -> pd.DataFrame:
    """Quota e z attivi alla chiusura di ogni giorno di borsa (NaN prima del primo ordine). I file con giorno d'ordine oltre il 31/12/2024 non entrano."""
    s = sig.dropna(subset=["z", "giorno_ordine"])
    q = pd.Series(np.nan, index=giorni); zz = pd.Series(np.nan, index=giorni)
    for d, r in s.iterrows():
        g = r["giorno_ordine"]
        q.loc[g:] = quota_da_z(v, r["z"]); zz.loc[g:] = r["z"]
    return pd.DataFrame({"q": q, "z": zz})


def serie_variante(v: int, sig: pd.DataFrame, px: pd.DataFrame, dff: pd.Series, dtb3: pd.Series) -> tuple[pd.DataFrame, pd.Series]:
    giorni = px.index[px.index <= FINE]
    qz = quote_giornaliere(v, sig, giorni)
    inizio = qz["q"].first_valid_index()
    idx = giorni[giorni >= inizio]
    q_new = qz["q"].reindex(idx)
    q_old = q_new.shift(1)
    q_old.iloc[0] = 0.0                                          # prima del primo ordine non c'e' posizione
    chius_prec = px["Adj Close"].shift(1).reindex(idx)
    r_on = (px["AdjOpen"].reindex(idx) / chius_prec - 1).fillna(0.0)
    r_cc = (px["Adj Close"] / px["Adj Close"].shift(1) - 1).reindex(idx).fillna(0.0)
    r_on.iloc[0] = 0.0; r_cc.iloc[0] = (px["Adj Close"].reindex(idx).iloc[0] / px["AdjOpen"].reindex(idx).iloc[0] - 1)
    cambia = (q_new != q_old)
    # giorno senza cambio: q * rendimento del giorno; con cambio: vecchia quota fino all'apertura, nuova quota dopo
    lordo = np.where(cambia, q_old * r_on + q_new * (r_cc - r_on), q_new * r_cc)
    # interessi: sui giorni di calendario dalla chiusura precedente, con la quota tenuta alla chiusura precedente
    prima = pd.Series(px.index, index=px.index).shift(1).reindex(idx)
    n_giorni = (pd.Series(idx, index=idx) - prima).dt.days.fillna(0).to_numpy(float)
    t_prec = prima.fillna(idx[0])
    r_cont = dtb3.reindex(dtb3.index.union(idx)).ffill().reindex(t_prec.to_numpy()).to_numpy(float)
    r_pre = (dff.reindex(dff.index.union(idx)).ffill().reindex(t_prec.to_numpy()).to_numpy(float)) + SPREAD_PRESTITO
    qo = q_old.to_numpy(float)
    interessi = (np.maximum(1 - qo, 0) * r_cont - np.maximum(qo - 1, 0) * r_pre) * n_giorni / BASE_GIORNI
    interessi[0] = 0.0                                           # il primo giorno non c'e' posizione alla chiusura prima
    dE = (q_new - q_old).to_numpy(float)
    costo = np.abs(dE) * COSTO_LATO + np.maximum(-dE, 0) * TASSA_SEC
    df = pd.DataFrame({"lordo": lordo, "interessi": interessi, "costo": costo}, index=idx)
    df["netto"] = df["lordo"] + df["interessi"] - df["costo"]
    df["peso"] = q_new.to_numpy(float); df["z"] = qz["z"].reindex(idx).to_numpy(float); df["cambio"] = cambia.to_numpy()
    return df, q_new


# ------------------------------------------------------------------ esame
def corr_vix(df: pd.DataFrame) -> dict:
    v = pd.read_csv(DATI / "p56_yahoo_VIX.csv", index_col=0, parse_dates=True)["Close"]
    # VIX della chiusura prima: ultimo valore noto prima del giorno
    allv = v.reindex(v.index.union(df.index)).ffill().shift(1).reindex(df.index)
    out = {}
    for k in ("z", "peso"):
        d = pd.concat([df[k], allv], axis=1).dropna()
        out[k] = float(d.corr().iloc[0, 1]) if len(d) > 30 else float("nan")
    return out


def valuta(v: int, df: pd.DataFrame, spy: pd.Series, tutti: list, v_lista: list) -> dict:
    x = df["netto"]
    ex = E.esame(x, spy)
    m, iv = ex["misure"], ex["in_vigore"]
    neg, zero = P54.anni_non_positivi(df)
    sr_prove = v_lista if len(v_lista) >= 2 else [g["sharpe"] for g in tutti]
    pN = C.sharpe_corretto(m["sharpe"], iv["giorni_efficaci"], m["asimmetria"], m["curtosi"], sr_prove, N_PROVE)
    pAlt = {k: C.sharpe_corretto(m["sharpe"], iv["giorni_efficaci"], m["asimmetria"], m["curtosi"], sr_prove, n) for k, n in N_ALTRI.items()}
    cs = ex["confronto_spy"]
    batte_prob = cs["probabilita_di_battere_lo_spy"] >= E.SOGLIA_PROBABILITA
    batte = batte_prob or bool(cs["sharpe_piu_alto"])
    motivi = []
    if not m["annuo_somma"] > 0:
        motivi.append("netto non positivo")
    if neg:
        motivi.append("anni non positivi " + ",".join(map(str, neg)))
    if iv["t_robusto"] < E.SOGLIA_T:
        motivi.append(f"t robusto {iv['t_robusto']:.2f} sotto 3")
    if pN < E.SOGLIA_PROBABILITA:
        motivi.append(f"probabilita' con sconto N={N_PROVE} {pN:.2f} sotto 0,80")
    if not batte:
        motivi.append(f"non batte lo SPY (probabilita' {cs['probabilita_di_battere_lo_spy']:.2f}, Sharpe {'piu alto' if cs['sharpe_piu_alto'] else 'piu basso'})")
    s = spy.reindex(x.index)
    beta = float(np.cov(x, s)[0, 1] / np.var(s, ddof=1))
    cr = float(np.corrcoef(x, s)[0, 1])
    anni = len(x) / 252
    brutto = x[s < -0.02]; brutto_spy = s[s < -0.02]
    per_anno_comp = ex["per_anno_composto"]
    spy_comp = {int(a): float((1 + g).prod() - 1) for a, g in s.groupby(s.index.year)}
    spy_somma = {int(a): float(g.mean() * 252) for a, g in s.groupby(s.index.year)}
    return {"variante": v, **VARIANTI[v], "giorni": len(x), "cambi": int(df["cambio"].iloc[1:].sum()), "ordini": int(df["cambio"].iloc[1:].sum()),
            "peso_medio": float(df["peso"].mean()), "quota_min": float(df["peso"].min()), "quota_max": float(df["peso"].max()),
            "giorni_z_alto": float((df["z"] > 0).mean()),
            "sharpe": m["sharpe"], "annuo_somma": m["annuo_somma"], "annuo_composto": m["annuo_composto"], "discesa_max": m["discesa_max"], "volatilita": m["volatilita"],
            "t_robusto": iv["t_robusto"], "t_semplice": iv["t_semplice"], "giorni_efficaci": iv["giorni_efficaci"],
            "prob_senza_sconto": iv["probabilita"], "prob_sconto6": pN, "prob_altri_N": pAlt, "soglia_sharpe_sconto": C.soglia_sharpe(sr_prove, N_PROVE), "n_in_v": len(v_lista),
            "prob_battere_spy": cs["probabilita_di_battere_lo_spy"], "sharpe_piu_alto_dello_spy": bool(cs["sharpe_piu_alto"]),
            "sharpe_spy": cs["misure"]["sharpe"], "annuo_composto_spy": cs["misure"]["annuo_composto"], "annuo_somma_spy": cs["misure"]["annuo_somma"], "discesa_spy": cs["misure"]["discesa_max"],
            "batte_secondo_regola": bool(batte), "batte_per_probabilita": bool(batte_prob), "passa_esame_e_confronto": ex["esame"]["passa_esame_e_confronto"],
            "t_controllo_65": ex["controllo_65_ritardi"]["t_robusto"],
            "per_anno_somma": ex["per_anno"], "per_anno_composto": per_anno_comp, "spy_per_anno_composto": spy_comp, "spy_per_anno_somma": spy_somma,
            "anni_non_positivi": neg, "beta": beta, "correlazione_con_spy": cr,
            "giorni_spy_sotto_2": int(len(brutto)), "media_nei_giorni_spy_sotto_2": float(brutto.mean()), "spy_media_nei_giorni_sotto_2": float(brutto_spy.mean()),
            "correlazione_vix": corr_vix(df), "interessi_annui": float(df["interessi"].sum() / anni), "costo_annuo": float(df["costo"].sum() / anni),
            "costo_per_cambio": float(df["costo"].sum() / max(int(df["cambio"].iloc[1:].sum()), 1)),
            "inizio": str(x.index[0].date()), "fine": str(x.index[-1].date()), "motivi": motivi, "passa": not motivi}


def impronta(v: dict) -> str:
    return hashlib.sha1(json.dumps(v, sort_keys=True).encode()).hexdigest()[:10]


def commit() -> str:
    c = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=QUI).stdout.strip()
    return f"{c} (codice della prova non ancora committato)"


def registra(riga: dict) -> None:
    RIS.mkdir(exist_ok=True)
    nuovo = not REGISTRO.exists()
    with REGISTRO.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLONNE)
        if nuovo:
            w.writeheader()
        w.writerow({k: riga.get(k, "") for k in COLONNE})


def riga_da(v: int, r: dict | None, errore: str | None = None) -> dict:
    par = VARIANTI[v]
    base = {"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 62, "variante": par["nome"], "parametri": json.dumps(par, ensure_ascii=False),
            "impronta_parametri": impronta(par), "scala_di_tempo": SCALA, "commit": commit(), "commit_regole": COMMIT_REGOLE, "seme": "nessuno"}
    if r is None:
        return {**base, "esito": "FALLITA", "note": (errore or "")[:300]}
    f = lambda x: "" if x is None or (isinstance(x, float) and not np.isfinite(x)) else (f"{x:.4f}" if isinstance(x, float) else x)
    vals = {k: f(r[k]) for k in ("giorni", "ordini", "sharpe", "annuo_somma", "annuo_composto", "discesa_max", "t_robusto", "prob_senza_sconto",
                                 "prob_battere_spy", "sharpe_spy", "beta", "cambi", "costo_annuo")}
    vals["prob_sconto8"] = f(r["prob_sconto6"])
    return {**base, **vals, "anni_non_positivi": ",".join(map(str, r["anni_non_positivi"])),
            "esito": "passa esame" if r["passa"] else "non promettente", "note": "prob_sconto8 = probabilita' con sconto N=6; ordini = cambi di quota; " + "; ".join(r["motivi"])}


def principale(registrare: bool = True):
    RIS.mkdir(exist_ok=True)
    px = prezzi_spy()
    dff, dtb3 = tasso("DFF"), tasso("DTB3")
    sig = segnale(px.index[px.index <= FINE])
    sig.to_csv(RIS / "segnale.csv")
    sim, falliti = {}, {}
    for v in VARIANTI:
        try:
            df, q = serie_variante(v, sig, px, dff, dtb3)
            vault.controlla_serie(df)
            sim[v] = df
        except Exception as e:
            falliti[v] = f"{e!r} | {traceback.format_exc(limit=2)}".replace("\n", " | ")
    spy = px["Adj Close"].pct_change().dropna()
    tutti = [{"sharpe": E.sharpe(d["netto"]), "giorni": len(d)} for d in sim.values()]
    v_lista = C.v_simmetrica(tutti)
    out = []
    for v in VARIANTI:
        r = None
        if v not in falliti:
            try:
                r = valuta(v, sim[v], spy, tutti, v_lista)
            except Exception as e:
                falliti[v] = f"{e!r} | {traceback.format_exc(limit=2)}".replace("\n", " | ")
        if r is None:
            out.append({"variante": v, "errore": falliti[v]})
            if registrare:
                registra(riga_da(v, None, falliti[v]))
            continue
        out.append(r)
        if registrare:
            registra(riga_da(v, r))
    ok = [v for v in sim if v not in falliti]
    gr = C.gruppi({f"V{v}": sim[v]["netto"] for v in ok}) if len(ok) > 1 else []
    (RIS / "varianti.json").write_text(json.dumps({"varianti": out, "gruppi_per_correlazione": len(gr)}, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    pd.DataFrame({f"V{v}": sim[v]["netto"] for v in ok} | {"SPY": spy.reindex(sim[ok[0]].index)}).to_csv(RIS / "rendimenti_giornalieri.csv")
    vault.controlla_serie(pd.read_csv(RIS / "rendimenti_giornalieri.csv", index_col=0, parse_dates=True))
    print("giorni", {v: len(sim[v]) for v in ok}, "falliti", list(falliti), "gruppi", len(gr), "z disponibili", int(sig["z"].notna().sum()))
    for r in out:
        if "errore" in r:
            print(r["variante"], r["errore"][:100]); continue
        print(f"{r['nome']}: sh {r['sharpe']:.2f} (SPY {r['sharpe_spy']:.2f}) ann.comp {r['annuo_composto']*100:.1f}% (SPY {r['annuo_composto_spy']*100:.1f}%) t {r['t_robusto']:.2f} "
              f"p6 {r['prob_sconto6']:.2f} vsSPY {r['prob_battere_spy']:.2f} anni neg {r['anni_non_positivi']} dd {r['discesa_max']*100:.0f}% cambi {r['cambi']} -> {'PASSA' if r['passa'] else 'no'}")
    return out


if __name__ == "__main__":
    principale(registrare="--prova" not in sys.argv)
