"""Prova 330 (TRECENTOTRENTESIMA.md con «Chiuso prima del calcolo», commit 143c0a3): le sorelle di chi esplode. Comprate le 5 monete più
correlate (tolto il Bitcoin) con una moneta esplosa e non ancora partite, venduto il Bitcoin per lo stesso valore. A 3 giorni, B 1, C 7.
Dati solo con research/src/vault.py (fino al 31 dicembre 2024).

Uso (dalla radice del repo):  python3 -m research.programma7.trecentotrentesima
"""
from __future__ import annotations

import json
import sys
import time
import traceback
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma6 import asticella as ast, seconda as sc
from research.programma7 import duecentonovantacinquesima as d295, trecentocinquesima as d305, trecentodiciottesima as d318
from research.programma7.duecentocinquesima import quota
from research.programma7.duecentoventiquattresima import comp, disc, sharpe
from research.src import prove, vault

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_trecentotrentesima"
ID = "trecentotrentesima"
SEME = 305                       # il seme della funzione `compagna` (unico caso usato nella prova)
SCALA = "giorno (segnale alla chiusura, entrata all'apertura dopo)"
VARIANTI = {"A": 3, "B": 1, "C": 7}
TAGLIA, CONTO, TETTO, MIN_BTC, TAKER = 50.0, 1000.0, 20, 100.0, 0.0005
ANNI = (2021, 2022, 2023, 2024)
CASI = {2021: (470, 226), 2022: (152, 100), 2023: (172, 117), 2024: (223, 133)}
ENTRATE = {"A": (1430, 595, 700, 795), "B": (2020, 686, 770, 990), "C": (845, 460, 525, 550)}


class Dati:
    def __init__(self):
        pan = vault.pannello_sviluppo()
        self.pan, self.sim, self.t0 = pan, pan["simboli"], int(pan["t0"])
        self.O, self.L, self.C, V, self.F = (pan[k] for k in ("open", "low", "close", "quote_volume", "funding"))
        self.F = np.nan_to_num(self.F)
        T, S = self.C.shape
        self.b = self.sim.index("BTCUSDT")
        self.anni = pd.to_datetime((np.arange(T) + self.t0) * 86400, unit="s").year.to_numpy()
        self.primo, self.fine = int(d295.LUNEDI[0]) - self.t0, int(d295.LUNEDI[-1]) + 7 - self.t0   # aperture del 4/1/21 e del 30/12/24
        self.CF = pd.DataFrame(self.C).ffill().to_numpy()
        self.scarto = np.array([sc.m5.scarto(sc.simbolo_base(s, pan.get("rilanci"))[0]) for s in self.sim])
        vivo = np.isfinite(self.C) & (np.nan_to_num(V) > 0)
        CC = np.where(vivo, self.C, np.nan)
        R = np.full((T, S), np.nan)
        R[1:] = CC[1:] / CC[:-1] - 1                                    # solo fra due giorni consecutivi
        self.X = R - R[:, [self.b]]
        pieni = np.zeros((T, S), int)
        cs = np.vstack([np.zeros((1, S), int), np.cumsum(vivo, axis=0)])
        pieni[30:] = cs[30:T] - cs[: T - 30]
        self.U, self.E = np.zeros((T, S), bool), np.zeros((T, S), bool)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)
            for i in range(self.primo - 95, T):
                w = V[i - 30:i]
                media = np.nanmean(w, axis=0)
                ok = (pieni[i] == 30) & np.isfinite(R[i]) & np.isfinite(media)
                ok[self.b] = False
                c = np.flatnonzero(ok)
                self.U[i, c[np.argsort(-media[c], kind="stable")][:100]] = True
                self.E[i] = self.U[i] & (self.X[i] >= 0.20) & (V[i] >= 3 * np.nanmedian(w, axis=0))
        self.corr = {}
        for i in range(self.primo - 1, self.fine - 1):
            if not self.E[i].any():
                continue
            xs = np.flatnonzero(self.E[i])
            xs = xs[np.argsort(-self.X[i, xs], kind="stable")]
            el = np.flatnonzero(self.U[i] & (self.X[i] < 0.10))
            M = pd.DataFrame(self.X[i - 90:i][:, np.concatenate([xs, el])]).corr(min_periods=60).to_numpy()
            self.corr[i] = (xs, el, M[: len(xs), len(xs):])

    def uscita(self, j: int, e: int, H: int) -> tuple:
        """(apertura d'uscita, prezzo, tipo)."""
        z = min(e + H, self.fine)
        tipo = "a tempo" if e + H <= self.fine else "fine periodo"
        if np.isfinite(self.O[z, j]):
            return z, float(self.O[z, j]), tipo
        dopo = np.flatnonzero(np.isfinite(self.O[z:self.fine + 1, j]))
        if len(dopo):
            g = z + int(dopo[0])
            return g, float(self.O[g, j]), "prima apertura dopo"
        return z, float(self.CF[z - 1, j]), "ultimo prezzo"


