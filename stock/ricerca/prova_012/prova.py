"""Prova 12: la notte fra azioni con pochi cambi (regole: REGOLE.md, scelte: VERIFICA.md). Riusa il codice della prova 6 (importato).
Lanciare dalla radice del repo:  python3 -m stock.ricerca.prova_012.prova"""
import datetime
import json
import math
import traceback
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

from stock.ricerca import dati_comuni as dc
from stock.ricerca.vault import controlla_serie
from stock.ricerca.prova_001.esame import esame, misure, per_anno, prob_non_fortuna, GIORNI
from stock.ricerca.prova_006 import prova as p6

QUI = Path(__file__).parent
RIS = QUI / "risultati"; RIS.mkdir(exist_ok=True)
W, MIN_VALIDE = 252, 200
SEC, PRESTITO = p6.SEC, p6.PRESTITO
TASSO = {"meta": 0.0001, "pieni": 0.0002}
TASSI3 = p6.TASSI


def registra(variante, costi, giorni, sh, annuo, esito):
    f = QUI / "varianti.csv"
    r = pd.DataFrame([{"ora_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), "prova": 12,
                       "variante": variante, "costi": costi, "giorni": giorni, "sharpe": sh, "annuo": annuo, "esito": esito}])
    r.to_csv(f, mode="a", header=not f.exists(), index=False)


def prepara12(P, u):
    notte, elig, scambi = p6.prepara(P, u)
    segnale = notte.rolling(W, min_periods=MIN_VALIDE).mean()
    cal = notte.index
    C = P["Close"]
    storia = C.notna().cumsum()
    mese = pd.Series(cal.to_period("M").to_timestamp(), index=cal)
    ins = pd.DataFrame(False, index=cal, columns=C.columns)
    gm = {m: set(g["simbolo"]) for m, g in u.groupby("mese")}
    top100 = pd.DataFrame(False, index=cal, columns=C.columns)
    gt = {m: set(g["simbolo"].iloc[:100]) for m, g in u.groupby("mese")}
    for m, idx in mese.groupby(mese):
        cols = [c for c in gm.get(m, set()) if c in ins.columns]; ins.loc[idx.index, cols] = True
        cols = [c for c in gt.get(m, set()) if c in ins.columns]; top100.loc[idx.index, cols] = True
    base = (C >= 5) & (storia >= 60) & C.notna() & segnale.notna()
    return notte, elig, scambi, segnale, ins, top100, base


def controlla_ordine_top(u):
    """Le prime 100 righe di ogni mese devono essere le piu' scambiate del mese prima (nlargest del caricatore)."""
    d = dc.mensili_tutti()
    d = d.assign(dollari=d["Volume"] * d["PrezzoMedio"].fillna(d["Close"]), mese=d["ora"].dt.to_period("M"))
    for m, g in list(u.groupby("mese"))[::12]:
        prec = d[d["mese"] == (m.to_period("M") - 1)].set_index("simbolo")["dollari"]
        v = prec.reindex(g["simbolo"].to_numpy()).to_numpy()
        assert np.all(np.diff(v[~np.isnan(v)]) <= 1e-6), f"ordine non per dollari nel mese {m}"


def fine_mese(cal):
    s = pd.Series(np.arange(len(cal)), index=cal)
    return list(s.groupby([cal.year, cal.month]).max().to_numpy())


def liste_mensili(sg, base, ins, nt_cal):
    """Per ogni ultimo giorno di mese r: (r, lunghi, corti) con l'universo del mese dopo (giorno r+1)."""
    out = []
    for r in fine_mese(nt_cal):
        if r + 1 >= len(nt_cal):
            continue
        ok = base.iloc[r].to_numpy() & ins.iloc[r + 1].to_numpy() & ~np.isnan(sg[r])
        if ok.sum() < 100:
            out.append((r, None, None, int(ok.sum()))); continue
        idx = np.flatnonzero(ok); s = sg[r][idx]; n = int(math.floor(0.1 * len(idx) + 0.5))
        out.append((r, idx[np.argsort(-s, kind="stable")[:n]], idx[np.argsort(s, kind="stable")[:n]], int(ok.sum())))
    return out


