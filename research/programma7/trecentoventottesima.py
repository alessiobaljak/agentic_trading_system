"""Prova 328 (regole TRECENTOVENTOTTESIMA.md, b93dc98, punti chiusi in e383ed0): acquisti a scatto sulle monete che F5 vende.
Tre varianti (A, B, C) e due controlli scritti (riferimento sulle comprate, ritardo di un'ora). Sviluppo 2021-2024.
Uso (dalla radice del repo): python3 -W ignore -m research.programma7.trecentoventottesima"""
from __future__ import annotations

import json
import math
import time
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma6 import asticella as ast, seconda as sc, sesta as se
from research.programma6.motore import TAKER
from research.programma7 import duecentocinquantasettesima as m257, duecentonovantacinquesima as d295, trecentocinquesima as d305
from research.programma7.duecentocinquesima import quota
from research.programma7.trecentodiciottesima import BASI
from research.src import prove, vault

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_trecentoventottesima"
ID = "trecentoventottesima"
FILTRI = QUI / "risultati_ottantaseiesima" / "filtri_binance_2026-11-06.json"
CAPITALE, TAGLIA, POSTI = 1000.0, 50.0, 20
ANNI = (2021, 2022, 2023, 2024)
H0 = int(d295.PRIMO) * 24
HF = int(vault.ORA_FINE)
N = HF - H0
# nome: (lista di rami (lato di F5, m, verso dell'ordine), ritardo)
VARIANTI = {"A": ([("V", 3, 1)], False), "B": ([("V", 2, 1)], False), "C": ([("V", 3, 1), ("C", 3, -1)], False)}
CONTROLLI = {"riferimento": ([("C", 3, 1)], False), "ritardo": ([("V", 3, 1)], True)}
CANCELLO = {("V", 3, 1): [140, 121, 231, 187], ("V", 2, 1): [303, 313, 402, 356], ("C", 3, -1): [104, 162, 107, 166],
            ("C", 3, 1): [176, 141, 243, 196]}


def anno_di(giorno) -> int:
    return pd.Timestamp(int(giorno) * 86400, unit="s").year


class Dati:
    def __init__(self):
        cx = m257.contesto()
        pan, ps, W = cx["pan"], cx["ps"], cx["W5"]
        self.pan, self.sim = pan, list(pan["simboli"])
        t0 = int(pan["t0"])
        S7 = se.funding_7(pan, ps["lunedi"] - t0)
        righe = np.flatnonzero(ps["lunedi"] >= se.INIZIO)
        self.lunedi = ps["lunedi"][righe].astype(np.int64)
        assert np.array_equal(self.lunedi, d295.LUNEDI)
        self.liste = []                                                       # (lunedì, j, lato, k, P, |funding 7 giorni|)
        for r in righe:
            L = int(ps["lunedi"][r])
            i = L - t0
            for j in np.flatnonzero(W[r]):
                x = pan["high"][i - 30:i, j] / pan["low"][i - 30:i, j] - 1
                x = x[np.isfinite(x)]
                if len(x) >= 20:
                    self.liste.append((L, int(j), "V" if W[r, j] < 0 else "C", float(np.median(x)), float(pan["open"][i, j]),
                                       float(abs(S7[r, j]))))
        filtri = json.loads(FILTRI.read_text())["vero"]
        self.ore, self.fund, self.scarto, self.filtro = {}, {}, {}, {}
        idx = np.arange(H0, HF, dtype=np.int64)
        for j in sorted({x[1] for x in self.liste}):
            s = self.sim[j]
            o = vault.ore_sviluppo(s)
            a = o[["open", "high", "low", "close"]].reindex(idx).to_numpy(float) if len(o) else np.full((N, 4), np.nan)
            base, dal, al = sc.simbolo_base(s, pan.get("rilanci"))
            if dal is not None:
                a[idx < dal * 24] = np.nan
            cf = pd.Series(a[:, 3]).ffill().to_numpy()
            self.ore[j] = (a[:, 0], a[:, 1], a[:, 2], a[:, 3], cf, np.flatnonzero(np.isfinite(a[:, 0])))
            arch, nuovi, _, _ = sc._regolamenti(base, True)
            f = pd.concat([arch, nuovi], ignore_index=True)
            m = (f["ts"].to_numpy(np.int64) + 30_000) // 60_000
            ok = m < (vault.GIORNO_FINE + 1) * 1440
            if dal is not None:
                ok &= m >= dal * 1440
            if al is not None:
                ok &= m < al * 1440
            ordine = np.argsort(m[ok], kind="stable")
            self.fund[j] = (m[ok][ordine], f["tasso"].to_numpy(float)[ok][ordine])
            self.scarto[j] = float(sc.m5.scarto(s))
            self.filtro[j] = filtri.get(s.split("_prima_del_")[0])


