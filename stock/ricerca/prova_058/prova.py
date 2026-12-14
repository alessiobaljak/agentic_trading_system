"""Prova 58: la volatilità negoziata (SVXY per incassare il premio in calma, UVXY per proteggersi in tempesta). Regole: REGOLE.md; letture: VERIFICA.md.

    python3 -m stock.ricerca.prova_058.prova --controllo   # solo il controllo dei dati (scrive risultati/controllo_dati.md, nessun rendimento di strategia)
    python3 -m stock.ricerca.prova_058.prova --prova       # calcola ma non registra
    python3 -m stock.ricerca.prova_058.prova               # esegue le 6 varianti e le registra in risultati/varianti.csv (solo aggiunta)
Nessun caso casuale: nessun seme. Dati fino al 31/12/2024 (vault)."""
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
from stock.ricerca.prova_058 import scarica

QUI = Path(__file__).parent
RIS = QUI / "risultati"
REGISTRO = RIS / "varianti.csv"
COMMIT_REGOLE = "98897e3"
LATO = 0.0005                 # 0,05% per lato (regole)
SEC = 0.0000206               # tassa SEC sulle vendite (come le prove 34 e 56)
N_PROVE = 12
INIZIO_ESAME, FINE = pd.Timestamp("2016-01-04"), vault.FINE_SVILUPPO
SU, GIU = 1.00, 0.95          # isteresi della tempesta
SOGLIA_CALMA, SOGLIA_PICCO = 0.90, 0.15
W_SVXY, W_UVXY = 0.25, 0.20
SCALA = "giorni di borsa (252): segnale con le chiusure di t, ordine alla chiusura di t+1, posizione tenuta fino al cambio di segnale"
COLONNE = ["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "commit", "commit_regole", "seme", "giorni", "ordini",
           "sharpe", "annuo_somma", "annuo_composto", "discesa_max", "t_robusto", "prob_sconto12", "prob_senza_sconto", "prob_battere_spy", "sharpe_spy",
           "anni_non_positivi", "beta", "cambi", "costo_annuo", "esito", "note"]

VARIANTI = {
    1: {"nome": "V1_SVXY_calma", "regola": "SVXY 25% se S<0,90"},
    2: {"nome": "V2_SVXY_calma_senza_picco", "regola": "SVXY 25% se S<0,90 e VIX3g<=+15%"},
    3: {"nome": "V3_UVXY_tempesta", "regola": "UVXY 20% se tempesta accesa (1,00/0,95)"},
    4: {"nome": "V4_UVXY_tempesta_confermata", "regola": "UVXY 20% se tempesta accesa e (gia' dentro o SPYs); esce a S<0,95"},
    5: {"nome": "V5_miscela_2_e_3", "regola": "tempesta -> V3; altrimenti V2"},
    6: {"nome": "V6_miscela_2_e_4", "regola": "V4 dentro -> UVXY; altrimenti V2"},
}


# ------------------------------------------------------------------ dati
def carica() -> dict:
    spy_df = vault.taglia(pd.read_csv(DATI / "SPY.csv", index_col=0, parse_dates=True)).sort_index()
    out = {"spy_df": spy_df}
    for s in scarica.SIMBOLI:
        out[s] = scarica.scarica(s)
    for n in ("VIX", "VIX3M"):
        out[n] = pd.read_csv(DATI / f"p34_yahoo_{n}.csv", index_col=0, parse_dates=True).sort_index()
    for k in ("UVXY", "SVXY", "VIX", "VIX3M"):
        vault.controlla_serie(out[k])
    vault.controlla_serie(spy_df)
    return out


