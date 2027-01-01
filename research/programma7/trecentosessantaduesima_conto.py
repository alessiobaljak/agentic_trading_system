"""Prova 362: il conto, l'esame e i controlli scritti prima (dati e segnale in `trecentosessantaduesima.py`)."""
from __future__ import annotations

import json
from datetime import date, timedelta

import numpy as np
import pandas as pd

from research.programma6 import asticella
from research.programma7 import trecentosessantaduesima as m
from research.src import lettori as le
from research.src import vault
from research.src.prove import registra

SEME, ESTRAZIONI, CAPITALE = 362, 200, 1000.0
VERSIONI = {"A": (7, 60), "B": (7, 60), "C": (28, 90)}
FINE = (date(2024, 12, 30) - m.EPOCA).days              # il lunedì dell'ultima uscita
G = lambda g: m.EPOCA + timedelta(int(g))


class Mercato:
    def __init__(self):
        self.pan = pan = le.giornaliere()
        self.t0, (self.T, self.N) = int(pan["t0"]), pan["close"].shape
        assert self.t0 + self.T - 1 <= vault.GIORNO_FINE
        self.nomi = pan["simboli"]
        self.vivo = np.isfinite(pan["close"]) & (np.nan_to_num(pan["quote_volume"]) > 0)
        self.ultimo = np.array([np.flatnonzero(self.vivo[:, j])[-1] if self.vivo[:, j].any() else -1 for j in range(self.N)])
        self.vcb = m.coinbase(pan, "mediana")[0]
        self.btc = self.nomi.index("BTCUSDT")
        filtri = json.loads((vault.RADICE / "research" / "src" / "minimi_binance.json").read_text())["filtri"]
        f = [filtri.get(n.partition("_prima_del_")[0], {}) for n in self.nomi]
        self.passo = np.array([x.get("passo", 0.0) for x in f], float)
        self.minimo = np.array([x.get("valore_minimo", 5.0) for x in f], float)
        for n, v in (("BTCUSDT", 50), ("ETHUSDT", 20), ("BCHUSDT", 20), ("LTCUSDT", 20), ("ETCUSDT", 20), ("LINKUSDT", 20)):
            self.minimo[self.nomi.index(n)] = v
        self.scarto = np.where(np.isin(self.nomi, ["BTCUSDT", "ETHUSDT", "SOLUSDT"]), 0.0001, 0.0002)
        self.segn = {k: list(m.segnali(pan, self.vcb, b, lu)) for k, (b, lu) in (("AB", (7, 60)), ("C", (28, 90)))}
        self._funding_e_ore()

    def _funding_e_ore(self):
        """F: USDT di funding per unità tenuta il giorno d; X1: apertura dell'ora 01 di ogni lunedì."""
        serve = sorted({self.btc} | {int(j) for s in self.segn.values() for *_, b, _x in s for j in b})
        self.F, self.X1 = np.zeros((self.T, self.N)), np.full((self.T, self.N), np.nan)
        self.senza_funding, self.senza_prezzo = [], 0
        lun = np.arange(m.LUNEDI[0], FINE + 1, 7)
        for j in serve:
            n = self.nomi[j]
            ore = le.ore(n)
            self.X1[lun - self.t0, j] = ore["open"].reindex(lun * 24 + 1).to_numpy()
            try:
                f = le.funding(n)
            except le.DatoMancante:
                self.senza_funding.append(n)
                continue
            minuto = ((f["ts"].to_numpy() + 30_000) // 60_000).astype(np.int64)
            prezzo = ore["open"].reindex(minuto // 60).to_numpy()
            buco = ~np.isfinite(prezzo)
            if buco.any():
                prima = np.searchsorted(ore.index.to_numpy(), minuto[buco] // 60) - 1
                prezzo[buco] = ore["close"].to_numpy()[np.maximum(prima, 0)]
                self.senza_prezzo += int(buco.sum())
            d = (minuto - 1) // 1440 - self.t0
            ok = (d >= 0) & (d < self.T)
            np.add.at(self.F[:, j], d[ok], (f["tasso"].to_numpy() * prezzo)[ok])
        self.F[~self.vivo] = 0.0


def scelte(mk: Mercato, ver: str, senza=None, rng=None) -> dict:
    """{riga del lunedì: (comprate, vendute)}. ``rng``: monete a caso fra le ammesse, stesso numero per lato."""
    out = {}
    for g, _uni, buone, s in mk.segn["C" if ver == "C" else "AB"]:
        if senza is not None:
            s, buone = s[buone != senza], buone[buone != senza]
        n = len(buone)
        k = n // 5 if n >= 25 else 0
        if rng is None:
            ordine = sorted(range(n), key=lambda h: (-round(float(s[h]), 12), mk.nomi[buone[h]]))
        else:
            ordine = rng.permutation(n)
        su = [int(buone[h]) for h in ordine[:k]]
        giu = [int(buone[h]) for h in ordine[n - k:]] if k and ver != "B" else []
        out[g - mk.t0] = (su, giu)
    return out


def simula(mk: Mercato, ver: str, sc: dict, ritardo=False, scarto=None, dettagli=True) -> dict:
    N, btc, pan = mk.N, mk.btc, mk.pan
    o, hi, lo, cl = (pan[k] for k in ("open", "high", "low", "close"))
    costo = 0.0005 + (mk.scarto if scarto is None else np.full(N, scarto))
    q, mark = np.zeros(N), np.zeros(N)
    L = 0.0                                  # B: la gamba comprata di Bitcoin, dentro la posizione netta
    E = CAPITALE
    esce = set()                             # uscite rimaste in attesa
    ops, aperte, righe = [], {}, []
    salti = {k: 0 for k in ("aperture_sotto_minimo", "ritocchi_sotto_minimo", "coin_ferme", "ora_mancante", "funding_stimato")}
    turno = 0.0
    i0, ifine = (date(2021, 1, 1) - m.EPOCA).days - mk.t0, (date(2024, 12, 31) - m.EPOCA).days - mk.t0

    def passo(j, x):
        return np.sign(x) * np.floor(abs(x) / mk.passo[j] + 1e-9) * mk.passo[j] if mk.passo[j] > 0 else x

    for i in range(i0, ifine + 1):
        vivo = mk.vivo[i]
        prima = np.where(mark > 0, mark, np.nan_to_num(o[i]))
        c = np.where(vivo, cl[i], prima)
        X = np.where(vivo, o[i], prima)
        lunedi = i in sc or i == FINE - mk.t0
        if ritardo and lunedi:
            X = np.where(vivo & np.isfinite(mk.X1[i]), mk.X1[i], X)
        vecchia = q.copy()
        gambe_prima = vecchia.copy()
        if ver == "B":
            gambe_prima[btc] = L
        spese = np.zeros(N)
        # monete sparite: fuori all'ultima chiusura
        sparite = [j for j in np.flatnonzero(q) if i > mk.ultimo[j]]
        for j in sparite:
            turno += abs(q[j]) * prima[j]
            spese[j] += abs(q[j]) * prima[j] * costo[j]
            q[j] = 0.0
            esce.discard(j)
        vecchia_valida = vecchia.copy()
        vecchia_valida[sparite] = 0.0
        E_dim = E + float(np.dot(vecchia_valida, X - prima))

        def chiudi_(j):
            nonlocal turno
            turno += abs(q[j]) * X[j]
            spese[j] += abs(q[j]) * X[j] * costo[j]
            q[j] = 0.0

        def porta(j, voluto):
            nonlocal turno
            p = X[j]
            if q[j] != 0 and np.sign(voluto) != np.sign(q[j]):
                chiudi_(j)
            d = voluto - q[j]
            if abs(d) < 1e-9:
                return
            if abs(d) * p < mk.minimo[j]:
                salti["aperture_sotto_minimo" if q[j] == 0 else "ritocchi_sotto_minimo"] += 1
                return
            turno += abs(d) * p
            spese[j] += abs(d) * p * costo[j]
            q[j] = voluto

        for j in [j for j in esce if vivo[j]]:
            chiudi_(j)
            esce.discard(j)
        if lunedi:
            su, giu = sc.get(i, ([], []))
            esce = set()
            voluti = {j: 0.5 * E_dim / len(su) for j in su}
            voluti.update({j: -0.5 * E_dim / len(giu) for j in giu})
            if ritardo:
                manca = {j for j in set(voluti) | set(np.flatnonzero(q)) if vivo[j] and not np.isfinite(mk.X1[i, j])}
                salti["ora_mancante"] += len(manca)
            else:
                manca = set()
            for j in np.flatnonzero(q):
                if j not in voluti and not (ver == "B" and j == btc):
                    if vivo[j] and j not in manca:
                        chiudi_(j)
                    else:
                        esce.add(int(j))
            L = 0.0
            for j, val in voluti.items():
                if ver == "B" and j == btc:
                    L = float(passo(j, val / X[j]))
                elif vivo[j] and j not in manca:
                    porta(j, float(passo(j, val / X[j])))
                else:
                    salti["coin_ferme"] += 1
            if ver == "B":
                H = sum(q[j] * X[j] for j in su if j != btc) + L * X[btc]
                netto_btc = L - float(passo(btc, H / X[btc]))
                if H == 0:
                    if q[btc] != 0:
                        chiudi_(btc)
                else:
                    porta(btc, netto_btc)
        # conto del giorno
        p_vecchio = vecchia_valida * (X - prima)
        p_nuovo = q * (c - X)
        fund = q * mk.F[i]
        for j in np.flatnonzero((q != 0) & pan["funding_stimato"][i] & vivo):
            fund[j] = 0.0005 * 3 * abs(q[j]) * o[i, j]
            salti["funding_stimato"] += 1
        pnl = float(p_vecchio.sum() + p_nuovo.sum())
        E_fine = E + pnl - float(spese.sum()) - float(fund.sum())
        val = q * c
        peggio = E_fine + float(np.sum(q * (np.where(q > 0, np.where(vivo, lo[i], c), np.where(vivo, hi[i], c)) - c)))
        # gambe (per lati e operazioni)
        gambe = q.copy()
        if ver == "B":
            gambe[btc] = L
            # la copertura è la differenza fra posizione netta e gamba comprata
            h_v, h_n = vecchia_valida[btc] - gambe_prima[btc], q[btc] - L
            copertura = h_v * (X[btc] - prima[btc]) + h_n * (c[btc] - X[btc]) - h_n * mk.F[i, btc] - spese[btc]
            v_gamba = gambe_prima * (X - prima)
            n_gamba = gambe * (c - X) - gambe * mk.F[i]
            n_gamba -= np.where(np.arange(N) == btc, 0.0, fund - q * mk.F[i])
            sp_gamba = spese.copy()
            sp_gamba[btc] = 0.0
            lungo, corto = float((v_gamba + n_gamba - sp_gamba).sum()), float(copertura)
        else:
            v_gamba, n_gamba, sp_gamba = p_vecchio, p_nuovo - fund, spese
            lungo = float(v_gamba[gambe_prima > 0].sum() + n_gamba[gambe > 0].sum()
                          - sp_gamba[(gambe > 0) | ((gambe == 0) & (gambe_prima > 0))].sum())
            corto = float(E_fine - E - lungo)
        if dettagli:
            _operazioni(mk, i, ver, gambe_prima, gambe, X, prima, v_gamba, n_gamba, sp_gamba,
                        corto if ver == "B" else 0.0, costo, set(sparite), ops, aperte)
        lg, sh = val[val > 0].sum(), -val[val < 0].sum()
        righe.append((i + mk.t0, E_fine / E - 1, pnl / E, spese.sum() / E, fund.sum() / E, lungo / E, corto / E, E_fine,
                      peggio, int((gambe > 0).sum()), int((q < 0).sum()), np.abs(val).max() / E_fine, lg / E_fine, sh / E_fine,
                      spese.sum(), fund.sum()))
        E = E_fine
        mark = c
        if E <= 0:
            raise RuntimeError(f"conto a zero il {G(i + mk.t0)}")
    d = pd.DataFrame(righe, columns=["giorno", "netto", "lordo", "spese", "funding", "lungo", "corto", "conto", "peggio",
                                     "n_lunghe", "n_corte", "peso_max", "esp_lunga", "esp_corta", "spese_usdt", "funding_usdt"])
    return {"giorni": d, "ops": pd.DataFrame(ops), "salti": salti, "turno": turno}


def _operazioni(mk, i, ver, prima_q, q, X, prima, v, n, sp, copertura, costo, sparite, ops, aperte):
    peso = {}
    for j in np.flatnonzero((prima_q != 0) | (q != 0)):
        j = int(j)
        a, b = np.sign(prima_q[j]), np.sign(q[j])
        virtuale = ver == "B" and j == mk.btc      # la gamba di Bitcoin in B non paga spese proprie
        if a != 0:
            aperte[j]["pnl"] += v[j]
            peso[j] = abs(prima_q[j] * X[j])
        if a != 0 and b != a:
            x = aperte.pop(j)
            if not virtuale:
                x["pnl"] -= abs(prima_q[j]) * X[j] * costo[j]
            tipo = "sparita" if j in sparite else ("cambio_lato" if b != 0 else ("fine" if i + mk.t0 >= FINE else "decisione"))
            ops.append({**x, "uscita": i + mk.t0, "tipo": tipo})
            chiusa = x
        else:
            chiusa = None
        if b != 0:
            if a != b:
                aperte[j] = {"moneta": mk.nomi[j], "lato": int(b), "entrata": i + mk.t0, "valore": abs(q[j] * X[j]), "pnl": 0.0}
            resto = sp[j] - (abs(prima_q[j]) * X[j] * costo[j] if chiusa is not None and not virtuale else 0.0)
            aperte[j]["pnl"] += n[j] - resto
            peso.setdefault(j, abs(q[j] * X[j]))
    if ver == "B" and copertura != 0:              # la copertura va alle operazioni in proporzione al valore
        tot = sum(peso.values())
        for j, w in peso.items():
            (aperte[j] if j in aperte else next(x for x in reversed(ops) if x["moneta"] == mk.nomi[j]))["pnl"] += copertura * w / tot


def settimane(d: pd.DataFrame) -> pd.Series:
    lun = (d["giorno"] + 3) // 7 * 7 - 3
    s = (1 + d["netto"]).groupby(lun).prod() - 1
    return s[(s.index >= m.LUNEDI[0]) & (s.index <= m.LUNEDI[1])]


def discesa(netto, peggio=None, conto=None) -> float:
    e = np.concatenate([[1.0], np.cumprod(1 + np.asarray(netto))])
    picco = np.maximum.accumulate(e)
    if peggio is None:
        return float((e / picco - 1).min())
    return float((np.asarray(peggio) / (picco[1:] * CAPITALE) - 1).min())


def misure(mk, r) -> dict:
    d, s = r["giorni"], settimane(r["giorni"])
    top = d["netto"].nlargest(5).index
    senza = d["netto"].copy()
    senza[top] = 0.0
    out = {"composto": float((1 + d["netto"]).prod() - 1), "somma_settimane": float(s.sum()),
           "composto_settimane": float((1 + s).prod() - 1), "conto_finale": float(d["conto"].iloc[-1]),
           "discesa": discesa(d["netto"]), "discesa_prezzi_peggiori": discesa(d["netto"], d["peggio"]),
           "sharpe_52": float(s.mean() / s.std(ddof=1) * np.sqrt(52)), "sharpe_365": float(d["netto"].mean() / d["netto"].std(ddof=1) * np.sqrt(365)),
           "spese_usdt": float(d["spese_usdt"].sum()), "funding_usdt": float(d["funding_usdt"].sum()),
           "costo_medio_lato": float(d["spese_usdt"].sum() / r["turno"]), "volume_scambiato": float(r["turno"]),
           "senza_5_giorni_migliori": float((1 + senza).prod() - 1),
           "senza_settimana_migliore": float((1 + s.drop(s.idxmax())).prod() - 1),
           "prima_e_dopo_esame": float((1 + d.loc[(d["giorno"] < m.LUNEDI[0]) | (d["giorno"] >= FINE), "netto"]).prod() - 1),
           "lunghe_medie": float(d.loc[d["n_lunghe"] > 0, "n_lunghe"].mean()), "corte_medie": float(d.loc[d["n_corte"] > 0, "n_corte"].mean() if (d["n_corte"] > 0).any() else 0),
           "peso_max_moneta": float(d["peso_max"].max()), "sbilancio_medio": float((d["esp_lunga"] - d["esp_corta"]).abs().mean()),
           "sbilancio_max": float((d["esp_lunga"] - d["esp_corta"]).abs().max()), "esposizione_max": float((d["esp_lunga"] + d["esp_corta"]).max())}
    return out


def per_anno(r) -> pd.DataFrame:
    d, o = r["giorni"], r["ops"]
    anno = d["giorno"].map(lambda g: G(g).year)
    t = d.groupby(anno)[["netto", "lordo", "spese", "funding", "lungo", "corto"]].sum()
    t["composto"] = (1 + d["netto"]).groupby(anno).prod() - 1
    t["discesa"] = d.groupby(anno)["netto"].apply(discesa)
    o = o.assign(rend=o["pnl"] / o["valore"], durata=o["uscita"] - o["entrata"], anno=o["uscita"].map(lambda g: G(g).year))
    t["entrate"] = o.groupby(o["entrata"].map(lambda g: G(g).year)).size()
    t["chiuse"] = o.groupby("anno").size()
    t["durata"] = o.groupby("anno")["durata"].mean()
    t["vinte"] = o.groupby("anno")["pnl"].apply(lambda x: (x > 0).mean())
    t["vincita_media"] = o[o["pnl"] > 0].groupby("anno")["rend"].mean()
    t["perdita_media"] = o[o["pnl"] <= 0].groupby("anno")["rend"].mean()
    t["peggiore"] = o.groupby("anno")["rend"].min()
    for tipo in ("decisione", "cambio_lato", "sparita", "fine"):
        t[f"uscite_{tipo}"] = o[o["tipo"] == tipo].groupby("anno").size()
    return t.fillna({c: 0 for c in t.columns if c.startswith("uscite_")})


def sguardo_nel_futuro(mk) -> int:
    """I pesi di ogni lunedì rifatti con il pannello tagliato alla domenica: quanti lunedì diversi."""
    diversi = 0
    for k, (b, lu) in (("AB", (7, 60)), ("C", (28, 90))):
        for g, uni, buone, s in mk.segn[k]:
            i = g - mk.t0
            p = {x: (v[:i] if isinstance(v, np.ndarray) and v.ndim == 2 else v) for x, v in mk.pan.items()}
            v = m.coinbase(p, "mediana")[0]
            _, u2, b2, s2 = next(m.segnali(p, v, b, lu, lunedi=(g, g)))
            diversi += not (np.array_equal(uni, u2) and np.array_equal(buone, b2) and np.allclose(s, s2, atol=1e-10))
    return diversi


def esame(serie: dict) -> dict:
    r = asticella.esame(serie, list(serie), base=({}, []))["candidate"]
    return {k: v["in_vigore"] for k, v in r.items()}


def calcola() -> None:
    RIS = m.vault.RADICE / "research" / "programma7" / "risultati_trecentosessantaduesima"
    mk = Mercato()
    iotx = mk.nomi.index("IOTXUSDT")
    ris, serie, somm, serie_iotx = {}, {}, {}, {}
    for v in VERSIONI:
        r = simula(mk, v, scelte(mk, v))
        d, o = r["giorni"], r["ops"]
        assert abs(o["pnl"].sum() - (d["conto"].iloc[-1] - CAPITALE)) < 1e-6, (v, o["pnl"].sum(), d["conto"].iloc[-1])
        assert not d[["netto", "lordo", "funding"]].isna().any().any()
        ris[v], serie[v] = r, settimane(d)
        d.to_csv(RIS / f"giorni_dettaglio_{v}.csv", index=False)
        pd.DataFrame({"settimana": serie[v].index, "netto": serie[v].values}).to_csv(RIS / f"settimane_{v}.csv", index=False)
        o[["uscita", "entrata", "moneta", "lato", "valore", "pnl", "tipo"]].to_csv(RIS / f"operazioni_{v}.csv", index=False)
        per_anno(r).to_csv(RIS / f"per_anno_{v}.csv")
        somm[v] = misure(mk, r) | {"operazioni": len(o), "durata_media": float((o["uscita"] - o["entrata"]).mean()),
                                   "vinte": float((o["pnl"] > 0).mean()), "salti": r["salti"],
                                   "peggiori": [[x.moneta, str(G(x.entrata)), x.lato, round(x.pnl / x.valore, 3), round(x.pnl, 2)]
                                                for x in o.nsmallest(5, "pnl").itertuples()]}
    es = esame(serie)
    for v in VERSIONI:
        e = es[v]
        somm[v]["esame"] = e
        sc_ = scelte(mk, v)
        rit = misure(mk, simula(mk, v, sc_, ritardo=True))
        sev = misure(mk, simula(mk, v, sc_, scarto=0.001))
        ri = simula(mk, v, scelte(mk, v, senza=iotx))
        serie_iotx[v] = settimane(ri["giorni"])
        somm[v]["ritardo_un_ora"] = {k: rit[k] for k in ("composto", "somma_settimane", "sharpe_52", "discesa")}
        somm[v]["conto_severo"] = {k: sev[k] for k in ("composto", "somma_settimane", "sharpe_52", "discesa")}
        somm[v]["senza_iotx"] = {k: misure(mk, ri)[k] for k in ("composto", "somma_settimane", "sharpe_52", "discesa")}
        somm[v]["senza_iotx"]["per_anno_composto"] = per_anno(ri)["composto"].to_dict()
        rng = np.random.default_rng(SEME)
        caso = []
        for _ in range(ESTRAZIONI):
            d = simula(mk, v, scelte(mk, v, rng=rng), dettagli=False)["giorni"]
            s = settimane(d)
            caso.append(((1 + d["netto"]).prod() - 1, s.mean() / s.std(ddof=1) * np.sqrt(52), s.sum()))
        caso = pd.DataFrame(caso, columns=["composto", "sharpe_52", "somma"])
        caso.to_csv(RIS / f"caso_{v}.csv", index=False)
        somm[v]["caso"] = {k: {"mediana": float(caso[k].median()), "q95": float(caso[k].quantile(0.95)),
                               "sotto_la_strategia": float((caso[k] < somm[v][x]).mean())}
                           for k, x in (("composto", "composto"), ("sharpe_52", "sharpe_52"), ("somma", "somma_settimane"))}
    for v, e in esame(serie_iotx).items():
        somm[v]["senza_iotx"]["esame"] = e
    somm["controlli_comuni"] = {"lunedi_diversi_con_pannello_tagliato": sguardo_nel_futuro(mk), "senza_funding": mk.senza_funding,
                                "regolamenti_senza_ora": mk.senza_prezzo}
    (RIS / "sommario.json").write_text(json.dumps(somm, indent=1, default=float))
    for v, (b, lu) in VERSIONI.items():
        s = somm[v]
        registra("trecentosessantaduesima", v, {"breve": b, "lunga": lu, "lati": "comprate e copertura BTC" if v == "B" else "comprate e vendute", "quinto": 5, "minimo_monete": 25},
                 "settimana", s["operazioni"], {k: s[k] for k in ("composto", "somma_settimane", "discesa", "sharpe_52", "spese_usdt", "funding_usdt")} | {"esame": s["esame"]},
                 str(s["esame"].get("esito", s["esame"].get("promettente"))), "2021-2024; sviluppo", seme=SEME)
    print(json.dumps(es, default=float)[:900])
    for v in VERSIONI:
        s = somm[v]
        print(v, {k: round(s[k], 4) for k in ("composto", "somma_settimane", "discesa", "sharpe_52", "spese_usdt", "funding_usdt")}, s["operazioni"])
    print(somm["controlli_comuni"])