def posizione(d: Dati, i: int, e: int, j: int, x: int, rango: int, c: float, H: int) -> dict:
    z, p_out, tipo = d.uscita(j, e, H)
    return {"i": i, "e": e, "z": z, "j": j, "x": x, "rango": rango, "corr": c, "p_in": float(d.O[e, j]), "p_out": p_out, "tipo": tipo}


def scegli(d: Dati, H: int, basse: bool = False) -> tuple:
    pos, n = [], {"esplosioni_usate": 0, "esplosioni_senza_sorelle": 0, "esplosioni_con_meno_di_5": 0, "saltate_tetto": 0,
                  "saltate_senza_apertura": 0}
    aperte = []                                                      # posizioni non ancora chiuse
    for i in sorted(d.corr):
        xs, el, M = d.corr[i]
        e = i + 1
        aperte = [p for p in aperte if p["z"] > i]                   # aperte alla chiusura di d
        in_pos = {p["j"] for p in aperte}
        presi = []
        for k, x in enumerate(xs):
            n["esplosioni_usate"] += 1
            c = M[k].copy()
            c[[j in in_pos or j in {q[0] for q in presi} for j in el]] = np.nan
            ok = np.flatnonzero(np.isfinite(c))
            ordine = ok[np.argsort(c[ok] if basse else -c[ok], kind="stable")][:5]
            n["esplosioni_senza_sorelle"] += len(ordine) == 0
            n["esplosioni_con_meno_di_5"] += 0 < len(ordine) < 5
            presi += [(int(el[q]), int(x), r + 1, float(c[q])) for r, q in enumerate(ordine)]
        vive = sum(1 for p in aperte if p["z"] > e)                  # le uscite liberano posto prima
        for j, x, rango, c in presi:
            if vive >= TETTO:
                n["saltate_tetto"] += 1
            elif not np.isfinite(d.O[e, j]):
                n["saltate_senza_apertura"] += 1
            else:
                p = posizione(d, i, e, j, x, rango, c, H)
                pos.append(p)
                aperte.append(p)
                vive += 1
    return pos, {k: int(v) for k, v in n.items()}


def ritardate(d: Dati, pos: list, H: int) -> tuple:
    """La stessa scelta della A con entrata (e uscita) un giorno dopo."""
    out, salt = [], 0
    for p in pos:
        e = p["e"] + 1
        if e >= d.fine or not np.isfinite(d.O[e, p["j"]]):
            salt += 1
            continue
        out.append(posizione(d, p["i"], e, p["j"], p["x"], p["rango"], p["corr"], H))
    return out, {"saltate_senza_apertura_o_fine_periodo": salt}


