"""Prova 369 (`TRECENTOSESSANTANOVESIMA.md`): vendere le monete con il funding instabile. Versioni A, B, C; seme 369.

Uso: python3 -m research.programma7.trecentosessantanovesima [calcolo|caso]
Per il periodo chiuso, solo a prova aperta: lettori.apri(numero) prima, e `prepara` e `simula` con le date nuove."""
import json
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

from research.src import lettori as le, vault

QUI = Path(__file__).resolve().parent
OUT = QUI / "risultati_trecentosessantanovesima"
DAL, AL, SEME = "2021-01-01", "2024-12-31", 369
COMMISSIONE = 0.0005
PASSO_BTC = 0.001
giorno = lambda s: int((pd.Timestamp(s) - pd.Timestamp("1970-01-01")).days)
lunedi = lambda g: (g + 3) % 7 == 0


def prepara(dal=DAL, al=AL):
    p = le.giornaliere()
    D = {k: p[k] for k in ("open", "high", "low", "close", "quote_volume", "funding", "funding_stimato")}
    D["t0"], D["nomi"] = int(p["t0"]), list(p["simboli"])
    D["d0"], D["d1"] = giorno(dal) - D["t0"], giorno(al) - D["t0"]
    T, N = D["close"].shape
    D["vivo"] = np.isfinite(D["close"]) & (D["quote_volume"] > 0)
    D["ultimo"] = np.array([np.flatnonzero(D["vivo"][:, j])[-1] if D["vivo"][:, j].any() else -1 for j in range(N)])
    base = [n.split("_prima_del_")[0] for n in D["nomi"]]
    filtri = json.load(open(QUI.parent / "src" / "minimi_binance.json"))["filtri"]
    D["passo"] = np.array([filtri.get(b, {}).get("passo", 0.0) for b in base], float)
    D["minimo"] = np.array([filtri.get(b, {}).get("valore_minimo", 5.0) for b in base], float)
    D["scarto"] = np.array([0.0001 if b in ("BTCUSDT", "ETHUSDT", "SOLUSDT") else 0.0002 for b in base])
    D["btc"] = D["nomi"].index("BTCUSDT")
    # funding per unita' di quantita': somma di tasso x apertura dell'ora del regolamento (punti 37-38); ora 1 per il controllo
    F, F1, ora1 = np.zeros((T, N)), np.zeros((T, N)), np.full((T, N), np.nan)
    mancanti = []
    for j, n in enumerate(D["nomi"]):
        if D["ultimo"][j] < D["d0"]:
            continue
        try:
            o = le.ore(n)
        except le.DatoMancante:
            mancanti.append(n)
            continue
        ap = o["open"]
        h = ap.index.to_numpy() - D["t0"] * 24
        ok = (h >= 0) & (h < T * 24) & (h % 24 == 1)
        ora1[h[ok] // 24, j] = ap.to_numpy()[ok]
        try:
            f = le.funding(n)
        except le.DatoMancante:
            continue
        m = np.round(f["ts"].to_numpy() / 60000).astype(np.int64)
        prezzo = ap.reindex(m // 60).to_numpy().copy()
        buco = ~np.isfinite(prezzo)
        if buco.any():
            prezzo[buco] = o["close"].reindex(o.index.union(m[buco] // 60)).ffill().reindex(m[buco] // 60).to_numpy()
        g = (m - 1) // 1440 - D["t0"]
        v = np.nan_to_num(f["tasso"].to_numpy() * prezzo)
        ok = (g >= 0) & (g < T)
        np.add.at(F[:, j], g[ok], v[ok])
        ok1 = ok & (m - (g + D["t0"]) * 1440 > 60)            # dopo l'01:00: chi entra all'01:00
        np.add.at(F1[:, j], g[ok1], v[ok1])
    D["F"], D["F1"], D["ora1"], D["senza_ore"] = F, F1, ora1, mancanti
    return D


def ammesse(D, m):
    """Le 100 per mediana del volume dei 30 giorni chiusi prima di m, tutti con scambi."""
    idx = np.flatnonzero(D["vivo"][m - 30:m].all(0))
    med = np.round(np.median(D["quote_volume"][m - 30:m][:, idx], axis=0), 12)
    return [j for _, _, j in sorted((-v, D["nomi"][j], j) for v, j in zip(med, idx))][:100]


def segnali(D, m, variazioni):
    """(monete con segnale in ordine crescente di instabilita', quante saltate per funding stimato)"""
    u = ammesse(D, m)
    buone = [j for j in u if not D["funding_stimato"][m - 30:m, j].any()]
    x = D["funding"][m - 30:m][:, buone]
    if variazioni:
        x = np.diff(x, axis=0)
    s = np.round(x.std(axis=0, ddof=1), 12)
    return [j for _, _, j in sorted((v, D["nomi"][j], j) for v, j in zip(s, buone))], len(u) - len(buone), dict(zip(buone, s))


def scelte(D, ver):
    """{giorno di decisione: (comprate, vendute)}; ultima uscita all'apertura dell'ultimo lunedi' prima della fine."""
    uscita = max(d for d in range(D["d0"], D["d1"] + 1) if lunedi(d + D["t0"]))
    S, saltate = {}, 0
    for m in range(D["d0"], uscita):
        if not lunedi(m + D["t0"]):
            continue
        ord_, s, _ = segnali(D, m, ver == "C")
        saltate += s
        k = len(ord_) // 5
        S[m] = (ord_[:k], ord_[-k:]) if k >= 5 else ([], [])
    return S, uscita, saltate


def simula(D, S, uscita, btc=False, ritardo=False, dettagli=False):
    """Conto composto da 1.000 USDT. btc=True: al posto delle comprate, Bitcoin per il valore delle vendite (versione B)."""
    N, b = len(D["nomi"]), D["btc"]
    C, O, vivo, passo, minimo = D["close"], D["open"], D["vivo"], D["passo"], D["minimo"]
    costo = COMMISSIONE + D["scarto"]
    q = np.zeros(N)                      # quantita' vere (Bitcoin in B: netto)
    qv = 0.0                             # in B: vendita di Bitcoin dentro il netto
    last = np.full(N, np.nan)            # ultimo prezzo di valutazione
    pend = np.zeros(N, bool)             # uscita in attesa (contratto fermo)
    E, vivi_ops, ops = 1000.0, {}, []
    righe, cont = [], dict(saltati_minimo=0, peso_saltato=0.0, aperture_saltate=[], ordini=0, sparite=0, attese=0, btc_doppio=0, funding_mancante=0,
                            penale=0.0, nozionale=0.0, sbilancio=[], lati=[], scoperto=[], max_peso=0.0)

    def segna(j, prezzo, funding=0.0, spese=0.0):
        """Aggiunge il risultato di una moneta alle operazioni aperte (in B il Bitcoin di copertura si spartisce fra le vendite)."""
        if not dettagli:
            return
        if btc and j == b:
            quota = {k: abs(o["q"] * last[k]) for k, o in vivi_ops.items()}
            tot = sum(quota.values())
            for k, v in quota.items():
                o = vivi_ops[k]
                o["prezzo"] += prezzo * v / tot; o["funding"] += funding * v / tot; o["spese"] += spese * v / tot
            return
        o = vivi_ops.get(j)
        if o:
            o["prezzo"] += prezzo; o["funding"] += funding; o["spese"] += spese

    def chiudi(j, d, tipo):
        o = vivi_ops.pop(j, None)
        if o:
            ops.append(dict(giorno=d + D["t0"], moneta=D["nomi"][j], lato=o["lato"], entrata=o["d"] + D["t0"], tipo=tipo, valore=o["valore"],
                            prezzo=o["prezzo"], funding=o["funding"], spese=o["spese"], netto=o["prezzo"] + o["funding"] - o["spese"]))

    for d in range(D["d0"], D["d1"] + 1):
        E0, pr, sp, fu, peggio, per_lato = E, 0.0, 0.0, 0.0, 0.0, [0.0, 0.0]
        agisce = d in S or d == uscita or pend.any()
        # prezzo a cui si eseguono gli ordini di oggi
        P = np.where(vivo[d], D["ora1"][d] if ritardo else O[d], np.nan)
        # dall'ultima chiusura al prezzo d'esecuzione con le posizioni di ieri
        for j in np.flatnonzero(q):
            if np.isfinite(P[j]):
                g = q[j] * (P[j] - last[j]); pr += g; per_lato[int(q[j] < 0)] += g
                last[j] = P[j]
                segna(j, g)
        E, notte, da_chiudere = E0 + pr, pr, []

        def ordine(j, dq, prezzo):
            nonlocal sp, E
            c = abs(dq) * prezzo * costo[j]
            sp += c; cont["ordini"] += 1; cont["nozionale"] += abs(dq) * prezzo
            q[j] = round(q[j] + dq, 9)
            last[j] = prezzo
            return c

        def giu(x, j):
            p = PASSO_BTC if (btc and j == b) else passo[j]
            return np.sign(x) * np.floor(abs(x) / p + 1e-9) * p if p else x

        if agisce:
            for j in np.flatnonzero(pend):                       # uscite in attesa alla prima apertura con scambi
                if d not in S and d != uscita and np.isfinite(P[j]):
                    c = abs(q[j]) * P[j] * costo[j]
                    ordine(j, -q[j], P[j]); segna(j, 0, 0, c); chiudi(j, d, "uscita_in_attesa"); pend[j] = False
        if d in S or d == uscita:
            comprate, vendute = S.get(d, ([], []))
            k = len(vendute)
            peso = 0.5 * (E0 + pr) / k if k else 0.0
            lato = {j: -1 for j in vendute}
            if not btc:
                lato.update({j: 1 for j in comprate})
            virtuale = btc and b in lato
            if virtuale:
                del lato[b]; cont["btc_doppio"] += 1
            insieme = set(lato) | set(np.flatnonzero(q))
            if btc:
                insieme.discard(b)
            for j in sorted(insieme, key=lambda j: (j in lato and q[j] == 0, D["nomi"][j])):    # prima uscite e ritocchi
                s = lato.get(j, 0)
                if not np.isfinite(P[j]):                        # ferma: se deve uscire o girarsi, aspetta
                    if q[j] and np.sign(q[j]) != s:
                        pend[j] = True; cont["attese"] += 1
                    continue
                pend[j] = False
                if q[j] and np.sign(q[j]) != s:
                    c = abs(q[j]) * P[j] * costo[j]
                    ordine(j, -q[j], P[j]); segna(j, 0, 0, c)
                    tipo = "fine" if d == uscita else ("cambio_lato" if s else "fine_settimana")
                    da_chiudere.append((j, tipo)) if btc else chiudi(j, d, tipo)
                if not s:
                    continue
                nuovo = giu(s * peso / P[j], j)
                dq = round(nuovo - q[j], 9)
                if dq == 0:
                    if not q[j]:
                        cont["saltati_minimo"] += 1; cont["peso_saltato"] += peso / E0; cont["aperture_saltate"].append(D["nomi"][j])
                    continue
                if abs(dq) * P[j] < minimo[j]:
                    cont["saltati_minimo"] += 1
                    if not q[j]:
                        cont["peso_saltato"] += peso / E0; cont["aperture_saltate"].append(D["nomi"][j])
                    continue
                if not q[j]:
                    vivi_ops[j] = dict(lato="lunga" if s > 0 else "corta", d=d, q=0.0, valore=abs(nuovo) * P[j], prezzo=0.0, funding=0.0, spese=0.0)
                c = ordine(j, dq, P[j])
                if j in vivi_ops:
                    vivi_ops[j]["q"] = q[j]
                segna(j, 0, 0, c)
                if not q[j]:
                    chiudi(j, d, "fine_settimana")
            if btc and np.isfinite(P[b]):
                pb = P[b]
                nqv = -np.floor(peso / pb / PASSO_BTC + 1e-9) * PASSO_BTC if virtuale else 0.0
                if nqv and not qv:
                    vivi_ops[b] = dict(lato="corta", d=d, q=nqv, valore=-nqv * pb, prezzo=0.0, funding=0.0, spese=0.0)
                somma = sum(-q[j] * last[j] for j in np.flatnonzero(q) if j != b and q[j] < 0) - nqv * pb
                cop = np.floor(somma / pb / PASSO_BTC + 1e-9) * PASSO_BTC
                netto = round(cop + nqv, 9)
                dq = round(netto - q[b], 9)
                chiusura = netto == 0 and q[b] != 0
                if dq and (chiusura or abs(dq) * pb >= minimo[b]):
                    c = ordine(b, dq, pb); segna(b, 0, 0, c)
                elif dq:
                    cont["saltati_minimo"] += 1
                if qv and not nqv:
                    chiudi(b, d, "fine" if d == uscita else "fine_settimana")
                qv = nqv
                if somma:
                    cont["scoperto"].append(abs(somma - (q[b] - qv) * pb) / (E0 + pr))
            for j, tipo in da_chiudere:                           # in B dopo l'ordine di Bitcoin: la sua parte e' nell'operazione
                chiudi(j, d, tipo)
        # dal prezzo d'esecuzione alla chiusura, funding, peggiore del giorno
        for j in np.flatnonzero(q):
            fine = D["close"][d, j] if vivo[d, j] else last[j]
            g = q[j] * (fine - last[j]); pr += g; per_lato[int(q[j] < 0)] += g
            if vivo[d, j]:
                peggio += q[j] * ((D["low"][d, j] if q[j] > 0 else D["high"][d, j]) - last[j])
            F = D["F1"] if (ritardo and d in S) else D["F"]
            f = -q[j] * F[d, j]
            if vivo[d, j] and D["funding_stimato"][d, j]:
                pen = 3 * 0.0005 * abs(q[j]) * last[j]; f -= pen; cont["funding_mancante"] += 1; cont["penale"] += pen
            fu += f
            last[j] = fine
            segna(j, g, f)
        E_peggio = E0 + notte - sp + fu + peggio
        # monete sparite: ultima chiusura con scambi
        for j in np.flatnonzero(q):
            if d >= D["ultimo"][j] and D["ultimo"][j] < D["d1"] and not (btc and j == b):
                c = abs(q[j]) * last[j] * costo[j]
                ordine(j, -q[j], last[j]); segna(j, 0, 0, c); chiudi(j, d, "sparita"); cont["sparite"] += 1; pend[j] = False
        if d == D["d1"]:                                          # contratti ancora fermi alla fine
            for j in np.flatnonzero(q):
                c = abs(q[j]) * last[j] * costo[j]
                ordine(j, -q[j], last[j]); segna(j, 0, 0, c); chiudi(j, d, "fine")
        E = E0 + pr + fu - sp
        if d in S:
            val = q * np.nan_to_num(last)
            lungo, corto = val[val > 0].sum(), -val[val < 0].sum()
            cont["sbilancio"].append((lungo - corto) / E); cont["lati"].append(((val > 0).sum(), (val < 0).sum()))
            cont["max_peso"] = max(cont["max_peso"], np.abs(val).max() / E)
        righe.append((d + D["t0"], E / E0 - 1, pr / E0, sp / E0, fu / E0, E_peggio / E0 - 1, per_lato[0] / E0, per_lato[1] / E0))
        if E <= 0:
            cont["conto_a_zero"] = d + D["t0"]
            break
    g = pd.DataFrame(righe, columns=["giorno", "netto", "lordo", "spese", "funding", "peggiore", "lato_lungo", "lato_corto"]).set_index("giorno")
    return g, pd.DataFrame(ops), cont


def settimane(g):
    """208 settimane dal primo lunedi' (punto 41): prodotto dei giorni."""
    w = g.index - (g.index + 3) % 7
    s = (1 + g["netto"]).groupby(w).prod() - 1
    return s[(s.index >= g.index.min()) & (s.index + 6 <= g.index.max())]


def discesa(x, peggiori=None):
    e = np.cumprod(1 + x.to_numpy())
    picco = np.maximum.accumulate(np.r_[1.0, e])[:-1]
    fondo = e if peggiori is None else np.r_[1.0, e[:-1]] * (1 + peggiori.to_numpy())
    return float(min(0.0, (fondo / np.maximum(picco, fondo) - 1).min()))


def misure(g):
    s = settimane(g)
    return dict(netto_composto=float((1 + g["netto"]).prod() - 1), somma_settimane=float(s.sum()), lordo_somma=float(g["lordo"].sum()),
                spese_somma=float(g["spese"].sum()), funding_somma=float(g["funding"].sum()), discesa=discesa(g["netto"]),
                discesa_prezzi_peggiori=discesa(g["netto"], g["peggiore"]), sharpe_settimane=float(s.mean() / s.std() * 52 ** 0.5),
                sharpe_giorni=float(g["netto"].mean() / g["netto"].std() * 365 ** 0.5))


def per_anno(g, ops):
    anno = pd.to_datetime(g.index, unit="D").year
    out = {}
    for a in sorted(set(anno)):
        x = g[anno == a]
        o = ops[pd.to_datetime(ops["giorno"], unit="D").dt.year == a]
        vinte, perse = o[o["netto"] > 0]["netto"] / o[o["netto"] > 0]["valore"], o[o["netto"] <= 0]["netto"] / o[o["netto"] <= 0]["valore"]
        out[int(a)] = dict(netto=(1 + x["netto"]).prod() - 1, lordo=x["lordo"].sum(), spese=x["spese"].sum(), funding=x["funding"].sum(),
                           lato_lungo=x["lato_lungo"].sum(), lato_corto=x["lato_corto"].sum(), discesa=discesa(x["netto"]),
                           operazioni=len(o), durata=float((o["giorno"] - o["entrata"]).mean()), vinte=float((o["netto"] > 0).mean()),
                           vincita_media=float(vinte.mean()), perdita_media=float(perse.mean()))
    return out


def calcolo():
    from research.programma6 import asticella
    from research.src.prove import registra
    D = prepara()
    nomi = {"A": "369-A", "B": "369-B", "C": "369-C"}
    R, serie = {}, {}
    # controllo contro lo sguardo nel futuro: scelte rifatte con il pannello tagliato alla domenica
    diversi = 0
    for ver in "AC":
        for m in scelte(D, ver)[0]:
            T = {**D, **{k: D[k][:m] for k in ("vivo", "quote_volume", "funding", "funding_stimato")}}
            diversi += segnali(D, m, ver == "C")[0] != segnali(T, m, ver == "C")[0]
    for ver in "ABC":
        S, uscita, saltate = scelte(D, ver)
        g, ops, cont = simula(D, S, uscita, btc=ver == "B", dettagli=True)
        g1 = simula(D, S, uscita, btc=ver == "B", ritardo=True)[0]
        s = settimane(g)
        vault.controlla_serie(g["netto"]); vault.controlla_serie(s, "settimane")
        serie[nomi[ver]] = pd.Series(s.to_numpy(), index=s.index)
        s.rename("netto").rename_axis("settimana").to_csv(OUT / f"settimane_{ver}.csv")
        g.to_csv(OUT / f"giorni_{ver}.csv")
        ops.to_csv(OUT / f"operazioni_{ver}.csv", index=False)
        q = ops["netto"] / ops["valore"]
        senza = s.drop(s.idxmax())
        R[ver] = dict(misure=misure(g), per_anno=per_anno(g, ops), ritardo_01=misure(g1),
                      ritardo_01_anni={int(a): float(v) for a, v in ((1 + g1["netto"]).groupby(pd.to_datetime(g1.index, unit="D").year).prod() - 1).items()},
                      settimane=len(s), senza_migliore=dict(somma=float(senza.sum()), composto=float((1 + senza).prod() - 1)),
                      fuori_esame={int(d): float(v) for d, v in g["netto"].items() if d < giorno("2021-01-04") or d > giorno("2024-12-29")},
                      operazioni=len(ops), uscite=ops["tipo"].value_counts().to_dict(),
                      peggiori=ops.assign(r=q).nsmallest(10, "r")[["giorno", "moneta", "lato", "r", "netto"]].to_dict("records"),
                      perse_oltre_100=int((q < -1).sum()), saltate_funding_stimato=saltate,
                      giorni_peggiori=g["peggiore"].nsmallest(5).to_dict(), giorni_netto_peggiori=g["netto"].nsmallest(5).to_dict(),
                      conto={k: v for k, v in cont.items() if k not in ("sbilancio", "lati", "scoperto", "aperture_saltate")},
                      aperture_saltate=dict(pd.Series(cont["aperture_saltate"], dtype=str).value_counts()),
                      sbilancio_medio=float(np.mean(cont["sbilancio"])), sbilancio_max=float(np.max(np.abs(cont["sbilancio"]))),
                      lati_media=[float(x) for x in np.mean(cont["lati"], axis=0)], lati_min=[int(x) for x in np.min(cont["lati"], axis=0)],
                      scoperto_medio=float(np.mean(cont["scoperto"])) if cont["scoperto"] else None,
                      scoperto_max=float(np.max(cont["scoperto"])) if cont["scoperto"] else None)
        spese_usdt = float((g["spese"] * 1000 * np.r_[1.0, np.cumprod(1 + g["netto"].to_numpy())[:-1]]).sum())
        R[ver]["costo_medio_per_lato"] = spese_usdt / cont["nozionale"]
    r = asticella.esame(serie, list(serie), base=({}, []))["candidate"]
    for ver, n in nomi.items():
        R[ver]["esame"] = json.loads(json.dumps(r[n]["in_vigore"], default=lambda x: x.item()))
    # conteggi e monete in comune con la volatilita' del prezzo
    conti, comuni = {}, {"A": {}, "C": {}}
    for m in scelte(D, "A")[0]:
        a = str(pd.to_datetime(m + D["t0"], unit="D").year)
        for ver in "AC":
            ord_, _, s = segnali(D, m, ver == "C")
            k = len(ord_) // 5
            vol = {}
            for j in ord_:
                c = D["close"][m - 31:m, j]
                if D["vivo"][m - 31:m, j].all():
                    vol[j] = round(float(np.std(c[1:] / c[:-1] - 1, ddof=1)), 12)
            alte = [j for _, _, j in sorted((v, D["nomi"][j], j) for j, v in vol.items())][-k:]
            comuni[ver].setdefault(a, []).append(len(set(alte) & set(ord_[-k:])) / k)
            if ver == "A":
                conti.setdefault(a, []).append((len(ord_), k, sum(s[j] == 0 for j in ord_), sum(s[j] == s[ord_[k - 1]] for j in ord_[k:]),
                                                int(D["btc"] in ord_[-k:]), int(D["btc"] in ord_[:k]), len(ord_) - len(vol)))
    R["conteggi"] = {a: dict(lunedi=len(v), monete=float(np.mean([x[0] for x in v])), k=float(np.mean([x[1] for x in v])),
                             zero=sum(x[2] for x in v) / sum(x[0] for x in v), pari_basso=sum(x[3] for x in v) / sum(x[0] for x in v),
                             btc_instabile=sum(x[4] for x in v), btc_stabile=sum(x[5] for x in v), senza_volatilita=sum(x[6] for x in v)) for a, v in conti.items()}
    R["comuni_volatilita"] = {ver: {a: float(np.mean(v)) for a, v in d.items()} for ver, d in comuni.items()}
    R["controllo_futuro_lunedi_diversi"], R["senza_ore"] = int(diversi), D["senza_ore"]
    json.dump(R, open(OUT / "misure.json", "w"), indent=1, default=lambda x: x.item() if hasattr(x, "item") else str(x))
    for ver in "ABC":
        e, mis = R[ver]["esame"], R[ver]["misure"]
        registra("369", ver, {"versione": ver, "finestra": 30, "quinti": 5, "segnale": "differenze" if ver == "C" else "livelli",
                              "lato_comprato": "BTCUSDT" if ver == "B" else "quinto_stabile"}, "settimana", R[ver]["operazioni"],
                 {**mis, "esame": e}, str(e.get("esito", e.get("verdetto", ""))), f"2021-2024, {R[ver]['settimane']} settimane", seme=SEME)
        print(ver, {k: round(v, 3) for k, v in mis.items()})
        print(ver, "anni", {a: round(float(v["netto"]), 3) for a, v in R[ver]["per_anno"].items()}, "esame", e)


def caso(estrazioni=200):
    D = prepara()
    rng = np.random.default_rng(SEME)
    liste = {}
    for ver in "AC":
        uscita = scelte(D, ver)[1]
        liste[ver] = ({m: segnali(D, m, ver == "C")[0] for m in scelte(D, ver)[0]}, uscita)
    out = {}
    for ver in "ABC":
        L, uscita = liste["C" if ver == "C" else "A"]
        vero = json.load(open(OUT / "misure.json"))[ver]["misure"]
        righe = []
        for _ in range(estrazioni):
            S = {}
            for m, o in L.items():
                k = len(o) // 5
                x = rng.permutation(o)
                S[m] = ([int(j) for j in x[k:2 * k]], [int(j) for j in x[:k]])
            g = simula(D, S, uscita, btc=ver == "B")[0]
            righe.append((float((1 + g["netto"]).prod() - 1), float(g["netto"].sum()), float(g["lordo"].sum()), float((g["lordo"] + g["funding"]).sum()), float(g["spese"].sum())))
        t = pd.DataFrame(righe, columns=["composto", "netto_somma", "lordo", "lordo_funding", "spese"])
        t.to_csv(OUT / f"caso_{ver}.csv", index=False)
        d = pd.read_csv(OUT / f"giorni_{ver}.csv")
        v = dict(composto=vero["netto_composto"], netto_somma=float(d["netto"].sum()), lordo=float(d["lordo"].sum()),
                 lordo_funding=float((d["lordo"] + d["funding"]).sum()), spese=float(d["spese"].sum()))
        out[ver] = {c: dict(strategia=v[c], mediana_caso=float(t[c].median()), p95=float(t[c].quantile(.95)), quota_sotto=float((t[c] < v[c]).mean())) for c in t}
        json.dump(out, open(OUT / "caso.json", "w"), indent=1)
        print(ver, {c: (round(x["strategia"], 3), round(x["mediana_caso"], 3), x["quota_sotto"]) for c, x in out[ver].items()})


if __name__ == "__main__":
    {"calcolo": calcolo, "caso": caso}[sys.argv[1] if len(sys.argv) > 1 else "calcolo"]()
