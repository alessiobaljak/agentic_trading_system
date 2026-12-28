"""Prova 291, FT (DUECENTONOVANTUNESIMA.md): la regola di F5 sui perpetui di Binance che non sono monete (azioni, fondi, indici,
materie prime, valute). Una variante sola, solo in avanti dalle decisioni di lunedi' 28 dicembre 2026. Solo a tavolino: nessun ordine.

Un giro fa due cose: (1) calcola le settimane chiuse delle decisioni gia' salvate; (2) salva la decisione dei lunedi' che mancano.
Una decisione salvata non si riscrive mai e usa solo dati di prima di lunedi' 00:00 UTC (candele fino alla domenica, funding fino
al pagamento delle 00:00 compreso).

Fonti: candele dai file giornalieri di data.binance.vision (se uno manca il programma lo nomina e si ferma); exchangeInfo,
tasso di interesse (premiumIndex), intervalli (fundingInfo) e funding dei pagamenti da www.binance.com, come
`programma6/funding_api.py` (i file del funding sull'archivio escono solo a mese finito).

Uso:
  python3 -m research.programma7.duecentonovantunesima                      il giro del lunedi' (dopo le 13:00 UTC)
  python3 -m research.programma7.duecentonovantunesima --controlli          i controlli di dati (sezione 4), senza rendimenti
  python3 -m research.programma7.duecentonovantunesima --secco 2026-12-21   prova a secco: solo quanti per lato e peso massimo
"""
from __future__ import annotations

import argparse
import datetime as dt
import io
import json
import math
import sys
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

from bot.portafoglio.f5 import tetto_per_moneta
from research.programma6 import funding_api
from research.programma6 import ottava as ot
from research.programma6 import terza as te
from research.programma6 import ventiquattresima as vq
from research.src import prove

QUI = Path(__file__).parent
RIS = QUI / "risultati_duecentonovantunesima"
RAPPORTO = QUI / "RISULTATI_DUECENTONOVANTUNESIMA.md"
CACHE = QUI.parent / "data" / "p291"                       # fuori da git
F5_PAPER = QUI.parent / "programma6" / "paper" / "paper.json"
ID_PROVA = "duecentonovantunesima"

PRIMO_LUNEDI = dt.date(2026, 12, 28)
ESECUZIONE_ORA = 15
ESPOSIZIONE, TETTO = 1.5, 0.30                             # ogni lato al 150%, al massimo 30% del conto per contratto
VOLUME_MIN, VITA_MIN, GIORNI = 5e6, 30, 30
COMMISSIONE, SCARTO, SCARTO_ACCANTO = 0.0005, 0.0002, 0.0010
QUOTA_BASE_MAX = 0.60
SETTIMANE_MIN = 26
SALTO, SALTO_SETTIMANA = 0.20, 0.40                        # oltre, serve una riga in adeguamenti.json
METALLI = {"XAUUSDT", "XAGUSDT", "XPTUSDT", "XPDUSDT", "COPPERUSDT"}
ENERGIA = {"CLUSDT", "BZUSDT", "NATGASUSDT"}

VISION = "https://data.binance.vision/data/futures/um/daily/klines"
API = "https://www.binance.com/fapi/v1/"
UTC = dt.timezone.utc


class Ferma(RuntimeError):
    """La misura si ferma: manca un file o un dato. Non si salva niente di parziale."""


def ms(giorno: dt.date, ora: int = 0) -> int:
    return int(dt.datetime(giorno.year, giorno.month, giorno.day, ora, tzinfo=UTC).timestamp() * 1000)


def adesso() -> dt.datetime:
    return dt.datetime.now(UTC)


# --------------------------------------------------------------------------- la rete

