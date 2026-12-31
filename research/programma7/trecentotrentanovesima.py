"""Prova 339 (PR): vendere le monete di tendenza contro le altre monete, con uno stop per moneta.

Regole: `research/programma7/TRECENTOTRENTANOVESIMA.md`. Evento, abbinamento e ora vera: `tendenza_coingecko_lettura` (prova 255, stesso
codice). Ingresso, volume, funding (vero o stimato dal premio): `tendenza_coingecko_misura`.

Uso: python3 -m research.programma7.trecentotrentanovesima {cancello|prova|apri|avanti}
* cancello: solo nomi, date e volumi prima dell'evento del primo gruppo (dai file si legge solo il volume, mai un prezzo).
* prova: a secco sui casi della 255 già visti (ora vera 18-27 dicembre 2026): parità con `misura.json` e controlli, nessun giudizio.
* apri: il primo gruppo (7 novembre - 17 dicembre). Si ferma senza `risultati_trecentotrentanovesima/APERTURA.json`.
* avanti: il secondo gruppo (dal 1° gennaio 2027).

Seme 0. Le letture delle regole scelte qui sono in LETTURE (finiscono nei file dei risultati).
"""
from __future__ import annotations

import hashlib
import io
import json
import re
import subprocess
import sys
import threading
import time
import urllib.parse
import zipfile
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import requests

from research.notizie import fatti_gravi_misura as fg
from research.notizie import tendenza_coingecko_lettura as let
from research.notizie import tendenza_coingecko_misura as mis
from research.programma6 import tipi_contratto
from research.src.prove import registra

UTC = timezone.utc
ID = "trecentotrentanovesima"
QUI = Path(__file__).resolve().parent
RADICE = QUI.parents[1]
USCITA = QUI / f"risultati_{ID}"
CONSENSO = USCITA / "APERTURA.json"
DATI = mis.CARTELLA_DATI                                   # research/data/notizie_tendenze
SEME = 0

PRIMO_DA = datetime(2026, 11, 7, 16, 23, tzinfo=UTC)     # sette giorni pieni di storia (punti chiusi, 1)
PRIMO_A = datetime(2026, 12, 18, tzinfo=UTC)               # escluso
PROVA_DA = datetime(2026, 12, 18, tzinfo=UTC)
PROVA_A = datetime(2026, 12, 28, tzinfo=UTC)               # escluso
AVANTI_DA = datetime(2027, 1, 1, tzinfo=UTC)

ORE = 72
STOP = 0.25
SCARTO_STOP = 0.01
SPESA_VENDUTA = 0.0014
SPESA_PANIERE = 0.0010
PANIERE_MINIMO = 30
ORE_SENZA_SCAMBI = 3
FUNDING_VERO = "https://www.binance.com/fapi/v1/fundingRate"      # il registro pubblico di Binance (come programma6/funding_api.py): un mese non ancora in archivio si legge da qui
VOLUME_MINIMO = mis.VOLUME_MINIMO
CASI_PRIMO, CASI_AVANTI = 40, 100
MEDIA_MINIMA, QUOTA_MINIMA = 0.01, 0.55
ESTRAZIONI, QUOTA_CASO = 2000, 0.977
CONTO, LATO, INSIEME = 1000.0, 50.0, 12
# fuori dal paniere: stablecoin e monete avvolte (elenco della 255, meno Bitcoin ed Ether) e oro (materia prima)
FUORI_PANIERE = (let.ESCLUSE_SIGLE - {"BTC", "ETH"}) | {"PAXG", "XAUT"}
ORA_MS = 3_600_000
BASE = "https://data.binance.vision/data/futures/um"

LETTURE = [
    "Primo gruppo: ora vera dal 7 novembre 16:23 al 17 dicembre 23:59 UTC; i 7 giorni prima si contano sull'ora scritta (codice della 255).",
    "Perpetui su monete: tipi_contratto.json con e_moneta_ricerca (anche pre-mercato su una moneta); fuori dal paniere stablecoin, avvolte, PAXG e XAUT.",
    "«Mai in lista»: nessun giro con quella sigla (senza 1000/1000000) nei 7 giorni prima del giro dell'evento, giro dell'evento compreso; vale anche per Bitcoin ed Ether.",
    "Stop: candele dall'ingresso alla 71ª ora più l'apertura della 72ª; prezzo d'uscita (1,25 x ingresso, o l'apertura se già oltre) x 1,01.",
    "Funding: venduta da ingresso (incluso) a fine dell'ora dello stop (escluso), o all'apertura se esce lì; paniere fino alla propria uscita.",
    "Moneta tolta dal listino (nessun prezzo da lì alla fine dei file): vale l'ultimo prezzo di chiusura, anche per la venduta. Buco in mezzo: per il paniere ultimo prezzo, per la venduta il caso è senza prezzi.",
    "Funding del paniere: media sulle monete con il dato; quelle senza si contano.",
    "Direzione giusta: venduta più paniere sui soli prezzi (senza spese e funding) maggiore di zero.",
    "Contro il caso: in ogni estrazione, per ogni giorno, le monete si pescano senza ripetizione fra gli eventi del giorno, dal paniere dell'evento senza Bitcoin ed Ether; stesso paniere. Passa se la media vera è maggiore di almeno il 97,7% delle 2.000 medie.",
    "Punto 5: senza i tre casi migliori (spese normali) e con spese doppie (tutti i casi), due controlli separati; spese doppie = 0,28% e 0,20%, scarto dello stop e funding non raddoppiati.",
    "Conto: 50 USDT per lato, al massimo 12 casi aperti, in ordine di ingresso; discesa sia a casi chiusi sia segnata ogni ora (senza funding); i minimi di Binance sul paniere non si applicano.",
]


# ---------------------------------------------------------------------------
# Eventi (stesso codice della 255)
# ---------------------------------------------------------------------------

def leggi_eventi(da: datetime, a: datetime | None):
    """(eventi con ora vera in [da, a), giri, conti). L'ora vera viene dalla storia vera di git (gh api): senza, ci si ferma."""
    giri = let.leggi_giri()
    grezzi = let._orari_commit_gh()                       # niente copia locale: troncata, sposterebbe le ore
    orari = sorted(datetime.fromisoformat(x.replace("Z", "+00:00")).astimezone(UTC) for x in grezzi)
    ris = let.eventi_validi(giri, lambda t: let.ora_vera_da_commit(t, orari), let.carica_elenco, dal=da)
    ev = [e for e in ris["eventi"] if a is None or e["ora_vera"] < a]
    ritardi = [(let.ora_vera_da_commit(e["ora_scritta"], orari) - e["ora_scritta"]).total_seconds() / 3600 for e in ev]
    conti = {"prime_entrate": len(ev), "con_perpetuo": sum(1 for e in ev if e["simbolo"]),
             "scartate_per_motivo": dict(Counter(e["motivo"].split(":")[0].split(" (")[0] for e in ev if not e["simbolo"])),
             "ritardo_commit_ore_massimo": round(max(ritardi), 2) if ritardi else None,
             "in_attesa_commit": len(ris["in_attesa_commit"])}
    return ev, giri, conti


