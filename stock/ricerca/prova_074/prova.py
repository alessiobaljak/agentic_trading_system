"""Prova 74: valore contro crescita (durata dei flussi) secondo la direzione dei tassi reali (regole: REGOLE.md; letture: VERIFICA.md).

    python3 -m stock.ricerca.prova_074.prova            # 6 varianti, registrate in varianti.csv e risultati/varianti.csv (solo aggiunta)
    python3 -m stock.ricerca.prova_074.prova --prova    # come sopra senza registrare
Nessun caso casuale: nessun seme. Dati fino al 30/12/2024 (periodo chiuso: niente dal 1/1/2025). Rendimenti sui prezzi aggiustati.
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
DATI = QUI.parent / "dati"
DP = DATI / "p74"
RIS = QUI / "risultati"
REGISTRO = QUI / "varianti.csv"
REGISTRO2 = RIS / "varianti.csv"
COMMIT_REGOLE = "36342fc"
CAPITALE = 100_000.0
INIZIO_ESAME = "2016-01-04"
LUNGO = 0.70
BETA_MIN, BETA_MAX, FINESTRA_BETA, SOGLIA_BETA = 0.5, 1.5, 252, 0.05
SOGLIA = 0.10
COMMISSIONE, SCARTO_BASE, SCARTO_ALTO = 0.0005, 0.0002, 0.0005
PRESTITO = 0.003
SEC = 20.60 / 1_000_000
N_SCONTO = 8
N_ALTRI = {"N=6": 6, "N=75": 75}
SCALA = "giorni di borsa; segnale all'ultimo giorno di borsa del mese, ordine all'apertura del giorno dopo; beta su 252 giorni, ricalcolato il lunedi; conto su 252 giorni"
NOMI = ["IWD", "IWF", "XLE", "XLF", "XLB", "XLI", "XLK", "XLY", "XLV", "XLU"]
GRUPPI = {"coppia": ([0], [1]), "settori": ([2, 3, 4, 5], [6, 7, 8, 9])}   # (durata corta, durata lunga)
# nome -> (gruppo, orizzonti, serie macro, modo)
VARIANTI = {
    "V1": ("coppia", (63,), "DFII10", "segno"),
    "V2": ("coppia", (21, 63, 126), "DFII10", "media"),
    "V3": ("settori", (63,), "DFII10", "segno"),
    "V4": ("coppia", (63,), "DFII10", "solo_salita"),
    "V5": ("coppia", (63,), "DGS10", "segno"),
    "V6": ("coppia", (63,), "DFII10", "sempre"),
}
COLONNE = ["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "commit", "commit_regole", "seme", "giorni", "cambi_di_quota",
           "sharpe_oltre_contanti", "annuo_composto_conto", "annuo_composto_oltre_contanti", "discesa_max", "t_robusto", "giorni_efficaci_tetto", "prob_sconto8",
           "prob_N6", "prob_N75", "prob_senza_sconto", "prob_battere_controllo6", "prob_battere_spy", "anni_non_positivi", "anni_non_positivi_lettura_larga",
           "anno_2018", "anno_2020", "anno_2021", "anno_2022", "correlazione_spy", "sharpe_2008_2015", "sharpe_scarto005", "annuo_composto_scarto005",
           "t_scarto005", "prob_sconto8_scarto005", "esito_questa_prova", "esito_con_spy", "note"]


class Dati:
    def __init__(self, date, op, cl, rate, macro):
        self.date, self.op, self.cl, self.rate, self.macro = pd.DatetimeIndex(date), op, cl, rate, macro
        self.N = len(self.date)
        self.ret = np.vstack([np.full((1, cl.shape[1]), np.nan), cl[1:] / cl[:-1] - 1.0])
        w = self.date.isocalendar()
        sett = (w["year"].astype(int) * 100 + w["week"].astype(int)).to_numpy()
        self.primo_settimana = np.r_[False, sett[1:] != sett[:-1]]
        mese = self.date.year * 12 + self.date.month
        self.fine_mese = np.r_[mese[1:] != mese[:-1], False]      # ultimo giorno di borsa del mese (l'ultimo dato non ha un giorno dopo)
        self.inizio = int(np.flatnonzero(self.fine_mese & (np.arange(self.N) >= FINESTRA_BETA))[0])


def carica():
    px = {s: vault.taglia(pd.read_csv(DP / f"{s}.csv", index_col=0, parse_dates=True)) for s in NOMI}
    date = px["IWD"].index
    for s in NOMI:
        assert px[s].index.equals(date), s
    ac = np.column_stack([px[s]["AdjClose"].to_numpy(float) for s in NOMI])
    fattore = np.column_stack([px[s]["AdjClose"].to_numpy(float) / px[s]["Close"].to_numpy(float) for s in NOMI])
    op = np.column_stack([px[s]["Open"].to_numpy(float) for s in NOMI]) * fattore
    macro = {}
    for s in ("DFII10", "DGS10"):
        f = vault.taglia(pd.read_csv(DP / f"fred_{s}.csv", index_col=0, parse_dates=True)["valore"])
        v = f.reindex(f.index.union(date)).ffill().shift(1)      # valore del giorno di borsa prima
        macro[s] = v.reindex(date).to_numpy(float)
    c = contanti_giornalieri(date).to_numpy(float)
    return Dati(date, op, ac, c, macro)


def spy_ief(date):
    spy = vault.taglia(pd.read_csv(DATI / "SPY.csv", index_col=0, parse_dates=True))["Adj Close"].pct_change().reindex(date)
    ief = vault.taglia(pd.read_csv(DATI / "p28_yahoo_IEF.csv", index_col=0, parse_dates=True))["AdjClose"].pct_change().reindex(date)
    return spy, ief


def stato_isteresi(d: float, prima: int) -> int:
    return 1 if d > SOGLIA else (-1 if d < -SOGLIA else prima)


def quote_mensili(D: Dati, nome: str) -> tuple[dict, dict]:
    """q a ogni fine mese (indice di t) da `inizio` in poi; e il valore d(63) di quel giorno (per cambi.csv)."""
    _, orizz, serie, modo = VARIANTI[nome]
    v = D.macro[serie]
    stati = {L: 0 for L in orizz}
    q, val = {}, {}
    for t in np.flatnonzero(D.fine_mese):
        if t < D.inizio:
            continue
        for L in orizz:
            stati[L] = stato_isteresi(float(v[t] - v[t - L]), stati[L])
        s63 = stati[63]
        q[int(t)] = (float(np.mean(list(stati.values()))) if modo == "media" else (1.0 if modo == "sempre" else (float(max(s63, 0)) if modo == "solo_salita" else float(s63))))
        val[int(t)] = float(v[t])
    return q, val


def beta(D: Dati, lungo: list, corto: list, fine: int) -> float:
    """Pendenza dei rendimenti giornalieri del lato lungo sul lato corto, ultimi 252 giorni fino alla chiusura `fine` (compresa)."""
    a = D.ret[fine - FINESTRA_BETA + 1: fine + 1][:, lungo].mean(axis=1)
    b = D.ret[fine - FINESTRA_BETA + 1: fine + 1][:, corto].mean(axis=1)
    vb = float(np.var(b, ddof=1))
    return float(np.clip(np.cov(a, b, ddof=1)[0, 1] / vb, BETA_MIN, BETA_MAX)) if vb > 0 else 1.0


def lati(gruppo: str, q: float) -> tuple[list, list]:
    """(lato lungo, lato corto) in indici dei fondi: q > 0 lungo durata corta, q < 0 lungo durata lunga."""
    corta, lunga = GRUPPI[gruppo]
    return (corta, lunga) if q > 0 else (lunga, corta)


def simula(D: Dati, quote: dict, gruppo: str, scarto: float = SCARTO_BASE) -> dict:
    N, s = D.N, D.inizio
    sh = np.zeros(D.cl.shape[1]); cash = CAPITALE; E_prev = CAPITALE
    q_cur, beta_usato = 0.0, 1.0
    rend = pd.Series(np.nan, index=D.date); costi = np.zeros(N); cambi = []; lordo = np.zeros(N); lato = np.zeros(N)
    for d in range(s + 1, N):
        lv = float(np.sum(np.maximum(sh, 0) * D.cl[d - 1])); sv = float(np.sum(np.maximum(-sh, 0) * D.cl[d - 1]))
        cash += D.rate[d] * (E_prev - lv) - PRESTITO / 252 * sv
        target = None
        if (d - 1) in quote and quote[d - 1] != q_cur:
            qn = quote[d - 1]; target = np.zeros_like(sh)
            if qn != 0:
                L, S = lati(gruppo, qn)
                beta_usato = beta(D, L, S, d - 1)
                v_lungo = LUNGO * abs(qn) * E_prev
                target[L] = v_lungo / len(L) / D.cl[d - 1][L]
                target[S] = -beta_usato * v_lungo / len(S) / D.cl[d - 1][S]
            cambi.append({"data": D.date[d - 1], "t": d - 1, "q_prima": q_cur, "q_dopo": qn, "beta": beta_usato if qn != 0 else float("nan")})
            q_cur = qn
        elif D.primo_settimana[d] and q_cur != 0:
            L, S = lati(gruppo, q_cur)
            bn = beta(D, L, S, d - 1)
            if abs(bn - beta_usato) > SOGLIA_BETA:        # il beta nuovo vale solo se differisce di piu' di 0,05 (cambia solo il lato corto)
                beta_usato = bn
            # lettura chiusa dopo la prova a secco (VERIFICA.md, punto 15): ogni lunedi il lungo torna al 70% x quota del conto e il corto a beta x lungo
            target = np.zeros_like(sh)
            v_lungo = LUNGO * abs(q_cur) * E_prev
            target[L] = v_lungo / len(L) / D.cl[d - 1][L]
            target[S] = -beta_usato * v_lungo / len(S) / D.cl[d - 1][S]
        if target is not None:
            delta = target - sh
            nozionale = np.abs(delta) * D.op[d]
            venduto = np.sum(np.where(delta < 0, nozionale, 0.0))
            costo = float(nozionale.sum()) * (COMMISSIONE + scarto) + venduto * SEC
            cash -= float(np.sum(delta * D.op[d])) + costo
            costi[d] += costo / E_prev
            sh = target
        E = cash + float(np.sum(sh * D.cl[d]))
        rend.iloc[d] = E / E_prev - 1.0
        lordo[d] = float(np.sum(np.abs(sh) * D.cl[d])) / E
        E_prev = E
    return {"rend": rend.dropna(), "cambi": cambi, "costi": costi[s + 1:], "lordo": lordo[s + 1:], "sh": sh, "beta_usato": beta_usato}


def discesa(x: pd.Series) -> float:
    eq = (1 + x).cumprod()
    return float((eq / eq.cummax() - 1).min())


def comp(x: pd.Series, a: str, b: str) -> float:
    s = x[(x.index >= a) & (x.index <= b)]
    return float((1 + s).prod() - 1) if len(s) else float("nan")


def mesi(x: pd.Series, anno: int) -> dict:
    s = x[x.index.year == anno]
    return {int(m): float((1 + g).prod() - 1) for m, g in s.groupby(s.index.month)}


def valuta(nome: str, sim: dict, tutti: list, c: pd.Series, spy: pd.Series, ief: pd.Series, ctrl: pd.Series, mie_serie: pd.Series) -> dict:
    """x = serie del conto dal 4 gennaio 2016; ctrl = serie del conto della variante 6 (controllo) sullo stesso periodo."""
    x = mie_serie
    ex = E.esame(x, spy, contanti=c)
    m, iv = ex["misure"], ex["in_vigore"]
    n_eff = min(iv["giorni_efficaci"], m["giorni"])
    t_rob = m["sharpe"] * math.sqrt(n_eff / E.GIORNI)
    v_lista = C.v_simmetrica(tutti)
    sr_prove = [g["sharpe"] for g in tutti] if len(v_lista) < 2 else v_lista
    p8 = C.sharpe_corretto(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"], sr_prove, N_SCONTO)
    altri = {k: C.sharpe_corretto(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"], sr_prove, nn) for k, nn in N_ALTRI.items()}
    p0 = E.prob_non_fortuna(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"])
    mc = E.misure(ctrl - c.reindex(ctrl.index))
    p_ctrl = E.prob_non_fortuna(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"], soglia_annua=mc["sharpe"])
    p_spy = ex["confronto_spy"]["probabilita_di_battere_lo_spy"]
    exc_c = E.per_anno(ctrl - c.reindex(ctrl.index))[0]
    neg = ex["esame"]["anni_non_positivi"]
    neg_larga = [a for a in neg if not ex["per_anno"][a] > exc_c.get(a, 0.0)]       # lettura larga: negativo ammesso se perde meno del controllo 6
    controllo = nome == "V6"
    motivi = []
    if not m["annuo_somma"] > 0: motivi.append("oltre i contanti non positivo")
    if neg: motivi.append("anni non positivi " + ",".join(map(str, neg)))
    if t_rob < E.SOGLIA_T: motivi.append(f"t robusto {t_rob:.2f} sotto 3")
    if p8 < E.SOGLIA_PROBABILITA: motivi.append(f"probabilita' con sconto N={N_SCONTO} {p8:.2f} sotto 0,80")
    if p_ctrl < E.SOGLIA_PROBABILITA: motivi.append(f"non batte il controllo 6 (probabilita' {p_ctrl:.2f})")
    spy_ok = p_spy >= E.SOGLIA_PROBABILITA and ex["confronto_spy"]["sharpe_piu_alto"]
    mix = 0.8 * spy + 0.2 * x
    mm = E.misure(mix - c.reindex(mix.index))
    cam = [k for k in sim["cambi"] if k["data"] >= pd.Timestamp(INIZIO_ESAME)]
    anni_n = (x.index[-1] - x.index[0]).days / 365.25
    # guadagno medio per cambio: rendimento composto oltre i contanti fra un cambio e il successivo (cambi dell'esame)
    gu = []
    xe = x - c.reindex(x.index)
    for k, k2 in zip(cam[:-1], cam[1:]):
        gu.append(comp(xe, str(D_DATA(k["data"], 1)), str(D_DATA(k2["data"], 1))))
    return {"variante": nome, "giorni": m["giorni"], "cambi_di_quota": len(cam), "cambi_all_anno": len(cam) / anni_n, "sharpe": m["sharpe"],
            "annuo_composto_conto": float((1 + x).prod() ** (E.GIORNI / len(x)) - 1), "annuo_composto_oltre": m["annuo_composto"], "annuo_somma_oltre": m["annuo_somma"],
            "discesa_max": discesa(x), "t_robusto": float(t_rob), "giorni_efficaci_tetto": n_eff, "prob_sconto8": p8, "prob_altri_N": altri, "prob_senza_sconto": p0,
            "prob_battere_controllo6": p_ctrl, "prob_battere_spy": p_spy, "sharpe_spy": ex["confronto_spy"]["misure"]["sharpe"], "annuo_composto_spy": ex["confronto_spy"]["misure"]["annuo_composto"],
            "sharpe_controllo6": mc["sharpe"], "annuo_composto_controllo6": mc["annuo_composto"],
            "per_anno_somma": ex["per_anno"], "per_anno_composto": ex["per_anno_composto"], "anni_non_positivi": neg, "anni_non_positivi_lettura_larga": neg_larga,
            "correlazione_spy": float(x.corr(spy.reindex(x.index))), "correlazione_ief": float(x.corr(ief.reindex(x.index))),
            "miscela_80spy_20coppia": {"sharpe": mm["sharpe"], "annuo_composto": mm["annuo_composto"], "discesa_max": discesa(mix)},
            "anno2018": ex["per_anno_composto"].get(2018), "anno2020": ex["per_anno_composto"].get(2020), "anno2021": ex["per_anno_composto"].get(2021),
            "anno2022": ex["per_anno_composto"].get(2022), "mesi2022_conto": mesi(x, 2022),
            "tenuta_media_giorni": float(np.mean(np.diff([k["t"] for k in cam]))) if len(cam) > 1 else float("nan"),
            "guadagno_medio_per_cambio_oltre": float(np.nanmean(gu)) if gu else float("nan"),
            "costo_medio_annuo": float(sim["costi"][-len(x):].mean() * E.GIORNI), "lordo_medio": float(sim["lordo"][-len(x):].mean()),
            "motivi": motivi, "passa_questa_prova": (not motivi) and not controllo, "passa_con_spy": (not motivi) and spy_ok and not controllo, "controllo": controllo}


_DATE = None


def D_DATA(ts, passo):
    """Il giorno di borsa `passo` dopo `ts` (l'ordine esce all'apertura del giorno dopo)."""
    i = _DATE.get_loc(ts)
    return _DATE[min(i + passo, len(_DATE) - 1)].date()


def impronta(v) -> str:
    return hashlib.sha1(json.dumps(v, sort_keys=True, default=str).encode()).hexdigest()[:10]


def commit() -> str:
    c = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=QUI).stdout.strip()
    return f"{c} (codice della prova non ancora committato)"


def _f(x):
    return "" if x is None or (isinstance(x, float) and not np.isfinite(x)) else (f"{x:.4f}" if isinstance(x, float) else x)


def registra(riga: dict) -> None:
    RIS.mkdir(exist_ok=True)
    for f in (REGISTRO, REGISTRO2):
        nuovo = not f.exists()
        with f.open("a", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=COLONNE)
            if nuovo:
                w.writeheader()
            w.writerow({k: riga.get(k, "") for k in COLONNE})


def riga_da(nome: str, par: dict, r: dict | None, r5: dict | None, s0815: float | None, errore: str | None = None) -> dict:
    base = {"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 74, "variante": nome, "parametri": json.dumps(par, ensure_ascii=False),
            "impronta_parametri": impronta(par), "scala_di_tempo": SCALA, "commit": commit(), "commit_regole": COMMIT_REGOLE, "seme": "nessuno"}
    if r is None:
        return {**base, "esito_questa_prova": "FALLITA", "note": (errore or "")[:300]}
    riga = {**base, **{k: _f(r[k]) for k in ("giorni", "cambi_di_quota", "discesa_max", "t_robusto", "giorni_efficaci_tetto", "prob_sconto8", "prob_senza_sconto",
                                              "prob_battere_controllo6", "prob_battere_spy", "correlazione_spy")}}
    riga.update(sharpe_oltre_contanti=_f(r["sharpe"]), annuo_composto_conto=_f(r["annuo_composto_conto"]), annuo_composto_oltre_contanti=_f(r["annuo_composto_oltre"]),
                prob_N6=_f(r["prob_altri_N"]["N=6"]), prob_N75=_f(r["prob_altri_N"]["N=75"]), anni_non_positivi=",".join(map(str, r["anni_non_positivi"])),
                anni_non_positivi_lettura_larga=",".join(map(str, r["anni_non_positivi_lettura_larga"])), anno_2018=_f(r["anno2018"]), anno_2020=_f(r["anno2020"]),
                anno_2021=_f(r["anno2021"]), anno_2022=_f(r["anno2022"]), sharpe_2008_2015=_f(s0815))
    riga["esito_questa_prova"] = "controllo" if r["controllo"] else ("passa" if r["passa_questa_prova"] else "non promettente")
    riga["esito_con_spy"] = "controllo" if r["controllo"] else ("passa" if r["passa_con_spy"] else "non promettente")
    riga["note"] = "; ".join(r["motivi"])
    if r5:
        riga.update(sharpe_scarto005=_f(r5["sharpe"]), annuo_composto_scarto005=_f(r5["annuo_composto_oltre"]), t_scarto005=_f(r5["t_robusto"]), prob_sconto8_scarto005=_f(r5["prob_sconto8"]))
    return riga


def esegui_livello(D: Dati, scarto: float, c_i: pd.Series, spy_i: pd.Series, ief_i: pd.Series):
    sims, serie, falliti = {}, {}, {}
    for n, (gr, _, _, _) in VARIANTI.items():
        try:
            q, _ = quote_mensili(D, n)
            sims[n] = simula(D, q, gr, scarto)
            serie[n] = sims[n]["rend"][sims[n]["rend"].index >= INIZIO_ESAME]
        except Exception:
            falliti[n] = traceback.format_exc()[-300:]
    tutti = [{"sharpe": E.misure(serie[n] - c_i.reindex(serie[n].index))["sharpe"], "giorni": len(serie[n])} for n in serie]
    ris = {}
    for n in serie:
        try:
            ris[n] = valuta(n, sims[n], tutti, c_i, spy_i, ief_i, serie["V6"], serie[n])
        except Exception:
            falliti[n] = traceback.format_exc()[-300:]
    return sims, serie, ris, falliti


def principale(registrare: bool = True):
    global _DATE
    RIS.mkdir(exist_ok=True)
    D = carica(); _DATE = D.date
    spy, ief = spy_ief(D.date)
    c = pd.Series(D.rate, index=D.date)
    vault.controlla_serie(c)
    c_i, spy_i, ief_i = (z[z.index >= INIZIO_ESAME] for z in (c, spy, ief))
    sims, serie, ris, fall = esegui_livello(D, SCARTO_BASE, c_i, spy_i, ief_i)
    _, _, ris5, fall5 = esegui_livello(D, SCARTO_ALTO, c_i, spy_i, ief_i)
    s0815 = {}
    for n, sm in sims.items():
        x = sm["rend"]; x = x[(x.index <= "2015-12-31")]
        s0815[n] = E.misure(x - c.reindex(x.index))["sharpe"] if len(x) > 100 else float("nan")
    out = []
    for n, (gr, orizz, macro, modo) in VARIANTI.items():
        par = {"gruppo": gr, "orizzonti": list(orizz), "serie": macro, "modo": modo, "soglia": SOGLIA, "lungo": LUNGO, "beta_limiti": [BETA_MIN, BETA_MAX], "commissione": COMMISSIONE,
               "scarto": SCARTO_BASE, "prestito": PRESTITO, "N_sconto": N_SCONTO}
        r = ris.get(n)
        if r is None:
            out.append({"variante": n, "errore": fall.get(n, "?")})
            if registrare: registra(riga_da(n, par, None, None, None, fall.get(n, "?")))
            continue
        out.append(r)
        if registrare: registra(riga_da(n, par, r, ris5.get(n), s0815.get(n)))
    (RIS / "varianti.json").write_text(json.dumps({"base": out, "scarto_005": list(ris5.values()), "falliti": {**fall, **{"s005_" + k: v for k, v in fall5.items()}}, "sharpe_2008_2015": s0815},
                                                  indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    pd.DataFrame({n: sims[n]["rend"] for n in sims}).to_csv(RIS / "rendimenti_giornalieri_conto.csv")
    vault.controlla_serie(pd.read_csv(RIS / "rendimenti_giornalieri_conto.csv", index_col=0, parse_dates=True))
    righe = []
    for n in sims:
        _, val = quote_mensili(D, n)
        for k in sims[n]["cambi"]:
            lato = "contanti" if k["q_dopo"] == 0 else ("lungo valore/durata corta" if k["q_dopo"] > 0 else "lungo crescita/durata lunga")
            righe.append({"variante": n, "data_segnale": k["data"].date(), "data_ordine": D_DATA(k["data"], 1), "quota_prima": k["q_prima"], "quota_dopo": k["q_dopo"], "lato": lato,
                          "valore_del_tasso": val[k["t"]], "beta": k["beta"]})
    pd.DataFrame(righe).to_csv(RIS / "cambi.csv", index=False)
    print("falliti", {k: v[-80:] for k, v in {**fall, **fall5}.items()})
    for liv, rr in (("base", ris), ("scarto0,05%", ris5)):
        for n, r in rr.items():
            print(f"{liv} {n}: cambi {r['cambi_di_quota']} sharpe {r['sharpe']:.2f} annuo {r['annuo_composto_oltre']*100:.1f}% dd {r['discesa_max']*100:.0f}% t {r['t_robusto']:.2f} "
                  f"p8 {r['prob_sconto8']:.2f} ctrl6 {r['prob_battere_controllo6']:.2f} spy {r['prob_battere_spy']:.2f} neg {r['anni_non_positivi']} "
                  f"{'passa' if r['passa_questa_prova'] else 'no'}/{'passa' if r['passa_con_spy'] else 'no'}")


if __name__ == "__main__":
    principale(registrare="--prova" not in sys.argv)
