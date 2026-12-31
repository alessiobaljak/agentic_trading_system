"""Vendere per tre giorni le monete appena entrate nella lista di tendenza, coperte da altre dieci, nel paper (prova 339; 31 dicembre 2026).

La strategia (`research/programma7/TRECENTOTRENTANOVESIMA.md`, revisione PASS `audits/reports/2026-12-31-PROVA_339.md`, sì del proprietario del 31 dicembre): chi compra una moneta perché la vede fra le più
cercate di CoinGecko arriva tardi. Quando una moneta entra nella lista (assente nei sette giorni prima) si vende per 60 USDT e si comprano dieci altre monete da 6 USDT l'una; si chiude dopo 72 ore, o prima se
la venduta sale del 25% (il gruppo comprato esce alla fine di quell'ora). Al massimo 12 casi insieme.

* **Gli eventi sono quelli della ricerca**: la lista la legge la sessione ogni 4 ore (`research/notizie/archivio/tendenze.csv`, arriva sulla macchina con il repository) e qui la si legge con lo stesso codice
  (`tendenza_coingecko_lettura`: prima entrata, abbinamento al perpetuo, elenco dei nomi). L'ora vera è quando la riga arriva qui; si entra alla prima ora intera dopo, più un'ora, come nella prova.
* **Le dieci monete** sono tirate a sorte in modo ripetibile: l'ordine è l'impronta di «ora scritta, sigla, moneta»; si prendono le prime dieci del paniere della prova (almeno 5 milioni di USDT nelle 24 ore prima,
  mai in lista nei sette giorni, niente stabili, avvolte e oro) che si possono comprare con 6 USDT.
* **Il conto** è una borsa finta (`borsa_finta.ClienteFinto`) da 1.000 USDT con i prezzi pubblici del mercato vero: minimi, passi, commissioni, funding e rifiuti di Binance; nessuna chiave e nessun ordine fuori
  dalla macchina. Una posizione sola per moneta, come su Binance: se due casi hanno la stessa moneta si sommano, e qui ogni caso ricorda le sue quantità (`gambe`).
* **Interruzioni**: ogni ordine ha un identificativo suo; prima di mandarlo si chiede alla borsa se c'è già, quindi un riavvio a metà non compra due volte.
* **Lo stop** si guarda a ogni giro (circa mezzo minuto) sul prezzo mark e si esce a mercato. Una moneta che Binance toglie dal listino si chiude subito: il prezzo mark continua a muoversi ma nessuno scambia più.
* **Il giudizio** è della sessione, con le regole scritte prima (30, 100 e 300 casi): qui non si decide se fermarla. Contano le entrate dal 1° gennaio 2027.
* Interruttore `ops/paper_tendenza_acceso`; file in `data/paper_mercato/`; Firebase in `/paper_mercato/tendenza` con i rami dei demo (`stato`, `giorni`, `diario`, `errore`) più `casi/<id>`.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Callable, Optional

import requests

from bot.portafoglio import demo_binance as demo
from bot.portafoglio.borsa_finta import UN_ORA
from bot.portafoglio.paper_rete import BorsaRete, MercatoVero
from research.notizie import tendenza_coingecko_lettura as lettura
from research.programma6.tipi_contratto import e_moneta_ricerca

RADICE = demo.RADICE
INTERRUTTORE = RADICE / "ops" / "paper_tendenza_acceso"
CARTELLA = RADICE / "data" / "paper_mercato"
RAMO = "/paper_mercato/tendenza"
DAL = datetime(2027, 1, 1, tzinfo=timezone.utc).timestamp()       # le entrate che contano (giudizio in avanti)
CAPITALE, LEVA = 1_000.0, 5
VENDITA, COMPRA, MONETE, CASI_INSIEME = 60.0, 6.0, 10, 12
STOP, ORE = 0.25, 72
VOLUME_MINIMO = 5_000_000.0
RISERVE = 5                                # monete in più nell'elenco, se una delle dieci non si compra
POSTI_IN_LISTA = 15                        # se CoinGecko cambia la lista la regola non è più quella: in quel giro non si entra
VISTA_TARDI_S, INGRESSO_TARDI_S = 3 * 3600, 30 * 60
LETTURE_INSIEME, LETTURE_A_GIRO = 40, 3
LETTURE_AL_MASSIMO_S = 40.0                # oltre, la scelta del paniere continua al giro dopo: gli altri conti non aspettano (C516)
CASI_TENUTI, SALTATI_TENUTI = 400, 200
OGNI_VALUTAZIONE_S = 3600
FUORI_PANIERE = (lettura.ESCLUSE_SIGLE - {"BTC", "ETH"}) | {"PAXG", "XAUT"}


def sigla_di(simbolo: str, elenco: Optional[dict]) -> str:
    """La sigla di una moneta: dall'elenco dei nomi, altrimenti dal nome del contratto senza 1000 (come `trecentotrentanovesima.sigla_di`)."""
    if elenco and simbolo in elenco:
        return elenco[simbolo]["sigla"].upper()
    return re.sub(r"^(1000000|1000|1M)(?=[A-Z])", "", simbolo[:-4])


