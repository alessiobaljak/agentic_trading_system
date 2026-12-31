"""Il paper di F5 eseguito dal bot (docs/backlog.md, P16).

F5 e' il funding fra monete con la banda (research/programma6/VENTIQUATTRESIMA.md; nel paper di ricerca dal 20 ottobre
2026, research/programma6/paper/REGOLE.md). Qui le stesse regole girano sulla macchina con i dati di Binance del momento:

* ogni **lunedi' alle 00:05 UTC**, con i dati fino alla domenica: l'universo delle 100 monete piu' scambiate (mediana del
  volume dei 30 giorni almeno 2 milioni di USDT, almeno 200 giorni di vita, la candela e il volume della domenica, contratti
  che sono monete), il segnale −funding dei 7 giorni, la volatilita' dei 30 giorni; long fra il 20% con il segnale piu' alto,
  short fra il 20% piu' basso, e si resta finche' non si esce oltre il 40% (la banda); pesi secondo l'inverso della
  volatilita', ogni lato al 100% del capitale;
* le operazioni sono **simulate**: ogni variazione e' un **ordine limite al prezzo mark delle 00:05**, valido un'ora
  (research/programma6/CINQUANTASEIESIMA.md, voce P17 del backlog): eseguito se in quell'ora il prezzo mark va oltre il
  livello (minimo sotto per chi compra, massimo sopra per chi vende), commissione 0,02%; altrimenti a mercato alla fine
  dell'ora, con commissione 0,05%, scarto (0,01% BTC, ETH, SOL; 0,02% le altre) e il movimento dell'ora contro. Fino al
  controllo dell'ora si conta lo 0,02%; accanto si tiene il costo che si sarebbe pagato tutto a mercato alle 00:05, per il
  confronto. Le posizioni restano per la settimana e pagano o incassano il **funding vero** di ogni regolamento. Nessun
  ordine vero: questo modulo non usa le chiavi e non chiama mai gli indirizzi degli ordini;
* il primo lunedi' la banda parte dalle posizioni di F5 del paper di ricerca della settimana prima (`paper.json`), cosi'
  il bot tiene da subito le stesse monete della ricerca;
* acceso solo se esiste il file `ops/paper_f5_acceso` (un interruttore suo: lo STOP della dashboard ferma il vecchio paper,
  non questo); lo stato sta in `data/paper_f5.json` sulla macchina e su RTDB in `/paper_f5`.

Le funzioni pure (`universo`, `sigma_30`, `funding_7`, `pesi_banda`) rifanno quelle della ricerca (`terza.pannello_settimane`,
`ottava.sigma_30`, `sesta.funding_7`, `ventiquattresima.pesi_banda`); `tests/test_paper_f5.py` le confronta sugli stessi
dati. Una differenza voluta: qui il funding dei 7 giorni e' la somma esatta, nella ricerca la differenza di due somme
cumulate; alle parita' (molte monete al funding di base, 0,01% a regolamento) l'arrotondamento della ricerca decide l'ordine
e qualche moneta al bordo della banda puo' cambiare.

27 novembre 2026 (audit del 26 novembre), due cambi che valgono dal primo riavvio del bot con questo codice:

* **la finestra degli ordini limite** (ordini-3): prima partiva dall'inizio del giro (``now``), cioè 3-4 minuti prima della lettura
  del prezzo mark (lo scarico dei dati a mezzanotte), e il paper contava come eseguiti a limite anche ordini che il prezzo aveva
  toccato solo prima di esistere (misura dell'audit: 0,6% di ordini non eseguiti contro 3,4-5,0% con la finestra giusta, circa 3-5
  punti base del valore scambiato). Ora la finestra parte dal primo minuto pieno dopo la lettura dei prezzi e dura un'ora; ``now``
  resta l'ora del funding. Per G1, G11, G1 neutra e F5 il metro del paper diventa un po' più severo da quel giorno: circa −0,01
  punti al giorno per G1 (stima dell'audit), meno per F5, che scambia una volta a settimana;
* **la lettura di ogni ora** (ordini-1, solo G1): a ogni ora piena l'equity, le quantità e il prezzo mark del mercato vero in
  `/paper_g1/ore/{AAAA-MM-GG}/{HH}`, come il demo in `/demo_binance/ore` (`demo_binance.DemoG1.lettura_oraria`), per dividere la
  differenza fra demo e paper. Solo scritture, nessun ordine.
"""
from __future__ import annotations

import calendar
import json
import os
import time
from pathlib import Path
from typing import Callable, Optional

import numpy as np
import pandas as pd
import requests

from research.programma6.esclusi import ESCLUSI

RADICE = Path(__file__).resolve().parents[2]
INTERRUTTORE = RADICE / "ops" / "paper_f5_acceso"
FILE_STATO = RADICE / "data" / "paper_f5.json"
PAPER_RICERCA = RADICE / "research" / "programma6" / "paper" / "paper.json"
FAPI = "https://fapi.binance.com"
CAPITALE = 10_000.0
N_UNIVERSO, STORIA_MIN, VOLUME_MIN, MIN_MONETE = 100, 200, 2e6, 20
ENTRA, RESTA = 0.20, 0.40
TAKER, MAKER = 0.0005, 0.0002
VALIDITA_LIMITE_MS = 3_600_000  # un ordine limite vale un'ora, poi a mercato (prova 56)
SCARTO, SCARTO_ALTRE = {"BTCUSDT": 0.0001, "ETHUSDT": 0.0001, "SOLUSDT": 0.0001}, 0.0002
ORA_RIBILANCIO_S = 300          # lunedi' 00:05 UTC
OGNI_VALUTAZIONE_S = 3600
ATTESA_DOPO_ERRORE_S = 1800     # un ribilancio o una prova non riusciti si riprovano dopo 30 minuti, non a ogni giro
RINVII_PER_DATI = 2             # per poche monete non lette (candele o funding) la decisione si rinvia al massimo due volte (un'ora), poi si decide senza di loro
CANDELE_MUTE_AMMESSE = 5        # fino a cinque monete non tenute senza candele non fermano la decisione: una su 500 contratti può sempre mancare
GIORNO_MS = 86_400_000
# il funding regolato (12 novembre 2026, confronto con il demo in gate2/reports/2026-11-12-G1-funding-commissioni.md): Binance
# pubblica il regolamento di ogni moneta anche minuti dopo l'ora, quindi si tiene il punto letto moneta per moneta (prima: il massimo
# di tutte, e il regolamento di una moneta pubblicato dopo quello di un'altra si perdeva); al ribilancio i regolamenti fino a quell'ora
# non ancora pubblicati si aspettano per FUNDING_IN_SOSPESO_MS con le quantità di prima (prima: si perdevano)
FUNDING_IN_SOSPESO_MS = 2 * 3_600_000
FUNDING_PER_REGOLAMENTO_MS = 26 * 3_600_000   # quanto si tiene nello stato il funding per regolamento e moneta (per Firebase)
MONETE_DEL_FUNDING = 10                        # le monete più grandi per regolamento in /<ramo>/funding (con il totale)
CHIAVE_REGOLAMENTO = "%Y-%m-%dT%H:%M"          # nello stato; su Firebase il percorso /<ramo>/funding/{AAAA-MM-GG}/{HH:MM}
MINUTO_MS = 60_000
ATTESA_LETTURA_S = 300                         # una lettura dell'ora non riuscita (Binance non risponde) si riprova dopo 5 minuti


def scarto(simbolo: str) -> float:
    return SCARTO.get(simbolo, SCARTO_ALTRE)