def sigla_di(simbolo: str, elenco: dict | None) -> str:
    if elenco and simbolo in elenco:
        return elenco[simbolo]["sigla"].upper()
    return re.sub(r"^(1000000|1000|1M)(?=[A-Z])", "", simbolo[:-4])


def universo() -> list:
    return sorted(s for s, t in tipi_contratto.leggi().items()
                  if s.endswith("USDT") and "_" not in s and tipi_contratto.e_moneta_ricerca(t))


def in_lista(e: dict, giri: list) -> set:
    da = e["ora_scritta"] - timedelta(days=let.FINESTRA_GIORNI)
    return {r["sigla"] for g in giri if da <= g["ora"] <= e["ora_scritta"] for r in g["righe"]}


# ---------------------------------------------------------------------------
# File di Binance: mensili per i mesi usciti, giornalieri per gli altri
# ---------------------------------------------------------------------------

_PER_FILO = threading.local()


def _http(url: str) -> bytes | None:
    """GET con connessione riusata; None se l'archivio non ha il file (404). Quattro tentativi sugli errori di rete."""
    if not hasattr(_PER_FILO, "sessione"):
        _PER_FILO.sessione = requests.Session()
    for tentativo in range(4):
        try:
            r = _PER_FILO.sessione.get(url, timeout=60, headers={"User-Agent": fg.USER_AGENT})
            if r.status_code == 404:
                return None
            r.raise_for_status()
            return r.content
        except requests.RequestException:
            if tentativo == 3:
                raise
            time.sleep(2 ** tentativo)


def _scarica(url: str, percorso: Path, impronte: dict) -> bool:
    """Come `mis._scarica` (CHECKSUM controllato, file già presente riusato), ma con l'indirizzo codificato (ci sono perpetui con nomi
    in caratteri cinesi) e senza ricaricare i certificati a ogni file. `main` la mette al posto di quella, anche per funding e premio."""
    if percorso.exists():
        return True
    url = urllib.parse.quote(url, safe=":/?=&.")
    contenuto = _http(url)
    if contenuto is None:
        return False
    impronta = hashlib.sha256(contenuto).hexdigest()
    checksum = _http(url + ".CHECKSUM")
    if checksum is not None and checksum.decode("utf-8", "replace").split()[0].lower() != impronta:
        raise RuntimeError(f"CHECKSUM diverso per {percorso.name}")
    percorso.parent.mkdir(parents=True, exist_ok=True)
    tmp = percorso.with_name(percorso.name + ".parziale")
    tmp.write_bytes(contenuto)
    tmp.replace(percorso)
    impronte[percorso.name] = impronta
    return True


def _file(genere: str, simbolo: str, periodo: str, mensile: bool) -> Path | None:
    """Il file (scaricato se serve, con CHECKSUM) o None se l'archivio non lo ha. genere: klines, markPriceKlines."""
    cartella = DATI / ("klines" if genere == "klines" else "mark") / simbolo
    nome = f"{simbolo}-1h-{periodo}.zip"
    p = cartella / nome
    if p.exists():
        return p
    assente = cartella / (nome + ".assente")
    if assente.exists():
        return None
    url = f"{BASE}/{'monthly' if mensile else 'daily'}/{genere}/{simbolo}/1h/{nome}"
    if _scarica(url, p, {}):
        return p
    # il «non c'è» si ricorda solo per i periodi vecchi: un file recente può uscire più tardi
    fine = date.fromisoformat(periodo + "-28" if mensile else periodo)
    if (datetime.now(UTC).date() - fine).days > (40 if mensile else 4):
        cartella.mkdir(parents=True, exist_ok=True)
        assente.touch()
    return None


def scarica(genere: str, richieste: dict) -> dict:
    """richieste: {simbolo: insieme di giorni}. Ritorna {simbolo: [file]}; mese intero solo se finito da almeno 5 giorni."""
    oggi = datetime.now(UTC).date()

    def uno(coppia):
        s, giorni = coppia
        out = []
        per_mese: dict = {}
        for g in sorted(giorni):
            per_mese.setdefault((g.year, g.month), []).append(g)
        for (a, m), gg in per_mese.items():
            fine = date(a + (m == 12), m % 12 + 1, 1) - timedelta(days=1)
            if (oggi - fine).days >= 5 and len(gg) > 3:
                f = _file(genere, s, f"{a:04d}-{m:02d}", True)
                if f is not None:
                    out.append(f)
                    continue
            out += [f for f in (_file(genere, s, g.isoformat(), False) for g in gg) if f is not None]
        return s, out

    with ThreadPoolExecutor(max_workers=16) as pool:
        return dict(pool.map(uno, sorted(richieste.items())))


def colonne(percorsi: list, indici: tuple) -> dict:
    """{ms: valori} leggendo dai file solo l'ora e le colonne chieste."""
    out = {}
    for p in percorsi:
        with zipfile.ZipFile(p) as z:
            testo = io.TextIOWrapper(z.open(z.namelist()[0]), encoding="utf-8-sig").read()
        for riga in testo.splitlines():
            r = riga.split(",")
            if not r[0].isdigit():
                continue
            ts = int(r[0])
            if ts > 10 ** 14:
                ts //= 1000
            out[ts] = tuple(float(r[i]) for i in indici)
    return out


def giorni_fra(da: datetime, a: datetime) -> list:
    """I giorni toccati dall'intervallo [da, a] (estremi compresi)."""
    return [da.date() + timedelta(days=k) for k in range((a.date() - da.date()).days + 1)]


# ---------------------------------------------------------------------------
# Cancello: ammessi e paniere dal solo volume
# ---------------------------------------------------------------------------

def ora_piena(t: datetime) -> datetime:
    return t.replace(minute=0, second=0, microsecond=0)


