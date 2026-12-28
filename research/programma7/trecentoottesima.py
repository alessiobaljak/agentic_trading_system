"""Prova 308 (TRECENTOOTTESIMA.md con «Chiuso prima del calcolo», commit d7e22aa; le quattordici scelte per intero in
verifica_trecentoottesima.md): vendita limite ferma a +25% (FN-A) o +15% (FN-B) sopra l'apertura del giorno sulle monete quotate dal
2021, giorni di vita dal 3° al 31°, protezione a 1,30 volte la vendita, uscita dopo 72 ore, tutto sulle candele a 1 minuto. Niente
dopo il 31 dicembre 2024.

Uso (la cartella sta FUORI dal repository; minuti e funding mancante si scaricano da Binance):
    python3 -m research.programma7.trecentoottesima CARTELLA
"""
from __future__ import annotations

import json
import sys
import time
import traceback
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma6 import asticella as ast, seconda as sc, terza as te
from research.programma7 import prima as pr, trecentoseiesima as p306
from research.src import prove, vault
from research.src.dati import funding_da_zip

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_trecentoottesima"
ID = "trecentoottesima"
SEME, ESTRAZIONI = 308, 200
VARIANTI = {"FN-A": 0.25, "FN-B": 0.15}
CANCELLO = {"FN-A": (200, 15), "FN-B": (400, 40)}
QUOTA, POSTI, PROT, TENUTA, SUPERA = 0.05, 10, 1.30, 4320, 1.0002
SPESA_IN, SPESA_OUT, SCARTO, SCARTO_PROT = 0.0002, 0.0005, 0.0002, 0.0004
LUNEDI = np.arange(18631, 18631 + 208 * 7, 7)          # 4 gennaio 2021 ... 23 dicembre 2024
ULTIMO_ORDINE = sc.giorno(2024, 12, 26)
ANNI = (2021, 2022, 2023, 2024)
NUOVI_NOMI = ("DODOXUSDT", "LUNA2USDT", "RENDERUSDT")
SCALA = "ordine limite di 24 ore eseguito sulle candele a 1 minuto, uscita dopo 72 ore, conto settimanale"


def iso(g: int) -> str:
    return str(np.datetime64(int(g), "D"))


