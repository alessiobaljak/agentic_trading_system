"""Prova 254 (DUECENTOCINQUANTAQUATTRESIMA.md, regole 9cf56e9): previsione unica da 14 indicatori (6 sul flusso netto) su Bitcoin ed Ether, a settimana.
Solo sviluppo (fino al 31 dicembre 2024). Uso (dalla radice):  python3 -m research.programma7.duecentocinquantaquattresima
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma5.strumenti import motore5 as m5
from research.programma6 import asticella as ast, terza as te
from research.programma7.duecentoventiquattresima import (sharpe, disc, comp, anni_neg, serie_del, riferimento_g1, LUNEDI as LUNEDI224, ULTIMO)
from research.src import prove, vault

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_duecentocinquantaquattresima"
ID = "duecentocinquantaquattresima"
SEME = 254
GIRI_CASO = 100
GIRI_COMP = 200
PESO = 0.80
MINIMO_ADDESTRAMENTO = 78
S_SET, L_SET = (7, 14, 21), (63, 84)
MOM = (63, 84)
MONETE = {"A": "BTCUSDT", "B": "ETHUSDT"}


def dj(o):
    return o.item() if hasattr(o, "item") else str(o)


def indicatori(p, sim, idx_rel):
    """Matrice (n, 14) con colonne: 6 MA prezzo, 2 momento, 6 MA flusso; e nomi. idx_rel = indice di riga del lunedi'."""
    col = list(p["simboli"]).index(sim)
    C = p["close"][:, col].astype(float)
    QV = np.nan_to_num(p["quote_volume"][:, col].astype(float))
    TB = np.nan_to_num(p["taker_buy_quote_volume"][:, col].astype(float))
    OF = np.cumsum(2 * TB - QV)
    def ma(x, n, i):
        return x[i - n:i].mean()
    X, nomi = [], []
    for i in idx_rel:
        r = []
        for s in S_SET:
            for l in L_SET:
                r.append(float(ma(C, s, i) >= ma(C, l, i)))
        for m in MOM:
            r.append(float(C[i - 1] >= C[i - 1 - m]))
        for s in S_SET:
            for l in L_SET:
                r.append(float(ma(OF, s, i) >= ma(OF, l, i)))
        X.append(r)
    nomi = [f"MA{s}_{l}" for s in S_SET for l in L_SET] + [f"mom{m}" for m in MOM] + [f"flusso{s}_{l}" for s in S_SET for l in L_SET]
    return np.array(X), nomi


def previsioni(X, y, primo_operativo, solo_prezzo=False):
    """X (n,14) per tutti i lunedi' validi (riga r = lunedi' j0+7r), y rendimento della settimana. Restituisce yhat per r >= primo_operativo."""
    cols = np.arange(8) if solo_prezzo else np.arange(14)
    n = X.shape[0]
    yh = np.full(n, np.nan)
    for k in range(primo_operativo, n):
        tr = np.arange(0, k)            # settimane j <= k-1 (finita prima del lunedi' k perche' dura 7 giorni)
        A = X[tr][:, cols]
        mu, sd = A.mean(0), A.std(0)
        ok = sd > 0
        Z = (A[:, ok] - mu[ok]) / sd[ok]
        _, _, Vt = np.linalg.svd(Z, full_matrices=False)
        V = Vt[:3].T
        S = Z @ V
        D = np.column_stack([np.ones(len(S)), S])
        beta, *_ = np.linalg.lstsq(D, y[tr], rcond=None)
        zk = (X[k, cols][ok] - mu[ok]) / sd[ok] @ V
        yh[k] = beta[0] + zk @ beta[1:]
    return yh


def reddito_settimane(p, sim, idx_rel):
    col = list(p["simboli"]).index(sim)
    O, F = p["open"][:, col].astype(float), np.nan_to_num(p["funding"][:, col].astype(float))
    lordo = np.array([O[i + 7] / O[i] - 1 for i in idx_rel])
    fund = np.array([sum(F[i + j] * O[i + j] / O[i] for j in range(7)) for i in idx_rel])
    return lordo, fund


