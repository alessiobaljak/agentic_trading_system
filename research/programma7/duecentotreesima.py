"""Prova 203 (DUECENTOTREESIMA.md): il giorno della settimana che la moneta ripete, ogni giorno (idea 25 riaperta).

Segnale del giorno d: media dei rendimenti (chiusura/apertura-1) dei 26 giorni d-7..d-182 con lo stesso giorno della settimana (almeno 20 validi);
A grezzo, B meno la media dell'universo di quel giorno. Entrata nel 20% piu' alto/basso, uscita oltre il 40%, pesi di F5 (inverso della volatilita' a
30 giorni, lato 100%). Dall'apertura di d a quella di d+1, ordini a mercato. Solo sviluppo (fino al 31 dicembre 2024, research/VAULT.md).

Uso: python3 -m research.programma7.duecentotreesima [cancello|prova]
"""
from __future__ import annotations

import json
import math
import sys
import time
import traceback
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma6 import asticella as ast
from research.programma6 import ottava as ot
from research.programma6 import seconda as sc
from research.programma6 import sesta as se
from research.programma6 import terza as te
from research.programma6 import ventiquattresima as vq
from research.programma6.motore import MAKER, TAKER
from research.programma5.strumenti import motore5 as m5
from research.src import prove, vault

QUI = Path(__file__).parent
RIS = QUI / "risultati_duecentotreesima"
ID = "duecentotreesima"
SEME = 203
FINESTRA, MIN_VALIDI, MIN_MONETE = 26, 20, 40
LIMITE_SPESE = 0.40            # 40 punti l'anno
COMM_STIMA = 0.0007            # 0,07% del cancello


def conv(o):
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating,)):
        return float(o)
    if isinstance(o, (np.bool_,)):
        return bool(o)
    if isinstance(o, np.ndarray):
        return o.tolist()
    return str(o)


def contesto() -> dict:
    pan = vault.pannello_sviluppo()
    U = sc.universo(pan, 100)
    C, O = pan["close"], pan["open"]
    T, S = C.shape
    with np.errstate(all="ignore"):
        R = C / O - 1
    R = np.where(np.isfinite(R), R, np.nan)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        rbar = np.array([np.nanmean(R[t, U[t]]) if U[t].any() else np.nan for t in range(T)])
    sig = ot.sigma_30(pan, np.arange(T))
    return {"pan": pan, "U": U, "R": R, "rbar": rbar, "sig": sig, "T": T, "S": S}


def segnali(c: dict) -> dict:
    """Segnale A e B (T x S) del giorno d con i soli dati fino a d-7; NaN dove i validi sono meno di 20."""
    R, rbar, T, S = c["R"], c["rbar"], c["T"], c["S"]
    A = np.full((T, S), np.nan)
    B = np.full((T, S), np.nan)
    lag = 7 * np.arange(1, FINESTRA + 1)
    Rc = R - rbar[:, None]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        for d in range(7 * FINESTRA, T):
            ix = d - lag
            for out, M in ((A, R), (B, Rc)):
                x = M[ix]
                ok = np.isfinite(x).sum(axis=0) >= MIN_VALIDI
                out[d] = np.where(ok, np.nanmean(x, axis=0), np.nan)
    return {"A": A, "B": B}


def liste(c: dict, sg: np.ndarray):
    """Pesi per ogni giorno di tenuta (T x S) e quante monete hanno il segnale; giorni con meno di 40 monete saltano."""
    pan, U, sig, T, S = c["pan"], c["U"], c["sig"], c["T"], c["S"]
    ok = U & np.isfinite(sg) & np.isfinite(sig) & (sig > 0) & np.isfinite(pan["open"])
    n = ok.sum(axis=1)
    salta = n < MIN_MONETE
    ct = np.where(ok & ~salta[:, None], sg, np.nan)
    Wh = vq.pesi_banda(ct, ok & ~salta[:, None], sig)
    W = np.zeros((T, S))
    W[:-1] = Wh[1:]              # il peso del giorno h sta nella riga h-1 (motore: W[h-1] * r[h])
    return Wh, W, n, salta