class Fonte:
    """Tutto quello che viene dalla rete (nei test si sostituisce)."""

    def __init__(self):
        import requests
        from requests.adapters import HTTPAdapter
        from urllib3.util.retry import Retry
        self.s = requests.Session()
        riprova = Retry(total=5, backoff_factor=1, status_forcelist=(500, 502, 503, 504), raise_on_status=False)
        self.s.mount("https://", HTTPAdapter(max_retries=riprova, pool_maxsize=16))
        self._info = None

    def _json(self, nome: str):
        r = self.s.get(API + nome, headers=funding_api.TESTATA, timeout=60)
        if r.status_code != 200:
            raise Ferma(f"{API}{nome} risponde {r.status_code}")
        return r.json()

    def contratti(self) -> dict:
        """{simbolo: tipo, stato, data di quotazione, tasso di interesse, intervallo del funding}."""
        if self._info is None:
            info = self._json("exchangeInfo")["symbols"]
            tasso = {x["symbol"]: x.get("interestRate") for x in self._json("premiumIndex")}
            ore = {x["symbol"]: x.get("fundingIntervalHours") for x in self._json("fundingInfo")}
            if len(info) < 300:
                raise Ferma(f"exchangeInfo con {len(info)} simboli: risposta sospetta")
            self._info = {x["symbol"]: {
                "contractType": x.get("contractType"), "underlyingType": x.get("underlyingType"),
                "underlyingSubType": x.get("underlyingSubType") or [], "status": x.get("status"),
                "onboardDate": int(x.get("onboardDate") or 0), "quoteAsset": x.get("quoteAsset"),
                "interestRate": None if tasso.get(x["symbol"]) in (None, "") else float(tasso[x["symbol"]]),
                "intervallo": ore.get(x["symbol"]) or 8} for x in info}
        return self._info

    def candele(self, simbolo: str, tf: str, giorno: dt.date) -> pd.DataFrame | None:
        """Le candele di un giorno dal file dell'archivio; None se il file non c'e' (404)."""
        nome = f"{simbolo}-{tf}-{giorno.isoformat()}.zip"
        f = CACHE / tf / simbolo / nome
        if f.exists():
            dati = f.read_bytes()
        else:
            r = self.s.get(f"{VISION}/{simbolo}/{tf}/{nome}", timeout=60)
            if r.status_code == 404:
                return None
            if r.status_code != 200:
                raise Ferma(f"{nome}: l'archivio risponde {r.status_code}")
            dati = r.content
            f.parent.mkdir(parents=True, exist_ok=True)
            tmp = f.with_suffix(".tmp")
            tmp.write_bytes(dati)
            tmp.replace(f)
        with zipfile.ZipFile(io.BytesIO(dati)) as z:
            righe = [x.split(",") for x in z.read(z.namelist()[0]).decode().splitlines() if x[:1].isdigit()]
        return pd.DataFrame([(int(x[0]), float(x[1]), float(x[4]), float(x[7])) for x in righe],
                            columns=["ts", "open", "close", "quote_volume"])

    def funding(self, simbolo: str, da_ms: int, a_ms: int) -> pd.DataFrame:
        """I pagamenti con da_ms <= ora <= a_ms (colonne ts, tasso)."""
        import time
        time.sleep(funding_api.PAUSA)
        righe, fino = funding_api.scarica_moneta(simbolo, da_ms, a_ms + funding_api.MARGINE_MS)
        if fino is None:
            raise Ferma(f"funding di {simbolo} non scaricato")
        out = pd.DataFrame({"ts": [int(x["fundingTime"]) for x in righe], "tasso": [float(x["fundingRate"]) for x in righe]})
        return out[out["ts"] <= a_ms + 60_000]


# --------------------------------------------------------------------------- la decisione

def ammissibile(simbolo: str, t: dict) -> bool:
    """Perpetuo in USDT che non e' una moneta e segue un prezzo pubblico, in contrattazione (tipi ufficiali di Binance)."""
    sotto = t.get("underlyingSubType") or []
    return (t.get("quoteAsset") == "USDT" and t.get("status") == "TRADING"
            and t.get("contractType") in ("PERPETUAL", "TRADIFI_PERPETUAL")
            and ("TradFi" in sotto or t.get("underlyingType") != "COIN")
            and t.get("underlyingType") != "PREMARKET" and "Pre-IPO" not in sotto and "Crypto" not in sotto)


def categoria(simbolo: str, t: dict) -> str:
    tipo = t.get("underlyingType")
    if tipo == "COMMODITY":
        return "metalli" if simbolo in METALLI else "energia" if simbolo in ENERGIA else "altre materie prime"
    if tipo and tipo.endswith("EQUITY"):
        return "azioni e fondi"
    return {"FX": "valute", "INDEX": "indici"}.get(tipo, "altro")


