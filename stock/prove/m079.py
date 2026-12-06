"""Misura 79 — la candela di IEX contro quella di tutte le borse, nei giorni del demo (idea I79; regole:
`M079_iex_contro_tutte_le_borse.md`, scritte e committate prima del calcolo).

    python -m stock.prove.m079            # servono le chiavi di Alpaca: gira su GitHub (azioni-ricerca)
    python -m stock.prove.m079 --finta    # prova del programma in locale, senza rete, con barre finte (non è il risultato; non scrive
                                          # file)

È una misura, non una prova: nessun esame, nessuna decisione sul demo. La candela e il piano si rifanno con le stesse funzioni del demo
(`avanti.candela`, `avanti.piano`), il segnale della prova 45 con `gamma.direzione`. Il repository è pubblico: nei risultati solo
differenze, conteggi, punti base, medie e t, e gli elenchi di giorno e titolo; mai un prezzo né una barra.
"""
from __future__ import annotations

import json
import math
import sys
import zlib
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

from stock.avanti.avanti import MINUTI_CANDELA, NY, candela, piano
from stock.avanti.gamma import PRIMA_DELLA_CHIUSURA, SEGNALE, direzione
from stock.dati import alpaca

QUI = Path(__file__).resolve().parent
AVANTI = QUI.parent / "avanti"
# i diari del periodo misurato (9 novembre - 4 dicembre 2026), spostati in archivio con la ripartenza del demo del 6 dicembre 2026
DIARIO = AVANTI / "archivio" / "2026-12-04" / "diario.csv"
DIARIO_GAMMA = AVANTI / "archivio" / "2026-12-04" / "gamma_diario.csv"
GIORNI = AVANTI / "archivio" / "2026-12-04" / "giorni"
RISULTATI = QUI / "M079_risultati.md"

PB = 1e4
CAPITALE = 100_000.0                          # il capitale virtuale della prima candela, se manca il file del giorno
ORA_USCITA = "15:55"                          # fino alle 15:55; l'ultima barra è quella delle 15:54
SEDUTA_PIENA = pd.Timedelta(hours=6, minutes=30)
UN_MINUTO = pd.Timedelta(minutes=1)
FINESTRA_IERI = pd.Timedelta(minutes=15)      # come gamma.chiusura_di_ieri
TOLLERANZA_STOP = 0.005                       # gli stop sono arrotondati al centesimo (avanti.piano)
TOLLERANZA_RIFERIMENTO = 1e-4                 # il riferimento non è arrotondato

AMBIGUITA = [
    ("* **Le barre**: `/v2/stocks/bars`, `timeframe=1Min`, `feed=iex` e `feed=sip`, `adjustment=raw`, senza `asof`, come `avanti.apri` "
     "(che non passa `adjustment`: il valore predefinito di Alpaca è `raw`). Si scaricano dopo, non in tempo reale: il controllo contro il "
     "diario dice se il demo ha visto barre di IEX diverse."),
    ("* **I giorni**: quelli dei due diari prima di oggi (ora di New York), cioè i giorni di borsa finiti. Le sedute dal calendario di "
     "Alpaca; una seduta corta del diario della prima candela si salterebbe (la prima candela non opera nelle sedute corte, regola 0 "
     "di `avanti.apri`), e si conta."),
    ("* **Il valore del conto** passato a `avanti.piano` è quello del file del giorno (`stock/avanti/giorni/<giorno>.json`, "
     "`valore_conto`), 100'000 se manca: conta solo per la quantità (piano nullo se la quantità è zero)."),
    ("* **Il controllo**: lato, stop e riferimento dal diario; dove il diario non ha stop o riferimento (ordini rifiutati da Alpaca), "
     "quelli del file del giorno, contati a parte. Uguale vuol dire: lo stesso lato (o nessun lato con tutti e due), lo stop entro mezzo "
     "centesimo, il riferimento entro 0,0001 dollari."),
    ("* **Il segnale che manca** con una fonte: candela nulla (manca la barra delle 9:30 o quella delle 9:44), candela piatta o piano "
     "nullo. Con quella fonte il titolo non si compra né si vende: guadagno 0 pb nella differenza."),
    ("* **Lo stop** si confronta solo dove le due fonti danno lo stesso lato (con lati opposti lo stop sta dall'altra parte della "
     "candela); la differenza in pb è |stop di IEX / stop di tutte le borse − 1|; «con il segno» è positiva quando lo stop di IEX è più "
     "vicino al prezzo. **Il riferimento** (la chiusura delle 9:44) si confronta dove ci sono tutte e due le candele, anche piatte."),
    ("* **La simulazione**: la barra delle 9:45 fa già parte del percorso (dopo l'ingresso alla sua apertura si guardano anche il suo "
     "massimo e il suo minimo); «si apre già oltre» comprende l'apertura uguale allo stop o all'obiettivo (stesso prezzo); se manca la "
     "barra delle 9:45 di tutte le borse il titolo di quel giorno non si simula (con nessuna delle due fonti) e si conta; se manca la "
     "barra delle 15:54 si esce alla chiusura dell'ultima barra prima delle 15:55, e si conta. Il guadagno in pb è segno × (uscita / "
     "ingresso − 1) × 10'000, con stop e obiettivo arrotondati al centesimo come negli ordini del demo."),
    ("* **La prova 45**: il segnale si calcola in tutti i giorni del suo diario, anche in quelli con la copertura sopra zero (in cui il "
     "demo non l'ha calcolato e non ha operato); i cambi nei giorni con la copertura sotto zero si segnano. Ieri è la seduta prima nel "
     "calendario di Alpaca (come `gamma.sedute`), confrontata con la colonna `copertura_del`; la barra del segnale è quella che comincia "
     "31 minuti prima della chiusura della seduta (15:29, 12:29 nelle chiusure anticipate), la chiusura di ieri l'ultima barra di tutte "
     "le borse nei 15 minuti prima della fine della seduta di ieri, come `gamma.chiusura_di_ieri`."),
    ("* **La frase**: le regole non danno una soglia per «IEX cambia poco». Si scrive «IEX cambia poco» solo se non cambia nessuna "
     "decisione (direzione o segnale; per la prova 45 il segno o il segnale), altrimenti «IEX cambia la decisione in X casi su Y», con Y "
     "tutti i titoli-giorno (o i giorni) confrontati. Quanto conta lo dice la sessione principale."),
]


