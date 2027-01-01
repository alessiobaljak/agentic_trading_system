"""Prova 363: ordine d'acquisto sotto il numero tondo. Regole: TRECENTOSESSANTATREESIMA.md (solo 2021-2024).

Uso: python3 -m research.programma7.trecentosessantatreesima
"""
from __future__ import annotations

import json
import math
from multiprocessing import Pool

import numpy as np
import pandas as pd

from research.programma6 import asticella
from research.src import lettori as le, vault
from research.src.prove import registra

OUT = vault.RADICE / "research" / "programma7" / "risultati_trecentosessantatreesima"
PROVA = "trecentosessantatreesima"
DAL, AL = 18628, 20088                      # 1 gennaio 2021, 31 dicembre 2024
PRIMO_LUNEDI, SETTIMANE = 18631, 208
VERSIONI = {"A": 0.02, "B": 0.01, "C": 0.04}
SEME, ESTRAZIONI, POSTI, QUOTA, STOP = 363, 200, 10, 0.10, 0.10
TOLL = 1e-9
D: dict = {}                                # dati preparati, condivisi con i processi figli


def tondo(y: float) -> float:
    """Il numero con una sola cifra diversa da zero più alto che non superi y."""
    y *= 1 + TOLL
    e = math.floor(math.log10(y))
    m = math.floor(y / 10.0 ** e)
    if m < 1:
        e, m = e - 1, 9
    m = min(m, 9)
    return m * 10.0 ** e if e >= 0 else m / 10 ** (-e)


def prepara():
    pan = le.giornaliere()
    nomi, t0 = pan["simboli"], int(pan["t0"])
    nc, nd = len(nomi), AL - DAL + 1
    nh = nd * 24
    H = np.full((4, nh, nc), np.nan)
    F = np.zeros((nh, nc))
    senza_ore, senza_funding = [], []
    for j, n in enumerate(nomi):
        try:
            o = le.ore(n)
            o = o[(o.index >= DAL * 24) & (o.index < (AL + 1) * 24)]
            H[:, o.index.to_numpy() - DAL * 24, j] = o[["open", "high", "low", "close"]].to_numpy().T
        except le.DatoMancante:
            senza_ore.append(n)
        try:
            f = le.funding(n)
            h = np.rint(f["ts"].to_numpy() / 3_600_000).astype(np.int64) - DAL * 24
            m = (h >= 0) & (h < nh)
            np.add.at(F[:, j], h[m], f["tasso"].to_numpy()[m])
        except le.DatoMancante:
            senza_funding.append(n)
    righe = slice(DAL - t0, AL - t0 + 1)
    vol = pan["quote_volume"][righe]
    trad = np.isfinite(H[0]) & np.repeat(np.nan_to_num(vol) > 0, 24, axis=0)
    M = pd.DataFrame(np.where(trad, H[3], np.nan)).ffill().to_numpy()
    ultima = np.where(trad.any(0), nh - 1 - np.argmax(trad[::-1], axis=0), -1)
    # universo e ordini del giorno (solo dati fino a d-1)
    qv, cl = pan["quote_volume"], pan["close"]
    giorni = []
    for k in range(nd):
        i = DAL - t0 + k
        w = qv[i - 30:i]
        ok = np.flatnonzero((np.isfinite(w) & (w > 0)).all(0) & np.isfinite(cl[i - 30:i]).all(0))
        med = np.round(np.median(w[:, ok], axis=0), 12)
        uni = [j for _, _, j in sorted((-v, nomi[j], j) for v, j in zip(med, ok))][:100]
        jj, dist = [], []
        for j in uni:
            c = cl[i - 1, j]
            delta = c / tondo(c / 1.01) - 1
            if 0.01 - TOLL <= delta <= 0.08 + TOLL:
                jj.append(j)
                dist.append(delta)
        giorni.append((np.array(jj, int), np.array(dist), cl[i - 1, jj] if jj else np.array([]), len(uni)))
    minimi = json.loads((vault.RADICE / "research" / "src" / "minimi_binance.json").read_text())["filtri"]
    base = [n.split("_prima_del_")[0] for n in nomi]
    D.update(nomi=nomi, nc=nc, nd=nd, nh=nh, O=H[0], Hi=H[1], L=H[2], C=H[3], F=F, trad=trad, M=M, ultima=ultima, giorni=giorni,
             vol=np.nan_to_num(vol), lowg=pan["low"][righe], stimato=pan["funding_stimato"][righe],
             rango=np.argsort(np.argsort(np.array(nomi))),
             passo=[minimi.get(b, {}).get("passo") for b in base], qmin=[minimi.get(b, {}).get("quantita_minima", 0) for b in base],
             vmin=[minimi.get(b, {}).get("valore_minimo", 5.0) for b in base],
             scarto=np.array([0.0001 if b in ("BTCUSDT", "ETHUSDT", "SOLUSDT") else 0.0002 for b in base]),
             senza_ore=senza_ore, senza_funding=senza_funding)