class Moneta:
    """I minuti dei giorni di vita dal 3° al 34° di una moneta (solo minuti con scambi) e i suoi regolamenti di funding."""

    def __init__(self, nome: str, g0: int, cart: Path, pan: dict, j: int):
        self.nome, self.g0, self.base = nome, g0, sc.simbolo_base(nome)[0]
        self.giorni = [g for g in range(g0 + 2, g0 + 34) if g <= vault.GIORNO_FINE]
        self.m0 = self.giorni[0] * 1440
        n = len(self.giorni) * 1440
        self.O, self.H, C = np.full(n, np.nan), np.full(n, np.nan), np.full(n, np.nan)
        self.presenti = set()
        for g in self.giorni:
            f = cart / f"{nome}-1m-{iso(g)}.zip"
            if not f.exists():
                continue
            d = _minuti(f)
            i = d[0] - self.m0
            v = d[4] > 0
            self.O[i[v]], self.H[i[v]], C[i[v]] = d[1][v], d[2][v], d[3][v]
            self.presenti.add(g)
        ultima = pd.Series(C).ffill().shift(1).to_numpy()
        self.P = np.where(np.isfinite(self.O), self.O, ultima)      # prezzo a mercato al minuto
        self.aperture = {g: float(pan["open"][g - pan["t0"], j]) for g in self.giorni
                         if 0 <= g - pan["t0"] < len(pan["open"]) and np.isfinite(pan["open"][g - pan["t0"], j])}
        a, nuovi, _, _ = sc._regolamenti(self.base)
        self.imposta_funding(pd.concat([a, nuovi], ignore_index=True) if len(nuovi) else a)

    def imposta_funding(self, f: pd.DataFrame) -> None:
        f = f[f.ts < (vault.GIORNO_FINE + 1) * 86_400_000].drop_duplicates("ts").sort_values("ts")
        self.fm, self.fr = (f.ts.to_numpy(np.int64) // 60_000), f.tasso.to_numpy(float)

    def prezzo(self, m: int) -> float:
        return float(self.P[m - self.m0])

    def funding_manca(self, te_: int, x: int) -> bool:
        dentro = self.fm[(self.fm >= te_ - 490) & (self.fm <= x + 490)]
        if not len(dentro):
            return True
        punti = np.concatenate([[te_], dentro[(dentro > te_) & (dentro <= x)], [x]])
        return bool(np.diff(punti).max() > 490)

    def operazione(self, t: int, E: float) -> dict:
        """Vendita a E al minuto t (assoluto): protezione, uscita, funding, netto in frazione del valore di vendita."""
        P = PROT * E
        i = t - self.m0
        prot, x, grezzo = False, t + TENUTA, None
        if self.H[i] >= P:
            prot, x, grezzo = True, t, P
        else:
            su = np.flatnonzero(self.H[i + 1:i + TENUTA] >= P)
            if len(su):
                k = i + 1 + int(su[0])
                prot, x, grezzo = True, self.m0 + k, max(P, float(self.O[k]))
        if grezzo is None:
            assert x - self.m0 < len(self.P), (self.nome, t)
            grezzo = self.prezzo(x)
            prot = bool(grezzo >= P)
        assert np.isfinite(grezzo) and x < (vault.GIORNO_FINE + 1) * 1440
        pagato = grezzo * (1 + (SCARTO_PROT if prot else SCARTO))
        a, b = np.searchsorted(self.fm, t, "right"), np.searchsorted(self.fm, x, "right")
        fm = self.fm[a:b]
        quote = self.fr[a:b] * self.P[fm - self.m0] / E if len(fm) else np.zeros(0)
        fund = float(quote.sum())
        return {"moneta": self.nome, "te": t, "E": E, "x": x, "prot": prot, "lordo": 1 - grezzo / E, "funding": fund,
                "netto": 1 - pagato / E - SPESA_IN - SPESA_OUT * pagato / E + fund, "manca": self.funding_manca(t, x),
                "fm": fm, "fq": np.cumsum(quote), "M": self}


def _minuti(f: Path):
    import io
    import zipfile
    with zipfile.ZipFile(f) as z:
        raw = z.read(z.namelist()[0])
    d = pd.read_csv(io.BytesIO(raw), header=None, usecols=[0, 1, 2, 4, 7], low_memory=False)
    if isinstance(d.iloc[0, 0], str):
        d = d.iloc[1:].astype(float)
    ms = d[0].to_numpy(np.int64)
    ms = np.where(ms > 10**14, ms // 1000, ms)
    return (ms // 60_000, d[1].to_numpy(float), d[2].to_numpy(float), d[4].to_numpy(float), d[7].to_numpy(float))


# ------------------------------------------------------------------------------------------------------------------- funding mancante

def cerca_funding(M: dict, cart: Path) -> dict:
    """Per le monete con giorni senza regolamenti: l'archivio mensile di Binance e poi l'interfaccia pubblica, fino al 2024."""
    esito = {}
    cart.mkdir(exist_ok=True)
    for s, m in M.items():
        da, a = m.m0, m.m0 + len(m.P) - 1
        if not m.funding_manca(da, a):
            continue
        righe, fonti = [], []
        for mese in sorted({iso(g)[:7] for g in m.giorni}):
            f = cart / f"{m.base}-fundingRate-{mese}.zip"
            if not f.exists():
                try:
                    u = f"https://data.binance.vision/data/futures/um/monthly/fundingRate/{m.base}/{m.base}-fundingRate-{mese}.zip"
                    with urllib.request.urlopen(u, timeout=60) as r:
                        f.write_bytes(r.read())
                except Exception:                                    # noqa: BLE001
                    continue
            righe += [(int(x[0]), float(x[2])) for x in funding_da_zip(f)]
            fonti.append("archivio")
        try:
            u = (f"https://www.binance.com/fapi/v1/fundingRate?symbol={m.base}&startTime={da * 60_000 - 86_400_000}"
                 f"&endTime={min((a + 1440) * 60_000, (vault.GIORNO_FINE + 1) * 86_400_000 - 1)}&limit=1000")
            with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=60) as r:
                j = json.loads(r.read())
            (cart / f"{s}-api.json").write_text(json.dumps(j))
            righe += [(int(x["fundingTime"]), float(x["fundingRate"])) for x in j]
            fonti.append(f"interfaccia {len(j)}")
        except Exception as e:                                       # noqa: BLE001
            fonti.append(f"interfaccia non riuscita ({type(e).__name__})")
        prima = len(m.fm)
        vecchi = pd.DataFrame({"ts": m.fm * 60_000, "tasso": m.fr})
        nuovi = pd.DataFrame(righe, columns=["ts", "tasso"])
        nuovi = nuovi[~np.isin(nuovi.ts.to_numpy(np.int64) // 60_000, m.fm)]
        m.imposta_funding(pd.concat([vecchi, nuovi], ignore_index=True).astype({"ts": np.int64, "tasso": float}))
        esito[s] = {"regolamenti_aggiunti": len(m.fm) - prima, "fonti": sorted(set(fonti))}
    return esito


# ------------------------------------------------------------------------------------------------------------------- ordini e conto

def eseguiti(M: dict, X: float) -> list:
    out = []
    for s, m in M.items():
        for g, o in m.aperture.items():
            if not (2 <= g - m.g0 <= 30 and LUNEDI[0] <= g <= ULTIMO_ORDINE):
                continue
            L = o * (1 + X)
            i = g * 1440 - m.m0
            su = np.flatnonzero(m.H[i + 1:i + 1440] >= L * SUPERA)
            if len(su):
                out.append((g * 1440 + 1 + int(su[0]), s, g, L))
    return sorted(out, key=lambda x: (x[0], x[1]))


def scegli(M: dict, es: list, senza: tuple = ()) -> tuple:
    """Una posizione per moneta, al massimo 10 insieme (il posto resta occupato fino al minuto d'uscita compreso)."""
    libera, aperte, prese, saltati = {}, [], [], 0
    for t, s, g, L in es:
        if s in senza or g * 1440 <= libera.get(s, 0):
            continue
        aperte = [x for x in aperte if x >= t]
        if len(aperte) >= POSTI:
            saltati += 1
            continue
        o = M[s].operazione(t, L)
        o["giorno"] = g
        prese.append(o)
        aperte.append(o["x"])
        libera[s] = o["x"]
    return prese, saltati


def valore(o: dict, t: int) -> float:
    """Guadagno di un'operazione (in frazione del suo valore di vendita) visto al minuto t."""
    if t >= o["x"]:
        return o["netto"]
    k = np.searchsorted(o["fm"], t, "right")
    return 1 - o["M"].prezzo(t) / o["E"] - SPESA_IN + (float(o["fq"][k - 1]) if k else 0.0)


def conto(prese: list) -> dict:
    """Conto composto: 5% del valore al minuto dell'esecuzione; valore ora per ora e ogni lunedì alle 00:00."""
    ore = np.arange(LUNEDI[0] * 24, (LUNEDI[-1] + 7) * 24 + 1)
    E = np.ones(len(ore))
    fatte, aperte, chiuso = [], [], 1.0                     # chiuso = 1 + operazioni già uscite
    noz = []
    for o in prese:
        t = o["te"]
        for p in [p for p in aperte if p[0]["x"] < t]:
            chiuso += p[1] * p[0]["netto"]
            aperte.remove(p)
        v = chiuso + sum(n * valore(q, t) for q, n in aperte)
        n = QUOTA * v
        noz.append(n)
        aperte.append((o, n))
        fatte.append((o, n))
    for o, n in fatte:
        a = int(np.searchsorted(ore * 60, o["te"], "left"))
        b = int(np.searchsorted(ore * 60, o["x"], "left"))
        for k in range(a, b):
            E[k] += n * valore(o, int(ore[k]) * 60)
        E[b:] += n * o["netto"]
    assert np.isfinite(E).all() and (E > 0).all()
    lun = E[::168]
    w = pd.Series(lun[1:] / lun[:-1] - 1, index=LUNEDI)
    vault.controlla_serie(w, "settimane")
    dd = lambda z: float((z / np.maximum.accumulate(z) - 1).min())  # noqa: E731
    return {"w": w, "composto": float(E[-1] - 1), "discesa_oraria": dd(E), "discesa_settimanale": dd(lun), "conto_minimo": float(E.min()),
            "per_anno_composto": ast.per_anno_composto(w), "nozionali": noz}


def misure(prese: list) -> dict:
    if not prese:
        return {"operazioni": 0}
    n = np.array([o["netto"] for o in prese])
    anni = np.array([int(iso(o["giorno"])[:4]) for o in prese])
    ordinati = np.sort(n)
    peggio = prese[int(np.argmin(n))]
    return {"operazioni": len(n), "lordo_medio": float(np.mean([o["lordo"] for o in prese])), "netto_medio": float(n.mean()),
            "mediana": float(np.median(n)), "vinte": float((n > 0).mean()), "protezioni": int(sum(o["prot"] for o in prese)),
            "funding_medio": float(np.mean([o["funding"] for o in prese])),
            "peggiore": {"netto": float(n.min()), "moneta": peggio["moneta"], "giorno": iso(peggio["giorno"])},
            "senza_10_migliori": float(ordinati[:-10].mean()), "senza_10_peggiori": float(ordinati[10:].mean()),
            "per_anno": {int(a): {"operazioni": int((anni == a).sum()), "netto_medio": float(n[anni == a].mean()),
                                  "protezioni": int(sum(o["prot"] for o, y in zip(prese, anni) if y == a))} for a in ANNI}}


# ------------------------------------------------------------------------------------------------------------------- ore a caso

def tabella_ore(m: Moneta) -> tuple:
    """Il netto di una vendita all'apertura di ogni ora (giorni di vita dal 3° al 31°) della moneta."""
    netti = []
    for g in m.giorni:
        if not (2 <= g - m.g0 <= 30 and LUNEDI[0] <= g <= ULTIMO_ORDINE and g in m.presenti):
            continue
        for h in range(24):
            i = g * 1440 - m.m0 + 60 * h
            v = np.flatnonzero(np.isfinite(m.O[i:i + 60]))
            if len(v):
                k = i + int(v[0])
                netti.append(m.operazione(m.m0 + k, float(m.O[k]))["netto"])
    return np.array(netti)


def a_caso(prese: list, tabelle: dict) -> dict:
    rng = np.random.default_rng(SEME)
    somme = np.zeros(ESTRAZIONI)
    for o in prese:
        t = tabelle[o["moneta"]]
        somme += t[rng.integers(0, len(t), ESTRAZIONI)]
    medie = somme / len(prese)
    vera = float(np.mean([o["netto"] for o in prese]))
    q95 = float(np.percentile(medie, 95))
    return {"media_vera": vera, "media_a_caso": float(medie.mean()), "q95_a_caso": q95,
            "percentile_del_vero": float(100 * (medie < vera).mean()), "passa": bool(vera > q95)}


# ------------------------------------------------------------------------------------------------------------------- principale

def main() -> int:
    t_inizio = time.time()
    cart = Path(sys.argv[1]).resolve()
    assert QUI.parents[1] not in cart.parents
    (cart / "minuti").mkdir(parents=True, exist_ok=True)
    RIS.mkdir(exist_ok=True)
    pan = vault.pannello_sviluppo()
    t0, C, O, H = pan["t0"], pan["close"], pan["open"], pan["high"]
    nate = {}
    for j, s in enumerate(pan["simboli"]):
        ok = np.flatnonzero(np.isfinite(C[:, j]))
        if not len(ok) or s in pan["rilanci"]:
            continue
        g0 = int(ok[0]) + t0
        if sc.giorno(2021, 1, 1) <= g0 <= vault.GIORNO_FINE:
            nate[s] = (j, g0)
    # monete con almeno un giorno che tocca il +15% (contiene tutte quelle del +25%)
    scelte = [s for s, (j, g0) in nate.items()
              if any(H[g0 - t0 + k, j] >= O[g0 - t0 + k, j] * 1.15 * SUPERA for k in range(2, 31) if g0 - t0 + k < len(O))]
    elenco = [(s, iso(g), cart / "minuti") for s in scelte for g in range(nate[s][1] + 2, nate[s][1] + 34) if g <= vault.GIORNO_FINE]
    with ThreadPoolExecutor(32) as ex:
        r = list(ex.map(p306._scarica_uno, elenco))
    dati = {"monete_nate": len(nate), "monete_con_minuti": len(scelte), "file": len(elenco), "scaricati": r.count(1),
            "falliti": r.count(-1), "assenti": len(list((cart / "minuti").glob("*.404"))),
            "MB": round(sum(f.stat().st_size for f in (cart / "minuti").glob("*.zip")) / 1e6)}
    assert dati["falliti"] == 0, dati
    print("dati", dati, file=sys.stderr, flush=True)
    M = {s: Moneta(s, nate[s][1], cart / "minuti", pan, nate[s][0]) for s in scelte}
    dati["funding_cercato"] = cerca_funding(M, cart / "funding")
    print("minuti letti", f"{time.time() - t_inizio:.0f}s", file=sys.stderr, flush=True)

    # F5 e monete piccole (descrittivo)
    base = pd.read_csv(QUI / "risultati_duecentocinquantasettesima/base_F5.csv.gz")
    f5 = ((1 + base.set_index("giorno").rendimento).groupby(ast._lunedi(base.giorno)).prod() - 1).reindex(LUNEDI)
    ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)
    U = pr.universo_del_giorno(LUNEDI, ps["lunedi"], ps["U"])
    U[:, [pan["simboli"].index(s) for s in ("BTCUSDT", "ETHUSDT")]] = False
    with np.errstate(all="ignore"):
        rw = C[LUNEDI + 6 - t0] / C[LUNEDI - 1 - t0] - 1
    piccole = pd.Series(np.nanmean(np.where(U, rw, np.nan), axis=1), index=LUNEDI)
    su = piccole > 0.05

    ris, serie, serie_senza = {}, {}, {}
    for v, X in VARIANTI.items():
        es = eseguiti(M, X)
        prese, saltati = scegli(M, es)
        anni = [int(iso(o["giorno"])[:4]) for o in prese]
        cop = float(np.mean([g in M[s].presenti for _, s, g, _ in es]))
        minimo, per_anno = CANCELLO[v]
        x = {"eseguiti": len(es), "saltati_a_conto_pieno": saltati, "cancello": {
            "operazioni": len(prese), "per_anno": {a: anni.count(a) for a in ANNI}, "copertura_minuti": cop,
            "passa": bool(len(prese) >= minimo and all(anni.count(a) >= per_anno for a in ANNI) and cop >= 0.95)}}
        x.update(misure(prese))
        c = conto(prese)
        serie[f"308 {v}"] = c["w"]
        x["conto"] = {k: c[k] for k in ("composto", "discesa_oraria", "discesa_settimanale", "conto_minimo", "per_anno_composto")}
        x["conto"]["nozionale_a_1000_USDT"] = {"primo": 1000 * c["nozionali"][0], "medio": float(1000 * np.mean(c["nozionali"])),
                                              "massimo": float(1000 * max(c["nozionali"]))}
        tabelle = {s: tabella_ore(M[s]) for s in {o["moneta"] for o in prese}}
        x["ore_a_caso"] = a_caso(prese, tabelle)
        # senza i casi di funding che resta mancante (conto rifatto togliendoli)
        senza = [o for o in prese if not o["manca"]]
        x["funding_mancante"] = [(o["moneta"], iso(o["giorno"])) for o in prese if o["manca"]]
        cs = conto(senza)
        serie_senza[f"308 {v}"] = cs["w"]
        x["senza_funding_mancante"] = misure(senza) | {"composto": cs["composto"], "discesa_oraria": cs["discesa_oraria"],
                                                       "ore_a_caso": a_caso(senza, tabelle)}
        pn, _ = scegli(M, es, NUOVI_NOMI)
        cn = conto(pn)
        x["senza_nomi_nuovi"] = misure(pn) | {"composto": cn["composto"], "discesa_oraria": cn["discesa_oraria"]}
        x["F5"] = {"correlazione_settimanale": float(np.corrcoef(c["w"], f5)[0, 1])}
        x["monete_piccole_sopra_5"] = {"settimane": int(su.sum()), "variante_media": float(c["w"][su].mean()),
                                       "variante_somma": float(c["w"][su].sum()), "F5_media": float(f5[su].mean()),
                                       "altre_settimane_variante_media": float(c["w"][~su].mean()),
                                       "correlazione_con_piccole": float(np.corrcoef(c["w"], piccole)[0, 1])}
        ris[v] = x
        c["w"].rename("netto").to_csv(RIS / f"settimane_{v}.csv.gz", index_label="lunedi")
        pd.DataFrame([{k: o[k] for k in ("moneta", "E", "prot", "lordo", "funding", "netto", "manca")} |
                      {"giorno": iso(o["giorno"]), "minuto_entrata": o["te"] - o["giorno"] * 1440,
                       "ore_tenute": round((o["x"] - o["te"]) / 60, 2)} for o in prese]).to_csv(RIS / f"elenco_operazioni_{v}.csv.gz", index=False)
        print(v, f"{time.time() - t_inizio:.0f}s", file=sys.stderr, flush=True)

    esami = {"tutte": ast.esame(serie, list(serie))}
    esami["senza_funding_mancante"] = (ast.esame(serie_senza, list(serie_senza))
                                       if any(ris[v]["funding_mancante"] for v in VARIANTI) else esami["tutte"])
    for v in VARIANTI:
        x = ris[v]
        for nome, chiave in (("tutte", "esame"), ("senza_funding_mancante", "esame_senza_funding")):
            cand = esami[nome]["candidate"][f"308 {v}"]
            e = cand["in_vigore"]
            x[chiave] = {y: e[y] for y in ("esito", "probabilita", "t", "settimane_efficaci", "settimane_usate", "per_anno", "ogni_anno_positivo")}
            x[chiave] |= {"famiglia": cand["gruppo"], "misure": cand["misure"], "non_ufficiali": cand["non_ufficiali"]}
        passa = (x["esame"]["esito"] == "PROMETTENTE" and x["esame_senza_funding"]["esito"] == "PROMETTENTE"
                 and x["ore_a_caso"]["passa"] and x["senza_funding_mancante"]["ore_a_caso"]["passa"])
        x["esito"] = "inconcludente" if not x["cancello"]["passa"] else ("PROMETTENTE" if passa else "non passa")

    dj = lambda o: o.item() if hasattr(o, "item") else str(o)  # noqa: E731
    puro = lambda o: json.loads(json.dumps(o, default=dj))  # noqa: E731
    (RIS / "esame.json").write_text(json.dumps({n: {k: e[k] for k in ("in_vigore", "candidate")} for n, e in esami.items()},
                                               indent=1, default=str))
    (RIS / "risultati.json").write_text(json.dumps(puro({"regole": "d7e22aa", "seme": SEME, "dati": dati, "varianti": ris}), indent=1))

    for v, X in VARIANTI.items():
        x = ris[v]
        par = {"variante": v, "sopra_apertura": X, "protezione": PROT, "ore": 72, "quota": QUOTA, "posti": POSTI,
               "periodo": "2021-01-04..2024-12-29"}
        nota = "regole chiuse al commit d7e22aa; codice non ancora committato"
        prove.registra(ID, v, par, SCALA, x["operazioni"], puro({
            "netto_medio": x["netto_medio"], "mediana": x["mediana"], "composto": x["conto"]["composto"],
            "discesa_oraria": x["conto"]["discesa_oraria"], "t": x["esame"]["t"], "probabilita": x["esame"]["probabilita"],
            "caso_percentile": x["ore_a_caso"]["percentile_del_vero"], "caso_media": x["ore_a_caso"]["media_a_caso"]}),
            x["esito"], note=nota, seme=SEME)
        for nome in ("senza_funding_mancante", "senza_nomi_nuovi"):
            s = x[nome]
            prove.registra(ID, f"descrittiva_{nome}_{v}", par | {"tolte": nome}, SCALA, s["operazioni"],
                           puro({y: s[y] for y in ("netto_medio", "composto", "discesa_oraria")}), "descrittiva, senza verdetto",
                           note="non è una variante", seme=SEME)

    pc = lambda z: f"{100 * z:+.2f}%"  # noqa: E731
    for v in VARIANTI:
        x = ris[v]
        k, e = x["ore_a_caso"], x["esame"]
        print(f"{v}: n {x['operazioni']} lordo {pc(x['lordo_medio'])} netto {pc(x['netto_medio'])} med {pc(x['mediana'])} vinte {pc(x['vinte'])} "
              f"prot {x['protezioni']} comp {pc(x['conto']['composto'])} disc {pc(x['conto']['discesa_oraria'])}")
        print(f"   caso media {pc(k['media_a_caso'])} perc {k['percentile_del_vero']:.1f} | t {e['t']:.2f} p {e['probabilita']:.3f} "
              f"anni {[round(a, 3) for a in e['per_anno'].values()]} | corr F5 {x['F5']['correlazione_settimanale']:.2f} | {x['esito']}")
    print(f"tempo {time.time() - t_inizio:.0f}s", json.dumps(dati)[:600])
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception:
        prove.registra(ID, "errore", {"variante": "tutte"}, SCALA, 0, {}, "errore",
                       note=traceback.format_exc()[-300:].replace("\n", " | "), seme=SEME)
        raise
