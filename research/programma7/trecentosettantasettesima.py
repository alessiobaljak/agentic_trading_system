"""Prova 377: l'ordine dei rendimenti. Regole: research/programma7/TRECENTOSETTANTASETTESIMA.md.

    python3 -m research.programma7.trecentosettantasettesima
Per il periodo chiuso (solo a prova aperta): `le.apri(377)` e le date INIZIO e FINE nuove.
"""
from __future__ import annotations

import json
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma6 import asticella
from research.src import lettori as le
from research.src import prove, vault

QUI = Path(__file__).resolve().parent
OUT = QUI / "risultati_trecentosettantasettesima"
SEME, ESTRAZIONI = 377, 200
EPOCA = date(1970, 1, 1).toordinal()


def g(a, m, d):
    return date(a, m, d).toordinal() - EPOCA


INIZIO, FINE = g(2021, 1, 1), g(2024, 12, 31)
FILTRI = json.loads((QUI.parent / "src" / "minimi_binance.json").read_text())["filtri"]
STABILI = {s + "USDT" for s in "USDC BUSD TUSD FDUSD USDP DAI USDE UST EUR GBP AUD PAX SUSD USDS WBTC WBETH PAXG".split()}
VERSIONI = {"A": ("giorni", 4), "B": ("giorni", 1), "C": ("settimane", 1)}


def anno(d):
    return date.fromordinal(int(d) + EPOCA).year


def lunedi(d):
    return (d + 3) % 7 == 0


class Dati:
    def __init__(self, pan, togli=()):
        self.t0, self.nomi = int(pan["t0"]), list(pan["simboli"])
        self.O, self.C, self.V = (np.asarray(pan[k], float) for k in ("open", "close", "quote_volume"))
        self.H, self.L = (np.asarray(pan.get(k, pan["close"]), float) for k in ("high", "low"))
        self.vivo = np.isfinite(self.C) & np.isfinite(self.O) & (self.V > 0)
        self.vivo[:, [j for j, n in enumerate(self.nomi) if n in togli]] = False
        self.T, self.N = self.C.shape
        self.ultimo = np.where(self.vivo.any(0), self.T - 1 - np.argmax(self.vivo[::-1], 0), -1)
        self.F, self.H1 = np.zeros_like(self.C), np.full_like(self.C, np.nan)
        self.stim = np.asarray(pan.get("funding_stimato", np.zeros_like(self.C)), bool)
        base = [n.partition("_prima_del_")[0] for n in self.nomi]
        f = [FILTRI.get(b, {}) for b in base]
        self.passo = np.array([x.get("passo", 0.0) for x in f], float)
        self.minimo = np.array([x.get("valore_minimo", 5.0) for x in f], float)
        self.senza_filtro = np.array([not x for x in f])
        self.scarto = np.array([0.0001 if b in ("BTCUSDT", "ETHUSDT", "SOLUSDT") else 0.0002 for b in base])
        self.rank = np.argsort(np.argsort(np.array(self.nomi)))

    def universo(self, d):
        """Indici (nel pannello) delle 100 più scambiate fra quelle con tutti i 30 giorni prima di d."""
        i = d - self.t0
        if i < 30:
            return np.array([], int)
        ok = np.flatnonzero(self.vivo[i - 30:i].all(0))
        med = np.round(np.median(self.V[i - 30:i][:, ok], axis=0), 12)
        return ok[np.lexsort((self.rank[ok], -med))][:100]


def correlazione(r, k):
    ok = np.isfinite(r)
    r, k = r[ok], k[ok]
    if np.ptp(r) == 0:
        return np.nan
    return float(np.corrcoef(r, k)[0, 1])


def segnali(D, decisioni, tipo):
    """{lunedì: (monete con il segnale, ordinate in modo crescente)}."""
    out = {}
    for d in decisioni:
        i, u = d - D.t0, D.universo(d)
        val = np.full(len(u), np.nan)
        if tipo == "giorni":
            p = D.C[i - 29:i][:, u]
            r = p[1:] / p[:-1] - 1
            k = np.arange(27, -1, -1, dtype=float)
            for a in range(len(u)):
                val[a] = correlazione(r[:, a], k)
        else:
            righe = np.array([i - 1 - 7 * w for w in range(53)])
            p = np.full((53, len(u)), np.nan)
            c = righe >= 0
            p[c] = np.where(D.vivo[righe[c]][:, u], D.C[righe[c]][:, u], np.nan)
            r = p[:-1] / p[1:] - 1
            k = np.arange(52, dtype=float)
            for a in range(len(u)):
                if np.isfinite(r[:, a]).sum() >= 26:
                    val[a] = correlazione(r[:, a], k)
        ok = np.isfinite(val)
        u, val = u[ok], np.round(val[ok], 12)
        out[d] = (u[np.lexsort((D.rank[u], val))], len(D.universo(d)))
    return out