def variante1(P, notte, segnale, ins, base):
    cal = notte.index; C = P["Close"].to_numpy(); sg = segnale.to_numpy()
    ret = np.nan_to_num(C[1:] / C[:-1] - 1.0); ret = np.vstack([np.zeros((1, C.shape[1])), ret])   # barra mancante = 0
    tutte = liste_mensili(sg, base, ins, cal)
    rib = {r: (l, c) for r, l, c, _ in tutte if l is not None}
    info = {"ribilanci": len(rib), "ribilanci_saltati": sum(1 for t in tutte if t[1] is None), "turnover_medio_per_ribilancio": []}
    out = {k: np.full(len(cal), np.nan) for k in ("lordo", "meta", "pieni")}
    for k in out:
        L = np.zeros(C.shape[1]); S = np.zeros(C.shape[1]); E = 1.0; partito = False
        for d in range(len(cal)):
            if not partito and d not in rib:
                continue
            pnl = 0.0
            if partito:
                borsa = 0.0 if k == "lordo" else PRESTITO * (cal[d] - cal[d - 1]).days * float(S.sum())
                pnl = float(L @ ret[d] - S @ ret[d]) - borsa
                L = L * (1 + ret[d]); S = S * (1 + ret[d])
            Eprima = E + pnl; costo = 0.0
            if d in rib:
                lun, cor = rib[d]; n = len(lun)
                nL = np.zeros_like(L); nS = np.zeros_like(S); nL[lun] = 0.5 / n * Eprima; nS[cor] = 0.5 / n * Eprima
                if k != "lordo":
                    turn = np.abs(nL - L).sum() + np.abs(nS - S).sum()
                    venduto = np.maximum(L - nL, 0).sum() + np.maximum(nS - S, 0).sum()
                    costo = TASSO[k] * turn + SEC * venduto
                    if k == "meta": info["turnover_medio_per_ribilancio"].append(float(turn / Eprima))
                f = (Eprima - costo) / Eprima          # i pesi si rimettono sul capitale dopo i costi
                L, S = nL * f, nS * f
                partito = True
            out[k][d] = (Eprima - costo) / E - 1.0
            E = Eprima - costo
    t = info["turnover_medio_per_ribilancio"]; info["turnover_medio_per_ribilancio"] = float(np.mean(t)) if t else None
    return {k: pd.Series(v, index=cal).dropna() for k, v in out.items()}, info


def variante2(P, notte, segnale, elig, ins, top100, base):
    cal = notte.index; nt = notte.to_numpy(); sg = segnale.to_numpy()
    ok_tutti = (base & top100).to_numpy()
    out = {k: np.full(len(cal), np.nan) for k in ("lordo", "meta", "pieni")}
    info = {"saltati": 0, "uscite_senza_apertura": 0, "giorni": 0}
    n = 10; peso = 0.5 / n
    for i in range(len(cal) - 1):
        ok = ok_tutti[i]
        if ok.sum() < 50:
            info["saltati"] += 1; continue
        idx = np.flatnonzero(ok); s = sg[i][idx]
        lun = idx[np.argsort(-s, kind="stable")[:n]]; cor = idx[np.argsort(s, kind="stable")[:n]]
        a, b = nt[i + 1][lun], nt[i + 1][cor]
        info["uscite_senza_apertura"] += int(np.isnan(a).sum() + np.isnan(b).sum())
        lordo = peso * (np.nan_to_num(a).sum() - np.nan_to_num(b).sum())
        fisso = SEC * 1.0 + PRESTITO * (cal[i + 1] - cal[i]).days * 0.5
        out["lordo"][i + 1] = lordo
        for k in ("meta", "pieni"):
            out[k][i + 1] = lordo - (peso * 2 * TASSO[k] * 2 * n + fisso)
        info["giorni"] += 1
    return {k: pd.Series(v, index=cal).dropna() for k, v in out.items()}, info


def variante3(P, notte, segnale, elig, scambi, ins, base):
    cal = notte.index; nt = notte.to_numpy(); sg = segnale.to_numpy(); el = elig.to_numpy(); sc = scambi.to_numpy()
    liste = liste_mensili(sg, base, ins, cal)
    out = {k: np.full(len(cal), np.nan) for k in ("lordo", "meta", "pieni")}
    info = {"liste": 0, "liste_saltate": 0, "giorni": 0, "uscite_senza_apertura": 0}
    for j, (r, lun, cor, _) in enumerate(liste):
        if lun is None:
            info["liste_saltate"] += 1; continue
        info["liste"] += 1
        fine = liste[j + 1][0] if j + 1 < len(liste) else len(cal) - 1
        n = len(lun); peso = 0.5 / n
        for i in range(r, min(fine, len(cal) - 1)):     # segnale/lista alla chiusura di cal[i], notte del giorno i+1
            a, b = nt[i + 1][lun], nt[i + 1][cor]
            info["uscite_senza_apertura"] += int(np.isnan(a).sum() + np.isnan(b).sum())
            lordo = peso * (np.nan_to_num(a).sum() - np.nan_to_num(b).sum())
            el_idx = np.flatnonzero(el[i]); v = sc[i][el_idx]
            top = set(el_idx[np.argsort(-np.nan_to_num(v, nan=-1), kind="stable")[:100]])
            fisso = SEC * 1.0 + PRESTITO * (cal[i + 1] - cal[i]).days * 0.5
            out["lordo"][i + 1] = lordo
            for k in ("meta", "pieni"):
                alto, basso = TASSI3[k]
                tassi = [alto if x in top else basso for x in np.concatenate([lun, cor])]
                out[k][i + 1] = lordo - (peso * 2 * sum(tassi) + fisso)
            info["giorni"] += 1
    return {k: pd.Series(v, index=cal).dropna() for k, v in out.items()}, info