def cancello(eventi: list, giri: list) -> tuple[list, list]:
    """(casi ammessi con il paniere, esclusi). Legge solo la colonna del volume in USDT (indice 7)."""
    abbinati = [e for e in eventi if e["simbolo"]]
    if not abbinati:
        return [], []
    simboli = sorted(set(universo()) | {e["simbolo"] for e in abbinati})
    giorni: set = set()
    for e in abbinati:
        fine = ora_piena(e["ora_vera"])
        giorni.update(giorni_fra(fine - timedelta(hours=24), fine - timedelta(hours=1)))
    files = scarica("klines", {s: giorni for s in simboli})
    t0 = int(datetime(min(giorni).year, min(giorni).month, min(giorni).day, tzinfo=UTC).timestamp() * 1000) // ORA_MS
    n = int((max(giorni) - min(giorni)).days + 1) * 24
    V = np.full((len(simboli), n), np.nan)
    for j, s in enumerate(simboli):
        for ts, (v,) in colonne(files[s], (7,)).items():
            i = ts // ORA_MS - t0
            if 0 <= i < n:
                V[j, i] = v
    indice = {s: j for j, s in enumerate(simboli)}
    ammessi, esclusi = [], []
    paniere_ok = set(universo())
    for e in abbinati:
        i = int(ora_piena(e["ora_vera"]).timestamp()) // 3600 - t0
        somma = V[:, i - 24:i].sum(axis=1)                 # NaN se manca anche una sola delle 24 candele
        v = somma[indice[e["simbolo"]]]
        e["volume_24h"] = None if np.isnan(v) else float(v)
        # la moneta si scambiava già prima della finestra ma manca una candela dentro: è un file mancante, non un volume basso (revisione, Medio 2)
        e["volume_mancante"] = bool(np.isnan(v) and not np.isnan(V[indice[e["simbolo"]], :max(i - 24, 0)]).all())
        if not v >= VOLUME_MINIMO:
            esclusi.append(e)
            continue
        lista = in_lista(e, giri)
        elenco = let.carica_elenco(e["ora_vera"].strftime("%Y-%m"))
        e["paniere"] = [s for s in simboli if s in paniere_ok and somma[indice[s]] >= VOLUME_MINIMO
                        and sigla_di(s, elenco) not in FUORI_PANIERE and sigla_di(s, elenco) not in lista
                        and sigla_di(s, None) not in lista]
        e["ingresso"] = mis.ingresso(e["ora_vera"])
        ammessi.append(e)
    ammessi.sort(key=lambda e: (e["ingresso"], e["ora_vera"], e["posizione"]))
    return ammessi, esclusi


def riassunto_cancello(ammessi: list, esclusi: list, conti: dict) -> dict:
    settimane = Counter("{}-S{:02d}".format(*e["ora_vera"].isocalendar()[:2]) for e in ammessi)
    pan = [len(e["paniere"]) for e in ammessi]
    return {**conti, "ammessi": len(ammessi), "sotto_volume_o_non_attivi": len(esclusi),
            "ammessi_per_settimana": dict(sorted(settimane.items())),
            "paniere_minimo": min(pan) if pan else None, "paniere_mediano": float(np.median(pan)) if pan else None,
            "paniere_massimo": max(pan) if pan else None,
            "eventi_con_paniere_sotto_30": sum(1 for x in pan if x < PANIERE_MINIMO),
            "giorni_diversi": len({e["ora_vera"].date() for e in ammessi}),
            "monete_diverse": len({e["simbolo"] for e in ammessi}),
            "simboli_evento_fuori_dai_tipi": sorted({e["simbolo"] for e in ammessi} - set(universo())),
            "si_puo_aprire": len(ammessi) >= CASI_PRIMO and bool(pan) and min(pan) >= PANIERE_MINIMO}


# ---------------------------------------------------------------------------
# Prezzi e funding
# ---------------------------------------------------------------------------

_TURNO, _ULTIMA = threading.Lock(), [0.0]


def funding_dal_registro(s: str, u: datetime, v: datetime) -> list | None:
    """I pagamenti veri in [u, v) dal registro pubblico di Binance; None se non risponde o se l'intervallo non è finito da dieci minuti. Una richiesta ogni 0,7 secondi (il limite è 500 ogni 5 minuti)."""
    if datetime.now(UTC) < v + timedelta(minutes=10):
        return None
    da, a = int(u.timestamp() * 1000), int(v.timestamp() * 1000)
    f = DATI / "funding_registro" / s / f"{da}-{a}.json"
    if not f.exists():
        out, inizio = [], da
        while inizio < a:
            with _TURNO:
                time.sleep(max(0.0, 0.7 - (time.monotonic() - _ULTIMA[0])))
                _ULTIMA[0] = time.monotonic()
                try:
                    r = requests.get(FUNDING_VERO, params={"symbol": s, "startTime": inizio, "endTime": a - 1, "limit": 1000}, headers={"User-Agent": "Mozilla/5.0"}, timeout=30)
                except requests.RequestException:
                    return None
            if r.status_code != 200:
                return None
            pagina = r.json()
            out += [[int(x["fundingTime"]) - int(x["fundingTime"]) % 1000, float(x["fundingRate"])] for x in pagina]
            if len(pagina) < 1000:
                break
            inizio = int(pagina[-1]["fundingTime"]) + 1
        if not out and a - da >= 8 * ORA_MS:                                # otto ore senza nessun pagamento: non è una risposta buona
            return None
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(json.dumps(out))
    return [(t, x) for t, x in json.loads(f.read_text())]


