"""Prova 354 (TRECENTOCINQUANTAQUATTRESIMA.md): la falsa rottura del minimo e del massimo di 20 giorni. Solo 2021-2024.

Uso: python3 -m research.programma7.trecentocinquantaquattresima
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma6 import asticella
from research.src import lettori, vault
from research.src.prove import registra

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_trecentocinquantaquattresima"
ID, SEME, ESTRAZIONI = "trecentocinquantaquattresima", 354, 200
DAL, AL = "2021-01-01", "2024-12-31"
QUOTA, POSTI, TENUTA, N_UNIVERSO, FINESTRA = 0.05, 20, 5, 100, 30
COMM, SCARTO_SEVERO, FUNDING_MANCANTE = 0.0005, 0.001, 0.0005
VERSIONI = {"A": (1, -1), "B": (1,), "C": (-1,)}
GIORNO_MS = 86_400_000


def giorno(s: str) -> int:
    return (pd.Timestamp(s) - pd.Timestamp("1970-01-01")).days


def anno(g) -> np.ndarray:
    return pd.to_datetime(np.asarray(g) * 86400, unit="s").year.to_numpy()


class Dati:
    def __init__(self):
        p = lettori.giornaliere()
        self.nomi, self.t0 = list(p["simboli"]), int(p["t0"])
        self.O, self.H, self.L, self.C, self.V = (p[c] for c in ("open", "high", "low", "close", "quote_volume"))
        self.stimato = p["funding_stimato"]
        self.vivo = np.isfinite(self.C) & (self.V > 0)
        self.T, self.N = self.C.shape
        self.ultimo = np.array([np.flatnonzero(self.vivo[:, j])[-1] if self.vivo[:, j].any() else -1 for j in range(self.N)])
        minimi = json.loads((vault.RADICE / "research" / "src" / "minimi_binance.json").read_text())["filtri"]
        self.minimo, self.passo, self.senza_filtro = np.full(self.N, 5.0), np.zeros(self.N), set()
        for j, n in enumerate(self.nomi):
            f = minimi.get(n.split("_prima_del_")[0])
            if f:
                self.minimo[j], self.passo[j] = f["valore_minimo"], f["passo"]
            else:
                self.senza_filtro.add(j)
        self.scarto = np.array([0.0001 if n in ("BTCUSDT", "ETHUSDT", "SOLUSDT") else 0.0002 for n in self.nomi])
        self._ore, self._fun = {}, {}
        self.senza_ore, self.senza_funding = set(), set()

    def ore(self, j):
        if j not in self._ore:
            try:
                d = lettori.ore(self.nomi[j])
                self._ore[j] = (d.index.to_numpy(np.int64), d["open"].to_numpy(), d["high"].to_numpy(), d["low"].to_numpy())
            except lettori.DatoMancante:
                self.senza_ore.add(self.nomi[j])
                self._ore[j] = (np.zeros(0, np.int64),) * 4
        return self._ore[j]

    def funding(self, j):
        """(millisecondi arrotondati al minuto, tasso)."""
        if j not in self._fun:
            try:
                d = lettori.funding(self.nomi[j])
                self._fun[j] = (((d["ts"].to_numpy(np.int64) + 30_000) // 60_000) * 60_000, d["tasso"].to_numpy(float))
            except lettori.DatoMancante:
                self.senza_funding.add(self.nomi[j])
                self._fun[j] = (np.zeros(0, np.int64), np.zeros(0))
        return self._fun[j]


def universo_e_segnali(D: Dati, fino: int | None = None):
    """Per ogni giorno d (indice): universo (ordinato per volume mediano), comprati e venduti. Usa solo i giorni fino a d."""
    fino = D.T if fino is None else fino
    ordine, segnali = {}, {}
    nomi = np.array(D.nomi)
    for d in range(giorno("2020-12-31") - D.t0, min(fino, giorno(AL) - D.t0 + 1)):
        ok = D.vivo[d - FINESTRA:d].all(0)
        idx = np.flatnonzero(ok)
        med = np.round(np.median(D.V[d - FINESTRA:d, idx], axis=0), 12)
        idx = idx[np.lexsort((nomi[idx], -med))][:N_UNIVERSO]
        ordine[d] = idx
        x = idx[D.vivo[d, idx]]
        m, M = D.L[d - 20:d, x].min(0), D.H[d - 20:d, x].max(0)
        lungo = (D.L[d - 3:d, x].min(0) > m) & (D.L[d, x] < m) & (D.C[d, x] > m)
        corto = (D.H[d - 3:d, x].max(0) < M) & (D.H[d, x] > M) & (D.C[d, x] < M)
        segnali[d] = [(int(j), 1 if a else -1) for j, a, b in zip(x, lungo, corto) if a != b]      # già in ordine di volume
    return ordine, segnali


def conta_casi(D: Dati, segnali: dict) -> dict:
    """Operazioni senza sovrapposizioni per moneta e per lato, senza limite dei posti, in tre letture."""
    out = {}
    for lato in (1, -1):
        conti = {k: {} for k in ("tenuta_con_stop", "cinque_giorni_fissi", "segnali")}
        libero, libero5 = {}, {}
        for d in sorted(segnali):
            e = d + 1
            a = int(anno([D.t0 + e])[0])
            if not 2021 <= a <= 2024:
                continue
            for j, s in segnali[d]:
                if s != lato:
                    continue
                conti["segnali"][a] = conti["segnali"].get(a, 0) + 1
                if e >= libero5.get(j, 0):
                    conti["cinque_giorni_fissi"][a] = conti["cinque_giorni_fissi"].get(a, 0) + 1
                    libero5[j] = e + TENUTA + 1
                stop = D.L[d, j] if s == 1 else D.H[d, j]
                if e < libero.get(j, 0) or not D.vivo[e, j] or not s * (D.O[e, j] - stop) > 0:
                    continue
                conti["tenuta_con_stop"][a] = conti["tenuta_con_stop"].get(a, 0) + 1
                libero[j] = e + TENUTA + 1
                for g in range(e, min(e + TENUTA, D.T)):
                    if D.vivo[g, j] and (D.L[g, j] <= stop if s == 1 else D.H[g, j] >= stop):
                        libero[j] = g + 1
                        break
        out["comprato" if lato == 1 else "venduto"] = conti
    return out


def simula(D: Dati, ordini_di, posti: int | None = POSTI, severo: bool = False) -> dict:
    """Il conto giorno per giorno. ``ordini_di(e, occupate)`` -> lista di (moneta, lato, stop, frazione o None) in ordine di precedenza."""
    i0, i1 = giorno(DAL) - D.t0, giorno(AL) - D.t0
    cassa, pos, ops = 1000.0, [], []
    n = i1 - i0 + 1
    netto_g, lordo_g, spese_g, fun_g, val, peggio = (np.zeros(n) for _ in range(6))
    cont = {k: 0 for k in ("ordini", "senza_posto", "senza_scambi", "oltre_lo_stop", "sotto_minimo", "ridotti", "ore_mancanti",
                            "funding_mancante", "senza_filtro")}
    prima = 1000.0

    def ultima_chiusura(j, e):
        k = e - 1
        while not D.vivo[k, j]:
            k -= 1
        return D.C[k, j]

    def costo(j):
        return COMM + (SCARTO_SEVERO if severo else D.scarto[j])

    def paga_funding(p, dopo_ms, fino_ms, k):
        nonlocal cassa
        ts, tasso = D.funding(p["j"])
        a, b = np.searchsorted(ts, dopo_ms, "right"), np.searchsorted(ts, fino_ms, "right")
        for t, r in zip(ts[a:b], tasso[a:b]):
            g = int(t // GIORNO_MS) - D.t0
            prezzo = D.O[g, p["j"]] if g < D.T and D.vivo[g, p["j"]] else p["segno_ultimo"]
            f = p["lato"] * p["q"] * prezzo * r
            cassa -= f
            p["funding"] += f
            fun_g[k] += f

    def chiudi(p, prezzo, e, tipo, k):
        nonlocal cassa
        lordo = p["lato"] * p["q"] * (prezzo - p["entrata"])
        fee = p["q"] * prezzo * costo(p["j"])
        cassa += lordo - fee
        spese_g[k] += fee
        lordo_g[k] += p["lato"] * p["q"] * (prezzo - p["segno_ultimo"])
        p["spese"] += fee
        ops.append((D.t0 + e, D.t0 + p["e"], D.nomi[p["j"]], p["lato"], p["entrata"], prezzo, p["q"] * p["entrata"], lordo, p["spese"],
                    p["funding"], lordo - p["spese"] - p["funding"], tipo, p["nozionale_frazione"], p["stop"], p["j"]))

    for e in range(i0, i1 + 1):
        k, g = e - i0, D.t0 + e
        segno = {id(p): (D.O[e, p["j"]] if D.vivo[e, p["j"]] else p["segno_ultimo"]) for p in pos}
        E = cassa + sum(p["lato"] * p["q"] * (segno[id(p)] - p["entrata"]) for p in pos)
        occupate = {p["j"] for p in pos}                      # chi esce a quest'ora vale ancora in posizione
        restano = []
        for p in pos:
            if e >= p["uscita"] and D.vivo[e, p["j"]]:
                chiudi(p, D.O[e, p["j"]], e, "tempo", k)
            else:
                restano.append(p)
        pos = restano
        ordini = ordini_di(e, occupate)
        cont["ordini"] += len(ordini)
        if posti is not None:
            liberi = max(0, posti - len(pos))
            cont["senza_posto"] += max(0, len(ordini) - liberi)
            ordini = ordini[:liberi]
        lordo_aperto = sum(p["q"] * segno[id(p)] for p in pos)
        for j, lato, stop, fraz in ordini:
            if not D.vivo[e, j]:
                cont["senza_scambi"] += 1
                continue
            prezzo = D.O[e, j]
            if not lato * (prezzo - stop) > 0:
                cont["oltre_lo_stop"] += 1
                continue
            if fraz is None:
                voluto, spazio = QUOTA * E, E - lordo_aperto
                nozionale = max(0.0, min(voluto, spazio))
                ridotto = nozionale < voluto - 1e-9
            else:
                nozionale, ridotto = fraz * E, False
            q = nozionale / prezzo
            if D.passo[j] > 0:
                q = np.floor(q / D.passo[j] + 1e-9) * D.passo[j]
            if q <= 0 or q * prezzo < D.minimo[j]:
                cont["sotto_minimo"] += 1
                continue
            cont["ridotti"] += int(ridotto)
            cont["senza_filtro"] += int(j in D.senza_filtro)
            fee = q * prezzo * costo(j)
            cassa -= fee
            spese_g[k] += fee
            lordo_aperto += q * prezzo
            pos.append({"j": j, "lato": lato, "q": q, "entrata": prezzo, "stop": stop, "e": e, "uscita": e + TENUTA, "spese": fee,
                        "funding": 0.0, "segno_ultimo": prezzo, "nozionale_frazione": q * prezzo / E})
        restano, male = [], 0.0
        for p in pos:
            j, lato, stop = p["j"], p["lato"], p["stop"]
            if not D.vivo[e, j]:
                restano.append(p)
                continue
            nuova = p["e"] == e
            if not nuova:
                lordo_g[k] += lato * p["q"] * (D.O[e, j] - p["segno_ultimo"])
                p["segno_ultimo"] = D.O[e, j]
            if D.stimato[e, j]:
                f = 3 * FUNDING_MANCANTE * p["q"] * D.O[e, j]
                cassa -= f
                p["funding"] += f
                fun_g[k] += f
                cont["funding_mancante"] += 1
            toccato = D.L[e, j] <= stop if lato == 1 else D.H[e, j] >= stop
            if toccato:
                h, o, hi, lo = D.ore(j)
                a, b = np.searchsorted(h, g * 24), np.searchsorted(h, (g + 1) * 24)
                quali = np.flatnonzero(lo[a:b] <= stop) if lato == 1 else np.flatnonzero(hi[a:b] >= stop)
                if len(quali):
                    ora, apertura = int(h[a + quali[0]]), o[a + quali[0]]
                else:
                    cont["ore_mancanti"] += 1
                    ora, apertura = (g + 1) * 24, D.O[e, j]
                if nuova and ora == g * 24:
                    prezzo = stop
                else:
                    prezzo = min(stop, apertura) if lato == 1 else max(stop, apertura)
                paga_funding(p, g * GIORNO_MS, ora * 3_600_000, k)
                chiudi(p, prezzo, e, "stop_primo_giorno" if nuova else "stop_dopo", k)
                continue
            lordo_g[k] += lato * p["q"] * (D.C[e, j] - p["segno_ultimo"])
            p["segno_ultimo"] = D.C[e, j]
            male += lato * p["q"] * ((D.L[e, j] if lato == 1 else D.H[e, j]) - D.C[e, j])      # quanto peggio della chiusura
            paga_funding(p, g * GIORNO_MS, (g + 1) * GIORNO_MS if e < i1 else (g + 1) * GIORNO_MS - 1, k)
            restano.append(p)
        pos, restano = restano, []
        for p in pos:
            if e == i1:
                chiudi(p, p["segno_ultimo"], e, "fine_periodo", k)
            elif D.ultimo[p["j"]] <= e:
                chiudi(p, p["segno_ultimo"], e, "moneta_sparita", k)
            else:
                restano.append(p)
        pos = restano
        V = cassa + sum(p["lato"] * p["q"] * (p["segno_ultimo"] - p["entrata"]) for p in pos)
        val[k] = V
        peggio[k] = V + male
        netto_g[k] = V / prima - 1
        prima = V
        if V <= 0:
            raise RuntimeError(f"conto a zero il giorno {g}")
    col = ["uscita", "entrata_giorno", "simbolo", "lato", "entrata", "prezzo_uscita", "nozionale", "lordo", "spese", "funding", "netto",
           "tipo", "frazione", "stop", "j"]
    return {"giorni": pd.DataFrame({"netto": netto_g, "lordo": lordo_g, "spese": spese_g, "funding": fun_g, "conto": val, "peggio": peggio},
                                   index=np.arange(giorno(DAL), giorno(AL) + 1)),
            "ops": pd.DataFrame(ops, columns=col), "contatori": cont}


# ---- ordini ----
def ordini_segnale(D, segnali, lati):
    def f(e, occupate):
        d = e - 1
        return [(j, s, D.L[d, j] if s == 1 else D.H[d, j], None) for j, s in segnali[d] if s in lati and j not in occupate]
    return f


def ordini_ritardati(D, ops):
    per_giorno = {}
    for r in ops.sort_values(["entrata_giorno"], kind="stable").itertuples(index=False):
        per_giorno.setdefault(r.entrata_giorno - D.t0 + 1, []).append((r.j, r.lato, r.stop, r.frazione))
    return lambda e, occupate: per_giorno.get(e, [])


def ordini_a_caso(D, universo, ops, rng):
    quanti = ops.groupby(["entrata_giorno", "lato"]).size().to_dict()

    def f(e, occupate):
        d, out, prese = e - 1, [], set(occupate)
        for lato in (1, -1):
            n = quanti.get((D.t0 + e, lato), 0)
            if not n:
                continue
            x = universo[d]
            stop = D.L[d, x] if lato == 1 else D.H[d, x]
            buone = D.vivo[d, x] & D.vivo[e, x] & (lato * (D.O[e, x] - stop) > 0)
            scelta = [(int(j), s) for j, s, b in zip(x, stop, buone) if b and int(j) not in prese]
            for i in rng.choice(len(scelta), size=min(n, len(scelta)), replace=False):
                out.append((scelta[i][0], lato, scelta[i][1], None))
                prese.add(scelta[i][0])
        return out
    return f


# ---- misure ----
def sett(g: pd.DataFrame) -> pd.Series:
    x = g["netto"]
    x = x[(x.index >= giorno("2021-01-04")) & (x.index <= giorno("2024-12-29"))]
    lun = ((x.index.to_numpy() + 3) // 7) * 7 - 3
    return (1 + x).groupby(lun).prod() - 1


def discesa(v: np.ndarray, basso: np.ndarray | None = None) -> float:
    cima = np.maximum.accumulate(np.concatenate([[1000.0], v]))
    b = v if basso is None else basso
    return float(min(0.0, (b / cima[:-1] - 1).min()))


def misure(r: dict) -> dict:
    g, o, w = r["giorni"], r["ops"], sett(r["giorni"])
    x = g["netto"]
    return {"composto": float((1 + x).prod() - 1), "somma_settimane": float(w.sum()), "conto_finale": float(g["conto"].iloc[-1]),
            "discesa": discesa(g["conto"].to_numpy()), "discesa_prezzi_peggiori": discesa(g["conto"].to_numpy(), g["peggio"].to_numpy()),
            "sharpe_365": float(x.mean() / x.std(ddof=1) * np.sqrt(365)), "sharpe_52": float(w.mean() / w.std(ddof=1) * np.sqrt(52)),
            "operazioni": int(len(o)), "lordo_usdt": float(o["lordo"].sum()), "spese_usdt": float(o["spese"].sum()),
            "funding_usdt": float(o["funding"].sum()), "netto_usdt": float(o["netto"].sum()),
            "costo_medio_per_operazione": float((o["spese"] / o["nozionale"]).mean())}


def per_anno_tab(r: dict) -> dict:
    g, o = r["giorni"], r["ops"]
    ag, ao, out = anno(g.index), anno(o["uscita"]), {}
    for a in (2021, 2022, 2023, 2024):
        gg, oo = g[ag == a], o[ao == a]
        v, no = oo["netto"] / oo["nozionale"], oo["nozionale"]
        prima = g["conto"][g.index < gg.index[0]]
        base = float(prima.iloc[-1]) if len(prima) else 1000.0
        cima = np.maximum.accumulate(np.concatenate([[base], gg["conto"].to_numpy()]))[:-1]
        out[a] = {"netto_composto": float((1 + gg["netto"]).prod() - 1), "netto_somma_giorni": float(gg["netto"].sum()),
                  "lordo_usdt": float(gg["lordo"].sum()), "spese_usdt": float(gg["spese"].sum()), "funding_usdt": float(gg["funding"].sum()),
                  "discesa": float(min(0, (gg["conto"].to_numpy() / cima - 1).min())),
                  "entrate": int((anno(o["entrata_giorno"]) == a).sum()), "uscite": int(len(oo)),
                  "durata_media_giorni": float((oo["uscita"] - oo["entrata_giorno"]).mean()), "quota_vinte": float((oo["netto"] > 0).mean()),
                  "vincita_media": float(v[v > 0].mean()), "perdita_media": float(v[v <= 0].mean()), "media_per_operazione": float(v.mean()),
                  "lordo_per_operazione": float((oo["lordo"] / no).mean()), "spese_per_operazione": float((oo["spese"] / no).mean()),
                  "uscite_per_tipo": oo["tipo"].value_counts().to_dict()}
    return out


def senza_migliori(g: pd.DataFrame, n: int = 5) -> dict:
    x = g["netto"].copy()
    x[x.nlargest(n).index] = 0.0
    return {"composto": float((1 + x).prod() - 1), "per_anno": {int(a): float((1 + v).prod() - 1) for a, v in x.groupby(anno(x.index))}}


def controlla_sguardo(D, universo, segnali) -> int:
    """Gli ordini rifatti con il pannello tagliato al giorno d sono identici a quelli del conto intero."""
    import copy
    diversi = 0
    for data in ("2021-03-07", "2022-05-08", "2023-08-06", "2024-11-10"):
        d = giorno(data) - D.t0
        E = copy.copy(D)
        E.O, E.H, E.L, E.C, E.V, E.vivo = (a[:d + 1] for a in (D.O, D.H, D.L, D.C, D.V, D.vivo))
        E.T = d + 1
        u, s = universo_e_segnali(E, d + 1)
        diversi += int(s[d] != segnali[d] or not np.array_equal(u[d], universo[d]))
    return diversi


def main():
    RIS.mkdir(exist_ok=True)
    D = Dati()
    universo, segnali = universo_e_segnali(D)
    fuori = {"conteggi": conta_casi(D, segnali), "sguardo_nel_futuro_diversi": controlla_sguardo(D, universo, segnali),
             "monete_universo": {data: int(len(universo[giorno(data) - D.t0])) for data in ("2021-01-01", "2022-01-01")}, "versioni": {}}
    serie, sim = {}, {}
    for nome, lati in VERSIONI.items():
        r = sim[nome] = simula(D, ordini_segnale(D, segnali, lati))
        serie[nome] = sett(r["giorni"])
        vault.controlla_serie(serie[nome], "settimane")
        vault.controlla_serie(r["giorni"], "giorni")
        serie[nome].rename("netto").to_csv(RIS / f"settimane_{nome}.csv", index_label="lunedi")
        r["giorni"].to_csv(RIS / f"giorni_{nome}.csv", index_label="giorno")
        r["ops"].drop(columns="j").to_csv(RIS / f"operazioni_{nome}.csv", index=False)
    es = asticella.esame(serie, list(serie), base=({}, []))["candidate"]
    for nome, lati in VERSIONI.items():
        r = sim[nome]
        m = misure(r)
        v = {"misure": m, "per_anno": per_anno_tab(r), "esame": es[nome]["in_vigore"], "contatori": r["contatori"]}
        v["ritardo"] = ritardo(D, r["ops"])
        sev = simula(D, ordini_segnale(D, segnali, lati), severo=True)
        v["conto_severo"] = {"misure": misure(sev), "per_anno": {a: x["netto_composto"] for a, x in per_anno_tab(sev).items()}}
        v["senza_5_giorni"] = senza_migliori(r["giorni"])
        rng = np.random.default_rng(SEME)
        caso = []
        for _ in range(ESTRAZIONI):
            c = simula(D, ordini_a_caso(D, universo, r["ops"], rng), posti=None)
            w, x = sett(c["giorni"]), c["giorni"]["netto"]
            caso.append((float((1 + x).prod() - 1), float(w.mean() / w.std(ddof=1) * np.sqrt(52)), len(c["ops"]),
                         float((c["ops"]["lordo"] / c["ops"]["nozionale"]).mean())))
        caso = pd.DataFrame(caso, columns=["composto", "sharpe_52", "operazioni", "lordo_medio"])
        caso.to_csv(RIS / f"caso_{nome}.csv", index=False)
        v["controllo_a_caso"] = {"estrazioni": ESTRAZIONI, "composto_mediano": float(caso["composto"].median()),
                                 "composto_95": float(caso["composto"].quantile(0.95)),
                                 "quota_sotto_la_versione_composto": float((caso["composto"] < m["composto"]).mean()),
                                 "sharpe_mediano": float(caso["sharpe_52"].median()),
                                 "quota_sotto_la_versione_sharpe": float((caso["sharpe_52"] < m["sharpe_52"]).mean()),
                                 "operazioni_medie": float(caso["operazioni"].mean()), "lordo_medio_operazione": float(caso["lordo_medio"].mean()),
                                 "lordo_medio_versione": float((r["ops"]["lordo"] / r["ops"]["nozionale"]).mean())}
        o = r["ops"]
        v["peggiori"] = o.nsmallest(5, "netto")[["uscita", "simbolo", "lato", "netto", "nozionale", "tipo"]].to_dict("records")
        v["per_lato"] = {("comprato" if s == 1 else "venduto"): {c: float(q[c].sum()) for c in ("lordo", "spese", "funding", "netto")} | {
            "operazioni": int(len(q)), "netto_per_anno": {int(a): float(z) for a, z in q["netto"].groupby(anno(q["uscita"])).sum().items()}}
            for s, q in o.groupby("lato")}
        g = r["giorni"]
        v["fuori_esame_usdt"] = {"1-3 gennaio 2021": float(g["conto"].iloc[2] - 1000),
                                 "30-31 dicembre 2024": float(g["conto"].iloc[-1] - g["conto"].iloc[-3])}
        fuori["versioni"][nome] = v
        esito = es[nome]["in_vigore"]["esito"]
        registra(ID, nome, {"versione": nome, "lati": list(lati), "quota": QUOTA, "posti": POSTI, "tenuta_giorni": TENUTA,
                            "finestra": 20, "universo": N_UNIVERSO, "dal": DAL, "al": AL}, "1g", m["operazioni"],
                 {k: m[k] for k in ("composto", "somma_settimane", "discesa", "sharpe_52", "spese_usdt", "funding_usdt")}
                 | {"t": es[nome]["in_vigore"]["t"], "probabilita": es[nome]["in_vigore"]["probabilita"]}, esito, "prima esecuzione", seme=SEME)
    fuori["senza_ore"], fuori["senza_funding"] = sorted(D.senza_ore), sorted(D.senza_funding)
    (RIS / "riassunto.json").write_text(json.dumps(fuori, indent=1, default=float, ensure_ascii=False))
    for nome, v in fuori["versioni"].items():
        m, e = v["misure"], v["esame"]
        print(nome, f"composto {m['composto']:.1%} somma {m['somma_settimane']:.1%} disc {m['discesa']:.1%} sh {m['sharpe_52']:.2f} "
              f"t {e['t']:.2f} p {e['probabilita']:.2f} op {m['operazioni']}", e["esito"][:90])


def ritardo(D: Dati, ops: pd.DataFrame) -> dict:
    """Entrata un giorno dopo e uscita a tempo un giorno dopo, stesse operazioni e stessa frazione del conto, stop invariato."""
    r = simula(D, ordini_ritardati(D, ops), posti=None)
    return {"misure": misure(r), "per_anno": {a: x["netto_composto"] for a, x in per_anno_tab(r).items()}, "contatori": r["contatori"]}


if __name__ == "__main__":
    main()
