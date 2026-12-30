"""Prova 336 (TRECENTOTRENTASEIESIMA.md con «Chiuso prima del calcolo», commit 0d487d0): il giorno nero. Nei giorni in cui la moneta di mezzo
perde il 7% o più si comprano le 10 scese più del mercato e si vende il Bitcoin. Tre varianti fisse (A uscita dopo 3 giorni, B ordine limite
al 3% sotto, C uscita dopo 1 giorno), controlli scritti, A e C anche sul 2018-2020. Solo periodo di sviluppo.

Uso (dalla radice del repo):  python3 -W ignore -m research.programma7.trecentotrentaseiesima
"""
from __future__ import annotations

import json
import sys
import time
import traceback
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma6 import asticella as ast, seconda as sc
from research.programma6.esclusi import ESCLUSI
from research.programma7 import duecentonovantacinquesima as d295, pannello_pieno, trecentocinquesima as d305
from research.programma7 import trecentotrentaduesima as t332
from research.programma7.duecentocinquesima import quota
from research.programma7.duecentoventiquattresima import comp, disc, sharpe
from research.src import prove, vault

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_trecentotrentaseiesima"
ID = "trecentotrentaseiesima"
SCALA = "giorno (segnale alla chiusura, ordini all'apertura dopo; B con le ore)"
FILTRI = QUI / "risultati_ottantaseiesima" / "filtri_binance_2026-11-06.json"
STABILI = {s + "USDT" for s in "USDC BUSD TUSD FDUSD USDP DAI EUR GBP".split()}
NERO, NORMALE, DISTANZA, N_PANIERE, N_UNIVERSO, STORIA = -0.07, 0.02, 4, 10, 100, 90
CAPITALE, QUOTA_MONETA, PASSO_BTC, MIN_BTC = 1000.0, 0.05, 0.001, 50.0
TAKER, MAKER, SCARTO_GROSSE, SCARTO_ALTRE, SOTTO = 0.0005, 0.0002, 0.0001, 0.0002, 0.97
VARIANTI = {"A": {"ingresso": 1, "uscita": 4, "limite": False}, "B": {"ingresso": 1, "uscita": 4, "limite": True},
            "C": {"ingresso": 1, "uscita": 2, "limite": False}}
BASI = {"F5": "risultati_duecentocinquantasettesima/base_F5.csv.gz", "F5T": "risultati_duecentottantanovesima/confronto_T1s_F5.csv.gz",
        "G1": "risultati_duecentocinquantasettesima/base_G1.csv.gz"}
CANCELLO = {"2021": ([43, 33, 10, 19], [32, 25, 10, 14]), "2018": ([52, 18, 23], [33, 14, 20])}


def g(*a) -> int:
    return (pd.Timestamp(*a) - pd.Timestamp(0)).days


def data(d: int) -> str:
    return str(pd.Timestamp(int(d), unit="D").date())


def anno(d: int) -> int:
    return pd.Timestamp(int(d), unit="D").year