def universo(lunedi: dt.date, contratti: dict, fonte) -> tuple:
    """Universo del lunedi' con solo dati di prima di lunedi' 00:00. Restituisce ({simbolo: misure}, conto degli esclusi)."""
    limite = ms(lunedi) - VITA_MIN * 86_400_000
    esclusi = {"giovani": 0, "volume basso": 0, "domenica senza scambi": 0, "volatilita' mancante": 0}
    cand = []
    for s, t in sorted(contratti.items()):
        if ammissibile(s, t):
            if 0 < t["onboardDate"] <= limite:
                cand.append(s)
            else:
                esclusi["giovani"] += 1
    giorni = [lunedi - dt.timedelta(days=k) for k in range(31, 0, -1)]           # fino alla domenica, mai oltre

    def scarica(s):
        nato = dt.datetime.fromtimestamp(contratti[s]["onboardDate"] / 1000, UTC).date()
        out = {}
        for g in giorni:
            if g >= nato:
                d = fonte.candele(s, "1d", g)
                out[g] = None if d is None else d[d["ts"] < ms(lunedi)]
        return s, out

    with ThreadPoolExecutor(12) as ex:
        dati = dict(ex.map(scarica, cand))
    mancanti = [f"{s}-1d-{g}" for s, d in dati.items() for g, x in d.items() if x is None or len(x) == 0]
    if mancanti:
        raise Ferma(f"mancano {len(mancanti)} file di candele (i file del giorno D escono fra le 08:30 e le 12:20 UTC di D+1): "
                    + ", ".join(mancanti[:8]))
    simboli = list(cand)
    C = np.full((len(giorni), len(simboli)), np.nan)
    V = np.full((len(giorni), len(simboli)), np.nan)
    for j, s in enumerate(simboli):
        for i, g in enumerate(giorni):
            if g in dati[s]:
                C[i, j], V[i, j] = dati[s][g]["close"].iloc[-1], dati[s][g]["quote_volume"].iloc[-1]
    sig = ot.sigma_30({"close": C}, np.array([len(giorni)]))[0] if simboli else np.array([])
    out = {}
    for j, s in enumerate(simboli):
        med = float(np.nanmedian(V[-GIORNI:, j]))
        if not np.nan_to_num(V[-1, j]) > 0:
            esclusi["domenica senza scambi"] += 1
        elif med < VOLUME_MIN:
            esclusi["volume basso"] += 1
        elif not sig[j] > 0:
            esclusi["volatilita' mancante"] += 1
        else:
            out[s] = {"sigma": float(sig[j]), "volume_mediano": med}
    return out, esclusi


def senza_dividendi(f: pd.DataFrame) -> pd.DataFrame:
    """I pagamenti che contano per il segnale (correzione del 28 dicembre 2026, prima della partenza). Binance paga i dividendi come un funding in
    piu', nella stessa ora di uno normale: con due pagamenti nella stessa ora il piu' grande in valore assoluto e' il dividendo e non entra."""
    ora = f["ts"] // 3_600_000
    grande = f["tasso"].abs().groupby(ora).transform("idxmax")
    return f[~(ora.duplicated(keep=False) & (f.index == grande))]


def segnale_funding(lunedi: dt.date, ammessi: dict, contratti: dict, fonte) -> None:
    """Aggiunge a ogni ammesso la somma dei pagamenti in (lunedi' - 7 giorni 00:00, lunedi' 00:00]."""
    da, a = ms(lunedi - dt.timedelta(days=7)), ms(lunedi)
    for s, m in ammessi.items():
        f = fonte.funding(s, da, a)
        f = f[(f["ts"] >= da + 60_000) & (f["ts"] <= a + 60_000)]                # i pagamenti hanno qualche ms di ritardo
        if not len(f) or f["ts"].max() < a - 60_000:
            raise Ferma(f"funding di {s}: manca il pagamento di {lunedi} 00:00 UTC")
        tutti, f = f, senza_dividendi(f.reset_index(drop=True))
        dividendo = round(float(tutti["tasso"].sum() - f["tasso"].sum()), 12)
        t = contratti[s]
        base = None if t["interestRate"] is None else t["interestRate"]
        somma = round(float(f["tasso"].sum()), 12)
        m.update({"funding7": somma, "dividendi7": dividendo, "pagamenti": int(len(f)), "underlyingType": t["underlyingType"],
                  "underlyingSubType": t["underlyingSubType"], "tasso_interesse": t["interestRate"],
                  "intervallo_ore": t["intervallo"], "categoria": categoria(s, t),
                  "zero_o_base": bool(somma == 0 or (base is not None and somma == round(base * len(f), 12)))})


def pesi(precedenti: list, ammessi: dict) -> tuple:
    """La banda di F5 portata avanti sulle decisioni salvate (`ventiquattresima.pesi_banda`), poi 150% per lato e tetto 30%.
    Restituisce (pesi in frazione del conto, contanti per lato)."""
    righe = [d["ammessi"] for d in precedenti] + [ammessi]
    nomi = sorted(set().union(*righe))
    if not nomi:
        return {}, {"comprato": 0.0, "venduto": 0.0}
    ct = np.full((len(righe), len(nomi)), np.nan)
    sig = np.full_like(ct, np.nan)
    U = np.zeros(ct.shape, bool)
    for k, r in enumerate(righe):
        for s, m in r.items():
            j = nomi.index(s)
            U[k, j], ct[k, j], sig[k, j] = True, -m["funding7"], m["sigma"]
    W = vq.pesi_banda(ct, U, sig)[-1]
    w5 = {nomi[j]: float(W[j]) for j in np.flatnonzero(W)}                        # ogni lato somma 1
    w5, contanti = tetto_per_moneta(w5, TETTO, ESPOSIZIONE)
    return {s: v * ESPOSIZIONE for s, v in w5.items()}, contanti