def conto(c: dict, W: np.ndarray, costo=None) -> pd.DataFrame:
    pan = c["pan"]
    if costo is None:
        return sc.portafoglio(pan, W)
    r = sc.rendimenti(pan)
    lordo, spese, fund, giro = sc._portafoglio(np.ascontiguousarray(W), np.ascontiguousarray(r), np.ascontiguousarray(pan["funding"]), costo)
    df = pd.DataFrame({"lordo": lordo, "spese": spese, "funding": fund, "giro": giro}, index=np.arange(W.shape[0]) + pan["t0"])
    df["netto"] = df["lordo"] - df["spese"] - df["funding"]
    return df


def f5_pesi(c: dict) -> tuple:
    """F5 (-funding dei 7 giorni, banda 20/40, lunedi') sul pannello di sviluppo: pesi per lunedi' e giorno -> riga del lunedi' valido."""
    pan, U, sig = c["pan"], c["U"], c["sig"]
    lun = te.settimane(pan)
    lun = lun[lun + 7 <= c["T"]]
    ct = np.where(np.isfinite(sig[lun]), -se.funding_7(pan, lun), np.nan)
    W5 = vq.pesi_banda(ct, U[lun], sig[lun])
    # per ogni giorno: indice della settimana F5 che lo tiene (lunedi' <= giorno < lunedi'+7)
    k = np.full(c["T"], -1)
    for i, m in enumerate(lun):
        k[m:m + 7] = i
    return lun, W5, k


def rango_medio(a, b, righe):
    out = []
    for d in righe:
        x, y = a[d], b[d]
        ok = np.isfinite(x) & np.isfinite(y)
        if ok.sum() >= 20:
            out.append(pd.Series(x[ok]).rank().corr(pd.Series(y[ok]).rank()))
    return float(np.nanmean(out)) if out else float("nan")