def simula(x: float, severo: bool = False, distanze: list | None = None, completo: bool = True) -> dict:
    O, L, C, F, trad, M, ultima = (D[k] for k in ("O", "L", "C", "F", "trad", "M", "ultima"))
    scarto = np.full(D["nc"], 0.001) if severo else D["scarto"]
    cassa, prec = 1000.0, 1000.0
    pos: dict = {}                          # moneta -> dizionario
    ops, rend, voci = [], np.zeros(D["nd"]), np.zeros((D["nd"], 3))
    conta = dict(persi_ritorno=0, sotto_minimo=0, funding_stimato=0, ordini=0, gia_oltre=0)
    netti, picco, peggiore, esposizione = [], 1000.0, 0.0, 0.0
    oggi = [0.0, 0.0, 0.0]                  # lordo, spese, funding in USDT

    def paga_funding(a, tassi_extra=True):
        nonlocal cassa
        for j, p in pos.items():
            if p["entrata"] >= a:
                continue
            tasso = F[a, j] if a < D["nh"] else 0.0
            g = (a - 1) // 24
            if D["stimato"][g, j] and D["vol"][g, j] > 0 and a % 8 == 0:
                tasso, conta["funding_stimato"] = 0.0005, conta["funding_stimato"] + 1
            if tasso:
                prezzo = O[a, j] if np.isfinite(O[a, j]) else M[a - 1, j]
                v = p["q"] * prezzo * tasso
                cassa -= v
                p["funding"] += v
                oggi[2] += v

    def chiudi(j, a, prezzo, tipo):
        nonlocal cassa
        p = pos.pop(j)
        lordo = p["q"] * (prezzo - p["prezzo"])
        spesa = p["q"] * prezzo * (0.0005 + scarto[j])
        cassa += lordo - spesa
        oggi[0] += lordo
        oggi[1] += spesa
        spese = p["spesa"] + spesa
        netto = lordo - spese - p["funding"]
        nozionale = p["q"] * p["prezzo"]
        netti.append(netto / nozionale)
        if completo:
            ops.append((j, p["entrata"], a, tipo, nozionale, lordo, spese, p["funding"], netto, netto / nozionale, spese / (nozionale + p["q"] * prezzo)))

    for k in range(D["nd"]):
        a0 = k * 24
        jj, dist, chius, _ = D["giorni"][k]
        if distanze is not None:
            dist = distanze[k]
        V0 = prec
        libere = np.array([j not in pos and D["vol"][k, j] > 0 for j in jj], bool)
        oj = jj[libere]
        P = chius[libere] / (1 + dist[libere]) * (1 - x)
        attivo = np.ones(len(oj), bool)
        sospeso = np.zeros(len(oj), bool)
        conta["ordini"] += len(oj)
        for h in range(24):
            a = a0 + h
            if h and pos:
                paga_funding(a)
            for j in [j for j, p in pos.items() if p["uscita"] <= a]:
                if trad[a, j]:
                    chiudi(j, a, O[a, j], "tempo")
                elif a > ultima[j]:
                    chiudi(j, a, M[a, j], "fine contratto")
            posti = POSTI - len(pos)
            for j in [j for j, p in pos.items() if p["entrata"] < a]:
                p = pos[j]
                if trad[a, j] and L[a, j] <= p["stop"]:
                    chiudi(j, a, min(p["stop"], O[a, j]), "stop")
            if attivo.any():
                if posti <= 0:
                    sospeso |= attivo
                else:
                    t = trad[a, oj]
                    if sospeso.any():
                        torna = attivo & sospeso & t
                        sopra = O[a, oj] > P
                        perso = torna & ~sopra
                        conta["persi_ritorno"] += int(perso.sum())
                        attivo &= ~perso
                        sospeso &= ~(torna & sopra)
                    lo = L[a, oj]
                    passa = (lo <= P * (1 - 0.001)) if severo else (lo < P * (1 - 1e-12))
                    oltre = (O[a, oj] < P) if h == 0 else np.zeros(len(oj), bool)
                    idx = np.flatnonzero(attivo & ~sospeso & t & (passa | oltre))
                    usati = 0
                    if len(idx):
                        ordine = np.lexsort((D["rango"][oj[idx]], np.round(C[a, oj[idx]] / P[idx], 12)))
                        for i in idx[ordine]:
                            if usati >= posti:
                                break
                            j, prezzo = int(oj[i]), float(P[i])
                            attivo[i] = False
                            q = QUOTA * V0 / prezzo
                            if D["passo"][j]:
                                q = math.floor(q / D["passo"][j] + 1e-9) * D["passo"][j]
                            if q <= 0 or q < D["qmin"][j] or q * prezzo < D["vmin"][j]:
                                conta["sotto_minimo"] += 1
                                continue
                            mercato = bool(oltre[i])
                            conta["gia_oltre"] += mercato
                            spesa = q * prezzo * ((0.0005 + scarto[j]) if mercato else 0.0002)
                            cassa -= spesa
                            oggi[1] += spesa
                            pos[j] = dict(q=q, prezzo=prezzo, entrata=a, uscita=a + 24, stop=prezzo * (1 - STOP), spesa=spesa, funding=0.0)
                            usati += 1
                            if completo:
                                val = sum(p["q"] * (p["prezzo"] if p["entrata"] == a else (O[a, c] if np.isfinite(O[a, c]) else M[a, c])) for c, p in pos.items())
                                eq = cassa + sum(p["q"] * ((p["prezzo"] if p["entrata"] == a else (O[a, c] if np.isfinite(O[a, c]) else M[a, c])) - p["prezzo"]) for c, p in pos.items())
                                esposizione = max(esposizione, val / eq)
                            if L[a, j] <= pos[j]["stop"]:
                                chiudi(j, a, pos[j]["stop"], "stop nella candela d'entrata")
                    if usati >= posti:
                        sospeso |= attivo
            if completo and pos:
                basso = cassa + sum(p["q"] * ((L[a, j] if trad[a, j] else M[a, j]) - p["prezzo"]) for j, p in pos.items())
                peggiore = min(peggiore, basso / picco - 1)
        fine = a0 + 23
        if k < D["nd"] - 1:
            if pos:
                paga_funding(a0 + 24)
        else:
            for j in list(pos):
                chiudi(j, fine, M[fine, j], "fine periodo")
        eq = cassa + sum(p["q"] * (M[fine, j] - p["prezzo"]) for j, p in pos.items())
        # il lordo del giorno è la differenza del conto più spese e funding
        voci[k] = ((eq - prec + oggi[1] + oggi[2]) / prec, oggi[1] / prec, oggi[2] / prec)
        rend[k] = eq / prec - 1
        oggi[:] = [0.0, 0.0, 0.0]
        prec = eq
        picco = max(picco, eq)
        if eq <= 0:
            raise RuntimeError(f"conto a zero il giorno {DAL + k}")
    return dict(rend=rend, voci=voci, ops=ops, conta=conta, netto_op=float(np.mean(netti)) if netti else 0.0,
                peggiore=peggiore, esposizione=esposizione)