def conto(d: Dati, pos: list, soglia: float = MIN_BTC) -> dict:
    T, b = d.C.shape[0], d.b
    Ob, Cb, Fb = d.O[:, b], d.C[:, b], d.F[:, b]
    lordo, spese_m, spese_b, fund, basso = (np.zeros(T) for _ in range(5))
    target, n_ap = np.zeros(T), np.zeros(T, int)
    eventi = np.zeros(T, bool)
    ops = []
    for p in pos:
        j, e, z = p["j"], p["e"], p["z"]
        q, qb, c = TAGLIA / p["p_in"], TAGLIA / Ob[e], TAKER + d.scarto[j]
        P = np.where(np.isfinite(d.O[e:z + 1, j]), d.O[e:z + 1, j], d.CF[e - 1:z, j])
        P[0], P[-1] = p["p_in"], p["p_out"]
        low = np.where(np.isfinite(d.L[e:z, j]), d.L[e:z, j], P[:-1])
        fl = d.F[e:z, j] * q * P[:-1]
        c_in, c_out = c * TAGLIA, c * q * p["p_out"]
        lordo[e:z] += q * np.diff(P)
        fund[e:z] += fl
        spese_m[e] += c_in
        spese_m[z - 1] += c_out
        basso[e:z] += q * (low - P[:-1])
        target[e:z] += qb
        n_ap[e:z] += 1
        eventi[e] = eventi[z] = True
        fb = -Fb[e:z] * qb * Ob[e:z]
        g_lordo = q * (p["p_out"] - p["p_in"]) - qb * (Ob[z] - Ob[e])
        g_fund = float(fl.sum() + fb.sum())
        peggio = q * (low - p["p_in"]) - qb * (Cb[e:z] - Ob[e]) - c_in - np.cumsum(fl + fb)
        ops.append({"giorno_uscita": z + d.t0, "giorno_segnale": p["i"] + d.t0, "giorno_entrata": e + d.t0, "moneta": d.sim[j],
                    "esplosa": d.sim[p["x"]], "rango": p["rango"], "correlazione": p["corr"], "tipo_uscita": p["tipo"], "durata": z - e,
                    "lordo": g_lordo, "spese": c_in + c_out, "funding": g_fund, "netto": g_lordo - c_in - c_out - g_fund,
                    "lordo_moneta": q * (p["p_out"] - p["p_in"]), "peggiore_coi_minimi": float(peggio.min())})
    vero, V = 0.0, np.zeros(T)
    n_b = {"vendite": 0, "vendite_sotto_minimo": 0, "eccesso_medio_usdt": 0.0, "riacquisti": 0}
    eccessi = []
    for g in range(d.primo, d.fine + 1):
        if eventi[g]:
            t, p = target[g], Ob[g]
            prima = vero
            diff = (t - vero) * p
            if t < 1e-12:
                vero = 0.0
                n_b["riacquisti"] += prima > 0
            elif diff > 1e-9:
                n_b["vendite"] += 1
                if diff < soglia - 1e-9:
                    n_b["vendite_sotto_minimo"] += 1
                    eccessi.append(soglia - diff)
                    vero += soglia / p
                else:
                    vero = t
            elif diff < -1e-9:
                n_b["riacquisti"] += 1
                vero = t
            ordine = (vero - prima) * p
            spese_b[g if ordine > 0 else g - 1] += abs(ordine) * (TAKER + d.scarto[b])
        V[g] = vero
    n_b["eccesso_medio_usdt"] = float(np.mean(eccessi)) if eccessi else 0.0
    n_b = {k: (float(v) if k == "eccesso_medio_usdt" else int(v)) for k, v in n_b.items()}
    s = slice(d.primo, d.fine)
    dOb = np.r_[np.diff(Ob), 0.0]
    lordo[s] -= V[s] * dOb[s]
    fund[s] -= V[s] * Ob[s] * Fb[s]
    basso[s] -= V[s] * (Cb[s] - Ob[s])
    netto = lordo - spese_m - spese_b - fund
    ops = pd.DataFrame(ops)
    ecc_b = float(-np.sum((V[s] - target[s]) * dOb[s]))
    ecc_f = float(-np.sum((V[s] - target[s]) * Ob[s] * Fb[s]))
    assert abs(lordo[s].sum() - ops["lordo"].sum() - ecc_b) < 1e-6 and abs(fund[s].sum() - ops["funding"].sum() - ecc_f) < 1e-6
    assert abs(netto.sum() - netto[s].sum()) < 1e-9
    giorni = np.arange(d.primo, d.fine) + d.t0
    sett = lambda a: pd.Series(a[s], index=giorni).groupby(ast._lunedi(giorni)).sum().reindex(d295.LUNEDI)
    voci = {"lordo": sett(lordo), "spese_monete": sett(spese_m), "spese_bitcoin": sett(spese_b), "funding": sett(fund), "netto": sett(netto)}
    w = voci["netto"] / CONTO
    w.index.name, w.name = "lunedi", "netto"
    assert len(w) == 208 and not w.isna().any()
    eq = CONTO + np.r_[0.0, np.cumsum(netto[s])]                    # valore del conto alle aperture
    picco = np.maximum.accumulate(eq)[:-1]
    low = eq[:-1] + basso[s] - spese_m[s] - spese_b[s]
    anni_g = d.anni[d.primo:d.fine]
    pess = {int(a): float(np.min((low / picco - 1)[anni_g == a])) for a in ANNI}
    return {"ops": ops, "w": w, "voci": voci, "n_bitcoin": n_b, "eccesso_bitcoin": {"lordo": ecc_b, "funding": ecc_f},
            "discesa_prezzi_peggiori": float(np.min(low / picco - 1)), "discesa_prezzi_peggiori_per_anno": pess,
            "discesa_alle_aperture": float(np.min(eq / np.maximum.accumulate(eq) - 1)),
            "giorno_peggiore_usdt": float(netto[s].min()), "posizioni_max": int(n_ap.max()), "posizioni_medie": float(n_ap[s].mean()),
            "quota_giorni_dentro": float((n_ap[s] > 0).mean())}


