"""Prova 59: l'eccesso di giorno dei fondi dei paesi asiatici che la notte rientra. Regole: REGOLE.md; letture: VERIFICA.md.

    python3 -m stock.ricerca.prova_059.prova --controllo   # solo controllo dei dati (nessun rendimento), scrive risultati/controllo_dati.md
    python3 -m stock.ricerca.prova_059.prova               # esegue le 4 varianti e le registra in risultati/varianti.csv (solo aggiunta)
    python3 -m stock.ricerca.prova_059.prova --prova       # come sopra ma senza registrare
Nessun caso casuale: nessun seme. Dati fino al 31/12/2024 (vault).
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
from stock.ricerca.prova_059 import scarica

QUI = Path(__file__).parent
RIS = QUI / "risultati"
REGISTRO = RIS / "varianti.csv"
COMMIT_REGOLE = "98897e3"
FINESTRA = 60
COSTO_FONDO = 0.0005          # 0,05% per lato
COSTO_SPY = 0.0001            # 0,01% per lato
TASSA_SEC = 0.0000206         # sulle vendite (dei fondi e dello SPY)
PRESTITO = 0.003              # 0,3% l'anno sul venduto, per giorno di calendario
FONDI = scarica.FONDI
N_PROVE = 93                  # 4 + 89 varianti della prova 28 che usano i fondi per paese (VERIFICA.md 1)
N_PROVE_ALTRI = {"4+102 (tutta la griglia 28)": 106, "4+81 (senza le miscele G)": 85}
SCALA = "giorni di borsa; ordine all'asta di chiusura di t, uscita all'asta di apertura di t+1 (solo la notte); conto su 252 giorni"
COLONNE = ["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "commit", "commit_regole", "seme", "giorni", "notti_con_posizione",
           "sharpe_netto", "sharpe_lordo", "annuo_somma", "annuo_composto", "discesa_max", "t_robusto", "prob_sconto93", "prob_senza_sconto", "prob_battere_spy",
           "sharpe_spy", "anni_non_positivi", "beta", "costo_bp_giorno", "esito", "note"]

VARIANTI = {
    1: {"nome": "V1_rientro_continuo", "regola": "p_i = -clip(z_i,-2,2)/12 per 6 fondi, ogni giorno"},
    2: {"nome": "V2_rientro_solo_grandi_mosse", "regola": "come V1 solo se |m(t)|>=1%"},
    3: {"nome": "V3_un_solo_fondo_estremo", "regola": "fondo con |z| massimo se |z|>=2: p=-sign(z)*0,5"},
    4: {"nome": "V4_contrario_di_V1", "regola": "p_i = +clip(z_i,-2,2)/12"},
}


# ------------------------------------------------------------------ dati
def carica() -> dict:
    spy = vault.taglia(pd.read_csv(DATI / "SPY.csv", index_col=0, parse_dates=True)).sort_index()
    vault.controlla_serie(spy)
    spy = spy.loc["2016-01-04":].copy()
    spy["AdjOpen"] = spy["Open"] * spy["Adj Close"] / spy["Close"]
    spy = spy.rename(columns={"Adj Close": "AdjClose"})
    f = {s: scarica.fondo(s) for s in FONDI}
    return {"SPY": spy, **f}


def controllo_dati(d: dict) -> str:
    spy = d["SPY"]
    righe = ["# Prova 59: controllo dei dati (14 dicembre 2026, fatto prima di ogni rendimento della strategia)", ""]
    righe.append(f"SPY: {len(spy)} giorni dal {spy.index[0].date()} al {spy.index[-1].date()} (`dati/SPY.csv`, `Open` e `Close` non corretti, `Adj Close` corretto; AdjOpen = Open x AdjClose / Close).")
    for s in FONDI:
        x = d[s]
        stesso = x.index.equals(spy.index)
        gap_r = x["Open"].shift(-1) / x["Close"] - 1
        gap_a = x["AdjOpen"].shift(-1) / x["AdjClose"] - 1
        dif = (gap_r - gap_a).dropna()
        stacchi = dif[dif.abs() > 0.0005]
        salti = gap_a.dropna()
        righe.append(f"* **{s}**: {len(x)} giorni {x.index[0].date()} - {x.index[-1].date()}, stesso calendario dello SPY: {stesso}; vuoti in Open/Close: "
                     f"{int(x[['Open','Close']].isna().sum().sum())}; Open o Close non positivi: {int((x[['Open','Close']] <= 0).sum().sum())}.")
        righe.append(f"  Giorni di stacco (differenza fra salto grezzo e salto corretto sopra 0,05%): {len(stacchi)}; "
                     f"su questi il salto corretto Close(t) -> Open(t+1) e' quello usato dalla prova (il dividendo e' di chi tiene alla chiusura di t, anche se vende all'apertura dello stacco). "
                     f"Salto notturno corretto: minimo {salti.min()*100:.2f}%, massimo {salti.max()*100:.2f}%; giorni con |salto| sopra 8%: {int((salti.abs()>0.08).sum())}.")
        if len(stacchi):
            righe.append("  Elenco stacchi (data t, differenza grezzo-corretto in %): " + "; ".join(f"{i.date()} {v*100:.2f}" for i, v in stacchi.items()))
    righe.append("")
    righe.append("Nessun salto falso: la prova usa solo il salto corretto (AdjOpen(t+1)/AdjClose(t)); lo stacco del dividendo non crea un salto. Non e' stato calcolato nessun rendimento della strategia.")
    righe.append("Nessun dato dal 1 gennaio 2025 (`vault.taglia`, `vault.controlla_serie`).")
    return "\n".join(righe) + "\n"


# ------------------------------------------------------------------ segnali (solo sedute prima di t)
def beta_e_dev(s: np.ndarray, m: np.ndarray) -> tuple[float, float]:
    """Pendenza dei minimi quadrati di s su m (con intercetta) e deviazione (ddof 1) dei residui s - beta*m sulla finestra data."""
    b = float(np.cov(s, m, ddof=1)[0, 1] / np.var(m, ddof=1))
    res = s - b * m
    return b, float(res.std(ddof=1))


def segnali(S: pd.DataFrame, m: pd.Series) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Per ogni giorno t (dalla 61esima seduta): beta, e, z di ogni fondo. beta e deviazione dalle FINESTRA sedute prima di t (t escluso)."""
    idx = S.index
    beta = pd.DataFrame(np.nan, index=idx, columns=S.columns)
    z = beta.copy()
    e = beta.copy()
    for k in range(FINESTRA, len(idx)):
        w = slice(k - FINESTRA, k)                       # sedute k-60 .. k-1
        mw = m.to_numpy()[w]
        for c in S.columns:
            b, dev = beta_e_dev(S[c].to_numpy()[w], mw)
            beta.iloc[k, beta.columns.get_loc(c)] = b
            ee = S[c].iloc[k] - b * m.iloc[k]
            e.iloc[k, e.columns.get_loc(c)] = ee
            z.iloc[k, z.columns.get_loc(c)] = ee / dev
    return beta, e, z