# ---- le funzioni pure ------------------------------------------------------------------------------------------------------------------
def _numero(x) -> float | None:
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    return v if math.isfinite(v) else None


def _testo(x) -> str | None:
    return x.strip() if isinstance(x, str) and x.strip() else None


def lato_di(p: dict | None) -> str | None:
    return p["lato"] if p else None


def segno(lato: str) -> int:
    return 1 if lato == "buy" else -1


def perche_manca(c: dict | None, p: dict | None) -> str:
    """Perché con una fonte non c'è il segnale."""
    if c is None:
        return "candela mancante"
    if c["close"] == c["open"]:
        return "candela piatta"
    return "piano nullo" if p is None else "c'è"


def confronta(c_iex: dict | None, c_sip: dict | None, p_iex: dict | None, p_sip: dict | None) -> dict:
    """Cosa cambia per un titolo e un giorno fra la candela di IEX e quella di tutte le borse (sip)."""
    out = {"lato_iex": lato_di(p_iex), "lato_sip": lato_di(p_sip), "cambio": None, "stop_pb": None, "stop_diverso": False,
           "stop_verso_pb": None, "rif_pb": None, "rif_diverso": False}
    if p_iex and p_sip:
        if p_iex["lato"] != p_sip["lato"]:
            out["cambio"] = "direzione"
        else:
            rapporto = p_iex["stop"] / p_sip["stop"] - 1
            out["stop_pb"] = abs(rapporto) * PB
            out["stop_diverso"] = abs(p_iex["stop"] - p_sip["stop"]) > TOLLERANZA_STOP
            # positivo se lo stop di IEX è più vicino al prezzo: più alto per un acquisto, più basso per una vendita
            out["stop_verso_pb"] = segno(p_iex["lato"]) * rapporto * PB
    elif bool(p_iex) != bool(p_sip):
        out["cambio"] = "segnale"
    if c_iex and c_sip:
        out["rif_pb"] = abs(c_iex["close"] / c_sip["close"] - 1) * PB
        out["rif_diverso"] = abs(c_iex["close"] - c_sip["close"]) > TOLLERANZA_RIFERIMENTO
    return out


