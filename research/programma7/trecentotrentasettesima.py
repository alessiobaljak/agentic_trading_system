"""Prova 337 (TRECENTOTRENTASETTESIMA.md con «Chiuso prima del calcolo», commit c93a17c): le monete adolescenti (181-730 giorni) vendute,
le veterane (oltre 730) comprate. Tre varianti fisse: A parti uguali, B lati a pari beta, C contro Bitcoin. Solo sviluppo (fino al 2024)
e anni vecchi a pronti (luglio 2019 - dicembre 2020).

Uso (dalla radice del repo):  python3 -W ignore -m research.programma7.trecentotrentasettesima [conteggi]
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
from research.programma7 import trecentotrentaduesima as s332
from research.programma7.duecentocinquesima import quota
from research.programma7.duecentoventiquattresima import comp, disc, sharpe
from research.src import prove, vault

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_trecentotrentasettesima"
ID = "trecentotrentasettesima"
SEME, ESTRAZIONI, CAPITALE = 337, 100, 1000.0
SCALA = "settimana (lunedì 00:00 UTC, apertura giornaliera)"
FUORI = set(ESCLUSI) | {"BTCUSDT", "ETHBTCUSDT"} | {x + "USDT" for x in "USDC BUSD TUSD FDUSD USDP USDE UST DAI PYUSD USD1".split()}
FILTRI = json.loads((QUI / "risultati_ottantaseiesima" / "filtri_binance_2026-11-06.json").read_text())["vero"]
giorno = s332.giorno
LUNEDI = np.arange(giorno(2021, 1, 4), giorno(2024, 12, 23) + 1, 7)
VECCHI = np.arange(giorno(2019, 7, 1), giorno(2020, 12, 21) + 1, 7)
BASI = {"F5": QUI / "risultati_duecentocinquantasettesima" / "base_F5.csv.gz",
        "F5T": QUI / "risultati_duecentottantanovesima" / "confronto_T1s_F5.csv.gz",
        "G1": QUI / "risultati_duecentocinquantasettesima" / "base_G1.csv.gz"}
# punti 2 e 3 di «Chiuso prima del calcolo»: date scritte a mano e cambi di nome (la moneta nuova prende la data della vecchia)
DATE = {"LUNA2": "2022-05-31", "BCH": "2017-08-17", "BCHABC": "2017-08-17", "AAVE": "2017-12-12", "EGLD": "2019-07-04", "BSV": "2018-11-16"}
NOMI = {"POL": "MATIC", "RENDER": "RNDR", "KAIA": "KLAY", "G": "GAL", "VIC": "TOMO", "COMBO": "COCOS", "BTTC": "BTT", "LUNC": "LUNA"}
VARIANTI = ("A", "B", "C")


def dt(g) -> str:
    return str((pd.Timestamp(0) + pd.Timedelta(days=int(g))).date())


def anno(g) -> int:
    return (pd.Timestamp(0) + pd.Timedelta(days=int(g))).year


def moneta(s: str) -> str:
    from research.programma7.trecentotrentasettesima_scarico import moneta as m
    return m(s)


def g_di(x: str) -> int:
    return (pd.Timestamp(x) - pd.Timestamp(0)).days


class Dati:
    def __init__(self, pan: dict, correzioni: bool = True):
        self.S, self.t0 = list(pan["simboli"]), int(pan["t0"])
        self.O, self.H, self.L, self.C = (np.asarray(pan[c], float) for c in ("open", "high", "low", "close"))
        self.V, self.F = np.asarray(pan["quote_volume"], float), np.nan_to_num(np.asarray(pan["funding"], float))
        T = len(self.C)
        self.ha = np.isfinite(self.C)
        self.n = np.cumsum(self.ha, axis=0)
        self.ultimo = np.where(self.ha.any(0), self.t0 + T - 1 - self.ha[::-1].argmax(0), -1)
        self.CF = pd.DataFrame(self.C).ffill().to_numpy()
        self.btc = self.S.index("BTCUSDT")
        with np.errstate(invalid="ignore"):
            self.R = np.vstack([np.full(len(self.S), np.nan), self.C[1:] / self.C[:-1] - 1])
        e = pd.read_csv(QUI / "eta_monete_binance.csv")
        e["g"] = e["primo_giorno"].map(g_di)
        pronti = e.groupby("moneta")["g"].min().to_dict()
        if correzioni:
            for nuovo, vecchio in NOMI.items():
                if vecchio in pronti:
                    pronti[nuovo] = min(pronti[vecchio], pronti.get(nuovo, 10**9))
            for m, x in DATE.items():
                pronti[m] = min(g_di(x), pronti.get(m, 10**9))
        primo = np.where(self.ha.any(0), self.ha.argmax(0) + self.t0, 10**9)
        self.nascita = np.array([min(int(primo[j]), pronti.get(moneta(s), 10**9)) for j, s in enumerate(self.S)])
        self.costo = np.array([sc.TAKER + float(sc.m5.scarto(s)) for s in self.S])
        self.fuori = np.array([s in FUORI for s in self.S])
        self._uni, self._beta = {}, {}

    def universo(self, lun: int) -> list:
        """Indici delle prime 100 monete per volume mediano dei 30 giorni fino a domenica (dalla più scambiata)."""
        if lun not in self._uni:
            k = lun - self.t0
            v = []
            for j in np.flatnonzero(self.ha[k - 1] & (self.n[k - 1] >= 90) & ~self.fuori):
                x = self.V[k - 30:k, j]
                v.append((float(np.median(x[np.isfinite(x)])), self.S[j], int(j)))
            v.sort(reverse=True)
            self._uni[lun] = [j for _, _, j in v[:100]]
        return self._uni[lun]

    def gruppi(self, lun: int) -> tuple:
        u = self.universo(lun)
        eta = {j: lun - self.nascita[j] for j in u}
        return ([j for j in u if 181 <= eta[j] <= 730], [j for j in u if eta[j] > 730], [j for j in u if eta[j] < 181])

    def beta(self, lun: int, j: int) -> float:
        if (lun, j) not in self._beta:
            k = lun - self.t0
            x, y = self.R[max(k - 90, 0):k, self.btc], self.R[max(k - 90, 0):k, j]
            ok = np.isfinite(x) & np.isfinite(y)
            b = 1.0
            if ok.sum() >= 60:
                b = float(np.cov(x[ok], y[ok])[0, 1] / np.var(x[ok], ddof=1))
            self._beta[(lun, j)] = b
        return self._beta[(lun, j)]

    def pesi(self, v: str, lun: int, segnale: int | None = None, gruppi: tuple | None = None) -> dict:
        """Peso voluto con segno (quota del conto). Lati sotto 10 monete: contanti. ``segnale``: lunedì della lista (ritardo)."""
        s = lun if segnale is None else segnale
        ado, vet, _ = self.gruppi(s) if gruppi is None else gruppi
        if len(ado) < 10 or (v != "C" and len(vet) < 10):
            return {}
        corto = lungo = 0.5
        if v == "B":
            bv, ba = np.mean([self.beta(s, j) for j in vet]), np.mean([self.beta(s, j) for j in ado])
            if bv > 0 and ba > 0:
                corto, lungo = float(bv / (bv + ba)), float(ba / (bv + ba))
        w = {j: -min(corto / len(ado), 0.10) for j in ado}
        if v == "C":
            w[self.btc] = lungo
        else:
            w |= {j: min(lungo / len(vet), 0.10) for j in vet}
        return w


def conta(d: Dati, lunedi) -> dict:
    r = []
    for lun in lunedi:
        a, v, n = d.gruppi(int(lun))
        r.append((anno(lun), len(d.universo(int(lun))), len(a), len(v), len(n), len(a) >= 10 and len(v) >= 10, len(a) >= 10, int(lun)))
    x = pd.DataFrame(r, columns="anno uni ado vet neo okA okC lun".split())
    out = {}
    for a, g in x.groupby("anno"):
        out[int(a)] = {"settimane": len(g), "universo_mediana": float(g.uni.median()), "universo_minimo": int(g.uni.min()),
                       "adolescenti_mediana": float(g.ado.median()), "adolescenti_minimo": int(g.ado.min()),
                       "veterane_mediana": float(g.vet.median()), "veterane_minimo": int(g.vet.min()),
                       "contanti_A_B": int((~g.okA).sum()), "contanti_C": int((~g.okC).sum())}
    out["prima_settimana_attiva_A"] = dt(x[x.okA].lun.min())
    return out


def esegui(d: Dati, lunedi, pesi, dettagli: bool = True) -> dict:
    """Il conto composto: ordini all'apertura del lunedì, quantità in giù, minimi di Binance, funding dei sette giorni."""
    E, picco, qty, op, ops = CAPITALE, CAPITALE, {}, {}, []
    righe, conti = [], {"sotto_minimo_entrate": 0, "sotto_minimo_ritocchi": 0, "ordini": 0, "senza_apertura": 0, "senza_filtri": 0}
    peggiore, lordi_lati, corto_monete, dd_anno = 0.0, [], [], {}

    def scambia(j, dq, p, voci):
        c = abs(dq) * p * d.costo[j]
        voci["spese"] += c
        if j in op:
            op[j]["spese"] += c
        conti["ordini"] += 1
        return c

    def chiudi(j, giorno_u, motivo):
        o = op.pop(j)
        o["giorno_uscita"], o["motivo"] = int(giorno_u), motivo
        o["netto_usdt"] = o["prezzo_usdt"] - o["funding_usdt"] - o["spese"]
        ops.append(o)
        del qty[j]

    for i, lun in enumerate(lunedi):
        lun = int(lun)
        k = lun - d.t0
        w = pesi(lun)
        E0 = E
        voci = {"prezzo": 0.0, "spese": 0.0, "funding": 0.0, "comprato": 0.0, "venduto": 0.0}
        for j in sorted(set(qty) | set(w)):
            p = d.O[k, j]
            if not np.isfinite(p):
                conti["senza_apertura"] += 1
                continue
            cur, tv = qty.get(j, 0.0), w.get(j, 0.0) * E0
            if cur and (tv == 0 or np.sign(tv) != np.sign(cur)):
                c = scambia(j, cur, p, voci)
                voci["venduto" if cur < 0 else "comprato"] -= c
                chiudi(j, lun, "lato in contanti" if not w else ("cambio di lato" if tv else "uscita dalla lista"))
                cur = 0.0
            if not tv or (cur and abs(cur * p - tv) <= 0.25 * abs(tv)):
                continue
            f = FILTRI.get(d.S[j])
            passo = (f["passo_a_mercato"] or f["passo"]) if f else 0.0
            minimo = max(f["valore_minimo"], f["quantita_minima_a_mercato"] * p) if f else 5.0
            dq = tv / p - cur
            if passo:
                dq = np.sign(dq) * np.floor(abs(dq) / passo + 1e-9) * passo
            if abs(dq) * p < minimo or dq == 0:
                conti["sotto_minimo_ritocchi" if cur else "sotto_minimo_entrate"] += 1
                continue
            if f is None:
                conti["senza_filtri"] += 1
            if not cur:
                op[j] = {"moneta": d.S[j], "lato": "comprata" if tv > 0 else "venduta", "giorno_entrata": lun, "valore_entrata": abs(dq) * p,
                         "conto_entrata": E0, "prezzo_usdt": 0.0, "funding_usdt": 0.0, "spese": 0.0}
            c = scambia(j, dq, p, voci)
            voci["comprato" if tv > 0 else "venduto"] -= c
            qty[j] = cur + float(dq)

        dopo = E0 - voci["spese"]
        lordo_l = sum(q * d.O[k, j] for j, q in qty.items() if q > 0 and np.isfinite(d.O[k, j])) / E0
        lordo_c = -sum(q * d.O[k, j] for j, q in qty.items() if q < 0 and np.isfinite(d.O[k, j])) / E0
        lordi_lati.append((lordo_l, lordo_c, bool(w)))
        intra = np.zeros(7)
        for j in list(qty):
            q = qty[j]
            p0 = d.O[k, j] if np.isfinite(d.O[k, j]) else d.CF[k - 1, j]
            tolta = d.ultimo[j] < lun + 7
            fine = (int(d.ultimo[j]) - d.t0 + 1) if tolta else k + 7
            if tolta:
                p1 = d.CF[fine - 1, j]
            else:
                p1 = d.O[k + 7, j] if np.isfinite(d.O[k + 7, j]) else d.CF[k + 6, j]
            att = np.where(np.isfinite(d.O[k:fine, j]), d.O[k:fine, j], d.CF[k:fine, j])
            fu = q * att * d.F[k:fine, j]
            pp = q * (p1 - p0)
            voci["prezzo"] += pp
            voci["funding"] += fu.sum()
            op[j]["prezzo_usdt"] += pp
            op[j]["funding_usdt"] += fu.sum()
            lato = "comprato" if q > 0 else "venduto"
            voci[lato] += pp - fu.sum()
            if q < 0 and j != d.btc:
                corto_monete.append((pp / E0, d.S[j], lun, p1 / p0 - 1))
            cattivo = (d.L if q > 0 else d.H)[k:k + 7, j]
            cattivo = np.where(np.isfinite(cattivo), cattivo, d.CF[k:k + 7, j])
            x = q * (cattivo - p0)
            x[len(fu):] = pp
            intra += x - np.cumsum(np.pad(fu, (0, 7 - len(fu))))
            if tolta:
                c = scambia(j, q, p1, voci)
                voci[lato] -= c
                chiudi(j, int(d.ultimo[j]), "moneta tolta")
        if i == len(lunedi) - 1:
            for j in list(qty):
                p = d.O[k + 7, j] if np.isfinite(d.O[k + 7, j]) else d.CF[k + 6, j]
                lato = "comprato" if qty[j] > 0 else "venduto"
                c = scambia(j, qty[j], p, voci)
                voci[lato] -= c
                chiudi(j, lun + 7, "fine periodo")
        picco = max(picco, E0)
        dentro = float((dopo + intra).min() / picco - 1)
        peggiore = min(peggiore, dentro)
        a = anno(lun)
        dd_anno[a] = min(dd_anno.get(a, 0.0), dentro)
        E = E0 + voci["prezzo"] - voci["spese"] - voci["funding"]
        assert E > 0
        righe.append({"lunedi": lun, "netto": E / E0 - 1} | {n: v / E0 for n, v in voci.items()})
    x = pd.DataFrame(righe).set_index("lunedi")
    out = {"w": x["netto"], "voci": x, "finale": E}
    if dettagli:
        o = pd.DataFrame(ops)
        o["giorni"] = o["giorno_uscita"] - o["giorno_entrata"]
        o["rendimento"] = o["netto_usdt"] / o["valore_entrata"]
        o["sul_conto"] = o["netto_usdt"] / o["conto_entrata"]
        attive = [(l, c) for l, c, on in lordi_lati if on]
        out |= {"ops": o.set_index("giorno_uscita").sort_index(kind="stable"), "conti": conti, "prezzi_peggiori": peggiore,
                "prezzi_peggiori_anno": dd_anno, "lordo_comprato": float(np.mean([l for l, _ in attive])),
                "lordo_venduto": float(np.mean([c for _, c in attive])), "corte": sorted(corto_monete)[:3]}
    return out


