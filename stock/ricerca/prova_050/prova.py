"""Prova 50: gli indici Cboe delle strategie su opzioni (parte A) e i segnali dalle opzioni mai usati (parte B). Regole: REGOLE.md, letture: VERIFICA.md.
Lancio: python3 -m stock.ricerca.prova_050.prova   (scrive varianti.csv in sola aggiunta, risultati/ e RISULTATI_AUTO.md; a schermo meno di 20 righe).
Riusa senza modifiche: prova_036.prova (voti, peso_segnale, carica, p_con, misure), prova_001.esame, prova_018.conto, vault."""
from __future__ import annotations

import csv
import hashlib
import json
import subprocess
import traceback
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import vault
from stock.ricerca.dati_comuni import DATI
from stock.ricerca.prova_001 import esame as es
from stock.ricerca.prova_018 import conto
from stock.ricerca.prova_036 import prova as p36
from stock.ricerca.prova_050 import scarica as sc

QUI = Path(__file__).parent
RIS = QUI / "risultati"
CSV = QUI / "varianti.csv"
RIC = QUI.parent
FINE = pd.Timestamp("2024-12-31")
LATO, SEC = 0.00015, 0.0000206          # 1,5 punti base per lato (prova 30) + tassa SEC sulle vendite
COSTO_RUOTA = 0.001                     # 0,10% al mese per la ruota delle opzioni (parte A)
FINESTRA, LIMITE_FFILL = 252, 5
N_PROVE = 44
SEME = 0
SCALA_A = "giorni di borsa (252); indice tenuto sempre; costo 0,10% nell'ultimo giorno di borsa di ogni mese"
SCALA_B = "giorni di borsa (252); segnale a chiusura t, ordine a chiusura t+1, peso dal rendimento t+2"
CAMPI = ["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "commit", "seme", "giorni", "inizio", "sharpe",
         "annuo_composto", "discesa_max", "t_robusto", "probabilita", "anni_non_positivi", "beta", "sharpe_senza_costi", "costo_bp_giorno", "esito", "note"]
VARIANTI = [
    {"nome": "A1_PUT", "parte": "A", "indice": "PUT", "inizio": "2007-01-01"},
    {"nome": "A2_BXM", "parte": "A", "indice": "BXM", "inizio": "2002-01-01"},
    {"nome": "A3_WPUT", "parte": "A", "indice": "WPUT", "inizio": "2006-01-01"},
    {"nome": "A4_CNDR", "parte": "A", "indice": "CNDR", "inizio": "2006-01-01"},
    {"nome": "A5_BFLY", "parte": "A", "indice": "BFLY", "inizio": "2006-01-01"},
    {"nome": "A6_CLL", "parte": "A", "indice": "CLL", "inizio": "2008-01-01"},
    {"nome": "B1_VVIX_z_sopra_1_fuori", "parte": "B", "segnale": "VVIX", "regola": "fuori se z > 1"},
    {"nome": "B2_SKEW_z_sopra_1_fuori", "parte": "B", "segnale": "SKEW", "regola": "fuori se z > 1"},
    {"nome": "B3_VIX9D_sopra_VIX_fuori", "parte": "B", "segnale": "VIX9D/VIX", "regola": "fuori se VIX9D > VIX"},
    {"nome": "B4_COR3M_z_sopra_0_dentro", "parte": "B", "segnale": "COR3M", "regola": "dentro solo se z > 0"},
    {"nome": "B5_putcall_azioni_10g_z_sopra_0_dentro", "parte": "B", "segnale": "put/call azioni media 10 giorni", "regola": "dentro solo se z > 0"},
]


# ------------------------------------------------------------------ dati
def su_calendario(s: pd.Series, cal: pd.DatetimeIndex, limite=LIMITE_FFILL) -> pd.Series:
    """Serie sulle date dello SPY: ultimo valore noto fino a 5 giorni; nessun valore prima del primo dato né dopo l'ultimo."""
    s = s.astype(float).dropna()
    o = s.reindex(cal.union(s.index)).ffill(limit=limite).reindex(cal)
    o[(o.index < s.index[0]) | (o.index > s.index[-1])] = np.nan
    return o