def gruppi_veri(D, seg):
    out = {}
    for d, (u, _) in seg.items():
        w, n = np.zeros(D.N), len(u) // 5
        if n >= 5:
            w[u[-n:]], w[u[:n]] = 0.5 / n, -0.5 / n
        out[d] = w
    return out


def gruppi_a_caso(D, seg, rng):
    out = {}
    for d, (u, _) in seg.items():
        w, n = np.zeros(D.N), len(u) // 5
        if n >= 5:
            c = rng.permutation(u[D.vivo[d - D.t0, u]])
            w[c[:n]], w[c[n:2 * n]] = 0.5 / n, -0.5 / n
        out[d] = w
    return out


def obiettivi(gruppi, tenuta):
    ds = sorted(gruppi)
    return {d: sum(gruppi[x] for x in ds[max(0, i - tenuta + 1):i + 1]) / tenuta for i, d in enumerate(ds)}


def conto(D, bersagli, inizio, fine, capitale=1000.0, comm=0.0005, scarto=None, ritardo=False, dettaglio=False, funding=True):
    scarto = D.scarto if scarto is None else np.full(D.N, float(scarto))
    N, E = D.N, float(capitale)
    q, ult, attesa = np.zeros(N), np.zeros(N), np.zeros(N, bool)
    acc, entrata, lato = np.zeros((3, N)), np.zeros(N, int), np.zeros(N)
    ops, giorni, salti = [], [], {"aperture": 0, "ritocchi": 0, "valore": 0.0, "stimati": 0, "fermi": 0, "senza_ora": 0}

    def muovi(px, mask, voci):
        x = np.zeros(N)
        x[mask] = q[mask] * (px[mask] - ult[mask])
        ult[mask] = px[mask]
        voci[0] += x * (q > 0)
        voci[1] += x * (q < 0)
        acc[0] += x
        return x.sum()

    def scambia(nuovo, px, mask, d, voci, motivo):
        """Porta q a nuovo sulle monete di mask, al prezzo px; un cambio di lato è chiusura più apertura."""
        tot = 0.0
        chiude = mask & (q != 0) & ((nuovo == 0) | (np.sign(nuovo) != np.sign(q)))
        resta = mask & (q != 0) & (nuovo != 0) & (np.sign(nuovo) == np.sign(q)) & (nuovo != q)
        for fase in ("chiude", "ritocca", "apre"):
            if fase == "chiude":
                m, delta = chiude, -q
            elif fase == "ritocca":
                piccolo = resta & (np.abs(nuovo - q) * np.nan_to_num(px) < D.minimo)
                salti["ritocchi"] += int(piccolo.sum())
                salti["valore"] += float((np.abs(nuovo - q)[piccolo] * px[piccolo]).sum())
                m, delta = resta & ~piccolo, nuovo - q
            else:
                m = mask & (q == 0) & (nuovo != 0)
                piccolo = m & (np.abs(nuovo) * np.nan_to_num(px) < D.minimo)
                salti["aperture"] += int(piccolo.sum())
                salti["valore"] += float((np.abs(nuovo)[piccolo] * px[piccolo]).sum())
                m, delta = m & ~piccolo, nuovo
            if not m.any():
                continue
            costo = np.zeros(N)
            costo[m] = np.abs(delta[m]) * px[m] * (comm + (scarto[m] if comm else 0))
            segno = np.sign(nuovo) if fase == "apre" else np.sign(q)
            voci[2] += costo * (segno > 0)
            voci[3] += costo * (segno < 0)
            voci[6][0] += float((np.abs(delta[m]) * px[m]).sum())
            if dettaglio and fase == "apre":
                acc[:, m], entrata[m], lato[m] = 0, d, segno[m]
            acc[1] += costo
            if dettaglio and fase == "chiude":
                for j in np.flatnonzero(m):
                    ops.append((d, D.nomi[j], int(lato[j]), int(entrata[j]), float(acc[0, j]), float(acc[1, j]), float(acc[2, j]),
                                float(acc[0, j] - acc[1, j] + acc[2, j]), "cambio" if nuovo[j] != 0 and motivo == "segnale" else motivo))
            q[m] = q[m] + delta[m] if fase != "chiude" else 0.0
            q[np.abs(q) < 1e-9] = 0.0
            tot += costo.sum()
        return tot

    pend = np.zeros(N)
    for d in range(inizio, fine + 1):
        i = d - D.t0
        prima, vivo = E, D.vivo[i]
        voci = [np.zeros(N) for _ in range(6)] + [[0.0]]      # prezzo L, prezzo C, spese L, spese C, funding L, funding C, scambiato
        E += muovi(D.O[i], vivo, voci)
        if lunedi(d) and (d in bersagli or d + 6 > fine):
            chiude_tutto = d + 6 > fine
            w = np.zeros(N) if chiude_tutto else bersagli[d]
            px, eseguibile = D.O[i], vivo.copy()
            if ritardo:
                ora = np.where(np.isfinite(D.H1[i]), D.H1[i], np.nan)
                con = vivo & np.isfinite(ora)
                E += muovi(ora, con, voci)
                px, eseguibile = ora, con
                salti["senza_ora"] += int((vivo & ~con & ((w != 0) | (q != 0))).sum())
            passo = D.passo
            grezzo = np.zeros(N)
            grezzo[eseguibile] = np.abs(w[eseguibile]) * max(E, 0) / px[eseguibile]
            con_passo = passo > 0
            grezzo[con_passo] = np.floor(np.round(grezzo[con_passo] / passo[con_passo], 9)) * passo[con_passo]
            nuovo = np.round(grezzo, 9) * np.sign(w)
            salti["aperture"] += int((eseguibile & (w != 0) & (nuovo == 0) & (q == 0)).sum())
            attesa[:] = ~eseguibile & (q != 0) & (np.sign(w) != np.sign(q))
            salti["fermi"] += int((~eseguibile & ((w != 0) | (q != 0))).sum())
            E -= scambia(nuovo, px, eseguibile, d, voci, "fine" if chiude_tutto else "segnale")
        elif attesa.any() and (attesa & vivo).any():
            m = attesa & vivo
            E -= scambia(np.where(m, 0.0, q), D.O[i], m, d, voci, "dopo fermo")
            attesa[m] = False
        peggio = np.zeros(N)
        su, giu = vivo & (q > 0), vivo & (q < 0)
        peggio[su] = q[su] * (D.L[i, su] - ult[su])
        peggio[giu] = q[giu] * (D.H[i, giu] - ult[giu])
        e_peggio = E + peggio.sum()
        lordo_l, lordo_c = float(np.abs(q[q > 0] * ult[q > 0]).sum()), float(np.abs(q[q < 0] * ult[q < 0]).sum())
        n_l, n_c = int((q > 0).sum()), int((q < 0).sum())
        grande = float(np.max(np.abs(q * ult), initial=0.0)) / E if E > 0 else 0.0
        E += muovi(D.C[i], vivo, voci)
        if funding:
            f = -q * D.F[i]
            s = D.stim[i] & vivo & (q != 0)
            f[s] -= 3 * 0.0005 * np.abs(q[s]) * D.O[i, s]
            salti["stimati"] += int(s.sum())
            voci[4] += f * (q > 0)
            voci[5] += f * (q < 0)
            acc[2] += f
            E += f.sum()
            e_peggio += f.sum()
        spariti = (q != 0) & (D.ultimo == i) & (i < D.T - 1) & (d < fine)
        if spariti.any():
            E -= scambia(np.where(spariti, 0.0, q), D.C[i], spariti, d, voci, "sparita")
        if d == fine and (q != 0).any():
            E -= scambia(np.zeros(N), np.where(vivo, D.C[i], ult), q != 0, d, voci, "fine")
        v = [float(x.sum()) / prima for x in voci[:6]]
        giorni.append((d, E / prima - 1, v[0] + v[1], v[2] + v[3], v[4] + v[5], v[0] - v[2] + v[4], v[1] - v[3] + v[5], E, e_peggio,
                       lordo_l / prima, lordo_c / prima, n_l, n_c, grande, voci[6][0], float(sum(x.sum() for x in voci[2:4])),
                       v[0] * prima + v[1] * prima, float(voci[4].sum() + voci[5].sum())))
        if E <= 0:
            salti["conto_a_zero"] = d
            break
    col = "giorno netto lordo spese funding lato_comprato lato_venduto equity peggiore peso_comprato peso_venduto n_comprate n_vendute piu_grande scambiato spese_usdt lordo_usdt funding_usdt".split()
    return pd.DataFrame(giorni, columns=col).set_index("giorno"), ops, salti