def misure_op(o: pd.DataFrame) -> dict:
    x = o["netto"]
    v, p = x[x > 0], x[x <= 0]
    return {"entrate": int(len(o)), "lordo": float(o["lordo"].sum()), "spese_monete": float(o["spese"].sum()),
            "funding": float(o["funding"].sum()), "netto_senza_spese_bitcoin": float(x.sum()), "lordo_medio": float(o["lordo"].mean()),
            "netto_medio": float(x.mean()), "costo_medio": float(o["spese"].mean()), "funding_medio": float(o["funding"].mean()),
            "durata_media": float(o["durata"].mean()), "quota_vinte": float((x > 0).mean()), "vincita_media": float(v.mean()),
            "perdita_media": float(p.mean()), "uscite": {k: int(n) for k, n in o["tipo_uscita"].value_counts().items()},
            "peggiore": float(x.min()), "peggiore_coi_minimi": float(o["peggiore_coi_minimi"].min())}


def gruppi_f5(w: pd.Series, f5: pd.Series) -> dict:
    out = {}
    for n, m in (("F5 sotto -5%", f5 < -0.05), ("F5 fra -5% e 0", (f5 >= -0.05) & (f5 < 0)), ("F5 da 0 in su", f5 >= 0)):
        anni = pd.to_datetime(w.index * 86400, unit="s").year
        out[n] = {"settimane": int(m.sum()), "media": float(w[m].mean()), "con_posizioni": int((w[m] != 0).sum()),
                  "quota_positive": float((w[m] > 0).mean()), "F5_media": float(f5[m].mean()),
                  "per_anno": {int(a): [int((m & (anni == a)).sum()), float(w[m & (anni == a)].mean()) if (m & (anni == a)).any() else None]
                               for a in ANNI}}
    return out


