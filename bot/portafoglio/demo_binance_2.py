"""F5 con la tendenza e il tetto (prova 282) sul **secondo conto demo** di Binance (future USDⓈ-M): ordini veri, soldi finti.

Il proprietario, 20 dicembre 2026: «appena revisore termina se è ok mettila in paper / demo» (revisione PASS tecnico,
`audits/reports/2026-12-20-PROVA282.md`), poi «ho aperto un secondo conto demo, dimmi dove mettere le KEY?». Il primo conto demo
(`demo_binance.DemoG1`) resta su G1 ogni giorno; questo secondo conto esegue la decisione del paper `f5.PaperF5TC` (F5 con la tendenza
dei 20 giorni e il tetto del 50% per moneta, prova 282 variante B, `f5.PaperF5TB`; scelta del proprietario del 20 dicembre 2026: «Si usa F5 su demo
con tetto al 50... la 30 lasciala in paper per ora»), che decide il lunedì alle 00:05 UTC e scrive `data/paper_f5tb.json`: i suoi pesi sono
già filtrati, con il tetto e al 300% (ogni lato al massimo 150% del capitale), e qui si eseguono così come sono.

* **Riusa il primo demo** (`DemoG1`, con le revisioni del percorso degli ordini): stessi ordini (limite al prezzo mark per un'ora, poi
  il resto a mercato), stesse protezioni (margine unico, stop sul conto a −35% dal massimo con il pavimento del 65% del capitale di
  partenza, il pulsante che chiude tutto, le chiusure da fermo ogni minuto fino al conto vuoto, «riparti» a conto vuoto), stessi limiti
  del demo (somma dei pesi 3,5, peso massimo per moneta 90%, capitale nel file fino a 10.000 USDT), stessi allarmi (anche al telefono,
  con il nome «Demo 2 di Binance»). Il codice del primo demo e del conto vero non cambia.
* **Tutto suo**: il ramo di Firebase `/demo_binance_2`, l'interruttore `ops/demo_binance_2_acceso`, lo stato `data/demo_binance_2.json`,
  il capitale `ops/demo_binance_2_capitale` (1.000 USDT, come il primo demo), i comandi «chiudi tutto» e «riparti»
  (`/commands/demo_binance_2_chiudi_tutto` e `/commands/demo_binance_2_riparti`, o un testo nuovo nei file `ops/demo_binance_2_chiudi_tutto`
  e `ops/demo_binance_2_riparti`). **Niente eventi.**
* **Solo `demo-fapi.binance.com`**: il cliente (`ClienteDemo2`) è quello del primo demo con un altro nome nel log, e il suo indirizzo
  passa da `demo_binance._url`, che rifiuta ogni altro indirizzo; il conto accetta solo il suo cliente (mai quello del conto vero).
  Le chiavi sono quelle del secondo conto demo, `BINANCE_DEMO2_API_KEY` e `BINANCE_DEMO2_API_SECRET` nel `.env` della macchina (mai
  nel repository); quelle del primo demo e del conto vero non servono mai a costruire un cliente. Il segreto può essere quello della
  chiave generata dal sistema (firma HMAC) o il testo PEM della chiave generata da sé (con ``\\n`` al posto degli a capo).
* **Un altro conto davvero** (revisione del 20 dicembre 2026, C414: con le chiavi del primo demo, alla prima decisione `parti_da_zero`
  chiuderebbe le posizioni di G1): (a) la chiave uguale a `BINANCE_DEMO_API_KEY` o a `BINANCE_API_KEY` (solo un confronto, mai
  stampata né scritta) si rifiuta: nessuna richiesta a Binance e l'allarme `chiave_di_un_altro_conto`; (b) prima del primo acquisto
  (``acceso_dal`` né nello stato né su Firebase) il conto deve essere vuoto, senza posizioni né ordini aperti, come il conto vero
  (problema 59): altrimenti nessun ordine, nessuna chiusura (nemmeno dal pulsante), nessuno stop e nessun controllo del margine, con
  l'allarme `conto_non_vuoto` (al telefono); si sblocca da solo quando il conto è vuoto.
* **La settimana di F5, come il conto vero** (`conto_vero.STRATEGIE["F5"]`): la decisione vale 8 giorni e 2 ore (oltre, il paper si è
  fermato e niente ordini nuovi, con l'allarme); compra quando il lunedì c'è una decisione nuova (il giro gira subito dopo quello del
  paper, `bot/main.py`), e una decisione non ancora eseguita si esegue appena si può, in qualunque giorno (la settimana non si salta,
  13 dicembre 2026). **Acceso a metà settimana compra subito** la decisione del lunedì (il proprietario, 16 dicembre 2026, per il
  conto spento e riacceso: «compra subito»; sul demo vale anche alla prima accensione, come ha sempre fatto il primo demo).
* **Dopo lo stop sul conto riparte da solo, il lunedì dopo**, come il conto vero (il proprietario, 12 dicembre 2026: «va bene il
  lunedì dopo»): dal giorno dopo lo stop, a conto vuoto e sopra il pavimento del 65%, il conto esce dal fermo senza il «riparti» e
  compra alla prima decisione con data dopo il giorno dello stop (il primo lunedì dopo; una ripartenza arrivata in ritardo, dopo la
  decisione di quel lunedì, la esegue: C354). Non dopo il pulsante (nemmeno premuto durante il fermo dello stop: C350), e sotto il
  pavimento non riprova (C351: nemmeno con un capitale nuovo nel file): serve il «riparti» del proprietario.
"""
from __future__ import annotations