class Mercato:
    """Matrici orarie del mark (apertura, massimo, chiusura) e funding cumulabile, solo per le monete e i giorni chiesti."""

    def __init__(self, richieste: dict):
        giorni = set().union(*richieste.values())
        primo = min(giorni)
        self.t0 = int(datetime(primo.year, primo.month, primo.day, tzinfo=UTC).timestamp()) // 3600
        self.n = ((max(giorni) - primo).days + 1) * 24
        self.simboli = sorted(richieste)
        self.col = {s: j for j, s in enumerate(self.simboli)}
        files = scarica("markPriceKlines", richieste)
        self.O, self.H, self.C = (np.full((len(self.simboli), self.n), np.nan) for _ in range(3))
        for s, j in self.col.items():
            for ts, (o, h, c) in colonne(files[s], (1, 2, 4)).items():
                i = ts // ORA_MS - self.t0
                if 0 <= i < self.n:
                    self.O[j, i], self.H[j, i], self.C[j, i] = o, h, c
        # Dopo la cancellazione dal listino Binance pubblica ancora per settimane un prezzo mark che si muove, ma nessuno scambia più: da lì in poi i prezzi non esistono (revisione del programma, 31 dicembre 2026, Bloccante 1).
        # Tolta = dall'ultima ora con scambi il volume resta a zero per almeno ORE_SENZA_SCAMBI, fino alla fine dei giorni letti (due in più di quelli chiesti)
        self.fine_scambi: dict = {}
        ieri = datetime.now(UTC).date() - timedelta(days=1)
        volumi = scarica("klines", {s: {g + timedelta(days=k) for g in gg for k in range(3) if g + timedelta(days=k) <= ieri or k == 0} for s, gg in richieste.items()})
        for s, j in self.col.items():
            v = {ts // ORA_MS: x for ts, (x,) in colonne(volumi[s], (7,)).items()}
            vive = [i for i, x in v.items() if x > 0]
            if vive and max(v) - max(vive) >= ORE_SENZA_SCAMBI:
                k = max(vive) - self.t0
                self.fine_scambi[s] = self.quando(k + 1)
                for A in (self.O, self.H, self.C):
                    A[j, max(k + 1, 0):] = np.nan
        # ultimo prezzo noto prima dell'ora x (per le monete tolte e i buchi)
        visti = np.where(~np.isnan(self.C), np.arange(self.n), -1)
        self.ultimo = np.maximum.accumulate(visti, axis=1)
        self.fine_file = np.where((~np.isnan(self.C)).any(axis=1), self.ultimo[:, -1], -1)
        self._funding: dict = {}
        self.senza_funding_vero: set = set()

    def ora(self, t: datetime) -> int:
        return int(t.timestamp()) // 3600 - self.t0

    def quando(self, i: int) -> datetime:
        return datetime.fromtimestamp((self.t0 + i) * 3600, UTC)

    def tolta(self, j: int, x: int) -> bool:
        """Nessun prezzo dall'ora x in poi, Bitcoin invece c'è, e l'ultima candela è vecchia di almeno 4 giorni (non è un file in ritardo)."""
        ultima = self.fine_file[j]
        return bool(0 <= ultima < x and self.fine_file[self.col["BTCUSDT"]] >= x
                    and datetime.now(UTC) - self.quando(ultima) >= timedelta(days=4))

    def prezzo_uscita(self, j: int, x: int) -> float:
        """Apertura dell'ora x; se manca, l'ultima chiusura precedente."""
        if x < self.n and not np.isnan(self.O[j, x]):
            return self.O[j, x]
        k = self.ultimo[j, min(x, self.n) - 1]
        return self.C[j, k] if k >= 0 else np.nan

    # --- funding: un registro per moneta, vero dal mese di Binance, stimato dal premio dove il mese manca ---
    def prepara_funding(self, intervalli: dict) -> None:
        """intervalli: {simbolo: (da, a)}."""
        def uno(coppia):
            s, (da, a) = coppia
            return s, self._registro_funding(s, da, a)

        with ThreadPoolExecutor(max_workers=12) as pool:
            self._funding.update(pool.map(uno, sorted(intervalli.items())))

    def _registro_funding(self, s: str, da: datetime, a: datetime):
        a = max(da, min(a, self.fine_scambi.get(s, a)))                  # una moneta tolta dal listino non paga più
        righe, buchi, stimati = [], [], []
        inizio = datetime(da.year, da.month, 1, tzinfo=UTC)
        while inizio < a:
            fine_mese = datetime(inizio.year + (inizio.month == 12), inizio.month % 12 + 1, 1, tzinfo=UTC)
            u, v = max(da, inizio), min(a, fine_mese)
            veri = mis.funding_mese(s, inizio.year, inizio.month, {})
            if veri and max(t for t, _ in veri) >= int(v.timestamp() * 1000) - 8 * ORA_MS:
                righe += [(t, x) for t, x in veri if u.timestamp() * 1000 <= t < v.timestamp() * 1000]
            elif (dal_registro := funding_dal_registro(s, u, v)) is not None:
                righe += dal_registro
            else:
                self.senza_funding_vero.add(f"{s} {inizio:%Y-%m}")
                st, mancanti = self._stima(s, u, v)
                righe += st
                stimati += [t for t, _ in st]
                buchi += mancanti
            inizio = fine_mese
        righe.sort()
        t = np.array([r[0] for r in righe], dtype=np.int64)
        return t, np.concatenate([[0.0], np.cumsum([r[1] for r in righe])]), np.array(buchi, dtype=np.int64), np.array(stimati, dtype=np.int64)

    def _stima(self, s: str, u: datetime, v: datetime):
        from research.programma6.paper.aggiorna import funding_da_premio
        p = mis.premio_serie(s, u, v, {})
        out, mancanti = [], []
        k = int(u.timestamp()) // 3600 // 8 - 1
        while (k + 1) * 8 * 3600 < v.timestamp():
            regola = (k + 1) * 8 * 3600
            if regola >= u.timestamp():
                parte = p[(p.index // 8) == k] if not p.empty else p
                if len(parte) < 8:
                    mancanti.append(regola * 1000)
                else:
                    out.append((regola * 1000, float(funding_da_premio(parte).iloc[0])))
            k += 1
        return out, mancanti

    def funding(self, s: str, da: datetime, a: datetime):
        """(somma dei tassi in [da, a) o None, stimato?)."""
        t, cum, buchi, stimati = self._funding[s]
        x, y = int(da.timestamp() * 1000), int(a.timestamp() * 1000)
        if ((buchi >= x) & (buchi < y)).any():
            return None, False
        i, k = np.searchsorted(t, [x, y])
        return float(cum[k] - cum[i]), bool(((stimati >= x) & (stimati < y)).any())


# ---------------------------------------------------------------------------
# Un caso
# ---------------------------------------------------------------------------

def venduta(m: Mercato, s: str, ingresso: datetime, con_stop: bool = True, scarto: float = SCARTO_STOP) -> dict | None:
    """La moneta venduta: prezzo d'uscita, ora d'uscita del paniere e del funding. None se mancano i prezzi."""
    j, i0 = m.col.get(s), m.ora(ingresso)
    if j is None or i0 + ORE >= m.n or np.isnan(m.O[j, i0]):
        return None
    p0 = m.O[j, i0]
    soglia = p0 * (1 + STOP)
    for h in range(ORE + 1):
        x = i0 + h
        o, alto = m.O[j, x], m.H[j, x]
        if np.isnan(o):
            if m.tolta(j, x):                               # tolta dal listino: ultimo prezzo
                k = m.ultimo[j, x]
                return {"p0": p0, "uscita": m.C[j, k], "h": h, "x_paniere": x, "fine_funding": x, "stop": False, "tolta": True}
            return None                                     # buco in mezzo: senza prezzi
        if h == ORE:
            if con_stop and o >= soglia:
                return {"p0": p0, "uscita": o * (1 + scarto), "h": h, "x_paniere": x, "fine_funding": x, "stop": True, "tolta": False}
            return {"p0": p0, "uscita": o, "h": h, "x_paniere": x, "fine_funding": x, "stop": False, "tolta": False}
        if con_stop and o >= soglia:
            return {"p0": p0, "uscita": o * (1 + scarto), "h": h, "x_paniere": x + 1, "fine_funding": x, "stop": True, "tolta": False}
        if con_stop and alto >= soglia:
            return {"p0": p0, "uscita": soglia * (1 + scarto), "h": h, "x_paniere": x + 1, "fine_funding": x + 1, "stop": True, "tolta": False}
    return None


def paniere(m: Mercato, membri: list, ingresso: datetime, x: int, memo: dict) -> dict:
    """Guadagno medio (a parti uguali) e funding medio del paniere comprato all'ingresso e venduto all'apertura dell'ora x."""
    if x not in memo:
        i0 = m.ora(ingresso)
        r, f, senza_funding, stimati, senza_ingresso, vecchi = [], [], 0, 0, 0, 0
        for s in membri:
            j = m.col[s]
            if np.isnan(m.O[j, i0]):
                senza_ingresso += 1
                continue
            vecchi += bool(x >= m.n or np.isnan(m.O[j, x]))
            r.append(m.prezzo_uscita(j, x) / m.O[j, i0] - 1)
            fs, st = m.funding(s, ingresso, m.quando(x))
            if fs is None:
                senza_funding += 1
            else:
                f.append(fs)
                stimati += st
        memo[x] = {"r": float(np.mean(r)) if r else None, "f": float(np.mean(f)) if f else 0.0, "monete": len(r),
                   "senza_funding": senza_funding, "stimati": stimati, "senza_prezzo_d_ingresso": senza_ingresso,
                   "ultimo_prezzo": vecchi}
    return memo[x]


def caso(m: Mercato, s: str, ingresso: datetime, membri: list, memo: dict, scarto: float = SCARTO_STOP) -> dict | None:
    v = venduta(m, s, ingresso, scarto=scarto)
    if v is None:
        return None
    pb = paniere(m, membri, ingresso, v["x_paniere"], memo)
    fs, st = m.funding(s, ingresso, m.quando(v["fine_funding"]))
    if pb["r"] is None or fs is None:
        return None
    rv = 1 - v["uscita"] / v["p0"]
    netto = rv + pb["r"] - SPESA_VENDUTA - SPESA_PANIERE + fs - pb["f"]
    return {"netto": float(netto), "lordo": float(rv + pb["r"]), "venduta_prezzo": float(rv), "paniere_prezzo": pb["r"],
            "funding_venduta": fs, "funding_paniere": pb["f"], "stop": v["stop"], "ore": v["x_paniere"] - m.ora(ingresso),
            "x_paniere": v["x_paniere"], "tolta": v["tolta"], "funding_stimato": bool(st or pb["stimati"]),
            "paniere_monete": pb["monete"], "paniere_senza_funding": pb["senza_funding"],
            "paniere_senza_prezzo": pb["senza_prezzo_d_ingresso"], "paniere_ultimo_prezzo": pb["ultimo_prezzo"], "sola_venduta": float(rv - SPESA_VENDUTA + fs)}


def prepara_mercato(casi: list, adesso: datetime) -> Mercato:
    richieste: dict = {}
    finestre: dict = {}
    for e in casi:
        ing = e["ingresso"]
        fino = min(ing + timedelta(hours=ORE + 1), adesso)
        for s in [e["simbolo"]] + e["paniere"]:
            richieste.setdefault(s, set()).update(giorni_fra(ing, fino))
            a, b = finestre.get(s, (ing, fino))
            finestre[s] = (min(a, ing), max(b, fino))
        richieste[e["simbolo"]].update(giorni_fra(ing - timedelta(hours=24), ing))
    richieste.setdefault("BTCUSDT", set()).update(set().union(*richieste.values()))   # calendario e parità
    for e in casi:
        a, b = finestre.get("BTCUSDT", (e["ingresso"], e["ingresso"] + timedelta(hours=ORE)))
        finestre["BTCUSDT"] = (min(a, e["ingresso"]), max(b, min(e["ingresso"] + timedelta(hours=ORE + 1), adesso)))
    m = Mercato(richieste)
    m.prepara_funding(finestre)
    return m


def calcola(m: Mercato, casi: list, adesso: datetime) -> dict:
    """Mette in ogni caso finito il risultato ("r"), o None. Ritorna i conteggi."""
    conti = Counter()
    for e in casi:
        e["memo"] = {}
        e["finito"] = e["ingresso"] + timedelta(hours=ORE + 1) <= adesso
        # anche un caso fermato presto dallo stop aspetta che le sue 72 ore siano pubblicate: se no l'estrazione a caso, che usa
        # la stessa finestra, pescherebbe solo fra le monete fermate
        x = m.ora(e["ingresso"]) + ORE
        pubblicato = x < m.n and not np.isnan(m.O[m.col["BTCUSDT"], x])
        e["r"] = caso(m, e["simbolo"], e["ingresso"], e["paniere"], e["memo"]) if pubblicato else None
        conti["completi" if e["r"] else ("finiti_senza_dati" if e["finito"] else "non_finiti")] += 1
    return dict(conti)


# ---------------------------------------------------------------------------
# Giudizio
# ---------------------------------------------------------------------------

def contro_il_caso(m: Mercato, completi: list) -> dict:
    rng = np.random.default_rng(SEME)
    giorni: dict = {}
    for e in completi:
        giorni.setdefault(e["ora_vera"].date(), []).append(e)
    somme = np.zeros(ESTRAZIONI)
    candidati_minimo, quota_minima = None, 1.0
    for _, lista in sorted(giorni.items()):
        valori = []
        for e in lista:
            v = {}
            for s in e["paniere"]:
                if s in ("BTCUSDT", "ETHUSDT"):
                    continue
                r = caso(m, s, e["ingresso"], e["paniere"], e["memo"])
                if r is not None:
                    v[s] = r["netto"]
            valori.append(v)
            candidati_minimo = len(v) if candidati_minimo is None else min(candidati_minimo, len(v))
            quota_minima = min(quota_minima, len(v) / max(1, len([s for s in e["paniere"] if s not in ("BTCUSDT", "ETHUSDT")])))
        unione = sorted(set().union(*[set(v) for v in valori]))
        T = np.array([[v.get(s, np.nan) for s in unione] for v in valori])
        for d in range(ESTRAZIONI):
            usate = np.zeros(len(unione), bool)
            for k in rng.permutation(len(lista)):
                liberi = np.flatnonzero(~np.isnan(T[k]) & ~usate)
                scelta = liberi[rng.integers(len(liberi))]
                usate[scelta] = True
                somme[d] += T[k, scelta]
    medie = somme / len(completi)
    vera = float(np.mean([e["r"]["netto"] for e in completi]))
    return {"media_vera": vera, "media_delle_estrazioni": float(medie.mean()), "percentile_97_7": float(np.quantile(medie, QUOTA_CASO)),
            "quota_battuta": float((vera > medie).mean()), "candidati_minimo": candidati_minimo,
            "quota_minima_di_candidati_con_dati": quota_minima}


def giudizio(m: Mercato, casi: list, soglia_casi: int) -> dict:
    completi = [e for e in casi if e["r"]]
    mancanti = [f"{e['simbolo']} {e['ingresso']:%m-%d %H:%M}" for e in casi if e["finito"] and not e["r"]]
    if mancanti:
        return {"esito": "rimandato: casi finiti senza dati", "senza_dati": mancanti, "completi": len(completi)}
    if len(completi) < soglia_casi:
        return {"esito": f"rimandato: meno di {soglia_casi} casi completi", "completi": len(completi)}
    x = np.array([e["r"]["netto"] for e in completi])
    doppie = x - SPESA_VENDUTA - SPESA_PANIERE
    senza3 = np.sort(x)[:-3]
    caso_ = contro_il_caso(m, completi)
    punti = {
        "1_casi": len(completi) >= soglia_casi,
        "2_media_almeno_1%": bool(x.mean() >= MEDIA_MINIMA),
        "3_direzione_almeno_55%": bool(np.mean([e["r"]["lordo"] > 0 for e in completi]) >= QUOTA_MINIMA),
        "4_contro_il_caso": caso_["quota_battuta"] >= QUOTA_CASO,
        "5_senza_tre_migliori_e_spese_doppie": bool(senza3.mean() > 0 and doppie.mean() > 0),
    }
    return {"esito": "passa" if all(punti.values()) else "non passa", "punti": punti, "completi": len(completi),
            "media": float(x.mean()), "direzione_giusta": float(np.mean([e["r"]["lordo"] > 0 for e in completi])),
            "media_senza_tre_migliori": float(senza3.mean()), "media_spese_doppie": float(doppie.mean()),
            "media_senza_tre_e_doppie_insieme": float((senza3 - SPESA_VENDUTA - SPESA_PANIERE).mean()), "contro_il_caso": caso_}


def conto(m: Mercato, casi: list) -> dict:
    """Conto da 1.000 USDT, descrittivo."""
    aperti, presi, saltati = [], [], 0
    for e in sorted((e for e in casi if e["r"]), key=lambda e: (e["ingresso"], e["ora_vera"], e["posizione"])):
        i0 = m.ora(e["ingresso"])
        aperti = [f for f in aperti if f > i0]
        if len(aperti) >= INSIEME:
            saltati += 1
            continue
        aperti.append(e["r"]["x_paniere"])
        presi.append(e)
    if not presi:
        return {"casi": 0, "saltati": saltati}
    ogni_ora = np.full(m.n + 1, CONTO)
    for e in presi:
        r, i0 = e["r"], m.ora(e["ingresso"])
        j = m.col[e["simbolo"]]
        membri = [m.col[s] for s in e["paniere"] if not np.isnan(m.O[m.col[s], i0])]
        for x in range(i0 + 1, r["x_paniere"]):
            pz = np.array([m.prezzo_uscita(k, x) for k in membri]) / m.O[membri, i0] - 1
            rv = 1 - m.prezzo_uscita(j, x) / m.O[j, i0]          # fino all'uscita del paniere, segnata al mercato
            ogni_ora[x] += LATO * (rv + pz.mean() - SPESA_VENDUTA - SPESA_PANIERE)
        ogni_ora[r["x_paniere"]:] += LATO * r["netto"]
    chiusi = np.cumsum([CONTO] + [LATO * e["r"]["netto"] for e in sorted(presi, key=lambda e: e["r"]["x_paniere"])])
    def discesa(y):
        return float((y / np.maximum.accumulate(y) - 1).min())
    peggio = min(presi, key=lambda e: e["r"]["netto"])
    return {"casi": len(presi), "saltati": saltati, "guadagno_usdt": float(chiusi[-1] - CONTO),
            "discesa_a_casi_chiusi": discesa(chiusi), "discesa_segnata_ogni_ora": discesa(ogni_ora),
            "caso_peggiore": {"simbolo": peggio["simbolo"], "usdt": LATO * peggio["r"]["netto"]}}


def descrittivo(m: Mercato, casi: list) -> dict:
    completi = [e for e in casi if e["r"]]
    if not completi:
        return {}
    for e in completi:
        ing = e["ingresso"]
        j, a, b = m.col[e["simbolo"]], m.ora(ing - timedelta(hours=24)), m.ora(ing)
        e["salita_24h"] = float(m.O[j, b] / m.O[j, a] - 1) if a >= 0 and not np.isnan(m.O[j, a]) else None

    def gruppo(f):
        x = [e["r"]["netto"] for e in completi if f(e)]
        return {"casi": len(x), "media": float(np.mean(x)) if x else None}

    senza_stop = []
    for e in completi:
        v = venduta(m, e["simbolo"], e["ingresso"], con_stop=False)
        f = None if v is None else m.funding(e["simbolo"], e["ingresso"], m.quando(v["fine_funding"]))[0]
        if f is not None:
            senza_stop.append(1 - v["uscita"] / v["p0"] - SPESA_VENDUTA + f)
    scarto5 = [caso(m, e["simbolo"], e["ingresso"], e["paniere"], e["memo"], scarto=0.05)["netto"] for e in completi]
    settimane = sorted({e["ora_vera"].isocalendar()[:2] for e in completi})
    return {
        "per_settimana": {f"{a}-S{s:02d}": gruppo(lambda e: e["ora_vera"].isocalendar()[:2] == (a, s)) for a, s in settimane},
        "rango_sotto_300": gruppo(lambda e: e["rango"] < 300), "rango_300_o_piu": gruppo(lambda e: e["rango"] >= 300),
        "salita_oltre_15%": gruppo(lambda e: e["salita_24h"] is not None and e["salita_24h"] > 0.15),
        "salita_fino_a_15%": gruppo(lambda e: e["salita_24h"] is not None and e["salita_24h"] <= 0.15),
        "salita_non_nota": gruppo(lambda e: e["salita_24h"] is None),
        "stop": sum(e["r"]["stop"] for e in completi), "media_con_scarto_5%_allo_stop": float(np.mean(scarto5)),
        "caso_peggiore": float(min(e["r"]["netto"] for e in completi)),
        "sola_venduta_media": float(np.mean([e["r"]["sola_venduta"] for e in completi])),
        "sola_venduta_senza_stop_media": float(np.mean(senza_stop)) if senza_stop else None,
        "sola_venduta_senza_stop_casi": len(senza_stop),
        "casi_con_funding_stimato": sum(e["r"]["funding_stimato"] for e in completi),
        "venduta_tolta_dal_listino": sum(e["r"]["tolta"] for e in completi),
    }


# ---------------------------------------------------------------------------
# Parità con la 255 (solo nella prova a secco)
# ---------------------------------------------------------------------------

def parita(m: Mercato, casi: list) -> dict:
    """Sola venduta senza stop più il Bitcoin comprato: deve coincidere con «giù» a 72 ore di `misura.json`."""
    vecchi = json.loads((let.CARTELLA / "misura.json").read_text())["casi"]
    miei = {(e["simbolo"], e["ora_vera"].isoformat()): e for e in casi}
    righe, solo_255, differenze = [], [], []
    for c in vecchi:
        mm = (c.get("misure") or {}).get("72")
        if not mm or datetime.fromisoformat(c["ora_vera"]) >= PROVA_A:
            continue
        e = miei.get((c["simbolo"], c["ora_vera"]))
        v = None if e is None else venduta(m, e["simbolo"], e["ingresso"], con_stop=False)
        if v is None:
            solo_255.append(f"{c['simbolo']} {c['ora_vera']}")
            continue
        fine = e["ingresso"] + timedelta(hours=ORE)
        fc, fb = m.funding(e["simbolo"], e["ingresso"], fine)[0], m.funding("BTCUSDT", e["ingresso"], fine)[0]
        i0, b = m.ora(e["ingresso"]), m.col["BTCUSDT"]
        rb = m.O[b, i0 + ORE] / m.O[b, i0] - 1
        mio = (1 - v["uscita"] / v["p0"]) + rb - SPESA_VENDUTA + fc - fb
        d = float(mio - mm["giù"]["netto"])
        differenze.append(abs(d))
        righe.append({"simbolo": e["simbolo"], "ora_vera": c["ora_vera"], "339": float(mio), "255": mm["giù"]["netto"], "differenza": d})
    senza_255 = [k[0] for k, e in miei.items() if e["r"] and not any(r["simbolo"] == k[0] and r["ora_vera"] == k[1] for r in righe)]
    return {"confrontati": len(righe), "differenza_massima": max(differenze) if differenze else None,
            "uguali_entro_1e-9": sum(d < 1e-9 for d in differenze), "nella_255_e_non_qui": solo_255,
            "qui_e_senza_72_ore_nella_255": senza_255, "casi": righe}


def controllo_indipendente(m: Mercato, casi: list) -> dict:
    """Stop e paniere rifatti con un ciclo semplice, senza le funzioni di sopra."""
    massimo, n = 0.0, 0
    for e in casi:
        if not e["r"] or e["r"]["tolta"]:
            continue
        i0, j = m.ora(e["ingresso"]), m.col[e["simbolo"]]
        p0, uscita, x = m.O[j, i0], None, i0 + ORE
        for h in range(i0, i0 + ORE):
            if m.H[j, h] >= 1.25 * p0:
                uscita, x = max(1.25 * p0, m.O[j, h]) * 1.01, h + 1
                break
        if uscita is None:
            o = m.O[j, i0 + ORE]
            uscita = o * 1.01 if o >= 1.25 * p0 else o
        r = [m.prezzo_uscita(m.col[s], x) / m.O[m.col[s], i0] - 1 for s in e["paniere"] if not np.isnan(m.O[m.col[s], i0])]
        massimo = max(massimo, abs((1 - uscita / p0) + sum(r) / len(r) - e["r"]["lordo"]))
        n += 1
    return {"casi": n, "differenza_massima_lordo": float(massimo)}


# ---------------------------------------------------------------------------
# Modi
# ---------------------------------------------------------------------------

def scrivi(nome: str, dati: dict) -> Path:
    USCITA.mkdir(parents=True, exist_ok=True)
    f = USCITA / f"{nome}.json"
    f.write_text(json.dumps({"prova": 339, "seme": SEME, "generato": datetime.now(UTC).isoformat(timespec="seconds"),
                             "letture_delle_regole": LETTURE, **dati}, indent=1, ensure_ascii=False, default=str))
    return f


def annota(modo: str, n: int, misure: dict, esito: str, note: str = "") -> None:
    registra(ID, modo, {"stop": STOP, "ore": ORE, "scarto_stop": SCARTO_STOP, "spese": [SPESA_VENDUTA, SPESA_PANIERE],
                        "volume_minimo": VOLUME_MINIMO, "modo": modo}, "1h", n, misure, esito, note, seme=SEME)


def pubblico(e: dict) -> dict:
    return {k: e.get(k) for k in ("simbolo", "sigla", "ora_vera", "ingresso", "rango", "posizione", "volume_24h")} | {
        "paniere_monete": len(e["paniere"])}


def modo_cancello() -> None:
    ev, giri, conti = leggi_eventi(PRIMO_DA, PRIMO_A)
    ammessi, esclusi = cancello(ev, giri)
    r = riassunto_cancello(ammessi, esclusi, conti)
    scrivi("cancello", {"cancello": r, "casi": [pubblico(e) for e in ammessi]})
    annota("cancello", r["ammessi"], r, "cancello", "solo nomi, date e volumi; nessun prezzo")
    for k in ("prime_entrate", "con_perpetuo", "scartate_per_motivo", "sotto_volume_o_non_attivi", "ammessi", "ammessi_per_settimana",
              "paniere_minimo", "paniere_mediano", "paniere_massimo", "eventi_con_paniere_sotto_30", "giorni_diversi", "monete_diverse",
              "simboli_evento_fuori_dai_tipi", "ritardo_commit_ore_massimo", "si_puo_aprire"):
        print(f"{k}: {r[k]}")


def modo_prova() -> None:
    adesso = datetime.now(UTC)
    ev, giri, conti = leggi_eventi(PROVA_DA, PROVA_A)
    ammessi, _ = cancello(ev, giri)
    ammessi = [e for e in ammessi if e["ingresso"] + timedelta(hours=ORE + 1) <= adesso]
    m = prepara_mercato(ammessi, adesso)
    stato = calcola(m, ammessi, adesso)
    par, ind = parita(m, ammessi), controllo_indipendente(m, ammessi)
    # giudizio, conto e parti a sé si eseguono per provare il codice e i tempi; i numeri NON si scrivono (casi della 255, non si giudicano)
    inizio = datetime.now(UTC)
    completi = [e for e in ammessi if e["r"]]
    caso_ = contro_il_caso(m, completi)
    conto_, desc = conto(m, ammessi), descrittivo(m, ammessi)
    tecnico = {"secondi_estrazioni_e_parti_a_se": (datetime.now(UTC) - inizio).total_seconds(), "candidati_minimo": caso_["candidati_minimo"],
               "quota_minima_di_candidati_con_dati": caso_["quota_minima_di_candidati_con_dati"],
               "stop": desc["stop"], "casi_con_funding_stimato": desc["casi_con_funding_stimato"], "conto_casi_presi": conto_["casi"],
               "conto_saltati": conto_["saltati"], "venduta_tolta": desc["venduta_tolta_dal_listino"],
               "paniere_senza_funding_massimo": max((e["r"]["paniere_senza_funding"] for e in completi), default=0),
               "paniere_senza_prezzo_massimo": max((e["r"]["paniere_senza_prezzo"] for e in completi), default=0),
               "paniere_ultimo_prezzo_massimo": max((e["r"]["paniere_ultimo_prezzo"] for e in completi), default=0)}
    scrivi("prova", {"conti": conti, "stato": stato, "parita": par, "controllo_indipendente": ind, "tecnico": tecnico})
    annota("prova_a_secco", stato.get("completi", 0),
           {k: par[k] for k in ("confrontati", "differenza_massima", "uguali_entro_1e-9")} | ind | tecnico,
           "prova a secco", "casi della 255 già visti (18-27 dicembre), non giudicati")
    print(f"eventi {conti['prime_entrate']}, ammessi finiti {len(ammessi)}, stato {stato}")
    for k in ("confrontati", "uguali_entro_1e-9", "differenza_massima", "nella_255_e_non_qui", "qui_e_senza_72_ore_nella_255"):
        print(f"parità {k}: {par[k]}")
    print(f"controllo indipendente: {ind}")
    print(f"tecnico: {tecnico}")


def _committato() -> bool:
    ff = [str(Path(m.__file__).resolve().relative_to(RADICE)) for m in (mis, let)] + [str(Path(__file__).resolve().relative_to(RADICE))]
    noto = subprocess.run(["git", "ls-files", "--error-unmatch", *ff], cwd=RADICE, capture_output=True).returncode == 0
    return noto and subprocess.run(["git", "diff", "--quiet", "HEAD", "--", *ff], cwd=RADICE).returncode == 0


def modo_giudizio(nome: str, da: datetime, a: datetime | None, soglia_casi: int) -> None:
    vecchio = USCITA / f"{nome}.json"
    if vecchio.exists() and json.loads(vecchio.read_text())["giudizio"]["esito"] in ("passa", "non passa"):
        raise SystemExit(f"{vecchio.name} ha già un giudizio: si fa una volta sola.")
    adesso = datetime.now(UTC)
    ev, giri, conti = leggi_eventi(da, a)
    ammessi, esclusi = cancello(ev, giri)
    r = riassunto_cancello(ammessi, esclusi, conti)
    if senza := [f"{e['simbolo']} {e['ora_vera']:%m-%d %H:%M}" for e in esclusi
                 if e.get("volume_mancante") and mis.ingresso(e["ora_vera"]) + timedelta(hours=ORE + 1) <= adesso]:   # solo i casi già finiti: i file di ieri e di oggi non sono ancora usciti
        raise SystemExit(f"file dei volumi mancante per {len(senza)} entrate ({', '.join(senza[:6])}): completare i dati, nessun rendimento calcolato.")
    if nome == "apri" and not r["si_puo_aprire"]:
        annota(nome, r["ammessi"], r, "non aperto", "cancello non superato")
        raise SystemExit(f"cancello non superato ({r['ammessi']} casi, paniere minimo {r['paniere_minimo']}): non si apre.")
    if not ammessi:
        print("nessun caso ammesso")
        return
    if nome == "avanti" and sum(e["ingresso"] + timedelta(hours=ORE + 1) <= adesso for e in ammessi) < soglia_casi:
        # prima dei 100 casi finiti non si legge nessun prezzo
        scrivi(nome, {"cancello": r, "giudizio": {"esito": "rimandato: meno di 100 casi finiti"}})
        print(f"avanti: ammessi {len(ammessi)}, meno di {soglia_casi} finiti: nessun prezzo letto")
        return
    if nome == "avanti":                                    # i primi 100 finiti, in ordine di ingresso
        ammessi = [e for e in ammessi if e["ingresso"] + timedelta(hours=ORE + 1) <= adesso][:soglia_casi]
    try:
        m = prepara_mercato(ammessi, adesso)
        if m.senza_funding_vero:                            # nessun giudizio con un funding stimato (revisione, Medio 1)
            raise SystemExit(f"funding vero mancante per {len(m.senza_funding_vero)} monete-mese ({', '.join(sorted(m.senza_funding_vero)[:6])}): nessun rendimento calcolato.")
        stato = calcola(m, ammessi, adesso)
        g = giudizio(m, ammessi, soglia_casi)
        finale = g["esito"] in ("passa", "non passa")
        dati = {"cancello": r, "stato": stato, "giudizio": g}
        if finale:                                          # un giudizio rimandato non mostra i rendimenti
            dati |= {"conto": conto(m, ammessi), "a_parte": descrittivo(m, ammessi),
                     "casi": [pubblico(e) | (e["r"] or {}) for e in ammessi]}
    except Exception as errore:
        annota(nome, r["ammessi"], {}, "errore", repr(errore)[:300])
        raise
    scrivi(nome, dati)
    annota(nome, g["completi"], {k: v for k, v in g.items() if k != "senza_dati"}, g["esito"])
    print(json.dumps(g, ensure_ascii=False, indent=1))
    if finale:
        print("conto:", json.dumps(dati["conto"], ensure_ascii=False))


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    modo = argv[0] if len(argv) == 1 else ""
    mis._scarica = _scarica
    if modo == "cancello":
        modo_cancello()
    elif modo == "prova":
        modo_prova()
    elif modo == "apri":
        if not CONSENSO.exists():                            # prima di qualunque scaricamento o prezzo
            print(f"manca {CONSENSO.relative_to(RADICE)}: il primo gruppo non si apre.")
            return 2
        if not _committato():
            print("il programma non è committato senza modifiche: il primo gruppo non si apre.")
            return 2
        modo_giudizio("apri", PRIMO_DA, PRIMO_A, CASI_PRIMO)
    elif modo == "avanti":
        modo_giudizio("avanti", AVANTI_DA, None, CASI_AVANTI)
    else:
        print(__doc__)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
