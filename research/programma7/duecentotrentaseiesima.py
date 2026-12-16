"""Prova 236 (BL): l'uso del prestito in dollari di Bitfinex (fUSD) come misura della leva, su Bitcoin ed Ether (regole in
`DUECENTOTRENTASEIESIMA.md`, commit 6a5ba18). Solo periodo di sviluppo (fino al 31 dicembre 2024). Dati: `scarico_bitfinex.py`.

Uso: python3 -m research.programma7.duecentotrentaseiesima
"""
from __future__ import annotations

import json
import pickle
import sys
import traceback
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma6 import asticella as ast
from research.programma6 import ottava as ot
from research.programma6 import seconda as sc
from research.programma6 import sesta as se
from research.programma6 import terza as te
from research.programma6 import ventiquattresima as vq
from research.programma7 import duecentotrentaduesima as m2
from research.programma7 import duecentotrentunesima as m
from research.programma7 import prima as g1
from research.programma7.scarico_bitfinex import DATI, MONETE
from research.src import prove, vault

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_duecentotrentaseiesima"
ID, SEME = "duecentotrentaseiesima", 236
GIRI = 1000
SEME_MESC = 501
ULTIMO_LUN = 20080
ESP, TETTO = 1.5, 0.9                       # F5 a 300%: ogni lato 150%, tetto per moneta 90%
FINE_MS = vault.ORA_FINE * 3600000
VARIANTI = {"A": {"segnale": "Z<-1", "verso": "comprare 50% BTC + 50% ETH"},
            "B": {"segnale": "Z>+1", "verso": "comprare 50% BTC + 50% ETH"},
            "C": {"segnale": "Z>+1", "verso": "vendere 50% BTC + 50% ETH"}}


def reg(idv, par, n, mis, esito, note=""):
    return prove.registra(ID, idv, par, "settimana", n, mis, esito, note=note, seme=SEME)