import hmac
import os
import time
from pathlib import Path
from typing import Callable, Optional

from bot.portafoglio import demo_binance as demo

RADICE = demo.RADICE
NOME = "demo_binance_2"                                   # il ramo su Firebase (/demo_binance_2) e il prefisso del log
INTERRUTTORE = RADICE / "ops" / "demo_binance_2_acceso"
FILE_STATO = RADICE / "data" / "demo_binance_2.json"
FILE_CAPITALE = RADICE / "ops" / "demo_binance_2_capitale"
FILE_CHIUDI = RADICE / "ops" / "demo_binance_2_chiudi_tutto"
FILE_RIPARTI = RADICE / "ops" / "demo_binance_2_riparti"
FILE_DECISIONE = RADICE / "data" / "paper_f5tb.json"     # scritto da `f5.PaperF5TB` (tetto 50%) il lunedì (un test lo confronta con il paper)
COMANDO_CHIUDI = "/commands/demo_binance_2_chiudi_tutto"
COMANDO_RIPARTI = "/commands/demo_binance_2_riparti"
CHIAVE_ENV, SEGRETO_ENV = "BINANCE_DEMO2_API_KEY", "BINANCE_DEMO2_API_SECRET"
# C414 (revisione del 20 dicembre 2026): le chiavi degli altri due conti, lette SOLO per un confronto con la chiave del secondo demo (mai
# per costruire un cliente, mai stampate né scritte): uguali, il secondo demo lavorerebbe sul conto di un altro
CHIAVI_DEGLI_ALTRI = ("BINANCE_DEMO_API_KEY", "BINANCE_API_KEY")
NESSUN_FILE = Path(os.devnull)                           # niente eventi: al primo demo si passa questo al posto dei loro file
# F5 decide il lunedì alle 00:05 UTC: oltre 8 giorni e 2 ore il paper si è fermato (lo stesso valore del conto vero con F5)
ETA_MASSIMA_DECISIONE_S = 8 * 86400 + 2 * 3600
DECIDE_IL_LUNEDI = True                                  # C443: una decisione mai eseguita non passa alla settimana dopo
# C445 (24 dicembre 2026): il paper non mette più del 50% su una moneta; oltre (con un punto di margine) è un errore del suo tetto, e il
# controllo indipendente dei pesi rifiuta la decisione. Lo stesso numero della riga del conto vero (`conto_vero.STRATEGIE`)
PESO_MASSIMO_MONETA = 0.51
RIPARTENZA_DA_SOLA = True                                # dopo lo stop sul conto, il lunedì dopo (come il conto vero)