def settimane(rend) -> pd.Series:
    i = PRIMO_LUNEDI - DAL
    v = np.prod(1 + rend[i:i + 7 * SETTIMANE].reshape(SETTIMANE, 7), axis=1) - 1
    return pd.Series(v, index=pd.Index(PRIMO_LUNEDI + 7 * np.arange(SETTIMANE), name="settimana"), name="netto")


def composto(r) -> float:
    return float(np.prod(1 + r) - 1)


def discesa(r) -> float:
    c = np.concatenate([[1.0], np.cumprod(1 + r)])
    return float((c / np.maximum.accumulate(c) - 1).min())


def sharpe(r, n) -> float:
    return float(np.mean(r) / np.std(r, ddof=1) * math.sqrt(n))


def finta(compito):
    i, v = compito
    rng = np.random.default_rng([SEME, i])
    dist = [rng.permutation(g[1]) for g in D["giorni"]]
    r = simula(VERSIONI[v], distanze=dist, completo=False)
    return i, v, composto(r["rend"]), sharpe(settimane(r["rend"]).to_numpy(), 52), r["netto_op"]


def misure(r) -> dict:
    giorni = np.arange(DAL, AL + 1)
    anno = pd.to_datetime(giorni, unit="D").year.to_numpy()
    o = pd.DataFrame(r["ops"], columns="moneta entrata uscita tipo nozionale lordo spese funding netto netto_pc costo".split())
    o["anno"] = anno[(o["uscita"] // 24).to_numpy()]
    o["durata"] = o["uscita"] - o["entrata"]
    out = {}
    for a in [2021, 2022, 2023, 2024, "tutto"]:
        m = np.ones(len(giorni), bool) if a == "tutto" else anno == a
        t = o if a == "tutto" else o[o["anno"] == a]
        vin, per = t[t["netto"] > 0], t[t["netto"] <= 0]
        out[str(a)] = {"netto_composto": composto(r["rend"][m]), "somma_giorni": float(r["rend"][m].sum()),
                       "lordo_somma": float(r["voci"][m, 0].sum()), "spese_somma": float(r["voci"][m, 1].sum()),
                       "funding_somma": float(r["voci"][m, 2].sum()), "operazioni": len(t),
                       "durata_media_ore": float(t["durata"].mean()), "quota_vinte": float(len(vin) / max(len(t), 1)),
                       "vincita_media": float(vin["netto_pc"].mean()), "perdita_media": float(per["netto_pc"].mean()),
                       "netto_medio_op": float(t["netto_pc"].mean()), "uscite": t["tipo"].value_counts().to_dict(),
                       "peggiori": [round(float(v), 4) for v in np.sort(t["netto_pc"].to_numpy())[:3]],
                       "discesa": discesa(r["rend"][m]), "sharpe_365": sharpe(r["rend"][m], 365)}
    return out, o


def main():
    prepara()
    nomi = D["nomi"]
    # conteggi come nelle regole: minimo del giorno, prima di posizioni e posti
    anno = pd.to_datetime(np.arange(DAL, AL + 1), unit="D").year.to_numpy()
    conteggi = {}
    for v, x in VERSIONI.items():
        per_giorno = np.array([int((D["lowg"][k, jj] < chius / (1 + dist) * (1 - x) * (1 - 1e-12)).sum()) if len(jj) else 0
                               for k, (jj, dist, chius, _) in enumerate(D["giorni"])])
        conteggi[v] = {"anni": [int(per_giorno[anno == a].sum()) for a in (2021, 2022, 2023, 2024)],
                       "giorni_oltre_10": int((per_giorno > 10).sum())}
    conteggi["ordini_mediana"] = float(np.median([len(g[0]) for g in D["giorni"]]))
    conteggi["universo_primo"] = D["giorni"][0][3]
    (OUT / "conteggi.json").write_text(json.dumps(conteggi, indent=1))
    print("conteggi", conteggi)
    ris, serie = {}, {}
    for v, x in VERSIONI.items():
        try:
            r = simula(x)
            sev = simula(x, severo=True)
        except Exception as e:
            registra(PROVA, v, {"x": x}, "1h", 0, {}, "errore", repr(e)[:200], seme=SEME)
            raise
        m, o = misure(r)
        s = settimane(r["rend"])
        vault.controlla_serie(s, "settimane")
        s.to_csv(OUT / f"settimane_{v}.csv")
        serie[v] = s
        gio = pd.DataFrame({"netto": r["rend"], "lordo": r["voci"][:, 0], "spese": r["voci"][:, 1], "funding": r["voci"][:, 2]},
                           index=pd.Index(np.arange(DAL, AL + 1), name="giorno"))
        vault.controlla_serie(gio)
        gio.to_csv(OUT / f"giorni_{v}.csv")
        o = o.assign(moneta=[nomi[j] for j in o["moneta"]], uscita_giorno=DAL + o["uscita"] // 24,
                     entrata_ora=DAL * 24 + o["entrata"], uscita_ora=DAL * 24 + o["uscita"]).drop(columns=["entrata", "uscita", "anno"])
        o[["uscita_giorno"] + [c for c in o.columns if c != "uscita_giorno"]].to_csv(OUT / f"operazioni_{v}.csv", index=False)
        top = np.argsort(r["rend"])[::-1][:5]
        senza = r["rend"].copy()
        senza[top] = 0
        st = settimane(r["rend"]).to_numpy()
        ris[v] = {"x": x, "per_anno": m, "conta": r["conta"], "sharpe_settimane": sharpe(st, 52), "somma_settimane": float(st.sum()),
                  "senza_settimana_migliore": composto(np.delete(st, st.argmax())),
                  "prezzi_peggiori": r["peggiore"], "esposizione_massima": r["esposizione"], "costo_medio_per_lato": float(o["costo"].mean()),
                  "senza_5_giorni_migliori": composto(senza), "netto_medio_op": r["netto_op"],
                  "severo": {"netto_composto": composto(sev["rend"]), "somma_settimane": float(settimane(sev["rend"]).sum()),
                             "sharpe_settimane": sharpe(settimane(sev["rend"]).to_numpy(), 52), "discesa": discesa(sev["rend"]),
                             "operazioni": len(sev["ops"]),
                             "anni": {str(a): composto(sev["rend"][anno == a]) for a in (2021, 2022, 2023, 2024)}},
                  "fuori_esame": {"1-3 gennaio 2021": composto(r["rend"][:3]), "30-31 dicembre 2024": composto(r["rend"][-2:])}}
    es = asticella.esame(serie, list(serie), base=({}, []))["candidate"]
    for v, x in VERSIONI.items():
        e = es[v]["in_vigore"]
        ris[v]["esame"] = {k: e[k] for k in ("esito", "t", "probabilita", "per_anno", "ogni_anno_positivo", "t_semplice", "settimane_efficaci")}
        ris[v]["esame"]["annuo"] = es[v]["misure"]["annuo"]
        t = ris[v]["per_anno"]["tutto"]
        registra(PROVA, v, {"x": x, "stop": STOP, "posti": POSTI, "quota": QUOTA, "ore": 24}, "1h", t["operazioni"],
                 {"netto_composto": t["netto_composto"], "discesa": t["discesa"], "sharpe_365": t["sharpe_365"], "t": e["t"], "probabilita": e["probabilita"]},
                 e["esito"], "sviluppo 2021-2024", seme=SEME)
    (OUT / "risultati.json").write_text(json.dumps(ris, indent=1, default=float))
    print("senza ore", len(D["senza_ore"]), "senza funding", len(D["senza_funding"]))
    for v in VERSIONI:
        q, t = ris[v], ris[v]["per_anno"]["tutto"]
        print(v, q["esame"]["esito"], "t %.2f p %.2f" % (q["esame"]["t"], q["esame"]["probabilita"]), "netto %.3f dd %.3f op %d sev %.3f" %
              (t["netto_composto"], t["discesa"], t["operazioni"], q["severo"]["netto_composto"]), {a: round(q["per_anno"][str(a)]["netto_composto"], 3) for a in range(2021, 2025)}, flush=True)
    with Pool(3) as p:
        finte = p.map(finta, [(i, v) for i in range(ESTRAZIONI) for v in VERSIONI], chunksize=3)
    f = pd.DataFrame(finte, columns=["estrazione", "versione", "netto_composto", "sharpe_settimane", "netto_medio_op"])
    f.to_csv(OUT / "finte.csv", index=False)
    caso = {}
    for v in VERSIONI:
        g, q = f[f["versione"] == v], ris[v]
        vero = {"netto_composto": q["per_anno"]["tutto"]["netto_composto"], "sharpe_settimane": q["sharpe_settimane"], "netto_medio_op": q["netto_medio_op"]}
        caso[v] = {k: {"vero": val, "finti_sotto": int((g[k] < val).sum()), "mediana_finti": float(g[k].median()),
                       "p5": float(g[k].quantile(0.05)), "p95": float(g[k].quantile(0.95))} for k, val in vero.items()}
        print(v, {k: (c["finti_sotto"], round(c["mediana_finti"], 5)) for k, c in caso[v].items()})
    (OUT / "controllo_numero_tondo.json").write_text(json.dumps(caso, indent=1))


if __name__ == "__main__":
    main()