def controllo(riga: dict, p_iex: dict | None, ordine_del_file: dict | None = None) -> tuple[list[str], bool]:
    """I campi in cui il piano di IEX rifatto non è quello del diario (lato, stop, riferimento), e se stop o riferimento sono stati
    presi dal file del giorno perché il diario non li ha. Le differenze di prezzo si scrivono solo in punti base."""
    diversi = []
    lato_d, lato_r = _testo(riga.get("lato")), lato_di(p_iex)
    if lato_d != lato_r:
        diversi.append(f"lato (diario {lato_d or 'nessuno'}, rifatto {lato_r or 'nessuno'})")
    dal_file = False
    for campo, tolleranza in (("stop", TOLLERANZA_STOP), ("riferimento", TOLLERANZA_RIFERIMENTO)):
        scritto, dal_diario = _numero(riga.get(campo)), True
        if scritto is None and ordine_del_file:
            scritto, dal_diario = _numero(ordine_del_file.get(campo)), False
        if scritto is None or p_iex is None:
            continue
        dal_file = dal_file or not dal_diario
        if abs(p_iex[campo] - scritto) > tolleranza:
            diversi.append(f"{campo} (di {abs(p_iex[campo] / scritto - 1) * PB:.1f} pb)")
    return diversi, dal_file


def prezzo_d_ingresso(barre: pd.DataFrame, ingresso: pd.Timestamp) -> float | None:
    """L'apertura della barra che comincia all'ora dell'ingresso (9:45), o None se manca."""
    b = barre[barre.index == ingresso.tz_convert("UTC")]
    return float(b["open"].iloc[0]) if not b.empty else None


def uscita(p: dict, percorso: pd.DataFrame) -> tuple[float, str]:
    """Il prezzo e il modo dell'uscita lungo le barre `percorso` (dalla barra dell'ingresso all'ultima prima delle 15:55): all'apertura
    della barra se si apre già oltre lo stop o l'obiettivo; allo stop se la barra lo tocca (anche se tocca pure l'obiettivo);
    all'obiettivo se lo tocca; altrimenti alla chiusura dell'ultima barra."""
    s, stop, ob = segno(p["lato"]), p["stop"], p["obiettivo"]
    for o, h, l in zip(percorso["open"], percorso["high"], percorso["low"]):
        if s * (o - stop) <= 0:
            return float(o), "apertura oltre lo stop"
        if s * (o - ob) >= 0:
            return float(o), "apertura oltre l'obiettivo"
        if (l <= stop) if s > 0 else (h >= stop):
            return float(stop), "stop"
        if (h >= ob) if s > 0 else (l <= ob):
            return float(ob), "obiettivo"
    return float(percorso["close"].iloc[-1]), "chiusura"


def simula(p: dict | None, barre: pd.DataFrame, ingresso: pd.Timestamp, fine: pd.Timestamp) -> dict | None:
    """Il guadagno in pb del piano `p` sulle barre di tutte le borse, dall'apertura della barra `ingresso` fino a `fine` (esclusa),
    senza costi. None se manca la barra dell'ingresso; senza piano 0 pb (nessuna operazione)."""
    entrata = prezzo_d_ingresso(barre, ingresso)
    if entrata is None:
        return None
    if p is None:
        return {"pb": 0.0, "come": "nessuna operazione", "senza_ultima": False}
    t = barre.index
    percorso = barre[(t >= ingresso.tz_convert("UTC")) & (t < fine.tz_convert("UTC"))]
    prezzo, come = uscita(p, percorso)
    senza_ultima = come == "chiusura" and percorso.index[-1] != (fine - UN_MINUTO).tz_convert("UTC")
    return {"pb": segno(p["lato"]) * (prezzo / entrata - 1) * PB, "come": come, "senza_ultima": senza_ultima}


def differenze_per_giorno(operazioni: list[dict]) -> pd.Series:
    """La differenza IEX meno tutte le borse in pb per giorno: la somma delle operazioni simulate del giorno."""
    if not operazioni:
        return pd.Series(dtype=float)
    df = pd.DataFrame(operazioni)
    return (df["pb_iex"] - df["pb_sip"]).groupby(df["giorno"]).sum().sort_index()


def t_di(x) -> float:
    """Il t della media (media / errore standard); nan con meno di due valori o senza varianza."""
    x = np.asarray(x, dtype=float)
    if len(x) < 2:
        return float("nan")
    sd = x.std(ddof=1)
    return float(x.mean() / (sd / math.sqrt(len(x)))) if sd > 0 else float("nan")


def inizio_barra_del_segnale(chiusura: pd.Timestamp) -> pd.Timestamp:
    """La barra al minuto che finisce mezz'ora prima della chiusura della seduta (come `gamma.entra` e `gamma.chiusura_del_segnale`):
    quella delle 15:29, delle 12:29 nelle chiusure anticipate alle 13:00."""
    return chiusura - PRIMA_DELLA_CHIUSURA - UN_MINUTO


def chiusura_della_barra(barre: pd.DataFrame, inizio: pd.Timestamp) -> float | None:
    b = barre[barre.index == inizio.tz_convert("UTC")]
    return float(b["close"].iloc[-1]) if not b.empty else None