class ClienteDemo2(demo.ClienteDemo):
    """Le richieste al secondo conto demo: le stesse del primo (solo `demo-fapi.binance.com`, `demo_binance._url`), con il nome suo."""

    NOME = NOME


class DemoF5TC(demo.DemoG1):
    NOME = NOME
    STRATEGIA = "F5 con la tendenza e il tetto al 50%"
    HOST = demo.HOST_DEMO
    COMANDO_CHIUDI, COMANDO_RIPARTI = COMANDO_CHIUDI, COMANDO_RIPARTI
    INTERRUTTORE_DI_SERIE, FILE_CAPITALE_DI_SERIE = INTERRUTTORE, FILE_CAPITALE
    FILE_COMANDI_DI_SERIE = (FILE_CHIUDI, FILE_RIPARTI)
    ETA_MASSIMA_DECISIONE_S, DECIDE_IL_LUNEDI = ETA_MASSIMA_DECISIONE_S, DECIDE_IL_LUNEDI
    PESO_MASSIMO_MONETA = PESO_MASSIMO_MONETA
    RIPARTENZA_DA_SOLA = RIPARTENZA_DA_SOLA
    MANCA_CHIAVE = f"manca la chiave del secondo conto demo ({CHIAVE_ENV} e {SEGRETO_ENV} nel .env)"
    CHIAVE_ILLEGGIBILE = "chiave del secondo conto demo non leggibile"
    CHI_AL_TELEFONO = "Demo 2 di Binance"

    def __init__(self, fb, cliente: Optional[ClienteDemo2] = None, file_stato: Path = FILE_STATO,
                 file_decisione: Path = FILE_DECISIONE, interruttore: Path = INTERRUTTORE, file_chiudi: Path = FILE_CHIUDI,
                 file_riparti: Path = FILE_RIPARTI, file_capitale: Path = FILE_CAPITALE,
                 avvisa: Optional[Callable[[str], None]] = None) -> None:
        if cliente is not None and not isinstance(cliente, ClienteDemo2):
            raise TypeError("il secondo conto demo parla solo con ClienteDemo2 (demo-fapi.binance.com, le sue chiavi)")
        super().__init__(fb, cliente=cliente, file_stato=file_stato, file_g1=file_decisione, interruttore=interruttore,
                         file_eventi=NESSUN_FILE, interruttore_eventi=NESSUN_FILE, file_chiudi=file_chiudi,
                         file_riparti=file_riparti, file_capitale=file_capitale, avvisa=avvisa)
        self._riparti_da_solo = False                     # in questo giro il «riparti» lo dà la ripartenza dopo lo stop
        self._esito_da_solo: Optional[bool] = None        # l'esito del controllo del «riparti» in quel giro
        self._pulsante_visto = False                      # in questo giro il pulsante è stato premuto (C350: da fermo tiene fermo)
        # C414: in questo giro il conto non è vuoto alla prima accensione (niente ordini, chiusure, stop o margine); vero finché le
        # protezioni del giro non lo hanno letto
        self._prima_bloccata = True

    # ---- niente eventi; le chiavi sue ----
    def eventi_accesi(self) -> bool:
        return False

    def eventi_aperti(self) -> dict:
        return {}

    @staticmethod
    def chiave_di_un_altro_conto() -> Optional[str]:
        """C414: il motivo, se la chiave del secondo demo è la stessa del primo demo o del conto vero (solo un confronto: la chiave
        non si stampa né si scrive mai); None altrimenti."""
        k = os.environ.get(CHIAVE_ENV, "")
        if not k:
            return None
        uguali = [n for n in CHIAVI_DEGLI_ALTRI if hmac.compare_digest(os.environ.get(n, "").encode(), k.encode())]
        if not uguali:
            return None
        return (f"la chiave del secondo conto demo ({CHIAVE_ENV}) è la stessa di {' e di '.join(uguali)}: lavorerebbe sul conto di un "
                f"altro; niente richieste a Binance finché nell'ambiente del bot non c'è la chiave del secondo conto demo")

    def cliente(self) -> Optional[ClienteDemo2]:
        if self._cliente is None:
            if self.chiave_di_un_altro_conto():
                return None
            k, s = os.environ.get(CHIAVE_ENV, ""), os.environ.get(SEGRETO_ENV, "").replace("\\n", "\n")
            if k and s:
                self._cliente = ClienteDemo2(k, s)
        return self._cliente

    def _giro(self, now: float) -> None:
        """C414: con la chiave di un altro conto, nessuna richiesta a Binance; lo stato e l'allarme `chiave_di_un_altro_conto` (al
        telefono quando si accende). Altrimenti il giro del primo demo."""
        motivo = self.chiave_di_un_altro_conto() if self.acceso() else None
        if motivo:
            st = self.carica()
            self._allarme(st, now, "chiave_di_un_altro_conto", motivo)
            self._scrivi("stato", {"stato": f"fermo: {motivo}", "aggiornato": now})
            self._salva_senza_fermare(st)
            return
        super()._giro(now)

    # ---- C414: alla prima accensione il conto deve essere vuoto (come il conto vero, problema 59) ----
    def _acceso_su_firebase(self) -> Optional[float]:
        """L'ora della prima accensione scritta su Firebase (`/demo_binance_2/acceso_dal`), se c'è: con il file di stato perso il conto
        non si scambia per uno nuovo (le posizioni sono sue)."""
        if self.fb is None:
            return None
        try:
            v = self.fb.get_rtdb(f"/{self.NOME}/acceso_dal")
            return float(v["ora"]) if isinstance(v, dict) and v.get("ora") else None
        except Exception:  # noqa: BLE001
            return None

    def _non_vuoto_alla_prima_accensione(self, c: ClienteDemo2, st: dict, now: float) -> bool:
        """Prima del primo acquisto (``acceso_dal`` né nello stato né su Firebase) si leggono posizioni e ordini aperti a ogni giro: con
        qualcosa sul conto (per esempio le chiavi di un altro conto demo, o una seconda chiave dello stesso), vero e l'allarme
        `conto_non_vuoto`; il giro non manda ordini, non chiude, non controlla lo stop né il margine (niente di quello che c'è è suo).
        Si sblocca da solo quando il conto è vuoto. Un errore di lettura risale: il giro si ferma lì, come per le protezioni."""
        self._prima_bloccata = True
        if not st.get("acceso_dal"):
            ripreso = self._acceso_su_firebase()
            if ripreso:
                st["acceso_dal"] = ripreso
                print(f"[{self.NOME}] prima accensione ripresa da Firebase ({time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime(ripreso))})")
        if st.get("acceso_dal"):
            self._prima_bloccata = False
            self._allarme(st, now, "conto_non_vuoto", None)
            return False
        _, _, posizioni = self._conto(c)
        aperti = sorted({o["symbol"] for o in c.chiedi("GET", "/fapi/v1/openOrders", firmata=True) or []})
        non_vuoto = None
        if posizioni or aperti:
            non_vuoto = (f"il conto non è vuoto alla prima accensione (posizioni: {', '.join(sorted(posizioni)) or 'nessuna'}; ordini "
                         f"aperti: {', '.join(aperti) or 'nessuno'}): forse sono le chiavi di un altro conto; niente ordini, chiusure né "
                         f"stop finché il conto non è vuoto")
        self._allarme(st, now, "conto_non_vuoto", non_vuoto)
        self._prima_bloccata = bool(non_vuoto)
        if non_vuoto:
            self._scrivi("stato", {"stato": f"fermo: {non_vuoto}", "aggiornato": now})
        return bool(non_vuoto)

    def _livello_di_stop(self, st: dict) -> float:
        """Prima del primo acquisto il conto non ha posizioni sue: lo stop non chiude quelle di un altro (come il conto vero,
        problema 69)."""
        if not st.get("acceso_dal"):
            return 0.0
        return super()._livello_di_stop(st)

    def _ordini_nuovi_ammessi(self, c: ClienteDemo2, st: dict, now: float) -> bool:
        return not self._prima_bloccata

    def valuta(self, c: ClienteDemo2, st: dict, now: float) -> dict:
        return st if self._prima_bloccata else super().valuta(c, st, now)

    def controlla_margine(self, c: ClienteDemo2, st: dict, now: float) -> dict:
        return st if self._prima_bloccata else super().controlla_margine(c, st, now)

    def parti_da_zero(self, c: ClienteDemo2, st: dict, now: float) -> dict:
        """Il primo acquisto: ``acceso_dal`` nello stato e su Firebase prima di ogni ordine (il conto è stato letto vuoto in questo
        giro)."""
        if not st.get("acceso_dal"):
            if self._prima_bloccata:                   # non capita: il giro non arriva qui con il conto non vuoto
                raise RuntimeError("conto non vuoto alla prima accensione: niente ordini")
            st["acceso_dal"] = now
            self._scrivi("acceso_dal", {"ora": now, "data": time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime(now))})
            self.salva(st)
            print(f"[{self.NOME}] prima accensione: il conto è vuoto, primo acquisto della decisione di {self.STRATEGIA}")
        return super().parti_da_zero(c, st, now)

    def ribilancia(self, c: ClienteDemo2, st: dict, pesi: dict, giorno: int, now: float, solo: Optional[set] = None) -> dict:
        if solo is not None:
            raise RuntimeError("niente eventi sul secondo conto demo")
        return super().ribilancia(c, st, pesi, giorno, now)

    def _entrate(self, c: ClienteDemo2, st: dict, now: float) -> dict:
        """Funding e commissioni dal primo giorno di questo conto (il primo demo li recupera dal 24 ottobre 2026, `INIZIO_DEMO`)."""
        st.setdefault("entrate_chiuse_fino", int(now // 86400) - 1)
        return super()._entrate(c, st, now)

    def _ambiente(self, now: float) -> dict:
        return {**super()._ambiente(now), "ripartenza_da_sola": self.RIPARTENZA_DA_SOLA}

    # ---- la ripartenza da sola dopo lo stop sul conto, come il conto vero (`conto_vero.ContoVeroG1`, 12 dicembre 2026) ----
    def protezioni(self, c: ClienteDemo2, st: dict, now: float) -> dict:
        self._pulsante_visto = False
        try:
            self._allarme(st, now, "chiave_di_un_altro_conto", None)   # qui la chiave è la sua (`_giro`)
            if self._non_vuoto_alla_prima_accensione(c, st, now):     # C414: niente pulsante, stop o chiusure su un conto non suo
                return st
            return super().protezioni(c, st, now)
        finally:
            self._pulsante_visto = False

    def _comando_file(self, f: Path, st: dict, chiave: str) -> bool:
        visto = super()._comando_file(f, st, chiave)
        if visto and chiave == "eseguito_chiudi":
            self._pulsante_visto = True
        return visto

    def _comando(self, percorso: Optional[str]) -> bool:
        if percorso == self.COMANDO_RIPARTI and self._riparti_da_solo:
            return True
        visto = super()._comando(percorso)
        if visto and percorso == self.COMANDO_CHIUDI:
            self._pulsante_visto = True
        return visto

    def _da_fermo(self, c: ClienteDemo2, st: dict, now: float) -> dict:
        if self._pulsante_visto and st.get("fermo") and not st["fermo"].get("pulsante"):
            # C350: il pulsante premuto (dashboard o file) durante il fermo dello stop tiene fermo il conto: niente ripartenza da sola,
            # serve il «riparti» del proprietario
            st["fermo"]["pulsante"] = now
            self._scrivi("fermo", st["fermo"])
            self._salva_senza_fermare(st)
            print(f"[{self.NOME}] pulsante premuto da fermo: il conto resta fermo fino al «riparti» del proprietario")
        fermo = dict(st.get("fermo") or {})
        ultimo_prima = int(st.get("ultimo_giorno") or 0)   # C354: la decisione eseguita prima dello stop
        self._riparti_da_solo, self._esito_da_solo = self._ripartenza_da_sola_dovuta(st, now), None
        try:
            st = super()._da_fermo(c, st, now)
        finally:
            da_solo, esito = self._riparti_da_solo, self._esito_da_solo
            self._riparti_da_solo, self._esito_da_solo = False, None
        if da_solo:
            self._dopo_la_ripartenza_da_sola(st, fermo, esito, now, ultimo_prima)
        return st

    def _ripartenza_da_sola_dovuta(self, st: dict, now: float) -> bool:
        """Vero quando il fermo è lo stop sul conto (non il pulsante), il conto è già vuoto, la ripartenza da sola non è già stata
        rifiutata per questo fermo, ed è almeno il giorno dopo quello dello stop (UTC)."""
        fermo = st.get("fermo") or {}
        if not self.RIPARTENZA_DA_SOLA or not fermo:
            return False
        if not str(fermo.get("motivo") or "").startswith("stop sul conto"):
            return False
        if not fermo.get("vuoto") or fermo.get("ripartenza_da_sola_rifiutata") or fermo.get("pulsante"):
            return False
        try:
            giorno_stop = int(float(fermo["ora"]) // 86400)
        except (KeyError, TypeError, ValueError):
            return False
        return int(now // 86400) > giorno_stop

    def _riparti_ammesso(self, c: ClienteDemo2, st: dict, now: float) -> Optional[bool]:
        """Come il primo demo; nella ripartenza da sola il pavimento del 65% conta sempre (C351): un capitale nuovo nel file non la fa
        passare sotto il pavimento (lì serve il «riparti» del proprietario)."""
        if self._riparti_da_solo and st.get("capitale_in_attesa") is not None:
            tetto = st.pop("capitale_in_attesa")
            try:
                esito = super()._riparti_ammesso(c, st, now)
            finally:
                st["capitale_in_attesa"] = tetto
        else:
            esito = super()._riparti_ammesso(c, st, now)
        if self._riparti_da_solo:
            self._esito_da_solo = esito
        return esito

    def _dopo_la_ripartenza_da_sola(self, st: dict, fermo: dict, esito: Optional[bool], now: float, ultimo_prima: int = 0) -> None:
        """Ripartito: compra solo alla prima decisione con data DOPO il giorno dello stop (``ultimo_giorno`` è il più alto fra la decisione
        eseguita prima dello stop e il giorno dello stop, C354). Rifiutato dal controllo del «riparti» (sotto il pavimento): non riprova.
        Non letto (None) o comando non consumato: riprova al minuto dopo."""
        giorno_stop = int(float(fermo.get("ora") or now) // 86400)
        if not st.get("fermo"):
            st["ultimo_giorno"] = max(int(ultimo_prima or 0), giorno_stop)
            nota = {"ora": now, "stop": fermo.get("ora"), "motivo": fermo.get("motivo"),
                    "compra_alla_decisione_dopo_il": time.strftime("%Y-%m-%d", time.gmtime(giorno_stop * 86400))}
            self._scrivi("ripartenza_da_sola", nota)
            testo = (f"ripartito da solo dopo lo stop ({fermo.get('motivo')}): compra alla prima decisione di {self.STRATEGIA} "
                     f"dopo il {nota['compra_alla_decisione_dopo_il']}")
            print(f"[{self.NOME}] {testo}")
            self._telefono("stop", testo, now, nodo=("ripartenza_da_sola", fermo.get("ora")))
            self.salva(st)
        elif esito is False:
            st["fermo"]["ripartenza_da_sola_rifiutata"] = now
            self._scrivi("fermo", st["fermo"])
            self.salva(st)
            print(f"[{self.NOME}] ripartenza da sola rifiutata dal controllo del «riparti»: serve il proprietario")

    def _dopo_il_fermo(self, motivo: str) -> str:
        if self.RIPARTENZA_DA_SOLA and str(motivo).startswith("stop sul conto"):
            return (f"riparte da solo dal giorno dopo, a conto vuoto e sopra il pavimento, e compra alla prima decisione di "
                    f"{self.STRATEGIA} dopo il giorno dello stop (il lunedì dopo); per tenerlo fermo: «chiudi tutto» "
                    f"({self.COMANDO_CHIUDI} o un testo nuovo in ops/{self.file_chiudi.name})")
        return super()._dopo_il_fermo(motivo)
