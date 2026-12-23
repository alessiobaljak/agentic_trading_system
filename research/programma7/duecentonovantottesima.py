"""Prova 298 (DUECENTONOVANTOTTESIMA.md, regole c5ee243, ambiguità chiuse in 4fe0387): comprare la moneta che sale forte contro chi è
venduto e sta pagando. Due varianti (SQ-A, SQ-B), dal 4 gennaio 2021 al 29 dicembre 2024, dati solo con research/src/vault.py.
Uso (dalla radice del repo):  python3 -m research.programma7.duecentonovantottesima
"""
from __future__ import annotations

import json
import sys
import time
import traceback
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma6 import asticella as ast, ottava as ot, seconda as sc, sesta as se, terza as te, ventiquattresima as vq
from research.programma7 import prima as pr
from research.programma7.duecentocinquesima import quota
from research.programma7.duecentonovantacinquesima import base_settimane, compagna, settimane_di
from research.programma7.duecentoventiquattresima import comp, disc, sharpe
from research.src import prove, vault

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_duecentonovantottesima"
ID = "duecentonovantottesima"
SEME, ESTRAZIONI, GIRI = 298, 1000, 1000
K, FIN, MIN_MONETE, MIN_GIORNI, SOGLIA_F, MASSIMO, PESO = 1.5, 30, 70, 25, -0.0003, 10, 0.10
TAKER, SCARTO_SENS = 0.0005, 0.0010
PRIMO, ULTIMO = sc.giorno(2021, 1, 4), sc.giorno(2024, 12, 29)
D0 = PRIMO - FIN
LUNEDI = np.arange(PRIMO, ULTIMO + 1, 7)
NG = ULTIMO - PRIMO + 1
VARIANTI = ("SQ-A", "SQ-B")
ANNI = (2021, 2022, 2023, 2024)


def anno(g: int) -> int:
    return pd.Timestamp(int(g) * 86400, unit="s").year