def festivo_usa(g: dt.date) -> bool:
    """Lunedi' di chiusura della borsa americana (solo per segnarlo)."""
    primo, ultimo = (g.day - 1) // 7, (g + dt.timedelta(days=7)).month != g.month
    if (g.month, primo) in ((1, 2), (2, 2), (9, 0)) or (g.month == 5 and ultimo):
        return True
    return any(g == f or (f.weekday() == 6 and g == f + dt.timedelta(days=1))
               for f in (dt.date(g.year, 1, 1), dt.date(g.year, 6, 19), dt.date(g.year, 7, 4), dt.date(g.year, 12, 25)))


def costruisci(lunedi: dt.date, precedenti: list, fonte, ora: dt.datetime) -> dict:
    """La decisione di un lunedi' (non la salva)."""
    contratti = fonte.contratti()
    ammessi, esclusi = universo(lunedi, contratti, fonte)
    segnale_funding(lunedi, ammessi, contratti, fonte)
    w, contanti = pesi(precedenti, ammessi)
    quota = float(np.mean([m["zero_o_base"] for m in ammessi.values()])) if ammessi else 0.0
    return {"lunedi": lunedi.isoformat(), "salvata_utc": ora.strftime("%Y-%m-%d %H:%M:%S"), "commit": prove._commit(),
            "in_ritardo": bool(ora.timestamp() * 1000 > ms(lunedi, ESECUZIONE_ORA)), "borsa_usa_chiusa": festivo_usa(lunedi),
            "n_ammessi": len(ammessi), "in_contanti": len(ammessi) < te.MIN_MONETE, "quota_zero_o_base": quota,
            "esclusi": esclusi, "pesi": dict(sorted(w.items())), "contanti": contanti, "ammessi": ammessi}


def riassunto(d: dict) -> str:
    w = d["pesi"].values()
    return (f"lunedi' {d['lunedi']}: ammessi {d['n_ammessi']}; comprati {sum(x > 0 for x in w)}, venduti {sum(x < 0 for x in w)}; "
            f"peso massimo {max((abs(x) for x in w), default=0):.1%} del conto; zero o base {d['quota_zero_o_base']:.0%}")


def leggi_decisioni(ris: Path = RIS) -> list:
    return [json.loads(f.read_text(encoding="utf-8")) for f in sorted((ris / "decisioni").glob("*.json"))]


def salva_nuovo(f: Path, dati: dict) -> None:
    """Scrive solo se il file non c'e' (modo «x»): quello che e' salvato non si riscrive."""
    f.parent.mkdir(parents=True, exist_ok=True)
    with f.open("x", encoding="utf-8") as fh:
        json.dump(dati, fh, ensure_ascii=False, indent=1, sort_keys=True)


def lunedi_da_decidere(decisioni: list, ora: dt.datetime) -> list:
    """I lunedi' senza decisione, dal 28 dicembre a quello della settimana di adesso (dalle 00:10 UTC)."""
    fatti = {d["lunedi"] for d in decisioni}
    out, g = [], PRIMO_LUNEDI
    while ms(g) + 600_000 <= ora.timestamp() * 1000:
        if g.isoformat() not in fatti:
            out.append(g)
        g += dt.timedelta(days=7)
    return out


def decidi(fonte, ora: dt.datetime, ris: Path = RIS, log=print) -> None:
    for lun in lunedi_da_decidere(leggi_decisioni(ris), ora):
        prima = [d for d in leggi_decisioni(ris) if d["lunedi"] < lun.isoformat()]
        d = costruisci(lun, prima, fonte, ora)
        partita = any(not x["in_contanti"] for x in prima)
        # controllo 2 della sezione 4: solo prima della partenza
        if not partita and not d["in_contanti"] and d["quota_zero_o_base"] > QUOTA_BASE_MAX:
            salva_nuovo(ris / "fermata.json", d)
            raise Ferma(f"classifica vuota: {d['quota_zero_o_base']:.0%} dei contratti con funding zero o di base (sopra il 60%):"
                        " la prova si ferma")
        salva_nuovo(ris / "decisioni" / f"{d['lunedi']}.json", d)
        log("salvata " + riassunto(d) + (" (IN RITARDO)" if d["in_ritardo"] else ""))


# --------------------------------------------------------------------------- le settimane chiuse

