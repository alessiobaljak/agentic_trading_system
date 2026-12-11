"""Prova 186 (CENTOTTANTASEIESIMA.md, regole 7b9ce77): F5 ordinata per funding diviso volatilita' (carry per unita' di rischio).
Periodo di sviluppo soltanto (research/VAULT.md): dati solo da research/src/vault.py. Motore = quello della 174 (F5, m = 1, ordini limite).

Uso (dalla radice del repo):  python3 -m research.programma7.centottantaseiesima
Scrive in research/programma7/risultati_centottantaseiesima/ e in research/trials/centottantaseiesima.csv.
"""
from __future__ import annotations

import json
import sys
import time
import traceback
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma7 import centosettantaquattresima as b
from research.programma7.centottantatreesima import nw_t

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_centottantaseiesima"
SEME = 186
ID = "centottantaseiesima"
EPS = 0.001                      # A: 0,001 x mediana di sig dell'universo del lunedi'


def segnali(ctx: dict, S7: np.ndarray, sig: np.ndarray) -> dict:
    """I segnali (settimane x monete) di riferimento, A e B. Stesso insieme di monete di pesi_banda: universo, sig finita e > 0, segnale finito."""
    U = ctx["ps"]["U"]
    rif = np.where(np.isfinite(sig), -S7, np.nan)
    A = np.full_like(rif, np.nan)
    Bv = np.full_like(rif, np.nan)
    for k in range(rif.shape[0]):
        idx = np.flatnonzero(U[k] & np.isfinite(rif[k]) & np.isfinite(sig[k]) & (sig[k] > 0))
        if len(idx) == 0:
            continue
        med = float(np.median(sig[k, idx]))
        A[k, idx] = -S7[k, idx] / (sig[k, idx] + EPS * med)
        r1 = pd.Series(-S7[k, idx]).rank(pct=True).to_numpy()
        r2 = pd.Series(-S7[k, idx] / sig[k, idx]).rank(pct=True).to_numpy()
        Bv[k, idx] = (r1 + r2) / 2
    return {"riferimento": rif, "A": A, "B": Bv}


def misure(x: pd.Series, anni_tot: float) -> dict:
    from research.programma6 import asticella as ast, terza as te
    v = x.to_numpy(float)
    eq = np.concatenate([[1.0], np.cumprod(1 + v)])
    comp = float(eq[-1] - 1)
    n = te.numeri_settimana(x)
    return {"settimane": len(v), "rendimento_composto": comp, "annuo_composto": float((1 + comp) ** (1 / anni_tot) - 1) if comp > -1 else -1.0,
            "discesa_max": float((eq / np.maximum.accumulate(eq) - 1).min()), "sharpe_52": n["sharpe"], "asimmetria": n["asimmetria"], "curtosi": n["curtosi"],
            "per_anno_composto": ast.per_anno_composto(x)}


def composto_senza_migliore(x: np.ndarray) -> float:
    i = int(np.argmax(x))
    return float(np.prod(np.delete(1 + x, i)) - 1)