def carica() -> dict:
    spy = vault.taglia(pd.read_csv(DATI / "SPY.csv", index_col=0, parse_dates=True))
    vault.controlla_serie(spy)
    cal = spy.index
    d = {"cal": cal, "spy": spy["Adj Close"].astype(float)}
    for n in sc.INDICI:
        s = sc.indice(n)["Close"]
        if n == "VVIX":
            s = s[s.index >= "2007-01-01"]         # il 2006 è sparso e strano: si scarta il primo anno (regole)
        d[n] = su_calendario(s, cal)
        d["A_" + n] = su_calendario(s, cal, limite=None)     # parte A: nei buchi il livello resta fermo e il rendimento arriva al ritorno del dato
        vault.controlla_serie(d[n])
    d["VIX"] = su_calendario(pd.read_csv(DATI / "p34_yahoo_VIX.csv", index_col=0, parse_dates=True)["Close"], cal)
    pc = sc.putcall()["P/C Ratio"].astype(float)
    d["PC"] = su_calendario(pc, cal)
    return d


def z252(x: pd.Series) -> pd.Series:
    """z sulle ultime 252 sedute che finiscono in t (media e deviazione n-1): solo dati fino a t."""
    r = x.rolling(FINESTRA)
    return (x - r.mean()) / r.std(ddof=1)


def segnale(d: dict, v: dict) -> pd.Series:
    """Peso a chiusura di t: 1 = SPY, 0 = fuori, NaN = segnale non calcolabile."""
    n = v["segnale"]
    if n == "VVIX":
        z = z252(d["VVIX"]); return (~(z > 1)).astype(float).where(z.notna())
    if n == "SKEW":
        z = z252(d["SKEW"]); return (~(z > 1)).astype(float).where(z.notna())
    if n == "VIX9D/VIX":
        ok = d["VIX9D"].notna() & d["VIX"].notna()
        return (~(d["VIX9D"] > d["VIX"])).astype(float).where(ok)
    if n == "COR3M":
        z = z252(d["COR3M"]); return (z > 0).astype(float).where(z.notna())
    m10 = d["PC"].rolling(10).mean()
    z = z252(m10); return (z > 0).astype(float).where(z.notna())


# ------------------------------------------------------------------ simulazione
def simula_b(pos: pd.Series, ret: pd.Series, costi: bool = True) -> pd.Series:
    lordo = pos * ret
    if not costi:
        return lordo
    dv = (pos.shift(-1) - pos).fillna(0.0)
    return lordo - (LATO * dv.abs() + SEC * (-dv).clip(lower=0.0))


def fine_mese(cal: pd.DatetimeIndex) -> pd.DatetimeIndex:
    s = pd.Series(cal, index=cal)
    return pd.DatetimeIndex(s.groupby([cal.year, cal.month]).max().values)


def commit() -> str:
    c = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=QUI).stdout.strip()
    return f"{c} (codice della prova non ancora committato)"


def registra(riga: dict) -> None:
    nuovo = not CSV.exists()
    with CSV.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CAMPI)
        if nuovo:
            w.writeheader()
        w.writerow({k: riga.get(k, "") for k in CAMPI})


def impronta(v: dict) -> str:
    return hashlib.sha1(json.dumps(v, sort_keys=True).encode()).hexdigest()[:10]


def dd_anno(x: pd.Series, anno: int) -> float:
    y = x[x.index.year == anno]
    if not len(y):
        return float("nan")
    eq = np.cumprod(1 + y.to_numpy(float))
    return float((eq / np.maximum.accumulate(np.r_[1.0, eq])[1:] - 1).min())