def ultima_chiusura(barre: pd.DataFrame, chiusura: pd.Timestamp) -> float | None:
    """Come `gamma.chiusura_di_ieri`: la chiusura dell'ultima barra nei 15 minuti prima della fine della seduta."""
    t = barre.index
    df = barre[(t >= (chiusura - FINESTRA_IERI).tz_convert("UTC")) & (t < chiusura.tz_convert("UTC"))]
    return float(df["close"].iloc[-1]) if not df.empty else None


def segnale_45(c_ieri: float | None, c_iex: float | None, c_sip: float | None) -> dict:
    """Il rendimento del segnale della prova 45 con la barra di IEX e con quella di tutte le borse, contro la stessa chiusura di ieri."""
    r_iex, lato_iex = direzione(c_ieri, c_iex) if c_ieri is not None and c_iex is not None else (None, None)
    r_sip, lato_sip = direzione(c_ieri, c_sip) if c_ieri is not None and c_sip is not None else (None, None)
    cambio = None
    if lato_iex and lato_sip and lato_iex != lato_sip:
        cambio = "segno"
    elif bool(lato_iex) != bool(lato_sip):
        cambio = "segnale"
    diff = (r_iex - r_sip) * PB if r_iex is not None and r_sip is not None else None
    return {"lato_iex": lato_iex, "lato_sip": lato_sip, "cambio": cambio, "diff_pb": diff}


# ---- le fonti dei dati -----------------------------------------------------------------------------------------------------------------
class FonteAlpaca:
    """Il calendario e le barre al minuto di Alpaca (servono le chiavi: solo sul lavoro di GitHub)."""

    def calendario(self, inizio: date, fine: date) -> pd.DataFrame:
        return alpaca.calendario(inizio, fine)

    def barre(self, simboli: list[str], inizio: pd.Timestamp, fine: pd.Timestamp, feed: str) -> dict[str, pd.DataFrame]:
        return alpaca.barre_di_piu(simboli, "1Min", inizio.to_pydatetime(), fine.to_pydatetime(), feed=feed)


class FonteFinta:
    """Calendario e barre finte, senza rete, per provare il programma (non è il risultato). Le barre di tutte le borse sono un cammino a
    caso fisso per titolo e giorno; quelle di IEX le stesse con un po' di rumore e il 3% dei minuti mancanti."""
    FESTE = {date(2026, 11, 26), date(2026, 12, 25), date(2027, 1, 1)}
    CORTE = {date(2026, 11, 27), date(2026, 12, 24)}

    def calendario(self, inizio: date, fine: date) -> pd.DataFrame:
        giorni = [x.date() for x in pd.bdate_range(str(inizio)[:10], str(fine)[:10]) if x.date() not in self.FESTE]
        return pd.DataFrame({"apertura": [pd.Timestamp(f"{g} 09:30", tz=NY) for g in giorni],
                             "chiusura": [pd.Timestamp(f"{g} {'13:00' if g in self.CORTE else '16:00'}", tz=NY) for g in giorni]},
                            index=pd.Index(giorni, name="data"))

    def _seduta(self, simbolo: str, giorno: date, feed: str) -> pd.DataFrame:
        seme = zlib.crc32(f"{simbolo}|{giorno}".encode())
        rng = np.random.default_rng(seme)
        fine = "13:00" if giorno in self.CORTE else "16:00"
        idx = pd.date_range(pd.Timestamp(f"{giorno} 09:30", tz=NY), pd.Timestamp(f"{giorno} {fine}", tz=NY), freq="min",
                            inclusive="left").tz_convert("UTC")
        n = len(idx)
        base = 20.0 + zlib.crc32(simbolo.encode()) % 480
        chiusure = base * np.exp(np.cumsum(rng.normal(0, 8e-4, n)))
        aperture = np.r_[base, chiusure[:-1]]
        alti = np.maximum(aperture, chiusure) * (1 + np.abs(rng.normal(0, 4e-4, n)))
        bassi = np.minimum(aperture, chiusure) * (1 - np.abs(rng.normal(0, 4e-4, n)))
        tieni = np.ones(n, dtype=bool)
        if feed == "iex":
            r2 = np.random.default_rng(seme + 1)
            aperture = aperture * (1 + r2.normal(0, 3e-4, n))
            chiusure = chiusure * (1 + r2.normal(0, 3e-4, n))
            alti = np.maximum.reduce([aperture, chiusure, alti * (1 - np.abs(r2.normal(0, 2e-4, n)))])
            bassi = np.minimum.reduce([aperture, chiusure, bassi * (1 + np.abs(r2.normal(0, 2e-4, n)))])
            tieni = r2.random(n) > 0.03
        df = pd.DataFrame({"open": aperture, "high": alti, "low": bassi, "close": chiusure, "volume": 1000.0, "n": 10.0,
                           "vwap": (alti + bassi) / 2}, index=pd.DatetimeIndex(idx, name="t"))
        return df[tieni]

    def barre(self, simboli: list[str], inizio: pd.Timestamp, fine: pd.Timestamp, feed: str) -> dict[str, pd.DataFrame]:
        giorni = sorted({inizio.tz_convert(NY).date(), fine.tz_convert(NY).date()})
        out = {}
        for s in simboli:
            parti = [self._seduta(s, g, feed) for g in giorni if g.weekday() < 5 and g not in self.FESTE]
            if not parti:
                out[s] = _vuote()
                continue
            df = pd.concat(parti)
            out[s] = df[(df.index >= inizio.tz_convert("UTC")) & (df.index <= fine.tz_convert("UTC"))]
        return out


