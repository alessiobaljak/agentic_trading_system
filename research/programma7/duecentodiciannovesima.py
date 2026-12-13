"""Prova 219 (DUECENTODICIANNOVESIMA.md, regole 5ac70df): Bitcoin ed Ether in acquisto solo con i mercati tradizionali e la liquidita' del dollaro
in rialzo (A Nasdaq 100, B dollaro, C liquidita' netta della Fed). Periodo di sviluppo soltanto (research/VAULT.md); serie della Fed solo da
research/programma7/dati_fred.py; prezzi dal pannello `vault.pannello_sviluppo()`.

Uso (dalla radice del repo, un processore):  python3 -m research.programma7.duecentodiciannovesima
Scrive in research/programma7/risultati_duecentodiciannovesima/ e in research/trials/duecentodiciannovesima.csv.
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMBA_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import json
import math
import sys
import traceback
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma5.strumenti import motore5 as m5
from research.programma7 import dati_fred as fr
from research.programma7.centottantatreesima import nw_t
from research.src import prove, vault

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_duecentodiciannovesima"
ID = "duecentodiciannovesima"
SEME = 219
MEDIA = 100                     # giorni / osservazioni
SETTIMANE_LIQ = 13
RITARDO = {"NASDAQ100": 1, "DTWEXBGS": 8, "WALCL": 2, "WTREGEN": 2, "RRPONTSYD": 1}
COSTO = m5.TAKER + m5.scarto("BTCUSDT")          # per giro (apertura o chiusura) sull'intero conto, 50/50 BTC ed ETH con lo stesso scarto
assert m5.scarto("BTCUSDT") == m5.scarto("ETHUSDT")
GIORNO_INIZIO = 18628            # 2021-01-01
DEC = 12


# ---------------------------------------------------------------- segnali
def _asof(serie_usabile: pd.Series, ritardo: int, giorni: np.ndarray) -> np.ndarray:
    """Per ogni giorno D (dall'epoca) la posizione dell'ultima osservazione usabile: data osservazione + ritardo <= D."""
    usa = (serie_usabile.index - pd.Timestamp("1970-01-01")).days.to_numpy() + ritardo
    return np.searchsorted(usa, giorni, side="right") - 1


def segnale_media(nome: str, giorni: np.ndarray, sopra: bool) -> np.ndarray:
    s = fr.serie(nome)
    m = s.rolling(MEDIA).mean()
    k = _asof(s, RITARDO[nome], giorni)
    assert (k >= MEDIA - 1).all()
    v, mm = s.to_numpy()[k], m.to_numpy()[k]
    return (v > mm) if sopra else (v < mm)


def segnale_liquidita(giorni: np.ndarray) -> tuple:
    w = fr.serie("WALCL")
    t = fr.serie("WTREGEN")
    r = fr.serie("RRPONTSYD")
    assert fr.UNITA["WALCL"].startswith("milioni") and fr.UNITA["WTREGEN"].startswith("milioni") and fr.UNITA["RRPONTSYD"].startswith("miliardi")
    d = w.index
    tt = t.reindex(d, method="ffill")
    rr = r.reindex(d, method="ffill")          # mercoledi' festivo: vale l'ultimo valore prima (regole 5ac70df)
    ok0 = (tt.notna() & rr.notna()).to_numpy()          # RRPONTSYD comincia nel 2003: le settimane prima non servono (la prova parte dal 2021)
    w, tt, rr, d = w[ok0], tt[ok0], rr[ok0], d[ok0]
    assert d[0] < pd.Timestamp('2019-01-01') and tt.notna().all() and rr.notna().all()
    liq = pd.Series(w.to_numpy() - tt.to_numpy() - 1000.0 * rr.to_numpy(), index=d)      # milioni di dollari
    prima = liq.reindex(d - pd.Timedelta(days=7 * SETTIMANE_LIQ))
    ok = prima.notna().to_numpy()
    su = pd.Series(np.where(ok, liq.to_numpy() > np.nan_to_num(prima.to_numpy(), nan=np.inf), False), index=d)
    k = _asof(w, RITARDO["WALCL"], giorni)
    assert (k >= 0).all() and ok[k].all()
    return su.to_numpy()[k], liq


# ---------------------------------------------------------------- conto
def conta(pos: np.ndarray, g: np.ndarray) -> tuple:
    """Rendimento netto giornaliero di una posizione 0/1 (50/50 ribilanciata ogni giorno senza costo): giorno in acquisto = g; ogni apertura e
    ogni chiusura costa COSTO sull'intero conto; a fine periodo la posizione aperta si chiude. Ritorna (netto, spese giornaliere)."""
    p = pos.astype(float)
    dp = np.abs(np.diff(np.concatenate([[0.0], p])))
    sp = COSTO * dp
    sp[-1] += COSTO * p[-1]
    return p * g - sp, sp


def sharpe365(x: np.ndarray) -> float:
    sd = np.std(x, ddof=1)
    return float(np.mean(x) / sd * math.sqrt(365)) if sd > 0 else 0.0


def discesa(x: np.ndarray) -> float:
    eq = np.concatenate([[1.0], np.cumprod(1 + x)])
    return float((eq / np.maximum.accumulate(eq) - 1).min())


def per_anno_sum(x: pd.Series) -> dict:
    anni = pd.to_datetime(x.index.to_numpy() * 86400, unit="s").year
    return {int(a): float(v) for a, v in x.groupby(anni).sum().items()}


def per_anno_comp(x: pd.Series) -> dict:
    anni = pd.to_datetime(x.index.to_numpy() * 86400, unit="s").year
    return {int(a): float(v) for a, v in ((1 + x).groupby(anni).prod() - 1).items()}


def hac_intercetta(y: np.ndarray, x: np.ndarray, lag: int = 5) -> dict:
    """Regressione y = a + b x: intercetta, t semplice e t di Newey e West (pesi di Bartlett, lag giorni)."""
    X = np.column_stack([np.ones(len(x)), x])
    b = np.linalg.solve(X.T @ X, X.T @ y)
    u = y - X @ b
    n = len(y)
    bread = np.linalg.inv(X.T @ X)
    s2 = float(u @ u) / (n - 2)
    t_ols = float(b[0] / math.sqrt(s2 * bread[0, 0]))
    Xu = X * u[:, None]
    S = Xu.T @ Xu
    for k in range(1, lag + 1):
        G = Xu[k:].T @ Xu[:-k]
        S += (1 - k / (lag + 1)) * (G + G.T)
    cov = bread @ S @ bread
    return {"intercetta_giorno": float(b[0]), "intercetta_annua": float(b[0] * 365), "beta": float(b[1]), "t_semplice": t_ols,
            "t_robusto": float(b[0] / math.sqrt(cov[0, 0]))}


def settimanale(x: pd.Series, lunedi: np.ndarray, somma: bool) -> pd.Series:
    v = x.reindex(range(int(lunedi[0]), int(lunedi[-1]) + 7)).to_numpy()
    out = []
    for d in lunedi:
        a = v[int(d) - int(lunedi[0]): int(d) - int(lunedi[0]) + 7]
        out.append(a.sum() if somma else np.prod(1 + a) - 1)
    return pd.Series(out, index=lunedi)


def misure_sett(x: pd.Series) -> dict:
    from research.programma6 import asticella as ast, terza as te
    v = x.to_numpy(float)
    eq = np.concatenate([[1.0], np.cumprod(1 + v)])
    n = te.numeri_settimana(x)
    return {"settimane": len(v), "rendimento_composto": float(eq[-1] - 1), "discesa_max": float((eq / np.maximum.accumulate(eq) - 1).min()),
            "sharpe_52": n["sharpe"], "asimmetria": n["asimmetria"], "curtosi": n["curtosi"], "per_anno_composto": ast.per_anno_composto(x)}


def main() -> int:
    from research.programma6 import asticella as ast, terza as te
    RIS.mkdir(parents=True, exist_ok=True)
    cm = prove._commit()
    log = lambda s: print(s, flush=True)
    pan = vault.pannello_sviluppo()
    t0 = int(pan["t0"])
    jb, je = (list(pan["simboli"]).index(s) for s in ("BTCUSDT", "ETHUSDT"))
    a0 = GIORNO_INIZIO - t0
    n = vault.GIORNO_FINE - GIORNO_INIZIO + 1
    giorni = np.arange(GIORNO_INIZIO, vault.GIORNO_FINE + 1)
    O, C, F = pan["open"], pan["close"], np.nan_to_num(pan["funding"])
    assert pan["close"].shape[0] - 1 + t0 == vault.GIORNO_FINE

    def gamba(j: int) -> np.ndarray:
        o = O[a0:a0 + n, j]
        o_next = np.concatenate([O[a0 + 1:a0 + n, j], [C[a0 + n - 1, j]]])      # l'ultimo giorno: la chiusura al posto dell'apertura del giorno dopo
        return o_next / o - 1 - F[a0:a0 + n, j]                         # tenere un giorno: rendimento meno funding pagato dal lungo

    gB, gE = gamba(jb), gamba(je)
    g = 0.5 * gB + 0.5 * gE
    assert np.isfinite(g).all()

    # segnali (solo informazione gia' usabile all'apertura di D)
    sA = segnale_media("NASDAQ100", giorni, True)
    sB = segnale_media("DTWEXBGS", giorni, False)
    sC, liq = segnale_liquidita(giorni)
    voto = (sA.astype(int) + sB.astype(int) + sC.astype(int)) >= 2
    pos = {"A": sA, "B": sB, "C": sC, "R0": np.ones(n, bool), "R2": voto}
    # R1: ogni gamba con il proprio prezzo sopra la media a 100 giorni (domenica prima compresa: chiusura di D-1)
    p1 = []
    for j in (jb, je):
        c = C[:, j]
        p1.append(np.array([c[i - 1] > c[i - MEDIA:i].mean() for i in range(a0, a0 + n)]))
    pB1, pE1 = p1
    pos["R1"] = (pB1.astype(float) + pE1) / 2          # 0, 0.5 o 1

    netto, spese = {}, {}
    for k in ("A", "B", "C", "R0", "R2"):
        netto[k], spese[k] = conta(pos[k], g)
    # R1 con gambe indipendenti
    dpB = np.abs(np.diff(np.concatenate([[0.0], pB1.astype(float)])))
    dpE = np.abs(np.diff(np.concatenate([[0.0], pE1.astype(float)])))
    sp1 = 0.5 * COSTO * (dpB + dpE)
    sp1[-1] += 0.5 * COSTO * (float(pB1[-1]) + float(pE1[-1]))
    netto["R1"] = 0.5 * (pB1 * gB + pE1 * gE) - sp1
    spese["R1"] = sp1
    ser = {k: pd.Series(v, index=giorni) for k, v in netto.items()}
    for k in ser:
        vault.controlla_serie(ser[k], "giorni")
    anni_tot = n / 365.25

    # F5 e settimane
    f5 = pd.read_csv(QUI / "risultati_centottantaseiesima" / "settimane_riferimento.csv.gz", index_col=0)["netto"]
    f5 = f5[f5.index <= vault.GIORNO_FINE - 6]
    vault.controlla_serie(f5, "settimane")
    lun = f5.index.to_numpy()
    sett = {k: settimanale(ser[k], lun, False) for k in ser}

    # riferimento R0 (giorni)
    r0 = netto["R0"]
    r0_senza = g                              # rendimento giornaliero di R0 senza le spese (la parte che viene dal mercato)
    info, ecc, reg = {}, {}, {}
    for k in ("A", "B", "C", "R0", "R1", "R2"):
        x = netto[k]
        quota = float(np.mean(pos[k]))
        info[k] = {"giorni": n, "rendimento_composto": float(np.prod(1 + x) - 1), "annuo_composto": float(np.prod(1 + x) ** (1 / anni_tot) - 1),
                   "discesa_max_giorni": discesa(x), "sharpe_365": sharpe365(x), "quota_giorni_in_acquisto": quota,
                   "per_anno_composto": per_anno_comp(ser[k]), "giri_l_anno": float((np.abs(np.diff(np.concatenate([[0.0], np.asarray(pos[k], float)]))).sum() / 2) / anni_tot),
                   "spese_annue": float(spese[k].sum() / anni_tot), "costo_medio_per_giro": float(COSTO),
                   "settimane": misure_sett(sett[k])}
        e = x - quota * r0_senza
        ecc[k] = pd.Series(e, index=giorni)
        info[k]["eccesso_medio_annuo"] = float(e.mean() * 365)
        info[k]["eccesso_per_anno"] = per_anno_sum(ecc[k])
        info[k]["eccesso_t_giornaliero_robusto"] = float(nw_t(e, 5))
        reg[k] = hac_intercetta(x, r0_senza)
    # correlazione delle posizioni con R1
    corr_r1 = {k: float(np.corrcoef(np.asarray(pos[k], float), pos["R1"])[0, 1]) for k in ("A", "B", "C", "R0", "R2")}
    corr_tra = {f"{a}-{b}": float(np.corrcoef(np.asarray(pos[a], float), np.asarray(pos[b], float))[0, 1]) for a, b in (("A", "B"), ("A", "C"), ("B", "C"))}

    # controllo contro il caso: 500 interruttori, stessi giorni in acquisto, blocchi di 20 giorni mescolati
    rng = np.random.default_rng(SEME)
    caso = {}
    for k in ("A", "B", "C"):
        p = np.asarray(pos[k], bool)
        blocchi = [p[i:i + 20] for i in range(0, n, 20)]
        sh = []
        for _ in range(500):
            q = np.concatenate([blocchi[i] for i in rng.permutation(len(blocchi))])
            sh.append(sharpe365(conta(q, g)[0]))
        sh = np.array(sh)
        caso[k] = {"sharpe_variante": info[k]["sharpe_365"], "percentile": float((sh < info[k]["sharpe_365"]).mean()), "p95": float(np.percentile(sh, 95)),
                   "mediana": float(np.median(sh)), "giorni_in_acquisto_dopo_rimescolo": int(q.sum()), "giorni_in_acquisto_variante": int(p.sum())}

    # miscela 80% F5 + 20% variante (settimanale, ribilancio senza costo)
    misc = {}
    mf5 = misure_sett(f5)
    for k in ("A", "B", "C", "R0", "R1", "R2"):
        mix = 0.8 * f5 + 0.2 * sett[k]
        misc[k] = misure_sett(mix) | {"sharpe_meno_F5": misure_sett(mix)["sharpe_52"] - mf5["sharpe_52"],
                                      "discesa_meno_F5": misure_sett(mix)["discesa_max"] - mf5["discesa_max"]}

    # serie settimanali e file
    ecc_sett = {k: settimanale(ecc[k], lun, True) for k in ecc}
    for k in ser:
        pd.DataFrame({"posizione": np.asarray(pos[k], float), "netto": netto[k], "spese": spese[k]}, index=giorni).to_csv(RIS / f"giorni_{k}.csv.gz")
        sett[k].rename("netto").to_frame().to_csv(RIS / f"settimane_{k}.csv.gz")
        ecc_sett[k].rename("netto").to_frame().to_csv(RIS / f"settimane_eccesso_{k}.csv.gz")
        vault.controlla_serie(sett[k], "settimane")
    liq.rename("liquidita_netta_milioni").to_frame().to_csv(RIS / "liquidita_netta_mercoledi.csv.gz")

    # esame in vigore: sulla variante da sola e sull'eccesso (due chiamate: l'eccesso non entra nel mazzo della prima)
    ultimo = vault.GIORNO_FINE - 6
    serie_m, soli = ast.mazzo(None)
    serie_m = {k_: s[s.index <= ultimo] for k_, s in serie_m.items()}
    nome = lambda k, suff="": f"219 {k}{suff}"
    cand1 = {nome(k): {**te.numeri_settimana(sett[k]), "annuo": float((1 + info[k]["settimane"]["rendimento_composto"]) ** (52 / len(lun)) - 1),
                       "per_anno": info[k]["settimane"]["per_anno_composto"]} for k in ("A", "B", "C")}
    ex1 = ast.esame({nome(k): sett[k] for k in ("A", "B", "C")}, cand1, base=(serie_m, soli))
    cand2 = {nome(k, " eccesso"): {**te.numeri_settimana(ecc_sett[k]), "annuo": float(ecc_sett[k].mean() * 52), "per_anno": ast.per_anno(ecc_sett[k])}
             for k in ("A", "B", "C")}
    ex2 = ast.esame({nome(k, " eccesso"): ecc_sett[k] for k in ("A", "B", "C")}, cand2, base=(serie_m, soli))
    dj = lambda o: o.item() if hasattr(o, "item") else str(o)
    (RIS / "esame.json").write_text(json.dumps({"variante_da_sola": {k: v for k, v in ex1.items() if k != "gruppi"},
                                                "eccesso": {k: v for k, v in ex2.items() if k != "gruppi"}}, indent=1, default=dj))
    iv = lambda ex, k: ex["candidate"][k]["in_vigore"]

    # condizioni
    cond = {}
    for k in ("A", "B", "C"):
        e1 = iv(ex2, nome(k, " eccesso"))
        anni_ecc = info[k]["eccesso_per_anno"]
        c = {"1a_eccesso_media_positiva_t_robusto_almeno_2": bool(ecc_sett[k].mean() > 0 and e1["t"] >= 2),
             "1b_intercetta_positiva_t_almeno_2": bool(reg[k]["intercetta_giorno"] > 0 and min(reg[k]["t_semplice"], reg[k]["t_robusto"]) >= 2),
             "2_sharpe_sopra_R0_piu_0_20_e_R1": bool(info[k]["sharpe_365"] >= info["R0"]["sharpe_365"] + 0.20 and info[k]["sharpe_365"] >= info["R1"]["sharpe_365"]),
             "3_ogni_anno_eccesso_non_negativo": bool(all(v >= 0 for v in anni_ecc.values()) and len(anni_ecc) == 4),
             "4_miscela_sharpe_piu_0_10_e_discesa_entro_3_punti": bool(misc[k]["sharpe_meno_F5"] >= 0.10 and misc[k]["discesa_meno_F5"] >= -0.03),
             "5_sopra_95_percentile_del_caso": bool(caso[k]["percentile"] >= 0.95),
             "6_corr_posizioni_con_R1_al_massimo_0_8": bool(corr_r1[k] <= 0.8)}
        c["promettente"] = bool(all(c.values()))
        c["dettaglio"] = {"eccesso_t_robusto_asticella": e1["t"], "eccesso_media_settimanale": float(ecc_sett[k].mean()), "intercetta": reg[k],
                          "sharpe_variante_R0_R1": [info[k]["sharpe_365"], info["R0"]["sharpe_365"], info["R1"]["sharpe_365"]],
                          "miscela_sharpe_meno_F5": misc[k]["sharpe_meno_F5"], "miscela_discesa_meno_F5": misc[k]["discesa_meno_F5"],
                          "percentile_caso": caso[k]["percentile"], "corr_R1": corr_r1[k]}
        cond[k] = c
        solo = iv(ex1, nome(k))
        c["esame_in_vigore_variante_da_sola"] = {q: solo[q] for q in ("esito", "probabilita", "t", "settimane_efficaci", "ogni_anno_positivo", "per_anno")}
        c["esame_in_vigore_eccesso"] = {q: e1[q] for q in ("esito", "probabilita", "t", "settimane_efficaci", "ogni_anno_positivo", "per_anno")}

    scala = "giornaliera (apertura 00:00 UTC), 2021-01-01 .. 2024-12-31; esame sulle settimane lunedi'-domenica come F5"
    par_c = {"BTC_ETH": "50/50 ribilanciata ogni giorno", "costo_per_giro": COSTO, "media": MEDIA, "ritardi_giorni": RITARDO, "unita": fr.UNITA}
    par = {"A": par_c | {"segnale": "Nasdaq 100 sopra media 100 chiusure"}, "B": par_c | {"segnale": "dollaro sotto media 100 osservazioni"},
           "C": par_c | {"segnale": f"liquidita netta > quella di {SETTIMANE_LIQ} settimane prima"}, "R0": par_c | {"segnale": "sempre in acquisto"},
           "R1": par_c | {"segnale": "ogni gamba sopra la media 100 giorni del proprio prezzo"}, "R2": par_c | {"segnale": "voto a maggioranza A B C"}}
    for k in ("A", "B", "C", "R0", "R1", "R2"):
        i = info[k]
        m = {q: i[q] for q in ("rendimento_composto", "annuo_composto", "discesa_max_giorni", "sharpe_365", "quota_giorni_in_acquisto", "giri_l_anno", "spese_annue",
                               "per_anno_composto", "eccesso_medio_annuo", "eccesso_per_anno")}
        if k in cond:
            m |= {"intercetta_annua": reg[k]["intercetta_annua"], "t_intercetta_robusto": reg[k]["t_robusto"], "percentile_caso": caso[k]["percentile"],
                  "corr_R1": corr_r1[k], "miscela_sharpe_meno_F5": misc[k]["sharpe_meno_F5"], "miscela_discesa_meno_F5": misc[k]["discesa_meno_F5"],
                  "condizioni": {q: v for q, v in cond[k].items() if q[0].isdigit()}}
        try:
            prove.registra(ID, k, par[k], scala, n, m, ("promettente" if cond[k]["promettente"] else "non promettente") if k in cond else "riferimento",
                           note="solo periodo di sviluppo; ritardi: data osservazione + ritardo <= giorno", seme=SEME, commit=cm)
        except Exception as ex_:  # noqa: BLE001
            prove.registra(ID, k, par[k], scala, n, {"errore": repr(ex_)}, "fallita", note=traceback.format_exc()[-400:], seme=SEME, commit=cm)
            raise
    (RIS / "risultati.json").write_text(json.dumps({"commit": cm, "giorni": n, "misure": info, "regressione_su_R0": reg, "correlazione_posizioni_con_R1": corr_r1,
                                                    "correlazione_tra_varianti": corr_tra, "controllo_caso": caso, "miscela_80_20": misc, "F5": mf5,
                                                    "condizioni": cond}, indent=1, default=dj))
    for k in ("R0", "R1", "R2", "A", "B", "C"):
        i = info[k]
        log(f"{k:2} comp {i['rendimento_composto']:+.2f} sh {i['sharpe_365']:.2f} dd {i['discesa_max_giorni']:.2f} quota {i['quota_giorni_in_acquisto']:.2f} "
            f"giri/a {i['giri_l_anno']:.1f} spese/a {i['spese_annue']:.4f} anni {[round(v, 2) for v in i['per_anno_composto'].values()]}")
    for k in cond:
        log(f"{k}: ecc/a {info[k]['eccesso_medio_annuo']:+.3f} t_ecc {cond[k]['dettaglio']['eccesso_t_robusto_asticella']:.2f} alfa/a {reg[k]['intercetta_annua']:+.3f} "
            f"t {reg[k]['t_semplice']:.2f}/{reg[k]['t_robusto']:.2f} caso {caso[k]['percentile']:.2f} corrR1 {corr_r1[k]:.2f} mix dSh {misc[k]['sharpe_meno_F5']:+.2f} dDD {misc[k]['discesa_meno_F5']:+.3f}")
        log(f"   condizioni {[q[:2] for q, v in cond[k].items() if q[0].isdigit() and not v]} non soddisfatte; promettente {cond[k]['promettente']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