def settimane(r, inizio, fine):
    primo = inizio + (-(inizio + 3) % 7)
    idx = [d for d in range(primo, fine - 5, 7)]
    return pd.Series([float(np.prod(1 + r.reindex(range(d, d + 7)).fillna(0)) - 1) for d in idx], index=idx)


def discesa(eq, minimi=None, capitale=1000.0):
    picco = np.maximum.accumulate(np.concatenate([[capitale], eq]))[:-1]
    picco = np.maximum(picco, capitale)
    return float(np.min((eq if minimi is None else minimi) / np.maximum(picco, eq if minimi is None else picco) - 1))


def riassunto(gi, ops, salti, inizio, fine, capitale):
    w = settimane(gi["netto"], inizio, fine)
    r = gi["netto"]
    anni = np.array([anno(d) for d in gi.index])
    aw = np.array([anno(d) for d in w.index])
    o = pd.DataFrame(ops, columns="uscita moneta lato entrata lordo spese funding netto tipo".split())
    per = {}
    for a in sorted(set(anni)):
        s, x = gi[anni == a], o[[anno(d) == a for d in o["uscita"]]] if len(o) else o
        v, p = x[x["netto"] > 0]["netto"], x[x["netto"] <= 0]["netto"]
        per[int(a)] = {"netto_composto": float(np.prod(1 + s["netto"]) - 1), "somma_settimane": float(w[aw == a].sum()),
                       **{k: float(s[k].sum()) for k in ("lordo", "spese", "funding", "lato_comprato", "lato_venduto")},
                       "lordo_usdt": float(s["lordo_usdt"].sum()), "spese_usdt": float(s["spese_usdt"].sum()), "funding_usdt": float(s["funding_usdt"].sum()),
                       "operazioni": len(x), "durata_giorni": float((x["uscita"] - x["entrata"]).mean()) if len(x) else 0,
                       "quota_vinte": float(len(v) / len(x)) if len(x) else 0, "vincita_media": float(v.mean()) if len(v) else 0,
                       "perdita_media": float(p.mean()) if len(p) else 0}
    sharpe = lambda x, n: float(x.mean() / x.std(ddof=1) * np.sqrt(n)) if x.std() > 0 else 0.0
    senza5 = r.copy()
    senza5[r.nlargest(5).index] = 0
    att = gi[gi["n_comprate"] + gi["n_vendute"] > 0]
    return {"netto_composto": float(np.prod(1 + r) - 1), "somma_settimane": float(w.sum()), "finale_usdt": float(gi["equity"].iloc[-1]),
            "sharpe_365": sharpe(r, 365), "sharpe_52": sharpe(w, 52), "discesa": discesa(gi["equity"].to_numpy(), None, capitale),
            "discesa_prezzi_peggiori": discesa(gi["equity"].to_numpy(), gi["peggiore"].to_numpy(), capitale),
            "senza_5_giorni": float(np.prod(1 + senza5) - 1), "senza_settimana_migliore": float(np.prod(1 + w.drop(w.idxmax())) - 1),
            "spese_su_scambiato": float(gi["spese_usdt"].sum() / gi["scambiato"].sum()), "scambiato_usdt": float(gi["scambiato"].sum()),
            "giorni_esposti": len(att), "comprate_medie": float(att["n_comprate"].mean()), "vendute_medie": float(att["n_vendute"].mean()),
            "peso_comprato_medio": float(att["peso_comprato"].mean()), "peso_venduto_medio": float(att["peso_venduto"].mean()),
            "sbilancio_medio": float((att["peso_comprato"] - att["peso_venduto"]).abs().mean()),
            "lordo_massimo": float((gi["peso_comprato"] + gi["peso_venduto"]).max()), "moneta_piu_grande": float(gi["piu_grande"].max()),
            "operazioni": len(o), "uscite_per_tipo": o["tipo"].value_counts().to_dict() if len(o) else {},
            "perdite_peggiori": o.nsmallest(5, "netto")[["uscita", "moneta", "lato", "netto"]].values.tolist() if len(o) else [],
            "giorni_peggiori": [[int(d), float(x)] for d, x in (gi["peggiore"] / gi["equity"].shift(1).fillna(capitale) - 1).nsmallest(10).items()],
            "salti": salti, "anni": per}