# ---- il calcolo ------------------------------------------------------------------------------------------------------------------------
def _vuote() -> pd.DataFrame:
    return alpaca.barre_da_righe([])


def file_del_giorno(giorno: str) -> dict:
    f = GIORNI / f"{giorno}.json"
    if not f.exists():
        return {}
    try:
        return json.loads(f.read_text())
    except (OSError, ValueError):
        return {}


def prima_candela(fonte, diario: pd.DataFrame, cal: pd.DataFrame) -> dict:
    coppie, saltati = [], []
    for g in sorted(diario["giorno"].unique()):
        d = date.fromisoformat(g)
        if d not in cal.index:
            saltati.append(f"{g} (non è nel calendario)")
            continue
        apertura, chiusura = cal.loc[d, "apertura"], cal.loc[d, "chiusura"]
        if chiusura - apertura != SEDUTA_PIENA:
            saltati.append(f"{g} (seduta corta)")
            continue
        righe = diario[diario["giorno"] == g].drop_duplicates(["simbolo"])
        simboli = list(righe["simbolo"])
        ingresso = apertura + pd.Timedelta(minutes=MINUTI_CANDELA)
        fine = pd.Timestamp(f"{g} {ORA_USCITA}", tz=NY)
        iex = fonte.barre(simboli, apertura, ingresso, "iex")
        sip = fonte.barre(simboli, apertura, fine, "sip")
        f = file_del_giorno(g)
        valore = _numero(f.get("valore_conto")) or CAPITALE
        ordini = {o.get("simbolo"): o for o in f.get("ordini", [])}
        for riga in righe.to_dict("records"):
            sim = riga["simbolo"]
            b_iex, b_sip = iex.get(sim, _vuote()), sip.get(sim, _vuote())
            c_iex = candela(b_iex, apertura) if not b_iex.empty else None
            c_sip = candela(b_sip, apertura) if not b_sip.empty else None
            p_iex = piano(c_iex, valore) if c_iex else None
            p_sip = piano(c_sip, valore) if c_sip else None
            diversi, dal_file = controllo(riga, p_iex, ordini.get(sim))
            s_iex, s_sip = simula(p_iex, b_sip, ingresso, fine), simula(p_sip, b_sip, ingresso, fine)
            coppie.append({"giorno": g, "simbolo": sim, **confronta(c_iex, c_sip, p_iex, p_sip), "controllo": diversi,
                           "dal_file": dal_file, "perche_iex": perche_manca(c_iex, p_iex), "perche_sip": perche_manca(c_sip, p_sip),
                           "simulata": s_iex is not None and s_sip is not None,
                           "pb_iex": s_iex["pb"] if s_iex else None, "pb_sip": s_sip["pb"] if s_sip else None,
                           "come_iex": s_iex["come"] if s_iex else None, "come_sip": s_sip["come"] if s_sip else None,
                           "senza_ultima": bool((s_iex or {}).get("senza_ultima") or (s_sip or {}).get("senza_ultima"))})
    return {"coppie": coppie, "saltati": saltati}