class Dati:
    def __init__(self):
        pan = vault.pannello_sviluppo()
        self.pan, self.sim, self.t0 = pan, pan["simboli"], int(pan["t0"])
        ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)
        self.ps = ps
        self.giorni = np.arange(D0, ULTIMO + 1)
        nd = len(self.giorni)
        self.Ud = pr.universo_del_giorno(self.giorni, ps["lunedi"], ps["U"])
        usate = [int(j) for j in np.flatnonzero(self.Ud.any(axis=0))]
        self.jb = self.sim.index("BTCUSDT")
        usate = sorted(set(usate) | {self.jb})
        self.usate, self.pos = usate, {j: a for a, j in enumerate(usate)}
        idx = np.arange(D0 * 24, (vault.GIORNO_FINE + 1) * 24)
        self.O, self.CF, self.F, self.scarto = {}, {}, {}, {}
        ret = np.full((len(usate), nd, 24), np.nan)
        self.apre = np.zeros((len(usate), nd, 24), bool)
        self.F24 = np.full((len(usate), nd), np.nan)
        for a, j in enumerate(usate):
            s = self.sim[j]
            base, dal, al = sc.simbolo_base(s, pan.get("rilanci"))
            o = vault.ore_sviluppo(s)
            if len(o) and dal is not None:
                o = o[o.index >= dal * 24]                     # rilanciati: solo le ore del contratto nuovo
            x = o[["open", "close"]].reindex(idx).to_numpy(float) if len(o) else np.full((len(idx), 2), np.nan)
            self.O[j] = x[:, 0]
            self.CF[j] = pd.Series(x[:, 1]).ffill().to_numpy()
            y = x[:nd * 24].reshape(nd, 24, 2)
            self.apre[a] = np.isfinite(y[:, :, 0])
            c = pd.DataFrame(y[:, :, 1]).ffill(axis=1).to_numpy()
            o0 = y[:, 0, 0]
            ok = np.isfinite(o0) & np.isfinite(y[:, :, 1]).any(axis=1)
            r = np.where(np.isfinite(c), c, o0[:, None]) / o0[:, None] - 1
            ret[a][ok] = r[ok]
            self.scarto[j] = float(sc.m5.scarto(s))
            f = sc._regolamenti(base, False)[0]
            m = (f["ts"].to_numpy(np.int64) + 30_000) // 60_000
            k = m < (vault.GIORNO_FINE + 1) * 1440             # niente funding del periodo chiuso
            if dal is not None:
                k &= m >= dal * 1440
            if al is not None:
                k &= m < al * 1440
            ordine = np.argsort(m[k], kind="stable")
            m, v = m[k][ordine], f["tasso"].to_numpy(float)[k][ordine]
            self.F[j] = (m, v)
            cum = np.concatenate([[0.0], np.cumsum(v)])
            lo = np.searchsorted(m, (self.giorni - 1) * 1440, "right")
            hi = np.searchsorted(m, self.giorni * 1440, "right")
            self.F24[a] = np.where(hi > lo, np.round(cum[hi] - cum[lo], 10), np.nan)

        mediana = np.full((nd, 24), np.nan)
        for k in range(nd):
            v = ret[[self.pos[int(j)] for j in np.flatnonzero(self.Ud[k])], k]
            v = v[np.isfinite(v[:, 0])]
            if len(v) >= MIN_MONETE:
                mediana[k] = np.median(v, axis=0)
        ecc = ret - mediana[None, :, :]
        g23 = ecc[:, :, 23]
        soglia = np.full((len(usate), nd), np.nan)
        for k in range(FIN, nd):
            p = g23[:, k - FIN:k]
            n = np.isfinite(p).sum(axis=1)
            for a in np.flatnonzero(n >= MIN_GIORNI):
                q = p[a][np.isfinite(p[a])]
                soglia[a, k] = q.mean() + K * q.std(ddof=1)
        sopra = (ecc > soglia[:, :, None]) & (ret > 0)
        self.prima = np.where(sopra.any(axis=2), sopra.argmax(axis=2), -1)      # prima ora del segnale, -1 se nessuna
        self.valida = np.isfinite(soglia) & np.isfinite(ecc[:, :, 0])

    def prezzo(self, j: int, ora: int) -> float:
        """Apertura dell'ora (ora assoluta); se manca, l'ultima chiusura prima."""
        k = ora - D0 * 24
        p = self.O[j][k]
        return float(p) if np.isfinite(p) else float(self.CF[j][k - 1])

    def segnali(self, gruppo: str) -> pd.DataFrame:
        """Tutti i segnali (senza tetto) del gruppo «SQ» (funding <= -0,03%) o «controllo» (funding >= 0)."""
        righe = []
        for k in range(FIN, len(self.giorni)):
            for j in np.flatnonzero(self.Ud[k]):
                a = self.pos[int(j)]
                f = self.F24[a, k]
                if gruppo == "SQ" and not f <= SOGLIA_F + 1e-12:
                    continue
                if gruppo == "controllo" and not f >= 0:
                    continue
                h = int(self.prima[a, k])
                if not self.valida[a, k] or h < 0 or h == 23 or not self.apre[a, k, h + 1]:
                    continue
                righe.append((int(self.giorni[k]), h, float(f), self.sim[int(j)], int(j)))
        x = pd.DataFrame(righe, columns=["g", "h", "f", "s", "j"])
        return x.sort_values(["g", "h", "f", "s"]).reset_index(drop=True)

    def gamba(self, j: int, g: int, h: int, scarto: float | None) -> dict:
        """Acquisto di j (nozionale 1) all'apertura dell'ora h+1 del giorno g, uscita alle 00:00 di g+1."""
        ora_in, ora_out = g * 24 + h + 1, (g + 1) * 24
        k, n = ora_in - D0 * 24, ora_out - ora_in
        p0 = float(self.O[j][k])
        assert np.isfinite(p0)
        px = self.prezzo(j, ora_out)
        lordo = np.nan_to_num(self.CF[j][k:k + n], nan=p0) / p0 - 1
        lordo[-1] = px / p0 - 1
        c = TAKER + (self.scarto[j] if scarto is None else scarto)
        fund = np.zeros(n)
        m, t = self.F[j]
        for q in range(np.searchsorted(m, ora_in * 60, "right"), np.searchsorted(m, ora_out * 60, "right")):
            pos = int(-(-m[q] // 60)) - 1 - ora_in
            fund[pos:] += t[q] * self.prezzo(j, int(m[q] // 60)) / p0
        return {"lordo_h": lordo, "fund_h": fund, "costo_in": c, "costo_out": c * px / p0}

    def evento(self, v: str, j: int, g: int, h: int, scarto: float | None = None) -> dict:
        e = self.gamba(j, g, h, scarto)
        if v == "SQ-B":                                          # vendita di Bitcoin per lo stesso valore
            b = self.gamba(self.jb, g, h, scarto)
            e = {"lordo_h": e["lordo_h"] - b["lordo_h"], "fund_h": e["fund_h"] - b["fund_h"],
                 "costo_in": e["costo_in"] + b["costo_in"], "costo_out": e["costo_out"] + b["costo_out"]}
        lordo, fund, spese = float(e["lordo_h"][-1]), float(e["fund_h"][-1]), e["costo_in"] + e["costo_out"]
        return e | {"g": g, "h": h, "j": j, "lordo": lordo, "funding": fund, "spese": spese, "netto": lordo - spese - fund}


def conto(lista: list, peso: float = PESO) -> dict:
    """Conto ora per ora dal 4 gennaio 2021: ogni posizione vale peso x conto alle 00:00; tutto si chiude a mezzanotte."""
    per_giorno = {}
    for e in lista:
        per_giorno.setdefault(e["g"], []).append(e)
    H = np.full(NG * 24, np.nan)
    E, fino, spese, fund = 1.0, PRIMO, 0.0, 0.0
    for g in sorted(per_giorno):
        a, b = (fino - PRIMO) * 24, (g - PRIMO) * 24
        H[a:b] = E
        v = np.full(24, E)
        for e in per_giorno[g]:
            val = peso * (e["lordo_h"] - e["costo_in"] - e["fund_h"])
            val[-1] -= peso * e["costo_out"]
            v[e["h"] + 1:] += E * val
            spese += peso * e["spese"]
            fund += peso * e["funding"]
        H[b:b + 24] = v
        E, fino = float(v[-1]), g + 1
    H[(fino - PRIMO) * 24:] = E
    Eg = H[23::24].copy()
    r = Eg / np.concatenate([[1.0], Eg[:-1]]) - 1
    Hv = np.concatenate([[1.0], H])
    return {"r": pd.Series(r, index=np.arange(PRIMO, ULTIMO + 1)), "E": Eg, "spese": spese, "funding": fund,
            "discesa_oraria": float((Hv / np.maximum.accumulate(Hv) - 1).min()), "minimo_orario": float(Hv.min()),
            "esposizione_massima": float(peso * max(len(x) for x in per_giorno.values()))}


def motivo(d: Dati, sq: pd.DataFrame, ct: pd.DataFrame) -> dict:
    """Netto per evento senza funding (solo la moneta): SQ meno controllo, semplice e anno per anno con i pesi di SQ."""
    def prepara(x):
        netto = []
        for r in x.itertuples():
            e = d.evento("SQ-A", r.j, r.g, r.h)
            netto.append(e["lordo"] - e["spese"])
        g = x["g"].to_numpy()
        w = (g - PRIMO) // 7
        S, N = np.zeros(len(LUNEDI)), np.zeros(len(LUNEDI))
        np.add.at(S, w, netto)
        np.add.at(N, w, 1)
        return np.array(netto), np.array([anno(v) for v in g]), S, N

    ns, as_, Ss, Ns = prepara(sq)
    nc, ac, Sc, Nc = prepara(ct)
    # anno di ogni settimana (la settimana a cavallo conta nell'anno del giorno dell'evento)
    def per_anno_settimana(x, netto):
        S, N = np.zeros((4, len(LUNEDI))), np.zeros((4, len(LUNEDI)))
        g = x["g"].to_numpy()
        a = np.array([anno(v) for v in g]) - 2021
        np.add.at(S, (a, (g - PRIMO) // 7), netto)
        np.add.at(N, (a, (g - PRIMO) // 7), 1)
        return S, N

    ASs, ANs = per_anno_settimana(sq, ns)
    ASc, ANc = per_anno_settimana(ct, nc)
    semplice = float(ns.mean() - nc.mean())
    diff_anno = {a: float(ns[as_ == a].mean() - nc[ac == a].mean()) for a in ANNI}
    pesata = float(sum((as_ == a).sum() * diff_anno[a] for a in ANNI) / len(ns))
    rng = np.random.default_rng(SEME)
    b1, b2 = [], []
    for _ in range(GIRI):
        s = rng.integers(0, len(LUNEDI), len(LUNEDI))
        b1.append(Ss[s].sum() / Ns[s].sum() - Sc[s].sum() / Nc[s].sum())
        sS, nS, sC, nC = ASs[:, s].sum(1), ANs[:, s].sum(1), ASc[:, s].sum(1), ANc[:, s].sum(1)
        ok = (nS > 0) & (nC > 0)
        b2.append(float((nS[ok] * (sS[ok] / nS[ok] - sC[ok] / nC[ok])).sum() / nS[ok].sum()))
    ic = lambda b: [float(np.percentile(b, 2.5)), float(np.percentile(b, 97.5))]
    return {"eventi_sq": len(ns), "eventi_controllo": len(nc), "media_sq": float(ns.mean()), "media_controllo": float(nc.mean()),
            "semplice": semplice, "ic95_semplice": ic(b1), "per_anno": diff_anno, "pesata_per_anno": pesata, "ic95_pesata": ic(b2),
            "per_anno_medie": {a: {"sq": float(ns[as_ == a].mean()), "n_sq": int((as_ == a).sum()),
                                   "controllo": float(nc[ac == a].mean()), "n_controllo": int((ac == a).sum())} for a in ANNI},
            "passa": bool(ic(b1)[0] > 0 and pesata > 0)}


def accanto(d: Dati, presi: pd.DataFrame, ct: pd.DataFrame) -> dict:
    """Senza verdetto: con le sole posizioni prese, e con il controllo pesato sulle ore d'entrata del segnale."""
    def netti(x):
        e = [d.evento("SQ-A", r.j, r.g, r.h) for r in x.itertuples()]
        return pd.DataFrame({"h": x["h"].to_numpy(), "n": [q["lordo"] - q["spese"] for q in e]})
    s, c = netti(presi), netti(ct)
    c10 = netti(ct.groupby("g").head(MASSIMO))
    mc = c.groupby("h")["n"].mean()
    return {"solo_posizioni_prese": float(s["n"].mean() - c10["n"].mean()),
            "controllo_pesato_per_ora": float(s["n"].mean() - (s["h"].map(mc)).mean())}


def a_caso(d: Dati, v: str, lista: list) -> dict:
    """Stessa moneta, stesso anno, giorno con venduti affollati e senza segnale fino all'ora h; stessa ora d'entrata."""
    rng = np.random.default_rng(SEME)
    cache = {}
    ks = np.arange(FIN, len(d.giorni))
    anni = np.array([anno(g) for g in d.giorni])
    somme, veri, n_amm, senza = np.zeros(ESTRAZIONI), [], [], 0
    for e in lista:
        j, g, h = e["j"], e["g"], e["h"]
        a = d.pos[j]
        ok = ((anni[ks] == anno(g)) & (d.giorni[ks] != g) & d.Ud[ks, j] & (d.F24[a, ks] <= SOGLIA_F + 1e-12) & d.valida[a, ks]
              & ((d.prima[a, ks] < 0) | (d.prima[a, ks] > h)) & d.apre[a, ks, h + 1])
        amm = d.giorni[ks][ok]
        if not len(amm):
            senza += 1
            continue
        val = []
        for x in amm:
            chiave = (j, int(x), h)
            if chiave not in cache:
                cache[chiave] = d.evento(v, j, int(x), h)["netto"]
            val.append(cache[chiave])
        somme += np.array(val)[rng.integers(0, len(amm), ESTRAZIONI)]
        veri.append(e["netto"])
        n_amm.append(len(amm))
    medie = somme / len(veri)
    vero = float(np.mean(veri))
    return {"vero": vero, "media_caso": float(medie.mean()), "p95": float(np.percentile(medie, 95)),
            "percentile_del_vero": float((medie < vero).mean() * 100), "passa": bool(vero > np.percentile(medie, 95)),
            "eventi_confrontati": len(veri), "eventi_senza_candidati": senza, "candidati_mediani": float(np.median(n_amm))}


def main() -> int:
    t_in = time.time()
    RIS.mkdir(exist_ok=True)
    cm = prove._commit()
    d = Dati()
    sq, ct = d.segnali("SQ"), d.segnali("controllo")
    presi = sq.groupby("g").head(MASSIMO).reset_index(drop=True)
    per_anno_n = presi["g"].map(anno).value_counts().sort_index()
    cancello = bool(len(presi) >= 300 and presi["g"].nunique() >= 150 and all(per_anno_n.get(a, 0) >= 30 for a in ANNI))
    conti_ev = {"eventi": len(presi), "giorni": int(presi["g"].nunique()), "per_anno": {int(a): int(n) for a, n in per_anno_n.items()},
                "segnali_senza_tetto": len(sq), "saltate": len(sq) - len(presi), "segnali_controllo": len(ct),
                "monete": int(presi["s"].nunique()), "ora_entrata_media": float((presi["h"] + 1).mean())}
    if not cancello:
        for v in VARIANTI:
            prove.registra(ID, v, {"variante": v}, "un'ora, tenuta fino a mezzanotte", len(presi), conti_ev, "inconcludente (cancello 0)",
                           seme=SEME, commit=cm)
        print("cancello 0 non passato", conti_ev)
        return 0

    mot = motivo(d, sq, ct)
    mot["accanto"] = accanto(d, presi, ct)

    # F5 in acquisto (come nella 257, sul pannello di sviluppo)
    lun = d.ps["lunedi"] - d.t0
    sig = ot.sigma_30(d.pan, lun)
    W5 = vq.pesi_banda(np.where(np.isfinite(sig), -se.funding_7(d.pan, lun), np.nan), d.ps["U"], sig)
    assert W5.shape[1] == len(d.sim)
    riga = {int(x): i for i, x in enumerate(d.ps["lunedi"])}
    in_f5 = np.array([W5[riga[int(pr.lunedi_del_giorno(np.array([r.g]))[0])], r.j] > 0 for r in presi.itertuples()])

    basi = {"F5": base_settimane(QUI / "risultati_duecentocinquantasettesima" / "base_F5.csv.gz"),
            "F5T": base_settimane(QUI / "risultati_duecentottantanovesima" / "confronto_T1s_F5.csv.gz")}
    q = quota(d.pan, pd.Index(LUNEDI), False)
    btc = pd.Series([d.pan["open"][x + 7 - d.t0, d.jb] / d.pan["open"][x - d.t0, d.jb] - 1 for x in LUNEDI], index=LUNEDI)

    ris, serie = {}, {}
    for v in VARIANTI:
        lista = [d.evento(v, r.j, r.g, r.h) for r in presi.itertuples()]
        c = conto(lista)
        r, w = c["r"], settimane_di(c["r"]).reindex(LUNEDI)
        vault.controlla_serie(r)
        vault.controlla_serie(w, "settimane")
        pd.DataFrame({"giorno": r.index, "rendimento": r.to_numpy(), "capitale_fine_giorno": c["E"]}).to_csv(RIS / f"giorni_{v}.csv.gz", index=False)
        serie[f"298 {v}"] = w
        pd.DataFrame([{"data": sc.data(e["g"]), "moneta": d.sim[e["j"]], "ora_segnale": e["h"], "ora_entrata": e["h"] + 1,
                       "funding_24h": float(presi["f"].iat[i]), "lordo": e["lordo"], "spese": e["spese"], "funding": e["funding"],
                       "netto": e["netto"], "f5_in_acquisto": bool(in_f5[i])} for i, e in enumerate(lista)]).to_csv(RIS / f"elenco_eventi_{v}.csv", index=False)
        ea = np.array([anno(e["g"]) for e in lista])
        per_anno = {a: {"eventi": int((ea == a).sum()), "lorda": float(np.mean([e["lordo"] for e in lista if anno(e["g"]) == a])),
                        "netta": float(np.mean([e["netto"] for e in lista if anno(e["g"]) == a])),
                        "funding": float(np.mean([e["funding"] for e in lista if anno(e["g"]) == a]))} for a in ANNI}
        migliori = set(sorted(range(len(lista)), key=lambda i: -lista[i]["netto"])[:5])
        resto = [e for i, e in enumerate(lista) if i not in migliori]
        senza_ev = conto(resto)
        rg = r.copy()
        rg.loc[r.nlargest(5).index] = 0.0
        sens = [d.evento(v, x.j, x.g, x.h, SCARTO_SENS) for x in presi.itertuples()]
        cs = conto(sens)
        tre = conto(lista, 3 * PESO)
        pd.DataFrame({"giorno": tre["r"].index, "rendimento": tre["r"].to_numpy(), "capitale_fine_giorno": tre["E"]}).to_csv(RIS / f"descrittivo_300_{v}.csv.gz", index=False)
        su, giu = btc > 0.05, btc < -0.05
        sd = r.std(ddof=1)
        ws = settimane_di(senza_ev["r"])
        ris[v] = {
            "eventi": len(lista), "media_lorda": float(np.mean([e["lordo"] for e in lista])), "media_netta": float(np.mean([e["netto"] for e in lista])),
            "media_funding": float(np.mean([e["funding"] for e in lista])), "media_spese": float(np.mean([e["spese"] for e in lista])),
            "per_anno": per_anno, "composto": comp(r), "per_anno_composto": ast.per_anno_composto(w),
            "sharpe_52": sharpe(w), "sharpe_365": float(r.mean() / sd * np.sqrt(365)), "discesa_oraria": c["discesa_oraria"],
            "discesa_giornaliera": disc(r), "discesa_settimanale": disc(w), "spese_annue": c["spese"] / 4, "funding_annuo": c["funding"] / 4,
            "esposizione_massima": c["esposizione_massima"],
            "scarto_010": {"media_netta": float(np.mean([e["netto"] for e in sens])), "composto": comp(cs["r"]),
                           "sharpe_52": sharpe(settimane_di(cs["r"])), "discesa_oraria": cs["discesa_oraria"]},
            "senza_5_eventi": {"media_netta": float(np.mean([e["netto"] for e in resto])), "composto": comp(senza_ev["r"]),
                               "sharpe_52": sharpe(ws), "discesa_oraria": senza_ev["discesa_oraria"]},
            "senza_5_giornate": {"composto": comp(rg), "sharpe_52": sharpe(settimane_di(rg)), "discesa_giornaliera": disc(rg)},
            "btc_su": {"settimane": int(su.sum()), "media": float(w[su].mean()), "composto": comp(w[su])},
            "btc_giu": {"settimane": int(giu.sum()), "media": float(w[giu].mean()), "composto": comp(w[giu])},
            "correlazioni": {"F5": float(np.corrcoef(w, basi["F5"])[0, 1]), "F5T": float(np.corrcoef(w, basi["F5T"])[0, 1]),
                             "Bitcoin": float(np.corrcoef(w, btc)[0, 1])},
            "quota_eventi_su_monete_di_F5": float(in_f5.mean()),
            "al_300": {"composto": comp(tre["r"]), "sharpe_52": sharpe(settimane_di(tre["r"])), "discesa_oraria": tre["discesa_oraria"],
                       "minimo_orario_del_conto": tre["minimo_orario"], "esposizione_massima": tre["esposizione_massima"],
                       "per_anno": ast.per_anno_composto(settimane_di(tre["r"]))},
            "caso": a_caso(d, v, lista),
            "compagne": {nb: compagna(w, b, q) for nb, b in basi.items()},
        }
        print(f"[{v}] {time.time() - t_in:.0f}s", file=sys.stderr, flush=True)
    ex = ast.esame(serie, list(serie))
    for v in VARIANTI:
        cand = ex["candidate"][f"298 {v}"]
        e = cand["in_vigore"]
        ris[v]["esame"] = {k: e[k] for k in ("esito", "probabilita", "t", "settimane_efficaci", "per_anno", "ogni_anno_positivo")}
        ris[v]["esame"]["non_ufficiale_regola_prima"] = cand["non_ufficiali"]["regola_fino_al_27_novembre"]["esito"]
        ris[v]["esame"]["famiglia"] = cand["gruppo"]
    basi_info = {nb: {"composto": comp(b), "sharpe_52": sharpe(b), "discesa": disc(b)} for nb, b in basi.items()}
    (RIS / "esame.json").write_text(json.dumps({k: ex[k] for k in ("in_vigore", "candidate")}, indent=1, default=str))
    (RIS / "risultati.json").write_text(json.dumps({"commit": cm, "seme": SEME, "conteggi": conti_ev, "motivo_economico": mot, "basi": basi_info,
                                                    "varianti": ris}, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o)))
    for v in VARIANTI:
        x = ris[v]
        controlli = mot["passa"] and x["caso"]["passa"]
        sola = x["esame"]["esito"] == "PROMETTENTE" and controlli
        compagne = [nb for nb, r in x["compagne"].items() if r["passa_scelta"] and controlli]
        esito = "PROMETTENTE" if sola else (f"compagna di {' e '.join(compagne)}" if compagne else "non passa")
        misure = {k: x[k] for k in ("composto", "sharpe_52", "discesa_oraria", "media_netta", "media_lorda")}
        misure |= {"probabilita": x["esame"]["probabilita"], "t": x["esame"]["t"], "caso_percentile": x["caso"]["percentile_del_vero"],
                   "motivo_semplice": mot["semplice"], "motivo_ic95_basso": mot["ic95_semplice"][0], "motivo_pesata_per_anno": mot["pesata_per_anno"]}
        prove.registra(ID, v, {"variante": v, "k": K, "finestra": FIN, "soglia_funding": SOGLIA_F, "minimo_monete": MIN_MONETE,
                               "peso": PESO, "massimo_posizioni": MASSIMO, "periodo": "2021-01-04..2024-12-29"},
                       "un'ora, tenuta fino a mezzanotte", x["eventi"],
                       json.loads(json.dumps(misure, default=lambda o: o.item())), esito,
                       note="commit = regole chiuse; codice della prova non ancora committato", seme=SEME, commit=cm)
        print(f"{v}: ev {x['eventi']} netta {100 * x['media_netta']:+.2f}% comp {100 * x['composto']:+.1f}% sh {x['sharpe_52']:.2f} disc {100 * x['discesa_oraria']:.1f}% "
              f"caso {x['caso']['percentile_del_vero']:.1f} esame {x['esame']['probabilita']:.2f} t {x['esame']['t']:.2f} -> {esito}")
    print(f"motivo: semplice {100 * mot['semplice']:+.2f}% {[round(100 * z, 2) for z in mot['ic95_semplice']]} pesata {100 * mot['pesata_per_anno']:+.2f}% "
          f"{[round(100 * z, 2) for z in mot['ic95_pesata']]} passa {mot['passa']} | tempo {time.time() - t_in:.0f}s")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception:
        for v in VARIANTI:
            prove.registra(ID, v, {"variante": v}, "un'ora, tenuta fino a mezzanotte", 0, {}, "errore",
                           note=traceback.format_exc()[-300:].replace("\n", " | "), seme=SEME)
        raise
