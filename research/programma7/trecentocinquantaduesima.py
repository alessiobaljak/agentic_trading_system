"""Prova 352: ordine limite in attesa sul contratto a tre mesi, coperto vendendo il perpetuo.

Regole: `TRECENTOCINQUANTADUESIMA.md` (compresa la sezione «Chiuso prima del calcolo»). Dati solo con `research/src/lettori.py`.
Griglia a 1 minuto: l'indice j è il minuto che comincia j minuti dopo l'inizio; la sua chiusura è l'istante j+1.
Per il periodo chiuso (solo a prova aperta): `lettori.apri(352)` e `calcola(dal, al)` con le date nuove.
"""
from __future__ import annotations

import json
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma6 import asticella
from research.src import lettori, vault
from research.src.prove import registra

QUI = Path(__file__).resolve().parent
FUORI = QUI / "risultati_trecentocinquantaduesima"
ID, SEME, CONTO = "trecentocinquantaduesima", 352, 1000.0
MONETE = {"BTCUSDT": 50.0, "ETHUSDT": 20.0}          # valore minimo dell'ordine; il passo è 0,001 per tutte e due
PASSO, TAKER, MAKER, SCARTO = 0.001, 0.0005, 0.0002, 0.0001
VERSIONI = {"A": {"k": 0.01, "anticipata": False}, "B": {"k": 0.02, "anticipata": False}, "C": {"k": 0.01, "anticipata": True}}
EPOCA = date(1970, 1, 1)


def _giorno(d: date) -> int:
    return (d - EPOCA).days


def _mesi(dal: date, al: date) -> list:
    return [str(m) for m in pd.period_range(dal, al, freq="M")]


def _avanti(x: np.ndarray) -> np.ndarray:
    return pd.Series(x).ffill().to_numpy()