def misure(r: dict) -> dict:
    x, o = r["voci"], r["ops"]
    anni_w = np.array([anno(i) for i in x.index])
    anni_o = o["giorno_entrata"].map(anno).to_numpy()

    def blocco(mw, mo):
        w, oo = x[mw], o[mo]
        v, p = oo["rendimento"][oo.netto_usdt > 0], oo["rendimento"][oo.netto_usdt <= 0]
        return {"somma": float(w.netto.sum()), "composto": comp(w.netto), "lordo": float(w.prezzo.sum()), "spese": float(w.spese.sum()),
                "funding": float(w.funding.sum()), "lato_comprato": float(w.comprato.sum()), "lato_venduto": float(w.venduto.sum()),
                "entrate": int(len(oo)), "durata_giorni": float(oo.giorni.mean()) if len(oo) else 0.0,
                "vinte": float((oo.netto_usdt > 0).mean()) if len(oo) else 0.0, "vincita_media": float(v.mean()) if len(v) else 0.0,
                "perdita_media": float(p.mean()) if len(p) else 0.0, "uscite": {a: int(b) for a, b in oo.motivo.value_counts().items()},
                "operazione_peggiore_sul_conto": float(oo.sul_conto.min()) if len(oo) else 0.0,
                "settimana_peggiore": float(w.netto.min()), "discesa": disc(w.netto), "sharpe_52": sharpe(w.netto)}

    anni = {int(a): blocco(anni_w == a, anni_o == a) for a in sorted(set(anni_w))}
    for a, b in anni.items():
        b["discesa_prezzi_peggiori"] = r["prezzi_peggiori_anno"][a]
    peg = o.nsmallest(5, "sul_conto")
    return {"tutto": blocco(np.ones(len(x), bool), np.ones(len(o), bool)) | {"discesa_prezzi_peggiori": r["prezzi_peggiori"]},
            "per_anno": anni, "conti": r["conti"], "conto_finale": r["finale"], "lordo_comprato_medio": r["lordo_comprato"],
            "lordo_venduto_medio": r["lordo_venduto"],
            "operazioni_peggiori": [{"moneta": m.moneta, "lato": m.lato, "entrata": dt(m.giorno_entrata), "sul_conto": m.sul_conto,
                                     "sul_valore": m.rendimento} for m in peg.itertuples()],
            "vendute_peggiori_in_una_settimana": [{"moneta": s, "lunedi": dt(l), "sul_conto": float(c), "prezzo": float(z)}
                                                  for c, s, l, z in r["corte"]]}


