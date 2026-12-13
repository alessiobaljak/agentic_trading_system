"""Prova 40: premio della varianza (V1 della 36) con obbligazioni e oro nel resto (regole: REGOLE.md, letture: VERIFICA.md).
Lancio: python3 -m stock.ricerca.prova_040.prova   (scrive varianti.csv in sola aggiunta, risultati/ e RISULTATI_AUTO.md; a schermo meno di 20 righe)."""
from __future__ import annotations

import json
import traceback
from datetime import datetime, timezone

import numpy as np
import pandas as pd

from stock.ricerca import vault
from stock.ricerca.dati_comuni import DATI
from stock.ricerca.prova_001 import esame as es
from stock.ricerca.prova_036 import prova as p36
from stock.ricerca.prova_040.scarica import FILE as FILE_IRX

QUI = p36.Path(__file__).parent
RIS = QUI / "risultati"
CSV = QUI / "varianti.csv"
P34 = QUI.parent / "prova_034" / "risultati" / "risultati.json"
P36 = QUI.parent / "prova_036" / "risultati" / "risultati.json"
INIZIO, FINE, LATO, SEC, SEME = p36.INIZIO, p36.FINE, p36.LATO, p36.SEC, 0
N_UFFICIALE = 32
SCALA = p36.SCALA + "; il resto 1-w in X, stesso giorno"
VARIANTI = [{"nome": "X1_IEF", "fondi": ["IEF"]}, {"nome": "X2_TLT", "fondi": ["TLT"]}, {"nome": "X3_GLD", "fondi": ["GLD"]},
            {"nome": "X4_meta_IEF_meta_GLD", "fondi": ["IEF", "GLD"]}]
p36.CSV = CSV          # il registro di p36.registra() e' quello di questa prova
p36.CAMPI = p36.CAMPI  # stessi campi


def fondo(s: str, indice: pd.DatetimeIndex) -> pd.Series:
    d = vault.taglia(pd.read_csv(DATI / f"p28_yahoo_{s}.csv", index_col=0, parse_dates=True))
    vault.controlla_serie(d)
    r = d["AdjClose"].astype(float).pct_change().reindex(indice)
    return r


def irx_giornaliero(indice: pd.DatetimeIndex) -> pd.Series:
    d = vault.taglia(pd.read_csv(FILE_IRX, index_col=0, parse_dates=True))["Close"].astype(float)
    vault.controlla_serie(d)
    return (d.reindex(d.index.union(indice)).ffill().shift(1).reindex(indice) / 100 / 252)


def simula_x(pos: pd.Series, rs: pd.Series, rx: pd.Series, costi: bool = True, cassa: bool = False) -> pd.Series:
    lordo = pos * rs + (1 - pos) * rx
    if not costi:
        return lordo
    dv = (pos.shift(-1) - pos).fillna(0.0)
    if cassa:   # la cassa non costa: solo il lato SPY, come la 36
        return lordo - (LATO * dv.abs() + SEC * (-dv).clip(lower=0.0))
    return lordo - (2 * LATO * dv.abs() + SEC * dv.abs())    # lato SPY + lato X; SEC sul venduto (SPY se dv<0, X se dv>0)


