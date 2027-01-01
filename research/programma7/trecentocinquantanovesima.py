"""Prova 359: vendere la moneta che Binance rende prendibile in prestito (regole: TRECENTOCINQUANTANOVESIMA.md, con «Chiuso prima del calcolo»).

    python3 -m research.programma7.trecentocinquantanovesima eventi      # elenco degli eventi e frasi da rileggere
    python3 -m research.programma7.trecentocinquantanovesima versioni    # tre versioni, esame, registro, controlli
    python3 -m research.programma7.trecentocinquantanovesima caso        # 200 estrazioni per versione, seme 359
Per il periodo chiuso, solo a prova aperta: lettori.apri(numero) e DAL/AL nuovi.
"""
from __future__ import annotations

import collections
import datetime as dt
import html
import json
import math
import re
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

from research.src import lettori as le
from research.src import vault

QUI = Path(__file__).resolve().parent / "risultati_trecentocinquantanovesima"
DAL = "2021-01-01"
AL = "2024-12-31"
SEME = 359
VERSIONI = {"A": 7, "B": 3, "C": 30}
QUOTA, POSTI = 0.10, 5
COMMISSIONE = 0.0005
PASSO_BTC = 0.001
# monete tolte dopo la rilettura a mano sul testo: {(moneta, giorno dell'annuncio "AAAA-MM-GG"): perché}
TOLTE: dict = {}


def giorno(testo: str) -> int:
    return (dt.date.fromisoformat(testo) - dt.date(1970, 1, 1)).days


def testo_giorno(g: int) -> str:
    return (dt.date(1970, 1, 1) + dt.timedelta(days=int(g))).isoformat()


# ---- gli eventi ----
ESCLUSE = r"remov|delist|tier|leverage|collateral|futures|portfolio"
SIGLA = r"\b[A-Z][A-Z0-9]{1,9}\b"


def passa(titolo: str, escluse: str) -> bool:
    return bool(re.search("margin", titolo, re.I) and not re.search(escluse, titolo, re.I) and re.search(r"\badds?\b|list", titolo, re.I))


def testo_sciolto(x: dict) -> str:
    return html.unescape(x["testo"]).replace("\xa0", " ")


def dal_titolo(titolo: str) -> set:
    out = set()
    for m in re.finditer(r"(?i:\badds?\b)(.*?)\b(?i:on|to|as)\b", titolo):
        out |= set(re.findall(r"\b[A-Z0-9]{2,10}\b", m.group(1)))
    return out


def nominate(x: dict) -> set:
    """Tutte le monete nominate (le tre vie scritte nelle regole): servono alla memoria."""
    t = testo_sciolto(x)
    out = set(re.findall(r"\b([A-Z0-9]{2,10})/(?:USDT|BTC|BUSD|BNB|USDC|FDUSD)\b", t)) | dal_titolo(x["titolo"])
    for m in re.finditer(r"(?i:borrowable asset(?:\(s\)|s)?)", t):
        out |= set(re.findall(SIGLA, t[m.end():m.end() + 200].split("Margin")[0]))
    return out


def dichiarate(x: dict) -> set:
    """Le monete che l'annuncio dichiara rese prendibili in prestito (chiuso prima del calcolo, punto 1)."""
    t = testo_sciolto(x)
    out = dal_titolo(x["titolo"])
    for frase in re.split(r"(?<=\.)\s+|\n", t):
        ms = list(re.finditer(r"(?i)borrowable|as (?:a )?new (?:isolated |cross )?(?:margin )?assets?\b", frase))
        if ms:
            out |= set(re.findall(SIGLA, re.sub(r"\b[A-Z0-9]+/[A-Z0-9]+\b", " ", frase[:ms[-1].start()])))
    m = re.search(r"(?i)New Borrowable Assets?(.*?)(?:New Collateral|Explore|New Trading|Notes|$)", t, re.S)
    if m and "|" in m.group(1):
        out |= set(re.findall(SIGLA, m.group(1)))
    return out


@lru_cache(maxsize=1)
def pannello() -> dict:
    p = dict(le.giornaliere())
    p["vive"] = np.isfinite(p["close"]) & (p["quote_volume"] > 0)
    p["col"] = {n: j for j, n in enumerate(p["simboli"])}
    return p


