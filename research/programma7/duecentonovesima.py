"""Prova 209 (DUECENTONOVESIMA.md): Bitcoin ed Ether in acquisto con la quantita' dalla volatilita'; miscela 75/25 con F5 (come la 205).
Solo sviluppo (fino al 31 dicembre 2024). Uso (dalla radice del repo):  python3 -m research.programma7.duecentonovesima
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma5.strumenti import motore5 as m5
from research.programma6 import asticella as ast, terza as te
from research.src import prove, vault

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_duecentonovesima"
ID = "duecentonovesima"
SEME = 209
PESO_F5 = 0.75
MIN_E, SOGLIA_TOCCO, MIN_STORIA = 0.25, 0.10, 180
FINESTRE = {"A": 30, "B": 7}
COSTO = m5.TAKER + m5.scarto("BTCUSDT")        # su ogni valore scambiato (BTC ed ETH hanno lo stesso scarto)
assert m5.scarto("BTCUSDT") == m5.scarto("ETHUSDT")


def serie_paniere(p: dict):
    s = list(p["simboli"])
    cb, ce = s.index("BTCUSDT"), s.index("ETHUSDT")
    C = p["close"][:, [cb, ce]]
    r = pd.Series(0.5 * (C[1:, 0] / C[:-1, 0] - 1) + 0.5 * (C[1:, 1] / C[:-1, 1] - 1), index=int(p["t0"]) + np.arange(1, len(C)))
    return r, (cb, ce)


def esposizioni(p: dict, lunedi, finestra: int):
    """e grezza e e tenuta (con la soglia 0,10), per ogni lunedi'."""
    r, _ = serie_paniere(p)
    sig = r.rolling(finestra).std() * math.sqrt(365)       # indice = giorno del rendimento (chiusura del giorno)
    grezza, tenuta, prec = [], [], None
    for d in lunedi:
        st = sig[sig.index <= d - 1].dropna()
        assert len(st) >= MIN_STORIA
        e = float(min(1.0, max(MIN_E, st.median() / st.iloc[-1])))
        grezza.append(e)
        if prec is None or abs(e - prec) >= SOGLIA_TOCCO:
            prec = e
        tenuta.append(prec)
    return np.array(grezza), np.array(tenuta)


def settimana_paniere(p: dict, lunedi) -> pd.Series:
    s = list(p["simboli"])
    t0 = int(p["t0"])
    out = []
    for d in lunedi:
        i = int(d) - t0
        v = 0.0
        for k in (s.index("BTCUSDT"), s.index("ETHUSDT")):
            O, F = p["open"][:, k], np.nan_to_num(p["funding"][:, k])
            lordo = O[i + 7] / O[i] - 1
            fund = float(sum(F[i + j] * O[i + j] / O[i] for j in range(7)))
            v += 0.5 * (lordo - fund)
        out.append(v)
    return pd.Series(out, index=lunedi)


def vg(pan: pd.Series, e: np.ndarray) -> pd.Series:
    prec = np.concatenate([[0.0], e[:-1]])
    costo = COSTO * np.abs(e - prec)
    costo[-1] += COSTO * e[-1]                              # chiusura finale
    return pd.Series(e * pan.to_numpy() - costo, index=pan.index)


def misure(x: pd.Series) -> dict:
    v = x.to_numpy(float)
    eq = np.concatenate([[1.0], np.cumprod(1 + v)])
    comp = float(eq[-1] - 1)
    n = te.numeri_settimana(x)
    return {"settimane": len(v), "rendimento_composto": comp, "annuo_composto": float((1 + comp) ** (52 / len(v)) - 1),
            "discesa_max": float((eq / np.maximum.accumulate(eq) - 1).min()), "sharpe_52": n["sharpe"],
            "per_anno_composto": ast.per_anno_composto(x)}


def t_robusto(x: pd.Series) -> dict:
    v = x.to_numpy(float)
    r = ast.rapporto_robusto(v, ast.RITARDI)
    sh = v.mean() / v.std(ddof=1) * math.sqrt(52)
    return {"media": float(v.mean()), "t_semplice": float(sh * math.sqrt(len(v) / 52)), "rapporto": r, "t": float(sh * math.sqrt(len(v) * r / 52))}