def inizio_della_finestra_ms(t: float) -> int:
    """L'inizio della finestra di un ordine limite piazzato al prezzo letto all'istante ``t`` (secondi dall'epoca): il primo minuto pieno
    da ``t`` in poi, perché contano solo le candele a 1 minuto aperte dopo la lettura del prezzo (audit del 26 novembre 2026,
    ordini-3: prima la finestra partiva dall'inizio del giro, minuti prima del prezzo)."""
    ms = int(round(float(t) * 1000))
    return -(-ms // MINUTO_MS) * MINUTO_MS


def cifre(x: float) -> float:
    """Un numero con 10 cifre significative (le letture di ogni ora su Firebase restano piccole)."""
    return float(f"{float(x):.10g}")


def esito_limite(dq: float, p0: float, candele: list, a_mercato: float) -> tuple:
    """(costo, eseguito con il limite?) di una variazione di ``dq`` unita' piazzata a limite al prezzo ``p0``, dalle candele
    mark a 1 minuto dell'ora di validita' ([apertura, massimo, minimo, chiusura]): eseguita se il prezzo va oltre ``p0``,
    costo MAKER; altrimenti a mercato alla chiusura dell'ultima candela (``a_mercato`` piu' il movimento contro, come
    `research/programma6/cinquantaseiesima.costo_limite`). Senza candele: a mercato a ``p0``."""
    if not candele:
        return abs(dq) * p0 * a_mercato, False
    if (min(c[2] for c in candele) < p0) if dq > 0 else (max(c[1] for c in candele) > p0):
        return abs(dq) * p0 * MAKER, True
    return abs(dq) * p0 * a_mercato + dq * (candele[-1][3] - p0), False


def lunedi_di(giorno: int) -> int:
    """Il lunedi' (giorno dall'epoca) della settimana del giorno."""
    return giorno - ((giorno + 3) % 7)


def giorno_di_tenuta(funding_ms: int) -> int:
    """Il giorno a cui appartiene un regolamento del funding (come `seconda.funding_giorni`: quello delle 00:00 e' della
    domenica, cioe' del giorno prima)."""
    return (int(funding_ms) // 60_000 - 1) // 1440


# ---------------------------------------------------------------------------
# le regole di F5 (funzioni pure)
# ---------------------------------------------------------------------------

def universo(giornaliere: dict, primo: dict, lunedi: int, n: int = N_UNIVERSO) -> list:
    """Le monete dell'universo del lunedi'. ``giornaliere[s]`` = {giorno: (apertura, chiusura, volume in USDT)}, ``primo[s]``
    = il primo giorno di vita del contratto."""
    candidate = []
    for s, g in giornaliere.items():
        dom = g.get(lunedi - 1)
        lun = g.get(lunedi)
        if dom is None or lun is None or not np.isfinite(dom[1]) or not np.isfinite(lun[0]):
            continue
        if lunedi - primo.get(s, lunedi) < STORIA_MIN or not (dom[2] > 0):
            continue
        vol = [g[d][2] for d in range(lunedi - 30, lunedi) if d in g and np.isfinite(g[d][2])]
        med = float(np.median(vol)) if vol else 0.0
        if med >= VOLUME_MIN:
            candidate.append((s, med))
    candidate.sort(key=lambda x: -x[1])
    return [s for s, _ in candidate[:n]]


def sigma_30(chiusure: dict, lunedi: int) -> float:
    """Deviazione dei rendimenti giornalieri (chiusura su chiusura) dei 30 giorni prima del lunedi'; NaN con meno di 20."""
    r = []
    for d in range(lunedi - 30, lunedi):
        a, b = chiusure.get(d - 1), chiusure.get(d)
        if a is not None and b is not None and np.isfinite(a) and np.isfinite(b) and a > 0:
            r.append(b / a - 1)
    if len(r) < 20:
        return float("nan")
    sd = float(np.std(r, ddof=1))
    return sd if sd > 0 else float("nan")


def funding_7(funding_giorni: dict, lunedi: int) -> float:
    """La somma del funding dei 7 giorni di tenuta prima del lunedi'."""
    return float(sum(funding_giorni.get(d, 0.0) for d in range(lunedi - 7, lunedi)))


def pesi_banda(segnale: dict, sigma: dict, lunghi: set, corti: set) -> tuple:
    """Un passo di `ventiquattresima.pesi_banda`: (pesi, nuovi lunghi, nuovi corti). ``segnale`` e ``sigma`` solo per le
    monete dell'universo."""
    ok = [s for s in segnale if np.isfinite(segnale[s]) and np.isfinite(sigma.get(s, np.nan)) and sigma[s] > 0]
    if len(ok) < MIN_MONETE:
        return {}, set(), set()
    ok.sort()
    valori = np.array([segnale[s] for s in ok])
    ordine = valori.argsort(kind="mergesort")
    ranghi = np.empty(len(ok))
    # rango percentuale con le parita' alla media, come pandas.rank(pct=True)
    v_ord = valori[ordine]
    i = 0
    while i < len(ok):
        j = i
        while j + 1 < len(ok) and v_ord[j + 1] == v_ord[i]:
            j += 1
        ranghi[ordine[i: j + 1]] = (i + j) / 2 + 1
        i = j + 1
    rango = dict(zip(ok, ranghi / len(ok)))
    lunghi = {s for s in lunghi if rango.get(s, 0) >= 1 - RESTA} | {s for s, p in rango.items() if p > 1 - ENTRA}
    corti = {s for s in corti if rango.get(s, 1) <= RESTA} | {s for s, p in rango.items() if p <= ENTRA}
    pesi = {}
    for lato, segno in ((sorted(lunghi), 1.0), (sorted(corti), -1.0)):
        if lato:
            inv = np.array([1.0 / sigma[s] for s in lato])
            for s, w in zip(lato, inv / inv.sum()):
                pesi[s] = segno * float(w)
    return pesi, lunghi, corti


# ---------------------------------------------------------------------------
# il paper
# ---------------------------------------------------------------------------

def _chiedi_http(percorso: str, parametri: dict) -> Optional[object]:
    for prova in range(3):
        try:
            r = requests.get(f"{FAPI}{percorso}", params=parametri, timeout=15)
            if r.status_code in (418, 429):
                if prova == 2:
                    print(f"[paper_f5] GET {percorso} fallito: troppe richieste ({r.status_code})")
                time.sleep(min(float(r.headers.get("Retry-After", 5) or 5), 30.0))
                continue
            r.raise_for_status()
            return r.json()
        except Exception as exc:  # noqa: BLE001
            if prova == 2:
                print(f"[paper_f5] GET {percorso} fallito: {exc}")
            time.sleep(1.0 + prova)
    return None


CONSEGNA_PERPETUO_MS = 4_133_404_800_000      # la «consegna» di serie dei perpetui (anno 2100): se e' prima, il contratto chiude


def in_chiusura(info: dict, entro_ms: int) -> set:
    """I perpetui che Binance ha messo in chiusura prima di ``entro_ms`` (la data di consegna di exchangeInfo e' quella della
    rimozione). Revisione del 23 ottobre (research/programma7/QUATTORDICESIMA.md): due eventi di E4 erano su contratti chiusi
    il giorno stesso, e un paper che ci entra conta guadagni impossibili."""
    out = set()
    for x in (info or {}).get("symbols", []):
        d = int(x.get("deliveryDate") or CONSEGNA_PERPETUO_MS)
        if x.get("contractType") == "PERPETUAL" and d < CONSEGNA_PERPETUO_MS and d <= entro_ms:
            out.add(x["symbol"])
    return out


def contratti_monete(info: dict) -> dict:
    """Dai dati di exchangeInfo: {simbolo: giorno di vita} dei perpetui USDT-M in scambio che sono monete (niente indici,
    azioni, metalli: `underlyingType` COIN, niente TradFi, niente `ESCLUSI`)."""
    out = {}
    for x in (info or {}).get("symbols", []):
        if (x.get("contractType") == "PERPETUAL" and x.get("quoteAsset") == "USDT" and x.get("status") == "TRADING"
                and x.get("underlyingType", "COIN") == "COIN" and "TradFi" not in (x.get("underlyingSubType") or [])
                and x["symbol"] not in ESCLUSI):
            out[x["symbol"]] = int(x.get("onboardDate", 0)) // GIORNO_MS
    return out


GIORNI_BETA, MIN_BETA = 90, 45
LIMITI_NEUTRA = (0.5, 1.5)


def beta_delle_monete(chiusure: dict, universo: list, m: int, giorni: int = GIORNI_BETA, minimo: int = MIN_BETA) -> dict:
    """Come `programma7.ventiquattresima.beta_delle_monete` per un giorno di decisione m: la pendenza dei rendimenti giornalieri
    della moneta sulla media giornaliera dell'universo, sui ``giorni`` prima di m (rendimenti dei giorni m-giorni .. m-1), almeno
    ``minimo`` giorni con tutti e due i dati; 1 dove manca. ``chiusure[s]`` = {giorno: chiusura}."""
    giorni_r = list(range(m - giorni, m))
    rend = {}
    for s in universo:
        c = chiusure.get(s) or {}
        rend[s] = np.array([(c[d] / c[d - 1] - 1) if (d in c and (d - 1) in c and c[d - 1] > 0 and np.isfinite(c[d]) and np.isfinite(c[d - 1]))
                            else np.nan for d in giorni_r])
    if not rend:
        return {}
    M = np.vstack([rend[s] for s in universo])
    with np.errstate(all="ignore"):
        mercato = np.nanmean(M, axis=0) if len(universo) else np.full(len(giorni_r), np.nan)
    ok_m = np.isfinite(mercato)
    out = {}
    for s in universo:
        ok = ok_m & np.isfinite(rend[s])
        if ok.sum() < minimo:
            out[s] = 1.0
            continue
        x, y = mercato[ok], rend[s][ok]
        vx = x.var()
        out[s] = float(np.cov(x, y, ddof=0)[0, 1] / vx) if vx > 0 else 1.0
    return out


def scala_neutra(pesi: dict, beta: dict) -> tuple:
    """Come `programma7.ventiquattresima.scala_neutra` per un giorno: i due lati scalati (long × a, short × b) perche' la somma dei
    beta pesati sia zero con l'esposizione lorda al 200%; a e b entro LIMITI_NEUTRA. Ritorna (pesi, a, b, beta del lato long,
    beta del lato short); se manca un lato o bl + bs <= 0 i pesi restano com'erano (a = b = 1)."""
    lunghi = {s: w for s, w in pesi.items() if w > 0}
    corti = {s: -w for s, w in pesi.items() if w < 0}
    if not lunghi or not corti:
        return dict(pesi), 1.0, 1.0, float("nan"), float("nan")
    bl = sum(w * beta.get(s, 1.0) for s, w in lunghi.items()) / sum(lunghi.values())
    bs = sum(w * beta.get(s, 1.0) for s, w in corti.items()) / sum(corti.values())
    if bl + bs <= 0:
        return dict(pesi), 1.0, 1.0, bl, bs
    a = float(np.clip(2 * bs / (bl + bs), *LIMITI_NEUTRA))
    b = float(np.clip(2 * bl / (bl + bs), *LIMITI_NEUTRA))
    return {s: (w * a if w > 0 else w * b) for s, w in pesi.items()}, a, b, bl, bs


class PaperF5:
    # dove scrive e da cosa si accende; G1 (sotto) cambia solo questi e il giorno della decisione
    RAMO, ETICHETTA, INTERRUTTORE_DI_SERIE, FILE_DI_SERIE = "/paper_f5", "paper_f5", INTERRUTTORE, FILE_STATO
    CANDELE = 40                   # candele giornaliere chieste per moneta
    MISURA_SCARTI = False          # la misura dello scarto la fa una sola istanza (G1, ogni giorno)
    PUBBLICA_FUNDING = False       # il funding per regolamento e moneta su Firebase: solo G1 (il confronto con il demo)
    LETTURA_ORARIA = False         # la lettura di ogni ora in /<ramo>/ore: solo G1, accanto a quella del demo (ordini-1)
    # il proprietario, 7 dicembre 2026: «cambiare tutte le strategie attuali a 300%, come se fino a ieri era 200 e da oggi 300»
    # (prove 158 e 174; capitale finale in research/programma7/risultati_capitale_finale/). I pesi di `pesi_banda` (un lato da 1 per
    # parte) si moltiplicano per 1,5: comprato 150% e venduto 150% del valore. Vale per F5, G1, G1 neutra e G11; il demo e il conto
    # vero leggono questi pesi dai file, quindi li seguono. La banda (chi entra e chi esce) non cambia.
    ESPOSIZIONE = 1.5

    def __init__(self, fb, chiedi: Callable = _chiedi_http, file_stato: Optional[Path] = None,
                 interruttore: Optional[Path] = None, pausa_s: float = 0.1) -> None:
        self.fb = fb
        self.chiedi = chiedi
        self.file_stato = Path(file_stato or self.FILE_DI_SERIE)
        self.interruttore = Path(interruttore or self.INTERRUTTORE_DI_SERIE)
        self.pausa_s = pausa_s
        self.paper_ricerca = PAPER_RICERCA
        self._ultimo_tentativo = 0.0
        self._ultimo_controllo_limite = 0.0
        self._ultimo_regolamento: dict = {}
        self._mute_prima: dict = {}                     # {dato: monete escluse alla decisione prima perché non lette}
        self._rinvii_dati: tuple = (None, 0)            # (decisione, rinvii già fatti)
        self._senza_dati: dict = {}
        self._prova_fatta = False
        # quanto passa dentro un giro (ordini-3: la lettura dei prezzi arriva minuti dopo l'inizio del giro); nei test uno finto
        self.cronometro: Callable[[], float] = time.monotonic
        self._giro: tuple = (None, 0.0)                 # (now del giro, cronometro all'inizio del giro)
        self._ultima_ora_letta: Optional[int] = None    # l'ultima ora piena letta (ordini-1)
        self._lettura_riprova_dopo = 0.0

    # ---- stato ----
    def acceso(self) -> bool:
        # durante i test l'interruttore vero del repo non conta: il ciclo del bot nei test non deve chiamare Binance
        if self.interruttore == self.INTERRUTTORE_DI_SERIE and os.environ.get("PYTEST_CURRENT_TEST"):
            return False
        return self.interruttore.exists()

    def carica(self) -> dict:
        try:
            return json.loads(self.file_stato.read_text(encoding="utf-8"))
        except Exception:  # noqa: BLE001
            st = self.fb.get_rtdb(f"{self.RAMO}/stato_interno") if self.fb is not None else None
            return dict(st) if isinstance(st, dict) else {}

    def salva(self, st: dict) -> None:
        self.file_stato.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.file_stato.with_suffix(".tmp")
        tmp.write_text(json.dumps(st, ensure_ascii=False), encoding="utf-8")
        tmp.replace(self.file_stato)
        if self.fb is not None:
            self.fb.set_rtdb(f"{self.RAMO}/stato_interno", st)

    # ---- il giro ----
    def giorno_di_decisione(self, giorno: int) -> int:
        """Il giorno dell'ultima decisione dovuta: per F5 il lunedi' della settimana."""
        return lunedi_di(giorno)

    def si_puo_partire(self, now: float, m: int) -> bool:
        """Il primo ribilancio di F5 si fa solo di lunedi' (le settimane come il paper di ricerca)."""
        return int(now // 86400) == m

    def tick(self, now: float) -> None:
        self._giro = (now, self.cronometro())
        if not self.acceso():
            return
        st = self.carica()
        if st:
            try:                                        # solo una lettura: un suo errore non tocca il resto del giro
                self.lettura_oraria(st, now)
            except Exception as exc:  # noqa: BLE001
                self._lettura_riprova_dopo = now + ATTESA_LETTURA_S
                print(f"[{self.ETICHETTA}] lettura dell'ora non riuscita, si riprova fra 5 minuti: {type(exc).__name__}: {exc}")
        m = self.giorno_di_decisione(int(now // 86400))
        dopo_le_5 = now >= m * 86400 + ORA_RIBILANCIO_S
        puo_provare = now - self._ultimo_tentativo >= ATTESA_DOPO_ERRORE_S
        if not st:
            if self.si_puo_partire(now, m) and dopo_le_5 and puo_provare:
                self._ultimo_tentativo = now
                self.ribilancia(m, now, {})
            elif self.fb is not None:
                self.fb.set_rtdb(f"{self.RAMO}/stato", {"stato": "in attesa del primo cambio", "aggiornato": now})
                if not self._prova_fatta and puo_provare:
                    self._ultimo_tentativo = now
                    self.prova(m, now)
            return
        if int(st.get("ultimo_lunedi", 0)) < m and dopo_le_5 and puo_provare:
            self._ultimo_tentativo = now
            self.ribilancia(m, now, st)
            st = self.carica()
        if (st.get("ordini") and now * 1000 >= int(st["ordini"]["fino_ms"])
                and now - self._ultimo_controllo_limite >= ATTESA_DOPO_ERRORE_S):
            self._ultimo_controllo_limite = now
            if self.chiudi_ordini(st, now):
                st = self.carica()
        if now - float(st.get("ultima_valutazione", 0)) >= OGNI_VALUTAZIONE_S:
            self.valuta(now, st)

    def _prezzi_mark(self) -> dict:
        dati = self.chiedi("/fapi/v1/premiumIndex", {}) or []
        return {x["symbol"]: float(x["markPrice"]) for x in dati if isinstance(x, dict) and float(x.get("markPrice") or 0) > 0}

    def _contratti(self) -> dict:
        info = self.chiedi("/fapi/v1/exchangeInfo", {}) or {}
        # i contratti che Binance chiude entro 8 giorni (voce P24 del backlog): fuori dall'universo, cosi' il paper non tiene
        # una moneta fino a un prezzo che non esiste piu'
        self._in_chiusura = in_chiusura(info, int(time.time() * 1000) + 8 * GIORNO_MS)
        return contratti_monete(info)

    def _giornaliere(self, simbolo: str) -> Optional[dict]:
        """Le candele giornaliere; None se Binance non ha risposto o non ha dato niente (`_mancano_letture`)."""
        k = self.chiedi("/fapi/v1/klines", {"symbol": simbolo, "interval": "1d", "limit": self.CANDELE})
        time.sleep(self.pausa_s)
        if not k:
            return None
        return {int(r[0]) // GIORNO_MS: (float(r[1]), float(r[4]), float(r[7])) for r in k}

    def _funding_giorni(self, simbolo: str, da_ms: int) -> Optional[dict]:
        """Il funding per giorno di tenuta; None se Binance non ha risposto o non ha dato niente. Prima tornava vuoto, e una moneta non letta
        valeva «funding zero», cioè fra le più convenienti da comprare (trovato il 31 dicembre 2026; nei registri non se n'è vista traccia, ma non sempre l'avrebbero scritta)."""
        f = self.chiedi("/fapi/v1/fundingRate", {"symbol": simbolo, "startTime": da_ms, "limit": 1000})
        time.sleep(self.pausa_s)
        if not f:
            return None
        out: dict = {}
        for x in f:
            d = giorno_di_tenuta(int(x["fundingTime"]))
            out[d] = out.get(d, 0.0) + float(x["fundingRate"])
            self._ultimo_regolamento[simbolo] = max(self._ultimo_regolamento.get(simbolo, 0), int(x["fundingTime"]))
        return out

    def _equity(self, st: dict, prezzi: dict) -> float:
        e = float(st.get("equity_rif", CAPITALE)) - float(st.get("funding_dal_rif", 0.0))
        for s, q in (st.get("quantita") or {}).items():
            p0 = float(st["prezzi_rif"][s])
            e += float(q) * (float(prezzi.get(s, p0)) - p0)
        return e

    def banda_di_partenza(self, m: int) -> dict:
        """Il primo lunedi' la banda parte dalle posizioni di F5 del paper di ricerca della settimana prima
        (research/programma6/paper/paper.json), cosi' il bot tiene le stesse monete della ricerca da subito; {} se il file
        non c'e' o non e' della settimana prima."""
        try:
            x = json.loads(self.paper_ricerca.read_text(encoding="utf-8"))["adesso"]["F5"]
            if x.get("lunedi") != time.strftime("%Y-%m-%d", time.gmtime((m - 7) * 86400)):
                return {}
            return {"lunghi": sorted(x.get("long") or {}), "corti": sorted(x.get("short") or {})}
        except Exception:  # noqa: BLE001
            return {}

    def _candele_mark(self, simbolo: str, da_ms: int, fino_ms: int) -> Optional[list]:
        k = self.chiedi("/fapi/v1/markPriceKlines", {"symbol": simbolo, "interval": "1m", "startTime": da_ms,
                                                       "endTime": fino_ms - 1, "limit": 61})
        time.sleep(self.pausa_s)
        if k is None:
            return None
        return [[float(r[1]), float(r[2]), float(r[3]), float(r[4])] for r in k if da_ms <= int(r[0]) < fino_ms]

    def chiudi_ordini(self, st: dict, now: float) -> bool:
        """Dopo l'ora di validita': per ogni ordine limite, eseguito o a mercato (`esito_limite`); la differenza con lo 0,02%
        gia' contato va nei costi. False (si riprova dopo 30 minuti) se Binance non risponde per qualche moneta."""
        o = st["ordini"]
        costo = 0.0
        eseguite = 0
        for s, (dq, p0) in o["variazioni"].items():
            c = self._candele_mark(s, int(o["da_ms"]), int(o["fino_ms"]))
            if c is None:
                print(f"[{self.ETICHETTA}] controllo degli ordini limite rimandato: candele di {s} non disponibili")
                return False
            x, preso = esito_limite(float(dq), float(p0), c, TAKER + scarto(s))
            costo += x
            eseguite += preso
        extra = costo - float(o["costo_provvisorio"])
        n = len(o["variazioni"])
        st["equity_rif"] = float(st["equity_rif"]) - extra
        st["costi_totali"] = float(st.get("costi_totali", 0.0)) + extra
        st["limite_variazioni"] = int(st.get("limite_variazioni", 0)) + n
        st["limite_eseguite"] = int(st.get("limite_eseguite", 0)) + eseguite
        st["costi_a_mercato_totali"] = float(st.get("costi_a_mercato_totali", 0.0)) + float(o["costo_a_mercato"])
        st.pop("ordini")
        self.salva(st)
        data = time.strftime("%Y-%m-%d", time.gmtime(int(o["da_ms"]) // 1000))
        if self.fb is not None:
            self.fb.set_rtdb(f"{self.RAMO}/ribilanciamenti/{data}/limite", {
                "variazioni": n, "eseguite": eseguite, "costo": costo, "costo_a_mercato": float(o["costo_a_mercato"]),
                "controllato": now})
        print(f"[{self.ETICHETTA}] ordini limite del {data}: {eseguite} eseguiti su {n}, costo {costo:.2f} "
              f"(tutto a mercato {float(o['costo_a_mercato']):.2f})")
        return True

    def ribilancia(self, m: int, now: float, st: dict) -> dict:
        # da quando contare il tempo del giro: dall'inizio di `tick` se questo ribilancio è del suo giro, altrimenti da qui
        inizio = self._giro[1] if self._giro[0] == now else self.cronometro()
        if st.get("ordini"):
            if not self.chiudi_ordini(st, now):
                return st                                   # gli ordini della settimana prima prima di tutto: si riprova
            st = self.carica()
        r = self.pesi_del_lunedi(m, st if st else self.banda_di_partenza(m))
        prezzi = self._prezzi_mark() if r is not None else {}
        # l'ora della lettura dei prezzi (audit del 26 novembre 2026, ordini-3): ``now`` è l'inizio del giro, prima dello scarico dei
        # dati (3-5 minuti a mezzanotte); la finestra degli ordini limite parte dal primo minuto pieno dopo questa lettura, così non
        # conta i minuti in cui il prezzo dell'ordine non esisteva ancora. ``now`` resta l'ora del funding
        letti = now + max(0.0, self.cronometro() - inizio)
        if r is None or not prezzi:
            print(f"[{self.ETICHETTA}] ribilancio rimandato di 30 minuti: dati di Binance non disponibili")
            return st
        pesi, lunghi, corti, n_uni = r
        pesi = {s: float(w) * self.ESPOSIZIONE for s, w in pesi.items()}     # 300% dal 7 dicembre 2026 (sopra)
        da_ms = inizio_della_finestra_ms(letti)
        if st:
            self._funding_regolati(st, prezzi, now)
        equity = self._equity(st, prezzi) if st else CAPITALE
        vecchie = {s: float(q) for s, q in (st.get("quantita") or {}).items()}
        base_prima, prezzi_prima = int(st.get("funding_fino_ms", 0)), dict(st.get("prezzi_rif") or {})
        nuove, costo, a_mercato, variazioni = {}, 0.0, 0.0, {}
        for s in set(vecchie) | set(pesi):
            p = prezzi.get(s) or float((st.get("prezzi_rif") or {}).get(s, 0.0))
            if not p:
                continue
            q = pesi.get(s, 0.0) * equity / p
            dq = q - vecchie.get(s, 0.0)
            if abs(dq) * p > 1e-9:
                variazioni[s] = [dq, p]
                costo += abs(dq) * p * MAKER
                a_mercato += abs(dq) * p * (TAKER + scarto(s))
            if q:
                nuove[s] = q
        st = {**st, "inizio": st.get("inizio", m), "ultimo_lunedi": m, "equity_rif": equity - costo,
              "prezzi_rif": {s: prezzi.get(s) or float((st.get("prezzi_rif") or {}).get(s, 0.0)) for s in nuove},
              "quantita": nuove, "pesi": pesi, "lunghi": sorted(lunghi), "corti": sorted(corti), "funding_dal_rif": 0.0,
              "funding_fino_ms": int(now * 1000), "costi_totali": float(st.get("costi_totali", 0.0)) + costo,
              "funding_totale": float(st.get("funding_totale", 0.0)), "ultima_valutazione": now,
              "universo": n_uni,
              "ordini": {"da_ms": da_ms, "fino_ms": da_ms + VALIDITA_LIMITE_MS,
                         "variazioni": variazioni, "costo_provvisorio": costo, "costo_a_mercato": a_mercato}}
        self._funding_dopo_il_ribilancio(st, vecchie, base_prima, prezzi_prima, now)
        self.salva(st)
        data = time.strftime("%Y-%m-%d", time.gmtime(m * 86400))
        if self.fb is not None:
            prima = {s for s, q in vecchie.items() if q}
            dopo = {s for s, q in nuove.items() if q}
            self.fb.set_rtdb(f"{self.RAMO}/ribilanciamenti/{data}", {
                "lunedi": data, "universo": n_uni, "long": len(lunghi), "short": len(corti), "costo": costo,
                "entrate": len(dopo - prima), "uscite": len(prima - dopo),
                "costo_a_mercato": a_mercato, "ordini_limite": len(variazioni),
                "equity_prima": equity, "equity_dopo": equity - costo, "eseguito": now,
                "funding_medio_7": getattr(self, "_funding_medio_7", None),
                "senza_dati": getattr(self, "_senza_dati", None) or None,
                "neutralita": getattr(self, "_neutralita", None),
                "filtro_tendenza": getattr(self, "_filtro_tendenza", None),
                "prezzi_letti": round(letti, 1), "ordini_limite_dal": da_ms // 1000})
            self.fb.set_rtdb(f"{self.RAMO}/posizioni", {s: round(w, 6) for s, w in pesi.items()})
        print(f"[{self.ETICHETTA}] ribilancio del {data}: universo {n_uni}, long {len(lunghi)}, short {len(corti)}, "
              f"costo {costo:.2f}, equity {equity - costo:.2f}; prezzi letti alle "
              f"{time.strftime('%H:%M:%S', time.gmtime(letti))}, ordini limite dalle {time.strftime('%H:%M', time.gmtime(da_ms // 1000))}")
        self._pubblica(st, prezzi, now)
        self.misura_scarti(getattr(self, "_ultimo_universo", []), now)
        return st

    def misura_scarti(self, uni: list, now: float) -> None:
        """Lo scarto fra il miglior prezzo di vendita e di acquisto delle monete dell'universo, in frazione del prezzo medio, per
        fasce di volume (voce P20 del backlog: la ricerca usa uno scarto fisso dello 0,02% mai misurato). Una sola istanza lo fa."""
        if self.fb is None or not self.MISURA_SCARTI or not uni:
            return
        dati = self.chiedi("/fapi/v1/ticker/bookTicker", {}) or []
        libro = {}
        for x in dati:
            try:
                b, a = float(x["bidPrice"]), float(x["askPrice"])
            except (KeyError, TypeError, ValueError):
                continue
            if b > 0 and a >= b:
                libro[x["symbol"]] = (b, a)
        scarti = {s: (libro[s][1] - libro[s][0]) / ((libro[s][1] + libro[s][0]) / 2) for s in uni if s in libro}
        fasce = {"1-10": uni[:10], "11-50": uni[10:50], "51-100": uni[50:100]}
        mediane = {f: float(np.median([scarti[s] for s in ss if s in scarti])) for f, ss in fasce.items()
                   if any(s in scarti for s in ss)}
        data = time.strftime("%Y-%m-%d", time.gmtime(now))
        self.fb.set_rtdb(f"/misure/scarto/{data}", {"fasce": mediane, "per_moneta": {s: round(v, 7) for s, v in scarti.items()},
                                                   "ora": now})

    def pesi_del_lunedi(self, m: int, st: dict) -> tuple:
        """(pesi, lunghi, corti, numero di monete dell'universo) per il lunedi' m, con i dati di adesso; None se mancano."""
        contratti = self._contratti()
        if not contratti:
            return None
        self._senza_dati = {}
        tenute = {s for s, q in (st.get("quantita") or {}).items() if q} | set(st.get("lunghi") or []) | set(st.get("corti") or [])
        giornaliere = self._leggi(contratti, self._giornaliere)
        if self._mancano_letture("candele", giornaliere, m, self._giornaliere, lambda mute: len(mute) > CANDELE_MUTE_AMMESSE or bool(tenute & set(mute))):
            return None
        giornaliere = {s: g or {} for s, g in giornaliere.items()}
        self._ultime_giornaliere = giornaliere
        uni = universo(giornaliere, contratti, lunedi_di(m))          # le 100 della settimana (per F5 m e' gia' il lunedi')
        uni = [s for s in uni if s not in getattr(self, "_in_chiusura", set())]
        self._ultimo_universo = list(uni)
        sigma = {s: sigma_30({d: v[1] for d, v in giornaliere[s].items()}, m) for s in uni}
        con_sigma = self._leggi([s for s in uni if np.isfinite(sigma[s])], lambda s: self._funding_giorni(s, (m - 8) * GIORNO_MS))
        if self._mancano_letture("funding", con_sigma, m, lambda s: self._funding_giorni(s, (m - 8) * GIORNO_MS), bool):
            return None
        funding = {s: con_sigma.get(s) for s in uni}
        segnale = self.segnali(funding, m)
        # il funding medio dell'universo dei 7 giorni (idea 45 del registro, 25 ott 2026): si registra ogni giorno per misurare in
        # avanti, a tavolino, l'esposizione secondo il funding medio (sotto -11% l'anno F5 faceva +0,25% a settimana sul passato)
        medi = [funding_7(f, m) for f in funding.values() if f is not None]
        medi = [x for x in medi if np.isfinite(x)]
        self._funding_medio_7 = float(np.mean(medi)) if medi else None
        # il regolamento delle 00:00 del lunedi' fa parte del segnale e ne porta circa 0,2 di Sharpe (revisione del 23
        # ottobre, CONTROLLO_PARITA.md): se manca per piu' del 10% delle monete, Binance non l'ha ancora pubblicato e si
        # riprova dopo 30 minuti invece di decidere con un segnale monco
        mancanti = [s for s in uni if np.isfinite(sigma[s]) and self._ultimo_regolamento.get(s, 0) < m * GIORNO_MS - 60_000]
        if len(mancanti) > 0.1 * len(uni):
            print(f"[{self.ETICHETTA}] regolamento delle 00:00 non ancora pubblicato per {len(mancanti)} monete su {len(uni)}")
            return None
        pesi, lunghi, corti = pesi_banda(segnale, sigma, set(st.get("lunghi") or []), set(st.get("corti") or []))
        if not pesi and tenute:                          # meno di MIN_MONETE con un segnale: non si chiude tutto per dati che mancano (C503)
            print(f"[{self.ETICHETTA}] nessun peso con posizioni aperte (universo {len(uni)}): si riprova fra 30 minuti")
            return None
        # la decisione del giorno resta in memoria per G1T e G1TM (sotto), che partono dai dati appena letti invece di riscaricarli
        # (revisione del 19 dicembre 2026, C401 e C402); nessun effetto su questa strategia
        self._ultimo_risultato = (m, dict(pesi), set(lunghi), set(corti), len(uni))
        return pesi, lunghi, corti, len(uni)

    @staticmethod
    def _leggi(monete, leggi: Callable) -> dict:
        """{moneta: dati o None}; ci si ferma appena le mute superano il 10% (la decisione si rinvia comunque, `_mancano_letture`)."""
        letti, mute = {}, 0
        for s in monete:
            letti[s] = leggi(s)
            mute += letti[s] is None
            if mute > 0.1 * len(monete):
                break
        return letti

    def _mancano_letture(self, cosa: str, letti: dict, m: int, rileggi: Callable, ferma: Callable) -> bool:
        """Vero se la decisione va rinviata di 30 minuti perché di qualche moneta non si sono letti i dati (``letti[s]`` None). Un dato che manca non vale mai zero.

        Oltre il 10% di monete mute è Binance che non risponde: si rinvia sempre, senza richiederle (un altro giro intero terrebbe fermi stop e pulsante dei demo). Se sono poche si richiedono subito una volta;
        se restano mute e ``ferma(mute)`` è vero (contano per la decisione) si rinvia, al massimo ``RINVII_PER_DATI`` volte in tutto per decisione, poi si decide senza di loro. Una moneta già esclusa alla
        decisione prima non rinvia ogni notte. (31 dicembre 2026, C502-C507 della revisione.)"""
        mute = [s for s, x in letti.items() if x is None]
        if len(mute) > 0.1 * max(len(letti), 1):
            print(f"[{self.ETICHETTA}] {cosa} non letto per {len(mute)} monete su {len(letti)}: si riprova fra 30 minuti")
            return True
        for s in mute:
            letti[s] = rileggi(s)
        mute = sorted(s for s in mute if letti[s] is None)
        note = self._mute_prima.get(cosa, set())
        nuove = [s for s in mute if s not in note]
        giorno, fatti = self._rinvii_dati
        fatti = fatti if giorno == m else 0
        if nuove and ferma(nuove) and fatti < RINVII_PER_DATI:
            self._rinvii_dati = (m, fatti + 1)
            print(f"[{self.ETICHETTA}] {cosa} non letto per {len(nuove)} monete ({', '.join(nuove[:5])}): si riprova fra 30 minuti")
            return True
        self._mute_prima[cosa] = set(mute)
        if mute:
            self._senza_dati[cosa] = mute
            print(f"[{self.ETICHETTA}] {cosa} non letto per {len(mute)} monete ({', '.join(mute[:5])}): si decide senza di loro")
        return False

    def segnali(self, funding: dict, m: int) -> dict:
        """Il segnale di ogni moneta dal funding per giorno di tenuta (None = senza volatilita'): per F5 e G1 −funding dei 7 giorni."""
        return {s: (-funding_7(f, m) if f is not None else float("nan")) for s, f in funding.items()}

    def prova(self, m: int, now: float) -> None:
        """La prova a secco: i pesi del lunedi' di questa settimana con i dati di adesso, senza operare; serve a vedere
        prima del primo ribilancio che i dati arrivano e che i numeri hanno senso (/paper_f5/prova)."""
        r = self.pesi_del_lunedi(m, {})
        self._prova_fatta = r is not None
        if r is None or self.fb is None:
            print(f"[{self.ETICHETTA}] prova a secco non riuscita: dati di Binance non disponibili")
            return
        pesi, lunghi, corti, n = r
        ordine = sorted(pesi.items(), key=lambda kv: -abs(kv[1]))
        self.fb.set_rtdb(f"{self.RAMO}/prova", {
            "lunedi": time.strftime("%Y-%m-%d", time.gmtime(m * 86400)), "universo": n, "long": len(lunghi),
            "short": len(corti), "pesi_maggiori": {s: round(w, 4) for s, w in ordine[:10]}, "eseguita": now,
            "funding_medio_7": getattr(self, "_funding_medio_7", None)})
        print(f"[{self.ETICHETTA}] prova a secco: universo {n}, long {len(lunghi)}, short {len(corti)}")

    def _funding_dopo_il_ribilancio(self, st: dict, vecchie: dict, base_prima: int, prezzi_prima: dict, now: float) -> None:
        """Al ribilancio le quantità nuove valgono dall'ora del ribilancio (``funding_fino_ms``). I regolamenti fino a quell'ora
        delle posizioni di prima che Binance non ha ancora pubblicato restano in sospeso con la quantità di prima, per al massimo
        ``FUNDING_IN_SOSPESO_MS`` (problema (b) del 12 novembre 2026); il punto letto di ogni moneta passa alle posizioni nuove solo
        se è già oltre l'ora del ribilancio (un regolamento già contato non si riconta)."""
        ora_ms = int(now * 1000)
        visti = {s: int(t) for s, t in (st.get("funding_visti") or {}).items()}
        sospesi = {s: [v for v in vs if ora_ms <= int(v["scade"])] for s, vs in (st.get("funding_sospesi") or {}).items()}
        ultimo_possibile = ora_ms - ora_ms % 3_600_000     # i regolamenti cadono alle ore piene (ogni 1, 4 o 8 ore)
        for s, q in vecchie.items():
            if q and visti.get(s, 0) < ultimo_possibile:   # già letto quello dell'ultima ora piena: niente in sospeso
                da = max(base_prima, visti.get(s, 0)) + 1
                sospesi.setdefault(s, []).append({"q": q, "da": da, "fino": ora_ms, "scade": ora_ms + FUNDING_IN_SOSPESO_MS,
                                                  "prezzo": float(prezzi_prima.get(s) or 0.0)})
        st["funding_sospesi"] = {s: vs for s, vs in sospesi.items() if vs}
        st["funding_visti"] = {s: t for s, t in visti.items() if t > ora_ms and s in (st.get("quantita") or {})}

    def _funding_regolati(self, st: dict, prezzi: dict, now: Optional[float] = None) -> None:
        """Il funding dei regolamenti non ancora contati, posizione per posizione (il long paga se e' positivo). Le quantità di
        adesso valgono dopo ``funding_fino_ms`` (l'ora del ribilancio); per ogni moneta si legge dal suo ultimo regolamento contato
        (``funding_visti``), perché Binance pubblica le monete in tempi diversi (problema (a) del 12 novembre 2026); i regolamenti
        in sospeso del ribilancio di prima (``funding_sospesi``) si contano con la quantità di prima. Con ``PUBBLICA_FUNDING`` il
        funding di ogni regolamento, per moneta, va su Firebase (`_pubblica_funding`)."""
        adesso_ms = int((time.time() if now is None else now) * 1000)
        base = int(st.get("funding_fino_ms", 0))
        quantita = st.get("quantita") or {}
        visti = {s: int(t) for s, t in (st.get("funding_visti") or {}).items()}
        sospesi = st.get("funding_sospesi") or {}
        regolamenti = st.setdefault("funding_regolamenti", {}) if self.PUBBLICA_FUNDING else {}
        toccati, pagato = set(), 0.0
        for s in sorted(set(quantita) | set(sospesi)):
            da_ora = max(base, visti.get(s, 0)) + 1 if s in quantita else None
            inizi = [int(v["da"]) for v in sospesi.get(s, [])] + ([da_ora] if da_ora is not None else [])
            f = self.chiedi("/fapi/v1/fundingRate", {"symbol": s, "startTime": min(inizi), "limit": 1000}) or []
            time.sleep(self.pausa_s)
            ultimo = 0
            for x in f:
                t = int(x["fundingTime"])
                ultimo = max(ultimo, t)
                vecchio = next((v for v in sospesi.get(s, []) if int(v["da"]) <= t <= int(v["fino"])), None)
                if vecchio is not None:
                    q, rif = float(vecchio["q"]), float(vecchio.get("prezzo") or 0.0)
                    vecchio["da"] = t + 1
                elif da_ora is not None and t >= da_ora:
                    q, rif = float(quantita[s]), float((st.get("prezzi_rif") or {}).get(s) or 0.0)
                    visti[s] = max(visti.get(s, 0), t)
                else:
                    continue                            # già contato, o di prima delle posizioni
                mark = float(x.get("markPrice") or 0) or float(prezzi.get(s) or rif)
                quanto = q * mark * float(x["fundingRate"])
                pagato += quanto
                if self.PUBBLICA_FUNDING:
                    # niente «/» nelle chiavi dello stato: `salva` lo scrive intero su Firebase (revisione del 12 novembre, 82)
                    chiave = time.strftime(CHIAVE_REGOLAMENTO, time.gmtime(t // 1000))
                    per_moneta = regolamenti.setdefault(chiave, {})
                    per_moneta[s] = per_moneta.get(s, 0.0) - quanto      # incassato: + quando il paper riceve
                    toccati.add(chiave)
            # un regolamento in sospeso finisce quando Binance ha pubblicato uno dopo (quelli prima ci sono) o quando scade
            rimasti = [v for v in sospesi.get(s, []) if ultimo <= int(v["fino"]) and adesso_ms <= int(v["scade"])
                       and int(v["da"]) <= int(v["fino"])]
            if rimasti:
                sospesi[s] = rimasti
            else:
                sospesi.pop(s, None)
        st["funding_visti"] = visti
        if sospesi:
            st["funding_sospesi"] = sospesi
        else:
            st.pop("funding_sospesi", None)
        st["funding_dal_rif"] = float(st.get("funding_dal_rif", 0.0)) + pagato
        st["funding_totale"] = float(st.get("funding_totale", 0.0)) + pagato
        if self.PUBBLICA_FUNDING:
            for k in list(regolamenti):
                if adesso_ms - calendar.timegm(time.strptime(k, CHIAVE_REGOLAMENTO)) * 1000 > FUNDING_PER_REGOLAMENTO_MS:
                    regolamenti.pop(k)
            self._pubblica_funding(regolamenti, toccati, adesso_ms / 1000)

    def _pubblica_funding(self, regolamenti: dict, toccati: set, now: float) -> None:
        """`/<ramo>/funding/{AAAA-MM-GG}/{HH:MM}` (UTC, l'ora del regolamento): il funding incassato (+) o pagato (−) dal paper in
        quel regolamento, in dollari del paper, il totale, quante monete e le ``MONETE_DEL_FUNDING`` più grandi; per il confronto
        moneta per moneta con il demo. Si riscrive quando arriva una moneta pubblicata in ritardo."""
        if self.fb is None:
            return
        for k in sorted(toccati):
            monete = regolamenti.get(k) or {}
            grandi = sorted(monete.items(), key=lambda x: (-abs(x[1]), x[0]))[:MONETE_DEL_FUNDING]
            self.fb.set_rtdb(f"{self.RAMO}/funding/{k.replace('T', '/')}", {
                "incassato": round(sum(monete.values()), 6), "monete": len(monete),
                "maggiori": {s: round(v, 6) for s, v in grandi}, "aggiornato": now})

    def lettura_oraria(self, st: dict, now: float) -> None:
        """Una lettura a ogni ora piena (audit del 26 novembre 2026, ordini-1), fatta come quella del demo
        (`demo_binance.DemoG1.lettura_oraria`): in `/<ramo>/ore/{AAAA-MM-GG}/{HH}` (UTC) l'equity, la quantità di ogni moneta e il prezzo
        mark usato (quello del mercato vero, `/fapi/v1/premiumIndex`), con il funding e i costi contati fin lì. Al primo giro dopo
        l'ora piena, una volta per ora (dopo un riavvio, se la lettura dell'ora c'è già, non si rifà). Solo scritture piccole, nessun
        ordine e nessun cambio dello stato."""
        if not self.LETTURA_ORARIA or self.fb is None or not st or now < self._lettura_riprova_dopo:
            return
        ora = int(now // 3600)
        if self._ultima_ora_letta is not None and ora <= self._ultima_ora_letta:
            return
        quando = time.gmtime(ora * 3600)
        percorso = f"{self.RAMO}/ore/{time.strftime('%Y-%m-%d', quando)}/{time.strftime('%H', quando)}"
        if self._ultima_ora_letta is None and self.fb.get_rtdb(percorso):
            self._ultima_ora_letta = ora                # riavvio nella stessa ora: la lettura c'è già
            return
        prezzi = self._prezzi_mark()
        if not prezzi:
            self._lettura_riprova_dopo = now + ATTESA_LETTURA_S
            return
        self._ultima_ora_letta = ora
        quantita = {s: float(q) for s, q in (st.get("quantita") or {}).items() if q}
        self.fb.set_rtdb(percorso, {
            "ora": now, "equity": round(self._equity(st, prezzi), 4),
            "quantita": {s: cifre(q) for s, q in sorted(quantita.items())},
            "prezzi": {s: cifre(prezzi[s]) for s in sorted(quantita) if s in prezzi},
            "funding_totale": round(float(st.get("funding_totale", 0.0)), 4),
            "costi_totali": round(float(st.get("costi_totali", 0.0)), 4),
            "ordini_in_attesa": len((st.get("ordini") or {}).get("variazioni") or {})})

    def valuta(self, now: float, st: dict) -> dict:
        prezzi = self._prezzi_mark()
        if not prezzi:
            return st
        self._funding_regolati(st, prezzi, now)
        st["ultima_valutazione"] = now
        self.salva(st)
        self._pubblica(st, prezzi, now)
        return st

    def _pubblica(self, st: dict, prezzi: dict, now: float) -> None:
        if self.fb is None:
            return
        e = self._equity(st, prezzi)
        pesi = st.get("pesi") or {}
        self.fb.set_rtdb(f"{self.RAMO}/stato", {
            "stato": "acceso", "equity": round(e, 2), "capitale": CAPITALE, "rendimento": e / CAPITALE - 1,
            "long": sum(1 for w in pesi.values() if w > 0), "short": sum(1 for w in pesi.values() if w < 0),
            "ultimo_lunedi": time.strftime("%Y-%m-%d", time.gmtime(int(st.get("ultimo_lunedi", 0)) * 86400)),
            "costi_totali": round(float(st.get("costi_totali", 0.0)), 2),
            "costi_a_mercato_totali": round(float(st.get("costi_a_mercato_totali", 0.0)), 2),
            "limite_variazioni": int(st.get("limite_variazioni", 0)), "limite_eseguite": int(st.get("limite_eseguite", 0)),
            "ordini_in_attesa": len((st.get("ordini") or {}).get("variazioni") or {}),
            "funding_totale": round(float(st.get("funding_totale", 0.0)), 2), "aggiornato": now})
        oggi = time.strftime('%Y-%m-%d', time.gmtime(now))
        self.fb.set_rtdb(f"{self.RAMO}/giorni/{oggi}", round(e, 2))
        # il diario del giorno per la dashboard (il proprietario, 3 nov 2026: «un grafico [...] giornalmente, sia profitto che win rate
        # che percentuali, posizioni aperte e chiuse»): l'ultimo valore del giorno e le posizioni aperte
        # spese e funding finora (MIGLIORARE_G1.md, voci 2-3): la differenza fra due giorni si confronta con le entrate vere del demo
        self.fb.set_rtdb(f"{self.RAMO}/diario/{oggi}", {"equity": round(e, 2), "long": sum(1 for w in pesi.values() if w > 0),
                                                        "short": sum(1 for w in pesi.values() if w < 0),
                                                        "costi_totali": round(float(st.get("costi_totali", 0.0)), 4),
                                                        "funding_totale": round(float(st.get("funding_totale", 0.0)), 4)})


class PaperG1(PaperF5):
    """G1, F5 decisa ogni giorno (research/programma7/PRIMA.md, prova 57: Sharpe 1,96, corretto 0,94; nel paper per decisione
    del coordinamento del 23 ottobre, voce P22 del backlog). Stesse regole di F5 (le 100 della settimana, −funding dei 7 giorni,
    banda, pesi, ordini limite) ma la decisione si prende **ogni giorno alle 00:05 UTC**. Interruttore `ops/paper_g1_acceso`,
    stato in `data/paper_g1.json` e su RTDB in `/paper_g1`."""
    RAMO, ETICHETTA = "/paper_g1", "paper_g1"
    INTERRUTTORE_DI_SERIE = RADICE / "ops" / "paper_g1_acceso"
    FILE_DI_SERIE = RADICE / "data" / "paper_g1.json"
    MISURA_SCARTI = True
    PUBBLICA_FUNDING = True
    LETTURA_ORARIA = True

    def giorno_di_decisione(self, giorno: int) -> int:
        return giorno

    def si_puo_partire(self, now: float, m: int) -> bool:
        # la prima decisione si prende vicino alle 00:00, come la ricerca; altrimenti si aspetta il giorno dopo
        return now - m * 86400 < 3600

    def banda_di_partenza(self, m: int) -> dict:
        return {}


class PaperG1N(PaperG1):
    """G1N, G1 neutra al mercato (research/programma7/VENTISEIESIMA.md, prova 88: discesa massima da −28,8% a −23,1%, con 2,8 punti
    l'anno di rendimento in meno di G1; nel paper per decisione del coordinamento del 25 ottobre 2026. La revisione separata del 29
    ottobre (research/programma7/REVISIONE_G1N.md) dice che non e' da preferire a G1 per i soldi veri: resta nel paper come confronto).
    Stesse regole di G1, poi i due lati scalati ogni giorno perche' la somma dei beta (90 giorni prima, verso la media
    dell'universo del giorno) sia zero, entro 0,5-1,5. Interruttore `ops/paper_g1n_acceso`, stato in `data/paper_g1n.json` e su RTDB
    in `/paper_g1n`."""
    RAMO, ETICHETTA = "/paper_g1n", "paper_g1n"
    MISURA_SCARTI = PUBBLICA_FUNDING = LETTURA_ORARIA = False
    INTERRUTTORE_DI_SERIE = RADICE / "ops" / "paper_g1n_acceso"
    FILE_DI_SERIE = RADICE / "data" / "paper_g1n.json"

    CANDELE = 100                                       # servono 91 chiusure per i 90 rendimenti del beta (G1 ne chiede 40)

    def pesi_del_lunedi(self, m: int, st: dict) -> tuple:
        r = super().pesi_del_lunedi(m, st)
        if r is None:
            return None
        pesi, lunghi, corti, n_uni = r
        uni = list(getattr(self, "_ultimo_universo", []))
        chiusure = {s: {d: v[1] for d, v in g.items()} for s, g in (getattr(self, "_ultime_giornaliere", {}) or {}).items() if s in uni}
        beta = beta_delle_monete(chiusure, uni, m)
        pesi_n, a, b, bl, bs = scala_neutra(pesi, beta)
        self._neutralita = {"a": round(a, 4), "b": round(b, 4), "beta_long": None if bl != bl else round(bl, 4),
                            "beta_short": None if bs != bs else round(bs, 4)}
        return pesi_n, lunghi, corti, n_uni


def rango_centrato(valori: dict) -> dict:
    """Il rango fra -0,5 e +0,5 dei valori finiti, parita' al rango medio (come `terza.ranghi`)."""
    x = pd.Series({k: v for k, v in valori.items() if v is not None and np.isfinite(v)}, dtype=float)
    if len(x) < 2:
        return {}
    r = x.rank(method="average")
    return ((r - 1) / (len(x) - 1) - 0.5).to_dict()


class PaperG11(PaperG1):
    """G11, G1 con il funding fresco (research/programma7/TREDICESIMA.md, prova 69: Sharpe 2,05; Sharpe corretto 0,948 con il
    conto corretto, sotto la soglia; revisione in REVISIONE_G11.md). Nel paper accanto a G1 su richiesta del proprietario (23
    ottobre: «94,8 non la cassiamo [...] validiamo in paper come quella del 91%»), per confrontarle sugli stessi giorni. Segnale:
    media dei ranghi di −funding dei 7 giorni e di −funding dell'ultimo giorno. Interruttore `ops/paper_g11_acceso`, stato in
    `data/paper_g11.json` e su RTDB in `/paper_g11`."""
    RAMO, ETICHETTA = "/paper_g11", "paper_g11"
    MISURA_SCARTI = PUBBLICA_FUNDING = LETTURA_ORARIA = False
    INTERRUTTORE_DI_SERIE = RADICE / "ops" / "paper_g11_acceso"
    FILE_DI_SERIE = RADICE / "data" / "paper_g11.json"

    def segnali(self, funding: dict, m: int) -> dict:
        r7 = rango_centrato({s: (-funding_7(f, m) if f is not None else None) for s, f in funding.items()})
        r1 = rango_centrato({s: (-round(f.get(m - 1, 0.0), 12) if f is not None else None) for s, f in funding.items()})
        return {s: ((r7[s] + r1[s]) / 2 if s in r7 and s in r1 else float("nan")) for s in funding}


# ---------------------------------------------------------------------------
# G1 con la tendenza di ogni moneta (prova 275, nel paper dal 19 dicembre 2026)
# ---------------------------------------------------------------------------

GIORNI_TENDENZA = 20
MIN_LATO_TENDENZA = 5


def tendenza_20(chiusure: dict, m: int) -> int:
    """Il segno della chiusura del giorno prima meno la media delle 20 chiusure dei giorni m-20..m-1 (prova 275, T1); 0 («d'accordo») se
    una delle 20 manca o il segno e' zero. Solo giorni prima di m: la candela del giorno m, ancora aperta, non conta."""
    c = [chiusure.get(d) for d in range(m - GIORNI_TENDENZA, m)]
    if any(x is None or not np.isfinite(x) for x in c):
        return 0
    return int(np.sign(c[-1] - float(np.mean(c))))


def filtro_tendenza(pesi: dict, sigma: dict, tend: dict, modo: str, lati: tuple = ("comprato", "venduto")) -> tuple:
    """I pesi di G1 (un lato da 1 per parte, senza il 300%) con il filtro della prova 275 nei modi «s» e «m» (`pesi_sm` della ricerca): la
    banda resta quella di G1; nel lato comprato le monete con la tendenza giu' e nel venduto quelle con la tendenza su escono (s) o tengono
    meta' del coefficiente (m); poi inverso della volatilita' e somma 1 per lato. Se un lato ha meno di 5 monete d'accordo con la tendenza,
    quel lato resta com'e'. ``lati``: su quali lati vale (di serie tutti e due; solo «comprato» per la variante della prova 302).
    Restituisce (pesi nuovi, riassunto)."""
    out = dict(pesi)
    info = {}
    for nome, segno in (("comprato", 1.0), ("venduto", -1.0)):
        lato = sorted(s for s, w in pesi.items() if w * segno > 0)
        contro = [s for s in lato if tend.get(s, 0) * segno < 0]
        accordo = [s for s in lato if s not in contro]
        applica = nome in lati and len(accordo) >= MIN_LATO_TENDENZA and len(contro) > 0
        info[nome] = {"monete": len(lato), "contro": len(contro), "applicato": bool(applica)}
        if not applica:
            continue
        coef = {s: (1.0 if s in accordo else (0.5 if modo == "m" else 0.0)) for s in lato}
        num = {s: coef[s] / sigma[s] for s in lato}
        den = sum(num.values())
        for s in lato:
            w = segno * num[s] / den
            if w:
                out[s] = float(w)
            else:
                out.pop(s, None)
    return out, info


class _ConTendenza:
    """Il filtro della tendenza dei 20 giorni (prova 275) sopra una strategia del funding (G1 o F5): stesse scelte, poi il filtro.
    Si mette davanti alla classe della strategia (`class PaperG1T(_ConTendenza, PaperG1)`), cosi' `super()` e' la strategia."""
    MISURA_SCARTI = PUBBLICA_FUNDING = LETTURA_ORARIA = False
    MODO_TENDENZA = "s"
    LATI_TENDENZA = ("comprato", "venduto")

    #: il paper di partenza (lo collega il bot: G1 per G1T e G1TM, F5 per F5T): si parte dalla sua decisione del periodo e dai dati che
    #: ha appena letto, cosi' non si riscarica tutto (circa 4 minuti) e si compra subito dopo (revisione del 19 dicembre 2026, C401 e
    #: C402). La banda e' quella della strategia di partenza, come nei modi «s» e «m» della ricerca. Senza di lei (spenta o non
    #: collegata) si scarica da soli.
    fonte: Optional["PaperF5"] = None

    def _dalla_fonte(self, m: int):
        """(pesi, lunghi, corti, n_uni, giornaliere) dalla decisione della fonte per il periodo m; «aspetta» se la fonte e' accesa e non
        ha ancora deciso (si riprova fra 30 minuti); None se si scarica da soli (fonte spenta, non collegata, o ha gia' deciso prima di
        un riavvio)."""
        f = self.fonte
        if f is None or not f.acceso():
            return None
        r = getattr(f, "_ultimo_risultato", None)
        g = getattr(f, "_ultime_giornaliere", None)
        if r is not None and r[0] == m and g:
            return r[1], r[2], r[3], r[4], g
        if int((f.carica() or {}).get("ultimo_lunedi", 0)) >= m:
            return None                     # la fonte ha deciso prima di un riavvio: la decisione non e' in memoria, si scarica
        return "aspetta"

    def pesi_del_lunedi(self, m: int, st: dict) -> tuple:
        d = self._dalla_fonte(m)
        if d == "aspetta":
            print(f"[{self.ETICHETTA}] la strategia di partenza non ha ancora deciso: si aspetta la sua decisione")
            return None
        if d is not None:
            pesi, lunghi, corti, n_uni, giornaliere = d
            pesi = dict(pesi)
        else:
            r = super().pesi_del_lunedi(m, st)
            if r is None:
                return None
            pesi, lunghi, corti, n_uni = r
            giornaliere = getattr(self, "_ultime_giornaliere", {}) or {}
        self._filtro_fonte = "fonte" if d is not None else "propri"
        chiusure = {s: {d_: v[1] for d_, v in gg.items()} for s, gg in giornaliere.items() if s in pesi}
        sigma = {s: sigma_30(chiusure.get(s, {}), m) for s in pesi}
        tend = {s: tendenza_20(chiusure.get(s, {}), m) for s in pesi}
        nuovi, info = filtro_tendenza(pesi, sigma, tend, self.MODO_TENDENZA, self.LATI_TENDENZA)
        self._filtro_tendenza = info | {"dati": self._filtro_fonte}
        return nuovi, set(lunghi), set(corti), n_uni


class PaperG1T(_ConTendenza, PaperG1):
    """G1T, G1 con la tendenza dei 20 giorni di ogni moneta, modo «sempre» (research/programma7/DUECENTOSETTANTACINQUESIMA.md, variante T1_s;
    revisione PASS tecnico `audits/reports/2026-12-19-PROVA275.md`; periodo chiuso 2025-2026 +859% contro +323% di G1, con 2 stop). Nel paper
    accanto a G1 per decisione del proprietario del 19 dicembre 2026 («metterle tutte e due nel paper accanto a G1, senza toccare niente di
    quello che gira adesso»): solo un confronto, non comanda il demo ne' il conto vero. Stesse scelte di G1 (banda, universo, segnale), poi il
    filtro. Interruttore `ops/paper_g1t_acceso`, stato in `data/paper_g1t.json` e su RTDB in `/paper_g1t`."""
    RAMO, ETICHETTA = "/paper_g1t", "paper_g1t"
    INTERRUTTORE_DI_SERIE = RADICE / "ops" / "paper_g1t_acceso"
    FILE_DI_SERIE = RADICE / "data" / "paper_g1t.json"
    MODO_TENDENZA = "s"


class PaperG1TM(PaperG1T):
    """G1TM, come G1T ma le monete contro la tendenza tengono meta' del peso (variante T1_m della prova 275, «solo da mostrare» nel periodo
    chiuso: +436%, Sharpe 2,38, discesa −30,3%, nessuno stop). Nel paper accanto a G1 per la stessa decisione del proprietario. Interruttore
    `ops/paper_g1tm_acceso`, stato in `data/paper_g1tm.json` e su RTDB in `/paper_g1tm`."""
    RAMO, ETICHETTA = "/paper_g1tm", "paper_g1tm"
    INTERRUTTORE_DI_SERIE = RADICE / "ops" / "paper_g1tm_acceso"
    FILE_DI_SERIE = RADICE / "data" / "paper_g1tm.json"
    MODO_TENDENZA = "m"


class PaperF5T(_ConTendenza, PaperF5):
    """F5T, F5 con la tendenza dei 20 giorni di ogni moneta, modo «sempre» (prova 278, `research/programma7/DUECENTOSETTANTOTTESIMA.md`,
    variante F5 T1_s; revisione PASS tecnico `audits/reports/2026-12-19-PROVA278.md`; periodo chiuso 2025-2026
    +3.414% contro +243% di F5, circa +2.440% con lo stop al minuto). Nel paper accanto a F5 per decisione della sessione principale del 19
    dicembre 2026 (il paper lo decide lei, 7 novembre), dopo la revisione: solo un confronto, non comanda il demo ne' il conto vero. Decide il
    lunedi' come F5, dalla decisione di F5; la tendenza usa le chiusure fino alla domenica. Interruttore `ops/paper_f5t_acceso`, stato in
    `data/paper_f5t.json` e su RTDB in `/paper_f5t`."""
    RAMO, ETICHETTA = "/paper_f5t", "paper_f5t"
    INTERRUTTORE_DI_SERIE = RADICE / "ops" / "paper_f5t_acceso"
    FILE_DI_SERIE = RADICE / "data" / "paper_f5t.json"
    MODO_TENDENZA = "s"


TETTO_F5TC = 0.30           # prova 282, variante C: nessuna moneta sopra il 30% del capitale al lunedì (dopo il 300%)


def tetto_per_moneta(pesi: dict, c: float, esposizione: float) -> tuple:
    """Il tetto della prova 282 (`duecentottantaduesima.tetto`): sul peso di capitale (peso × esposizione) nessuna moneta sopra ``c``; la parte sopra si
    ridistribuisce sulle altre dello stesso lato in proporzione al loro peso, ripetendo; se non si può, resta in contanti. Restituisce (pesi nella scala di
    partenza, contanti per lato in frazione del capitale)."""
    out, contanti = dict(pesi), {"comprato": 0.0, "venduto": 0.0}
    for nome, segno in (("comprato", 1.0), ("venduto", -1.0)):
        lato = sorted(s for s, w in pesi.items() if w * segno > 0)
        if not lato:
            continue
        x = np.array([abs(pesi[s]) * esposizione for s in lato])
        tot = float(x.sum())
        a_tetto = np.zeros(len(lato), bool)
        for _ in range(len(lato) + 1):
            sopra = (x > c + 1e-12) & ~a_tetto
            if not sopra.any():
                break
            ecc = float((x[sopra] - c).sum())
            x[sopra] = c
            a_tetto |= sopra
            libere = ~a_tetto
            if not libere.any() or x[libere].sum() <= 0:
                break
            x[libere] += ecc * x[libere] / x[libere].sum()
        for s, v in zip(lato, x):
            out[s] = segno * float(v) / esposizione
        contanti[nome] = float(tot - x.sum())
    return out, contanti


class PaperF5TC(PaperF5T):
    """F5TC, F5 con la tendenza e il tetto del 30% per moneta al lunedì (prova 282, variante C; revisione PASS tecnico
    `audits/reports/2026-12-20-PROVA282.md`). Nel paper accanto a F5 e F5T per decisione del proprietario del 20 dicembre 2026 («appena revisore termina se è
    ok mettila in paper / demo»): solo un confronto, non comanda il conto vero. Stesse scelte e stesso filtro di F5T, poi il tetto; lo stop al minuto della prova
    è quello dei conti veri e del demo, non del paper. Interruttore `ops/paper_f5tc_acceso`, stato in `data/paper_f5tc.json` e su RTDB in `/paper_f5tc`."""
    RAMO, ETICHETTA = "/paper_f5tc", "paper_f5tc"
    INTERRUTTORE_DI_SERIE = RADICE / "ops" / "paper_f5tc_acceso"
    FILE_DI_SERIE = RADICE / "data" / "paper_f5tc.json"
    TETTO = TETTO_F5TC

    def pesi_del_lunedi(self, m: int, st: dict) -> tuple:
        r = super().pesi_del_lunedi(m, st)
        if r is None:
            return None
        pesi, lunghi, corti, n_uni = r
        nuovi, contanti = tetto_per_moneta(pesi, self.TETTO, self.ESPOSIZIONE)
        self._filtro_tendenza = dict(self._filtro_tendenza or {}) | {"tetto": self.TETTO, "contanti": contanti}
        return nuovi, lunghi, corti, n_uni


class PaperF5TB(PaperF5TC):
    """F5TB, come F5TC ma con il tetto del 50% per moneta al lunedì (prova 282, variante B; revisione PASS tecnico `audits/reports/2026-12-20-PROVA282.md`; sul
    periodo chiuso 2025-2026 +2.431%, 1 stop, discesa −37,2%, contro +1.801%, 4 stop e −55,7% del tetto al 30%). Nel paper accanto a F5TC dal 20 dicembre 2026
    (il paper lo decide la sessione principale) per confrontare i due tetti in avanti. Interruttore `ops/paper_f5tb_acceso`, stato in `data/paper_f5tb.json` e su
    RTDB in `/paper_f5tb`."""
    RAMO, ETICHETTA = "/paper_f5tb", "paper_f5tb"
    INTERRUTTORE_DI_SERIE = RADICE / "ops" / "paper_f5tb_acceso"
    FILE_DI_SERIE = RADICE / "data" / "paper_f5tb.json"
    TETTO = 0.50


class PaperF5TL(PaperF5TB):
    """F5TL, come F5TB (tetto del 50%) ma con la tendenza solo sulle monete comprate; le vendute restano quelle di F5 (prova 302, variante SQ-C; revisione
    PASS tecnico `audits/reports/2026-12-26-PROVA_302.md`; 2021-2024 +11.060% contro +2.819% di F5 e +8.619% di F5TB, pari a F5TB entro l'errore). Nel paper dal
    primo lunedi' dopo l'accensione per decisione della sessione principale del 27 dicembre 2026: solo un confronto, non comanda nessun conto. Interruttore
    `ops/paper_f5tl_acceso`, stato in `data/paper_f5tl.json` e su RTDB in `/paper_f5tl`."""
    RAMO, ETICHETTA = "/paper_f5tl", "paper_f5tl"
    INTERRUTTORE_DI_SERIE = RADICE / "ops" / "paper_f5tl_acceso"
    FILE_DI_SERIE = RADICE / "data" / "paper_f5tl.json"
    LATI_TENDENZA = ("comprato",)