def prova_45(fonte, gd: pd.DataFrame, cal: pd.DataFrame) -> dict:
    giorni, saltati = [], []
    sedute = sorted(cal.index)
    for riga in gd.drop_duplicates(["giorno"]).to_dict("records"):
        g = riga["giorno"]
        d = date.fromisoformat(g)
        prima = [x for x in sedute if x < d]
        if d not in cal.index or not prima:
            saltati.append(f"{g} (non è nel calendario o manca la seduta prima)")
            continue
        ieri = prima[-1]
        apertura, chiusura = cal.loc[d, "apertura"], cal.loc[d, "chiusura"]
        chiusura_ieri = cal.loc[ieri, "chiusura"]
        inizio = inizio_barra_del_segnale(chiusura)
        b_iex = fonte.barre([SEGNALE], inizio, inizio + UN_MINUTO, "iex").get(SEGNALE, _vuote())
        b_sip = fonte.barre([SEGNALE], inizio, inizio + UN_MINUTO, "sip").get(SEGNALE, _vuote())
        b_ieri = fonte.barre([SEGNALE], chiusura_ieri - FINESTRA_IERI, chiusura_ieri, "sip").get(SEGNALE, _vuote())
        c_ieri = ultima_chiusura(b_ieri, chiusura_ieri)
        c_iex, c_sip = chiusura_della_barra(b_iex, inizio), chiusura_della_barra(b_sip, inizio)
        giorni.append({"giorno": g, "ieri": ieri.isoformat(), "copertura_del": _testo(riga.get("copertura_del")),
                       "copertura": _testo(riga.get("copertura")), "corta": chiusura - apertura != SEDUTA_PIENA,
                       "barra": f"{inizio.tz_convert(NY):%H:%M}", "manca_ieri": c_ieri is None, "manca_iex": c_iex is None,
                       "manca_sip": c_sip is None, **segnale_45(c_ieri, c_iex, c_sip)})
    return {"giorni": giorni, "saltati": saltati}


def calcola(fonte, oggi: date) -> dict:
    diario = pd.read_csv(DIARIO, dtype={"giorno": str, "simbolo": str})
    gd = pd.read_csv(DIARIO_GAMMA, dtype=str)
    diario = diario[[date.fromisoformat(g) < oggi for g in diario["giorno"]]]
    gd = gd[[date.fromisoformat(g) < oggi for g in gd["giorno"]]]
    tutti = sorted(set(diario["giorno"]) | set(gd["giorno"]))
    if not tutti:
        return {"candela": {"coppie": [], "saltati": []}, "gamma": {"giorni": [], "saltati": []}, "oggi": oggi}
    cal = fonte.calendario(date.fromisoformat(tutti[0]) - timedelta(days=10), date.fromisoformat(tutti[-1]))
    return {"candela": prima_candela(fonte, diario, cal), "gamma": prova_45(fonte, gd, cal), "oggi": oggi}


# ---- i risultati -----------------------------------------------------------------------------------------------------------------------
def _f(x, formato: str = "+.2f") -> str:
    v = _numero(x)
    return "—" if v is None else f"{v:{formato}}"


def _statistiche(x: list[float]) -> str:
    if not x:
        return "nessuna coppia"
    a = np.asarray(x, dtype=float)
    return f"media {a.mean():.2f} pb, mediana {np.median(a):.2f} pb, massimo {a.max():.2f} pb (su {len(a)})"


def _uscite(coppie: list[dict], chiave: str) -> str:
    conti = pd.Series([c[chiave] for c in coppie if c["simulata"] and c[chiave] != "nessuna operazione"]).value_counts()
    return ", ".join(f"{k} {v}" for k, v in conti.items()) or "nessuna"


def frase(cambi: int, totale: int) -> str:
    return "IEX cambia poco" if cambi == 0 else f"IEX cambia la decisione in {cambi} casi su {totale}"