def pannello(d: dict) -> pd.DataFrame:
    """Giorni di borsa comuni a UVXY e SVXY (3.332, dal 4/10/2011), tutte le serie sul loro calendario, solo Close."""
    idx = d["UVXY"].index.intersection(d["SVXY"].index)
    spy = d["spy_df"]["Adj Close"].astype(float)
    sma = spy.rolling(200).mean()                      # sull'intera storia dello SPY (nessun vuoto iniziale)
    p = pd.DataFrame({"UVXY": d["UVXY"]["Close"].astype(float), "SVXY": d["SVXY"]["Close"].astype(float),
                      "VIX": d["VIX"]["Close"].astype(float), "VIX3M": d["VIX3M"]["Close"].astype(float),
                      "SPY": spy, "SPYs": (spy < sma).where(sma.notna())}).reindex(idx)
    if p[["UVXY", "SVXY", "VIX", "VIX3M", "SPY"]].isna().any().any():
        raise RuntimeError("vuoti nel pannello")
    return p


def controllo(d: dict) -> str:
    L = ["# Prova 58: controllo dei dati (14 dicembre 2026, prima di ogni rendimento di strategia)\n"]
    ok = True
    sp = d["spy_df"].index
    for s in ("UVXY", "SVXY"):
        x = d[s]
        c, r = x["Close"], x["Close"].pct_change()
        L.append(f"## {s}\nRighe {len(x)}, dal {x.index[0].date()} al {x.index[-1].date()}; `Close` vuoti {int(c.isna().sum())}, `Close` non positivi {int((c <= 0).sum())}, "
                 f"aperture vuote {int(x['Open'].isna().sum())} (non usate); `Adj Close` diverso da `Close` in {int((abs(x['Adj Close'] / c - 1) > 1e-6).sum())} giorni; "
                 f"giorni non nel calendario dello SPY {len(x.index.difference(sp))}, giorni dello SPY (dal {x.index[0].date()}) senza {s} {len(sp[sp >= x.index[0]].difference(x.index))}.")
        L.append(f"`Close` minimo {c.min():.4g}, massimo {c.max():.4g} (livelli enormi per UVXY: Yahoo ricalcola tutta la storia indietro con ogni raggruppamento; contano solo i rapporti fra giorni).")
        L.append(f"Giorni con |variazione| oltre il 60% (soglia scritta nelle regole):")
        for t, v in r[abs(r) > 0.60].items():
            L.append(f"* {t.date()}: {v*100:+.1f}%  (Close {c.shift(1)[t]:.6g} -> {c[t]:.6g})")
        L.append("Giorni con |variazione| fra 40% e 60% (controllo in più):")
        for t, v in r[(abs(r) > 0.40) & (abs(r) <= 0.60)].items():
            L.append(f"* {t.date()}: {v*100:+.1f}%")
        L.append("Variazioni dei giorni attorno al 5 febbraio 2018 e al 9-16 marzo 2020 (Close):")
        for a, b in (("2018-02-01", "2018-02-09"), ("2020-03-09", "2020-03-16")):
            L.append("* " + "; ".join(f"{t.date()} {c[t]:.6g} ({r[t]*100:+.1f}%)" for t in c.loc[a:b].index))
        # raggruppamenti non aggiustati: un salto di segno opposto e dimensione tipica 1/2,1/4,1/5,1/10 in un giorno
        sospetti = [t for t, v in r.items() if abs(v) > 0.60 and t.date().isoformat() not in ("2018-02-05", "2018-02-06")]
        if sospetti:
            ok = False
        L.append(f"Salti oltre il 60% fuori dagli eventi attesi (5-6 febbraio 2018): {len(sospetti)}.\n")
    L.append("## VIX e VIX3M\n" + "; ".join(f"{n}: righe {len(d[n])}, `Close` vuoti {int(d[n]['Close'].isna().sum())}, aperture vuote nel 2016-2024 {int(d[n].loc['2016':, 'Open'].isna().sum())} (non usate), `Close` su giorni dello SPY dal 2011-10-04 vuoti {int(d[n]['Close'].reindex(sp[sp >= d['UVXY'].index[0]]).isna().sum())}" for n in ("VIX", "VIX3M")))
    L.append("")
    fin = max(d[k].index.max() for k in ("UVXY", "SVXY", "VIX", "VIX3M"))
    L.append(f"Ultima data in tutti i file: {fin.date()} (nessun dato dal 2025).")
    L.append("\nEsito del controllo: " + ("PASSATO (nessun salto da raggruppamento non aggiustato)" if ok else "FALLITO: si ferma tutto"))
    (RIS / "controllo_dati.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    if not ok:
        raise RuntimeError("controllo dati fallito: salto sospetto")
    return "\n".join(L)


# ------------------------------------------------------------------ segnali (solo dati fino a t)
def segnali(p: pd.DataFrame) -> pd.DataFrame:
    S = p["VIX"] / p["VIX3M"]
    on, stato = [], False
    for v in S.to_numpy():
        if stato:
            if v < GIU:
                stato = False
        elif v >= SU:
            stato = True
        on.append(stato)
    tempesta = pd.Series(on, index=p.index)
    vix3g = p["VIX"] / p["VIX"].shift(3) - 1
    calma = (S < SOGLIA_CALMA)
    v2 = calma & (vix3g <= SOGLIA_PICCO)               # vix3g vuoto (primi 3 giorni): non vale
    spys = p["SPYs"].astype(object).where(p["SPYs"].notna(), False).astype(bool)
    dentro4, st = [], False
    for t, spy_s in zip(tempesta.to_numpy(), spys.to_numpy()):
        st = bool(t and (st or spy_s))
        dentro4.append(st)
    return pd.DataFrame({"S": S, "tempesta": tempesta, "calma": calma, "vix3g": vix3g, "v2": v2, "spys": spys, "dentro4": pd.Series(dentro4, index=p.index)})


def bersaglio(v: int, g: pd.Series) -> tuple[str | None, float]:
    """Cosa si vuole tenere dopo l'ordine che segue la chiusura del giorno del segnale g."""
    if v == 1:
        return ("SVXY", W_SVXY) if g["calma"] else (None, 0.0)
    if v == 2:
        return ("SVXY", W_SVXY) if g["v2"] else (None, 0.0)
    if v == 3:
        return ("UVXY", W_UVXY) if g["tempesta"] else (None, 0.0)
    if v == 4:
        return ("UVXY", W_UVXY) if g["dentro4"] else (None, 0.0)
    if v == 5:
        return ("UVXY", W_UVXY) if g["tempesta"] else (("SVXY", W_SVXY) if g["v2"] else (None, 0.0))
    return ("UVXY", W_UVXY) if g["dentro4"] else (("SVXY", W_SVXY) if g["v2"] else (None, 0.0))


def simula(v: int, p: pd.DataFrame, sg: pd.DataFrame) -> pd.DataFrame:
    """Conto in dollari: l'ordine deciso con il segnale di t viene eseguito alla chiusura di t+1 (nessun dato dopo t). Si tiene la posizione (nessun
    ribilanciamento) fino a che il bersaglio cambia; cambio = vendita intera (costo 0,05% + tassa SEC) e acquisto (0,05%) del peso sul valore del conto."""
    idx = p.index
    cash, titolo, quote = 1.0, None, 0.0
    fine_prec = 1.0
    righe = []
    for i in range(len(idx)):
        px = {k: float(p[k].iloc[i]) for k in ("UVXY", "SVXY")}
        valore = quote * px[titolo] if titolo else 0.0
        eq_mercato = cash + valore
        costo, scambi = 0.0, 0
        if i >= 1:
            tit, w = bersaglio(v, sg.iloc[i - 1])
            if tit != titolo:
                if titolo:
                    c = valore * (LATO + SEC)
                    cash += valore - c
                    costo += c
                    titolo, quote, valore = None, 0.0, 0.0
                    scambi += 1
                if tit:
                    importo = w * (cash + valore)
                    c = importo * LATO
                    cash -= importo + c
                    costo += c
                    titolo, quote = tit, importo / px[tit]
                    scambi += 1
        valore_fin = quote * px[titolo] if titolo else 0.0
        eq_fine = cash + valore_fin
        righe.append({"lordo": eq_mercato / fine_prec - 1, "netto": eq_fine / fine_prec - 1, "costo": costo / fine_prec, "scambi": scambi,
                      "peso": (valore / eq_mercato) if eq_mercato else 0.0, "titolo": titolo or "", "SVXY_dentro": float(titolo == "SVXY"), "UVXY_dentro": float(titolo == "UVXY")})
        fine_prec = eq_fine
    return pd.DataFrame(righe, index=idx).iloc[1:]


# ------------------------------------------------------------------ esame e misure
def composto(x: pd.Series) -> float:
    return float((1 + x).prod() - 1)


def altre_serie() -> dict:
    R = QUI.parent
    altre = {}
    d = pd.read_csv(R / "prova_034/risultati/serie_nette.csv.gz", index_col=0, parse_dates=True)
    for c in d.columns:
        if c.startswith("A "):
            altre[f"34A:{c}"] = d[c]
    d = pd.read_csv(R / "prova_036/risultati/serie_nette.csv.gz", index_col=0, parse_dates=True)
    for c in d.columns:
        altre[f"36:{c}"] = d[c]
    d = pd.read_csv(R / "prova_050/risultati/serie_nette.csv.gz", index_col=0, parse_dates=True)
    altre["50:B3_VIX9D_sopra_VIX_fuori"] = d["B3_VIX9D_sopra_VIX_fuori"]
    return altre


def valuta(v: int, df: pd.DataFrame, spy: pd.Series, tutti: list, sg: pd.DataFrame, altre: dict) -> dict:
    x = df["netto"]
    ex = E.esame(x, spy)
    m, iv, cs = ex["misure"], ex["in_vigore"], ex["confronto_spy"]
    v_lista = C.v_simmetrica(tutti)
    usate_tutte = len(v_lista) < 2
    sr_prove = [g["sharpe"] for g in tutti] if usate_tutte else v_lista
    p12 = C.sharpe_corretto(m["sharpe"], iv["giorni_efficaci"], m["asimmetria"], m["curtosi"], sr_prove, N_PROVE)
    batte_prob = cs["probabilita_di_battere_lo_spy"] >= E.SOGLIA_PROBABILITA
    batte = batte_prob or cs["sharpe_piu_alto"]
    neg = ex["esame"]["anni_non_positivi"]
    senza_peso = [int(a) for a, g in df.groupby(df.index.year) if not (g["peso"].abs() > 0).any()]
    neg_comp = [a for a, r in ex["per_anno_composto"].items() if not r > 0]
    motivi = []
    if not m["annuo_somma"] > 0:
        motivi.append("netto non positivo")
    if neg:
        motivi.append("anni non positivi " + ",".join(map(str, neg)))
    if iv["t_robusto"] < E.SOGLIA_T:
        motivi.append(f"t robusto {iv['t_robusto']:.2f} sotto 3")
    if p12 < E.SOGLIA_PROBABILITA:
        motivi.append(f"probabilita' con sconto N=12 {p12:.2f} sotto 0,80")
    if not batte:
        motivi.append(f"non batte lo SPY (probabilita' {cs['probabilita_di_battere_lo_spy']:.2f}, Sharpe piu basso)")
    s = spy.reindex(x.index)
    giu = s < -0.02
    senza20 = x[x.index.year != 2020]
    lordo_anno = {int(a): composto(g) for a, g in df["lordo"].groupby(df.index.year)}
    corr = {}
    for n, o in altre.items():
        c = pd.concat([x, o], axis=1).dropna()
        corr[n] = float(c.corr().iloc[0, 1]) if len(c) > 250 and c.iloc[:, 0].std() > 0 and c.iloc[:, 1].std() > 0 else float("nan")
    gsg = sg.loc[x.index]
    anni = len(x) / 252
    return {"variante": v, **VARIANTI[v], "giorni": len(x), "ordini": int(df["scambi"].sum()), "sharpe": m["sharpe"], "annuo_somma": m["annuo_somma"],
            "annuo_composto": m["annuo_composto"], "discesa_max": m["discesa_max"], "volatilita": m["volatilita"], "t_robusto": iv["t_robusto"],
            "t_semplice": iv["t_semplice"], "giorni_efficaci": iv["giorni_efficaci"], "prob_senza_sconto": iv["probabilita"], "prob_sconto12": p12,
            "soglia_sharpe_sconto12": C.soglia_sharpe(sr_prove, N_PROVE), "v_con_tutte_e_12": usate_tutte, "prob_battere_spy": cs["probabilita_di_battere_lo_spy"],
            "sharpe_piu_alto_dello_spy": bool(cs["sharpe_piu_alto"]), "sharpe_spy": cs["misure"]["sharpe"], "annuo_composto_spy": cs["misure"]["annuo_composto"],
            "discesa_spy": cs["misure"]["discesa_max"], "batte_secondo_regola": bool(batte), "batte_per_probabilita": bool(batte_prob),
            "per_anno_somma": ex["per_anno"], "per_anno_composto_netto": ex["per_anno_composto"], "per_anno_composto_lordo": lordo_anno,
            "anni_non_positivi": neg, "anni_non_positivi_composto": neg_comp, "anni_senza_peso": senza_peso,
            "beta": float(np.cov(x, s)[0, 1] / np.var(s, ddof=1)), "correlazione_spy": float(np.corrcoef(x, s)[0, 1]),
            "giorni_spy_sotto_2pct": int(giu.sum()), "rend_medio_nei_giorni_spy_sotto_2pct": float(x[giu].mean()), "rend_somma_nei_giorni_spy_sotto_2pct": float(x[giu].sum()),
            "spy_medio_nei_giorni_sotto_2pct": float(s[giu].mean()),
            "sharpe_senza_2020": E.sharpe(senza20), "annuo_composto_senza_2020": float((1 + senza20).prod() ** (252 / len(senza20)) - 1),
            "giorni_tempesta": int(gsg["tempesta"].sum()), "giorni_calma_S_sotto_0_90": int(gsg["calma"].sum()), "giorni_intermedi": int((~gsg["tempesta"] & ~gsg["calma"]).sum()),
            "giorni_con_posizione": int((df["peso"].abs() > 0).sum()), "giorni_SVXY": int(df["SVXY_dentro"].sum()), "giorni_UVXY": int(df["UVXY_dentro"].sum()),
            "peso_medio": float(df["peso"].mean()), "cambi_anno": float(df["scambi"].sum() / anni), "costo_annuo": float(df["costo"].sum() / anni),
            "costo_medio_bp_giorno": float(df["costo"].mean() * 1e4), "sharpe_senza_costi": E.sharpe(df["lordo"]),
            "inizio": str(x.index[0].date()), "fine": str(x.index[-1].date()), "correlazioni": corr, "motivi": motivi, "passa": not motivi}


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
    base = {"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 58, "variante": par["nome"], "parametri": json.dumps(par, ensure_ascii=False),
            "impronta_parametri": impronta(par), "scala_di_tempo": SCALA, "commit": commit(), "commit_regole": COMMIT_REGOLE, "seme": "nessuno"}
    if r is None:
        return {**base, "esito": "FALLITA", "note": (errore or "")[:300]}
    return {**base, **{k: _f(r[k]) for k in ("giorni", "ordini", "sharpe", "annuo_somma", "annuo_composto", "discesa_max", "t_robusto", "prob_sconto12",
                                             "prob_senza_sconto", "prob_battere_spy", "sharpe_spy", "beta")},
            "cambi": _f(r["cambi_anno"]), "costo_annuo": _f(r["costo_annuo"]), "anni_non_positivi": ",".join(map(str, r["anni_non_positivi"])),
            "esito": "passa esame" if r["passa"] else "non promettente", "note": "; ".join(r["motivi"])}


def principale(registrare: bool = True):
    RIS.mkdir(exist_ok=True)
    d = carica()
    controllo(d)
    p = pannello(d)
    sg = segnali(p)
    spy_all = p["SPY"].pct_change()
    fin = (p.index >= INIZIO_ESAME) & (p.index <= FINE)
    spy = spy_all[fin]
    sim, falliti = {}, {}
    for v in VARIANTI:
        try:
            df = simula(v, p, sg)
            vault.controlla_serie(df)
            sim[v] = df[(df.index >= INIZIO_ESAME) & (df.index <= FINE)]
        except Exception as e:
            falliti[v] = f"{e!r} | {traceback.format_exc(limit=2)}".replace("\n", " | ")
    altre = altre_serie()
    tutti = [{"sharpe": E.sharpe(sim[v]["netto"]), "giorni": len(sim[v])} for v in sim]
    # le 6 della parte A della prova 34, ricalcolate sugli stessi giorni (2016-2024), entrano in V e in N
    for n, s in altre.items():
        if n.startswith("34A:"):
            s2 = s[(s.index >= INIZIO_ESAME) & (s.index <= FINE)]
            tutti.append({"sharpe": E.sharpe(s2), "giorni": len(s2)})
    out = []
    for v in VARIANTI:
        if v in falliti:
            out.append({"variante": v, "errore": falliti[v]})
            if registrare:
                registra(riga_da(v, None, falliti[v]))
            continue
        try:
            r = valuta(v, sim[v], spy, tutti, sg, altre)
        except Exception as e:
            falliti[v] = f"{e!r} | {traceback.format_exc(limit=2)}".replace("\n", " | ")
            out.append({"variante": v, "errore": falliti[v]})
            if registrare:
                registra(riga_da(v, None, falliti[v]))
            continue
        out.append(r)
        if registrare:
            registra(riga_da(v, r))
    (RIS / "varianti.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    ok = [v for v in sim if v not in falliti]
    pd.DataFrame({VARIANTI[v]["nome"]: sim[v]["netto"] for v in ok} | {"SPY": spy.reindex(sim[ok[0]].index)}).to_csv(RIS / "rendimenti_giornalieri.csv")
    pd.concat({VARIANTI[v]["nome"]: sim[v][["lordo", "costo", "peso", "titolo", "scambi"]] for v in ok}, axis=1).to_csv(RIS / "dettaglio_giornaliero.csv")
    sg[fin].to_csv(RIS / "segnali_per_giorno.csv")
    vault.controlla_serie(pd.read_csv(RIS / "rendimenti_giornalieri.csv", index_col=0, parse_dates=True))
    print("inizio", sim[ok[0]].index[0].date(), "fine", sim[ok[0]].index[-1].date(), "giorni", len(sim[ok[0]]), "falliti", list(falliti))
    for r in out:
        if "errore" in r:
            print(r["variante"], r["errore"][:100])
            continue
        print(f"{r['nome']}: sh {r['sharpe']:.2f} (SPY {r['sharpe_spy']:.2f}) annuo {r['annuo_composto']*100:.1f}% t {r['t_robusto']:.2f} p12 {r['prob_sconto12']:.2f} "
              f"vsSPY {r['prob_battere_spy']:.2f} anni neg {r['anni_non_positivi']} beta {r['beta']:.2f} dd {r['discesa_max']*100:.0f}% -> {'PASSA' if r['passa'] else 'no'}")
    return out


if __name__ == "__main__":
    if "--controllo" in sys.argv:
        RIS.mkdir(exist_ok=True)
        print(controllo(carica())[-1200:])
    else:
        principale(registrare="--prova" not in sys.argv)