def main():
    P, spy, u = p6.carica()
    controlla_ordine_top(u)
    cal = P["Close"].index
    spy_cc = (spy["Close"] / spy["Close"].shift(1) - 1).dropna()
    spy_notte = (spy["Open"] / spy["Close"].shift(1) - 1).dropna()
    notte, elig, scambi, segnale, ins, top100, base = prepara12(P, u)
    calcoli = {"1 ribilancio mensile giorno e notte": lambda: variante1(P, notte, segnale, ins, base),
               "2 notte, prime 100 per scambi": lambda: variante2(P, notte, segnale, elig, ins, top100, base),
               "3 notte, lista mensile": lambda: variante3(P, notte, segnale, elig, scambi, ins, base)}
    risultati = {}
    for nome, f in calcoli.items():
        try:
            s, info = f()
            for k in s: controlla_serie(s[k], prova=12)
            pd.DataFrame(s).to_csv(RIS / f"serie_{nome.split()[0]}.csv", index_label="giorno")
            r = {"info": info}
            for k, lab in (("meta", "metà costi (verdetto)"), ("pieni", "costi pieni"), ("lordo", "senza costi")):
                x = s[k]; e = esame(x, spy_cc.reindex(x.index))
                e["beta_spy_giorno"] = p6.regressione(x, spy_cc); e["beta_spy_notte"] = p6.regressione(x, spy_notte)
                e["beta_ok"] = bool(all(abs(e[b]["beta"]) <= 0.3 for b in ("beta_spy_giorno", "beta_spy_notte")))
                an = per_anno(x)[0]
                e["peggiori_5_anni"] = sorted(an.items(), key=lambda t: t[1])[:5]
                e["ultimi_5_anni"] = misure(x[x.index.year >= 2020])
                e["costo_medio_giorno"] = float((s["lordo"] - x).mean())
                e["passa_tutto"] = bool(e["esame"]["passa_esame_e_confronto"] and e["beta_ok"])
                r[lab] = e
                registra(nome, lab, e["misure"]["giorni"], round(e["misure"]["sharpe"], 3), round(e["misure"]["annuo_composto"], 4),
                         "PASSA" if e["passa_tutto"] else "NON PASSA: " + "; ".join(e["esame"]["motivi"]
                         + ([] if e["beta_ok"] else ["beta fuori da ±0,3"])
                         + ([] if e["confronto_spy"]["sharpe_piu_alto"] else ["Sharpe non più alto dello SPY"])))
            risultati[nome] = r
        except Exception as ex:
            traceback.print_exc()
            registra(nome, "-", 0, "", "", "FALLITA: " + repr(ex))
    # conto insieme prove 6 e 12 (non ufficiale)
    j6 = json.load(open(QUI.parent / "prova_006" / "risultati" / "risultati.json"))
    sr = [v["metà costi (verdetto)"]["misure"]["sharpe"] for v in j6["varianti"].values()] + \
         [v["metà costi (verdetto)"]["misure"]["sharpe"] for v in risultati.values()]
    sr = [x / math.sqrt(GIORNI) for x in sr]
    Vs = float(np.var(sr, ddof=1)); g = 0.5772156649
    conto = {"sharpe_annui_6_varianti": [x * math.sqrt(GIORNI) for x in sr], "V_giornaliera": Vs}
    for N in (10, 12):
        sr0 = math.sqrt(Vs) * ((1 - g) * stats.norm.ppf(1 - 1 / N) + g * stats.norm.ppf(1 - 1 / (N * math.e)))
        conto[f"N={N}"] = {"soglia_sharpe_annua": sr0 * math.sqrt(GIORNI), "prob": {
            n: prob_non_fortuna(r["metà costi (verdetto)"]["misure"]["sharpe"], r["metà costi (verdetto)"]["in_vigore"]["giorni_efficaci"],
                                r["metà costi (verdetto)"]["misure"]["asimmetria"], r["metà costi (verdetto)"]["misure"]["curtosi"],
                                sr0 * math.sqrt(GIORNI)) for n, r in risultati.items()}}
    json.dump({"varianti": risultati, "conto_6_e_12_non_ufficiale": conto}, open(RIS / "risultati.json", "w"), indent=1, default=str)
    for n, r in risultati.items():
        for lab in ("metà costi (verdetto)", "costi pieni", "senza costi"):
            e = r[lab]; m = e["misure"]
            print(f"{n[:1]} | {lab[:6]} | g {m['giorni']} | ann {m['annuo_composto']*100:.1f}% | Sh {m['sharpe']:.2f} | disc {m['discesa_max']*100:.1f}% | "
                  f"t {e['in_vigore']['t_robusto']:.2f} | p {e['in_vigore']['probabilita']:.2f} | beta {e['beta_spy_giorno']['beta']:.2f}/"
                  f"{e['beta_spy_notte']['beta']:.2f} | costo {e['costo_medio_giorno']*100:.4f}% | {'PASSA' if e['passa_tutto'] else 'NO'} {e['esame']['anni_non_positivi']}")
        print("  info", r["info"])
    print("conto", {k: v for k, v in conto.items() if k.startswith("N=")})


if __name__ == "__main__":
    main()