def righe_candela(r: dict) -> tuple[list[str], list[str]]:
    """Le righe dei numeri (brevi) e quelle degli elenchi (lunghe) della prima candela."""
    cp = r["coppie"]
    if not cp:
        return ["**La prima candela**: nessun giorno da confrontare."], []
    giorni = sorted({c["giorno"] for c in cp})
    direz = [c for c in cp if c["cambio"] == "direzione"]
    segn = [c for c in cp if c["cambio"] == "segnale"]
    due = [c for c in cp if c["lato_iex"] and c["lato_sip"]]
    stesso = [c for c in due if c["lato_iex"] == c["lato_sip"]]
    rif = [c for c in cp if c["rif_pb"] is not None]
    ctrl = [c for c in cp if c["controllo"]]
    campi = {k: sum(any(x.startswith(k) for x in c["controllo"]) for c in cp) for k in ("lato", "stop", "riferimento")}
    sim = [c for c in cp if c["simulata"]]
    ops = [{"giorno": c["giorno"], "pb_iex": c["pb_iex"], "pb_sip": c["pb_sip"]} for c in sim]
    per_giorno = differenze_per_giorno(ops)
    n_iex = [c["pb_iex"] for c in sim if c["lato_iex"]]
    n_sip = [c["pb_sip"] for c in sim if c["lato_sip"]]
    diverse = sum(abs(c["pb_iex"] - c["pb_sip"]) > 1e-9 for c in sim)
    verso = [c["stop_verso_pb"] for c in stesso]
    numeri = [
        (f"**La prima candela**: {len(giorni)} giorni del diario (dal {giorni[0]} al {giorni[-1]}), {len(cp)} titoli-giorno"
         f"{'; saltati: ' + ', '.join(r['saltati']) if r['saltati'] else ''}. **{frase(len(direz) + len(segn), len(cp))}** "
         f"(direzione {len(direz)}, segnale {len(segn)})."),
        (f"* **Il controllo** (il piano di IEX rifatto contro il diario): uguali in tutto {len(cp) - len(ctrl)} su {len(cp)}; diversi "
         f"nel lato {campi['lato']}, nello stop {campi['stop']}, nel riferimento {campi['riferimento']} (stop o riferimento presi dal file "
         f"del giorno perché il diario non li ha: {sum(c['dal_file'] for c in cp)})."),
        f"* **La direzione** (lato opposto) cambia in {len(direz)} su {len(due)} titoli-giorno con un piano con tutte e due le fonti.",
        (f"* **Il segnale** (c'è con una fonte, manca o è piatto con l'altra) cambia in {len(segn)} su {len(cp)}: c'è solo con IEX "
         f"{sum(bool(c['lato_iex']) for c in segn)}, solo con tutte le borse {sum(bool(c['lato_sip']) for c in segn)}; nessun segnale "
         f"con tutte e due {sum(not c['lato_iex'] and not c['lato_sip'] for c in cp)}."),
        (f"* **Lo stop** (stesso lato, {len(stesso)} titoli-giorno): diverso al centesimo in {sum(c['stop_diverso'] for c in stesso)}; "
         f"differenza {_statistiche([c['stop_pb'] for c in stesso])}; con il segno (positivo = stop di IEX più vicino al prezzo) media "
         f"{_f(np.mean(verso) if verso else None)} pb."),
        (f"* **Il riferimento** (la chiusura delle 9:44, {len(rif)} titoli-giorno con tutte e due le candele): diverso in "
         f"{sum(c['rif_diverso'] for c in rif)}; differenza {_statistiche([c['rif_pb'] for c in rif])}."),
        (f"* **Quanto vale** (percorso di tutte le borse dall'apertura della barra delle 9:45, senza costi): {len(sim)} titoli-giorno "
         f"simulati (senza la barra delle 9:45: {len(cp) - len(sim)}; uscite alla chiusura senza la barra delle 15:54: "
         f"{sum(c['senza_ultima'] for c in sim)}); operazioni con il piano di IEX {len(n_iex)}, media {_f(np.mean(n_iex) if n_iex else None)} "
         f"pb (uscite: {_uscite(sim, 'come_iex')}); con il piano di tutte le borse {len(n_sip)}, media "
         f"{_f(np.mean(n_sip) if n_sip else None)} pb (uscite: {_uscite(sim, 'come_sip')}); titoli-giorno con un guadagno diverso "
         f"{diverse}."),
        (f"* **La differenza IEX meno tutte le borse per giorno** (somma delle operazioni del giorno): in tutto "
         f"{_f(per_giorno.sum() if len(per_giorno) else None)} pb in {len(per_giorno)} giorni; **media per giorno "
         f"{_f(per_giorno.mean() if len(per_giorno) else None)} pb, t {_f(t_di(per_giorno.to_numpy()), '.2f')}**, mediana "
         f"{_f(per_giorno.median() if len(per_giorno) else None)} pb; giorni sopra zero {int((per_giorno > 0).sum())}, sotto zero "
         f"{int((per_giorno < 0).sum())}."),
    ]
    elenchi = [
        "**I giorni e i titoli dove la direzione cambia** (lato con IEX / con tutte le borse): "
        + ("; ".join(f"{c['giorno']} {c['simbolo']} ({c['lato_iex']} / {c['lato_sip']})" for c in direz) or "nessuno") + ".",
        "**Dove cambia il segnale** (perché con IEX / con tutte le borse): "
        + ("; ".join(f"{c['giorno']} {c['simbolo']} ({c['perche_iex']} / {c['perche_sip']})" for c in segn) or "nessuno") + ".",
        "**Il controllo, le differenze dal diario**: "
        + ("; ".join(f"{c['giorno']} {c['simbolo']}: {', '.join(c['controllo'])}" for c in ctrl) or "nessuna") + ".",
        "**La differenza per giorno** (pb): " + (", ".join(f"{g} {x:+.1f}" for g, x in per_giorno.items()) or "nessuna") + ".",
    ]
    return numeri, elenchi