# ----------------------------------------------------------------------------- dati del prestito
def carica_prestito() -> dict:
    a = pickle.loads((DATI / "fUSD_funding.pkl").read_bytes())
    assert a.shape[1] == 12 and a[-1, 0] < FINE_MS, "righe del periodo chiuso nel file"
    off, usa, frr = a[:, 7], a[:, 8], a[:, 3]
    ok = np.isfinite(off) & np.isfinite(usa) & (off > 0)
    h = (a[:, 0] // 3600000).astype(np.int64)
    h0, h1 = int(sc.giorno(2019, 1, 1)) * 24, vault.ORA_FINE
    nh = h1 - h0
    out = {}
    for nome, val in (("u", np.where(ok, usa / np.where(ok, off, 1), np.nan)), ("frr", np.where(ok & np.isfinite(frr), frr, np.nan))):
        s, c = np.zeros(nh), np.zeros(nh)
        sel = ok & np.isfinite(val) & (h >= h0) & (h < h1)
        np.add.at(s, h[sel] - h0, val[sel])
        np.add.at(c, h[sel] - h0, 1)
        with np.errstate(all="ignore"):
            out[nome] = np.where(c > 0, s / c, np.nan)            # media se due righe nella stessa ora
    out["h0"] = h0
    out["righe"] = int(len(a))
    out["righe_scartate_offerta"] = int((~ok).sum())
    out["minuti_diversi_da_zero"] = int(((a[:, 0] // 60000) % 60 != 0).sum())
    return out


def controlli_dati(D: dict) -> dict:
    u, h0 = D["u"], D["h0"]
    fuori = int((np.isfinite(u) & ((u < 0) | (u > 1.0001))).sum())
    ok_quota = float(1 - fuori / max(1, np.isfinite(u).sum()))
    per_anno = {}
    for anno in range(2019, 2025):
        a0, a1 = sc.giorno(anno, 1, 1) * 24 - h0, sc.giorno(anno + 1, 1, 1) * 24 - h0
        n = a1 - a0
        mancano = int(n - np.isfinite(u[a0:a1]).sum())
        per_anno[anno] = {"ore": int(n), "senza_dato": mancano, "quota": mancano / n, "non_misurabile": bool(mancano / n > 0.05)}
    return {"ore_con_u_fra_0_e_1.0001_quota": ok_quota, "ore_fuori": fuori, "per_anno": per_anno, "righe": D["righe"],
            "righe_scartate_offerta": D["righe_scartate_offerta"], "righe_con_minuti_diversi_da_zero": D["minuti_diversi_da_zero"],
            "u_max": float(np.nanmax(u)), "u_min": float(np.nanmin(u)), "ok": bool(ok_quota >= 0.99)}


def medie_giorno(x: np.ndarray, h0: int) -> tuple:
    """m(g): media delle ore del giorno g (NaN dove nessuna ora); indice = giorno dall'epoca di h0//24 in poi."""
    n = len(x) // 24
    b = x[:n * 24].reshape(n, 24)
    c = np.isfinite(b).sum(axis=1)
    with np.errstate(all="ignore"):
        mm = np.where(c > 0, np.nansum(b, axis=1) / np.maximum(c, 1), np.nan)
    return mm, c, h0 // 24


def z_lunedi(mg: np.ndarray, g0: int, lun: np.ndarray, min7: int = 5, min90: int = 80, min_sd: float = 0.001) -> tuple:
    """Z per ogni lunedi': u7 = media dei 7 giorni prima di d; mu e sd (n-1) dei 90 valori da d-97 a d-8. Fuori (NaN) se sd < 0,001
    o se mancano giorni (meno di 5 su 7 o 80 su 90: lettura mia, scritta nei risultati)."""
    Z = np.full(len(lun), np.nan)
    info = {"sd_sotto_soglia": 0, "giorni_mancanti_fuori": 0, "u7": np.full(len(lun), np.nan), "mu": np.full(len(lun), np.nan), "sd": np.full(len(lun), np.nan)}
    for k, d in enumerate(lun):
        d = int(d)
        w7 = mg[d - 7 - g0:d - g0]
        w90 = mg[d - 97 - g0:d - 8 - g0 + 1]                  # da d-97 a d-8 compresi: 90 giorni
        assert len(w7) == 7 and len(w90) == 90, (len(w7), len(w90))
        if np.isfinite(w7).sum() < min7 or np.isfinite(w90).sum() < min90:
            info["giorni_mancanti_fuori"] += 1
            continue
        u7, mu, sd = float(np.nanmean(w7)), float(np.nanmean(w90)), float(np.nanstd(w90, ddof=1))
        info["u7"][k], info["mu"][k], info["sd"][k] = u7, mu, sd
        if sd < min_sd or sd <= 0:
            info["sd_sotto_soglia"] += 1
            continue
        Z[k] = (u7 - mu) / sd
    return Z, info


# ----------------------------------------------------------------------------- Z della prova 235 (solo per il controllo di correlazione)
def z_bt(lun: np.ndarray) -> np.ndarray:
    """Z della 235 calcolata da me dalle sue regole (il suo codice non c'e' ancora): z(c) per BTC ed ETH, Z = media (o quella che c'e')."""
    H0 = 1614013200000 // 3600000
    nh = vault.ORA_FINE - H0
    zs = []
    for cop in ("tBTCUSD", "tETHUSD"):
        lat = {}
        for lato in ("long", "short"):
            arr = pickle.loads((DATI / f"{cop}_{lato}.pkl").read_bytes())
            v = np.full(nh, np.nan)
            hh = (arr[:, 0] // 3600000).astype(np.int64) - H0
            ok = (hh >= 0) & (hh < nh)
            v[hh[ok]] = arr[ok, 1]
            lat[lato] = v
        tot = lat["long"] + lat["short"]
        with np.errstate(all="ignore"):
            q = np.where(np.isfinite(tot) & (tot > 0), lat["short"] / tot, np.nan)
        mg, c, g0 = medie_giorno(np.concatenate([q, np.full((-len(q)) % 24, np.nan)]), H0)
        # i giorni: il primo giorno intero parte da H0 (non su un'ora 0); le 24 ore sono contate da H0 in poi (spostamento di poche ore, descrittivo)
        z = np.full(len(lun), np.nan)
        for k, d in enumerate(lun):
            d = int(d)
            if d - 97 - g0 < 0:
                continue
            w7, w90 = mg[d - 7 - g0:d - g0], mg[d - 97 - g0:d - 8 - g0 + 1]
            if np.isfinite(w7).sum() < 6 or np.isfinite(w90).sum() < 85:
                continue
            sd = np.nanstd(w90, ddof=1)
            if sd > 0:
                z[k] = (np.nanmean(w7) - np.nanmean(w90)) / sd
        zs.append(z)
    Z = np.where(np.isfinite(zs[0]) & np.isfinite(zs[1]), (zs[0] + zs[1]) / 2, np.where(np.isfinite(zs[0]), zs[0], zs[1]))
    return Z


# ----------------------------------------------------------------------------- pesi e conti
def pesi_f5(fb7: np.ndarray, U: np.ndarray, sig: np.ndarray) -> np.ndarray:
    ct = np.where(np.isfinite(sig) & U, -fb7, np.nan)
    W = vq.pesi_banda(ct, U, sig)
    return np.sign(W) * np.minimum(np.abs(W) * ESP, TETTO)


def corr(a, b) -> float:
    a, b = np.asarray(a, float), np.asarray(b, float)
    return float(np.corrcoef(a, b)[0, 1]) if a.std() > 0 and b.std() > 0 else float("nan")


def t_robusto(x) -> float:
    v = pd.Series(np.asarray(x, float)).dropna()
    n = len(v)
    if n < 5 or v.std() == 0:
        return float("nan")
    r = ast.rapporto_robusto(v, ast.RITARDI)
    return float(v.mean() / v.std() * np.sqrt(n * r))


def main() -> int:
    RIS.mkdir(exist_ok=True)
    out = {}
    D = carica_prestito()
    cd = controlli_dati(D)
    out["controlli_dati"] = cd
    reg("controlli_dati", {}, cd["righe"], {k: v for k, v in cd.items() if k != "per_anno"} | {"per_anno": cd["per_anno"]},
        "passato" if cd["ok"] else "FERMATA", "u fra 0 e 1,0001 nel 99% delle ore; quota di ore senza dato per anno")
    print("dati: ore con u valido fra 0 e 1,0001", f"{100*cd['ore_con_u_fra_0_e_1.0001_quota']:.3f}%",
          "ore senza dato per anno", {a: f"{100*v['quota']:.1f}%" for a, v in cd["per_anno"].items()},
          "non misurabili", [a for a, v in cd["per_anno"].items() if v["non_misurabile"]])
    if not cd["ok"]:
        (RIS / "risultati.json").write_text(json.dumps(out, indent=1, default=str), encoding="utf-8")
        print("FERMATA dal controllo dei dati")
        return 1

    pan = vault.pannello_sviluppo()
    ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)
    simboli, t0 = pan["simboli"], int(pan["t0"])
    assert int(ps["lunedi"][-1]) == ULTIMO_LUN and ULTIMO_LUN + 6 <= vault.GIORNO_FINE < ULTIMO_LUN + 13
    kF = int(np.searchsorted(ps["lunedi"], se.INIZIO))
    assert se.INIZIO == sc.giorno(2021, 1, 4) and int(ps["lunedi"][kF]) == se.INIZIO
    lun = ps["lunedi"][kF:]
    idx = lun - t0
    costo = sc.costi_moneta(simboli)
    sig = ot.sigma_30(pan, idx)
    fb7 = se.funding_7(pan, idx)
    R, F, U = ps["R"][kF:], ps["F"][kF:], ps["U"][kF:]
    jb, je = simboli.index("BTCUSDT"), simboli.index("ETHUSDT")
    sel = [jb, je]
    R2, F2, c2, s2 = R[:, sel], F[:, sel], costo[sel], [simboli[j] for j in sel]
    nw = len(lun)

    # ---- il segnale Z
    mg, cnt, g0 = medie_giorno(D["u"], D["h0"])
    Z, zi = z_lunedi(mg, g0, lun)
    Zf, zif = z_lunedi(medie_giorno(D["frr"], D["h0"])[0], g0, lun, min_sd=0.0)    # il tasso e' dell'ordine di 1e-6: la soglia 0,001 e' scritta per l'utilizzo
    giorni_senza = int((~np.isfinite(mg[sc.giorno(2020, 9, 28) - g0:])).sum())
    out["segnale"] = {"settimane": nw, "primo_lunedi": sc.data(int(lun[0])), "ultimo_lunedi": sc.data(int(lun[-1])), "Z_valide": int(np.isfinite(Z).sum()),
                      "fuori_sd_sotto_0.001": zi["sd_sotto_soglia"], "fuori_giorni_mancanti": zi["giorni_mancanti_fuori"],
                      "giorni_senza_nessun_dato_dal_2020-09-28": giorni_senza, "Z_media": float(np.nanmean(Z)), "Z_sd": float(np.nanstd(Z)),
                      "quota_Z_sotto_-1": float(np.nanmean(Z < -1)), "quota_Z_sopra_1": float(np.nanmean(Z > 1)), "sd_min": float(np.nanmin(zi["sd"])),
                      "sd_mediana": float(np.nanmedian(zi["sd"]))}
    pd.DataFrame({"lunedi": lun, "data": [sc.data(int(d)) for d in lun], "Z": Z, "u7": zi["u7"], "mu": zi["mu"], "sd": zi["sd"], "Z_frr": Zf}).to_csv(RIS / "z_settimane.csv", index=False)
    print("Z", out["segnale"])

    # ---- conti
    def conto2(W2: np.ndarray) -> pd.DataFrame:
        d = m.conto(W2, R2, F2, c2, lun, s2)
        d.index = lun
        return d

    def pos(Zv: np.ndarray, v: str) -> np.ndarray:
        on = np.isfinite(Zv) & ((Zv < -1) if v == "A" else (Zv > 1))
        W2 = np.zeros((nw, 2))
        W2[on] = 0.5 * (-1 if v == "C" else 1)
        return W2

    hold = conto2(np.full((nw, 2), 0.5))
    btc = pd.Series(R[:, jb], index=lun)
    # F5 (300%) e G1 sulle stesse settimane
    c = {"R": R, "F": F, "dec": lun, "costo": costo, "simboli": simboli}
    Wf5 = pesi_f5(fb7, U, sig)
    sf5 = m.conto(Wf5, R, F, costo, lun, simboli); sf5.index = lun
    ctl = m.controllo_veloce_spese(c, Wf5)
    reg("controllo_spese_veloci", {}, len(Wf5), {"differenza_max": ctl}, "passato" if ctl < 1e-9 else "ATTENZIONE")
    giorni = np.arange(int(lun[0]), ULTIMO_LUN + 7, dtype=np.int64)
    ig = giorni - t0
    cg = {"R": sc.rendimenti(pan)[ig], "F": np.nan_to_num(pan["funding"][ig]), "dec": giorni, "costo": costo, "simboli": simboli}
    Ug = g1.universo_del_giorno(giorni, ps["lunedi"], ps["U"])
    Wg = m.pesi(-se.funding_7(pan, ig), Ug, ot.sigma_30(pan, ig))
    dgg = m.conto(Wg, cg["R"], cg["F"], costo, giorni, simboli); dgg.index = giorni
    sg1 = g1.per_settimana(dgg, giorni).reindex(lun).fillna(0.0)
    for nome, s in (("F5", sf5), ("G1", sg1), ("tenuti_BTC_ETH", hold)):
        vault.controlla_serie(s, "settimane"); s.to_csv(RIS / f"settimane_{nome}.csv.gz")
    mb = {"F5": m.misure(sf5, btc), "G1": m.misure(sg1, btc), "tenuti_BTC_ETH": m.misure(hold, btc)}
    ref = m2.comp_ref(sf5["netto"], btc)
    print("F5 300%", f"Sharpe {mb['F5']['sharpe']:.2f} annuo {100*mb['F5']['annuo']:+.1f}% disc {100*mb['F5']['discesa_max']:.1f}% | G1 {mb['G1']['sharpe']:.2f}"
          f" | 50/50 tenuti Sharpe {mb['tenuti_BTC_ETH']['sharpe']:.2f} annuo {100*mb['tenuti_BTC_ETH']['annuo']:+.1f}% disc {100*mb['tenuti_BTC_ETH']['discesa_max']:.1f}%")
    reg("F5", {"esposizione": 3.0, "tetto": TETTO, "settimane": nw}, nw, {k: mb["F5"][k] for k in ("sharpe", "annuo", "discesa_max")}, "calcolata", "riferimento")
    reg("tenuti_BTC_ETH", {"pesi": "50/50"}, nw, {k: mb["tenuti_BTC_ETH"][k] for k in ("sharpe", "annuo", "discesa_max")}, "calcolata", "riferimento")

    zbt = z_bt(lun)
    mercato_medio = float(hold["netto"].mean())
    res, ser = {}, {}
    for v in ("A", "B", "C"):
        try:
            W2 = pos(Z, v)
            d = conto2(W2)
            vault.controlla_serie(d, "settimane"); d.to_csv(RIS / f"settimane_{v}.csv.gz")
            ser[v] = d
            mi = m.misure(d, btc)
            on = np.abs(W2).sum(axis=1) > 0
            date = pd.to_datetime(lun * 86400, unit="s")
            mi["settimane_in_posizione"], mi["quota_in_posizione"] = int(on.sum()), float(on.mean())
            mi["settimane_in_posizione_per_anno"] = {int(a): int(on[date.year == a].sum()) for a in sorted(set(date.year))}
            mi["corr_F5"], mi["corr_G1"] = corr(d["netto"], sf5["netto"]), corr(d["netto"], sg1["netto"])
            mi["corr_tenuti_BTC_ETH"] = corr(d["netto"], hold["netto"])
            ix = np.isfinite(zbt) & np.isfinite(Z)
            mi["corr_Z_con_Z_BT"], mi["corr_Z_BT_settimane"] = corr(Z[ix], zbt[ix]), int(ix.sum())
            mi["discesa_tenuti"] = mb["tenuti_BTC_ETH"]["discesa_max"]
            if v != "C":
                ecc = d["netto"] - on.mean() * mercato_medio
                mi["a_mercato_fermo"] = {"media_sett": float(ecc.mean()), "annuo": float(ecc.mean() * 52), "t_robusto": t_robusto(ecc)}
            else:
                mi["a_mercato_fermo"] = {"rendimento_annuo": mi["annuo"], "corr_con_tenuti": mi["corr_tenuti_BTC_ETH"]}
            cm = {}
            for q in (0.10, 0.20, 0.30):
                mix = (1 - q) * sf5["netto"] + q * d["netto"]
                x_ = {"sharpe": m.sh(mix), "discesa": m.disc(mix), "sharpe_F5": m.sh(sf5["netto"]), "discesa_F5": m.disc(sf5["netto"]),
                      "sharpe_rif_btc": m.sh(ref), "discesa_rif_btc": m.disc(ref)}
                x_["passa"] = bool(x_["sharpe"] > x_["sharpe_F5"] and x_["sharpe"] > x_["sharpe_rif_btc"] and x_["discesa"] >= x_["discesa_F5"] - 0.05
                                   and x_["discesa"] >= x_["discesa_rif_btc"] - 0.05)
                cm[str(q)] = x_
            mi["compagne"] = cm
            # cancello 0
            mi["cancello0"] = {"si_ferma": bool(mi["corr_F5"] > 0.30 or mi["corr_G1"] > 0.30), "corr_F5": mi["corr_F5"], "corr_G1": mi["corr_G1"],
                               "contrario_di_F5": bool(v == "C" and mi["corr_F5"] < -0.30), "stessa_informazione_di_BT": bool(abs(mi["corr_Z_con_Z_BT"]) > 0.7)
                               if np.isfinite(mi["corr_Z_con_Z_BT"]) else None, "vale_solo_condizione_2": bool(mi["corr_tenuti_BTC_ETH"] > 0.85)}
            res[v] = mi
            reg(f"{v}_cancello0", {**VARIANTI[v]}, nw, mi["cancello0"], "FERMATA" if mi["cancello0"]["si_ferma"] else "passato")
            reg(v, {**VARIANTI[v], "pesi": "50/50 BTC ETH leva 1"}, nw,
                {k: mi[k] for k in ("sharpe", "annuo", "discesa_max", "composto_annuo", "corr_F5", "corr_G1", "spese_annue", "funding_annuo", "giro_medio",
                                    "settimane_in_posizione")}, "calcolata")
            print(v, f"in posizione {mi['settimane_in_posizione']}/{nw} Sharpe {mi['sharpe']:.2f} annuo {100*mi['annuo']:+.1f}% disc {100*mi['discesa_max']:.1f}% "
                  f"anni {({a: round(100*x, 1) for a, x in mi['per_anno'].items()})} corrF5 {mi['corr_F5']:.2f} corrG1 {mi['corr_G1']:.2f} "
                  f"tenuti {mi['corr_tenuti_BTC_ETH']:.2f} ZBT {mi['corr_Z_con_Z_BT']:.2f} {'STOP' if mi['cancello0']['si_ferma'] else 'ok'}")
        except Exception as e:  # noqa: BLE001
            reg(v, VARIANTI[v], 0, {"errore": repr(e)}, "fallita", traceback.format_exc()[-400:])
            raise

    # ---- controllo veloce (2 colonne) contro il conto intero
    W_int = np.zeros((nw, len(simboli)))
    W_int[:, sel] = pos(Z, "A")
    dfull = m.conto(W_int, R, F, costo, lun, simboli)
    diff = float(np.abs(dfull["netto"].to_numpy() - ser["A"]["netto"].to_numpy()).max())
    reg("controllo_2_colonne", {}, nw, {"differenza_max": diff}, "passato" if diff < 1e-12 else "ATTENZIONE")
    out["controllo_2_colonne"] = diff

    # ---- controllo mescolato (Z mescolato fra le settimane, 1000 volte, semi 501+i)
    validi = np.flatnonzero(np.isfinite(Z))
    for v in ("A", "B", "C"):
        rend, shs = [], []
        for i in range(GIRI):
            rng = np.random.default_rng(SEME_MESC + i)
            Zm = np.full(nw, np.nan)
            Zm[validi] = Z[rng.permutation(validi)]
            dm = conto2(pos(Zm, v))
            rend.append(float(dm["netto"].mean() * 52)); shs.append(m.sh(dm["netto"]))
        p95 = float(np.percentile(rend, 95))
        res[v]["mescolato"] = {"p95_annuo": p95, "mediana_annuo": float(np.median(rend)), "p95_sharpe": float(np.percentile(shs, 95)),
                               "percentile_della_variante": float((np.array(rend) < res[v]["annuo"]).mean() * 100), "reale_annuo": res[v]["annuo"],
                               "sopra_p95": bool(res[v]["annuo"] > p95)}
        prove.registra(ID, f"{v}_mescolato", {"giri": GIRI, "semi": f"{SEME_MESC}+i"}, "settimana", GIRI, res[v]["mescolato"], "controllo", seme=f"{SEME_MESC}+i")
        print(v, "mescolato", {k: (round(x, 3) if isinstance(x, float) else x) for k, x in res[v]["mescolato"].items()})

    # ---- controllo aggiunto: Z con il tasso FRR (descrittivo)
    ix = np.isfinite(Z) & np.isfinite(Zf)
    opposti = float(np.mean(np.sign(Z[ix]) != np.sign(Zf[ix])))
    fr = {"corr_Z_utilizzo_Z_frr": corr(Z[ix], Zf[ix]), "quota_settimane_segno_opposto": opposti, "settimane": int(ix.sum())}
    for v in ("A", "B", "C"):
        dfr = conto2(pos(Zf, v))
        fr[v] = {"sharpe": m.sh(dfr["netto"]), "annuo": float(dfr["netto"].mean() * 52), "settimane_in_posizione": int((np.abs(pos(Zf, v)).sum(1) > 0).sum())}
    out["controllo_frr"] = fr
    reg("controllo_FRR", {"segnale": "Z con il tasso FRR (posizione 3)"}, int(ix.sum()), fr, "descrittivo",
        "se tasso e utilizzo dicono cose opposte si scrive: " + ("OPPOSTI" if fr["corr_Z_utilizzo_Z_frr"] < 0 else "stesso verso"))
    print("FRR", {k: (round(x, 3) if isinstance(x, float) else x) for k, x in fr.items() if k in ("corr_Z_utilizzo_Z_frr", "quota_settimane_segno_opposto")},
          {v: round(fr[v]["sharpe"], 2) for v in "ABC"})

    # ---- esame in vigore e punti
    vive = [v for v in ("A", "B", "C") if not res[v]["cancello0"]["si_ferma"]]
    sm, soli = ast.mazzo(None)
    sm = {k: x[x.index <= ULTIMO_LUN] for k, x in sm.items()}
    nuove = {f"236 {v}": ser[v]["netto"] for v in ("A", "B", "C")}
    ex = ast.esame(nuove, {k: None for k in nuove}, base=(sm, soli))
    for v in ("A", "B", "C"):
        e = ex["candidate"][f"236 {v}"]
        mi = res[v]
        mi["esame"] = {k: e["in_vigore"][k] for k in ("esito", "probabilita", "t", "settimane_efficaci", "ogni_anno_positivo", "per_anno")}
        mi["esame"]["gruppo"] = e["gruppo"]
        mi["esame_non_ufficiale"] = {k: (e.get("non_ufficiali", {}) or {}).get(k) for k in ("regola_fino_al_27_novembre",)}
        anni = mi["per_anno"]
        anni_ok = all(anni[a] > 0 and mi["settimane_in_posizione_per_anno"].get(a, 0) >= 8 for a in (2021, 2022, 2023, 2024))
        mi["anni_positivi_con_8_settimane"] = bool(anni_ok)
        cond1 = bool(mi["esame"]["esito"] == "PROMETTENTE" and anni_ok and mi["annuo"] > 0)
        mf = mi["a_mercato_fermo"]
        cond2 = bool(mf["annuo"] > 0 and mf["t_robusto"] >= 2) if v != "C" else bool(mi["annuo"] > 0 and mi["corr_tenuti_BTC_ETH"] < 0)
        cond3 = bool(0.12 <= mi["quota_in_posizione"] <= 0.80 and mi["settimane_in_posizione"] >= 25)
        cond4 = bool(mi["discesa_max"] > mi["discesa_tenuti"])          # discesa (negativa) meno profonda dei tenuti
        cond5 = bool(mi["mescolato"]["sopra_p95"])
        cond6 = bool(mi["compagne"]["0.2"]["passa"])
        mi["punti"] = {"1_esame_ogni_anno": cond1, "2_a_mercato_fermo": cond2, "3_settimane_12_80_e_25": cond3, "4_discesa_minore_dei_tenuti": cond4,
                       "5_sopra_p95_mescolato": cond5, "6_compagne_20": cond6, "cancello0_passato": not mi["cancello0"]["si_ferma"]}
        mi["promettente"] = bool(all(mi["punti"].values()))
        print(v, "esame", mi["esame"]["esito"], f"p {mi['esame']['probabilita']:.2f} t {mi['esame']['t']:.2f} eff {mi['esame']['settimane_efficaci']}",
              {k: bool(x) for k, x in mi["punti"].items()}, "PROMETTENTE" if mi["promettente"] else "non promettente")
        reg(f"{v}_esame", {}, 0, {"esame": mi["esame"], "punti": mi["punti"], "a_mercato_fermo": mf}, "promettente" if mi["promettente"] else "non_promettente")
    out.update({"riferimenti": mb, "varianti": res, "controllo_spese": ctl})
    (RIS / "risultati.json").write_text(json.dumps(out, indent=1, default=str), encoding="utf-8")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except SystemExit:
        raise
    except Exception:  # noqa: BLE001
        reg("errore", {}, 0, {"errore": traceback.format_exc()[-200:]}, "fallita", traceback.format_exc()[-400:])
        raise
