"""La borsa finta: risponde come il conto demo di Binance, senza un conto demo (27 dicembre 2026).

Il proprietario: «basta terzi conti demo [...] fai in modo che i conti paper siano esattamente replicanti quelli del demo, così ogni volta
non devo aprire un conto demo». Il codice che manda gli ordini al demo (`demo_binance.DemoG1`, `demo_binance_2.DemoF5TC`) parla con
Binance da un punto solo, `ClienteDemo.chiedi`: qui c'è un cliente che ha la stessa funzione e risponde da solo, con un conto suo su un
file. Così un conto paper esegue lo stesso codice, riga per riga, dei due demo: stessi ordini, minimi, arrotondamenti, monete che mancano,
stop, ripartenze.

* **Nessun ordine esce dalla macchina.** `ClienteFinto.chiedi` non chiama mai la rete: i prezzi li legge `MercatoDemo`, che sa fare solo
  richieste pubbliche in lettura (`PERCORSI_PUBBLICI`) a `demo-fapi.binance.com`, senza chiave e senza firma. Un percorso non previsto è un
  errore, mai una richiesta.
* **I prezzi**: con `MercatoDemo` sono quelli del demo (regole delle monete, prezzo mark, miglior compratore e venditore, candele a 1 minuto e
  funding di `demo-fapi`), con `paper_rete.MercatoVero` quelli del mercato vero (`fapi`, sempre solo letture pubbliche senza chiave; a mercato
  0,05%). Una lettura sola serve tutti i conti finti (memoria di pochi secondi).
* **Ordine limite**: se attraversa il libro si esegue subito al miglior prezzo e paga da ordine a mercato (0,04%, la commissione vera del
  demo: `gate2/reports/2026-11-12-G1-funding-commissioni.md`); altrimenti aspetta. In attesa si esegue al suo prezzo (0,02%) quando il
  miglior prezzo lo raggiunge a una lettura, o quando una candela a 1 minuto intera dopo l'arrivo lo **supera** (toccarlo non basta: la coda
  del libro non si vede). **Ordine a mercato**: al miglior prezzo; la parte oltre la quantità esposta paga `OLTRE_IL_LIBRO` in più.
* **Funding**: a ogni regolamento, sulla posizione tenuta in quel momento, con il tasso e il prezzo mark del demo, anche se Binance lo
  pubblica fino a 160 minuti dopo.
* **Rifiuti** con i codici di Binance (moneta inesistente o non scambiabile, sotto i minimi, prezzo fuori dal passo o dal limite, margine
  insufficiente, «solo riduzione» senza posizione, identificativo già usato): il codice del demo li tratta come quelli veri.
* **Liquidazione**: se il valore del conto scende sotto il margine di mantenimento (`MANTENIMENTO` del valore tenuto) si chiude tutto a
  mercato e il conto si ferma lì, come farebbe Binance.

Cosa non può copiare: la coda del libro, i ritardi e i rifiuti di Binance nelle ore di caos. Quanto è fedele si misura: G1 e F5 con la
tendenza (tetto 50%) girano insieme sul demo vero e qui.
"""
from __future__ import annotations

import json
import math
import threading
import time
from pathlib import Path
from typing import Callable, Optional

import requests

from bot.portafoglio import demo_binance as demo
from bot.portafoglio.demo_binance_2 import ClienteDemo2

MAKER, TAKER = 0.0002, 0.0004              # le commissioni vere del conto demo (estratto del 12 novembre 2026)
OLTRE_IL_LIBRO = 0.0005                    # la parte di un ordine a mercato oltre la quantità del primo livello
MANTENIMENTO = 0.025                       # margine di mantenimento sul valore tenuto (Binance: da 0,4% a circa 2,5% per le monete piccole)
SALDO_INIZIALE = 5_000.0                   # come un conto demo appena aperto; il capitale con cui si lavora è 1.000 (ops/paper_come_demo_capitale), come sui demo
GIORNI_DI_REDDITI = 45                     # `_entrate` recupera al massimo 20 giorni
ORDINI_CHIUSI_TENUTI_S = 3 * 86400
ATTESA_RISPOSTA_S = 8
TETTO_DI_RETE_S, FINESTRA_DI_RETE_S = 90.0, 180.0   # C468: oltre 90 secondi di letture in 3 minuti il mercato è «troppo lento» e si aspetta
PAUSA_DOPO_UN_GUASTO_S = 60.0              # rete o Binance giù: per un minuto nessun conto finto riprova (il giro del bot non rallenta per loro)
PERCORSI_PUBBLICI = ("/fapi/v1/exchangeInfo", "/fapi/v1/premiumIndex", "/fapi/v1/ticker/bookTicker", "/fapi/v1/klines", "/fapi/v1/fundingRate", "/fapi/v1/aggTrades")
UN_MINUTO, UN_ORA = 60_000, 3_600_000
ATTESE_FUNDING_MS = tuple(m * UN_MINUTO for m in (2, 5, 10, 20, 40, 80, 160))   # quando si rilegge un regolamento (C465)
ORE_DI_RECUPERO = 72                       # il bot fermo a lungo: i regolamenti delle ultime 72 ore