def rendimento(pos, lordo, fund, costo):
    pos = np.asarray(pos, bool)
    out = np.zeros(len(pos))
    for k in range(len(pos)):
        if not pos[k]:
            continue
        prima = pos[k - 1] if k > 0 else False
        dopo = pos[k + 1] if k + 1 < len(pos) else False
        out[k] = lordo[k] - fund[k] - costo * (int(not prima) + int(not dopo))
    return out


def nw_t(e, lag=4):
    e = np.asarray(e, float)
    n = len(e)
    u = e - e.mean()
    g0 = (u * u).mean()
    v = g0
    for l in range(1, lag + 1):
        v += 2 * (1 - l / (lag + 1)) * (u[l:] * u[:-l]).mean()
    return float(e.mean() / np.sqrt(v / n))


def misure(x: pd.Series) -> dict:
    v = x.to_numpy(float)
    n = te.numeri_settimana(x)
    return {"settimane": len(v), "rendimento_composto": comp(v), "annuo_composto": float((1 + comp(v)) ** (52 / len(v)) - 1), "discesa_max": disc(v),
            "sharpe_52": n["sharpe"], "volatilita_52": float(v.std(ddof=1) * np.sqrt(52)), "per_anno_composto": ast.per_anno_composto(x)}


def caso(pos, lordo, fund, costo, sh_vero, seme0):
    rng = np.random.default_rng(seme0)
    blocchi = [pos[i:i + 4] for i in range(0, len(pos), 4)]
    sh = []
    for g in range(GIRI_CASO):
        rg = np.random.default_rng(seme0 + g + 1)
        ordine = rg.permutation(len(blocchi))
        q = np.concatenate([blocchi[i] for i in ordine])
        sh.append(sharpe(rendimento(q, lordo, fund, costo)))
    sh = np.array(sh)
    return {"percentile_sharpe_vero": float((sh < sh_vero).mean() * 100), "p95": float(np.percentile(sh, 95)), "media": float(sh.mean())}