def cancello() -> dict:
    t0 = time.time()
    RIS.mkdir(parents=True, exist_ok=True)
    c = contesto()
    sg = segnali(c)
    pan, T, S = c["pan"], c["T"], c["S"]
    lun5, W5, k5 = f5_pesi(c)
    ft = np.vstack([np.zeros((1, S)), np.cumsum(pan["funding"], axis=0)])
    f7 = np.full((T, S), np.nan)
    for d in range(7, T):
        f7[d] = np.round(ft[d] - ft[d - 7], 12)
    f5s = np.where(np.isfinite(c["sig"]), -f7, np.nan)
    C = pan["close"]
    with np.errstate(all="ignore"):
        r_ieri = np.vstack([np.full((1, S), np.nan), (C / pan["open"] - 1)[:-1]])
    mom7 = np.full((T, S), np.nan)
    with np.errstate(all="ignore"):
        mom7[8:] = C[7:-1] / C[:-8] - 1                      # chiusura di d-1 su chiusura di d-8
    out = {"minimo_monete": MIN_MONETE, "varianti": {}}
    for nome in ("A", "B"):
        Wh, W, n, salta = liste(c, sg[nome])
        primo = int(np.flatnonzero(~salta & (n >= MIN_MONETE) & (np.abs(Wh).sum(axis=1) > 0))[0])
        # primo lunedi' dal primo giorno con lista
        giorni = np.arange(T) + pan["t0"]
        lunedi_ok = np.flatnonzero((giorni + 3) % 7 == 0)
        primo_lun = int(lunedi_ok[lunedi_ok >= primo][0])
        att = np.arange(primo_lun, T)
        df = conto(c, W)
        d = df.iloc[att]
        giro = d["giro"].to_numpy()
        spese_cancello = float(giro.mean() * COMM_STIMA * 365)
        # contro F5
        quote_tutti, quote_lun, opp_tutti = [], [], []
        for dd in att:
            i = k5[dd]
            if i < 0:
                continue
            a, f = Wh[dd], W5[i]
            na = int((a != 0).sum())
            if na == 0:
                continue
            stesso = int(((a != 0) & (np.sign(a) == np.sign(f))).sum()) / na
            opp = int(((a != 0) & (f != 0) & (np.sign(a) != np.sign(f))).sum()) / na
            quote_tutti.append(stesso)
            opp_tutti.append(opp)
            if (giorni[dd] + 3) % 7 == 0:
                quote_lun.append(stesso)
        lunedi_righe = [dd for dd in att if (giorni[dd] + 3) % 7 == 0]
        out["varianti"][nome] = {
            "primo_giorno_con_lista": sc.data(int(giorni[primo])), "primo_lunedi": sc.data(int(giorni[primo_lun])),
            "giorni_attivi": int(len(att)), "giorni_saltati_dopo_il_primo": int(salta[att].sum()),
            "giorni_saltati_prima_del_primo": int(salta[:primo_lun].sum()),
            "monete_con_segnale": {"min": int(n[att].min()), "mediana": float(np.median(n[att])), "max": int(n[att].max())},
            "giro_mediana": float(np.median(giro)), "giro_medio": float(giro.mean()), "spese_stimate_solo_giro_annue": spese_cancello,
            "spese_stimate_con_mediana_annue": float(np.median(giro) * COMM_STIMA * 365),
            "ferma_per_giro": bool(spese_cancello > LIMITE_SPESE),
            "quota_stesso_lato_F5_tutti_i_giorni": float(np.mean(quote_tutti)), "quota_stesso_lato_F5_lunedi": float(np.mean(quote_lun)),
            "quota_lato_opposto_F5_tutti_i_giorni": float(np.mean(opp_tutti)),
            "rango_con_F5_tutti_i_giorni": rango_medio(sg[nome], f5s, att), "rango_con_F5_lunedi": rango_medio(sg[nome], f5s, lunedi_righe),
            "rango_con_rendimento_di_ieri": rango_medio(sg[nome], r_ieri, att), "rango_con_momento_7_giorni": rango_medio(sg[nome], mom7, att),
        }
        v = out["varianti"][nome]
        v["ferma_per_F5"] = bool(v["quota_stesso_lato_F5_tutti_i_giorni"] > 0.40 or v["quota_stesso_lato_F5_lunedi"] > 0.40
                                 or abs(v["rango_con_F5_tutti_i_giorni"]) > 0.5 or abs(v["rango_con_F5_lunedi"]) > 0.5)
        v["contrario_di_F5"] = bool(min(v["rango_con_F5_tutti_i_giorni"], v["rango_con_F5_lunedi"]) < -0.3)
        v["ferma"] = bool(v["ferma_per_giro"] or v["ferma_per_F5"])
        v["segnali_4_sopra_0_5"] = {k: v[k] for k in ("rango_con_rendimento_di_ieri", "rango_con_momento_7_giorni") if abs(v[k]) > 0.5}
    (RIS / "cancello0.json").write_text(json.dumps(out, indent=1, default=conv))
    for nome, v in out["varianti"].items():
        print(f"[{nome}] da {v['primo_lunedi']} giorni {v['giorni_attivi']} saltati {v['giorni_saltati_dopo_il_primo']} monete {v['monete_con_segnale']} giro med {v['giro_medio']:.2f}/mediana {v['giro_mediana']:.2f} "
              f"spese~{v['spese_stimate_solo_giro_annue']:.3f} F5 lato {v['quota_stesso_lato_F5_tutti_i_giorni']:.2f}/{v['quota_stesso_lato_F5_lunedi']:.2f} rango {v['rango_con_F5_tutti_i_giorni']:+.2f}/{v['rango_con_F5_lunedi']:+.2f} "
              f"ieri {v['rango_con_rendimento_di_ieri']:+.2f} mom7 {v['rango_con_momento_7_giorni']:+.2f} ferma {v['ferma']}")
    print(f"[cancello] {time.time() - t0:.0f}s")
    return out


def composto_senza(x, i):
    return float(np.prod(np.delete(1 + x, i)) - 1)