class Mondo:
    """Un pannello con la mediana dell'universo per giorno e le monete ordinate per scarto."""

    def __init__(self, pan: dict, lunedi: np.ndarray, anni: tuple, pronti: bool):
        self.lunedi, self.anni, self.pronti = lunedi, anni, pronti
        self.t0, self.nomi = int(pan["t0"]), list(pan["simboli"])
        self.base = [n if pronti else sc.simbolo_base(n)[0] for n in self.nomi]
        self.O, self.C, self.H, self.L = (np.asarray(pan[k], float) for k in ("open", "close", "high", "low"))
        self.F = np.nan_to_num(np.asarray(pan["funding"], float))
        V = np.nan_to_num(np.asarray(pan["quote_volume"], float))
        self.ok = np.isfinite(self.C) & (V > 0) & np.isfinite(self.O) & (self.O > 0)
        self.ult_c = pd.DataFrame(np.where(self.ok, self.C, np.nan)).ffill().to_numpy()
        self.jb = self.nomi.index("BTCUSDT")
        self.filtri = json.loads(FILTRI.read_text(encoding="utf-8"))["vero"]
        med = pd.DataFrame(V).rolling(30, min_periods=1).median().shift(1).to_numpy()
        storia = np.cumsum(self.ok, 0) - self.ok
        fuori = np.array([b in STABILI or b in ESCLUSI for b in self.base])
        non_compra = np.array([b in ("BTCUSDT", "ETHUSDT") for b in self.base])
        # giorni di segnale: l'ultima uscita (d+4) non oltre l'apertura del lunedì dopo l'ultima settimana
        self.primo, self.ultimo_d = int(lunedi[0]) - 1, int(lunedi[-1]) + 7 - 4
        self.mediana, self.universo, self.scelte = {}, {}, {}
        for d in range(self.primo, self.ultimo_d + 1):
            i = d - self.t0
            if i < 1:
                continue
            el = np.flatnonzero((storia[i] >= STORIA) & ~fuori & (med[i] > 0) & self.ok[i] & self.ok[i - 1])
            if pronti:                                   # 100 coppie in Bitcoin, più BTCUSDT solo nella mediana
                el = el[el != self.jb]
            el = el[np.argsort(-med[i, el], kind="stable")][:N_UNIVERSO]
            if pronti and self.ok[i, self.jb] and self.ok[i - 1, self.jb]:
                el = np.r_[el, self.jb]
            r = self.C[i, el] / self.C[i - 1, el] - 1
            m = float(np.median(r))
            ordine = sorted(((float(x - m), self.nomi[j], int(j)) for x, j in zip(r, el) if not non_compra[j]))
            self.mediana[d] = m
            self.universo[d] = [j for _, _, j in ordine]
            self.scelte[d] = [j for _, _, j in ordine[:N_PANIERE]]

    def giorni(self, cond) -> list:
        out, ultimo = [], -10**9
        for d in sorted(self.mediana):
            if cond(self.mediana[d]) and d - ultimo >= DISTANZA:
                out.append(d)
                ultimo = d
        return out

    def neri(self) -> list:
        return self.giorni(lambda m: m <= NERO)

    def normali(self) -> list:
        return self.giorni(lambda m: -NORMALE <= m <= NORMALE)

    def conteggi(self) -> tuple:
        giorni = [d for d, m in self.mediana.items() if m <= NERO]
        return tuple([sum(anno(d) == a for d in l) for a in self.anni] for l in (giorni, self.neri()))

    def scarto(self, j: int) -> float:
        return SCARTO_GROSSE if self.base[j] in ("BTCUSDT", "ETHUSDT", "SOLUSDT") else SCARTO_ALTRE

    def quantita(self, j: int, usdt: float, prezzo: float, chiave: str) -> float:
        """La quantità in giù al passo; 0 se sotto il minimo. Senza filtri: minimo 5 USDT e nessun passo."""
        f = self.filtri.get(self.base[j])
        if f is None:
            return usdt / prezzo if usdt >= 5.0 else 0.0
        passo = f.get(chiave) or f["passo"]
        q = np.floor(usdt / prezzo / passo + 1e-9) * passo
        minima = f.get("quantita_minima_a_mercato" if chiave == "passo_a_mercato" else "quantita_minima", 0.0)
        return float(q) if q * prezzo >= f["valore_minimo"] and q >= minima else 0.0

    def prezzo_apertura(self, t: int, j: int) -> float:
        i = t - self.t0
        return float(self.O[i, j]) if self.ok[i, j] else float(self.ult_c[i - 1, j])