def sulla_finestra(x: pd.Series, spyr: pd.Series, inizio: str) -> dict:
    """Stessa variante ristretta a partire da una data (conto accanto, non ufficiale)."""
    x2, s2 = x[x.index >= inizio], spyr[spyr.index >= inizio]
    if len(x2) < 500:
        return {}
    e = es.esame(x2, s2)
    return {"giorni": len(x2), "sharpe": e["misure"]["sharpe"], "t_robusto": e["in_vigore"]["t_robusto"], "p_batte_spy": e["confronto_spy"]["probabilita_di_battere_lo_spy"],
            "anni_non_positivi": e["esame"]["anni_non_positivi"], "sharpe_spy": e["confronto_spy"]["misure"]["sharpe"]}


def mensile(x: pd.Series, spyr: pd.Series) -> dict:
    mx = (1 + x).groupby([x.index.year, x.index.month]).prod() - 1
    ms = (1 + spyr).groupby([spyr.index.year, spyr.index.month]).prod() - 1
    df = (mx - ms).dropna().to_numpy(float)
    n = len(df)
    t = float(df.mean() / (df.std(ddof=1) / np.sqrt(n)))
    tr = float(df.mean() / np.sqrt(es.varianza_lunga(df, 6) / n))
    return {"mesi": n, "media_differenza": float(df.mean()), "t_semplice": t, "t_robusto_6": tr}


def misure_v(x, lordo, pos, spyr, mesi_costo=None) -> dict:
    m = p36.misure(x, lordo, pos, spyr)
    anni = (x.index[-1] - x.index[0]).days / 365.25
    m["cambi_anno"] = float((pos.diff().abs() > 0).sum() / anni) if pos.nunique() > 1 else 0.0
    m["dd_2008"], m["dd_2020"] = dd_anno(x, 2008), dd_anno(x, 2020)
    m["dd_2008_spy"], m["dd_2020_spy"] = dd_anno(spyr, 2008), dd_anno(spyr, 2020)
    m["mesi_tenuti"] = mesi_costo
    m["fine"] = str(x.index[-1].date())
    return m