def descrivi(d: Dati, pos: list, f5: pd.Series) -> tuple:
    c = conto(d, pos)
    o, w = c["ops"], c["w"]
    anno_e = d.anni[o["giorno_entrata"].to_numpy() - d.t0]
    anni_w = np.asarray(ast._anni(w)[1])
    r = {"tutto": misure_op(o), "per_anno": {a: misure_op(o[anno_e == a]) for a in ANNI}}
    for nome, s in c["voci"].items():
        r["tutto"][f"conto_{nome}"] = float(s.sum())
        for a in ANNI:
            r["per_anno"][a][f"conto_{nome}"] = float(s[anni_w == a].sum())
    composto = ast.per_anno_composto(w)
    for a in ANNI:
        r["per_anno"][a] |= {"composto": composto[a], "discesa_prezzi_peggiori": c["discesa_prezzi_peggiori_per_anno"][a],
                             "settimana_peggiore": float(w[anni_w == a].min())}
    r |= {"composto": comp(w), "sharpe_52": sharpe(w), "discesa_settimanale": disc(w), "settimana_peggiore": float(w.min()),
          "gruppi_F5": gruppi_f5(w, f5), "correlazione_con_F5": float(np.corrcoef(w, f5)[0, 1])}
    r |= {k: c[k] for k in ("n_bitcoin", "eccesso_bitcoin", "discesa_prezzi_peggiori", "discesa_alle_aperture", "giorno_peggiore_usdt",
                            "posizioni_max", "posizioni_medie", "quota_giorni_dentro")}
    r["cinque_peggiori"] = [{"moneta": x.moneta, "esplosa": x.esplosa, "entrata": sc.data(x.giorno_entrata), "netto": x.netto}
                            for x in o.nsmallest(5, "netto").itertuples()]
    r["cinque_migliori"] = [{"moneta": x.moneta, "esplosa": x.esplosa, "entrata": sc.data(x.giorno_entrata), "netto": x.netto}
                            for x in o.nlargest(5, "netto").itertuples()]
    return r, c