def pesi(v: int, z: pd.DataFrame, m: pd.Series) -> pd.DataFrame:
    zc = z.clip(-2, 2)
    if v == 1:
        p = -zc / 12
    elif v == 2:
        p = (-zc / 12).mul((m.abs() >= 0.01).astype(float), axis=0)
    elif v == 3:
        p = pd.DataFrame(0.0, index=z.index, columns=z.columns)
        az = z.abs()
        for t in z.index:
            r = az.loc[t]
            if r.isna().all():
                continue
            c = r.idxmax()
            if r[c] >= 2:
                p.loc[t, c] = -np.sign(z.loc[t, c]) * 0.5
    else:
        p = zc / 12
    p = p.where(z.notna(), 0.0)
    lordo = p.abs().sum(axis=1)
    f = (1 / lordo).where(lordo > 1, 1.0)               # mai somma dei pesi lordi sopra 1 (sui fondi)
    return p.mul(f, axis=0)


# ------------------------------------------------------------------ conto
def notte(d: dict) -> pd.DataFrame:
    """Rendimento Close(t) -> Open(t+1), corretto per i dividendi, indicato al giorno t. L'ultimo giorno non ha notte (nessun dato 2025)."""
    out = {}
    for s in FONDI + ["SPY"]:
        x = d[s]
        out[s] = x["AdjOpen"].shift(-1) / x["AdjClose"] - 1
    return pd.DataFrame(out).iloc[:-1]