def esegui() -> dict:
    RIS.mkdir(exist_ok=True)
    if CSV.exists():   # rilancio dopo la correzione dei costi della sola cassa (accanto): le varianti sono identiche e non si registrano due volte
        p36.registra = lambda riga: None
    cm, ora = p36.commit(), (lambda: datetime.now(timezone.utc).isoformat(timespec="seconds"))
    d = p36.carica()
    ret = d["spy"].pct_change()
    fin = (d["spy"].index >= INIZIO) & (d["spy"].index <= FINE)
    spyr = ret[fin]
    sig = p36.peso_segnale(p36.voti(d), "continuo")
    pos = p36.posizione(sig)
    if pos[fin].isna().any():
        raise RuntimeError("peso senza dato nel periodo")
    # la V1 della 36 ricalcolata: deve tornare
    x36 = p36.simula(pos, ret)[fin]
    m36 = p36.misure(x36, p36.simula(pos, ret, costi=False)[fin], pos[fin], spyr)
    rif = json.loads(P36.read_text(encoding="utf-8"))["varianti"]["V1_media_dei_voti"]
    if abs(m36["sharpe"] - rif["sharpe"]) > 1e-9:
        raise RuntimeError(f"la V1 della 36 non torna: {m36['sharpe']} contro {rif['sharpe']}")
    serie, miss, falliti, rxs = {}, {}, [], {}
    for v in VARIANTI:
        base = {"ora_utc": ora(), "prova": 40, "variante": v["nome"], "parametri": json.dumps(v), "commit": cm, "seme": SEME, "scala_di_tempo": SCALA}
        try:
            rx = pd.concat([fondo(s, d["spy"].index) for s in v["fondi"]], axis=1).mean(axis=1, skipna=False) if len(v["fondi"]) > 1 else fondo(v["fondi"][0], d["spy"].index)
            if rx[fin].isna().any():
                raise RuntimeError("fondo senza dato su un giorno dello SPY: " + str(rx[fin][rx[fin].isna()].index[:3].tolist()))
            x = simula_x(pos, ret, rx)[fin]
            lordo = simula_x(pos, ret, rx, costi=False)[fin]
            m = p36.misure(x, lordo, pos[fin], spyr)
            m["corr_V1_36"] = float(np.corrcoef(x, x36)[0, 1])
            c = (rx[fin] > 0) & (spyr < 0)
            m["giorni_X_su_SPY_giu"] = int(c.sum())
            m["contributo_pp_X_su_SPY_giu"] = float(((1 - pos[fin]) * rx[fin])[c].sum() * 100)
            m["anni_2008_2018_2022"] = {a: m["anno_composto"][a] for a in (2008, 2018, 2022)}
            serie[v["nome"]] = x
            rxs[v["nome"]] = rx[fin]
            miss[v["nome"]] = {"v": v, **m}
        except Exception as ex:
            falliti.append(v["nome"])
            p36.registra({**base, "esito": "FALLITA", "note": (str(ex) + " | " + traceback.format_exc(limit=2).replace("\n", " | "))[:300]})
    sh34 = [m["sharpe"] for m in json.loads(P34.read_text(encoding="utf-8"))["varianti"].values()]
    sh36 = [m["sharpe"] for m in json.loads(P36.read_text(encoding="utf-8"))["varianti"].values()]
    sh4 = [m["sharpe"] for m in miss.values()]
    sh_uff = sh34 + sh36 + sh4
    for nome, m in miss.items():
        m["p_sconto"] = p36.p_con(m, sh_uff, N_UFFICIALE)
        m["p_sconto_V_quattro"] = p36.p_con(m, sh4, N_UFFICIALE) if len(sh4) > 1 else float("nan")
        m["p_sconto_N20"] = p36.p_con(m, sh_uff, 20)
        cond = {f"sconto N={N_UFFICIALE} >=0,80": m["p_sconto"] >= es.SOGLIA_PROBABILITA,
                "batte SPY >=0,80 e Sharpe piu' alto": m["p_batte_spy"] >= es.SOGLIA_PROBABILITA and m["sharpe_piu_alto"],
                "ogni anno positivo": not m["anni_non_positivi_media"], "t robusto >=3": m["t_robusto"] >= es.SOGLIA_T,
                "discesa minore dello SPY": abs(m["discesa_max"]) < abs(m["dd_spy"]), "netto positivo": m["annuo_composto"] > 0}
        m["condizioni"] = {k: bool(c) for k, c in cond.items()}
        m["candidata"] = all(cond.values())
        p36.registra({"ora_utc": ora(), "prova": 40, "variante": nome, "parametri": json.dumps(m["v"]), "commit": cm, "seme": SEME, "scala_di_tempo": SCALA,
                      **{k: m[k] for k in ("giorni", "inizio", "sharpe", "annuo_composto", "discesa_max", "t_robusto", "beta", "sharpe_senza_costi", "costo_bp_giorno")},
                      "probabilita": m["p_sconto"], "anni_non_positivi": ",".join(map(str, m["anni_non_positivi_media"])), "esito": "calcolata",
                      "note": "promettente" if m["candidata"] else "non promettente: " + ", ".join(k for k, c in m["condizioni"].items() if not c)})
    tab = pd.DataFrame(serie)
    vault.controlla_serie(tab)
    tab.to_csv(RIS / "serie_nette.csv.gz")
    # conti accanto (non varianti, non registrati come varianti)
    accanto = {}
    irx = irx_giornaliero(d["spy"].index)
    if irx[fin].isna().any():
        raise RuntimeError("^IRX con buchi")
    xi = simula_x(pos, ret, irx, cassa=True)[fin]
    mi = p36.misure(xi, simula_x(pos, ret, irx, costi=False, cassa=True)[fin], pos[fin], spyr)
    mi["rendimento_cassa_medio_annuo"] = float(irx[fin].mean() * 252)
    mi["cassa_media_peso"] = float((1 - pos[fin]).mean())
    accanto["V1_36_cassa_IRX"] = mi
    accanto["V1_36_cassa_zero"] = m36
    for s in ("IEF", "TLT", "GLD"):
        r = fondo(s, d["spy"].index)[fin]
        accanto[f"{s}_da_solo"] = p36.misure(r, r, pd.Series(1.0, index=r.index), spyr)
    out = {"falliti": falliti, "sharpe_dispersione_ufficiale": float(np.std(sh_uff, ddof=1)), "n_numeri_in_V": len(sh_uff),
           "soglia_sharpe_ufficiale": float(p36.conto.soglia_sharpe(sh_uff, N_UFFICIALE)),
           "spy": {k: m36[k] for k in ("sharpe_spy", "dd_spy", "annuo_composto_spy")}, "varianti": miss, "accanto": accanto}
    (RIS / "risultati.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=float), encoding="utf-8")
    return out


def scrivi(o: dict) -> None:
    s = o["spy"]
    L = ["# Prova 40: risultati automatici (2008-01-02 – 2024-12-31; non è un giudizio di credibilità)\n",
         f"Registro: `varianti.csv`; letture: `VERIFICA.md`. Fallite: {len(o['falliti'])}.\n",
         f"SPY comprato e tenuto: Sharpe {s['sharpe_spy']:.2f}, annuo composto {s['annuo_composto_spy']*100:.1f}%, discesa massima {s['dd_spy']*100:.1f}%. "
         f"Sconto N={N_UFFICIALE}, V = {o['n_numeri_in_V']} Sharpe (18 della 34, 2 della 36, 4 di questa): dispersione {o['sharpe_dispersione_ufficiale']:.3f}, Sharpe di confronto {o['soglia_sharpe_ufficiale']:.2f}.\n",
         "| variante | Sharpe | annuo comp. | discesa max | t robusto | giorni eff. | p sconto N=32 | p batte SPY | anni non pos. (media / composto) | beta | corr con V1 36 | Sharpe senza costi | costo bp/giorno | cambi/anno | promettente |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for n, m in o["varianti"].items():
        L.append(f"| {n} | {m['sharpe']:.2f} | {m['annuo_composto']*100:.1f}% | {m['discesa_max']*100:.1f}% | {m['t_robusto']:.2f} | {m['giorni_efficaci']} | {m['p_sconto']:.2f} | {m['p_batte_spy']:.2f} | "
                 f"{','.join(map(str, m['anni_non_positivi_media'])) or '-'} / {','.join(map(str, m['anni_non_positivi_composto'])) or '-'} | {m['beta']:.2f} | {m['corr_V1_36']:.2f} | "
                 f"{m['sharpe_senza_costi']:.2f} | {m['costo_bp_giorno']:.2f} | {m['cambi_anno']:.1f} | {'SI' if m['candidata'] else 'no'} |")
    L += ["", "## Conti accanto (non ufficiali)", "| variante | p N=32 (V dei 4) | p N=20 | p senza sconto | 2008 | 2018 | 2022 | giorni X su e SPY giù | contributo di X in quei giorni (pp) |", "|---|---|---|---|---|---|---|---|---|"]
    for n, m in o["varianti"].items():
        a = m["anni_2008_2018_2022"]
        L.append(f"| {n} | {m['p_sconto_V_quattro']:.2f} | {m['p_sconto_N20']:.2f} | {m['p_in_vigore_senza_sconto']:.2f} | {a[2008]*100:.1f}% | {a[2018]*100:.1f}% | {a[2022]*100:.1f}% | {m['giorni_X_su_SPY_giu']} | {m['contributo_pp_X_su_SPY_giu']:.1f} |")
    L += ["", "* " + "\n* ".join(f"{n}: " + ("tutte le condizioni passate" if m["candidata"] else "manca " + "; ".join(k for k, c in m["condizioni"].items() if not c)) +
                                f" (motivi di esame.py: {'; '.join(m['motivi_esame']) or 'nessuno'})" for n, m in o["varianti"].items()), "",
          "## La 36 sola, la 36 con la cassa a ^IRX, i fondi da soli", "| serie | Sharpe | annuo comp. | discesa max | t robusto | anni non pos. (media) | 2008 | 2018 | 2022 |", "|---|---|---|---|---|---|---|---|---|"]
    for n, m in o["accanto"].items():
        a = m["anno_composto"]
        L.append(f"| {n} | {m['sharpe']:.2f} | {m['annuo_composto']*100:.1f}% | {m['discesa_max']*100:.1f}% | {m['t_robusto']:.2f} | {','.join(map(str, m['anni_non_positivi_media'])) or '-'} | {a[2008]*100:.1f}% | {a[2018]*100:.1f}% | {a[2022]*100:.1f}% |")
    mi = o["accanto"]["V1_36_cassa_IRX"]
    L += ["", f"Cassa a ^IRX: tasso medio {mi['rendimento_cassa_medio_annuo']*100:.2f}% l'anno, peso medio della cassa {mi['cassa_media_peso']*100:.0f}%.", "", "## Anni (composto netto) per variante"]
    for n, m in o["varianti"].items():
        L.append(f"* {n}: " + ", ".join(f"{a} {r*100:.1f}%" for a, r in m["anno_composto"].items()))
    (QUI / "RISULTATI_AUTO.md").write_text("\n".join(L) + "\n", encoding="utf-8")


if __name__ == "__main__":
    o = esegui()
    scrivi(o)
    for n, m in o["varianti"].items():
        print(f"{n}: Sharpe {m['sharpe']:.2f}, annuo {m['annuo_composto']*100:.1f}%, dd {m['discesa_max']*100:.1f}%, t {m['t_robusto']:.2f}, p {m['p_sconto']:.2f}, batte SPY {m['p_batte_spy']:.2f}, anni neg {m['anni_non_positivi_media']}, promettente {m['candidata']}")
    for n, m in o["accanto"].items():
        print(f"  accanto {n}: Sharpe {m['sharpe']:.2f}, dd {m['discesa_max']*100:.1f}%")
    print("SPY Sharpe", round(o["spy"]["sharpe_spy"], 2))