def main() -> int:
    f5 = pd.read_csv(QUI / "risultati_centottantaseiesima" / "settimane_riferimento.csv.gz", index_col=0)["netto"]
    f5 = f5[f5.index <= vault.GIORNO_FINE - 6]
    vault.controlla_serie(f5, "settimane")
    p = vault.pannello_sviluppo()
    t0 = int(p["t0"])
    cb = list(p["simboli"]).index("BTCUSDT")
    c = p["close"][:, cb]
    lun = f5.index
    RIS.mkdir(exist_ok=True)
    pan = settimana_paniere(p, lun)
    m = float(pan.mean())
    cm = prove._commit()
    mov = pd.Series([c[d + 6 - t0] / c[d - 1 - t0] - 1 for d in lun], index=lun)
    gruppi = {"rialzo_oltre_5": mov > 0.05, "ribasso_oltre_5": mov < -0.05}
    anni = pd.to_datetime(lun.to_numpy() * 86400, unit="s").year
    tendenza = pd.Series([float(c[d - 1 - t0] > c[d - 100 - t0:d - t0].mean()) for d in lun], index=lun)
    b205 = pd.read_csv(QUI / "risultati_duecentocinquesima" / "settimane_B.csv.gz", index_col=0)["netto"].reindex(lun)
    b205 = (b205 - 0.8 * f5) / 0.2                    # la quota di Bitcoin della 205 B (la miscela era 0,8 F5 + 0,2 quota)
    a184 = pd.read_csv(QUI / "risultati_centottantaquattresima" / "settimane_A.csv.gz", index_col=0)["netto"].reindex(lun)
    ultimo = vault.GIORNO_FINE - 6
    serie_m, soli = ast.mazzo(None)
    serie_m = {k: s[s.index <= ultimo] for k, s in serie_m.items()}
    g1 = serie_m.get("9 G1")
    ser, vgs, cancello, cond, esame, extra = {"F5": f5}, {}, {}, {}, {}, {}
    for n, w in FINESTRE.items():
        eg, et = esposizioni(p, lun, w)
        x = vg(pan, et)
        vgs[n] = x
        ser[n] = PESO_F5 * f5 + (1 - PESO_F5) * x
        for nome, sw in (("10", 0.90), ("40", 0.60)):
            extra[f"{n}_miscela_{nome}"] = misure(sw * f5 + (1 - sw) * x)
        e_s = pd.Series(eg, index=lun)
        rang = float(e_s.rank().corr(tendenza.rank()))
        com = float(((e_s > e_s.median()) == (b205.abs() > 1e-12)).mean())
        cancello[n] = {"e_media": float(eg.mean()), "e_media_tenuta": float(et.mean()),
                       "per_anno": {int(a): {"e_media": float(eg[anni == a].mean()), "quota_e_1": float((eg[anni == a] >= 0.9999).mean()),
                                              "quota_e_minima": float((eg[anni == a] <= MIN_E + 1e-9).mean())} for a in sorted(set(anni))},
                       "correlazione_rango_e_tendenza": rang, "quota_in_comune_205B": com,
                       "correlazione_con_F5": float(np.corrcoef(f5, x)[0, 1]),
                       "cambi_di_quantita": int((np.abs(np.diff(et)) > 0).sum()) + 1}
    info = {k: misure(s) for k, s in ser.items()} | {f"VG_{n}": misure(x) for n, x in vgs.items()}
    tab = {k: {g: float(s[mm].mean()) for g, mm in gruppi.items()} for k, s in ser.items()}
    nuove = {f"209 {n}": ser[n] for n in FINESTRE}
    cand = {f"209 {n}": {**te.numeri_settimana(ser[n]), "annuo": info[n]["annuo_composto"], "per_anno": info[n]["per_anno_composto"]} for n in FINESTRE}
    ex = ast.esame(nuove, cand, base=(serie_m, soli))
    dj = lambda o: o.item() if hasattr(o, "item") else str(o)
    (RIS / "esame.json").write_text(json.dumps({k: v for k, v in ex.items() if k != "gruppi"}, indent=1, default=dj))
    esame_vg = {}
    nuove_vg = {f"209 VG {n}": vgs[n] for n in FINESTRE}
    cand_vg = {f"209 VG {n}": {**te.numeri_settimana(vgs[n]), "annuo": info[f"VG_{n}"]["annuo_composto"], "per_anno": info[f"VG_{n}"]["per_anno_composto"]} for n in FINESTRE}
    ex_vg = ast.esame(nuove_vg, cand_vg, base=(serie_m, soli))
    for n in FINESTRE:
        esame[n] = ex["candidate"][f"209 {n}"]["in_vigore"]
        esame_vg[n] = ex_vg["candidate"][f"209 VG {n}"]["in_vigore"]
    for n in FINESTRE:
        x = vgs[n]
        _, et = esposizioni(p, lun, FINESTRE[n])
        ferma = x - pd.Series(et * m, index=lun)
        # esposizione fissa: una sola apertura e una sola chiusura
        e_f = float(et.mean()); fx = pd.Series(e_f * pan.to_numpy(), index=lun); fx.iloc[0] -= COSTO * e_f; fx.iloc[-1] -= COSTO * e_f
        tf = t_robusto(ferma)
        meglio = x.idxmax()
        senza = lun != meglio
        sh = lambda s: te.numeri_settimana(s[senza])["sharpe"]
        corr_f5 = float(np.corrcoef(f5, x)[0, 1])
        cond[n] = {"1_sharpe_sopra_di_0_10": info[n]["sharpe_52"] - info["F5"]["sharpe_52"] >= 0.10,
                   "2_discesa_non_piu_profonda": info[n]["discesa_max"] >= info["F5"]["discesa_max"],
                   "3_rialzo_oltre_5_sale": tab[n]["rialzo_oltre_5"] > tab["F5"]["rialzo_oltre_5"],
                   "4_annuo_almeno_80_per_cento": info[n]["annuo_composto"] >= 0.8 * info["F5"]["annuo_composto"],
                   "5_correlazione_VG_F5_sotto_0_3": corr_f5 < 0.3,
                   "6_mercato_fermo_media_positiva_t_almeno_2": bool(tf["media"] > 0 and tf["t"] >= 2),
                   "7_senza_settimana_migliore_sopra_F5": sh(ser[n]) > sh(f5)}
        cond[n]["promettente"] = all(cond[n].values())
        cond[n]["dettagli"] = {"mercato_fermo": tf, "m_settimanale": m, "correlazione_VG_F5": corr_f5, "settimana_migliore_VG": int(meglio),
                               "sharpe_senza_migliore_miscela": sh(ser[n]), "sharpe_senza_migliore_F5": sh(f5),
                               "VG_esposizione_fissa": misure(fx), "VG_variabile": info[f"VG_{n}"],
                               "t_VG_esposizione_fissa": t_robusto(fx), "t_VG": t_robusto(x),
                               "corr_G1": float(np.corrcoef(g1.reindex(lun), x)[0, 1]) if g1 is not None else None,
                               "corr_184A": float(np.corrcoef(a184, x)[0, 1]),
                               "beta_bitcoin": float(np.polyfit(mov, x, 1)[0]),
                               "guadagno_ribasso_miscela": tab[n]["ribasso_oltre_5"], "guadagno_ribasso_F5": tab["F5"]["ribasso_oltre_5"],
                               "guadagno_rialzo_VG": float(x[gruppi["rialzo_oltre_5"]].mean()), "guadagno_ribasso_VG": float(x[gruppi["ribasso_oltre_5"]].mean())}
    scala = "settimanale (lunedi' - domenica), sviluppo 2021-01-04 .. 2024-12-23"
    for n in ser:
        par = {"peso_F5": 1.0 if n == "F5" else PESO_F5, "finestra_giorni": FINESTRE.get(n), "soglia": "mediana storica sigma", "e_minima": MIN_E, "tocco": SOGLIA_TOCCO,
               "paniere": "50% BTC 50% ETH", "serie": "186 riferimento netto + VG senza leva"}
        mm = {k: info[n][k] for k in ("rendimento_composto", "annuo_composto", "discesa_max", "sharpe_52", "per_anno_composto")}
        mm |= {"guadagno_rialzo": tab[n]["rialzo_oltre_5"], "guadagno_ribasso": tab[n]["ribasso_oltre_5"]}
        if n != "F5":
            mm |= {"esame": {k: esame[n][k] for k in ("esito", "probabilita", "t")}, "mercato_fermo_t": cond[n]["dettagli"]["mercato_fermo"]["t"]}
        prove.registra(ID, n if n != "F5" else "F5_riferimento", par, scala, len(lun), mm,
                       "riferimento" if n == "F5" else ("promettente" if cond[n]["promettente"] else "non promettente"),
                       note="miscela di serie; ribilancio senza costo", seme=SEME, commit=cm)
    for n in FINESTRE:
        ser[n].rename("netto").to_frame().to_csv(RIS / f"settimane_{n}.csv.gz")
        vgs[n].rename("netto").to_frame().to_csv(RIS / f"settimane_VG_{n}.csv.gz")
        vault.controlla_serie(ser[n], "settimane")
    (RIS / "risultati.json").write_text(json.dumps({"commit": cm, "misure": info, "tabella_bitcoin": tab, "condizioni": cond, "esame_miscela": esame, "esame_VG": esame_vg,
                                                    "cancello_0": cancello, "sensibilita": extra, "m_settimanale": m}, indent=1, default=dj))
    for n in ser:
        i = info[n]
        print(f"{n}: annuo {i['annuo_composto']:+.3f} sharpe {i['sharpe_52']:.2f} disc {i['discesa_max']:.3f} rialzo {tab[n]['rialzo_oltre_5']:+.4f}"
              + (f" esame {esame[n]['esito']} p {esame[n]['probabilita']:.2f} t {esame[n]['t']:.2f}" if n != "F5" else ""))
    for n in FINESTRE:
        d = cond[n]["dettagli"]
        print(n, {k[:1]: v for k, v in cond[n].items() if k[0].isdigit()}, "promettente", cond[n]["promettente"], "fermo media", round(d["mercato_fermo"]["media"], 5), "t", round(d["mercato_fermo"]["t"], 2),
              "corrF5", round(d["correlazione_VG_F5"], 2), "comune205B", round(cancello[n]["quota_in_comune_205B"], 2), "rango", round(cancello[n]["correlazione_rango_e_tendenza"], 2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