def carica_funding(D, colonne, decisioni):
    mancano = {"funding": [], "ore": []}
    for j in colonne:
        n = D.nomi[j]
        try:
            o = le.ore(n)
        except le.DatoMancante:
            o = None
            mancano["ore"].append(n)
        if o is not None:
            h1 = o["open"].reindex([d * 24 + 1 for d in decisioni]).to_numpy()
            D.H1[[d - D.t0 for d in decisioni], j] = h1
        try:
            f = le.funding(n)
        except le.DatoMancante:
            mancano["funding"].append(n)
            continue
        minuto = np.round(f["ts"].to_numpy() / 60000).astype(np.int64)
        giorno, ora = (minuto - 1) // 1440 - D.t0, minuto // 60
        ok = (giorno >= 0) & (giorno < D.T)
        if o is not None:
            px = o["open"].reindex(ora).to_numpy()
            px = np.where(np.isfinite(px), px, o["close"].reindex(ora - 1, method="ffill").to_numpy())
        else:
            px = np.full(len(f), np.nan)
        px = np.where(np.isfinite(px), px, D.O[np.clip(giorno, 0, D.T - 1), j])
        np.add.at(D.F[:, j], giorno[ok], np.nan_to_num(f["tasso"].to_numpy()[ok] * px[ok]))
    D.F[~D.vivo] = 0
    return mancano