def simula(v: int, beta: pd.DataFrame, z: pd.DataFrame, m: pd.Series, nt: pd.DataFrame, idx_cal: pd.DatetimeIndex) -> pd.DataFrame:
    p = pesi(v, z, m).loc[nt.index]
    b = beta.loc[nt.index].fillna(0.0)
    h = -(b * p).sum(axis=1)                              # copertura sullo SPY: segno opposto alla somma beta*p
    lordo = (p * nt[FONDI]).sum(axis=1) + h * nt["SPY"]
    lungo_corto = p.abs().sum(axis=1)
    costo_fondi = 2 * COSTO_FONDO * lungo_corto
    costo_spy = 2 * COSTO_SPY * h.abs()
    tassa = TASSA_SEC * (lungo_corto + h.abs())           # ogni posizione ha una vendita (corto: all'ingresso; lungo: all'uscita)
    venduto = p.clip(upper=0).abs().sum(axis=1) + h.clip(upper=0).abs()
    giorni_cal = pd.Series((idx_cal[1:] - idx_cal[:-1]).days, index=idx_cal[:-1]).reindex(nt.index)
    prestito = PRESTITO * venduto * giorni_cal / 365
    costo = costo_fondi + costo_spy + tassa + prestito
    df = pd.DataFrame({"lordo": lordo, "costo": costo, "netto": lordo - costo, "peso_fondi": lungo_corto, "copertura": h})
    df = df.loc[df.index[df.index >= z.dropna(how="all").index[0]]]
    df.index = idx_cal[1:][np.isin(idx_cal[:-1], df.index)]   # indicizzato al giorno di uscita (apertura di t+1)
    return df, p


def anni_neg(x: pd.Series) -> list:
    return [int(a) for a, g in x.groupby(x.index.year) if not g.mean() > 0]