def settimana(d: dict, tenuti: list, fonte, adeguamenti: list, ora: dt.datetime) -> dict | None:
    """Rendimento del prezzo e funding di ogni contratto da lunedi' 15:00 al lunedi' dopo 15:00; None se non e' ancora chiusa."""
    lun = dt.date.fromisoformat(d["lunedi"])
    inizio, fine = ms(lun, ESECUZIONE_ORA), ms(lun + dt.timedelta(days=7), ESECUZIONE_ORA)
    if ora.timestamp() * 1000 < fine + 3_600_000:
        return None
    if tenuti and fonte.candele("XAUUSDT", "1h", lun + dt.timedelta(days=7)) is None:
        print(f"settimana del {lun}: il file delle ore di {lun + dt.timedelta(days=7)} non e' ancora uscito", flush=True)
        return None
    contratti = fonte.contratti()
    R, F, chiusi, note = {}, {}, [], []
    for s in tenuti:
        vivo = contratti.get(s, {}).get("status") == "TRADING"
        parti = []
        for k in range(8):
            g = lun + dt.timedelta(days=k)
            x = fonte.candele(s, "1h", g)
            if x is None:
                if vivo:
                    raise Ferma(f"manca il file {s}-1h-{g}.zip")
                break
            parti.append(x)
        h = pd.concat(parti, ignore_index=True) if parti else pd.DataFrame(columns=["ts", "open", "close"])
        h = h[(h["ts"] >= inizio) & (h["ts"] <= fine)].sort_values("ts")
        if not len(h) or h["ts"].iloc[0] != inizio:
            raise Ferma(f"{s}: manca la candela delle {ESECUZIONE_ORA}:00 di {lun}")
        righe = [a for a in adeguamenti if a["simbolo"] == s and inizio < ms_iso(a["ora_utc"]) <= fine]
        confermato = any(a.get("nessuno") for a in righe)
        taglio = min((ms_iso(a["ora_utc"]) for a in righe if not a.get("nessuno")), default=None)
        if taglio is not None:
            h = h[h["ts"] < taglio]
            uscita, ultimo = float(h["close"].iloc[-1]), taglio - 1
            chiusi.append(s)
            note.append(f"{s} chiuso prima dell'adeguamento")
        elif h["ts"].iloc[-1] == fine:
            uscita, ultimo = float(h["open"].iloc[-1]), fine
        else:
            if vivo:
                raise Ferma(f"{s}: manca la candela delle {ESECUZIONE_ORA}:00 alla fine della settimana del {lun}")
            uscita, ultimo = float(h["close"].iloc[-1]), int(h["ts"].iloc[-1]) + 3_600_000
            chiusi.append(s)
            note.append(f"{s} chiuso dal listino")
        r = uscita / float(h["open"].iloc[0]) - 1
        corpo = h[h["ts"] < fine]
        salti = np.abs(corpo["open"].to_numpy()[1:] / corpo["close"].to_numpy()[:-1] - 1)
        if not confermato and taglio is None and (abs(r) > SALTO_SETTIMANA or (len(salti) and salti.max() > SALTO)):
            raise Ferma(f"{s}, settimana del {lun}: salto di prezzo grande. Controllare gli annunci di Binance e scrivere in "
                        f"{RIS.name}/adeguamenti.json una riga con simbolo, ora_utc e, se non e' un adeguamento, \"nessuno\": true")
        f = fonte.funding(s, inizio, ultimo)
        f = f[(f["ts"] > inizio + 60_000) & (f["ts"] <= ultimo + 60_000)]
        if vivo and taglio is None and (not len(f) or f["ts"].max() < ultimo - 9 * 3_600_000):
            raise Ferma(f"funding di {s} incompleto per la settimana del {lun}")
        R[s], F[s] = float(r), float(f["tasso"].sum())
    return {"lunedi": d["lunedi"], "R": R, "F": F, "chiusi": chiusi, "note": note}


def ms_iso(testo: str) -> int:
    return int(dt.datetime.strptime(testo, "%Y-%m-%d %H:%M").replace(tzinfo=UTC).timestamp() * 1000)