def righe_gamma(r: dict) -> tuple[list[str], list[str]]:
    gg = r["giorni"]
    if not gg:
        return ["**La prova 45**: nessun giorno da confrontare."], []
    con_due = [x for x in gg if x["lato_iex"] and x["lato_sip"]]
    segno_cambia = [x for x in gg if x["cambio"] == "segno"]
    segnale_cambia = [x for x in gg if x["cambio"] == "segnale"]
    diff = [x["diff_pb"] for x in gg if x["diff_pb"] is not None]
    corte = [f"{x['giorno']} (barra delle {x['barra']})" for x in gg if x["corta"]]
    ieri_diverso = [f"{x['giorno']} (calendario {x['ieri']}, diario {x['copertura_del']})" for x in gg
                    if x["copertura_del"] and x["copertura_del"] != x["ieri"]]
    numeri = [
        (f"**La prova 45**: {len(gg)} giorni del diario (dal {gg[0]['giorno']} al {gg[-1]['giorno']}; con la copertura sotto zero, cioè "
         f"giorni in cui il demo ha operato o avrebbe operato, {sum(x['copertura'] == 'sotto zero' for x in gg)})"
         f"{'; saltati: ' + ', '.join(r['saltati']) if r['saltati'] else ''}. "
         f"**{frase(len(segno_cambia) + len(segnale_cambia), len(gg))}** (segno {len(segno_cambia)}, segnale {len(segnale_cambia)})."),
        (f"* **Il segno** del rendimento del segnale cambia in {len(segno_cambia)} su {len(con_due)} giorni con il segnale con tutte e "
         f"due le fonti; manca la barra del segnale di IEX {sum(x['manca_iex'] for x in gg)}, quella di tutte le borse "
         f"{sum(x['manca_sip'] for x in gg)}, la chiusura di ieri {sum(x['manca_ieri'] for x in gg)}."),
        (f"* **La differenza del rendimento** (IEX meno tutte le borse): media {_f(np.mean(diff) if diff else None, '+.2f')} pb (t "
         f"{_f(t_di(diff), '.2f')}), media della differenza assoluta {_f(np.mean(np.abs(diff)) if diff else None, '.2f')} pb, massimo "
         f"assoluto {_f(np.max(np.abs(diff)) if diff else None, '.2f')} pb, su {len(diff)} giorni."),
        (f"* **Le chiusure anticipate**: {', '.join(corte) or 'nessuna'}; ieri diverso dalla colonna `copertura_del`: "
         f"{', '.join(ieri_diverso) or 'mai'}."),
    ]
    elenchi = ["**I giorni dove il segno o il segnale cambia** (IEX / tutte le borse): "
               + ("; ".join(f"{x['giorno']} {SEGNALE} ({x['lato_iex'] or 'nessuno'} / {x['lato_sip'] or 'nessuno'}"
                            f"{', copertura sotto zero' if x['copertura'] == 'sotto zero' else ''})"
                            for x in segno_cambia + segnale_cambia) or "nessuno") + "."]
    return numeri, elenchi


def main(finta: bool = False):
    fonte = FonteFinta() if finta else FonteAlpaca()
    c = calcola(fonte, pd.Timestamp.now(tz=NY).date())
    n_c, e_c = righe_candela(c["candela"])
    n_g, e_g = righe_gamma(c["gamma"])
    if finta:
        print("PROVA LOCALE con calendario e barre finte (non è il risultato; nessun file scritto)")
        print("\n".join(n_c + n_g))
        return
    testo = ["# Misura 79 — risultati", "",
             (f"Calcolato da `python -m stock.prove.m079` il {datetime.now(UTC):%Y-%m-%d %H:%M} UTC con le regole di "
              "`M079_iex_contro_tutte_le_borse.md` (committate prima). È una misura: nessun esame, nessuna decisione sul demo. Nessun "
              "prezzo: solo differenze, conteggi, punti base (pb), medie e t."), "",
             "**Le scelte tecniche** (le regole non le dicono; scritte prima di vedere il risultato):", "", *AMBIGUITA, "",
             "## La prima candela", "", *n_c, "", *e_c, "",
             "## La prova 45", "", *n_g, "", *e_g, ""]
    RISULTATI.write_text("\n".join(testo))
    print("\n".join(n_c + n_g))


if __name__ == "__main__":
    main(finta="--finta" in sys.argv)