def dieci_e_mercato(d: Dati, r: dict) -> dict:
    """Controllo 3: le dieci settimane peggiori; i lati quando almeno l'80% delle monete piccole (posti 51-100) sale e quando almeno
    l'80% di tutto l'universo scende (apertura su apertura del lunedì)."""
    su, giu = [], []
    for lun in r["w"].index:
        k = int(lun) - d.t0
        u = d.universo(int(lun))
        z = d.O[k + 7, u] / d.O[k, u] - 1
        if (z[50:][np.isfinite(z[50:])] > 0).mean() >= 0.8:
            su.append(lun)
        if (z[np.isfinite(z)] < 0).mean() >= 0.8:
            giu.append(lun)
    x = r["voci"]
    q = lambda s: {"settimane": len(s), "netto_medio": float(x.loc[s].netto.mean()), "venduto_medio": float(x.loc[s].venduto.mean()),
                   "comprato_medio": float(x.loc[s].comprato.mean()), "netto_somma": float(x.loc[s].netto.sum())}
    return {"piccole_salgono": q(su), "mercato_scende": q(giu),
            "dieci_peggiori": [{"lunedi": dt(i), "netto": float(v)} for i, v in r["w"].nsmallest(10).items()]}


def a_caso(d: Dati, k: int) -> float:
    rng = np.random.default_rng([SEME, k])
    liste = {}
    for lun in LUNEDI:
        lun = int(lun)
        a, v, _ = d.gruppi(lun)
        u = rng.permutation(d.universo(lun)).tolist()
        liste[lun] = (u[:len(a)], u[len(a):len(a) + len(v)], u[len(a) + len(v):])
    return esegui(d, LUNEDI, lambda l: d.pesi("A", l, gruppi=liste[l]), dettagli=False)["w"]