def main() -> int:
    RIS.mkdir(exist_ok=True)
    cm = prove._commit()
    p = vault.pannello_sviluppo()
    t0 = int(p["t0"])
    # lunedi' dei 14 indicatori validi: serve indice >= 85 (momento a 84 giorni usa close[i-1-84])
    primo_valido = next(i for i in range(0, 400) if (t0 + i - LUNEDI224[0]) % 7 == 0 and i >= 85)
    ultimo_rel = int(ULTIMO - t0)
    idx = np.arange(primo_valido, ultimo_rel + 1, 7)
    lunedi = idx + t0
    r_primo_op = MINIMO_ADDESTRAMENTO
    primo_op_data = int(lunedi[r_primo_op])
    d0 = pd.Timestamp(t0 * 86400, unit="s")
    print(f"t0 {d0.date()} | primo lunedi' con 14 indicatori {pd.Timestamp(int(lunedi[0])*86400, unit='s').date()} | primo operativo {pd.Timestamp(primo_op_data*86400, unit='s').date()} | ultimo {pd.Timestamp(int(lunedi[-1])*86400, unit='s').date()}")
    f5f = pd.read_csv(QUI.parent / "programma6" / "risultati_controllo_parita" / "settimane_F5.csv.gz", index_col=0)["netto"]
    g1f = ast.serie_nuove()["57 G1"].astype(float)
    ops = lunedi[r_primo_op:]
    for s in (f5f, g1f):
        assert all(d in s.index for d in ops), "F5 o G1 non coprono i lunedi' operativi"
    vault.controlla_serie(f5f[f5f.index <= ULTIMO], "settimane")
    f5, g1 = serie_del(f5f, ops), serie_del(g1f, ops)
    res = {"commit": cm, "primo_valido": int(lunedi[0]), "primo_operativo": primo_op_data, "settimane_operative": int(len(ops))}
    dat = {}
    for v, sim in MONETE.items():
        X, nomi = indicatori(p, sim, idx)
        lordo, fund = reddito_settimane(p, sim, idx)
        y = lordo - fund * 0   # rendimento della settimana: apertura / apertura (come scritto)
        costo = m5.TAKER + m5.scarto(sim)
        yh = previsioni(X, ((np.array([p["open"][i + 7, list(p["simboli"]).index(sim)] / p["open"][i, list(p["simboli"]).index(sim)] - 1 for i in idx]))), r_primo_op)
        yhC = previsioni(X, y, r_primo_op, solo_prezzo=True)
        pos = (yh[r_primo_op:] > 0)
        posC = (yhC[r_primo_op:] > 0)
        lo, fu = lordo[r_primo_op:], fund[r_primo_op:]
        tenuta = rendimento(np.ones(len(ops), bool), lo, fu, costo)
        # media 100 giorni (due letture): close[k-1] oppure close[k-7]
        col = list(p["simboli"]).index(sim)
        C = p["close"][:, col].astype(float)
        m100a = np.array([C[i - 1] > C[i - 100:i].mean() for i in idx[r_primo_op:]])
        m100b = np.array([C[i - 7] > C[i - 100:i].mean() for i in idx[r_primo_op:]])
        dat[v] = dict(sim=sim, yh=yh, pos=pos, posC=posC, lo=lo, fu=fu, costo=costo, tenuta=pd.Series(tenuta, index=ops), m100a=m100a, m100b=m100b)
        pd.DataFrame({"lunedi": ops, "yhat": yh[r_primo_op:], "in_acquisto": pos.astype(int), "in_acquisto_solo_prezzo": posC.astype(int)}).to_csv(RIS / f"previsioni_{v}.csv", index=False)
    # --- cancello 0
    canc = {}
    stop = False
    for v, d in dat.items():
        s = pd.Series(rendimento(d["pos"], d["lo"], d["fu"], d["costo"]), index=ops)
        d["serie"] = s
        c = {"quota_acquisto": float(d["pos"].mean()), "corr_F5": float(np.corrcoef(s, f5)[0, 1]), "corr_G1": float(np.corrcoef(s, g1)[0, 1]),
             "coincide_media100_k_1": float((d["pos"] == d["m100a"]).mean()), "coincide_media100_k_7": float((d["pos"] == d["m100b"]).mean()),
             "coincide_solo_prezzo": float((d["pos"] == d["posC"]).mean())}
        c["ferma"] = []
        if max(abs(c["corr_F5"]), abs(c["corr_G1"])) >= 0.50:
            c["ferma"].append("correlazione >= 0,50")
        if c["quota_acquisto"] > 0.90 or c["quota_acquisto"] < 0.10:
            c["ferma"].append("quota in acquisto fuori da 10-90%")
        if max(c["coincide_media100_k_1"], c["coincide_media100_k_7"]) >= 0.85:
            c["ferma"].append("coincide con la media dei 100 giorni >= 85%")
        canc[v] = c
        stop |= bool(c["ferma"])
    res["cancello0"] = canc
    print("CANCELLO 0:", json.dumps(canc, default=dj))
    (RIS / "cancello0.json").write_text(json.dumps(res, indent=1, default=dj))
    cm0 = "Cancello 0 " + ("FERMA" if stop else "passato")
    # opzione 2 (sessione principale): le varianti fermate al cancello restano fuori, si calcolano le altre
    dat = {v: d for v, d in dat.items() if not canc[v]["ferma"]}
    res["varianti_calcolate"] = list(dat)
    return calcolo(p, dat, ops, f5, g1, f5f, g1f, res, canc, cm)