_SESSIONE: Optional[requests.Session] = None


def _senza_chiave(metodo: str, url: str, headers=None, timeout: float = 15):  # noqa: ARG001
    """Le letture pubbliche partono senza l'intestazione della chiave (una chiave vuota farebbe rifiutare la richiesta), sulla stessa
    connessione (una nuova per ogni candela costa quasi un secondo)."""
    global _SESSIONE
    if _SESSIONE is None:
        _SESSIONE = requests.Session()
        _SESSIONE.mount("https://", requests.adapters.HTTPAdapter(max_retries=1))     # C478: una connessione chiusa da Binance si riapre da sola
    return _SESSIONE.request(metodo, url, timeout=min(timeout, ATTESA_RISPOSTA_S))


class ErroreDiBinance(RuntimeError):
    """Un rifiuto con lo stesso testo di `ClienteDemo.chiedi` (`METODO percorso: 400 {"code":...,"msg":"..."}`)."""

    def __init__(self, metodo: str, percorso: str, codice: int, msg: str) -> None:
        super().__init__(f'{metodo} {percorso}: 400 {{"code":{codice},"msg":"{msg}"}}')


class MercatoDemo:
    """I dati pubblici del mercato demo, solo in lettura, con una memoria breve condivisa fra i conti finti."""

    NOME = "mercato demo"
    MAKER, TAKER = MAKER, TAKER                                    # le commissioni di questo mercato

    def __init__(self, http: Callable = _senza_chiave, orologio: Callable[[], float] = time.time) -> None:
        self._cliente = demo.ClienteDemo("", "", http=http)       # solo `demo-fapi` (`demo_binance._url`), con le attese per 429 e 418
        self._cliente.NOME = "borsa_finta"
        self.orologio = orologio
        self._memoria: dict = {}
        self._guasto: Optional[tuple] = None                       # (fino a quando, l'errore)
        self._durate: list = []                                    # (quando, secondi) delle ultime letture
        self._blocco = threading.RLock()

    def _leggi(self, percorso: str, parametri: Optional[dict] = None, vale_s: float = 10.0):
        if percorso not in PERCORSI_PUBBLICI:
            raise ValueError(f"la borsa finta legge solo i dati pubblici: {percorso}")
        chiave = (percorso, tuple(sorted((parametri or {}).items())))
        with self._blocco:
            v = self._memoria.get(chiave)
            ora = self.orologio()
            if v is not None and 0 <= ora - v[0] < vale_s:
                return v[1]
            if self._guasto is not None and ora < self._guasto[0]:
                raise requests.ConnectionError(f"{self.NOME} non leggibile, si riprova dopo la pausa: {self._guasto[1]}")
            try:
                r = self._cliente.chiedi("GET", percorso, parametri)
            # un guasto esce come errore di rete, non come rifiuto (RuntimeError): il ribilancio si interrompe e si riprova, come sul demo
            except demo.LimiteBinance as exc:                      # 429 e 418: tutta l'attesa chiesta da Binance (C467: l'indirizzo è lo stesso dei demo veri)
                raise self._si_ferma(ora, str(exc), exc.attesa_s) from None
            except requests.RequestException as exc:
                raise self._si_ferma(ora, type(exc).__name__) from None
            except RuntimeError as exc:                            # C466: 451, 403, 5xx sono guasti, non rifiuti di un ordine
                if percorso.endswith("/klines") and ": 400 " in str(exc):
                    r = []                                         # una moneta che non c'è più: nessuna candela
                else:
                    raise self._si_ferma(ora, str(exc)) from None
            self._guasto = None
            fine = self.orologio()
            self._durate = [x for x in self._durate if fine - x[0] < FINESTRA_DI_RETE_S] + [(fine, max(0.0, fine - ora))]
            if sum(x[1] for x in self._durate) > TETTO_DI_RETE_S:
                self._durate = []
                raise self._si_ferma(fine, f"letture troppo lente (oltre {TETTO_DI_RETE_S:.0f} secondi in {FINESTRA_DI_RETE_S / 60:.0f} minuti)")
            if len(self._memoria) > 300:
                self._memoria = {k: x for k, x in self._memoria.items() if ora - x[0] < 700}
            self._memoria[chiave] = (ora, r)
            return r

    def _si_ferma(self, ora: float, testo: str, attesa_s: float = 0.0) -> requests.ConnectionError:
        self._guasto = (ora + max(PAUSA_DOPO_UN_GUASTO_S, attesa_s), testo[:150])
        return requests.ConnectionError(f"{self.NOME} non leggibile: {self._guasto[1]}")

    def regole(self) -> dict:
        return self._leggi("/fapi/v1/exchangeInfo", vale_s=600)

    def mark(self) -> list:
        return self._leggi("/fapi/v1/premiumIndex")

    def libro(self) -> dict:
        """{moneta: (miglior compratore, sua quantità, miglior venditore, sua quantità)}."""
        out = {}
        for x in self._leggi("/fapi/v1/ticker/bookTicker") or []:
            try:
                v = tuple(float(x[k]) for k in ("bidPrice", "bidQty", "askPrice", "askQty"))
            except (KeyError, TypeError, ValueError):
                continue
            if v[0] > 0 and v[2] > 0:
                out[x["symbol"]] = v
        return out

    def candele(self, simbolo: str, da_ms: int, a_ms: int) -> list:
        """[(apertura del minuto in ms, massimo, minimo)] dei minuti **interi** fra ``da_ms`` e ``a_ms`` (al massimo 1.500)."""
        primo = int(math.ceil(da_ms / UN_MINUTO)) * UN_MINUTO
        ultimo = int(a_ms // UN_MINUTO) * UN_MINUTO - 1                 # la fine dell'ultimo minuto finito
        if ultimo <= primo:
            return []
        quante = min(1500, (ultimo - primo) // UN_MINUTO + 2)          # fino a 99 la richiesta pesa 1 invece di 10
        r = self._leggi("/fapi/v1/klines", {"symbol": simbolo, "interval": "1m", "startTime": primo, "endTime": ultimo, "limit": quante}, vale_s=60)
        return [(int(k[0]), float(k[2]), float(k[3])) for k in r or [] if primo <= int(k[0]) <= ultimo]

    def funding_dell_ora(self, ora: int) -> list:
        """[(istante in ms, moneta, tasso, prezzo mark)] dei regolamenti dell'ora piena ``ora`` (ore dall'epoca); l'istante di Binance può
        essere qualche millisecondo dopo l'ora."""
        r = self._leggi("/fapi/v1/fundingRate", {"startTime": ora * UN_ORA - UN_MINUTO, "endTime": ora * UN_ORA + UN_MINUTO, "limit": 1000}, vale_s=90)
        out = []
        for x in r or []:
            try:
                out.append((int(x["fundingTime"]), x["symbol"], float(x["fundingRate"]), float(x.get("markPrice") or 0)))
            except (KeyError, TypeError, ValueError):
                continue
        return sorted(set(out))


class ClienteFinto(ClienteDemo2):
    """Il conto finto: stessa `chiedi` del cliente del demo, risposte calcolate qui, conto in un file suo."""

    ORDINI_TENUTI_S = ORDINI_CHIUSI_TENUTI_S       # per quanto si ricordano gli ordini chiusi

    def __init__(self, nome: str, file_conto: Path, mercato: MercatoDemo, saldo: float = SALDO_INIZIALE, file_gemello: Optional[Path] = None) -> None:
        super().__init__("", "", http=self._niente_rete)
        self.NOME, self.file_conto, self.mercato, self.saldo_iniziale = nome, Path(file_conto), mercato, float(saldo)
        self.file_gemello = file_gemello            # lo stato di chi usa il conto: se dice «ha già comprato», un conto sparito è un errore (C471)
        self._conto_mem: Optional[dict] = None
        self._funding_riprova_ms = 0                # C477: dopo una lettura del funding non riuscita si riprova fra 5 minuti

    @staticmethod
    def _niente_rete(*_a, **_k):
        raise RuntimeError("la borsa finta non manda richieste a Binance")

    # ---- il conto nel file ----
    def _ora_ms(self) -> int:
        return int(self.mercato.orologio() * 1000)

    def _carica(self) -> dict:
        if self._conto_mem is None:
            if self.file_conto.exists():
                self._conto_mem = json.loads(self.file_conto.read_text(encoding="utf-8"))   # illeggibile: errore, mai un conto nuovo
            elif self.file_gemello is not None and self.file_gemello.exists() and json.loads(self.file_gemello.read_text(encoding="utf-8")).get("acceso_dal"):
                raise RuntimeError(f"il file del conto finto {self.file_conto.name} è sparito ma il conto aveva già comprato: non se ne apre uno nuovo")
            else:
                ora = self._ora_ms()
                self._conto_mem = {"saldo": self.saldo_iniziale, "nato": ora, "ora_vista": ora // UN_ORA, "posizioni": {}, "ordini": {}, "ultimo_id": 0,
                                   "leve": {}, "unico": [], "redditi": {}, "scambiato": 0.0, "ore_funding": {}, "prezzi": {}, "liquidato": None}
                self._salva()                          # C476: nato e subito scritto, così un riavvio prima del primo ordine non lo dà per sparito
        return self._conto_mem

    def _salva(self) -> None:
        self.file_conto.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.file_conto.with_suffix(".tmp")
        tmp.write_text(json.dumps(self._conto_mem), encoding="utf-8")
        tmp.replace(self.file_conto)

    # ---- la porta unica ----
    def chiedi(self, metodo: str, percorso: str, parametri: Optional[dict] = None, firmata: bool = False):  # noqa: ARG002
        p = dict(parametri or {})
        if metodo == "GET" and percorso == "/fapi/v1/exchangeInfo":
            return self.mercato.regole()
        if metodo == "GET" and percorso == "/fapi/v1/premiumIndex":
            return self.mercato.mark()
        f = {("GET", "/fapi/v2/account"): self._account, ("GET", "/fapi/v1/openOrders"): self._aperti, ("GET", "/fapi/v1/order"): self._leggi_ordine,
             ("POST", "/fapi/v1/order"): self._ordine, ("DELETE", "/fapi/v1/order"): self._annulla, ("DELETE", "/fapi/v1/allOpenOrders"): self._annulla_tutti,
             ("GET", "/fapi/v1/income"): self._redditi, ("POST", "/fapi/v1/leverage"): self._leva, ("POST", "/fapi/v1/marginType"): self._tipo_margine,
             ("GET", "/fapi/v1/positionSide/dual"): lambda c, q: {"dualSidePosition": False},
             ("POST", "/fapi/v1/positionSide/dual"): lambda c, q: {"code": 200, "msg": "success"}}.get((metodo, percorso))
        if f is None:
            raise RuntimeError(f"{metodo} {percorso}: la borsa finta non conosce questa richiesta")
        c = self._carica()
        prima = json.dumps(c)
        try:
            self._funding(c)
            dopo = json.dumps(c)
            if dopo != prima:                       # C477: il funding contato resta, qualunque cosa succeda alla richiesta
                self._salva()
                prima = dopo
            r = f(c, p)
        except BaseException:
            self._conto_mem = json.loads(prima)          # un errore a metà non lascia il conto cambiato per metà
            raise
        if json.dumps(c) != prima:
            self._salva()
        return r

    # ---- prezzi e valori ----
    def _mark(self) -> dict:
        return {x["symbol"]: float(x["markPrice"]) for x in self.mercato.mark() if float(x.get("markPrice") or 0) > 0}

    @staticmethod
    def _prezzo(c: dict, mark: dict, s: str) -> float:
        """Il prezzo mark; se manca, l'ultimo visto (preso a ogni ora piena), poi il prezzo d'ingresso."""
        return mark.get(s) or c["prezzi"].get(s) or c["posizioni"].get(s, {"p": 0.0})["p"]

    def _non_realizzato(self, c: dict, mark: dict) -> float:
        return sum(v["q"] * (self._prezzo(c, mark, s) - v["p"]) for s, v in c["posizioni"].items())

    def _reddito(self, c: dict, tipo: str, valore: float, simbolo: str, ora: int) -> None:  # noqa: ARG002
        """Un movimento del saldo; nel registro si sommano per ora e per tipo (chi li legge, `entrate_del_conto`, somma il giorno)."""
        c["saldo"] += valore
        k = f"{int(ora // UN_ORA)}|{tipo}"
        c["redditi"][k] = c["redditi"].get(k, 0.0) + valore

    def _esegui(self, c: dict, s: str, dq: float, prezzo: float, commissione: float, ora: int) -> None:
        """Un'esecuzione: posizione (prezzo medio), utile realizzato della parte chiusa, commissione."""
        v = c["posizioni"].get(s, {"q": 0.0, "p": 0.0})
        q, p = v["q"], v["p"]
        nuovo = round(q + dq, 10)
        if q and q * dq < 0:
            chiusa = min(abs(q), abs(dq)) * (1 if q > 0 else -1)
            self._reddito(c, "REALIZED_PNL", chiusa * (prezzo - p), s, ora)
            p = prezzo if q * nuovo < 0 else p
        else:
            p = (q * p + dq * prezzo) / nuovo if nuovo else 0.0
        self._reddito(c, "COMMISSION", -abs(dq) * prezzo * commissione, s, ora)
        c["scambiato"] = c.get("scambiato", 0.0) + abs(dq) * prezzo
        if nuovo:
            c["posizioni"][s] = {"q": nuovo, "p": p, "dal": v["dal"] if q * nuovo > 0 and v.get("dal") else int(ora)}
        else:
            c["posizioni"].pop(s, None)

    def _funding(self, c: dict) -> None:
        """I regolamenti, sulle posizioni tenute a quell'ora. Ogni richiesta passa prima da qui: alla prima dopo un'ora piena le posizioni sono
        ancora quelle dell'ora piena, e se ne tiene la foto. Binance pubblica i tassi anche molti minuti dopo (C465, come `f5.py` dal 12
        novembre): la foto si rilegge agli intervalli di ``ATTESE_FUNDING_MS`` e ogni moneta si conta una volta sola."""
        ora = self._ora_ms()
        h = ora // UN_ORA
        if h > c["ora_vista"]:
            tenute = {s: v["q"] for s, v in c["posizioni"].items()}
            for k in range(max(int(c["ora_vista"]) + 1, h - ORE_DI_RECUPERO), h + 1):
                if tenute:
                    c["ore_funding"][str(k)] = {"q": tenute, "visti": [], "giro": 0}
            c["ora_vista"] = h
            limite = h - 24 * GIORNI_DI_REDDITI
            c["redditi"] = {k: v for k, v in c["redditi"].items() if int(k.split("|")[0]) >= limite}
            if tenute:
                mark = self._mark()
                c["prezzi"] = {s: mark.get(s, c["prezzi"].get(s)) for s in tenute if mark.get(s, c["prezzi"].get(s))}
        for k, foto in list(c["ore_funding"].items()):
            passati = sum(1 for a in ATTESE_FUNDING_MS if ora - int(k) * UN_ORA >= a)
            if passati <= foto["giro"] or ora < self._funding_riprova_ms:
                continue
            try:                                    # C477: un errore qui non ferma il conto (le protezioni girano); la foto resta e si riprova
                righe = self.mercato.funding_dell_ora(int(k))
            except Exception as exc:  # noqa: BLE001
                self._funding_riprova_ms = ora + 5 * UN_MINUTO
                print(f"[{self.NOME}] funding delle {int(k) % 24:02d}:00 UTC non letto, si riprova fra 5 minuti: {type(exc).__name__}: {str(exc)[:120]}")
                continue
            for t, s, tasso, prezzo in righe:
                if s not in foto["q"] or s in foto["visti"]:
                    continue
                if prezzo <= 0:
                    prezzo = float(self._mark().get(s) or c["prezzi"].get(s) or 0.0)
                self._reddito(c, "FUNDING_FEE", -foto["q"][s] * prezzo * tasso, s, t)
                foto["visti"].append(s)
            foto["giro"] = passati
            if passati == len(ATTESE_FUNDING_MS):
                if not foto["visti"] and int(k) % 8 == 0:
                    print(f"[{self.NOME}] nessun tasso di funding letto per le {int(k) % 24:02d}:00 UTC su {len(foto['q'])} posizioni")
                del c["ore_funding"][k]

    # ---- gli ordini ----
    def _filtri(self, s: str) -> Optional[tuple]:
        for x in self.mercato.regole().get("symbols", []):
            if x.get("symbol") == s:
                return x.get("status"), {g["filterType"]: g for g in x.get("filters", [])}
        return None

    @staticmethod
    def _multiplo(x: float, passo: float) -> bool:
        return passo <= 0 or abs(x / passo - round(x / passo)) < 1e-6

    def _controlla(self, c: dict, p: dict, mark: dict) -> tuple:
        """I controlli di Binance prima di accettare un ordine: (moneta, quantità con segno, prezzo limite o None, solo riduzione)."""
        no = lambda codice, msg: ErroreDiBinance("POST", "/fapi/v1/order", codice, msg)  # noqa: E731
        s, q, tipo = str(p.get("symbol")), float(p.get("quantity") or 0), p.get("type")
        trovata = self._filtri(s)
        if trovata is None or s not in mark:
            raise no(-1121, "Invalid symbol.")
        stato, f = trovata
        if p.get("side") not in ("BUY", "SELL") or tipo not in ("LIMIT", "MARKET"):
            raise no(-1116, "Invalid orderType.")
        lotto = (f.get("MARKET_LOT_SIZE") if tipo == "MARKET" else None) or f.get("LOT_SIZE") or {}
        if q <= 0 or q < float(lotto.get("minQty") or 0):
            raise no(-4003, "Quantity less than or equal to zero.")
        if q > float(lotto.get("maxQty") or math.inf):
            raise no(-4005, "Quantity greater than max quantity.")
        if not self._multiplo(q, float(lotto.get("stepSize") or 0)):
            raise no(-1111, "Precision is over the maximum defined for this asset.")
        dq = q if p["side"] == "BUY" else -q
        riduce = str(p.get("reduceOnly")).lower() == "true"
        attuale = c["posizioni"].get(s, {"q": 0.0})["q"]
        if riduce:
            if not attuale or attuale * dq > 0:
                raise no(-2022, "ReduceOnly Order is rejected.")
            dq = math.copysign(min(abs(dq), abs(attuale)), dq)
        elif stato is not None and str(stato) != "TRADING":
            raise no(-4140, "Invalid symbol status for opening position.")
        limite = None
        if tipo == "LIMIT":
            limite = float(p.get("price") or 0)
            if limite <= 0 or not self._multiplo(limite, float((f.get("PRICE_FILTER") or {}).get("tickSize") or 0)):
                raise no(-4014, "Price not increased by tick size.")
            pp = f.get("PERCENT_PRICE") or {}
            if dq > 0 and limite > mark[s] * float(pp.get("multiplierUp") or math.inf):
                raise no(-4016, "Limit price can't be higher than the mark price cap.")
            if dq < 0 and limite < mark[s] * float(pp.get("multiplierDown") or 0):
                raise no(-4024, "Limit price can't be lower than the mark price floor.")
        minimo = float((f.get("MIN_NOTIONAL") or {}).get("notional") or 0)
        if not riduce and abs(dq) * (limite or mark[s]) < minimo - 1e-9:
            raise no(-4164, f"Order's notional must be no smaller than {minimo:g} (unless you choose reduce only).")
        cid = p.get("newClientOrderId")
        if cid and any(o["cid"] == cid and o["stato"] == "NEW" for o in c["ordini"].values()):
            raise no(-4116, "ClientOrderId is duplicated.")
        if not riduce and self._margine_impegnato(c, mark, (s, dq, limite or mark[s])) > c["saldo"] + self._non_realizzato(c, mark) + 1e-9:
            raise no(-2019, "Margin is insufficient.")
        return s, dq, limite, riduce

    def _margine_impegnato(self, c: dict, mark: dict, nuovo: Optional[tuple] = None) -> float:
        """Il margine iniziale come Binance con una posizione per moneta: il lato più grande fra «posizione più acquisti in attesa» e «posizione
        meno vendite in attesa», diviso la leva."""
        compra: dict = {}
        vende: dict = {}
        voci = [(o["s"], o["dq"], o["limite"]) for o in c["ordini"].values() if o["stato"] == "NEW" and not o["riduce"]] + ([nuovo] if nuovo else [])
        for s, dq, p in voci:
            (compra if dq > 0 else vende)[s] = (compra if dq > 0 else vende).get(s, 0.0) + abs(dq) * p
        tot = 0.0
        for s in set(c["posizioni"]) | set(compra) | set(vende):
            v = c["posizioni"].get(s, {"q": 0.0, "p": 0.0})
            n = v["q"] * self._prezzo(c, mark, s)
            tot += max(abs(n + compra.get(s, 0.0)), abs(n - vende.get(s, 0.0))) / float(c["leve"].get(s) or 20)
        return tot

    def _a_mercato(self, c: dict, s: str, dq: float, ora: int, tetto: Optional[float] = None) -> float:
        """Esegue subito contro il miglior prezzo; ritorna il prezzo medio. ``tetto`` = il prezzo limite di un ordine che attraversa il libro."""
        b = self.mercato.libro().get(s)
        if b is None:
            m = self._prezzo(c, self._mark(), s)
            b = (m, math.inf, m, math.inf)
        prezzo, esposta = (b[2], b[3]) if dq > 0 else (b[0], b[1])
        oltre = max(0.0, abs(dq) - esposta) / abs(dq)
        peggio = prezzo * (1 + math.copysign(OLTRE_IL_LIBRO, dq))
        if tetto is not None:
            peggio = min(peggio, tetto) if dq > 0 else max(peggio, tetto)
        medio = prezzo * (1 - oltre) + peggio * oltre
        self._esegui(c, s, dq, medio, self.mercato.TAKER, ora)
        return medio

    def _ordine(self, c: dict, p: dict) -> dict:
        ora, mark = self._ora_ms(), self._mark()
        self._guarda_i_limiti(c, ora)
        s, dq, limite, riduce = self._controlla(c, p, mark)
        c["ultimo_id"] += 1
        o = {"id": c["ultimo_id"], "cid": p.get("newClientOrderId") or f"finto-{c['ultimo_id']}", "s": s, "dq": dq, "limite": limite, "riduce": riduce,
             "tipo": p["type"], "stato": "NEW", "messo": ora, "prezzo": None, "chiuso": None}
        b = self.mercato.libro().get(s)
        if limite is None or (b is not None and (b[2] <= limite if dq > 0 else b[0] >= limite)):
            o.update({"stato": "FILLED", "prezzo": self._a_mercato(c, s, dq, ora, tetto=limite), "chiuso": ora, "subito": True})
        c["ordini"][str(o["id"])] = o
        for k in [k for k, x in c["ordini"].items() if x["stato"] != "NEW" and ora - (x["chiuso"] or x["messo"]) > 1000 * self.ORDINI_TENUTI_S]:
            del c["ordini"][k]
        return self._mostra(o)

    @staticmethod
    def _mostra(o: dict) -> dict:
        fatto = o["stato"] == "FILLED"
        return {"orderId": o["id"], "clientOrderId": o["cid"], "symbol": o["s"], "side": "BUY" if o["dq"] > 0 else "SELL", "type": o["tipo"], "status": o["stato"],
                "origQty": demo.testo(abs(o["dq"])), "executedQty": demo.testo(abs(o["dq"])) if fatto else "0", "avgPrice": str(o["prezzo"] or 0),
                "price": str(o["limite"] or 0), "reduceOnly": o["riduce"], "time": o["messo"], "updateTime": o["chiuso"] or o["messo"]}

    def _fatto(self, c: dict, o: dict, ora: int) -> None:
        """L'ordine in attesa si esegue al suo prezzo; uno di «sola riduzione» solo per la posizione che c'è ancora."""
        dq = o["dq"]
        if o["riduce"]:
            attuale = c["posizioni"].get(o["s"], {"q": 0.0})["q"]
            if not attuale or attuale * dq > 0:
                o.update({"stato": "EXPIRED", "chiuso": ora})
                return
            o["dq"] = dq = math.copysign(min(abs(dq), abs(attuale)), dq)
        self._esegui(c, o["s"], dq, o["limite"], self.mercato.MAKER, ora)
        o.update({"stato": "FILLED", "prezzo": o["limite"], "chiuso": ora})

    def _guarda_i_limiti(self, c: dict, ora: int) -> None:
        """A ogni richiesta: gli ordini in attesa che il miglior prezzo di adesso raggiunge."""
        attesa = [o for o in c["ordini"].values() if o["stato"] == "NEW"]
        if not attesa:
            return
        libro = self.mercato.libro()
        for o in attesa:
            b = libro.get(o["s"])
            if b is not None and (b[2] <= o["limite"] if o["dq"] > 0 else b[0] >= o["limite"]):
                self._fatto(c, o, ora)

    def _guarda_le_candele(self, c: dict, o: dict, ora: int) -> None:
        """Quando il codice chiede di un ordine o lo annulla: le candele a 1 minuto da quando è nel libro."""
        if o["stato"] != "NEW":
            return
        for t, alto, basso in self.mercato.candele(o["s"], o["messo"], ora):
            if (basso < o["limite"]) if o["dq"] > 0 else (alto > o["limite"]):
                self._fatto(c, o, t + UN_MINUTO)
                return

    def _trova(self, c: dict, p: dict) -> Optional[dict]:
        if p.get("orderId") is not None:
            o = c["ordini"].get(str(p["orderId"]))
        else:
            o = next((x for x in reversed(list(c["ordini"].values())) if x["cid"] == p.get("origClientOrderId")), None)
        return o if o is not None and o["s"] == p.get("symbol") else None

    def _leggi_ordine(self, c: dict, p: dict) -> dict:
        o = self._trova(c, p)
        if o is None:
            raise ErroreDiBinance("GET", "/fapi/v1/order", -2013, "Order does not exist.")
        self._guarda_i_limiti(c, self._ora_ms())
        self._guarda_le_candele(c, o, self._ora_ms())
        return self._mostra(o)

    def _annulla(self, c: dict, p: dict) -> dict:
        o = self._trova(c, p)
        if o is not None:
            self._guarda_le_candele(c, o, self._ora_ms())
        if o is None or o["stato"] != "NEW":
            raise ErroreDiBinance("DELETE", "/fapi/v1/order", -2011, "Unknown order sent.")
        o.update({"stato": "CANCELED", "chiuso": self._ora_ms()})
        return self._mostra(o)

    def _annulla_tutti(self, c: dict, p: dict) -> dict:
        for o in c["ordini"].values():
            if o["s"] == p.get("symbol") and o["stato"] == "NEW":
                self._guarda_le_candele(c, o, self._ora_ms())
                if o["stato"] == "NEW":
                    o.update({"stato": "CANCELED", "chiuso": self._ora_ms()})
        return {"code": 200, "msg": "The operation of cancel all open order is done."}

    def _aperti(self, c: dict, p: dict) -> list:
        self._guarda_i_limiti(c, self._ora_ms())
        return [self._mostra(o) for o in c["ordini"].values() if o["stato"] == "NEW" and p.get("symbol") in (None, o["s"])]

    # ---- il conto ----
    def _account(self, c: dict, p: dict) -> dict:  # noqa: ARG002
        ora, mark = self._ora_ms(), self._mark()
        self._guarda_i_limiti(c, ora)
        sparite = [s for s in c["posizioni"] if s not in mark]
        if sparite and mark:                                      # C470: una moneta tolta dal listino si chiude all'ultimo prezzo, come fa Binance
            note = {x.get("symbol") for x in self.mercato.regole().get("symbols", [])}
            for s in sparite:
                if s not in note:
                    print(f"[{self.NOME}] {s} tolta dal listino: chiusa a {self._prezzo(c, mark, s):g}")
                    self._esegui(c, s, -c["posizioni"][s]["q"], self._prezzo(c, mark, s), TAKER, ora)
        valore = c["saldo"] + self._non_realizzato(c, mark)
        tenuto = sum(abs(v["q"]) * self._prezzo(c, mark, s) for s, v in c["posizioni"].items())
        if tenuto and valore <= MANTENIMENTO * tenuto:
            print(f"[{self.NOME}] LIQUIDAZIONE del conto finto: valore {valore:.2f}, tenuto {tenuto:.2f}")
            for o in c["ordini"].values():
                if o["stato"] == "NEW":
                    o.update({"stato": "CANCELED", "chiuso": ora})
            for s, v in list(c["posizioni"].items()):
                self._a_mercato(c, s, -v["q"], ora)
            if c["saldo"] < 0:
                self._reddito(c, "INSURANCE_CLEAR", -c["saldo"], "", ora)
            c["liquidato"] = ora
            valore = c["saldo"]
        impegnato = self._margine_impegnato(c, mark)
        posizioni = []
        for s in sorted(set(c["posizioni"]) | set(c["leve"])):
            v = c["posizioni"].get(s, {"q": 0.0, "p": 0.0})
            posizioni.append({"symbol": s, "positionAmt": demo.testo(v["q"]), "entryPrice": str(v["p"]),
                              "leverage": str(int(c["leve"].get(s) or 20)), "isolated": False, "unrealizedProfit": str(v["q"] * (self._prezzo(c, mark, s) - v["p"]))})
        return {"totalMarginBalance": str(valore), "totalWalletBalance": str(c["saldo"]), "availableBalance": str(max(0.0, valore - impegnato)),
                "assets": [{"asset": "USDT", "walletBalance": str(c["saldo"]), "marginBalance": str(valore)}], "positions": posizioni}

    def _redditi(self, c: dict, p: dict) -> list:
        da, fino = int(p.get("startTime") or 0), int(p.get("endTime") or self._ora_ms())
        out = []
        for k, v in c["redditi"].items():
            ora, tipo = k.split("|")
            if da <= int(ora) * UN_ORA <= fino and p.get("incomeType") in (None, tipo):
                out.append({"incomeType": tipo, "income": f"{v:.8f}", "asset": "USDT", "symbol": "", "time": int(ora) * UN_ORA})
        return sorted(out, key=lambda r: r["time"])[: int(p.get("limit") or 100)]

    def _leva(self, c: dict, p: dict) -> dict:
        s = str(p.get("symbol"))
        if self._filtri(s) is None:
            raise ErroreDiBinance("POST", "/fapi/v1/leverage", -1121, "Invalid symbol.")
        c["leve"][s] = int(p["leverage"])
        return {"symbol": s, "leverage": c["leve"][s], "maxNotionalValue": "0"}

    def _tipo_margine(self, c: dict, p: dict) -> dict:
        s = str(p.get("symbol"))
        if self._filtri(s) is None:
            raise ErroreDiBinance("POST", "/fapi/v1/marginType", -1121, "Invalid symbol.")
        if s in c["unico"]:
            raise ErroreDiBinance("POST", "/fapi/v1/marginType", -4046, "No need to change margin type.")
        c["unico"].append(s)
        return {"code": 200, "msg": "success"}