def conto(decisioni: list, dati: list, scarto: float) -> tuple:
    """Come `terza.conto` (spese sul giro con i pesi che derivano col prezzo, funding, netto); in piu' una posizione chiusa a meta'
    settimana paga la chiusura subito. Restituisce (settimane, contributo per simbolo)."""
    costo = COMMISSIONE + scarto
    deriva: dict = {}
    righe, contributi = [], {}
    for d, q in zip(decisioni, dati):
        x = d["pesi"]
        nomi = sorted(set(x) | set(deriva))
        giro = {s: abs(x.get(s, 0.0) - deriva.get(s, 0.0)) for s in nomi}
        lordo = {s: w * q["R"][s] for s, w in x.items()}
        fund = {s: w * q["F"][s] for s, w in x.items()}
        chiusura = {s: abs(x[s] * (1 + q["R"][s])) for s in q["chiusi"] if s in x}
        spese = {s: (giro[s] + chiusura.get(s, 0.0)) * costo for s in nomi}
        netto = sum(lordo.values()) - sum(spese.values()) - sum(fund.values())
        righe.append({"lunedi": d["lunedi"], "lordo": sum(lordo.values()), "funding": sum(fund.values()),
                      "spese": sum(spese.values()), "netto": netto, "lunghi": sum(w > 0 for w in x.values()),
                      "corti": sum(w < 0 for w in x.values()), "peso_massimo": max((abs(w) for w in x.values()), default=0.0)})
        for s in nomi:
            contributi[s] = contributi.get(s, 0.0) + lordo.get(s, 0.0) - fund.get(s, 0.0) - spese[s]
        deriva = {s: w * (1 + q["R"][s]) / (1 + netto) for s, w in x.items() if s not in q["chiusi"] and 1 + netto > 0}
    return pd.DataFrame(righe), contributi


def misure(df: pd.DataFrame, f5: dict) -> dict:
    x = df["netto"].to_numpy(float)
    eq = np.cumprod(1 + x)
    pf = (df["lordo"] - df["funding"]).to_numpy(float)
    senza = np.argsort(pf)[:-3] if len(pf) > 3 else np.array([], int)
    comuni = [(n, f5[g]) for g, n in zip(df["lunedi"], x) if g in f5]
    corr = float(np.corrcoef(*np.array(comuni).T)[0, 1]) if len(comuni) > 2 else None
    sd = x.std(ddof=1) if len(x) > 1 else 0.0
    return {"settimane": int(len(x)), "netto_totale": float(eq[-1] - 1), "netto_annuo": float(x.mean() * 52),
            "prezzo_annuo": float(df["lordo"].mean() * 52), "funding_annuo": float(-df["funding"].mean() * 52),
            "spese_annue": float(df["spese"].mean() * 52), "sharpe": float(x.mean() / sd * math.sqrt(52)) if sd > 0 else None,
            "discesa": float(min(0.0, (eq / np.maximum.accumulate(np.maximum(eq, 1.0)) - 1).min())),
            "settimane_positive": int((x > 0).sum()), "prezzo_piu_funding_senza_3_migliori": float(pf[senza].sum()),
            "netto_senza_3_migliori": float(np.sort(x)[:-3].sum()), "correlazione_f5": corr, "settimane_con_f5": len(comuni),
            "comprati_medi": float(df["lunghi"].mean()), "venduti_medi": float(df["corti"].mean()),
            "peso_massimo": float(df["peso_massimo"].max())}


def risultati(fonte, ora: dt.datetime, ris: Path = RIS, rapporto: Path = RAPPORTO, cartella_prove: Path = prove.CARTELLA,
              log=print) -> dict | None:
    """Calcola le settimane chiuse; scrive rapporto e registro solo se ce n'e' almeno una."""
    decisioni = leggi_decisioni(ris)
    partenza = next((i for i, d in enumerate(decisioni) if not d["in_contanti"]), None)
    if partenza is None:
        return None
    decisioni = decisioni[partenza:]
    fa = ris / "adeguamenti.json"
    adeguamenti = json.loads(fa.read_text(encoding="utf-8")) if fa.exists() else []
    chiuse, dati, prima = [], [], []
    for d in decisioni:
        if chiuse and dt.date.fromisoformat(d["lunedi"]) != dt.date.fromisoformat(chiuse[-1]["lunedi"]) + dt.timedelta(days=7):
            raise Ferma(f"manca la decisione prima di {d['lunedi']}")
        f = ris / "dati_settimane" / f"{d['lunedi']}.json"            # prezzi e funding usati, fissati alla prima volta
        if f.exists():
            q = json.loads(f.read_text(encoding="utf-8"))
        else:
            q = settimana(d, sorted(d["pesi"]), fonte, adeguamenti, ora)
            if q is None:
                break
            salva_nuovo(f, q)
        chiuse.append(d)
        dati.append(q)
    if not chiuse:
        return None
    df, contributi = conto(chiuse, dati, SCARTO)
    df2, _ = conto(chiuse, dati, SCARTO_ACCANTO)
    df["netto_scarto_010"] = df2["netto"]
    df.to_csv(ris / "netto_ft.csv", index=False)
    f5 = {}
    if F5_PAPER.exists():
        f5 = json.loads(F5_PAPER.read_text(encoding="utf-8"))["candidate"]["F5"]["settimane"]
    m = misure(df, f5)
    cat = {s: v["categoria"] for d in chiuse for s, v in d["ammessi"].items()}
    quote = {}
    for s, v in contributi.items():
        quote[cat.get(s, "altro")] = quote.get(cat.get(s, "altro"), 0.0) + v
    m["netto_annuo_scarto_010"] = float(df2["netto"].mean() * 52)
    m["contributo_per_categoria"] = quote
    chiusa = m["settimane"] >= SETTIMANE_MIN and m["netto_totale"] < 0
    esito = "chiusa: netto negativo dopo 26 settimane" if chiusa else "in corso"
    scrivi_rapporto(rapporto, m, df, chiuse, dati, esito)
    reg = cartella_prove / f"{ID_PROVA}.csv"
    gia = reg.exists() and any(f",{ID_PROVA},FT," in r and f"fino al {chiuse[-1]['lunedi']}" in r
                               for r in reg.read_text(encoding="utf-8").splitlines())
    if not gia:
        prove.registra(ID_PROVA, "FT", parametri(), "settimanale", m["settimane"], m, esito,
                       f"solo in avanti, fino al {chiuse[-1]['lunedi']}", cartella=cartella_prove)
    log(f"settimane chiuse {m['settimane']}: netto totale {m['netto_totale']:+.2%}, discesa {m['discesa']:.2%}; {esito}")
    return m


