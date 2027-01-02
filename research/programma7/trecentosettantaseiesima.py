"""Prova 376, l'altalena: le piccole al contrario delle cinque grandi. Regole: TRECENTOSETTANTASEIESIMA.md.

    python3 -m research.programma7.trecentosettantaseiesima

Le date sono parametri (INIZIO, FINE). Funding valutato all'apertura dell'ora del regolamento.
"""
from __future__ import annotations

import datetime as dt
import json

import numpy as np
import pandas as pd

from research.programma6 import asticella
from research.src import lettori as le
from research.src import prove, vault

FUORI = vault.RADICE / "research" / "programma7" / "risultati_trecentosettantaseiesima"
SEME = 376
ESTRAZIONI = 200
MINIMI = json.loads((vault.RADICE / "research" / "src" / "minimi_binance.json").read_text())["filtri"]


def giorno(a, m, g):
    return (dt.date(a, m, g) - dt.date(1970, 1, 1)).days


INIZIO, FINE = giorno(2021, 1, 1), giorno(2024, 12, 31)


def lunedi(g):
    return ((g + 3) // 7) * 7 - 3


class Mondo:
    """Pannello, classifiche, stati e prezzi di un periodo."""

    def __init__(self, pan):
        self.t0 = int(pan["t0"])
        self.nomi = list(pan["simboli"])
        self.o, self.c, self.v = (np.asarray(pan[k], float) for k in ("open", "close", "quote_volume"))
        self.h = np.asarray(pan.get("high", self.c), float)
        self.l = np.asarray(pan.get("low", self.c), float)
        self.T, self.N = self.c.shape
        self.vivo = (self.v > 0) & np.isfinite(self.c)
        self.apribile = (self.v > 0) & np.isfinite(self.o)
        self.ultimo = np.array([np.flatnonzero(self.vivo[:, j])[-1] if self.vivo[:, j].any() else -1 for j in range(self.N)])
        self.filtri = [MINIMI.get(n.split("_prima_del_")[0], {}) for n in self.nomi]
        self.passo = [f.get("passo", 0.0) for f in self.filtri]
        self.minimo = [f.get("valore_minimo", 5.0) for f in self.filtri]
        self.stimato = np.asarray(pan.get("funding_stimato", np.zeros_like(self.c)), bool)
        self.ord = {}                      # ultima riga della finestra -> classifica crescente
        for k in range(29, self.T):
            ok = np.flatnonzero(self.vivo[k - 29:k + 1].all(0))
            med = np.round(np.median(self.v[k - 29:k + 1][:, ok], axis=0), 12)
            lista = [j for _, _, j in sorted(zip(med, [self.nomi[j] for j in ok], ok))]
            self.ord[k] = lista[-100:]

    def gruppi(self, fin):
        """(grandi, piccole) dalla classifica che finisce alla riga ``fin``."""
        a = self.ord.get(fin, [])
        if len(a) < 10:
            return [], []
        n = len(a) - 50 if len(a) == 100 else len(a) // 2
        return a[-5:], a[:n]

    def rend(self, j, t, passo=1):
        if t - passo < 0 or not (self.vivo[t, j] and self.vivo[t - passo, j]):
            return np.nan
        return self.c[t, j] / self.c[t - passo, j] - 1

    def media_grandi(self, fin, t, passo=1):
        g = [x for x in (self.rend(j, t, passo) for j in self.gruppi(fin)[0]) if np.isfinite(x)]
        return float(np.mean(g)) if g else np.nan

    def stati(self):
        """Stato (verso atteso delle piccole: +1, -1, 0) per ogni riga di decisione; A, B giornalieri, C al lunedì."""
        G = np.full(self.T, np.nan)
        for t in range(30, self.T):
            G[t] = self.media_grandi(t - 1, t)
        A = np.zeros(self.T, int)
        for d in range(92, self.T):
            prima = G[d - 91:d - 1]
            if np.isfinite(prima).all() and np.isfinite(G[d - 1]):
                s = prima.std(ddof=1)
                A[d] = -1 if G[d - 1] > s else 1 if G[d - 1] < -s else 0
        C = np.zeros(self.T, int)
        for d in range(31, self.T):
            if (d + self.t0 + 3) % 7 == 0:
                x = self.media_grandi(d - 1, d - 1, 7)
                C[d] = 0 if not np.isfinite(x) or x == 0 else (-1 if x > 0 else 1)
        return {"A": A, "B": np.where(A > 0, 1, 0), "C": C}


def motore(m, stato, settimanale, inizio, fine, capitale=1000.0, comm=0.0005, scarto=None, FV=None, ora1=None, registro=False):
    """Conto composto giorno per giorno. ``inizio``, ``fine``: righe del pannello (comprese). ``ora1``: prezzo delle 01:00 (ritardo)."""
    E = float(capitale)
    q, p, op = {}, {}, {}
    giorni, ops = [], []
    salti = {"minimo": 0, "passo_zero": 0, "stimati": 0, "funding_stimato_usdt": 0.0, "sparite": 0}
    costo_tot = scambiato = 0.0
    picco_peg = E
    dd_peg = 0.0

    def costo_di(j):
        if scarto is not None:
            return comm + scarto
        return comm + (0.0001 if m.nomi[j] in ("BTCUSDT", "ETHUSDT", "SOLUSDT") else 0.0002)

    def scambia(j, nuovo, prezzo, k, lato, col, tipo="tempo"):
        nonlocal E, costo_tot, scambiato
        prima = q.get(j, 0.0)
        delta = nuovo - prima
        if delta == 0:
            return
        val = abs(delta) * prezzo
        f = val * costo_di(j)
        E -= f
        costo_tot += f
        scambiato += val
        col[lato]["spese"] += f
        if prima == 0:
            op[j] = [k, int(np.sign(nuovo)), -f, lato, val]
        else:
            op[j][2] -= f
        if nuovo == 0:
            q.pop(j)
            o = op.pop(j)
            if registro:
                ops.append((k + m.t0, m.nomi[j], o[1], o[3], o[0] + m.t0, o[2], o[4], tipo))
        else:
            q[j] = nuovo

    for k in range(inizio, fine + 1):
        E0 = E
        col = {s: {"lordo": 0.0, "spese": 0.0, "funding": 0.0} for s in ("piccole", "grandi")}
        # 1. posizioni di ieri fino al prezzo di esecuzione di oggi
        for j in list(q):
            if m.apribile[k, j]:
                px = m.o[k, j]
                if ora1 is not None and np.isfinite(ora1[k, j]):
                    px = ora1[k, j]
                g = q[j] * (px - p[j])
                E += g
                op[j][2] += g
                col[op[j][3]]["lordo"] += g
                p[j] = px
        for j in list(q):                                    # sparite: chiuse all'ultima chiusura
            if k > m.ultimo[j]:
                salti["sparite"] += 1
                scambia(j, 0.0, p[j], k, op[j][3], col, "sparita")
        # 2. decisione
        lun = (k + m.t0 + 3) % 7 == 0
        if (lun or not settimanale) and E > 0:
            fin = k - 1 if settimanale else k - 2
            gr, pic = m.gruppi(fin)
            s = int(stato[k])
            voluto = {}
            if s and len(gr) == 5 and len(pic) >= 5:
                for j in pic:
                    voluto[j] = (s * 0.5 * E / len(pic), "piccole")
                for j in gr:
                    voluto[j] = (-s * 0.5 * E / 5, "grandi")
            ordini = []
            for j in set(q) | set(voluto):
                if not m.apribile[k, j]:
                    continue
                px = m.o[k, j]
                if ora1 is not None:
                    if np.isfinite(ora1[k, j]):
                        px = ora1[k, j]
                    elif j not in q:
                        continue
                v, lato = voluto.get(j, (0.0, op[j][3] if j in op else "piccole"))
                nq = abs(v) / px
                if m.passo[j] and nq:
                    nq = np.floor(round(nq / m.passo[j], 9)) * m.passo[j]
                    nq = round(nq, 9)
                    if nq == 0:
                        salti["passo_zero"] += 1
                nq *= np.sign(v)
                prima = q.get(j, 0.0)
                riduce = 0 if prima == 0 else (1 if prima * nq <= 0 or abs(nq) < abs(prima) else 2)
                ordini.append((riduce != 1, j, px, float(nq), lato))
            for _, j, px, nq, lato in sorted(ordini):        # prima uscite e riduzioni
                prima = q.get(j, 0.0)
                p.setdefault(j, px)
                if prima == 0:
                    p[j] = px
                if prima * nq < 0:                           # cambio di lato: chiusura intera, poi apertura
                    scambia(j, 0.0, px, k, op[j][3], col, "cambio di lato")
                    prima, p[j] = 0.0, px
                if nq == 0:
                    if prima:
                        scambia(j, 0.0, px, k, op[j][3], col)
                    continue
                d = abs(nq - prima) * px
                if d == 0:
                    continue
                if d < m.minimo[j] - 1e-9:
                    salti["minimo"] += 1
                    continue
                if j in op:
                    op[j][3] = lato
                scambia(j, nq, px, k, lato, col)
        # 3. chiusura del giorno e funding
        peg = E
        for j in list(q):
            if m.vivo[k, j]:
                g = q[j] * (m.c[k, j] - p[j])
                ext = m.l[k, j] if q[j] > 0 else m.h[k, j]
                peg += q[j] * (ext - p[j])
                fu = 0.0
                if FV is not None:
                    fu = q[j] * FV[k, j]
                    if m.stimato[k, j]:
                        x = abs(q[j] * p[j]) * 0.0015
                        fu += x
                        salti["stimati"] += 1
                        salti["funding_stimato_usdt"] += x
                E += g - fu
                peg -= fu
                op[j][2] += g - fu
                col[op[j][3]]["lordo"] += g
                col[op[j][3]]["funding"] += fu
                p[j] = m.c[k, j]
        if k == fine:
            for j in list(q):
                scambia(j, 0.0, p[j], k, op[j][3], col, "fine")
            peg = min(peg, E)
        dd_peg = min(dd_peg, peg / picco_peg - 1)
        picco_peg = max(picco_peg, E)
        lung = sum(x * p[j] for j, x in q.items() if x > 0)
        cort = -sum(x * p[j] for j, x in q.items() if x < 0)
        massimo = max((abs(x * p[j]) for j, x in q.items()), default=0.0)
        riga = {"giorno": k + m.t0, "netto": E / E0 - 1, "conto": E, "stato": int(stato[k]), "comprate": sum(x > 0 for x in q.values()),
                "vendute": sum(x < 0 for x in q.values()), "sbilancio": (lung - cort) / E0, "piu_grande": massimo / E0}
        for s in col:
            for c in col[s]:
                riga[f"{c}_{s}"] = col[s][c] / E0
        giorni.append(riga)
        if E <= 0:
            break
    g = pd.DataFrame(giorni).set_index("giorno")
    return {"g": g, "ops": ops, "salti": salti, "dd_peggiori": dd_peg, "costo": costo_tot, "scambiato": scambiato}


def settimane(g):
    return ((1 + g["netto"]).groupby(lunedi(g.index.to_numpy())).prod() - 1).rename("netto")


def tagliate(s, primo, ultimo):
    return s[(s.index >= primo) & (s.index + 6 <= ultimo + 0)]


def sharpe(s):
    return float(s.mean() / s.std(ddof=1) * np.sqrt(52)) if s.std() > 0 else 0.0


def discesa(r):
    c = np.concatenate([[1.0], np.cumprod(1 + np.asarray(r))])
    return float((c / np.maximum.accumulate(c) - 1).min())


def misure(x, m):
    g, w = x["g"], settimane(x["g"])
    anni = pd.to_datetime(g.index.to_numpy() * 86400, unit="s").year
    per = {}
    for a in sorted(set(anni)):
        d = g[anni == a]
        per[int(a)] = {"netto_composto": float((1 + d["netto"]).prod() - 1), "somma": float(d["netto"].sum()), "discesa": discesa(d["netto"]),
                       **{c: float(d[c].sum()) for c in d.columns if c.split("_")[0] in ("lordo", "spese", "funding")}}
    return {"netto_composto": float(g["conto"].iloc[-1] / (g["conto"].iloc[0] / (1 + g["netto"].iloc[0])) - 1), "somma_settimane": float(w.sum()),
            "sharpe_sett": sharpe(w), "discesa": discesa(g["netto"]), "discesa_prezzi_peggiori": x["dd_peggiori"],
            "giorni_in_posizione": int(((g["comprate"] + g["vendute"]) > 0).sum()), "costo_medio": x["costo"] / x["scambiato"] if x["scambiato"] else 0.0,
            "spese_usdt": x["costo"], "salti": x["salti"], "max_comprate": int(g["comprate"].max()), "max_vendute": int(g["vendute"].max()),
            "peso_piu_grande": float(g["piu_grande"].max()), "sbilancio_medio_assoluto": float(g["sbilancio"].abs().mean()), "per_anno": per}


def esami(serie):
    r = asticella.esame(serie, list(serie), base=({}, []))["candidate"]
    return {n: r[n]["in_vigore"] for n in serie}


def operazioni(x):
    d = pd.DataFrame(x["ops"], columns=["giorno", "moneta", "verso", "lato", "entrata", "netto_usdt", "valore_entrata", "uscita"])
    d["durata"] = d["giorno"] - d["entrata"]
    d["rend"] = d["netto_usdt"] / d["valore_entrata"]
    return d


def riassunto_ops(d):
    v, p = d[d["rend"] > 0]["rend"], d[d["rend"] <= 0]["rend"]
    anni = pd.to_datetime(d["giorno"].to_numpy() * 86400, unit="s").year
    return {"operazioni": len(d), "per_anno": {int(a): int(n) for a, n in pd.Series(anni).value_counts().sort_index().items()},
            "quota_vinte": float((d["rend"] > 0).mean()), "vincita_media": float(v.mean()), "perdita_media": float(p.mean()),
            "durata_media_giorni": float(d["durata"].mean()), "uscite": d["uscita"].value_counts().to_dict(),
            "peggiori": [[int(r.giorno), r.moneta, int(r.verso), round(float(r.rend), 3), round(float(r.netto_usdt), 2)] for r in d.nsmallest(5, "netto_usdt").itertuples()]}


def prezzi_ore(m, colonne):
    """FV (funding per unità di quantità, giorni x monete) e prezzo delle 01:00."""
    FV, uno = np.zeros((m.T, m.N)), np.full((m.T, m.N), np.nan)
    senza = []
    for j in colonne:
        try:
            ore = le.ore(m.nomi[j])
        except le.DatoMancante:
            senza.append(m.nomi[j])
            continue
        h = ore.index.to_numpy().astype(np.int64)
        al_1 = (h % 24) == 1
        righe = h[al_1] // 24 - m.t0
        ok = (righe >= 0) & (righe < m.T)
        uno[righe[ok], j] = ore["open"].to_numpy()[al_1][ok]
        try:
            f = le.funding(m.nomi[j])
        except le.DatoMancante:
            senza.append(m.nomi[j] + " (funding)")
            continue
        ora = (f["ts"].to_numpy() + 30_000) // 3_600_000
        i = np.searchsorted(h, ora, side="right") - 1
        esatta = (i >= 0) & (h[np.maximum(i, 0)] == ora)
        px = np.where(esatta, ore["open"].to_numpy()[np.maximum(i, 0)], ore["close"].to_numpy()[np.maximum(i, 0)])
        riga = (ora - 1) // 24 - m.t0
        ok = (riga >= 0) & (riga < m.T) & (i >= 0)
        np.add.at(FV[:, j], riga[ok], (f["tasso"].to_numpy() * px)[ok])
    return FV, uno, senza


def main():
    FUORI.mkdir(parents=True, exist_ok=True)
    m = Mondo(le.giornaliere())
    ini, fin = INIZIO - m.t0, FINE - m.t0
    stati = m.stati()
    usate = sorted({j for k in range(ini - 2, fin + 1) for x in m.gruppi(k - 2) + m.gruppi(k - 1) for j in x})
    FV, uno, senza = prezzi_ore(m, usate)
    primo_lun = lunedi(INIZIO + 6)
    ris = {"monete_usate": len(usate), "senza_dati": senza, "versioni": {}}
    serie = {10: {}, 1: {}}
    base = {}
    for v in "ABC":
        w = v == "C"
        x = motore(m, stati[v], w, ini, fin, FV=FV, registro=True)
        base[v] = x
        y = motore(m, stati[v], w, ini, fin, capitale=10_000, FV=FV)
        for cap, z, suf in ((1, x, ""), (10, y, "_10000")):
            s = tagliate(settimane(z["g"]), primo_lun, FINE)
            vault.controlla_serie(s, "settimane")
            serie[cap][f"376 {v}"] = s
            s.rename_axis("settimana").to_csv(FUORI / (f"settimane_{v}.csv" if not suf else f"controllo_10000_settimane_{v}.csv"))
        vault.controlla_serie(x["g"])
        x["g"].to_csv(FUORI / f"giorni_{v}.csv.gz")
        d = operazioni(x)
        d.to_csv(FUORI / f"operazioni_{v}.csv.gz", index=False)
        r = {"conto_1000": misure(x, m), "conto_10000": misure(y, m), "operazioni": riassunto_ops(d)}
        st = stati[v][ini:fin + 1]
        if w:
            st = stati[v][[k for k in range(ini, fin) if (k + m.t0 + 3) % 7 == 0]][:208]
        anni = pd.to_datetime((np.arange(ini, fin + 1) + m.t0) * 86400, unit="s").year
        if not w:
            r["casi"] = {int(a): [int(((stati[v][ini:fin + 1] == s_) & (anni == a)).sum()) for s_ in (-1, 1)] for a in sorted(set(anni))}
        else:
            r["casi"] = {"settimane": len(st), "piccole_vendute": int((st == -1).sum()), "piccole_comprate": int((st == 1).sum()), "fuori": int((st == 0).sum())}
        rit = motore(m, stati[v], w, ini, fin, FV=FV, ora1=uno)
        sev = motore(m, stati[v], w, ini, fin, FV=FV, scarto=0.001)
        r["ritardo"], r["severo"] = misure(rit, m), misure(sev, m)
        # conto a caso: scorrimenti circolari della serie degli stati
        dove = [k for k in range(ini, fin + 1) if (k + m.t0 + 3) % 7 == 0 and k + m.t0 <= giorno(2024, 12, 23)] if w else list(range(ini, fin + 1))
        passi = np.random.default_rng(SEME).choice(np.arange(1, len(dove)), ESTRAZIONI, replace=False)
        comp, sh = [], []
        for n in passi:
            s2 = stati[v].copy()
            s2[dove] = np.roll(stati[v][dove], int(n))
            z = motore(m, s2, w, ini, fin, FV=FV)
            comp.append(float((1 + z["g"]["netto"]).prod() - 1))
            sh.append(sharpe(settimane(z["g"])))
        pd.DataFrame({"composto": comp, "sharpe": sh}).to_csv(FUORI / f"caso_{v}.csv", index=False)
        vero_c, vero_s = float((1 + x["g"]["netto"]).prod() - 1), sharpe(settimane(x["g"]))
        r["caso"] = {"estrazioni": ESTRAZIONI, "quota_sotto_il_vero_composto": float(np.mean(np.array(comp) < vero_c)),
                     "quota_sotto_il_vero_sharpe": float(np.mean(np.array(sh) < vero_s)), "mediana_composto": float(np.median(comp))}
        ris["versioni"][v] = r
        (FUORI / "risultati.json").write_text(json.dumps(ris, indent=1, default=float, ensure_ascii=False))
    es, es10 = esami(serie[1]), esami(serie[10])
    for v in "ABC":
        r = ris["versioni"][v]
        r["esame"], r["esame_10000"] = es[f"376 {v}"], es10[f"376 {v}"]
        a = r["conto_1000"]
        prove.registra("trecentosettantaseiesima", v, {"versione": v, "capitale": 1000, "soglia_scarti": 0 if v == "C" else 1},
                       "1w" if v == "C" else "1d", r["operazioni"]["operazioni"],
                       {"netto_composto": round(a["netto_composto"], 4), "sharpe_sett": round(a["sharpe_sett"], 3), "discesa": round(a["discesa"], 4),
                        "netto_composto_10000": round(r["conto_10000"]["netto_composto"], 4)},
                       str(r["esame"].get("esito", r["esame"].get("verdetto", "vedi risultati.json")))[:200], "2021-2024", seme=SEME)
    # 2018-2020, informa: prezzi a pronti, senza funding, 0,15% per lato
    v_ = le.pronti_2018_2020()
    p = Mondo(v_)
    sp = p.stati()
    a0 = next(k for k in range(31, p.T) if (k + p.t0 + 3) % 7 == 0 and len(p.ord.get(k - 2, [])) >= 20)
    a1 = giorno(2020, 12, 27) - p.t0
    ris["2018_2020"] = {"dal": int(a0 + p.t0)}
    for v in "ABC":
        x = motore(p, sp[v], v == "C", a0, a1, comm=0.0015, scarto=0.0)
        vault.controlla_serie(x["g"])
        x["g"].to_csv(FUORI / f"controllo_2018_2020_{v}.csv.gz")
        ris["2018_2020"][v] = misure(x, p)
    (FUORI / "risultati.json").write_text(json.dumps(ris, indent=1, default=float, ensure_ascii=False))
    for v in "ABC":
        r = ris["versioni"][v]
        for cap, k, e in ((1000, "conto_1000", "esame"), (10000, "conto_10000", "esame_10000")):
            a = r[k]
            print(v, cap, f"netto {a['netto_composto']:.3f} somma {a['somma_settimane']:.3f} sh {a['sharpe_sett']:.2f} dd {a['discesa']:.3f}",
                  {y: round(z["netto_composto"], 3) for y, z in a["per_anno"].items()})
            print("  ", json.dumps({kk: vv for kk, vv in r[e].items() if kk not in ("regola",)}, default=float)[:420])
    print("senza dati", senza)


if __name__ == "__main__":
    main()