def valuta(v: int, df: pd.DataFrame, spy: pd.Series, tutti: list) -> dict:
    x = df["netto"]
    ex = E.esame(x, spy)
    m, iv = ex["misure"], ex["in_vigore"]
    v_lista = C.v_simmetrica(tutti)
    usate_tutte = len(v_lista) < 2
    sr_prove = [g["sharpe"] for g in tutti] if usate_tutte else v_lista
    pN = C.sharpe_corretto(m["sharpe"], iv["giorni_efficaci"], m["asimmetria"], m["curtosi"], sr_prove, N_PROVE)
    pAlt = {k: C.sharpe_corretto(m["sharpe"], iv["giorni_efficaci"], m["asimmetria"], m["curtosi"], sr_prove, n) for k, n in N_PROVE_ALTRI.items()}
    cs = ex["confronto_spy"]
    batte = cs["probabilita_di_battere_lo_spy"] >= E.SOGLIA_PROBABILITA
    neg = anni_neg(x)
    s = spy.reindex(x.index)
    beta = float(np.cov(x, s)[0, 1] / np.var(s, ddof=1))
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
        motivi.append(f"non batte lo SPY (probabilita' {cs['probabilita_di_battere_lo_spy']:.2f})")
    anni = len(x) / 252
    prima, seconda = x[x.index.year <= 2019], x[x.index.year >= 2020]
    crollo = x[s < -0.02]
    return {"variante": v, **VARIANTI[v], "giorni": len(x), "notti_con_posizione": int((df["peso_fondi"] > 0).sum()),
            "sharpe": m["sharpe"], "sharpe_lordo": E.sharpe(df["lordo"]), "annuo_somma": m["annuo_somma"], "annuo_composto": m["annuo_composto"],
            "discesa_max": m["discesa_max"], "t_robusto": iv["t_robusto"], "t_semplice": iv["t_semplice"], "giorni_efficaci": iv["giorni_efficaci"],
            "prob_senza_sconto": iv["probabilita"], "prob_sconto93": pN, "prob_altri_N": pAlt, "soglia_sharpe_sconto": C.soglia_sharpe(sr_prove, N_PROVE),
            "v_con_tutte": usate_tutte, "prob_battere_spy": cs["probabilita_di_battere_lo_spy"], "sharpe_piu_alto_dello_spy": bool(cs["sharpe_piu_alto"]),
            "sharpe_spy": cs["misure"]["sharpe"], "annuo_composto_spy": cs["misure"]["annuo_composto"], "per_anno_somma": ex["per_anno"],
            "per_anno_composto": ex["per_anno_composto"], "per_anno_lordo": {int(a): float(g.mean() * 252) for a, g in df["lordo"].groupby(df.index.year)},
            "anni_non_positivi": neg, "beta": beta, "costo_bp_giorno": float(df["costo"].mean() * 1e4), "costo_annuo": float(df["costo"].sum() / anni),
            "sharpe_2016_2019": E.sharpe(prima), "sharpe_2020_2024": E.sharpe(seconda), "giorni_spy_sotto_2pct": int(len(crollo)),
            "rend_medio_giorni_spy_sotto_2pct_bp": float(crollo.mean() * 1e4) if len(crollo) else float("nan"),
            "inizio": str(x.index[0].date()), "fine": str(x.index[-1].date()), "motivi": motivi, "passa": not motivi}


def impronta(v: dict) -> str:
    return hashlib.sha1(json.dumps(v, sort_keys=True).encode()).hexdigest()[:10]


def commit() -> str:
    c = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=QUI).stdout.strip()
    return f"{c} (codice della prova non ancora committato)"


def _f(x):
    return "" if x is None or (isinstance(x, float) and not np.isfinite(x)) else (f"{x:.4f}" if isinstance(x, float) else x)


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
    base = {"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 59, "variante": par["nome"], "parametri": json.dumps(par, ensure_ascii=False),
            "impronta_parametri": impronta(par), "scala_di_tempo": SCALA, "commit": commit(), "commit_regole": COMMIT_REGOLE, "seme": "nessuno"}
    if r is None:
        return {**base, "esito": "FALLITA", "note": (errore or "")[:300]}
    riga = {**base, **{k: _f(r[k]) for k in ("giorni", "notti_con_posizione", "sharpe_lordo", "annuo_somma", "annuo_composto", "discesa_max", "t_robusto",
                                              "prob_sconto93", "prob_senza_sconto", "prob_battere_spy", "sharpe_spy", "beta", "costo_bp_giorno")}}
    riga["sharpe_netto"] = _f(r["sharpe"])
    riga["anni_non_positivi"] = ",".join(map(str, r["anni_non_positivi"]))
    riga["esito"] = "passa esame" if r["passa"] else "non promettente"
    riga["note"] = "; ".join(r["motivi"])
    return riga