def vecchi_anni():
    pan = le.pronti_2018_2020()
    D = Dati(pan, STABILI)
    fine = g(2020, 12, 27)
    lun = [d for d in range(D.t0 + 30, fine + 1) if lunedi(d)]
    primo = next(d for d in lun if len(D.universo(d)) >= 20)
    dec = [d for d in lun if d >= primo and d + 6 <= fine]
    out, serie = {}, {}
    segn = {t: segnali(D, dec, t) for t in ("giorni", "settimane")}
    for v, (t, tenuta) in VERSIONI.items():
        b = obiettivi(gruppi_veri(D, segn[t]), tenuta)
        gi, ops, salti = conto(D, b, primo, fine, comm=0.0015, scarto=0.0, dettaglio=True, funding=False)
        w = settimane(gi["netto"], primo, fine)
        serie[v] = w
        pd.DataFrame({"settimana": w.index, "netto": w.values}).to_csv(OUT / f"controllo2018_{v}.csv", index=False)
        s = riassunto(gi, ops, salti, primo, fine, 1000.0)
        out[v] = {"primo_lunedi": primo, "netto_composto": s["netto_composto"], "somma_settimane": s["somma_settimane"], "sharpe_52": s["sharpe_52"], "discesa": s["discesa"],
                  "anni": {a: {"netto": x["netto_composto"], "comprato": x["lato_comprato"], "venduto": x["lato_venduto"]} for a, x in s["anni"].items()}}
    return out