def parametri() -> dict:
    return {"segnale": "-funding 7 giorni", "entra": vq.ENTRA, "resta": vq.RESTA, "lato": ESPOSIZIONE, "tetto": TETTO,
            "ora_utc": ESECUZIONE_ORA, "volume_min": VOLUME_MIN, "vita_giorni": VITA_MIN, "commissione": COMMISSIONE,
            "scarto": SCARTO, "scarto_accanto": SCARTO_ACCANTO}


def scrivi_rapporto(f: Path, m: dict, df: pd.DataFrame, decisioni: list, dati: list, esito: str) -> None:
    pc = lambda v: "non calcolabile" if v is None else f"{v:+.2%}"
    num = lambda v: "non calcolabile" if v is None else f"{v:.2f}"
    ritardo = [d["lunedi"] for d in decisioni if d["in_ritardo"]]
    feste = [d["lunedi"] for d in decisioni if d["borsa_usa_chiusa"]]
    note = [f"{q['lunedi']}: {n}" for q in dati for n in q["note"]]
    t = [
        "# Prova 291 — FT, la regola di F5 sui perpetui che non sono monete", "", "### Riepilogo",
        f"Esito: **{esito}**. Settimane chiuse: {m['settimane']} (l'esame ne chiede almeno 26).", "",
        "### La prova come è scritta", "Vedi `DUECENTONOVANTUNESIMA.md`, sezione 3 (congelata). Scala: settimanale, da lunedì "
        "15:00 UTC a lunedì 15:00 UTC.", "",
        "### Implementazione", f"`duecentonovantunesima.py`, commit `{prove._commit()}`.", "",
        "### Varianti provate", "Una sola (FT). Registro: `research/trials/duecentonovantunesima.csv`.", "",
        "### Risultati", "| misura | valore |", "|---|---|",
        f"| netto totale | {pc(m['netto_totale'])} |", f"| netto l'anno | {pc(m['netto_annuo'])} |",
        f"| di cui prezzo | {pc(m['prezzo_annuo'])} |", f"| di cui funding | {pc(m['funding_annuo'])} |",
        f"| spese l'anno | {m['spese_annue']:.2%} |", f"| netto l'anno con scarto 0,10% (senza peso) | {pc(m['netto_annuo_scarto_010'])} |",
        f"| Sharpe (52 settimane) | {num(m['sharpe'])} |", f"| discesa più grande (chiusure settimanali) | {pc(m['discesa'])} |",
        f"| settimane positive | {m['settimane_positive']} su {m['settimane']} |",
        f"| comprati e venduti in media | {m['comprati_medi']:.0f} e {m['venduti_medi']:.0f} |",
        f"| peso massimo | {m['peso_massimo']:.1%} |", f"| netto senza le 3 settimane migliori | {pc(m['netto_senza_3_migliori'])} |",
        f"| prezzo più funding senza le 3 migliori | {pc(m['prezzo_piu_funding_senza_3_migliori'])} |",
        f"| correlazione con F5 ({m['settimane_con_f5']} settimane) | {num(m['correlazione_f5'])} |"]
    t += [f"| contributo netto, {k} (somma delle settimane) | {pc(v)} |" for k, v in sorted(m["contributo_per_categoria"].items())]
    t += ["", "Settimane:", "", "| lunedì | netto | prezzo | funding | spese |", "|---|---|---|---|---|"]
    t += [f"| {r.lunedi} | {r.netto:+.2%} | {r.lordo:+.2%} | {-r.funding:+.2%} | {r.spese:.2%} |" for r in df.itertuples()]
    t += ["", "### Variante migliore e sensibilità", "Una variante sola: nessuna sensibilità.", "",
          "### Anomalie e possibili errori di motore o dati",
          f"Decisioni salvate dopo le 15:00: {', '.join(ritardo) or 'nessuna'}. Lunedì con la borsa americana chiusa: "
          f"{', '.join(feste) or 'nessuno'}. {'; '.join(note) or 'Nessuna chiusura anticipata.'}",
          "La correlazione confronta settimane sfasate di 15 ore (F5 parte a lunedì 00:00).", "",
          "### Varianti non previste che proporrei", "Nessuna.", "", "### Domande aperte",
          "L'esame (`asticella.esame`) lo chiama la sessione principale dopo 26 settimane: vedi `verifica_duecentonovantunesima.md`.",
          "", "### Letture delle regole", "Elencate in `verifica_duecentonovantunesima.md`.", ""]
    f.write_text("\n".join(t), encoding="utf-8")