def principale(registrare: bool = True):
    RIS.mkdir(exist_ok=True)
    d = carica()
    (RIS / "controllo_dati.md").write_text(controllo_dati(d), encoding="utf-8")
    spy_ret = d["SPY"]["AdjClose"].pct_change().dropna()
    S = pd.DataFrame({s: d[s]["Close"] / d[s]["Open"] - 1 for s in FONDI})
    m = d["SPY"]["Close"] / d["SPY"]["Open"] - 1
    beta, e, z = segnali(S, m)
    nt = notte(d)
    idx_cal = d["SPY"].index
    primo = z.dropna(how="all").index[0]
    nt = nt.loc[primo:]
    sim, falliti, pe = {}, {}, {}
    for v in VARIANTI:
        try:
            df, p = simula(v, beta, z, m, nt, idx_cal)
            vault.controlla_serie(df)
            sim[v], pe[v] = df, p
        except Exception as ex:
            falliti[v] = f"{ex!r} | {traceback.format_exc(limit=2)}".replace("\n", " | ")
    tutti = [{"sharpe": E.sharpe(sim[v]["netto"]), "giorni": len(sim[v])} for v in sim]
    out = []
    for v in VARIANTI:
        if v in falliti:
            out.append({"variante": v, "errore": falliti[v]})
            if registrare:
                registra(riga_da(v, None, falliti[v]))
            continue
        try:
            r = valuta(v, sim[v], spy_ret, tutti)
            p = pe[v].copy(); p.index = sim[v].index
            r["per_fondo_lordo_annuo"] = {c: float((p[c] * nt.set_index(sim[v].index)[c]).mean() * 252) for c in FONDI}
            r["correlazione_prova1"] = corr_prova1(sim[v]["netto"])
        except Exception as ex:
            out.append({"variante": v, "errore": f"{ex!r}"})
            if registrare:
                registra(riga_da(v, None, f"{ex!r} | {traceback.format_exc(limit=2)}".replace("\n", " | ")))
            continue
        out.append(r)
        if registrare:
            registra(riga_da(v, r))
    (RIS / "varianti.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    ok = list(sim)
    pd.DataFrame({v: sim[v]["netto"] for v in ok} | {"SPY": spy_ret.reindex(sim[ok[0]].index)}).to_csv(RIS / "rendimenti_giornalieri.csv")
    vault.controlla_serie(pd.read_csv(RIS / "rendimenti_giornalieri.csv", index_col=0, parse_dates=True))
    print("inizio", sim[ok[0]].index[0].date(), "fine", sim[ok[0]].index[-1].date(), "giorni", len(sim[ok[0]]), "falliti", list(falliti))
    for r in out:
        if "errore" in r:
            print(r["variante"], r["errore"][:100]); continue
        print(f"V{r['variante']}: netto {r['sharpe']:.2f} lordo {r['sharpe_lordo']:.2f} (SPY {r['sharpe_spy']:.2f}) t {r['t_robusto']:.2f} p93 {r['prob_sconto93']:.2f} "
              f"vsSPY {r['prob_battere_spy']:.2f} anni neg {r['anni_non_positivi']} beta {r['beta']:.2f} costo {r['costo_bp_giorno']:.1f}bp -> {'PASSA' if r['passa'] else 'no'}")
    return out


def corr_prova1(x: pd.Series) -> float:
    """Correlazione con la notte dello SPY (Close(t) -> Open(t+1), la serie su cui lavora la prova 1), ricalcolata qui perche' la prova 1 non ha un file di serie.
    La serie di x e' indicata al giorno di uscita (t+1); la notte dello SPY e' indicata allo stesso giorno di uscita."""
    spy = carica()["SPY"]
    n = (spy["AdjOpen"] / spy["AdjClose"].shift(1) - 1).dropna()
    c = pd.concat([x, n], axis=1).dropna()
    return float(c.corr().iloc[0, 1])


if __name__ == "__main__":
    if "--controllo" in sys.argv:
        RIS.mkdir(exist_ok=True)
        (RIS / "controllo_dati.md").write_text(controllo_dati(carica()), encoding="utf-8")
        print((RIS / "controllo_dati.md").read_text(encoding="utf-8")[:2500])
    else:
        principale(registrare="--prova" not in sys.argv)