class Ore:
    """Candele orarie di sviluppo (per ora dall'epoca) e regolamenti del funding del solo periodo di sviluppo."""

    def __init__(self):
        self.ore, self.reg = {}, {}

    def candele(self, s: str) -> pd.DataFrame:
        if s not in self.ore:
            self.ore[s] = vault.ore_sviluppo(s)
        return self.ore[s]

    def funding_dopo(self, s: str, giorno: int, ora: int) -> float:
        """I tassi del giorno di tenuta ``giorno`` regolati in un'ora successiva a ``ora``."""
        if s not in self.reg:
            arch, nuovi, _, _ = sc._regolamenti(sc.simbolo_base(s)[0])
            x = pd.concat([arch, nuovi], ignore_index=True) if len(nuovi) else arch
            self.reg[s] = x[x["ts"] < vault.ORA_FINE * 3_600_000]
        x = self.reg[s]
        ts = x["ts"].to_numpy(np.int64)
        mask = ((ts // 60_000 - 1) // 1440 == giorno) & (ts // 3_600_000 > ora)
        return float(x["tasso"].to_numpy()[mask].sum())


def paniere(m: Mondo, ore: Ore, d: int, K: float, v: dict, monete: list, libero: bool = False) -> dict:
    """Un paniere: flussi per giorno (lordo, spese, funding, gamba Bitcoin) in USDT, con K = capitale all'apertura di d+ingresso.
    ``libero``: senza minimi né passi (controllo 2). ``monete``: le colonne da comprare."""
    e, x, jb = d + v["ingresso"], d + v["uscita"], m.jb
    giorni = x - e + 1
    lordo, spese, fund, btc = (np.zeros(giorni) for _ in range(4))
    avverso = np.zeros(giorni)
    quota_m = QUOTA_MONETA * K if not libero else 0.5 * K / len(monete)
    posizioni, saltate = [], {"senza_candela": 0, "sotto_minimo": 0, "non_riempite": 0, "senza_ore": 0}
    for j in monete:                                        # (colonna, quantità, giorno d'ingresso, prezzo, ora, costo d'ingresso)
        if not m.ok[e - m.t0, j]:
            saltate["senza_candela"] += 1
            continue
        if v["limite"]:
            lim = SOTTO * m.C[d - m.t0, j]
            q = m.quantita(j, quota_m, lim, "passo")
            if not q:
                saltate["sotto_minimo"] += 1
                continue
            o = ore.candele(m.nomi[j])
            o = o[(o.index >= e * 24) & (o.index < (e + 1) * 24)] if len(o) else o
            if not len(o):
                saltate["senza_ore"] += 1
                continue
            sotto = o.index[o["low"] < lim]
            if not len(sotto):
                saltate["non_riempite"] += 1
                continue
            posizioni.append((j, q, lim, int(sotto[0]), q * lim * MAKER))
        else:
            p = float(m.O[e - m.t0, j])
            q = quota_m / p if libero else m.quantita(j, quota_m, p, "passo_a_mercato")
            if not q:
                saltate["sotto_minimo"] += 1
                continue
            posizioni.append((j, q, p, None, q * p * (TAKER + m.scarto(j))))

    # le vendite di Bitcoin: (giorno, prezzo, quantità, ora)
    vendite, comprato = [], float(sum(q * p for _, q, p, _, _ in posizioni))
    if posizioni and not v["limite"]:
        p = float(m.O[e - m.t0, jb])
        qb = comprato / p if libero else np.floor(comprato / p / PASSO_BTC + 1e-9) * PASSO_BTC
        if qb > 0 and (libero or qb * p >= MIN_BTC):
            vendite.append((e, p, float(qb), None))
    elif posizioni:
        venduto, finora = 0.0, 0.0
        ob = ore.candele("BTCUSDT")
        for h in sorted({z[3] for z in posizioni}):
            finora += sum(q * p for _, q, p, o_, _ in posizioni if o_ == h)
            pb = float(ob["open"].loc[h + 1])
            delta = np.floor(finora / pb / PASSO_BTC + 1e-9) * PASSO_BTC - venduto
            if delta > PASSO_BTC / 2 and delta * pb >= MIN_BTC - 1e-9:
                vendite.append(((h + 1) // 24, pb, float(delta), h + 1))
                venduto += delta

    forzate = 0
    for j, q, p, h, costo in posizioni:
        spese[0] += costo
        rif = p
        for t in range(e, x):
            k = t - e
            dopo = m.prezzo_apertura(t + 1, j)
            lordo[k] += q * (dopo - rif)
            i = t - m.t0
            if m.ok[i, j]:
                if h is not None and t == e:
                    fund[k] += q * m.O[i, j] * ore.funding_dopo(m.nomi[j], t, h)
                else:
                    fund[k] += q * m.O[i, j] * m.F[i, j]
                avverso[k] += q * (m.L[i, j] - rif)
            rif = dopo
        forzate += not m.ok[x - m.t0, j]
        spese[-1] += q * rif * (TAKER + m.scarto(j))
    venduto_usdt = 0.0
    for t0_, p, qb, h in vendite:
        venduto_usdt += qb * p
        c0 = qb * p * (TAKER + SCARTO_GROSSE)
        spese[t0_ - e] += c0
        btc[t0_ - e] -= c0
        rif = p
        for t in range(t0_, x):
            k, i = t - e, t - m.t0
            dopo = m.prezzo_apertura(t + 1, jb)
            lordo[k] -= qb * (dopo - rif)
            btc[k] -= qb * (dopo - rif)
            tasso = ore.funding_dopo("BTCUSDT", t, h) if h is not None and t == t0_ else m.F[i, jb]
            f = -qb * m.O[i, jb] * tasso
            fund[k] += f
            btc[k] -= f
            avverso[k] -= qb * (m.H[i, jb] - rif)
            rif = dopo
        c1 = qb * rif * (TAKER + SCARTO_GROSSE)
        spese[-1] += c1
        btc[-1] -= c1
    ore_tenute = [(x * 24 - (h if h is not None else e * 24)) / 24 for *_, h, _ in posizioni]
    return {"d": d, "e": e, "x": x, "K": K, "lordo": lordo, "spese": spese, "funding": fund, "btc": btc, "netto": lordo - spese - fund,
            "avverso": avverso, "monete": len(posizioni), "comprato": comprato, "venduto": venduto_usdt, "vendite": len(vendite),
            "forzate": forzate, "durata": float(np.mean(ore_tenute)) if ore_tenute else 0.0, "saltate": saltate,
            "nomi": [m.nomi[z[0]] for z in posizioni]}


def conto(m: Mondo, ore: Ore, v: dict, giorni: list, universo: bool = False) -> dict:
    """Il conto composto da 1.000 USDT sui panieri dei ``giorni`` (mai due insieme)."""
    inizio, nw = int(m.lunedi[0]), len(m.lunedi)
    ng = 7 * nw
    voci = {k: np.zeros(ng) for k in ("netto", "lordo", "spese", "funding", "btc")}
    E, lista, occupato = CAPITALE, [], 0
    for d in giorni:
        monete = m.universo[d] if universo else m.scelte[d]
        p = paniere(m, ore, d, E, v, monete, libero=universo)
        assert p["e"] > occupato and p["e"] >= inizio and p["x"] <= inizio + ng, (data(d), p["e"], p["x"])
        occupato = p["x"]
        a = p["e"] - inizio
        for k in voci:
            for n, val in enumerate(p[k]):
                voci[k][min(a + n, ng - 1)] += val
        E += float(p["netto"].sum())
        lista.append(p)
    E_g = CAPITALE + np.r_[0.0, np.cumsum(voci["netto"])[:-1]]         # conto all'inizio di ogni giorno
    base = np.repeat(E_g[::7], 7)
    idx = pd.Index(m.lunedi, name="lunedi")
    w = {k: pd.Series((val / base).reshape(nw, 7).sum(1), index=idx, name="netto" if k == "netto" else k) for k, val in voci.items()}
    assert np.isclose(comp(w["netto"]), E / CAPITALE - 1, rtol=1e-6, atol=1e-8), (comp(w["netto"]), E / CAPITALE - 1)
    # conto ai prezzi peggiori: minimi delle monete e massimo del Bitcoin di ogni giorno tenuto
    picco, disc_peggio, serie_picco = CAPITALE, 0.0, np.maximum.accumulate(np.r_[CAPITALE, CAPITALE + np.cumsum(voci["netto"])])
    for p in lista:
        a = p["e"] - inizio
        peggio = []
        for n in range(len(p["netto"]) - 1):
            k = a + n
            apertura = E_g[k] - (p["spese"][0] if n == 0 else 0.0)
            valore = apertura + p["avverso"][n]
            picco = serie_picco[k]
            disc_peggio = min(disc_peggio, valore / picco - 1)
            peggio.append(valore / p["K"] - 1)
        p["ai_prezzi_peggiori"] = float(min(peggio)) if peggio else 0.0
    return {"w": w, "panieri": lista, "E_fine": E, "disc_peggiori_prezzi": float(disc_peggio)}


def tabella(c: dict) -> pd.DataFrame:
    righe = []
    for p in c["panieri"]:
        K = p["K"]
        righe.append({"giorno_uscita": p["x"], "giorno_segnale": p["d"], "giorno_entrata": p["e"], "data_segnale": data(p["d"]),
                      "monete": p["monete"], "comprato": p["comprato"] / K, "venduto_btc": p["venduto"] / K,
                      "scoperto": (p["comprato"] - p["venduto"]) / K, "capitale": K, "netto": float(p["netto"].sum()) / K,
                      "lordo": float(p["lordo"].sum()) / K, "spese": float(p["spese"].sum()) / K, "funding": float(p["funding"].sum()) / K,
                      "gamba_btc": float(p["btc"].sum()) / K, "ai_prezzi_peggiori": p["ai_prezzi_peggiori"], "durata": p["durata"],
                      "uscite_forzate": p["forzate"], "vendite_btc": p["vendite"], **p["saltate"], "nomi": " ".join(p["nomi"])})
    return pd.DataFrame(righe)


def blocco(o: pd.DataFrame) -> dict:
    a = o[o.monete > 0]
    vinte, perse = a[a.netto > 0], a[a.netto <= 0]
    med = lambda s: float(s.mean()) if len(s) else None
    return {"giorni_usati": int(len(o)), "panieri": int(len(a)), "entrate": int(a.monete.sum()), "durata_media_giorni": med(a.durata),
            "quota_vinte": float((a.netto > 0).mean()) if len(a) else None, "vincita_media": med(vinte.netto), "perdita_media": med(perse.netto),
            "netto_medio": med(a.netto), "lordo_medio": med(a.lordo),
            "netto_medio_per_dollaro_comprato": float(a.netto.sum() / a.comprato.sum()) if len(a) else None,
            "uscite_regolari": int(a.monete.sum() - a.uscite_forzate.sum()), "uscite_ultima_chiusura": int(a.uscite_forzate.sum()),
            "scoperto_medio": med(a.scoperto), "scoperto_massimo": float(a.scoperto.max()) if len(a) else None,
            "senza_bitcoin": int((a.venduto_btc == 0).sum()), **{k: int(o[k].sum()) for k in ("senza_candela", "sotto_minimo", "non_riempite", "senza_ore")},
            "peggiori": [{"data": r.data_segnale, "netto": float(r.netto), "ai_prezzi_peggiori": float(r.ai_prezzi_peggiori)}
                         for r in a.nsmallest(5, "netto").itertuples()]}


def misure(m: Mondo, c: dict) -> dict:
    o, w = tabella(c), c["w"]
    n = w["netto"]
    anni_w = np.asarray(ast._anni(n)[1])
    anni_o = o.giorno_entrata.map(anno)

    def voci(mask):
        return {"netto_somma": float(n[mask].sum()), "netto_composto": float(comp(n[mask])),
                **{k: float(w[k][mask].sum()) for k in ("lordo", "spese", "funding")}, "gamba_btc": float(w["btc"][mask].sum()),
                "settimana_peggiore": float(n[mask].min())}

    return {"tutto": voci(np.ones(len(n), bool)) | blocco(o), "per_anno": {str(a): voci(anni_w == a) | blocco(o[anni_o == a]) for a in m.anni},
            "sharpe_52": sharpe(n), "discesa": disc(n), "discesa_ai_prezzi_peggiori": c["disc_peggiori_prezzi"], "conto_finale": c["E_fine"]}


def gruppi_f5(w: pd.Series, b: pd.Series) -> dict:
    out = {}
    for nome, mask in (("sotto -5%", b < -0.05), ("da -5% a sotto 0", (b >= -0.05) & (b < 0)), ("da 0 in su", b >= 0)):
        x = w[mask.to_numpy()]
        anni = pd.to_datetime(x.index.to_numpy(), unit="D").year.to_numpy()
        out[nome] = {"settimane": int(len(x)), "media": float(x.mean()), "somma": float(x.sum()), "settimane_con_operazioni": int((x != 0).sum()),
                     "per_anno": {str(a): [int((anni == a).sum()), float(x[anni == a].mean())] for a in sorted(set(anni))}}
    return out


def puro(o):
    return json.loads(json.dumps(o, default=lambda z: z.item() if hasattr(z, "item") else str(z)))


def salva(c: dict, nome_w: str, nome_o: str):
    w = c["w"]["netto"]
    vault.controlla_serie(w, "settimane")
    w.to_frame().to_csv(RIS / nome_w, float_format="%.12g")
    o = tabella(c)
    vault.controlla_serie(pd.Series(0.0, index=o["giorno_uscita"]))
    o.to_csv(RIS / nome_o, index=False, float_format="%.10g")


def main() -> int:
    t_in = time.time()
    RIS.mkdir(exist_ok=True)
    lun21, lun18 = d295.LUNEDI, t332.LUNEDI
    assert len(lun21) == 208 and len(lun18) == 156
    m21 = Mondo(pannello_pieno.sviluppo(), lun21, (2021, 2022, 2023, 2024), False)
    m18 = Mondo(t332.pannello(), lun18, (2018, 2019, 2020), True)
    trovati = {"2021": m21.conteggi(), "2018": m18.conteggi()}
    passa = all(trovati[k] == CANCELLO[k] for k in CANCELLO)
    (RIS / "cancello.json").write_text(json.dumps({"passa": passa, "giorni_e_panieri": trovati}) + "\n")
    print("cancello", "passa" if passa else "NON passa", trovati, flush=True)
    if not passa:
        return 2

    ore = Ore()
    neri, neri18 = m21.neri(), m18.neri()
    reg = prove.CARTELLA / f"{ID}.csv"
    gia = reg.exists() and "A" in set(pd.read_csv(reg)["id_variante"])       # chi riproduce la prova non aggiunge righe
    parametri = {v: {**VARIANTI[v], "soglia": NERO, "monete": N_PANIERE, "universo": N_UNIVERSO, "distanza": DISTANZA,
                     "quota_moneta": QUOTA_MONETA, "sotto": SOTTO if VARIANTI[v]["limite"] else None} for v in VARIANTI}
    try:
        ris, serie, serie18 = {"2021_2024": {}, "2018_2020": {}, "controlli": {}}, {}, {}
        for v, p in VARIANTI.items():
            c = conto(m21, ore, p, neri)
            salva(c, f"settimane_{v}.csv.gz", f"operazioni_{v}.csv.gz")
            ris["2021_2024"][v], serie[v] = misure(m21, c), c["w"]["netto"]
            print(v, f"calcolata, {time.time() - t_in:.0f}s", flush=True)
        for v in ("A", "C"):
            c = conto(m18, ore, VARIANTI[v], neri18)
            salva(c, f"controllo_settimane_2018_2020_{v}.csv.gz", f"controllo_operazioni_2018_2020_{v}.csv.gz")
            ris["2018_2020"][v], serie18[v] = misure(m18, c), c["w"]["netto"]

        normali = m21.normali()
        for nome, (args, extra) in {"1_giorni_normali": ((VARIANTI["A"], normali), {}), "2_mercato_intero": ((VARIANTI["A"], neri), {"universo": True}),
                                    "3_un_giorno_di_ritardo": (({"ingresso": 2, "uscita": 5, "limite": False}, neri), {})}.items():
            c = conto(m21, ore, *args, **extra)
            salva(c, f"controllo_settimane_{nome}.csv.gz", f"controllo_operazioni_{nome}.csv.gz")
            ris["controlli"][nome] = misure(m21, c)
        print("controlli", f"{time.time() - t_in:.0f}s", flush=True)

        es = ast.esame({f"336{v}": serie[v] for v in VARIANTI}, [f"336{v}" for v in VARIANTI], base=({}, []))   # nel mazzo solo queste serie
        esami = {v: es["candidate"][f"336{v}"]["in_vigore"] for v in VARIANTI}
        basi = {n: d295.base_settimane(QUI / f) for n, f in BASI.items()}
        q = quota(vault.pannello_sviluppo(), pd.Index(lun21), False)
        compagne, gruppi = {}, {}
        for v in VARIANTI:
            compagne[v] = {}
            for n, b in basi.items():
                z = d305.compagna(serie[v], b, q)
                z["correlazione"] = float(np.corrcoef(b, serie[v])[0, 1])
                compagne[v][n] = z
            gruppi[v] = gruppi_f5(serie[v], basi["F5"])
        ris |= {"esami": esami, "compagne": compagne, "gruppi_f5": gruppi}
        (RIS / "misure.json").write_text(json.dumps(puro(ris), indent=1, ensure_ascii=False) + "\n")

        composto18 = {v: float(comp(serie18[v])) for v in serie18}
        composto18_b = all(x > 0 for x in composto18.values())
        for v in VARIANTI:
            e, a = esami[v], ris["2021_2024"][v]
            anni_ok = composto18_b if v == "B" else composto18[v] > 0
            compagna = {n: bool(z["passa"] and gruppi[v]["sotto -5%"]["media"] > 0) for n, z in compagne[v].items()}
            esito = "passa" if e.get("esito") == "PROMETTENTE" or any(compagna.values()) else "no"
            mis = {"netto_somma": a["tutto"]["netto_somma"], "netto_composto": a["tutto"]["netto_composto"], "sharpe_52": a["sharpe_52"],
                   "discesa": a["discesa"], "per_anno": {k: x["netto_somma"] for k, x in a["per_anno"].items()}, "esame": puro(e),
                   "compagna": compagna, "media_f5_sotto_5": gruppi[v]["sotto -5%"]["media"],
                   "composto_2018_2020": composto18.get(v), "condizione_2018_2020": bool(anni_ok)}
            print(v, esito, "esame", puro(e), "compagna", compagna, "2018-20", anni_ok)
            if not gia:
                prove.registra(ID, v, parametri[v], SCALA, a["tutto"]["panieri"], puro(mis), esito, seme=305,
                               note="periodo di sviluppo; n = panieri con almeno una moneta; B senza conto 2018-2020 (mancano le ore)")
    except Exception as ex:  # noqa: BLE001
        traceback.print_exc()
        for v in VARIANTI:
            prove.registra(ID, v, parametri[v], SCALA, 0, {"errore": repr(ex)[:200]}, "errore", note="calcolo interrotto")
        return 1
    print(f"fine in {time.time() - t_in:.0f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