# ------------------------------------------------------------------ esecuzione
def esegui(riesegui: bool = False) -> dict:
    RIS.mkdir(exist_ok=True)
    cm, ora = commit(), (lambda: datetime.now(timezone.utc).isoformat(timespec="seconds"))
    if CSV.exists():
        if not riesegui:
            raise SystemExit("varianti.csv esiste gia': registro in sola aggiunta")
        registra({"ora_utc": ora(), "prova": 50, "variante": "TUTTE_LE_11_RIGHE_PRECEDENTI", "commit": cm, "seme": SEME, "esito": "ANNULLATE",
                  "note": "errore mio: A1_PUT partiva dal 2006 ma il file PUT ha dati radi prima del 3/1/2007 e il livello restava fermo (rendimenti zero nel 2006); "
                          "corretto partenza 2007-01-01 (VERIFICA.md); ricalcolo di tutte le 11 (la dispersione V per lo sconto include lo Sharpe di A1). Righe annullate non cancellate."})
    d = carica()
    cal, ret = d["cal"], d["spy"].pct_change(fill_method=None)
    fm = fine_mese(cal)
    serie, miss, falliti, voti_b3 = {}, {}, [], {}
    d36 = p36.carica()
    v1 = p36.peso_segnale(p36.voti(d36), "continuo")
    v2 = p36.peso_segnale(p36.voti(d36), "maggioranza")

    for v in VARIANTI:
        base = {"ora_utc": ora(), "prova": 50, "variante": v["nome"], "parametri": json.dumps(v), "impronta_parametri": impronta(v), "commit": cm,
                "seme": SEME, "scala_di_tempo": SCALA_A if v["parte"] == "A" else SCALA_B}
        try:
            if v["parte"] == "A":
                lev = d["A_" + v["indice"]]
                lev = lev[lev.index >= v["inizio"]]
                r = lev.pct_change(fill_method=None).dropna()
                if r.isna().any() or (r.index.max() > FINE):
                    raise RuntimeError("rendimenti non validi")
                mesi = r.index.intersection(fm)
                costo = pd.Series(0.0, index=r.index)
                costo[mesi] = COSTO_RUOTA
                lordo, x = r, r - costo
                spyr = ret.reindex(r.index)
                pos = pd.Series(1.0, index=r.index)
                extra = {"mensile": mensile(x, spyr)}
                nmesi = len(mesi)
            else:
                sig = segnale(d, v)
                pos = sig.shift(2)
                ok = pos.notna()
                a, b = ok[ok].index[0], ok[ok].index[-1]
                if pos[a:b].isna().any():
                    # buco di dati oltre 5 giorni (SKEW, settembre 2000): si riparte da zero, si valuta l'ultimo tratto continuo (VERIFICA.md, aggiunta)
                    a = pos[a:b][pos[a:b].isna()].index[-1]
                    a = pos[a:b].dropna().index[0]
                x_all, l_all = simula_b(pos, ret), simula_b(pos, ret, costi=False)
                x, lordo, pos = x_all[a:b], l_all[a:b], pos[a:b]
                spyr = ret[a:b]
                extra = {"accanto_2008": sulla_finestra(x, spyr, "2008-01-02") if a < pd.Timestamp("2008-01-02") else {}}
                nmesi = None
                if v["segnale"] == "VIX9D/VIX":
                    for nome, w in (("V1", v1), ("V2", v2)):
                        c = pd.concat([sig, w], axis=1).dropna()
                        voti_b3[nome] = {"correlazione": float(c.corr().iloc[0, 1]), "giorni": int(len(c))}
            if x.isna().any() or spyr.isna().any():
                raise RuntimeError("serie con NaN")
            vault.controlla_serie(x)
            m = misure_v(x, lordo, pos, spyr, nmesi)
            serie[v["nome"]] = x
            miss[v["nome"]] = {"v": v, "base": base, **m, **extra}
        except Exception as ex:
            falliti.append(v["nome"])
            registra({**base, "esito": "FALLITA", "note": (str(ex) + " | " + traceback.format_exc(limit=2).replace("\n", " | "))[:300]})

    # sconto: N = 44 (11 + 33 delle prove 34, 36, 40, 41, 42); V = dispersione dei 44 Sharpe netti
    prec = []
    for p in ("034", "036", "040", "041", "042"):
        j = json.loads((RIC / f"prova_{p}" / "risultati" / "risultati.json").read_text(encoding="utf-8"))
        prec += [m["sharpe"] for m in j["varianti"].values()]
    sh_mie = [m["sharpe"] for m in miss.values()]
    sh_uff = prec + sh_mie
    # correlazioni con le serie nette delle prove 36 e 40
    altre = pd.concat([pd.read_csv(RIC / f"prova_{p}" / "risultati" / "serie_nette.csv.gz", index_col=0, parse_dates=True) for p in ("036", "040")], axis=1)
    for nome, m in miss.items():
        m["p_sconto"] = p36.p_con(m, sh_uff, N_PROVE)
        m["p_sconto_V_mie"] = p36.p_con(m, sh_mie, N_PROVE) if len(sh_mie) > 1 else float("nan")
        m["p_sconto_N100"] = p36.p_con(m, sh_uff, 100)
        cond = {"sconto N=44 >=0,80": m["p_sconto"] >= es.SOGLIA_PROBABILITA,
                "batte SPY >=0,80 e Sharpe piu' alto": m["p_batte_spy"] >= es.SOGLIA_PROBABILITA and m["sharpe_piu_alto"],
                "ogni anno positivo": not m["anni_non_positivi_media"], "t robusto >=3": m["t_robusto"] >= es.SOGLIA_T,
                "netto positivo": m["annuo_composto"] > 0}
        m["condizioni"] = {k: bool(c) for k, c in cond.items()}
        m["candidata"] = all(cond.values())
        x = serie[nome]
        m["corr_altre"] = {c: float(pd.concat([x, altre[c]], axis=1).dropna().corr().iloc[0, 1]) for c in altre.columns}
        registra({**m["base"], **{k: m[k] for k in ("giorni", "inizio", "sharpe", "annuo_composto", "discesa_max", "t_robusto", "beta", "sharpe_senza_costi", "costo_bp_giorno")},
                  "probabilita": m["p_sconto"], "anni_non_positivi": ",".join(map(str, m["anni_non_positivi_media"])), "esito": "calcolata",
                  "note": ("promettente" if m["candidata"] else "non promettente: " + ", ".join(k for k, c in m["condizioni"].items() if not c))
                          + (f" | mesi con costo {m['mesi_tenuti']}" if m["mesi_tenuti"] else "")})
        del m["base"]

    # PUTW contro PUT
    putw = sc.putw()["Close"].astype(float)
    putw.index = pd.DatetimeIndex(putw.index)
    rp = putw.reindex(cal).ffill(limit=LIMITE_FFILL).pct_change(fill_method=None)
    rput = d["A_PUT"].pct_change(fill_method=None)
    c = pd.concat([rp, rput], axis=1, keys=["PUTW", "PUT"]).dropna()
    c = c[c.index >= "2016-02-25"]
    comp = lambda s: float((1 + s).prod() ** (252 / len(s)) - 1)
    putw_vs_put = {"giorni": len(c), "annuo_PUTW": comp(c["PUTW"]), "annuo_PUT": comp(c["PUT"]), "differenza_annua": comp(c["PUTW"]) - comp(c["PUT"]),
                   "correlazione": float(c.corr().iloc[0, 1]), "errore_di_replica_annuo": float((c["PUTW"] - c["PUT"]).std(ddof=1) * np.sqrt(252)),
                   "sharpe_PUTW": es.sharpe(c["PUTW"]), "sharpe_PUT": es.sharpe(c["PUT"])}

    tab = pd.DataFrame(serie)
    vault.controlla_serie(tab)
    tab.to_csv(RIS / "serie_nette.csv.gz")
    first = next(iter(miss.values()))
    out = {"falliti": falliti, "n_prove_sconto": N_PROVE, "n_sharpe_precedenti": len(prec), "sharpe_dispersione_ufficiale": float(np.std(sh_uff, ddof=1)),
           "soglia_sharpe_ufficiale": float(conto.soglia_sharpe(sh_uff, N_PROVE)), "putw_vs_put": putw_vs_put, "b3_voti_con_36": voti_b3,
           "varianti": miss}
    (RIS / "risultati.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=float), encoding="utf-8")
    return out


def scrivi(o: dict) -> None:
    L = ["# Prova 50: risultati automatici (non è un giudizio di credibilità)\n",
         f"Registro: `varianti.csv`; letture: `VERIFICA.md`. Fallite: {len(o['falliti'])}. Sconto N = {o['n_prove_sconto']} ({o['n_sharpe_precedenti']} Sharpe precedenti + 11): "
         f"dispersione {o['sharpe_dispersione_ufficiale']:.3f}, Sharpe di confronto {o['soglia_sharpe_ufficiale']:.2f}.\n",
         "| variante | inizio | giorni | Sharpe | Sharpe SPY | annuo comp. | annuo SPY | discesa max | dd SPY | t robusto | giorni eff. | p sconto N=44 | p batte SPY | anni non pos. (media / composto) | beta | cambi/anno | costo bp/giorno | promettente |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for n, m in o["varianti"].items():
        L.append(f"| {n} | {m['inizio']} | {m['giorni']} | {m['sharpe']:.2f} | {m['sharpe_spy']:.2f} | {m['annuo_composto']*100:.1f}% | {m['annuo_composto_spy']*100:.1f}% | {m['discesa_max']*100:.1f}% | {m['dd_spy']*100:.1f}% | "
                 f"{m['t_robusto']:.2f} | {m['giorni_efficaci']} | {m['p_sconto']:.2f} | {m['p_batte_spy']:.2f} | {','.join(map(str, m['anni_non_positivi_media'])) or '-'} / {','.join(map(str, m['anni_non_positivi_composto'])) or '-'} | "
                 f"{m['beta']:.2f} | {m['cambi_anno']:.1f} | {m['costo_bp_giorno']:.2f} | {'SI' if m['candidata'] else 'no'} |")
    L += ["", "## Conti accanto (non ufficiali)", "| variante | p N=44 (V 44) | p N=44 (V degli 11) | p N=100 | p senza sconto | dd 2008 (SPY) | dd 2020 (SPY) | corr V1-36 | corr X1..X4-40 | mesi con costo | differenza mensile con lo SPY: media, t, t robusto |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    f = lambda v: "-" if v != v else f"{v*100:.1f}%"
    for n, m in o["varianti"].items():
        ca = m["corr_altre"]
        mm = m.get("mensile")
        L.append(f"| {n} | {m['p_sconto']:.2f} | {m['p_sconto_V_mie']:.2f} | {m['p_sconto_N100']:.2f} | {m['p_in_vigore_senza_sconto']:.2f} | {f(m['dd_2008'])} ({f(m['dd_2008_spy'])}) | {f(m['dd_2020'])} ({f(m['dd_2020_spy'])}) | "
                 f"{ca['V1_media_dei_voti']:.2f} | {', '.join(f'{ca[k]:.2f}' for k in ca if k.startswith('X'))} | {m['mesi_tenuti'] or '-'} | "
                 + (f"{mm['media_differenza']*100:.2f}%/mese, {mm['t_semplice']:.2f}, {mm['t_robusto_6']:.2f} ({mm['mesi']} mesi)" if mm else "-") + " |")
    L += ["", "## Che cosa manca a ognuna"]
    for n, m in o["varianti"].items():
        L.append(f"* {n}: " + ("tutte le condizioni passate" if m["candidata"] else "manca " + "; ".join(k for k, c in m["condizioni"].items() if not c)) + f" (esame.py: {'; '.join(m['motivi_esame']) or 'nessuno'})")
    L += ["", "## Parte B vista dal 2008-01-02 (accanto, stessa variante)"]
    for n, m in o["varianti"].items():
        a = m.get("accanto_2008")
        if a:
            L.append(f"* {n}: {a['giorni']} giorni, Sharpe {a['sharpe']:.2f} (SPY {a['sharpe_spy']:.2f}), t robusto {a['t_robusto']:.2f}, p batte SPY {a['p_batte_spy']:.2f}, anni non pos. {a['anni_non_positivi']}")
    L += ["", "## Anni (composto netto)"]
    for n, m in o["varianti"].items():
        L.append(f"* {n}: " + ", ".join(f"{a} {r*100:.1f}%" for a, r in m["anno_composto"].items()))
    L += ["", f"PUTW contro PUT (dal 25/2/2016): {json.dumps(o['putw_vs_put'], default=float)}", f"B3 contro i voti della 36: {json.dumps(o['b3_voti_con_36'])}"]
    (QUI / "RISULTATI_AUTO.md").write_text("\n".join(L) + "\n", encoding="utf-8")


if __name__ == "__main__":
    import sys
    o = esegui(riesegui="--riesegui" in sys.argv)
    scrivi(o)
    for n, m in o["varianti"].items():
        print(f"{n}: dal {m['inizio']} Sharpe {m['sharpe']:.2f} (SPY {m['sharpe_spy']:.2f}), annuo {m['annuo_composto']*100:.1f}%, dd {m['discesa_max']*100:.1f}%, t {m['t_robusto']:.2f}, p {m['p_sconto']:.2f}, batte SPY {m['p_batte_spy']:.2f}, anni neg {m['anni_non_positivi_media']}, promettente {m['candidata']}")
    print("fallite:", o["falliti"])