def main() -> int:
    from research.programma6 import asticella as ast, seconda as sc, sesta as se, terza as te
    from research.programma6 import ottava as ot, terza as te2
    from research.src import prove, vault
    RIS.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    cm = b.commit()
    log = lambda s: print(s, flush=True)
    # ---------- dati: solo periodo di sviluppo ----------
    from research.programma6 import esecuzione as es
    pan = vault.pannello_sviluppo()
    ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)
    lun = ps["lunedi"] - pan["t0"]
    sig = ot.sigma_30(pan, lun)
    S7 = se.funding_7(pan, lun)
    cache = {}

    def ore(s):
        if s not in cache:
            cache[s] = vault.ore_sviluppo(s)
        return cache[s]

    ctx = {"pan": pan, "ps": ps, "R": ps["R"], "F": ps["F"], "simboli": ps["simboli"], "costo": sc.costi_moneta(ps["simboli"]),
           "lunedi": ps["lunedi"], "ore": ore}
    lun_all = ps["lunedi"]
    righe = np.flatnonzero(lun_all >= se.INIZIO)
    lg = lun_all[righe]
    assert int(lg[-1]) + 6 <= vault.GIORNO_FINE, "una settimana esce dal periodo di sviluppo"
    anni_tot = len(righe) * 7 / 365.25
    log(f"[pronto] {time.time() - t0:.0f}s settimane {len(righe)} {sc.data(int(lg[0]))}..{sc.data(int(lg[-1]))} commit {cm}")
    sg = segnali(ctx, S7, sig)
    from research.programma6 import ventiquattresima as vq
    W = {n: vq.pesi_banda(s, ps["U"], sig) for n, s in sg.items()}

    par_comune = {"m": 1.0, "esposizione": "200%", "banda": "entra 20%, esce sotto 40%", "pesi": "inverso volatilita 30 giorni", "spese": "a limite (0,02%) poi a mercato (0,05%)",
                  "periodo": f"2021-01-04..{sc.data(int(lg[-1]))} (+6 giorni)", "universo": 100}
    par = {"riferimento": par_comune | {"segnale": "-S7"},
           "A": par_comune | {"segnale": "-S7/(sig+0,001*mediana sig dell'universo)"},
           "B": par_comune | {"segnale": "media dei ranghi di -S7 e di -S7/sig"}}
    scala = "settimanale (lunedi' a lunedi'), ordini limite con candele a 1 ora"

    ser, tab, info = {}, {}, {}
    for nome in ("riferimento", "A", "B"):
        tv = time.time()
        try:
            ctx2 = dict(ctx, W5=W[nome])
            d = b.conta(ctx2, 1.0)
            d = d.loc[d.index >= se.INIZIO].copy()
            assert len(d) == len(righe)
            x = d["netto"]
            vault.controlla_serie(x, "settimane")
            d.to_csv(RIS / f"settimane_{nome}.csv.gz")
            ser[nome], tab[nome] = x, d
            info[nome] = {"ordini_totali_limite_senza_candele": d.attrs.get("ordini")}
            m = misure(x, anni_tot)
            m |= {"spese_annue": float(d["spese"].mean() * 52), "funding_annuo": float(d["funding"].mean() * 52), "giro_medio": float(d["giro"].mean()),
                  "costo_medio_per_unita_di_giro": float(d["spese"].sum() / d["giro"].sum()), "monete_medie": float(d["monete"].mean()),
                  "spese_per_anno": {int(a): float(v * 52) for a, v in d["spese"].groupby(pd.to_datetime(d.index.to_numpy() * 86400, unit="s").year).mean().items()},
                  "funding_per_anno": {int(a): float(v * 52) for a, v in d["funding"].groupby(pd.to_datetime(d.index.to_numpy() * 86400, unit="s").year).mean().items()},
                  "composto_senza_settimana_migliore": composto_senza_migliore(x.to_numpy()), "ordini_limite": d.attrs.get("ordini")}
            info[nome] = m
            log(f"[{nome}] {time.time() - tv:.0f}s composto {m['rendimento_composto']:+.3f} discesa {m['discesa_max']:.3f} sharpe {m['sharpe_52']:.2f}")
        except Exception as e:                       # una variante fallita si registra lo stesso
            prove.registra(ID, nome, par[nome], scala, len(righe), {"errore": repr(e)}, "fallita", note=traceback.format_exc()[-400:], seme=SEME, commit=cm)
            log(f"[{nome}] FALLITA {e!r}")
            raise

    # ---------- esame in vigore, mazzo tagliato al periodo di sviluppo ----------
    ultimo_lunedi = vault.GIORNO_FINE - 6
    serie_m, soli = ast.mazzo(None)
    serie_m = {n: s[s.index <= ultimo_lunedi] for n, s in serie_m.items()}
    nuove = {"186 A": ser["A"], "186 B": ser["B"]}

    def mis(nome):
        r = info[nome]
        return {**te.numeri_settimana(ser[nome]), "annuo": r["annuo_composto"], "per_anno": r["per_anno_composto"]}
    ex = ast.esame(nuove, {"186 A": mis("A"), "186 B": mis("B")}, base=(serie_m, soli))
    (RIS / "esame.json").write_text(json.dumps({k: v for k, v in ex.items() if k != "gruppi"}, indent=1, default=b.conv))
    g1 = serie_m.get("57 G1")
    log(f"[esame] {time.time() - t0:.0f}s serie del mazzo {len(serie_m)} (tagliate al {sc.data(ultimo_lunedi)}), G1 nel mazzo: {g1 is not None}")

    # ---------- contro il riferimento (stessi lunedi') ----------
    rif = ser["riferimento"].to_numpy()
    Wr = W["riferimento"][righe]
    esiti, confr = {}, {}
    for nome in ("A", "B"):
        v = ser[nome].to_numpy()
        Wv = W[nome][righe]
        comuni = []
        for k in range(len(righe)):
            sr = set(zip(np.flatnonzero(Wr[k]).tolist(), np.sign(Wr[k][Wr[k] != 0]).tolist()))
            sv = set(zip(np.flatnonzero(Wv[k]).tolist(), np.sign(Wv[k][Wv[k] != 0]).tolist()))
            if sr:
                comuni.append(len(sr & sv) / len(sr))
        diff = v - rif
        c = {"composto": info[nome]["rendimento_composto"], "composto_riferimento": info["riferimento"]["rendimento_composto"],
             "discesa": info[nome]["discesa_max"], "discesa_riferimento": info["riferimento"]["discesa_max"],
             "spese_annue": info[nome]["spese_annue"], "spese_annue_riferimento": info["riferimento"]["spese_annue"],
             "funding_annuo": info[nome]["funding_annuo"], "funding_annuo_riferimento": info["riferimento"]["funding_annuo"],
             "quota_in_comune_delle_liste_del_riferimento": float(np.mean(comuni)), "t_robusto_differenza_settimanale": nw_t(diff),
             "media_differenza_settimanale": float(diff.mean()),
             "composto_senza_migliore": info[nome]["composto_senza_settimana_migliore"],
             "composto_riferimento_senza_migliore": info["riferimento"]["composto_senza_settimana_migliore"]}
        if g1 is not None:
            gg = g1[(g1.index >= lg[0]) & (g1.index <= lg[-1])]
            c["G1_stessi_lunedi"] = {"settimane": len(gg), "composto": float((1 + gg).prod() - 1), "sharpe_52": te.numeri_settimana(gg)["sharpe"],
                                     "correlazione_con_la_variante": float(np.corrcoef(ser[nome].reindex(gg.index).to_numpy(), gg.to_numpy())[0, 1])}
        c["rende_piu_del_riferimento"] = c["composto"] > c["composto_riferimento"]
        c["regge_senza_la_migliore_positiva"] = c["composto_senza_migliore"] > 0
        c["regge_senza_la_migliore_sopra_il_riferimento"] = c["composto_senza_migliore"] > c["composto_riferimento_senza_migliore"]
        iv = ex["candidate"][f"186 {nome}"]["in_vigore"]
        c["esame_in_vigore"] = {k: iv[k] for k in ("esito", "probabilita", "t", "settimane_efficaci", "ogni_anno_positivo", "per_anno")}
        c["promettente"] = bool(c["rende_piu_del_riferimento"] and c["regge_senza_la_migliore_sopra_il_riferimento"] and iv["esito"] == "PROMETTENTE")
        confr[nome] = c
        esiti[nome] = "promettente" if c["promettente"] else "non promettente"
    for nome in ("riferimento", "A", "B"):
        r = info[nome]
        misure_reg = {k: r[k] for k in ("rendimento_composto", "annuo_composto", "discesa_max", "sharpe_52", "spese_annue", "funding_annuo", "giro_medio",
                                        "composto_senza_settimana_migliore")} | {"per_anno_composto": r["per_anno_composto"]}
        if nome != "riferimento":
            misure_reg |= {"esame_in_vigore": {k: confr[nome]["esame_in_vigore"][k] for k in ("esito", "probabilita", "t")},
                           "quota_in_comune": confr[nome]["quota_in_comune_delle_liste_del_riferimento"],
                           "t_differenza": confr[nome]["t_robusto_differenza_settimanale"]}
        prove.registra(ID, nome, par[nome], scala, len(righe), misure_reg, esiti.get(nome, "riferimento"),
                       note="solo periodo di sviluppo; codice non ancora committato al momento del calcolo", seme=SEME, commit=cm)
    (RIS / "risultati.json").write_text(json.dumps({"commit": cm, "misure": info, "confronto": confr, "esiti": esiti}, indent=1, default=b.conv))
    for nome in ("A", "B"):
        c = confr[nome]
        e = c["esame_in_vigore"]
        log(f"{nome} {esiti[nome]} comp {c['composto']:+.3f} (rif {c['composto_riferimento']:+.3f}) disc {c['discesa']:.3f} t {e['t']:.2f} p {e['probabilita']:.2f} "
            f"{e['esito']} comune {c['quota_in_comune_delle_liste_del_riferimento']:.2f} senza-migliore {c['composto_senza_migliore']:+.3f}/{c['composto_riferimento_senza_migliore']:+.3f}")
    log(f"FINITA {time.time() - t0:.0f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