def candidati(d: Dati, rami: list, ritardo: bool) -> tuple:
    """Il primo sfondamento di ogni moneta e settimana; conteggi per ramo e anno (prima di minimi e tetto)."""
    out, conti, extra = [], {}, Counter()
    for lato, m, verso in rami:
        conta = Counter()
        for L, j, la, k, P, s7 in d.liste:
            if la != lato:
                continue
            liv = P * (1 + verso * m * k)
            if liv <= 0:
                extra["livello_nullo"] += 1
                continue
            O, H, Lo = d.ore[j][:3]
            a, b = L * 24 + 1 - H0, L * 24 + 168 - H0
            tocca = np.flatnonzero(H[a:b] > liv) if verso > 0 else np.flatnonzero(Lo[a:b] < liv)
            if not len(tocca):
                continue
            q = a + int(tocca[0])
            conta[anno_di(L)] += 1
            stop = liv * (1 - verso * k)
            if ritardo:
                e = q + 1
                if e >= b or not np.isfinite(O[e]):
                    extra["ritardo_senza_entrata"] += 1
                    continue
                prezzo = float(O[e])
            else:
                e = q
                prezzo = float(max(liv, O[q]) if verso > 0 else min(liv, O[q]))
            out.append({"L": L, "j": j, "lato": verso, "e": e, "pin": prezzo, "stop": stop, "s7": s7, "moneta": d.sim[j], "ritardata": ritardo})
        conti[(lato, m, verso)] = [conta[a] for a in ANNI]
    return out, conti, extra


def percorso(d: Dati, c: dict) -> None:
    """Uscita di una posizione: (ora, prezzo, motivo); non dipende dalle altre."""
    O, H, Lo, C, cf, con_dati = d.ore[c["j"]]
    e, v, stop = c["e"], c["lato"], c["stop"]
    X = (c["L"] + 7) * 24 - H0
    if c["ritardata"] and v * (O[e] - stop) <= 0:
        c.update(x=e, pout=float(O[e]), motivo="stop")
        return
    h = e
    while True:
        if h >= N or not np.isfinite(O[h]):
            dopo = con_dati[con_dati >= h]
            if len(dopo):
                c.update(x=int(dopo[0]), pout=float(O[dopo[0]]), motivo="ore_mancanti")
            else:
                u = int(con_dati[-1])
                c.update(x=u, pout=float(C[u]), motivo="fine_dati")
            return
        if h == X:
            c.update(x=h, pout=float(O[h]), motivo="lunedi")
            return
        if (v > 0 and Lo[h] <= stop) or (v < 0 and H[h] >= stop):
            p = stop if h == e else (min(stop, O[h]) if v > 0 else max(stop, O[h]))
            c.update(x=h, pout=float(p), motivo="stop")
            return
        h += 1


def quantita(d: Dati, c: dict) -> float:
    """La quantità di una entrata da 50 USDT; 0 se il minimo di Binance non lo permette."""
    f, p = d.filtro[c["j"]], c["pin"]
    if f is None:
        return TAGLIA / p
    passo = f["passo_a_mercato"]
    q = math.floor(TAGLIA / p / passo + 1e-9) * passo
    return 0.0 if q < f["quantita_minima_a_mercato"] - 1e-9 or q * p < f["valore_minimo"] - 1e-9 else q