def puro(o):
    return json.loads(json.dumps(o, default=lambda z: z.item() if hasattr(z, "item") else str(z)))


def salva(w: pd.Series, nome: str):
    s = w.rename("netto")
    s.index.name = "lunedi"
    vault.controlla_serie(s, "settimane")
    s.to_frame().to_csv(RIS / nome)


def main() -> int:
    t_in = time.time()
    RIS.mkdir(exist_ok=True)
    assert abs(sc.TAKER - 0.0005) < 1e-12 and float(sc.m5.scarto("BTCUSDT")) == 0.0001 and float(sc.m5.scarto("ADAUSDT")) == 0.0002
    pan = pannello_pieno.sviluppo()
    d = Dati(pan)
    conteggi = {"sviluppo": conta(d, LUNEDI), "senza_le_correzioni_dei_nomi": conta(Dati(pan, correzioni=False), LUNEDI)}
    pv = s332.pannello()
    dv = Dati(pv)
    conteggi["vecchi"] = conta(dv, VECCHI)
    (RIS / "conteggi.json").write_text(json.dumps(conteggi, indent=1, ensure_ascii=False))
    for n, c in conteggi.items():
        print(n, "; ".join(f"{a} ado {x['adolescenti_mediana']:.0f}({x['adolescenti_minimo']}) vet {x['veterane_mediana']:.0f}"
                           f"({x['veterane_minimo']}) contanti {x['contanti_A_B']}/{x['contanti_C']}" for a, x in c.items() if isinstance(a, int)),
              c["prima_settimana_attiva_A"])
    if sys.argv[1:] == ["conteggi"]:
        return 0
    assert len(LUNEDI) == 208 and len(VECCHI) == 78 and (LUNEDI == d295.LUNEDI).all()

    ris, serie = {}, {}
    for v in VARIANTI:
        r = esegui(d, LUNEDI, lambda l, v=v: d.pesi(v, l))
        serie[v] = r["w"]
        salva(r["w"], f"settimane_{v}.csv.gz")
        o = r["ops"]
        vault.controlla_serie(o["netto_usdt"], "giorni")
        o.to_csv(RIS / f"operazioni_{v}.csv.gz", float_format="%.10g")
        rit = esegui(d, LUNEDI, lambda l, v=v: d.pesi(v, l, segnale=l - 7))["w"]
        salva(rit, f"controllo_ritardo_{v}.csv.gz")
        ris[v] = misure(r) | {"mercato": dieci_e_mercato(d, r), "ritardo": {"somma": float(rit.sum()), "composto": comp(rit),
                              "per_anno": {int(a): float(z) for a, z in rit.groupby([anno(i) for i in rit.index]).sum().items()}}}
        print(v, "fatta", f"{time.time() - t_in:.0f}s")

    for v in ("A", "C"):                                                  # controllo 5: anni vecchi, funding zero
        r = esegui(dv, VECCHI, lambda l, v=v: dv.pesi(v, l))
        salva(r["w"], f"controllo_settimane_{v}.csv.gz")
        r["ops"].to_csv(RIS / f"controllo_operazioni_{v}.csv.gz", float_format="%.10g")
        ris[v]["vecchi"] = misure(r)

    casi = []
    for k in range(ESTRAZIONI):
        w = a_caso(d, k)
        casi.append((float(w.sum()), comp(w)))
    casi = np.array(casi)
    np.savetxt(RIS / "controllo_caso.csv", casi, delimiter=",", header="somma,composto", comments="", fmt="%.10g")
    caso = {"estrazioni": ESTRAZIONI, "battute_dalla_A_somma": int((serie["A"].sum() > casi[:, 0]).sum()),
            "battute_dalla_A_composto": int((comp(serie["A"]) > casi[:, 1]).sum()),
            "somma_quantili_min_5_50_95_max": [float(z) for z in np.quantile(casi[:, 0], [0, 0.05, 0.5, 0.95, 1])]}
    print("caso fatto", f"{time.time() - t_in:.0f}s")

    nomi = {v: f"337{v}" for v in VARIANTI}
    es = ast.esame({nomi[v]: serie[v] for v in VARIANTI}, list(nomi.values()), base=({}, []))
    q = quota(vault.pannello_sviluppo(), pd.Index(d295.LUNEDI), False)
    basi = {n: d295.base_settimane(f) for n, f in BASI.items()}
    for v in VARIANTI:
        e = es["candidate"][nomi[v]]["in_vigore"]
        ris[v]["esame"] = {k: e[k] for k in ("esito", "probabilita", "t")}
        ris[v]["compagna"] = {}
        c = serie[v].copy()
        for n, b in basi.items():
            assert (c.index.to_numpy() == b.index.to_numpy()).all()
            x = d305.compagna(c, b, q)
            x["correlazione"] = float(np.corrcoef(b, c)[0, 1])
            ris[v]["compagna"][n] = x
        f5 = basi["F5"].to_numpy()
        gr = {"F5 sotto -5%": f5 < -0.05, "F5 da -5% a 0": (f5 >= -0.05) & (f5 < 0), "F5 da 0 in su": f5 >= 0}
        ris[v]["gruppi_F5"] = {n: {"settimane": int(m.sum()), "media": float(c.to_numpy()[m].mean()), "somma": float(c.to_numpy()[m].sum()),
                                   "positive": float((c.to_numpy()[m] > 0).mean())} for n, m in gr.items()}

    (RIS / "risultati.json").write_text(json.dumps(puro({"commit": prove._commit(), "seme": SEME, "conteggi": conteggi, "caso": caso,
                                                        "varianti": ris}), indent=1, ensure_ascii=False) + "\n")
    reg = prove.CARTELLA / f"{ID}.csv"
    fatte = set(pd.read_csv(reg)["id_variante"]) if reg.exists() else set()        # chi riproduce non aggiunge righe
    for v in VARIANTI:
        if v in fatte:
            continue
        x, t = ris[v], ris[v]["tutto"]
        prove.registra(ID, v, {"variante": v, "periodo": "2021-01-04..2024-12-30", "eta_adolescenti": [181, 730], "universo": 100,
                               "banda": 0.25, "capitale": CAPITALE, "estrazioni": ESTRAZIONI if v == "A" else 0},
                       SCALA, len(serie[v]),
                       puro({"somma": t["somma"], "composto": t["composto"], "per_anno": {a: y["somma"] for a, y in x["per_anno"].items()},
                             "discesa": t["discesa"], "sharpe_52": t["sharpe_52"], "t": x["esame"]["t"],
                             "probabilita": x["esame"]["probabilita"], "entrate": t["entrate"],
                             "costo_medio_settimana": t["spese"] / len(serie[v]),
                             "compagna_passa": {n: y["passa"] for n, y in x["compagna"].items()},
                             "vecchi_composto": x.get("vecchi", {}).get("tutto", {}).get("composto")}),
                       x["esame"]["esito"], note="regole c93a17c; codice non committato", seme=SEME)

    pc = lambda z: f"{100 * z:+.1f}"
    for v in VARIANTI:
        x = ris[v]
        print(v, " ".join(f"{a}:{pc(y['somma'])}/{pc(y['composto'])}" for a, y in x.get("vecchi", {}).get("per_anno", {}).items()),
              " ".join(f"{a}:{pc(y['somma'])}/{pc(y['composto'])}" for a, y in x["per_anno"].items()), x["esame"],
              "compagna", {n: "".join("SN"[not y[k]] for k in ("a_sharpe_piu_0_10", "b_discesa", "c_anni_negativi",
                                                             "d_meglio_base_piu_btc", "e_contro_il_caso")) for n, y in x["compagna"].items()})
    print("caso", caso["battute_dalla_A_somma"], caso["battute_dalla_A_composto"], f"tempo {time.time() - t_in:.0f}s")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception:
        prove.registra(ID, "errore", {"variante": "tutte"}, SCALA, 0, {}, "errore",
                       note=traceback.format_exc()[-300:].replace("\n", " | "), seme=SEME)
        raise