def main():
    OUT.mkdir(exist_ok=True)
    D = Dati(le.giornaliere())
    decisioni = [d for d in range(INIZIO, FINE + 1) if lunedi(d) and d + 6 <= FINE]
    segn = {t: segnali(D, decisioni, t) for t in ("giorni", "settimane")}
    colonne = sorted({int(j) for s in segn.values() for u, _ in s.values() for j in u})
    mancano = carica_funding(D, colonne, [d for d in range(INIZIO, FINE + 1) if lunedi(d)])
    conteggi = {t: {a: [min(x), max(x), min(y), max(y)] for a in sorted({anno(d) for d in decisioni})
                    for x, y in [([s[d][1] for d in decisioni if anno(d) == a], [len(s[d][0]) for d in decisioni if anno(d) == a])]}
                for t, s in segn.items()}
    tutto = {"decisioni": len(decisioni), "monete_caricate": len(colonne), "mancano": mancano, "conteggi": conteggi,
             "senza_filtro": sum(bool(D.senza_filtro[j]) for j in colonne), "versioni": {}}
    serie = {"1000": {}, "10000": {}}
    for v, (t, tenuta) in VERSIONI.items():
        gruppi = gruppi_veri(D, segn[t])
        b = obiettivi(gruppi, tenuta)
        # prova contro lo sguardo nel futuro: il segnale rifatto con il pannello tagliato alla domenica
        d = decisioni[100]
        taglio = {k: (x[:d - D.t0 + 1].copy() if isinstance(x, np.ndarray) else x) for k, x in le.giornaliere().items()}
        for k in ("open", "close", "high", "low", "quote_volume"):
            taglio[k][-1] = np.nan
        assert np.array_equal(gruppi_veri(D, segnali(Dati(taglio), [d], t))[d], gruppi[d])
        res = {}
        for cap in (1000, 10000):
            gi, ops, salti = conto(D, b, INIZIO, FINE, capitale=cap, dettaglio=True)
            w = settimane(gi["netto"], INIZIO, FINE)
            serie[str(cap)][v] = w
            res[str(cap)] = riassunto(gi, ops, salti, INIZIO, FINE, cap)
            coda = "" if cap == 1000 else "_con10000"
            vault.controlla_serie(w, "settimane")
            vault.controlla_serie(gi["netto"])
            pd.DataFrame({"settimana": w.index, "netto": w.values}).to_csv(OUT / (f"settimane_{v}.csv" if cap == 1000 else f"controllo10000_settimane_{v}.csv"), index=False)
            gi.reset_index().to_csv(OUT / f"giorni_{v}{coda}.csv.gz", index=False, float_format="%.10g")
            pd.DataFrame(ops, columns="uscita moneta lato entrata lordo spese funding netto tipo".split()).to_csv(OUT / f"operazioni_{v}{coda}.csv.gz", index=False, float_format="%.8g")
        m = res["1000"]
        prove.registra("trecentosettantasettesima", v, {"segnale": t, "tenuta_settimane": tenuta, "capitale": [1000, 10000]}, "1g, decisione settimanale", m["operazioni"],
                       {k: m[k] for k in ("netto_composto", "somma_settimane", "sharpe_52", "discesa")} | {"netto_10000": res["10000"]["netto_composto"]},
                       "calcolata", "esame nel rapporto", seme=SEME)
        # controlli scritti prima
        ctr = {}
        for nome, kw in (("ritardo", {"ritardo": True}), ("severo", {"scarto": 0.001})):
            gi, _, salti = conto(D, b, INIZIO, FINE, **kw)
            w = settimane(gi["netto"], INIZIO, FINE)
            ctr[nome] = {"netto_composto": float(np.prod(1 + gi["netto"]) - 1), "somma_settimane": float(w.sum()), "sharpe_52": float(w.mean() / w.std() * np.sqrt(52)),
                         "anni": {a: float(np.prod(1 + gi["netto"][[anno(x) == a for x in gi.index]]) - 1) for a in (2021, 2022, 2023, 2024)}, "senza_ora": salti["senza_ora"]}

        def misure(gi):
            out = []
            for col in ("netto", "lordo"):
                w = settimane(gi[col], INIZIO, FINE)
                out += [float(np.prod(1 + gi[col]) - 1), float(w.mean() / w.std() * np.sqrt(52))]
            return out

        vero = misure(conto(D, b, INIZIO, FINE)[0])
        rng = np.random.default_rng(SEME)
        caso = np.array([misure(conto(D, obiettivi(gruppi_a_caso(D, segn[t], rng), tenuta), INIZIO, FINE)[0]) for _ in range(ESTRAZIONI)])
        np.savetxt(OUT / f"controllocaso_{v}.csv", caso, delimiter=",", header="netto,sharpe_netto,lordo,sharpe_lordo", comments="")
        ctr["caso"] = {n: {"vero": vero[i], "mediana": float(np.median(caso[:, i])), "battute": int((vero[i] > caso[:, i]).sum()), "su": ESTRAZIONI}
                       for i, n in enumerate(("netto", "sharpe_netto", "lordo", "sharpe_lordo"))}
        tutto["versioni"][v] = {**res, "controlli": ctr}
        (OUT / "riassunto.json").write_text(json.dumps(tutto, indent=1, default=float))
        print("fatta", v, flush=True)
    for cap, s in serie.items():
        es = asticella.esame(s, list(s), base=({}, []))["candidate"]
        for v in s:
            tutto["versioni"][v][cap]["esame"] = es[v]["in_vigore"]
    tutto["2018_2020"] = vecchi_anni()
    (OUT / "riassunto.json").write_text(json.dumps(tutto, indent=1, default=float))
    for v in VERSIONI:
        for cap in ("1000", "10000"):
            x = tutto["versioni"][v][cap]
            e = x["esame"]
            print(v, cap, f"netto {x['netto_composto']:.3f} somma {x['somma_settimane']:.3f} t {e['t']:.2f} p {e['probabilita']:.3f} {e['esito']}", {a: round(y, 3) for a, y in e["per_anno"].items()})


if __name__ == "__main__":
    main()