def simula(d: Dati, rami: list, ritardo: bool) -> dict:
    cand, conti, extra = candidati(d, rami, ritardo)
    cand.sort(key=lambda c: (c["e"], -c["s7"], c["moneta"]))
    ops, occupati = [], []
    salti = {"minimo": Counter(), "tetto": Counter()}
    for c in cand:
        q = quantita(d, c)
        if q <= 0:
            salti["minimo"][anno_di(c["L"])] += 1
            continue
        occupati = [x for x in occupati if x > c["e"]]
        if len(occupati) >= POSTI:
            salti["tetto"][anno_di(c["L"])] += 1
            continue
        percorso(d, c)
        occupati.append(c["x"] + (1 if c["motivo"] in ("stop", "fine_dati") else 0))
        c["q"] = q
        ops.append(c)

    realizzato, aperto, peggio, dentro = (np.zeros(N + 1) for _ in range(4))
    for c in ops:
        j, e, x, v, q, pin, pout = c["j"], c["e"], c["x"], c["lato"], c["q"], c["pin"], c["pout"]
        O, H, Lo, C, cf, _ = d.ore[j]
        costo = TAKER + d.scarto[j]
        lordo = v * q * (pout - pin)
        m, tasso = d.fund[j]
        a = np.searchsorted(m, (H0 + e) * 60, "right")
        b = np.searchsorted(m, (H0 + x) * 60, "right")
        pagato = np.zeros(x - e + 1)                                            # funding pagato entro ogni ora
        for mi, t in zip(m[a:b], tasso[a:b]):
            h = int(mi) // 60 - H0
            px = O[h] if np.isfinite(O[h]) else cf[h - 1]
            pagato[min(x, max(e, int(-(-mi // 60)) - H0)) - e:] += v * q * px * t
        ce, cu = q * pin * costo, q * pout * costo
        fp = float(pagato[-1])
        netto = lordo - ce - cu - fp
        c.update(lordo=lordo, spese=ce + cu, funding=-fp, netto=netto)
        realizzato[x] += netto
        if x > e:
            chiusura = cf[e:x]
            basso = (Lo if v > 0 else H)[e:x]
            basso = np.where(np.isfinite(basso), basso, chiusura)
            aperto[e:x] += v * q * (chiusura - pin) - ce - pagato[:-1]
            peggio[e:x] += v * q * (basso - pin) - ce - pagato[:-1]
            dentro[e:x] += 1
    reale = CAPITALE + np.cumsum(realizzato)[:N]
    E = reale + aperto[:N]
    Ep = np.minimum(E, reale + peggio[:N])
    picco = np.maximum.accumulate(np.concatenate([[CAPITALE], E]))[:-1]
    w = pd.Series(0.0, index=pd.Index(d.lunedi, name="giorno"))
    for c in ops:
        w.loc[c["L"]] += c["netto"] / CAPITALE
    return {"ops": ops, "w": w, "E": E, "Ep": Ep, "picco": picco, "dentro": dentro[:N], "conti": conti, "extra": dict(extra), "salti": salti}


def misure_ops(ops: list) -> dict:
    n = len(ops)
    x = np.array([c["netto"] for c in ops])
    vinte, perse = x[x > 0], x[x <= 0]
    return {"entrate": n, "netto": float(x.sum()), "lordo": float(sum(c["lordo"] for c in ops)), "spese": float(sum(c["spese"] for c in ops)),
            "funding": float(sum(c["funding"] for c in ops)), "durata_media_ore": float(np.mean([c["x"] - c["e"] for c in ops])) if n else None,
            "quota_vinte": float(len(vinte) / n) if n else None, "vincita_media": float(vinte.mean()) if len(vinte) else None,
            "perdita_media": float(perse.mean()) if len(perse) else None, "netto_medio": float(x.mean()) if n else None,
            "uscite": dict(Counter(c["motivo"] for c in ops))}


def descrivi(d: Dati, r: dict) -> dict:
    """Discese in frazione del capitale fisso di 1.000 (il conto a taglia fissa può andare sotto zero: il rapporto col massimo non ha senso)."""
    ops, w = r["ops"], r["w"]
    out = {"tutto": misure_ops(ops), "per_anno": {a: misure_ops([c for c in ops if anno_di(c["L"]) == a]) for a in ANNI}}
    anno_ora = pd.to_datetime((H0 + np.arange(N)) * 3600, unit="s").year.to_numpy()
    for a in ANNI:
        m = anno_ora == a
        prima = r["E"][np.flatnonzero(m)[0] - 1] if np.flatnonzero(m)[0] else CAPITALE
        pk = np.maximum.accumulate(np.concatenate([[prima], r["E"][m]]))[:-1]
        wa = w[[anno_di(x) == a for x in w.index]]
        out["per_anno"][a] |= {"discesa_orarie": float(((r["E"][m] - pk) / CAPITALE).min()), "discesa_peggiori": float(((r["Ep"][m] - pk) / CAPITALE).min()),
                               "sharpe": float(wa.mean() / wa.std() * math.sqrt(52)) if wa.std() > 0 else 0.0,
                               "saltate_minimo": r["salti"]["minimo"][a], "saltate_tetto": r["salti"]["tetto"][a]}
    pk_c = np.maximum.accumulate(np.concatenate([[CAPITALE], r["E"]]))[1:]
    out["tutto"] |= {"sharpe": float(w.mean() / w.std() * math.sqrt(52)), "composto": float(np.prod(1 + w.to_numpy()) - 1),
                     "discesa_orarie": float(((r["E"] - pk_c) / CAPITALE).min()), "discesa_peggiori": float(((r["Ep"] - r["picco"]) / CAPITALE).min()),
                     "settimana_peggiore": float(w.min()), "settimana_migliore": float(w.max()),
                     "settimane_con_entrate": len({c["L"] for c in ops}), "posizioni_insieme_max": int(r["dentro"].max()),
                     "saltate_minimo": sum(r["salti"]["minimo"].values()), "saltate_tetto": sum(r["salti"]["tetto"].values()),
                     "senza_filtri_di_Binance": sum(d.filtro[c["j"]] is None for c in ops)}
    ordinati = sorted(ops, key=lambda c: c["netto"])
    voce = lambda c: {"moneta": c["moneta"], "entrata": str(pd.Timestamp((H0 + c["e"]) * 3600, unit="s")), "lato": c["lato"],
                      "netto": round(c["netto"], 2), "motivo": c["motivo"]}
    out["perdite_peggiori"] = [voce(c) for c in ordinati[:5]]
    out["vincite_migliori"] = [voce(c) for c in ordinati[-5:][::-1]]
    out["netto_senza_le_5_migliori"] = float(sum(c["netto"] for c in ordinati[:-5]))
    if any(c["lato"] < 0 for c in ops):
        out["per_lato"] = {nome: misure_ops([c for c in ops if c["lato"] == v]) for nome, v in (("acquisti", 1), ("vendite", -1))}
    return out


def main() -> int:
    t_inizio = time.time()
    RIS.mkdir(exist_ok=True)
    cm = prove._commit()
    d = Dati()
    simulazioni = {n: simula(d, *v) for n, v in (VARIANTI | CONTROLLI).items()}
    # cancello (punto 13)
    visti = {}
    for r in simulazioni.values():
        visti |= {k: v for k, v in r["conti"].items()}
    assert visti == CANCELLO, f"cancello non passato: {visti}"
    print("cancello passato")

    basi = {n: d295.base_settimane(f) for n, f in BASI.items()}
    q = quota(d.pan, pd.Index(d295.LUNEDI), False)
    f5 = basi["F5"]
    gruppi = {"sotto_-5": f5 < -0.05, "da_-5_a_0": (f5 >= -0.05) & (f5 < 0), "da_0": f5 >= 0}
    ris = {}
    for nome, r in simulazioni.items():
        w = r["w"]
        assert abs(w.sum() * CAPITALE - sum(c["netto"] for c in r["ops"])) < 1e-6
        x = descrivi(d, r)
        x["gruppi_F5"] = {g: {"settimane": int(m.sum()), "media": float(w[m.to_numpy()].mean()),
                              "settimane_con_entrate": int((w[m.to_numpy()] != 0).sum()),
                              "somma_per_anno": {a: float(w[m.to_numpy() & np.array([anno_di(i) == a for i in w.index])].sum()) for a in ANNI}}
                          for g, m in gruppi.items()}
        x["extra"] = r["extra"]
        ris[nome] = x
        giorni_uscita = [(H0 + c["x"]) // 24 for c in r["ops"]]
        tab = pd.DataFrame({"giorno_uscita": giorni_uscita, "lunedi": [c["L"] for c in r["ops"]], "moneta": [c["moneta"] for c in r["ops"]],
                            "lato": [c["lato"] for c in r["ops"]]})
        for k in ("e", "x"):
            tab["entrata" if k == "e" else "uscita"] = pd.to_datetime([(H0 + c[k]) * 3600 for c in r["ops"]], unit="s").astype(str)
        for k in ("pin", "stop", "pout", "motivo", "q", "lordo", "spese", "funding", "netto"):
            tab[k] = [c[k] for c in r["ops"]]
        vault.controlla_serie(pd.Series(0, index=giorni_uscita))
        vault.controlla_serie(w, "settimane")
        tab.to_csv(RIS / f"operazioni_{nome}.csv.gz", index=False, float_format="%.10g")
        w.rename("netto").to_frame().to_csv(RIS / f"settimane_{nome}.csv.gz")

    for n in VARIANTI:
        ris[n]["compagna"] = {}
        for nb, b in basi.items():
            c = simulazioni[n]["w"]
            x = d305.compagna(c, b, q)
            x["correlazione"] = float(np.corrcoef(b, c)[0, 1])
            x["criteri_passati"] = sum(x[k] for k in ("a_sharpe_piu_0_10", "b_discesa", "c_anni_negativi", "d_meglio_base_piu_btc", "e_contro_il_caso"))
            x["passa_con_i_gruppi"] = bool(x["passa"] and ris[n]["gruppi_F5"]["sotto_-5"]["media"] > 0)
            ris[n]["compagna"][nb] = x
    serie = {f"328 {n}": simulazioni[n]["w"] for n in VARIANTI}
    ex = ast.esame(serie, list(serie))
    for n in VARIANTI:
        ris[n]["esame"] = ex["candidate"][f"328 {n}"]["in_vigore"]
    motivo_non_regge = ris["riferimento"]["tutto"]["netto"] >= ris["A"]["tutto"]["netto"]
    (RIS / "misure.json").write_text(json.dumps({"risultati": ris, "cancello": {str(k): v for k, v in visti.items()},
                                                 "motivo_non_regge": motivo_non_regge}, indent=1, ensure_ascii=False, default=float) + "\n")
    for n, (rami, _) in VARIANTI.items():
        x = ris[n]
        e = x["esame"]
        passate = [b for b, c in x["compagna"].items() if c["passa_con_i_gruppi"]]
        misure = {k: x["tutto"][k] for k in ("netto", "lordo", "spese", "funding", "sharpe", "composto", "discesa_orarie", "discesa_peggiori")}
        misure |= {"netto_per_anno": {a: x["per_anno"][a]["netto"] for a in ANNI}, "probabilita": e["probabilita"], "t": e["t"],
                   "media_sotto_-5": x["gruppi_F5"]["sotto_-5"]["media"], "compagna_criteri": {b: c["criteri_passati"] for b, c in x["compagna"].items()},
                   "compagna_passa": passate, "netto_riferimento": ris["riferimento"]["tutto"]["netto"], "netto_ritardo": ris["ritardo"]["tutto"]["netto"]}
        prove.registra(ID, n, {"rami": [list(r) for r in rami], "taglia": TAGLIA, "capitale": CAPITALE, "posti": POSTI, "periodo": "2021-01-04..2024-12-29"},
                       "candele di 1 ora, settimane", x["tutto"]["entrate"], misure,
                       f"sola: {e['esito']}; compagna: {', '.join(passate) if passate else 'no'}",
                       note="controlli riferimento e ritardo calcolati una volta, riportati accanto" + ("; il motivo non regge" if motivo_non_regge else ""),
                       commit=cm)
    for n, x in ris.items():
        t = x["tutto"]
        print(n, t["entrate"], "netto", round(t["netto"], 1), [round(x["per_anno"][a]["netto"], 1) for a in ANNI], "sh", round(t["sharpe"], 2),
              "disc", round(t["discesa_peggiori"], 3), "gruppi", [round(g["media"] * 100, 3) for g in x["gruppi_F5"].values()])
        if "compagna" in x:
            print("  esame", x["esame"]["esito"], round(x["esame"]["probabilita"], 3), round(x["esame"]["t"], 2),
                  {b: "".join("1" if c[k] else "0" for k in ("a_sharpe_piu_0_10", "b_discesa", "c_anni_negativi", "d_meglio_base_piu_btc", "e_contro_il_caso"))
                   for b, c in x["compagna"].items()})
    print("motivo non regge:", motivo_non_regge, "secondi", round(time.time() - t_inizio))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