def prova() -> int:
    t0, cm = time.time(), prove._commit()
    RIS.mkdir(parents=True, exist_ok=True)
    cg = json.loads((RIS / "cancello0.json").read_text())
    scala = "giornaliera (apertura a apertura), ordini a mercato, serie settimanale = somma dei giorni (lunedi'), sviluppo fino al 31 dicembre 2024"
    par_c = {"finestra_settimane": FINESTRA, "min_validi": MIN_VALIDI, "min_monete": MIN_MONETE, "quinti": "entrata 20%, uscita oltre 40% (come F5)",
             "pesi": "inverso volatilita 30 giorni, lato 100%", "esposizione": "200%", "spese": "mercato 0,05% + scarto", "universo": 100}
    par = {"A": par_c | {"segnale": "media dei 26 rendimenti dello stesso giorno della settimana, grezzo"},
           "B": par_c | {"segnale": "media dei 26 (rendimento meno media dell'universo di quel giorno)"}}
    if any(v["ferma"] for v in cg["varianti"].values()):
        for nome, v in cg["varianti"].items():
            prove.registra(ID, nome, par[nome], scala, 0, {"giro_medio": v["giro_medio"], "spese_stimate_solo_giro_annue": v["spese_stimate_solo_giro_annue"],
                           "quota_F5": v["quota_stesso_lato_F5_tutti_i_giorni"], "rango_F5": v["rango_con_F5_tutti_i_giorni"]},
                           "FERMATA DAL CANCELLO 0 (nessun rendimento calcolato)" if v["ferma"] else "non eseguita: l'altra variante ha fermato il cancello",
                           note="regole b75b8d9; cancello 0 prima di ogni rendimento", seme=SEME, commit=cm)
        print("Cancello 0 fermo: nessun calcolo dei rendimenti.")
        return 2
    c = contesto()
    sg = segnali(c)
    pan, T = c["pan"], c["T"]
    giorni = np.arange(T) + pan["t0"]
    costo_m = sc.costi_moneta(pan["simboli"])
    costo_l = np.array([MAKER + m5.scarto(s) for s in pan["simboli"]])
    jb = pan["simboli"].index("BTCUSDT")
    rr = sc.rendimenti(pan)
    ultimo_lun = vault.GIORNO_FINE - 6
    sett, ris, giornalieri = {}, {}, {}
    for nome in ("A", "B"):
        tv = time.time()
        try:
            Wh, W, n, salta = liste(c, sg[nome])
            primo = int(np.flatnonzero(np.abs(Wh).sum(axis=1) > 0)[0])
            lun_ok = np.flatnonzero((giorni + 3) % 7 == 0)
            primo_lun = int(lun_ok[lun_ok >= primo][0])
            df = conto(c, W)
            dl = conto(c, W, costo_l)
            df = df.iloc[primo_lun:]
            dl = dl.iloc[primo_lun:]
            lun = ast._lunedi(df.index.to_numpy())
            w = df.groupby(lun).agg({"lordo": "sum", "spese": "sum", "funding": "sum", "netto": "sum", "giro": "sum"})
            w = w[w.index <= ultimo_lun]
            wl = dl.groupby(lun)["netto"].sum()
            wl = wl[wl.index <= ultimo_lun]
            assert (df.index.max() <= vault.GIORNO_FINE)
            x = w["netto"]
            vault.controlla_serie(x, "settimane")
            v = x.to_numpy()
            nsett = len(v)
            anni_tot = nsett * 7 / 365.25
            sd = v.std(ddof=1)
            eq = np.cumprod(1 + v)
            i_max = int(np.argmax(v))
            anno = pd.to_datetime(x.index.to_numpy() * 86400, unit="s").year.to_numpy()
            comp = ast.per_anno_composto(x)
            # beta sul Bitcoin (settimane: composto dei rendimenti giornalieri del bitcoin)
            gb = pd.Series(rr[:, jb], index=giorni).loc[df.index]
            btc = (1 + gb).groupby(lun).prod().loc[x.index] - 1
            bb = np.polyfit(btc.to_numpy(), v, 1)
            dn = df["netto"].to_numpy()
            sdg = dn.std(ddof=1)
            gsett = pd.to_datetime(df.index.to_numpy() * 86400, unit="s").dayofweek
            per_giorno = {["lun", "mar", "mer", "gio", "ven", "sab", "dom"][k]: float(dn[gsett == k].mean() * 365 / 7 * 7) for k in range(7)}
            ann_l = float(np.prod(1 + wl.to_numpy()) ** (1 / anni_tot) - 1)
            m = {"settimane": int(nsett), "primo_lunedi": sc.data(int(x.index[0])), "ultimo_lunedi": sc.data(int(x.index[-1])),
                 "giorni": int(len(df)), "rendimento_composto": float(eq[-1] - 1), "annuo_composto": float(eq[-1] ** (1 / anni_tot) - 1),
                 "discesa_max": float((eq / np.maximum.accumulate(eq) - 1).min()), "sharpe_52": float(v.mean() / sd * math.sqrt(52)),
                 "sharpe_365_giornaliero": float(dn.mean() / sdg * math.sqrt(365)),
                 "per_anno_composto": comp, "anni_positivi": f"{sum(q > 0 for q in comp.values())}/{len(comp)}",
                 "spese_annue": float(df["spese"].mean() * 365), "funding_annuo": float(df["funding"].mean() * 365), "lordo_annuo": float(df["lordo"].mean() * 365),
                 "giro_medio_giorno": float(df["giro"].mean()), "costo_medio_per_unita_di_giro": float(df["spese"].sum() / df["giro"].sum()),
                 "spese_per_anno": {int(a): float(q * 52) for a, q in w["spese"].groupby(anno).mean().items()},
                 "giro_per_anno_giorno": {int(a): float(q / 7) for a, q in w["giro"].groupby(anno).mean().items()},
                 "composto_senza_settimana_migliore": composto_senza(v, i_max), "settimana_migliore": sc.data(int(x.index[i_max])),
                 "composto_senza_2021": float(np.prod(1 + v[anno != 2021]) - 1), "beta_btc": float(bb[0]), "extra_btc_annuo": float(bb[1] * 52),
                 "conto_limite_informazione": {"annuo_composto": ann_l, "composto": float(np.prod(1 + wl.to_numpy()) - 1), "spese_annue": float(dl["spese"].mean() * 365)},
                 "netto_per_giorno_della_settimana_annualizzato": per_giorno}
            sett[nome], ris[nome] = x, m
            giornalieri[nome] = df
            w.assign(netto_limite=wl).to_csv(RIS / f"settimane_{nome}.csv.gz")
            print(f"[{nome}] {time.time() - tv:.0f}s composto {m['rendimento_composto']:+.3f} annuo {m['annuo_composto']:+.3f} spese {m['spese_annue']:.3f} discesa {m['discesa_max']:.3f} sharpe {m['sharpe_52']:.2f}", flush=True)
        except Exception as e:  # noqa: BLE001
            prove.registra(ID, nome, par[nome], scala, 0, {"errore": repr(e)}, "ERRORE", note=traceback.format_exc()[-400:], seme=SEME, commit=cm)
            print(f"[{nome}] ERRORE {e!r}", flush=True)
            raise
    # correlazioni con F5, G1, M3 (settimane in comune, solo fino al 31/12/2024)
    rif = {"F5": ast.settimanale("risultati_ventiquattresima/settimane_F5.csv.gz"), "G1": pd.read_csv(ast.QUI.parent / "programma7" / "risultati_prima" / "settimane_G1.csv.gz", index_col=0)["netto"],
           "M3": ast.settimanale("risultati_sedicesima/giorni_M3.csv.gz")}
    for nome in ("A", "B"):
        for k, s in rif.items():
            s = s[s.index <= ultimo_lun]
            j = sett[nome].index.intersection(s.index)
            ris[nome][f"corr_{k}"] = float(np.corrcoef(sett[nome].loc[j], s.loc[j])[0, 1])
            ris[nome][f"corr_{k}_settimane"] = int(len(j))
    for nome in ("A", "B"):
        sett[nome].rename("netto").to_frame().join(pd.read_csv(RIS / f"settimane_{nome}.csv.gz", index_col=0).drop(columns="netto")).to_csv(RIS / f"settimane_{nome}.csv.gz")
    serie_m, soli = ast.mazzo(None)
    serie_m = {n: s[s.index <= ultimo_lun] for n, s in serie_m.items()}
    nuove = {f"203 SG-{k}": sett[k] for k in ("A", "B")}
    mis = {f"203 SG-{k}": {**te.numeri_settimana(sett[k]), "annuo": ris[k]["annuo_composto"], "per_anno": ris[k]["per_anno_composto"]} for k in ("A", "B")}
    ex = ast.esame(nuove, mis, base=(serie_m, soli))
    (RIS / "esame.json").write_text(json.dumps({k: v for k, v in ex.items() if k != "gruppi"}, indent=1, default=conv))
    esiti = {}
    for nome in ("A", "B"):
        m = ris[nome]
        iv = ex["candidate"][f"203 SG-{nome}"]["in_vigore"]
        m["esame"] = {k: iv[k] for k in ("esito", "probabilita", "t", "settimane_efficaci", "ogni_anno_positivo", "per_anno")}
        m["esame"]["regola_prima_27_novembre"] = ex["candidate"][f"203 SG-{nome}"]["non_ufficiali"]["regola_fino_al_27_novembre"]["esito"]
        m["esame"]["gruppo"] = ex["candidate"][f"203 SG-{nome}"]["gruppo"]
        cond = {"esame_in_vigore_promettente": iv["esito"] == "PROMETTENTE", "corr_F5_sotto_0_3": bool(abs(m["corr_F5"]) < 0.3),
                "regge_senza_settimana_migliore": bool(m["composto_senza_settimana_migliore"] > 0)}
        m["condizioni"] = cond
        m["promettente"] = bool(all(cond.values()))
        esiti[nome] = "promettente" if m["promettente"] else "non promettente"
    for nome in ("A", "B"):
        m = ris[nome]
        mr = {k: m[k] for k in ("rendimento_composto", "annuo_composto", "discesa_max", "sharpe_52", "sharpe_365_giornaliero", "spese_annue", "funding_annuo",
                                "giro_medio_giorno", "composto_senza_settimana_migliore", "composto_senza_2021", "corr_F5", "corr_G1", "corr_M3", "beta_btc")} \
            | {"per_anno_composto": m["per_anno_composto"], "esame": {k: m["esame"][k] for k in ("esito", "probabilita", "t")}, "conto_limite": m["conto_limite_informazione"]["annuo_composto"]}
        prove.registra(ID, nome, par[nome], scala, m["settimane"], mr, m["esame"]["esito"] + "; " + esiti[nome],
                       note="regole b75b8d9; cancello 0 passato; costi del motore ufficiale; codice non committato", seme=SEME, commit=cm)
    (RIS / "risultati.json").write_text(json.dumps({"commit": cm, "misure": ris, "esiti": esiti}, indent=1, default=conv))
    for nome in ("A", "B"):
        m = ris[nome]
        e = m["esame"]
        print(f"{nome} {esiti[nome]} comp {m['rendimento_composto']:+.3f} annuo {m['annuo_composto']:+.3f} spese {m['spese_annue']:.3f} sharpe {m['sharpe_52']:.2f} disc {m['discesa_max']:.3f} "
              f"t {e['t']:.2f} p {e['probabilita']:.2f} {e['esito']} anni {m['anni_positivi']} corrF5 {m['corr_F5']:+.2f} senza-migliore {m['composto_senza_settimana_migliore']:+.3f}")
    print(f"[fatto] {time.time() - t0:.0f}s")
    return 0


if __name__ == "__main__":
    modo = sys.argv[1] if len(sys.argv) > 1 else "cancello"
    if modo == "cancello":
        cancello()
        sys.exit(0)
    sys.exit(prova())