def calcolo(p, dat, ops, f5, g1, f5f, g1f, res, canc, cm):
    scala = "settimanale (lunedi' - domenica), sviluppo dal primo lunedi' operativo al 2024-12-23"
    ser, info, fermo, caso_r, comp_r = {}, {}, {}, {}, {}
    for v, d in dat.items():
        s = d["serie"]
        ser[v] = s
        sC = pd.Series(rendimento(d["posC"], d["lo"], d["fu"], d["costo"]), index=ops)
        ser[v + "_C"] = sC
        h = d["tenuta"]
        info[v] = misure(s)
        info[v + "_C"] = misure(sC)
        info[v + "_D"] = misure(h)
        q = float(d["pos"].mean())
        e = s.to_numpy() - q * h.to_numpy()
        fermo[v] = {"quota": q, "media_e_settimanale": float(e.mean()), "t_NW4": nw_t(e), "annuo_e": float(e.mean() * 52)}
        yr = lambda x: pd.Series(x.to_numpy(), index=pd.to_datetime(x.index.to_numpy() * 86400, unit="s")).groupby(lambda t: t.year).apply(lambda z: float((1 + z).prod() - 1))
        info[v]["per_anno_tenuta"] = yr(h).to_dict()
        info[v]["anno2022"] = {"regola": float(yr(s).get(2022, np.nan)), "tenuta": float(yr(h).get(2022, np.nan))}
        sh_v = sharpe(s)
        caso_r[v] = caso(d["pos"], d["lo"], d["fu"], d["costo"], sh_v, SEME * 1000 + (0 if v == "A" else 500))
        spese = {"settimane_acquisto": int(d["pos"].sum()), "funding_somma": float(d["fu"][d["pos"]].sum()),
                 "operazioni": int(sum(int(d["pos"][k] and not (d["pos"][k - 1] if k else False)) + int(d["pos"][k] and not (d["pos"][k + 1] if k + 1 < len(d["pos"]) else False)) for k in range(len(d["pos"])))),
                 "spese_somma": float(d["costo"] * sum(int(d["pos"][k] and not (d["pos"][k - 1] if k else False)) + int(d["pos"][k] and not (d["pos"][k + 1] if k + 1 < len(d["pos"]) else False)) for k in range(len(d["pos"]))))}
        info[v]["spese"] = spese
        s.rename("netto").to_frame().to_csv(RIS / f"settimane_{v}.csv.gz")
        vault.controlla_serie(s, "settimane")
        # compagne
        rr = {}
        for nb, b in (("F5", f5), ("G1", g1)):
            rif = riferimento_g1(b, h)
            sb, db, nn = sharpe(b), disc(b), anni_neg(b)
            sr, dr = sharpe(rif), disc(rif)
            m = PESO * b + (1 - PESO) * s
            sm = sharpe(m)
            rng = np.random.default_rng(SEME)
            cv = s.to_numpy()
            gains = np.array([sharpe(PESO * b.to_numpy() + (1 - PESO) * rng.permutation(cv)) - sb for _ in range(GIRI_COMP)])
            p95 = float(np.percentile(gains, 95))
            r = {"sharpe_base": sb, "sharpe_miscela": sm, "discesa_base": db, "discesa_miscela": disc(m), "anni_neg_base": nn, "anni_neg_miscela": anni_neg(m),
                 "sharpe_rif": sr, "discesa_rif": dr, "guadagno": sm - sb, "p95_caso": p95,
                 "c1": bool(sm - sb >= 0.10), "c2": bool(disc(m) >= db), "c3": bool(anni_neg(m) <= nn), "c4": bool(sm > sr and disc(m) >= dr), "c5": bool(sm - sb > p95)}
            r["passa"] = all(r[k] for k in ("c1", "c2", "c3", "c4", "c5"))
            rr[nb] = r
        comp_r[v] = rr
    # E: media di A e B; D confronto
    # contro F5 sugli stessi giorni
    vsf5 = {v: {"sharpe_F5": sharpe(f5), "sharpe": sharpe(ser[v]), "composto_F5": comp(f5), "composto": comp(ser[v]), "discesa_F5": disc(f5), "discesa": disc(ser[v])} for v in dat}
    # esame
    nuove = {f"254 {v}": ser[v] for v in dat}
    cand = {f"254 {v}": {**te.numeri_settimana(ser[v]), "annuo": info[v]["annuo_composto"], "per_anno": info[v]["per_anno_composto"]} for v in dat}
    try:
        serie_m, soli = ast.mazzo(None)
        serie_m = {k: s[s.index <= ULTIMO] for k, s in serie_m.items()}
        ex = ast.esame(nuove, cand, base=(serie_m, soli))
        (RIS / "esame.json").write_text(json.dumps({k: v for k, v in ex.items() if k != "gruppi"}, indent=1, default=dj))
        esame = {v: ex["candidate"][f"254 {v}"]["in_vigore"] for v in dat}
        vecchia = {v: ex["candidate"][f"254 {v}"].get("non_ufficiali", {}) for v in dat}
    except Exception as e:  # noqa: BLE001
        esame, vecchia = {v: {"errore": repr(e)} for v in dat}, {}
    # promettente
    prom = {}
    for v in dat:
        h = dat[v]["tenuta"]
        k = {"2_e_t_NW_ge_2": bool(fermo[v]["media_e_settimanale"] > 0 and fermo[v]["t_NW4"] >= 2),
             "3_sharpe_piu_0_10_e_discesa_minore": bool(sharpe(ser[v]) - sharpe(h) >= 0.10 and disc(ser[v]) > disc(h)),
             "4_2022_sopra_tenuta": bool(info[v]["anno2022"]["regola"] > info[v]["anno2022"]["tenuta"]),
             "5_sopra_p95_caso": bool(sharpe(ser[v]) > caso_r[v]["p95"]),
             "6_miscela_passa_F5_o_G1": bool(comp_r[v]["F5"]["passa"] or comp_r[v]["G1"]["passa"]),
             "7_prezzo_solo_peggio": bool(sharpe(ser[v + "_C"]) < sharpe(ser[v]))}
        k["promettente"] = all(k.values())
        prom[v] = k
    res |= {"misure": info, "a_mercato_fermo": fermo, "caso": caso_r, "compagne": comp_r, "contro_F5": vsf5, "esame_in_vigore": esame, "esame_regola_di_prima": vecchia, "promettente": prom}
    (RIS / "risultati.json").write_text(json.dumps(res, indent=1, default=dj))
    for nome in [x + "_C" for x in dat]:
        ser[nome].rename("netto").to_frame().to_csv(RIS / f"settimane_{nome}.csv.gz")
    for v in list(dat) + [x + "_C" for x in dat] + []:
        base = v.split("_")[0]
        m = {k: info[v][k] for k in ("rendimento_composto", "discesa_max", "sharpe_52", "volatilita_52", "per_anno_composto")}
        if v in dat:
            m |= {"a_mercato_fermo": fermo[v], "caso": caso_r[v], "esame": esame[v], "compagne": comp_r[v], "contro_F5": vsf5[v], "cancello0": canc[v]}
        prove.registra(ID, v, {"moneta": dat[base]["sim"] if base in dat else "A+B", "indicatori": 8 if v.endswith("_C") else 14, "componenti": 3, "minimo_settimane_addestramento": 78},
                       scala, len(ops), m, ("promettente" if prom[v]["promettente"] else "non promettente") if v in dat else "descrittiva",
                       note="variante nel conto" if v in dat else "descrittiva, fuori dal conto", seme=SEME, commit=cm)
    h = {v: dat[v]["tenuta"] for v in dat}
    for v in dat:
        c, i = canc[v], info[v]
        print(f"{v} {dat[v]['sim']}: sett {len(ops)} acq {c['quota_acquisto']:.0%} comp {i['rendimento_composto']:+.2f} disc {i['discesa_max']:.2f} Sh {i['sharpe_52']:.2f} | tenuta Sh {sharpe(h[v]):.2f} comp {comp(h[v]):+.2f} disc {disc(h[v]):.2f} | "
              f"F5 Sh {vsf5[v]['sharpe_F5']:.2f} comp {vsf5[v]['composto_F5']:+.2f} | e t {fermo[v]['t_NW4']:.2f} | caso pct {caso_r[v]['percentile_sharpe_vero']:.0f} | C Sh {info[v+'_C']['sharpe_52']:.2f} | esame {esame[v].get('esito')}")
        print("   comp F5", comp_r[v]["F5"]["passa"], [int(comp_r[v]["F5"][k]) for k in ("c1", "c2", "c3", "c4", "c5")], "G1", comp_r[v]["G1"]["passa"], [int(comp_r[v]["G1"][k]) for k in ("c1", "c2", "c3", "c4", "c5")], "prom", prom[v]["promettente"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