def scambia(j: int, g: int) -> bool:
    p = pannello()
    k = g - int(p["t0"])
    return 0 <= k < len(p["vive"]) and bool(p["vive"][k, j])


def contratto(moneta: str, d: int):
    """La colonna del perpetuo di una sigla con scambi a d-1 e d-8."""
    p = pannello()
    for base in (moneta, "1000" + moneta, "1000000" + moneta):
        for j, n in enumerate(p["simboli"]):
            if n.split("_prima_del_")[0] == base + "USDT" and scambia(j, d - 1) and scambia(j, d - 8):
                return n
    return None


def volume_mediano(col: str, d: int) -> float:
    p = pannello()
    k, j = d - int(p["t0"]), p["col"][col]
    v = p["quote_volume"][max(0, k - 30):k, j]
    return float(np.nanmedian(v)) if np.isfinite(v).any() else 0.0


def eventi(fino_ms: int | None = None, testi: list | None = None) -> list:
    testi = le.testi_annunci() if testi is None else testi
    viste, out = set(), []
    primo_h, ultimo_h = giorno(DAL) * 24, giorno(AL) * 24 + 23
    for x in testi:
        if fino_ms is not None and x["ms"] >= fino_ms:
            break
        if not passa(x["titolo"], r"remov|delist"):
            continue
        prese = dichiarate(x)
        tutte = prese | nominate(x)
        if passa(x["titolo"], ESCLUSE):
            d = x["ms"] // 86_400_000
            entra = -(-(x["ms"] + 3_600_000) // 3_600_000)
            for m in sorted(prese - viste - {"BTC"}):
                col = contratto(m, d)
                if col is None or not primo_h <= entra <= ultimo_h or (m, testo_giorno(d)) in TOLTE:
                    continue
                out.append(dict(moneta=m, col=col, d=d, ms=x["ms"], entra=int(entra), id=x["id"], titolo=x["titolo"], nominate=sorted(tutte),
                                volume=volume_mediano(col, d)))
        viste |= tutte
    return sorted(out, key=lambda e: (e["entra"], -e["volume"], e["moneta"]))


# ---- prezzi e funding ----
@lru_cache(maxsize=None)
def serie(col: str):
    """{ora: (apertura, massimo, minimo, chiusura)} delle sole ore con scambi, e l'elenco ordinato delle ore."""
    p = pannello()
    d = le.ore(col)
    ora = d.index.to_numpy()
    val = d[["open", "high", "low", "close"]].to_numpy()
    k = ora // 24 - int(p["t0"])
    j = p["col"][col]
    dentro = (k >= 0) & (k < len(p["vive"]))
    vivo = np.zeros(len(ora), bool)
    vivo[dentro] = p["vive"][k[dentro], j]
    vivo |= ~dentro & (ora // 24 < int(p["t0"]))
    mappa = {int(h): tuple(v) for h, v, s in zip(ora, val, vivo) if s and np.isfinite(v).all()}
    return mappa, np.array(sorted(mappa))


@lru_cache(maxsize=None)
def regolamenti(col: str) -> dict:
    """{ora: tasso} (più regolamenti nella stessa ora si sommano)."""
    out: dict = collections.defaultdict(float)
    try:
        f = le.funding(col)
    except le.DatoMancante:
        return {}
    for ts, tasso in zip(f["ts"].to_numpy(), f["tasso"].to_numpy()):
        out[int(round(ts / 60_000) // 60)] += float(tasso)
    return dict(out)


def prezzo_apertura(col: str, h: int) -> float:
    """Apertura dell'ora h; se non c'è, l'ultima chiusura con scambi."""
    m, ore = serie(col)
    if h in m:
        return m[h][0]
    i = np.searchsorted(ore, h) - 1
    return m[int(ore[i])][3] if i >= 0 else m[int(ore[0])][0]


def chiusura_al(col: str, h: int) -> float:
    """Ultima chiusura con scambi fino all'ora h compresa."""
    m, ore = serie(col)
    i = np.searchsorted(ore, h, side="right") - 1
    return m[int(ore[i])][3]


def scarto(col: str) -> float:
    return 0.0001 if col in ("BTCUSDT", "ETHUSDT", "SOLUSDT") else 0.0002


@lru_cache(maxsize=1)
def filtri() -> dict:
    return json.loads((vault.RADICE / "research" / "src" / "minimi_binance.json").read_text(encoding="utf-8"))["filtri"]


def in_giu(q: float, passo: float | None) -> float:
    return q if not passo else round(math.floor(q / passo + 1e-9) * passo, 10)


# ---- il conto ----
def simula(ev: list, giorni_tenuta: int, ritardo: int = 0, copertura: bool = True, pesca=None, peggiori: bool = False) -> dict:
    """Un conto da 1.000 USDT. `pesca(evento, aperte)` sostituisce la moneta (controllo a caso); `peggiori` percorre tutte le ore."""
    g0, g1 = giorno(DAL), giorno(AL)
    fine_h = (g1 + 1) * 24
    conto = 1000.0
    aperte: list = []
    btc = {"q": 0.0, "p": 0.0}
    operazioni: list = []
    conta = collections.Counter()
    tot = collections.Counter()
    coda = collections.deque(ev)
    giornaliero, giorni_peggio = [], []
    massimo = 1000.0
    discesa_peggio, giorno_peggio_disc = 0.0, None
    scoperto_max = 0.0

    def segna(pos, prezzo):
        nonlocal conto
        g = -pos["q"] * (prezzo - pos["p"])
        conto += g
        pos["lordo"] += g
        tot["lordo_monete"] += g
        pos["p"] = prezzo

    def segna_btc(prezzo):
        nonlocal conto
        if btc["q"]:
            g = btc["q"] * (prezzo - btc["p"])
            conto += g
            tot["lordo_btc"] += g
            ripartisci("lordo", g)
        btc["p"] = prezzo

    def ripartisci(voce, x, tra=None):
        tra = aperte if tra is None else tra
        s = sum(o["q"] * o["p"] for o in tra)
        if s > 0:
            for o in tra:
                o["btc_" + voce] += x * o["q"] * o["p"] / s

    def regola_funding(h):
        nonlocal conto
        for o in aperte:
            r = regolamenti(o["col"]).get(h)
            if r is not None and h > o["entra"] and scambiata(o["col"], h):
                f = o["q"] * prezzo_apertura(o["col"], h) * r
                conto += f
                o["funding"] += f
                tot["funding_monete"] += f
        if btc["q"]:
            r = regolamenti("BTCUSDT").get(h)
            if r is not None:
                f = -btc["q"] * prezzo_apertura("BTCUSDT", h) * r
                conto += f
                tot["funding_btc"] += f
                ripartisci("funding", f)

    def spesa(valore, col):
        nonlocal conto
        c, s = valore * COMMISSIONE, valore * scarto(col)
        conto -= c + s
        tot["commissioni"] += c
        tot["scarto"] += s
        return c + s

    def chiudi(o, h, prezzo, tipo):
        segna(o, prezzo)
        o["spese"] += spesa(o["q"] * prezzo, o["col"])
        o.update(esce=h, prezzo_uscita=prezzo, tipo=tipo)
        aperte.remove(o)
        operazioni.append(o)

    h = g0 * 24
    while h < fine_h:
        segna_btc(prezzo_apertura("BTCUSDT", h)) if btc["q"] else None
        for o in aperte:
            segna(o, prezzo_apertura(o["col"], h))
        if h % 24 != 0:                     # il regolamento di mezzanotte è già stato contato alla chiusura del giorno prima
            regola_funding(h)
        valore = conto                      # il conto prima delle spese di quest'ora
        cambiati: list = []
        # uscite
        for o in list(aperte):
            m, ore = serie(o["col"])
            if h >= o["fine"] and h in m:
                cambiati.append(o)
                chiudi(o, h, m[h][0], "tempo")
            elif h > ore[-1]:
                cambiati.append(o)
                chiudi(o, h, m[int(ore[-1])][3], "fine contratto")
        # entrate
        while coda and coda[0]["entra"] + ritardo <= h:
            e = coda.popleft()
            anno = dt.datetime.fromtimestamp((e["entra"] + ritardo) * 3600, dt.timezone.utc).year
            if len(aperte) >= POSTI:
                conta["saltati_posti"] += 1
                conta[f"saltati_posti_{anno}"] += 1
                continue
            col = e["col"] if pesca is None else pesca(e, {o["col"] for o in aperte})
            if col is None:
                conta["saltati_senza_moneta"] += 1
                continue
            m, _ = serie(col)
            if h not in m:
                conta["saltati_senza_candela"] += 1
                continue
            prezzo = m[h][0]
            somma = sum(o["q"] * o["p"] for o in aperte)
            nozionale = QUOTA * valore
            tetto = 0.5 * valore - somma if copertura else valore - somma
            if nozionale > tetto + 1e-9:
                nozionale = tetto
                conta["ridotti_tetto"] += 1
            f = filtri().get(col.split("_prima_del_")[0], {})
            q = in_giu(max(nozionale, 0) / prezzo, f.get("passo"))
            if q <= 0 or q * prezzo < f.get("valore_minimo", 5.0):
                conta["saltati_minimo"] += 1
                continue
            if copertura and somma + q * prezzo < PASSO_BTC * prezzo_apertura("BTCUSDT", h):
                conta["saltati_passo_btc"] += 1
                continue
            o = dict(moneta=col[:-4] if pesca else e["moneta"], col=col, q=q, p=prezzo, prezzo_entrata=prezzo, entra=h, evento=e,
                     fine=h + 24 * giorni_tenuta, anno=anno, lordo=0.0, spese=0.0, funding=0.0, btc_lordo=0.0, btc_spese=0.0, btc_funding=0.0,
                     conto_entrata=valore, peggio=prezzo)
            o["spese"] += spesa(q * prezzo, col)
            aperte.append(o)
            cambiati.append(o)
        # copertura
        if copertura and cambiati:
            pb = prezzo_apertura("BTCUSDT", h)
            if not btc["q"]:
                btc["p"] = pb
            obiettivo = in_giu(sum(o["q"] * o["p"] for o in aperte) / pb, PASSO_BTC)
            delta = obiettivo - btc["q"]
            if abs(delta) > 1e-9:
                if obiettivo > 0 and delta > 0 and delta * pb < 50:
                    conta["btc_sotto_minimo"] += 1
                else:
                    s = spesa(abs(delta) * pb, "BTCUSDT")
                    s_tot = sum(o["q"] * o["p"] for o in cambiati)
                    for o in cambiati:
                        o["btc_spese"] += s * o["q"] * o["p"] / s_tot
                    btc["q"] = round(obiettivo, 10)
            resto = (sum(o["q"] * o["p"] for o in aperte) - btc["q"] * pb) / conto
            scoperto_max = max(scoperto_max, abs(resto))
        # fine dei dati: tutto chiuso all'ultima chiusura
        ultima_ora = h == fine_h - 1
        # prezzi peggiori dell'ora (solo valutazione)
        if peggiori and (aperte or btc["q"]):
            v = conto
            for o in aperte:
                m, _ = serie(o["col"])
                alto = m[h][1] if h in m else o["p"]
                v -= o["q"] * (alto - o["p"])
                if h in m and h >= o["entra"]:
                    o["peggio"] = max(o["peggio"], alto)
            mb, _ = serie("BTCUSDT")
            if btc["q"] and h in mb:
                v += btc["q"] * (mb[h][2] - btc["p"])
            disc = 1 - v / massimo
            giorni_peggio.append((h // 24, v / (giornaliero[-1][1] if giornaliero else 1000.0) - 1))
            if disc > discesa_peggio:
                discesa_peggio, giorno_peggio_disc = disc, h // 24
        if ultima_ora or h % 24 == 23:
            if btc["q"]:
                segna_btc(chiusura_al("BTCUSDT", h))
            for o in aperte:
                segna(o, chiusura_al(o["col"], h))
            if not ultima_ora:
                regola_funding(h + 1)
            else:
                cambiati = list(aperte)
                for o in list(aperte):
                    chiudi(o, h + 1, o["p"], "fine dati")
                if btc["q"]:
                    s = spesa(btc["q"] * btc["p"], "BTCUSDT")
                    s_tot = sum(o["q"] * o["p"] for o in cambiati) or 1.0
                    for o in cambiati:
                        o["btc_spese"] += s * o["q"] * o["p"] / s_tot
                    btc["q"] = 0.0
            giornaliero.append((h // 24, conto))
            massimo = max(massimo, conto)
            if conto <= 0:
                conta["conto_a_zero"] += 1
                break
        # prossima ora da guardare
        if peggiori:
            h += 1
            continue
        prossima = (h // 24) * 24 + 23 if h % 24 != 23 else h + 1
        if coda:
            prossima = min(prossima, max(coda[0]["entra"] + ritardo, h + 1))
        for o in aperte:
            _, ore = serie(o["col"])
            i = np.searchsorted(ore, max(o["fine"], h + 1))
            prossima = min(prossima, int(ore[i]) if i < len(ore) else max(int(ore[-1]) + 1, h + 1))
        if btc["q"] or aperte:
            for col in [o["col"] for o in aperte] + (["BTCUSDT"] if btc["q"] else []):
                r = regolamenti(col)
                for k in range(h + 1, prossima):
                    if k in r:
                        prossima = k
                        break
        h = max(prossima, h + 1)

    for o in operazioni:
        o["netto"] = o["lordo"] - o["spese"] + o["funding"] + o["btc_lordo"] - o["btc_spese"] + o["btc_funding"]
    return dict(giornaliero=giornaliero, operazioni=operazioni, conta=conta, tot=tot, conto=conto, scoperto_max=scoperto_max,
                discesa_peggio=discesa_peggio, giorno_peggio=giorno_peggio_disc, peggio_per_giorno=giorni_peggio)


def scambiata(col: str, h: int) -> bool:
    """Senza scambi nessuno paga il funding."""
    return scambia(pannello()["col"][col], h // 24) or scambia(pannello()["col"][col], h // 24 - 1)


# ---- le misure ----
def rendimenti(r: dict) -> pd.Series:
    g = pd.Series(dict(r["giornaliero"]))
    return g / g.shift(1, fill_value=1000.0) - 1


def settimane(s: pd.Series) -> pd.Series:
    """Le settimane intere dal primo lunedì del periodo: prodotto dei giorni."""
    g0, g1 = int(s.index.min()), int(s.index.max())
    primo = g0 + (-(g0 + 3)) % 7
    return pd.Series({k: float(np.prod(1 + s.loc[k:k + 6].to_numpy()) - 1) for k in range(primo, g1 - 5, 7)})


def discesa(s: pd.Series) -> float:
    v = np.concatenate([[1.0], np.cumprod(1 + s.to_numpy())])
    return float(np.max(1 - v / np.maximum.accumulate(v)))


def sharpe(x: pd.Series, n: int) -> float:
    return float(x.mean() / x.std(ddof=1) * math.sqrt(n)) if x.std(ddof=1) > 0 else 0.0


def anno_di(g: int) -> int:
    return int(testo_giorno(g)[:4])


def misure(r: dict) -> dict:
    s = rendimenti(r)
    w = settimane(s)
    op = r["operazioni"]
    netti = [o["netto"] for o in op]
    vinte, perse = [x for x in netti if x > 0], [x for x in netti if x <= 0]
    per_anno = {}
    for a in sorted({anno_di(g) for g in s.index}):
        x = s[[anno_di(g) == a for g in s.index]]
        oa = [o for o in op if o["anno"] == a]
        per_anno[a] = dict(composto=float(np.prod(1 + x) - 1), somma=float(x.sum()),
                           somma_settimane=float(w[[anno_di(g) == a for g in w.index]].sum()), entrate=len(oa),
                           netto_operazioni=sum(o["netto"] for o in oa),
                           lordo=sum(o["lordo"] + o["btc_lordo"] for o in oa),
                           spese=sum(o["spese"] + o["btc_spese"] for o in oa),
                           funding=sum(o["funding"] + o["btc_funding"] for o in oa),
                           vinte=sum(o["netto"] > 0 for o in oa), discesa=discesa(x))
    t = r["tot"]
    senza_migliore = w.drop(w.idxmax()) if len(w) else w
    senza5 = s.copy()
    senza5[s.nlargest(5).index] = 0.0
    spese = t["commissioni"] + t["scarto"]
    return dict(
        operazioni=len(op), composto=float(np.prod(1 + s) - 1), somma_giorni=float(s.sum()), somma_settimane=float(w.sum()),
        conto_finale=r["conto"], discesa=discesa(s), sharpe_giorni=sharpe(s, 365), sharpe_settimane=sharpe(w, 52),
        lordo=t["lordo_monete"] + t["lordo_btc"], lordo_monete=t["lordo_monete"], lordo_btc=t["lordo_btc"],
        commissioni=t["commissioni"], scarto=t["scarto"], funding_monete=t["funding_monete"], funding_btc=t["funding_btc"],
        costo_medio=spese / len(op) if op else 0.0,
        durata_media_giorni=float(np.mean([(o["esce"] - o["entra"]) / 24 for o in op])) if op else 0.0,
        quota_vinte=len(vinte) / len(op) if op else 0.0, vincita_media=float(np.mean(vinte)) if vinte else 0.0,
        perdita_media=float(np.mean(perse)) if perse else 0.0, uscite=dict(collections.Counter(o["tipo"] for o in op)),
        composto_senza_settimana_migliore=float(np.prod(1 + senza_migliore) - 1),
        composto_senza_5_giorni=float(np.prod(1 + senza5) - 1),
        fuori_esame={testo_giorno(g): float(s[g]) for g in s.index if g < int(w.index.min()) or g > int(w.index.max()) + 6},
        contatori=dict(r["conta"]), scoperto_max=r["scoperto_max"], per_anno=per_anno)


def scrivi_operazioni(r: dict, nome: str) -> None:
    righe = [dict(giorno_uscita=(o["esce"] - 1) // 24 if o["tipo"] == "fine dati" else o["esce"] // 24, moneta=o["moneta"], contratto=o["col"], anno=o["anno"],
                  ora_entrata=o["entra"], ora_uscita=o["esce"], tipo=o["tipo"], prezzo_entrata=o["prezzo_entrata"], prezzo_uscita=o["prezzo_uscita"],
                  lordo=o["lordo"], spese=o["spese"], funding=o["funding"], btc_lordo=o["btc_lordo"], btc_spese=o["btc_spese"],
                  btc_funding=o["btc_funding"], netto=o["netto"], netto_sul_conto=o["netto"] / o["conto_entrata"],
                  rendimento_moneta=1 - o["prezzo_uscita"] / o["prezzo_entrata"],
                  peggio_moneta=1 - o["peggio"] / o["prezzo_entrata"]) for o in r["operazioni"]]
    pd.DataFrame(righe).sort_values(["giorno_uscita", "moneta"]).to_csv(QUI / f"operazioni_{nome}.csv", index=False)


def elenco() -> None:
    QUI.mkdir(exist_ok=True)
    ev = eventi()
    testi = {x["id"]: x for x in le.testi_annunci()}
    righe = []
    for e in ev:
        frasi = [f.strip() for f in re.split(r"(?<=\.)\s+|\n", testo_sciolto(testi[e["id"]])) if re.search(r"\b%s\b" % e["moneta"], f)]
        scelte = [f for f in frasi if re.search(r"(?i)borrowable|new (?:isolated |cross )?(?:margin )?asset", f)] or frasi or [""]
        righe.append(f"{testo_giorno(e['d'])} {e['moneta']} | {e['titolo'][:70]} | {scelte[0][:420]}")
    (QUI / "rilettura.txt").write_text("\n".join(righe), encoding="utf-8")
    pd.DataFrame([dict(giorno=e["d"], moneta=e["moneta"], contratto=e["col"], ora_entrata=e["entra"], id=e["id"], titolo=e["titolo"]) for e in ev]
                 ).to_csv(QUI / "eventi.csv", index=False)
    anni = collections.Counter(int(testo_giorno(e["entra"] // 24)[:4]) for e in ev)
    ist = collections.Counter(int(testo_giorno(ms // 86_400_000)[:4]) for ms in {e["ms"] for e in ev})
    print("annunci letti", len(testi), "eventi", len(ev), dict(sorted(anni.items())), "istanti", dict(sorted(ist.items())))


def controllo_futuro(ev: list) -> None:
    """Gli eventi fino a una data, rifatti senza gli annunci dopo, sono gli stessi."""
    for data in ("2022-01-01", "2023-07-01", "2024-03-01"):
        ms = giorno(data) * 86_400_000
        a = [(e["moneta"], e["col"], e["entra"]) for e in eventi(fino_ms=ms)]
        assert a == [(e["moneta"], e["col"], e["entra"]) for e in ev if e["ms"] < ms], data


def versioni() -> None:
    from research.programma6 import asticella
    from research.src import prove
    QUI.mkdir(exist_ok=True)
    ev = eventi()
    controllo_futuro(ev)
    serie_sett, mis, extra = {}, {}, {}
    for nome, gg in VERSIONI.items():
        r = simula(ev, gg)
        rp = simula(ev, gg, peggiori=True)
        assert abs(rp["conto"] - r["conto"]) < 1e-6, ("salto di ore e tutte le ore danno conti diversi", rp["conto"], r["conto"])
        for o, op in zip(r["operazioni"], rp["operazioni"]):
            o["peggio"] = op["peggio"]
        scrivi_operazioni(r, nome)
        s = rendimenti(r)
        s.rename("netto").rename_axis("giorno").to_csv(QUI / f"giorni_{nome}.csv")
        w = settimane(s)
        w.rename("netto").rename_axis("settimana").to_csv(QUI / f"settimane_{nome}.csv")
        serie_sett[nome] = w
        mis[nome] = misure(r)
        peggio = pd.DataFrame(rp["peggio_per_giorno"], columns=["giorno", "r"]).groupby("giorno")["r"].min().nsmallest(10)
        rit, senza = simula(ev, gg, ritardo=1), simula(ev, gg, copertura=False)
        extra[nome] = dict(discesa_prezzi_peggiori=rp["discesa_peggio"], giorno_discesa_peggiore=testo_giorno(rp["giorno_peggio"]),
                           giorni_peggiori={testo_giorno(g): float(v) for g, v in peggio.items()},
                           ritardo_un_ora=misure(rit), senza_copertura=misure(senza))
        for et, sim in (("ritardo", rit), ("senza_copertura", senza)):
            settimane(rendimenti(sim)).rename("netto").rename_axis("settimana").to_csv(QUI / f"controllo_{et}_{nome}.csv")
        op = pd.read_csv(QUI / f"operazioni_{nome}.csv")
        p = pannello()
        eta = []
        for o in r["operazioni"]:
            primo = int(np.flatnonzero(p["vive"][:, p["col"][o["col"]]])[0]) + int(p["t0"])
            eta.append(o["evento"]["d"] - 1 - primo)
        for et, scelti in (("giovani_meno_90", [o for o, a in zip(r["operazioni"], eta) if a < 90]),
                           ("altre", [o for o, a in zip(r["operazioni"], eta) if a >= 90])):
            extra[nome][et] = dict(operazioni=len(scelti), netto=sum(o["netto"] for o in scelti),
                                   netto_medio_sul_conto=float(np.mean([o["netto"] / o["conto_entrata"] for o in scelti])) if scelti else 0.0,
                                   vinte=sum(o["netto"] > 0 for o in scelti))
        extra[nome]["peggiori_operazioni"] = op.nsmallest(5, "netto_sul_conto")[["moneta", "giorno_uscita", "netto", "netto_sul_conto", "rendimento_moneta", "peggio_moneta"]].to_dict("records")
        extra[nome]["peggiori_intraoperazione"] = op.nsmallest(5, "peggio_moneta")[["moneta", "giorno_uscita", "peggio_moneta", "rendimento_moneta"]].to_dict("records")
    voto = asticella.esame(serie_sett, list(serie_sett), base=({}, []))["candidate"]
    esame = {n: voto[n]["in_vigore"] for n in serie_sett}
    (QUI / "misure.json").write_text(json.dumps(dict(esame=esame, versioni=mis, controlli=extra, eventi=len(ev)), indent=1, ensure_ascii=False, default=float), encoding="utf-8")
    for nome, gg in VERSIONI.items():
        m = mis[nome]
        prove.registra("359", nome, dict(uscita_giorni=gg, quota=QUOTA, posti=POSTI, copertura="BTC", dal=DAL, al=AL, eventi=len(ev)), "1h", m["operazioni"],
                       {k: round(float(m[k]), 6) for k in ("composto", "somma_settimane", "discesa", "sharpe_settimane", "commissioni", "scarto", "funding_monete", "funding_btc", "costo_medio")},
                       str(esame[nome].get("esito", esame[nome].get("verdetto", ""))), "principale A; uscita a tempo; eventi riletti sul testo", seme=SEME)
        print(nome, f"op {m['operazioni']} composto {m['composto']:+.4f} somma {m['somma_settimane']:+.4f} disc {m['discesa']:.4f} sh {m['sharpe_settimane']:.2f}",
              "anni", {a: round(v["composto"], 4) for a, v in m["per_anno"].items()})
        print("  esame", {k: (round(v, 3) if isinstance(v, float) else v) for k, v in esame[nome].items()})


def caso(n: int = 200) -> None:
    ev = eventi()
    p = pannello()
    t0 = int(p["t0"])

    @lru_cache(maxsize=None)
    def adatte(d: int) -> tuple:
        k = d - t0
        return tuple(c for j, c in enumerate(p["simboli"]) if p["vive"][k - 1, j] and p["vive"][k - 8, j] and c != "BTCUSDT")

    mis = json.loads((QUI / "misure.json").read_text(encoding="utf-8"))["versioni"]
    fuori = {}
    for nome, gg in VERSIONI.items():
        righe = []
        for i in range(n):
            rng = np.random.default_rng([SEME, i])

            def pesca(e, aperte, rng=rng):
                no = {m for x in e["nominate"] for m in (x + "USDT", "1000" + x + "USDT", "1000000" + x + "USDT")}
                scelta = [c for c in adatte(e["d"]) if c.split("_prima_del_")[0] not in no and c not in aperte]
                while scelta:
                    c = scelta.pop(int(rng.integers(len(scelta))))
                    try:
                        serie(c)
                        return c
                    except le.DatoMancante:
                        continue
                return None

            r = simula(ev, gg, pesca=pesca)
            s = rendimenti(r)
            w = settimane(s)
            op = r["operazioni"]
            righe.append(dict(estrazione=i, composto=float(np.prod(1 + s) - 1), somma_settimane=float(w.sum()), sharpe=sharpe(w, 52),
                              netto_medio=float(np.mean([o["netto"] / o["conto_entrata"] for o in op])), operazioni=len(op)))
            if i % 50 == 49:
                print(nome, i + 1, flush=True)
        d = pd.DataFrame(righe)
        d.to_csv(QUI / f"caso_{nome}.csv", index=False)
        m = mis[nome]
        fuori[nome] = dict(mediana_composto=float(d.composto.median()), p05=float(d.composto.quantile(0.05)), p95=float(d.composto.quantile(0.95)),
                           quota_estrazioni_sotto_la_strategia=float((d.composto < m["composto"]).mean()), mediana_somma=float(d.somma_settimane.median()),
                           quota_sotto_somma=float((d.somma_settimane < m["somma_settimane"]).mean()), mediana_sharpe=float(d.sharpe.median()),
                           quota_sotto_sharpe=float((d.sharpe < m["sharpe_settimane"]).mean()), operazioni_medie=float(d.operazioni.mean()))
    (QUI / "caso.json").write_text(json.dumps(fuori, indent=1), encoding="utf-8")
    for k, v in fuori.items():
        print(k, {a: round(b, 4) for a, b in v.items()})


if __name__ == "__main__":
    {"eventi": elenco, "versioni": versioni, "caso": caso}[sys.argv[1]]()