def main() -> int:
    t_inizio = time.time()
    nel_registro = (prove.CARTELLA / f"{ID}.csv").exists()      # chi riproduce la prova non aggiunge righe
    RIS.mkdir(exist_ok=True)
    cm = prove._commit()
    d = Dati()
    # cancello (punto 13)
    m_cal = lambda a: (d.anni == a)
    casi = {a: (int(d.E[m_cal(a)].sum()), int(d.E[m_cal(a)].any(axis=1).sum())) for a in ANNI}
    scelte = {v: scegli(d, H) for v, H in VARIANTI.items()}
    entrate = {v: tuple(int(sum(d.anni[p["e"]] == a for p in s[0])) for a in ANNI) for v, s in scelte.items()}
    vicino = lambda x, y: abs(x - y) <= 0.01 * y
    cancello = {"casi": casi, "entrate": entrate,
                "passa": all(vicino(casi[a][k], CASI[a][k]) for a in ANNI for k in (0, 1)) and
                         all(vicino(x, y) for v in VARIANTI for x, y in zip(entrate[v], ENTRATE[v]))}
    (RIS / "cancello.json").write_text(json.dumps(cancello, indent=1))
    print("cancello", "passa" if cancello["passa"] else "NON passa", casi, entrate)
    if not cancello["passa"]:
        return 2
    basi = {n: d295.base_settimane(f) for n, f in d318.BASI.items()}
    q = quota(d.pan, pd.Index(d295.LUNEDI), False)
    ris, serie = {}, {}
    for v, H in VARIANTI.items():
        pos, salti = scelte[v]
        r, c = descrivi(d, pos, basi["F5"])
        w = c["w"]
        vault.controlla_serie(w, "settimane")
        w.to_frame().to_csv(RIS / f"settimane_{v}.csv.gz")
        o = c["ops"].sort_values(["giorno_uscita", "giorno_entrata", "moneta"], kind="stable")
        vault.controlla_serie(pd.Series(0.0, index=o["giorno_uscita"].to_numpy()))
        o.to_csv(RIS / f"operazioni_{v}.csv.gz", index=False, float_format="%.10g")
        r["salti"] = salti
        r["bitcoin_conto_al_20"] = conto(d, pos, MIN_BTC / 0.2)["n_bitcoin"]
        r["compagne"] = {n: d305.compagna(w, b, q) for n, b in basi.items()}
        ris[v] = r
        serie[f"330 {v}"] = w
    controlli = {}
    for nome, (pos, salti) in (("riferimento_meno_correlate", scegli(d, 3, basse=True)), ("ritardo_un_giorno", ritardate(d, scelte["A"][0], 3))):
        r, c = descrivi(d, pos, basi["F5"])
        r["salti"] = salti
        controlli[nome] = r
    ex = ast.esame(serie, list(serie))
    for v, H in VARIANTI.items():
        x = ris[v]
        e = ex["candidate"][f"330 {v}"]["in_vigore"]
        x["esame"] = {k: e[k] for k in ("esito", "probabilita", "t", "settimane_efficaci", "settimane_usate", "per_anno", "ogni_anno_positivo")}
        x["esame"]["motivi"] = e.get("motivi")
        crit = ("a_sharpe_piu_0_10", "b_discesa", "c_anni_negativi", "d_meglio_base_piu_btc", "e_contro_il_caso")
        sola = e["esito"] == "PROMETTENTE"
        comp_si = [n for n, f in x["compagne"].items() if f["passa"]]
        quasi = [n for n, f in x["compagne"].items() if sum(not f[k] for k in crit) == 1]
        primo_gruppo = x["gruppi_F5"]["F5 sotto -5%"]["media"] > 0
        x["punti"] = {"da_sola": sola, "compagna_di": comp_si, "manca_un_solo_criterio": quasi, "primo_gruppo_positivo": primo_gruppo,
                      "rifare_con_giorni_pieni": bool(sola or comp_si or quasi)}
        x["esito"] = "PROMETTENTE" if (sola or comp_si) and primo_gruppo else "non passa"
    puro = lambda o: json.loads(json.dumps(o, default=lambda z: z.item() if hasattr(z, "item") else str(z)))
    (RIS / "risultati.json").write_text(json.dumps(puro({"commit": cm, "seme": SEME, "cancello": cancello, "varianti": ris,
                                                         "controlli": controlli}), indent=1))
    for v, H in ([] if nel_registro else VARIANTI.items()):
        x = ris[v]
        prove.registra(ID, v, {"variante": v, "giorni_durata": H, "soglia_esplosione": 0.20, "volume": 3, "sorelle": 5, "soglia_sorelle": 0.10,
                               "finestra": 90, "taglia": TAGLIA, "tetto": TETTO, "periodo": "2021-01-04..2024-12-30"},
                       SCALA, x["tutto"]["entrate"],
                       puro({"composto": x["composto"], "sharpe_52": x["sharpe_52"], "discesa_settimanale": x["discesa_settimanale"],
                             "discesa_prezzi_peggiori": x["discesa_prezzi_peggiori"], "netto_medio_usdt": x["tutto"]["netto_medio"],
                             "costo_medio_usdt": x["tutto"]["costo_medio"], "probabilita": x["esame"]["probabilita"], "t": x["esame"]["t"],
                             "per_anno": {a: x["per_anno"][a]["composto"] for a in ANNI}, "punti": x["punti"]}),
                       x["esito"], note="regole chiuse in 143c0a3; codice non ancora committato", seme=SEME, commit=cm)
    for v in VARIANTI:
        x = ris[v]
        print(v, f"n {x['tutto']['entrate']} comp {100 * x['composto']:+.1f}% sh {x['sharpe_52']:.2f} p {x['esame']['probabilita']:.2f} "
              f"t {x['esame']['t']:.2f} {x['punti']} -> {x['esito']}")
    print(f"tempo {time.time() - t_inizio:.0f}s")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception:
        prove.registra(ID, "errore", {"variante": "tutte"}, SCALA, 0, {}, "errore",
                       note=traceback.format_exc()[-300:].replace("\n", " | "), seme=SEME)
        raise