def carica(dal: date, al: date) -> dict:
    g0, N = _giorno(dal), (_giorno(al) - _giorno(dal) + 1) * 1440
    ms0 = g0 * 86_400_000
    D = {"g0": g0, "N": N, "monete": {}}
    for s in MONETE:
        p = np.full((N, 4), np.nan)
        for m in _mesi(dal, al):
            r = lettori.minuti(s, m)
            if r is None:
                raise lettori.DatoMancante(f"{s} {m}: minuti del perpetuo")
            g, x = r
            sel = (g >= g0) & (g < g0 + N // 1440)
            p[((g[sel] - g0)[:, None] * 1440 + np.arange(1440)).ravel()] = x[sel].reshape(-1, 4)
        f = lettori.funding(s)
        ist = ((f["ts"].to_numpy() + 30_000) // 60_000 - g0 * 1440).astype(int)          # istante del regolamento, in minuti
        ok = (ist > 0) & (ist <= N)
        M = {"po": p[:, 0], "ph": p[:, 1], "pc": p[:, 3], "pm": _avanti(p[:, 3]), "fi": ist[ok], "fr": f["tasso"].to_numpy()[ok],
             "contratti": [], "perp_mancanti": int(np.isnan(p[:, 3]).sum())}
        for nome in lettori.contratti_trimestrali("um"):
            if not nome.startswith(s + "_"):
                continue
            a = nome.split("_")[1]
            scad = date(2000 + int(a[:2]), int(a[2:4]), int(a[4:]))
            E = (_giorno(scad) - g0) * 1440 + 480
            if E <= 0:
                continue
            d = lettori.trimestrali(nome, "1m")
            i = ((d["ts"].to_numpy() - ms0) // 60_000).astype(int)
            d, i = d[(i >= 0) & (i < N)], i[(i >= 0) & (i < N)]
            if not len(d):
                continue
            viv = d["volume"].to_numpy() > 0
            if not viv.any():
                continue
            c = {"nome": nome, "E": E, "primo": int(i[viv][0]), "righe": int(len(d)), "fermi": int((~viv).sum())}
            for k in ("open", "low", "close"):
                v = np.full(N, np.nan)
                v[i[viv]] = d[k].to_numpy()[viv]
                c[k] = v
            c["cm"] = _avanti(c["close"])
            c["M"] = _mediana(c["close"], M["pc"])
            M["contratti"].append(c)
        M["contratti"].sort(key=lambda c: c["E"])
        D["monete"][s] = M
    return D


def _mediana(cc: np.ndarray, pc: np.ndarray) -> np.ndarray:
    """M di ogni ora H: mediana delle differenze delle 24 ore finite prima di H (almeno 20)."""
    d = (cc / pc - 1).reshape(-1, 60)
    ok = np.isfinite(d)
    ult = 59 - np.argmax(ok[:, ::-1], axis=1)
    ora = np.where(ok.any(1), d[np.arange(len(d)), ult], np.nan)
    return pd.Series(ora).rolling(24, min_periods=20).median().shift(1).to_numpy()


def finestre(D: dict, s: str) -> list:
    """(contratto, primo minuto, minuto dopo l'ultimo) in cui ogni contratto è quello da operare."""
    out, prima = [], 0
    for c in D["monete"][s]["contratti"]:
        # il più vicino con più di 24 ore mancanti e quotato da almeno 24 ore
        a, b = max(c["primo"] + 1440, 1), min(c["E"] - 1440, D["N"])
        a = max(a, prima)
        if a < b:
            out.append((c, a, b))
            prima = b
    return out


def _primo(cond: np.ndarray, da: int) -> int | None:
    """Il primo indice >= da in cui cond è vera, a pezzi crescenti."""
    passo, n = 2048, len(cond)
    while da < n:
        z = np.flatnonzero(cond[da:da + passo])
        if len(z):
            return da + int(z[0])
        da += passo
        passo *= 4
    return None


def uscita(D: dict, s: str, c: dict, h: int, M0: float, anticipata: bool, cache: dict) -> tuple:
    """(e, prezzo del contratto, prezzo del perpetuo, tipo): e è l'indice in cui l'operazione è chiusa."""
    M, N, E = D["monete"][s], D["N"], c["E"]
    if anticipata:
        if c["nome"] not in cache:
            entrambi = np.isfinite(c["close"]) & np.isfinite(M["pc"])
            cache[c["nome"]] = (c["close"] / M["pc"] - 1, np.isfinite(c["open"]) & np.isfinite(M["po"]) & entrambi)
        diff, vivi = cache[c["nome"]]
        fine = min(E, N)
        j = _primo(diff[:fine] >= M0, h)
        if j is not None:
            x = _primo(vivi[:fine], j + 1)
            if x is not None:
                return x, c["open"][x], M["po"][x], "convergenza"
    if E <= N:
        v = np.flatnonzero(np.isfinite(c["close"][max(0, E - 20000):E])) + max(0, E - 20000)
        q = int(v[-1])
        return E - 1, c["close"][q], M["pm"][q], "scadenza"
    return N - 1, c["cm"][N - 1], M["pm"][N - 1], "fine periodo"


def operazione(D: dict, s: str, c: dict, t: int, V00: float, ver: dict, prezzo: float, a_mercato: bool, M0: float, opz: dict, cache: dict) -> dict | None:
    M, N = D["monete"][s], D["N"]
    Q = np.floor(0.25 * V00 / prezzo / PASSO + 1e-9) * PASSO
    if Q * prezzo < MONETE[s] or Q <= 0:
        return None
    sc = opz["scarto"]
    h = _primo(np.isfinite(M["po"]), t + opz["ritardo"])
    if h is None:
        return None
    Ph = M["po"][h]
    e, cx, px, tipo = uscita(D, s, c, h, M0, ver["anticipata"], cache)
    e = max(e, h)
    fee_in = Q * prezzo * ((TAKER + sc) if a_mercato else MAKER)
    fee_h = Q * Ph * (TAKER + sc)
    fee_out = Q * (cx + px) * (TAKER + sc)
    # regolamenti con istante dopo l'entrata della copertura e fino all'uscita compresa
    chiusura = e + 1 if tipo != "convergenza" else e
    sel = (M["fi"] > h) & (M["fi"] <= chiusura) & (M["fi"] < N + (0 if tipo == "scadenza" else 0))
    if tipo == "fine periodo":
        sel &= M["fi"] < N
    ist, tassi = M["fi"][sel], M["fr"][sel]
    pz = M["po"][np.minimum(ist, N - 1)]
    pz = np.where(np.isfinite(pz), pz, M["pm"][ist - 1])
    incassi = Q * pz * tassi * (0.0 if opz["senza_funding"] else 1.0)                   # venduto: incassa se il tasso è positivo
    lordo = Q * (cx - prezzo) + Q * (Ph - px)
    spese, fund = fee_in + fee_h + fee_out, float(incassi.sum())
    return {"moneta": s, "contratto": c["nome"], "t": t, "h": h, "e": e, "tipo": tipo, "Q": Q, "entrata": prezzo, "copertura": Ph,
            "uscita_c": cx, "uscita_p": px, "a_mercato": a_mercato, "M0": M0, "lordo": lordo, "spese": spese, "funding": fund,
            "netto": lordo - spese + fund, "V00": V00, "fee_in": fee_in, "fee_h": fee_h, "ist": ist, "incassi": incassi,
            "distacco": prezzo / M["pm"][t - 1] - 1, "diff_uscita": cx / px - 1}


def percorso(D: dict, o: dict, peggiore: bool = False) -> np.ndarray:
    """Il guadagno dell'operazione minuto per minuto da t a e (l'ultimo valore è quello chiuso)."""
    M = D["monete"][o["moneta"]]
    c = next(c for c in M["contratti"] if c["nome"] == o["contratto"])
    t, h, e = o["t"], o["h"], o["e"]
    cm, pm = c["cm"][t:e + 1], M["pm"][t:e + 1]
    if peggiore:
        cm = np.where(np.isfinite(c["low"][t:e + 1]), c["low"][t:e + 1], cm)
        pm = np.where(np.isfinite(M["ph"][t:e + 1]), M["ph"][t:e + 1], pm)
    cm = np.where(np.isfinite(cm), cm, o["entrata"])
    v = o["Q"] * (cm - o["entrata"]) - o["fee_in"]
    v[h - t:] += o["Q"] * (o["copertura"] - pm[h - t:]) - o["fee_h"]
    salti = np.zeros(len(v))
    np.add.at(salti, np.clip(o["ist"] - 1 - t, 0, len(v) - 1), o["incassi"])
    v += np.cumsum(salti)
    v[-1] = o["netto"]
    return v


def conto(D: dict, ver: dict, fin: dict, monete=tuple(MONETE), margine=0.0, ritardo=1, scarto=SCARTO, senza_funding=False,
          azzera=frozenset(), peggiore=False, cache: dict | None = None) -> dict:
    N = D["N"]
    opz = {"ritardo": ritardo, "scarto": scarto, "senza_funding": senza_funding}
    cache = {} if cache is None else cache
    eq = np.full(N, CONTO)
    eqw = np.full(N, CONTO) if peggiore else None
    libero = {s: 0 for s in monete}
    ops, conta = [], {"minuti_con_ordine": 0, "livelli_fuori_filtro": 0, "riempiti_fuori_filtro": 0, "sotto_minimo": 0}
    ordini = {}
    for s in monete:
        M = D["monete"][s]
        prec = np.concatenate([[np.nan], M["pc"][:-1]])
        for c, a, b in fin[s]:
            m = np.repeat(c["M"], 60)
            L = prec * (1 + np.minimum(0.0, m)) * (1 - ver["k"])
            tocco = c["low"] < L * (1 - margine)                                        # NaN (volume zero) = falso
            ordini[(s, c["nome"])] = (c, a, b, L, tocco, m, prec)
    for g in range(N // 1440):
        i0, i1 = g * 1440, (g + 1) * 1440
        V00 = eq[i0 - 1] if g else CONTO
        if V00 <= 0:
            conta["conto_a_zero_giorno"] = D["g0"] + g
            break
        for (s, _), (c, a, b, L, tocco, m, prec) in ordini.items():
            da, al = max(a, i0), min(b, i1)
            while True:
                da = max(da, libero[s])
                if da >= al:
                    break
                z = np.flatnonzero(tocco[da:al])
                t = da + int(z[0]) if len(z) else None
                fino = al if t is None else t + 1
                attivi = np.isfinite(L[da:fino])
                fuori = L[da:fino] < 0.97 * prec[da:fino]
                conta["minuti_con_ordine"] += int(attivi.sum())
                conta["livelli_fuori_filtro"] += int(fuori.sum())
                if t is None:
                    break
                mercato = bool(c["open"][t] < L[t])
                o = operazione(D, s, c, t, V00, ver, float(L[t]), mercato, float(m[t]), opz, cache)
                if o is None:
                    conta["sotto_minimo"] += 1
                    da = t + 1
                    continue
                conta["riempiti_fuori_filtro"] += int(L[t] < 0.97 * prec[t])
                zero = (s, t) in azzera
                v = percorso(D, o)
                if not zero:
                    eq[t:o["e"] + 1] += v
                    eq[o["e"] + 1:] += v[-1]
                    if peggiore:
                        w = percorso(D, o, True)
                        eqw[t:o["e"] + 1] += w
                        eqw[o["e"] + 1:] += w[-1]
                o["peggio_aperta"] = float(v.min()) / V00
                ops.append(o)
                # dopo l'uscita a scadenza si riparte dal minuto dopo le 08:00; dopo la convergenza dal minuto dopo l'uscita
                libero[s] = o["e"] + (2 if o["tipo"] == "scadenza" else 1)
    return {"eq": eq, "eqw": eqw, "ops": ops, "conta": conta}


def _discesa(x: np.ndarray, rif: np.ndarray | None = None) -> float:
    picco = np.maximum.accumulate(np.maximum(x if rif is None else rif, CONTO))
    return float((1 - (x if rif is None else x) / picco).max())


def misure(D: dict, r: dict) -> dict:
    g0, eq = D["g0"], r["eq"]
    chiusi = eq[1439::1440]
    gio = pd.Series(chiusi / np.concatenate([[CONTO], chiusi[:-1]]) - 1, index=np.arange(g0, g0 + len(chiusi)))
    lun = gio.index[(gio.index + 3) % 7 == 0]
    ultimo = int(gio.index[-1])
    sett = pd.Series({int(l): float((1 + gio.loc[l:l + 6]).prod() - 1) for l in lun if l + 6 <= ultimo})
    anni = pd.Series([(EPOCA + timedelta(int(x))).year for x in gio.index], index=gio.index)
    composto = float(chiusi[-1] / CONTO - 1)
    return {"giorni": gio, "settimane": sett, "anni_giorni": anni,
            "composto": composto, "somma": float(gio.sum()), "annuo_composto": float((1 + composto) ** (365 / len(gio)) - 1),
            "discesa_minuto": _discesa(eq), "discesa_giorni": _discesa(chiusi),
            "sharpe_365": float(gio.mean() / gio.std() * np.sqrt(365)) if gio.std() else 0.0,
            "sharpe_52": float(sett.mean() / sett.std() * np.sqrt(52)) if sett.std() else 0.0}


def _data(D: dict, i: int) -> int:
    return int(D["g0"] + i // 1440)


def tabelle(D: dict, r: dict, m: dict) -> dict:
    o = pd.DataFrame([{k: v for k, v in x.items() if k not in ("ist", "incassi")} for x in r["ops"]])
    if not len(o):
        return {"operazioni": o, "per_anno": {}}
    o["giorno_uscita"] = [_data(D, i) for i in o["e"]]
    o["giorno_entrata"] = [_data(D, i) for i in o["t"]]
    o["ore"] = (o["e"] - o["t"]) / 60
    o["anno"] = [(EPOCA + timedelta(int(x))).year for x in o["giorno_uscita"]]
    o["anno_entrata"] = [(EPOCA + timedelta(int(x))).year for x in o["giorno_entrata"]]
    o["netto_conto"] = o["netto"] / o["V00"]
    per = {}
    for a in sorted(set(m["anni_giorni"])):
        g = m["giorni"][m["anni_giorni"] == a]
        x = o[o["anno"] == a]
        v, p = x[x["netto"] > 0]["netto_conto"], x[x["netto"] <= 0]["netto_conto"]
        per[int(a)] = {"netto_composto": float((1 + g).prod() - 1), "netto_somma": float(g.sum()),
                       # lordo, spese e funding: operazioni chiuse nell'anno, in quota del conto alle 00:00 dell'entrata
                       "lordo": float((x["lordo"] / x["V00"]).sum()), "spese": float((x["spese"] / x["V00"]).sum()),
                       "funding": float((x["funding"] / x["V00"]).sum()),
                       "entrate_btc": int(((o["anno_entrata"] == a) & (o["moneta"] == "BTCUSDT")).sum()),
                       "entrate_eth": int(((o["anno_entrata"] == a) & (o["moneta"] == "ETHUSDT")).sum()),
                       "chiuse": int(len(x)), "ore_medie": float(x["ore"].mean()) if len(x) else 0.0,
                       "quota_vinte": float((x["netto"] > 0).mean()) if len(x) else 0.0,
                       "vincita_media": float(v.mean()) if len(v) else 0.0, "perdita_media": float(p.mean()) if len(p) else 0.0,
                       "peggiore": float(x["netto_conto"].min()) if len(x) else 0.0,
                       "uscite": x["tipo"].value_counts().to_dict()}
    return {"operazioni": o, "per_anno": per}


def a_caso(D: dict, ver: dict, fin: dict, ops: list, cache: dict, estrazioni: int = 200) -> dict:
    """Stesso numero di entrate per moneta e contratto, minuto a caso, acquisto a mercato, stesse uscite."""
    caso = np.random.default_rng(SEME)
    quante = pd.Series([(o["moneta"], o["contratto"]) for o in ops]).value_counts().to_dict()
    finestra = {(s, c["nome"]): (c, a, b) for s in fin for c, a, b in fin[s]}
    idonei, mm = {}, {}
    for (s, n) in quante:
        c, a, b = finestra[(s, n)]
        M = D["monete"][s]
        mm[n] = np.repeat(c["M"], 60)
        ok = np.isfinite(c["open"][a:b]) & np.isfinite(mm[n][a:b]) & np.isfinite(M["pc"][a - 1:b - 1])
        idonei[n] = a + np.flatnonzero(ok)
    opz = {"ritardo": 1, "scarto": SCARTO, "senza_funding": False}
    somme, mancate = [], 0
    for _ in range(estrazioni):
        tot = 0.0
        for (s, n), k in sorted(quante.items()):
            c = finestra[(s, n)][0]
            presi, fatti, tent = [], 0, 0
            while fatti < k and tent < 60 * k:
                tent += 1
                t = int(caso.choice(idonei[n]))
                if any(a <= t <= b for a, b in presi):
                    continue
                o = operazione(D, s, c, t, CONTO, ver, float(c["open"][t]), True, float(mm[n][t]), opz, cache)
                if o is None:
                    continue
                if any(a <= o["e"] and t <= b for a, b in presi):
                    continue
                presi.append((t, o["e"]))
                tot += o["netto"] / CONTO
                fatti += 1
            mancate += k - fatti
        somme.append(tot)
    somme = np.array(somme)
    vera = float(sum(o["netto"] / o["V00"] for o in ops))
    return {"somma_vera": vera, "caso_media": float(somme.mean()), "caso_95": float(np.quantile(somme, 0.95)),
            "quota_caso_sotto": float((somme < vera).mean()), "entrate_non_piazzate_media": mancate / estrazioni}


def _breve(m: dict) -> dict:
    return {k: m[k] for k in ("composto", "somma", "annuo_composto", "discesa_minuto", "sharpe_52")} | {
        "per_anno_composto": {int(a): float((1 + m["giorni"][m["anni_giorni"] == a]).prod() - 1) for a in sorted(set(m["anni_giorni"]))}}


def calcola(dal: date = date(2021, 1, 1), al: date = date(2024, 12, 31)) -> None:
    FUORI.mkdir(exist_ok=True)
    D = carica(dal, al)
    fin = {s: finestre(D, s) for s in MONETE}
    dati = {s: {"minuti_perp_mancanti": M["perp_mancanti"], "regolamenti": int(len(M["fi"])),
                "contratti": [{"nome": c["nome"], "righe": c["righe"], "minuti_a_volume_zero": c["fermi"], "primo_giorno": _data(D, c["primo"])}
                              for c in M["contratti"]]} for s, M in D["monete"].items()}
    (FUORI / "dati.json").write_text(json.dumps(dati, indent=1))
    primo = min(c["primo"] for M in D["monete"].values() for c in M["contratti"])
    riass, serie = {}, {}
    for nome, ver in VERSIONI.items():
        par = {"versione": nome, **ver, "gamba": 0.25, "commit_regole": "9b1d88b6"}
        try:
            cache: dict = {}
            r = conto(D, ver, fin, peggiore=True, cache=cache)
            m = misure(D, r)
            tb = tabelle(D, r, m)
            o = tb["operazioni"]
            vault.controlla_serie(m["giorni"], "giorni")
            vault.controlla_serie(m["settimane"], "settimane")
            lun0 = _data(D, primo) + (-(_data(D, primo) + 3)) % 7
            serie[nome] = m["settimane"][m["settimane"].index >= max(lun0, 18631)]
            pd.DataFrame({"giorno": serie[nome].index, "netto": serie[nome].values}).to_csv(FUORI / f"settimane_{nome}.csv", index=False)
            pd.DataFrame({"giorno": m["giorni"].index, "netto": m["giorni"].values}).to_csv(FUORI / f"giorni_{nome}.csv", index=False)
            col = ["giorno_uscita", "giorno_entrata", "moneta", "contratto", "tipo", "a_mercato", "ore", "Q", "entrata", "copertura", "uscita_c",
                   "uscita_p", "M0", "distacco", "diff_uscita", "lordo", "spese", "funding", "netto", "netto_conto", "peggio_aperta"]
            o[col].to_csv(FUORI / f"operazioni_{nome}.csv", index=False)
            migliori = frozenset((x.moneta, x.t) for x in o.nlargest(5, "netto_conto").itertuples())
            controlli = {
                "riempimento_severo_0_10": conto(D, ver, fin, margine=0.001, cache=cache),
                "conto_severo_scarto_0_10": conto(D, ver, fin, margine=0.001, scarto=0.001, cache=cache),
                "copertura_t_piu_2": conto(D, ver, fin, ritardo=2, cache=cache),
                "copertura_t_piu_61": conto(D, ver, fin, ritardo=61, cache=cache),
                "senza_funding": conto(D, ver, fin, senza_funding=True, cache=cache),
                "senza_cinque_migliori": conto(D, ver, fin, azzera=migliori, cache=cache),
                "solo_bitcoin": conto(D, ver, fin, monete=("BTCUSDT",), cache=cache),
                "solo_ether": conto(D, ver, fin, monete=("ETHUSDT",), cache=cache)}
            ctl = {k: _breve(misure(D, v)) | {"entrate": len(v["ops"])} for k, v in controlli.items()}
            aperto = np.zeros(D["N"], bool)
            for x in r["ops"]:
                aperto[x["t"]:x["e"] + 1] = True
            ris = _breve(m) | {
                "discesa_giorni": m["discesa_giorni"], "sharpe_365": m["sharpe_365"],
                "discesa_prezzi_peggiori": _discesa(r["eqw"], r["eqw"]), "entrate": len(r["ops"]),
                "a_mercato": int(o["a_mercato"].sum()), "ore_medie": float(o["ore"].mean()), "quota_vinte": float((o["netto"] > 0).mean()),
                "uscite": o["tipo"].value_counts().to_dict(),
                "spese_sul_conto": float((o["spese"] / o["V00"]).sum()), "funding_sul_conto": float((o["funding"] / o["V00"]).sum()),
                "lordo_sul_conto": float((o["lordo"] / o["V00"]).sum()),
                "costo_medio_sulla_gamba": float((o["spese"] / (o["Q"] * o["entrata"])).mean()),
                "peggiore_operazione": float(o["netto_conto"].min()), "peggiore_perdita_aperta_di_una_coppia": float(o["peggio_aperta"].min()),
                "quota_tempo_con_posizione": float(aperto[primo:].mean()), "settimane": int(len(serie[nome])),
                "per_anno": tb["per_anno"], "conta": r["conta"], "controlli": ctl, "a_caso": a_caso(D, ver, fin, r["ops"], cache),
                "fuori_esame": {"1-3 gennaio 2021": float((1 + m["giorni"].iloc[:3]).prod() - 1),
                                "30-31 dicembre 2024": float((1 + m["giorni"].iloc[-2:]).prod() - 1)}}
            riass[nome] = ris
        except Exception as err:
            registra(ID, nome, par, "1m", 0, {"errore": repr(err)[:300]}, "interrotta", seme=SEME)
            raise
    esame = asticella.esame(serie, list(serie), base=({}, []))["candidate"]
    for nome, ver in VERSIONI.items():
        v = esame[nome]["in_vigore"]
        ris = riass[nome]
        ris["esame"] = v
        misure_reg = {k: ris[k] for k in ("composto", "somma", "discesa_minuto", "sharpe_365", "sharpe_52", "spese_sul_conto", "funding_sul_conto")}
        misure_reg |= {"t": v.get("t"), "probabilita": v.get("probabilita"), "per_anno": v.get("per_anno")}
        registra(ID, nome, {"versione": nome, **ver, "gamba": 0.25, "commit_regole": "9b1d88b6"}, "1m", ris["entrate"], misure_reg,
                 str(v.get("esito")), seme=SEME)
    (FUORI / "riassunto.json").write_text(json.dumps(riass, indent=1, default=float))
    for nome, x in riass.items():
        v = x["esame"]
        print(nome, f"entrate {x['entrate']} composto {x['composto']:+.4f} somma {x['somma']:+.4f} discesa {x['discesa_minuto']:.4f} "
              f"Sh52 {x['sharpe_52']:.2f} t {v.get('t')} prob {v.get('probabilita')} {v.get('esito')}")
        print("  anni", {a: round(b, 4) for a, b in (v.get("per_anno") or {}).items()},
              "BTC/ETH", {a: (b["entrate_btc"], b["entrate_eth"]) for a, b in x["per_anno"].items()})


if __name__ == "__main__":
    calcola()