def ingresso_dopo(vista: float) -> float:
    """La prima ora intera dopo ``vista``, più un'ora."""
    return (int(vista // 3600) + 2) * 3600.0


def a_sorte(monete, seme: str) -> list:
    """Le monete in un ordine a caso ma ripetibile: una moneta in più o in meno nel paniere non cambia l'ordine delle altre."""
    return sorted(monete, key=lambda s: hashlib.sha256(f"{seme}|{s}".encode()).hexdigest())


def quantita(valore: float, prezzo: float, filtro: tuple) -> float:
    """La quantità per ``valore`` USDT, arrotondata in basso; se così è sotto il minimo di Binance, la più piccola ammessa. 0 se costa più di ``valore``."""
    _, passo, qmin, vmin = filtro
    if prezzo <= 0:
        return 0.0
    q = demo.arrotonda(valore / prezzo, passo, "giu")
    if q < qmin or q * prezzo < vmin:
        q = demo.arrotonda(max(qmin, vmin / prezzo), passo, "su")
    return q if 0 < q * prezzo <= valore * (1 + 1e-9) else 0.0


class BorsaTendenza(BorsaRete):
    """Gli ordini chiusi si ricordano tre giorni: dopo un fermo lungo si ritrova ancora quello già eseguito (C519)."""

    ORDINI_TENUTI_S = 3 * 86400


class PaperTendenza:
    """Un conto. Nel file: i casi con le loro quantità; i soldi e le posizioni sono della borsa finta."""

    NOME = "paper_mercato/tendenza"

    def __init__(self, fb, mercato: Optional[MercatoVero] = None, cartella: Path = CARTELLA, interruttore: Path = INTERRUTTORE, file_lista: Path = lettura.FILE_TENDENZE,
                 elenco: Callable[[str], Optional[dict]] = lettura.carica_elenco) -> None:
        self.fb, self.mercato, self.interruttore, self.file_lista, self.elenco = fb, mercato or MercatoVero(), Path(interruttore), Path(file_lista), elenco
        self.file = Path(cartella) / "tendenza.json"
        self.borsa = BorsaTendenza(self.NOME, Path(cartella) / "tendenza_borsa.json", self.mercato, saldo=CAPITALE, file_gemello=self.file)
        self._fermo_fino = 0.0
        self._lista_letta: Optional[tuple] = None      # (data e grandezza del file) dell'ultima lettura
        self._volumi: dict = {}                        # {ora di fine: {moneta: volume}}: i casi della stessa ora leggono una volta sola (C516)
        self._letture_fino = 0.0                       # fino a quando (orologio del processo) si possono leggere volumi in questo giro

    # ---- il file e Firebase ----
    def carica(self) -> dict:
        if not self.file.exists():
            return {}
        return json.loads(self.file.read_text(encoding="utf-8"))      # illeggibile: errore, mai un conto nuovo

    def salva(self, st: dict) -> None:
        self.file.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.file.with_suffix(".tmp")
        tmp.write_text(json.dumps(st), encoding="utf-8")
        tmp.replace(self.file)

    def _scrivi(self, ramo: str, valore) -> bool:
        """Vero se è scritto. ``set_rtdb`` torna False, senza errori, quando Firebase rifiuta o non risponde (None: la memoria dei test)."""
        if self.fb is None:
            return True
        try:
            if self.fb.set_rtdb(f"{RAMO}/{ramo}", valore) is not False:
                return True
            print(f"[{self.NOME}] {ramo} non scritto su Firebase")
        except Exception as exc:  # noqa: BLE001
            print(f"[{self.NOME}] {ramo} non scritto su Firebase ({type(exc).__name__})")
        return False

    def _scrivi_i_casi(self, st: dict) -> None:
        """I casi da scrivere restano nel file finché Firebase non li ha presi: i loro prezzi servono a rifare i conti con la ricerca (C517)."""
        for nome in list(st.get("da_scrivere", {})):
            if not self._scrivi(f"casi/{nome}", st["da_scrivere"][nome]):
                return                                 # Firebase giù: al giro dopo
            del st["da_scrivere"][nome]

    def acceso(self) -> bool:
        if self.interruttore == INTERRUTTORE and os.environ.get("PYTEST_CURRENT_TEST"):
            return False
        return self.interruttore.exists()

    # ---- il giro ----
    def tick(self, now: float) -> None:
        if now < self._fermo_fino or not self.acceso():
            return
        try:
            self._giro(now)
        except Exception as exc:  # noqa: BLE001
            self._fermo_fino = now + 60
            testo = demo.senza_firma(exc)[:300]
            print(f"[{self.NOME}] errore, si riprova fra un minuto: {testo}")
            self._scrivi("errore", {"testo": testo, "ora": now})

    def _giro(self, now: float) -> None:
        st = self.carica()
        if not st:
            st = {"dal": now, "acceso_dal": now, "ultimo_giro": None, "casi": {}, "chiusi": [], "conti": {}, "minimo": CAPITALE, "massimo": CAPITALE}
            self.borsa.liquidato()                    # il file della borsa nasce prima del nostro: se poi sparisce è un errore
            self.salva(st)
        prima = json.dumps(st)
        chiusi, self._letture_fino = 0, time.monotonic() + LETTURE_AL_MASSIMO_S
        if not self.borsa.liquidato():
            chiusi = self._chiudi_quelli_da_chiudere(st, now)       # prima le uscite: niente le deve far aspettare
            self._nuovi_eventi(st, now)
            for c in [c for c in st["casi"].values() if c["stato"] == "attesa"]:
                self._entra(st, c, now)
        valore = float(self.borsa.chiedi("GET", "/fapi/v2/account", firmata=True)["totalMarginBalance"])
        st["minimo"], st["massimo"] = min(st["minimo"], valore), max(st["massimo"], valore)
        self._scrivi_i_casi(st)
        cambiato = json.dumps(st) != prima
        if cambiato or now - float(st.get("ultima_valutazione", 0)) >= OGNI_VALUTAZIONE_S:
            st["ultima_valutazione"] = now
            self._valuta(st, now, valore)
            self.salva(st)
        if chiusi:
            print(f"[{self.NOME}] {chiusi} casi chiusi, conto {valore:,.2f} USDT")

    # ---- gli eventi dalla lista ----
    def _nuovi_eventi(self, st: dict, now: float) -> None:
        try:
            f = self.file_lista.stat()
        except FileNotFoundError:
            return                                    # il repository si sta aggiornando: al giro dopo
        firma = (f.st_mtime_ns, f.st_size)
        if firma == self._lista_letta or now - f.st_mtime < 10:          # appena scritto: si aspetta che sia intero
            return
        giri = lettura.leggi_giri(self.file_lista)
        if not giri:
            return
        ora = lambda g: g.timestamp()  # noqa: E731
        if st["ultimo_giro"] is None:                 # la prima volta: si parte dai giri che verranno, non da quelli già passati
            st["ultimo_giro"] = ora(giri[-1]["ora"])
        nuovi = [g for g in giri if ora(g["ora"]) > st["ultimo_giro"]]
        interi = {ora(g["ora"]) for g in nuovi if len(g["righe"]) == POSTI_IN_LISTA}
        if len(interi) < len(nuovi):
            st["lista_diversa"] = max(ora(g["ora"]) for g in nuovi if ora(g["ora"]) not in interi)
            print(f"[{self.NOME}] la lista non ha {POSTI_IN_LISTA} posti: in quel giro non si entra")
        tempi = [ora(g["ora"]) for g in giri]          # C520: dopo un buco più lungo della finestra «assente nei sette giorni prima» non si può dire
        dopo_un_buco = {b for a, b in zip(tempi, tempi[1:]) if b - a > lettura.FINESTRA_GIORNI * 86400}
        interi -= dopo_un_buco
        entrate = [e for e in lettura.prime_entrate(giri) if ora(e["ora_scritta"]) in interi] if interi and now >= DAL else []
        elenco = self.elenco(time.strftime("%Y-%m", time.gmtime(now))) if entrate else None
        for e in entrate:
            scritta = ora(e["ora_scritta"])
            simbolo, _ = lettura.abbina(e, elenco)
            if simbolo is None:
                self._conta(st, "senza perpetuo")
            elif now - scritta > VISTA_TARDI_S:
                self._conta(st, "viste tardi")
            else:
                da = e["ora_scritta"] - timedelta(days=lettura.FINESTRA_GIORNI)
                nome = f"{time.strftime('%Y%m%d-%H%M', time.gmtime(scritta))}-{e['posizione']:02d}"
                st["casi"][nome] = {"id": nome, "s": simbolo, "sigla": e["sigla"], "posto": e["posizione"], "rango": e["rango"], "scritta": scritta, "vista": now, "ingresso": ingresso_dopo(now),
                                    "stato": "attesa", "in_lista": sorted({r["sigla"] for g in giri if da <= g["ora"] <= e["ora_scritta"] for r in g["righe"]}), "gambe": []}
                print(f"[{self.NOME}] {simbolo} entrata in lista al posto {e['posizione']}: si vende alle {time.strftime('%H:%M', time.gmtime(ingresso_dopo(now)))} UTC")
        if nuovi:
            st["ultimo_giro"] = ora(nuovi[-1]["ora"])
        self.salva(st)                                 # C513: prima di segnare la lista come letta, o un errore più avanti in questo giro perderebbe le entrate
        self._lista_letta = firma

    @staticmethod
    def _conta(st: dict, perche: str) -> None:
        perche = re.sub(r"[.$#\[\]/]", " ", perche).strip()          # C512: nei nomi di Firebase questi segni non sono ammessi, e tutto lo stato verrebbe rifiutato
        st["conti"][perche] = st["conti"].get(perche, 0) + 1

    def _lascia(self, st: dict, c: dict, perche: str) -> None:
        """Un caso che non si fa: si conta con il motivo e si toglie."""
        self._conta(st, perche)
        saltato = {k: c[k] for k in ("id", "s", "sigla", "posto", "rango", "scritta", "vista", "ingresso")} | {"stato": "saltato", "perche": perche}
        st["saltati"] = [*st.get("saltati", []), {k: saltato[k] for k in ("id", "s", "perche")}][-SALTATI_TENUTI:]
        st.setdefault("da_scrivere", {})[c["id"]] = saltato
        del st["casi"][c["id"]]
        print(f"[{self.NOME}] {c['s']} non si vende: {perche}")
        self.salva(st)

    # ---- la scelta del paniere (nell'ora prima dell'ingresso) ----
    def _scegli(self, c: dict) -> Optional[list]:
        """Le prime dieci monete a sorte (più le riserve) con il volume che serve; [] se la venduta ne ha poco; None se mancano ancora dei dati."""
        info, elenco = self.mercato.regole(), self.elenco(time.strftime("%Y-%m", time.gmtime(c["vista"])))
        filtri = demo.filtri(info)
        mark = {x["symbol"]: float(x["markPrice"]) for x in self.mercato.mark() if float(x.get("markPrice") or 0) > 0}
        lista = set(c["in_lista"])
        paniere = [x["symbol"] for x in info.get("symbols", [])
                   if x.get("quoteAsset", "USDT") == "USDT" and x.get("status") == "TRADING" and "_" not in x["symbol"] and e_moneta_ricerca(x) and x["symbol"] != c["s"]
                   and not {sigla_di(x["symbol"], elenco), sigla_di(x["symbol"], None)} & lista and sigla_di(x["symbol"], elenco) not in FUORI_PANIERE
                   and x["symbol"] in filtri and quantita(COMPRA, mark.get(x["symbol"], 0.0), filtri[x["symbol"]]) > 0]
        ordine = a_sorte(paniere, f"{time.strftime('%Y-%m-%d %H:%M', time.gmtime(c['scritta']))}|{c['sigla']}")
        fine = int(c["vista"] // 3600)
        volumi = self._volumi.setdefault(fine, {})
        for h in [h for h in self._volumi if h < fine - 3]:
            del self._volumi[h]
        for _ in range(LETTURE_A_GIRO + 1):
            scelte, mancano = [], [] if c["s"] in volumi else [c["s"]]
            for s in ordine:
                if s not in volumi:
                    mancano.append(s)
                elif volumi[s] >= VOLUME_MINIMO:
                    scelte.append(s)
                if len(mancano) >= LETTURE_INSIEME or (not mancano and len(scelte) >= MONETE + RISERVE):
                    break
            if volumi.get(c["s"], VOLUME_MINIMO) < VOLUME_MINIMO:
                return []
            if not mancano:
                return scelte
            if _ == LETTURE_A_GIRO or time.monotonic() > self._letture_fino:
                return None                            # il resto al giro dopo
            arrivate = self.mercato.molte([(s, "/fapi/v1/klines", {"symbol": s, "interval": "1h", "startTime": (fine - 24) * UN_ORA, "endTime": fine * UN_ORA - 1, "limit": 24}) for s in mancano])
            for s, k in arrivate.items():             # senza tutte e 24 le candele il volume non si sa: la moneta resta fuori, come nella prova
                volumi[s] = sum(float(x[7]) for x in k) if len(k) == 24 else 0.0
            if not arrivate:
                return None
        return None

    # ---- ordini ----
    def _gia_fatto(self, cid: str, s: str) -> Optional[dict]:
        """L'ordine con questo identificativo, se la borsa ce l'ha."""
        try:
            return self.borsa.chiedi("GET", "/fapi/v1/order", {"symbol": s, "origClientOrderId": cid}, firmata=True)
        except RuntimeError as exc:
            if demo.codice_d_errore(exc) != -2013:
                raise
            return None

    def _ordine(self, cid: str, s: str, dq: float, riduce: bool = False) -> tuple:
        """Un ordine a mercato, una volta sola: (prezzo medio, quantità con segno). Se la borsa ha già quell'identificativo si prende quello."""
        r = self._gia_fatto(cid, s)
        if r is None:
            if not riduce and self.borsa._carica()["leve"].get(s) != LEVA:
                self.borsa.chiedi("POST", "/fapi/v1/leverage", {"symbol": s, "leverage": LEVA}, firmata=True)
            p = {"symbol": s, "side": "BUY" if dq > 0 else "SELL", "type": "MARKET", "quantity": demo.testo(abs(dq)), "newClientOrderId": cid}
            r = self.borsa.chiedi("POST", "/fapi/v1/order", {**p, "reduceOnly": "true"} if riduce else p, firmata=True)
        return float(r["avgPrice"]), float(r["executedQty"]) * (1 if r["side"] == "BUY" else -1)

    @staticmethod
    def _cid(c: dict, k: int, verso: str) -> str:
        return f"tn-{int(c['scritta'] // 60)}-{c['posto']:02d}-{k}-{verso}"

    def _entra(self, st: dict, c: dict, now: float) -> None:
        if c.get("candidati") is None and now < c["ingresso"] + INGRESSO_TARDI_S:
            try:
                scelte = self._scegli(c)
            except requests.RequestException:
                scelte = None                          # mercato giù: al giro dopo
            if scelte is None:
                return
            if len(scelte) < MONETE:
                self._lascia(st, c, "poco volume" if not scelte else "paniere piccolo")
                return
            c["candidati"] = scelte
            self.salva(st)
        if now < c["ingresso"]:
            return
        if not c["gambe"] and now >= c["ingresso"] + INGRESSO_TARDI_S and (r := self._gia_fatto(self._cid(c, 0, "e"), c["s"])) is not None:      # C519: venduta un attimo prima di un fermo lungo
            c["gambe"].append({"k": 0, "s": c["s"], "q": -float(r["executedQty"]), "dentro": float(r["avgPrice"]), "entrata": now})
        if not c["gambe"]:
            if c.get("candidati") is None:
                self._lascia(st, c, "senza dati")
                return
            if now >= c["ingresso"] + INGRESSO_TARDI_S:
                self._lascia(st, c, "ingresso tardi")
                return
            if sum(1 for x in st["casi"].values() if x["gambe"]) >= CASI_INSIEME:
                self._lascia(st, c, "già 12 casi aperti")
                return
        elif now >= c["ingresso"] + INGRESSO_TARDI_S:  # la venduta c'è, il paniere no, da mezz'ora: non è il caso della prova
            c["stato"], c["incompleto"] = "aperto", True
            self._conta(st, "paniere incompleto")
            c["paniere_da"] = c["venduta_da"] = now
            self.salva(st)
            return
        filtri = demo.filtri(self.mercato.regole())
        mark = {x["symbol"]: float(x["markPrice"]) for x in self.mercato.mark() if float(x.get("markPrice") or 0) > 0}
        fatte = {g["k"] for g in c["gambe"]}
        for k, s in enumerate([c["s"], *c["candidati"]]):
            if k in fatte or k in c.get("rifiutate", []):
                continue
            if k and sum(1 for g in c["gambe"] if g["k"]) >= MONETE:
                break
            q = quantita(COMPRA if k else VENDITA, mark.get(s, 0.0), filtri[s]) if s in filtri else 0.0
            try:
                if q <= 0:
                    raise RuntimeError("sotto i minimi di Binance o senza prezzo")
                prezzo, fatta = self._ordine(self._cid(c, k, "e"), s, q if k else -q)
            except requests.RequestException:
                raise                                  # rete giù a metà: si riprende da qui
            except RuntimeError as exc:
                if not k:
                    print(f"[{self.NOME}] {s}: {demo.errore_breve(exc)}")
                    self._lascia(st, c, f"ordine rifiutato {demo.codice_d_errore(exc) or 'sotto i minimi'}")
                    return
                c["rifiutate"] = [*c.get("rifiutate", []), k]
                continue
            c["gambe"].append({"k": k, "s": s, "q": fatta, "dentro": prezzo, "entrata": now})
            self.salva(st)
        if sum(1 for g in c["gambe"] if g["k"]) < MONETE:
            return                                     # finite le riserve: si decide a mezz'ora dall'ingresso
        c["stato"] = "aperto"
        for x in ("in_lista", "candidati", "rifiutate"):
            c.pop(x, None)
        self.salva(st)
        print(f"[{self.NOME}] venduta {c['s']} a {c['gambe'][0]['dentro']:g}, comprate {', '.join(g['s'].replace('USDT', '') for g in c['gambe'][1:])}")
        st.setdefault("da_scrivere", {})[c["id"]] = self._mostra(c)
        self.salva(st)

    # ---- uscite ----
    def _chiudi_quelli_da_chiudere(self, st: dict, now: float) -> int:
        aperti = [c for c in st["casi"].values() if c["stato"] == "aperto"]
        if not aperti:
            return 0
        fermi = demo.stati_non_scambiabili(self.mercato.regole())
        mark = {x["symbol"]: float(x["markPrice"]) for x in self.mercato.mark() if float(x.get("markPrice") or 0) > 0}
        chiusi = 0
        for c in aperti:
            venduta = c["gambe"][0]
            if "venduta_da" not in c:
                if now >= c["ingresso"] + ORE * 3600:
                    c["venduta_da"] = c["paniere_da"] = now
                elif venduta["s"] in fermi:
                    c["venduta_da"] = c["paniere_da"] = now
                    c["tolta"] = True
                elif mark.get(venduta["s"], 0.0) >= venduta["dentro"] * (1 + STOP):
                    c["venduta_da"], c["paniere_da"], c["stop"] = now, (int(now // 3600) + 1) * 3600.0, True
                    self.salva(st)                    # C518: lo stop visto resta, anche se l'ordine non parte in questo giro
                    print(f"[{self.NOME}] stop su {venduta['s']}")
            for g in c["gambe"]:
                da = c.get("venduta_da" if g["k"] == 0 else "paniere_da")
                if "fuori" not in g and ((da is not None and now >= da) or g["s"] in fermi) and now >= g.get("riprova", 0):
                    self._chiudi(st, c, g, now, mark)
            if all("fuori" in g for g in c["gambe"]):
                self._archivia(st, c, now)
                chiusi += 1
        return chiusi

    def _chiudi(self, st: dict, c: dict, g: dict, now: float, mark: dict) -> None:
        """Chiude una gamba. La posizione della moneta è la somma dei casi: «sola riduzione» quando basta, altrimenti un ordine normale."""
        s, dq = g["s"], -g["q"]
        tenuta = self.borsa.posizioni().get(s, (0.0,))[0]
        attesa = sum(x["q"] for y in st["casi"].values() for x in y["gambe"] if x["s"] == s and "fuori" not in x)
        cid = self._cid(c, g["k"], "u")
        try:
            gia = any(o["cid"] == cid for o in self.borsa._carica()["ordini"].values())
            if not gia and abs(tenuta - attesa) > 1e-6 * max(1.0, abs(attesa)):      # l'ha chiusa la borsa (moneta sparita dal listino): vale l'ultimo prezzo
                prezzo = self.borsa._prezzo(self.borsa._carica(), mark, s) or g["dentro"]
                g["dalla_borsa"] = True
            else:
                prezzo, _ = self._ordine(cid, s, dq, riduce=tenuta * dq < 0 and abs(tenuta) >= abs(dq) - 1e-9)
        except requests.RequestException:
            raise
        except RuntimeError as exc:
            # C514: la stessa moneta è venduta per un altro caso, quindi questa uscita non è «sola riduzione» e Binance può rifiutarla (sotto i minimi, o non più scambiabile). Si compensa dentro il conto:
            # la gamba esce al mark di adesso senza ordine e la sua quantità passa all'altra. La posizione non cambia, il conto resta giusto
            altra = next((x for y in st["casi"].values() for x in y["gambe"] if x is not g and x["s"] == s and "fuori" not in x and x["q"] * g["q"] < 0 and abs(x["q"]) > abs(g["q"])), None)
            if demo.codice_d_errore(exc) in (-4164, -4140) and altra is not None and mark.get(s):
                altra["q"] = round(altra["q"] + g["q"], 10)
                g["fuori"], g["uscita"], g["compensata"] = mark[s], now, True
                g.pop("riprova", None)
                self.salva(st)
                return
            # un rifiuto non ferma le altre: si riprova dopo dieci minuti
            g["riprova"] = now + 600
            print(f"[{self.NOME}] {s} non chiusa, si riprova: {demo.errore_breve(exc)}")
            self._scrivi("errore", {"testo": f"{s} non chiusa: {demo.errore_breve(exc)}", "ora": now})
            return
        g.pop("riprova", None)
        g["fuori"], g["uscita"] = prezzo, now
        self.salva(st)

    @staticmethod
    def rendimento(c: dict) -> float:
        """Venduta più gruppo comprato, sui prezzi ottenuti, senza commissioni e funding (che sono nel conto)."""
        v, altre = c["gambe"][0], c["gambe"][1:]
        return 1 - v["fuori"] / v["dentro"] + (sum(g["fuori"] / g["dentro"] - 1 for g in altre) / len(altre) if altre else 0.0)

    def _archivia(self, st: dict, c: dict, now: float) -> None:
        riga = {k: c[k] for k in ("id", "s", "posto", "rango", "ingresso") if k in c} | {"uscita": now, "lordo": round(self.rendimento(c), 6), "stop": bool(c.get("stop"))}
        if c.get("incompleto"):
            riga["incompleto"] = True
        c.update(stato="chiuso", lordo=riga["lordo"], uscita=now)
        st["chiusi"] = [*st["chiusi"], riga][-CASI_TENUTI:]
        st["fatti"] = st.get("fatti", 0) + (0 if c.get("incompleto") else 1)
        del st["casi"][c["id"]]
        st.setdefault("da_scrivere", {})[c["id"]] = self._mostra(c)
        self.salva(st)

    @staticmethod
    def _mostra(c: dict) -> dict:
        """Il caso su Firebase: tutto quello che serve alla ricerca per rifarlo con le stesse monete e gli stessi prezzi."""
        return {k: v for k, v in c.items() if k not in ("in_lista", "candidati", "rifiutate", "gambe")} | {
            "gambe": [{k: g[k] for k in ("s", "q", "dentro", "entrata", "fuori", "uscita", "dalla_borsa", "compensata") if k in g} for g in c["gambe"]]}

    # ---- la dashboard ----
    def _valuta(self, st: dict, now: float, valore: float) -> None:
        posizioni = self.borsa.posizioni()
        lunghe, corte = sum(1 for v in posizioni.values() if v[0] > 0), sum(1 for v in posizioni.values() if v[0] < 0)
        aperti = [c for c in st["casi"].values() if c["gambe"]]
        vecchia = (now - st["ultimo_giro"]) / 3600 if st["ultimo_giro"] else 0.0
        stato = "acceso"
        if self.borsa.liquidato():
            stato = f"liquidato il {time.strftime('%Y-%m-%d %H:%M', time.gmtime(self.borsa.liquidato() / 1000))} UTC: il conto è fermo"
        elif now < DAL:
            stato = "acceso, le prime vendite dal 1° gennaio 2027"
        elif vecchia > 9:
            stato = f"acceso, ma la lista di tendenza è ferma da {vecchia:.0f} ore"
        oggi, g = time.strftime("%Y-%m-%d", time.gmtime(now)), int(now // 86400)
        completi = [x["lordo"] for x in st["chiusi"] if not x.get("incompleto")]
        self._scrivi("stato", {"stato": stato, "equity": round(valore, 2), "capitale_iniziale": CAPITALE, "conto_ridotto": CAPITALE, "rendimento": valore / CAPITALE - 1, "long": lunghe, "short": corte,
                               "casi_aperti": len(aperti), "casi_in_attesa": len(st["casi"]) - len(aperti), "operazioni_chiuse": st.get("fatti", 0), "media_a_caso": sum(completi) / len(completi) if completi else None,
                               "stop": sum(1 for x in st["chiusi"] if x["stop"]), "non_fatti": st["conti"] or None, "lista_letta": st["ultimo_giro"], "lista_diversa": st.get("lista_diversa"),
                               "massimo": round(st["massimo"], 2), "dal_massimo": valore / st["massimo"] - 1, "minimo": round(st["minimo"], 2), "aggiornato": now})
        self._scrivi(f"giorni/{oggi}", round(valore, 2))
        self._scrivi(f"diario/{oggi}", {"equity": round(valore, 2), "long": lunghe, "short": corte, "entrate": demo.entrate_del_conto(self.borsa, g * 86400_000, int(now * 1000))})


def crea_tendenza(fb, mercato: Optional[MercatoVero] = None) -> Optional[PaperTendenza]:
    try:
        return PaperTendenza(fb, mercato)
    except Exception as exc:  # noqa: BLE001  (il paper non ferma mai il bot)
        print(f"[{PaperTendenza.NOME}] conto non creato: {type(exc).__name__}: {str(exc)[:200]}")
        return None