# --------------------------------------------------------------------------- comandi

def controlli(fonte, ora: dt.datetime, ris: Path = RIS) -> None:
    """Sezione 4: quanti ammessi, quota con funding zero o di base, tipo di ogni contratto. Con i dati fino a oggi 00:00 (i
    7 giorni di funding e i 30 di candele prima di oggi); nessun rendimento. Se il file di ieri non e' uscito, dice quale."""
    oggi = ora.date()
    contratti = fonte.contratti()
    try:
        ammessi, esclusi = universo(oggi, contratti, fonte)
    except Ferma as e:                                   # prima delle 12:20 UTC il file di ieri puo' non esserci ancora
        print(f"{e}\nsi usano i dati fino al giorno prima")
        oggi -= dt.timedelta(days=1)
        ammessi, esclusi = universo(oggi, contratti, fonte)
    segnale_funding(oggi, ammessi, contratti, fonte)
    quota = float(np.mean([m["zero_o_base"] for m in ammessi.values()])) if ammessi else 0.0
    ris.mkdir(parents=True, exist_ok=True)
    elenco = {s: {k: m[k] for k in ("underlyingType", "underlyingSubType", "tasso_interesse", "intervallo_ore", "categoria",
                                    "zero_o_base")} for s, m in sorted(ammessi.items())}
    (ris / f"controlli_{oggi}.json").write_text(json.dumps(
        {"giorno": oggi.isoformat(), "n_ammessi": len(ammessi), "quota_zero_o_base": quota, "esclusi": esclusi,
         "contratti": elenco}, ensure_ascii=False, indent=1), encoding="utf-8")
    per = pd.Series([m["categoria"] for m in ammessi.values()]).value_counts().to_dict()
    tassi = sorted({str(m["tasso_interesse"]) for m in ammessi.values()})
    print(f"controlli del {oggi}: ammessi {len(ammessi)} {per}; zero o base {quota:.1%}; tassi di interesse {tassi}; "
          f"esclusi {esclusi}")


def main(argv=None, fonte=None) -> int:
    p = argparse.ArgumentParser(description="Prova 291: la misura del lunedi'")
    p.add_argument("--controlli", action="store_true")
    p.add_argument("--secco", metavar="LUNEDI")
    a = p.parse_args(argv)
    ora = adesso()
    try:
        fonte = fonte or Fonte()
        if a.secco:
            lun = dt.date.fromisoformat(a.secco)
            if lun.weekday() != 0 or ms(lun) > ora.timestamp() * 1000:
                raise Ferma("serve un lunedi' passato")
            print("A SECCO, non salvata: " + riassunto(costruisci(lun, [], fonte, ora)))
        elif a.controlli:
            controlli(fonte, ora)
        else:
            if (RIS / "fermata.json").exists():
                raise Ferma("la prova e' fermata (fermata.json)")
            # prima la decisione (si guarda solo il passato), poi le settimane chiuse; una mancanza in una non ferma l'altra
            errori = []
            for passo in (decidi, risultati):
                try:
                    passo(fonte, ora)
                except (Ferma, funding_api.Bloccato, OSError) as e:
                    errori.append(str(e))
            if errori:
                raise Ferma(" | ".join(errori))
    except (Ferma, funding_api.Bloccato, OSError) as e:          # OSError comprende gli errori di rete di requests
        print(f"FERMA: {str(e)[:600]}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
