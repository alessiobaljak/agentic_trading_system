"""Gli ordini d'acquisto in attesa molto sotto il prezzo, nel paper (prova 305; 27 dicembre 2026).

La strategia (`research/programma7/TRECENTOCINQUESIMA.md`, revisione PASS tecnico `audits/reports/2026-12-27-PROVA_305.md`): sulle 100 monete di
F5 della settimana, a ogni ora un ordine limite d'acquisto a `chiusura * exp(-k * sigma)`, del 2% del conto, valido un'ora; chi viene chiuso a
forza in un crollo vende lì. Si esce a mercato H ore dopo l'acquisto. Due conti: **OA-B** (8 scarti, 4 ore) e **OA-C** (5 scarti, 24 ore).

Come gli altri conti paper (`paper_come_demo.py`) lavora con la borsa finta (`borsa_finta.ClienteFinto`): minimi, passi, garanzia, commissioni,
funding e rifiuti di Binance, 1.000 USDT, **nessuna chiave e nessun ordine fuori dalla macchina**. Una differenza voluta: **i prezzi sono quelli del
mercato vero** (`fapi.binance.com`, solo letture pubbliche), non del demo. Questa strategia vive di prezzi stampati per pochi secondi, e sul demo il
libro è sottile e può stampare prezzi che sul mercato vero non ci sono.

* **Ordini e posizioni vivono solo nella borsa finta** (C480): qui non se ne tiene una copia, quindi un'interruzione non ne lascia indietro. L'ora di
  un ordine sta nel suo identificativo (`rete-<ora>-<moneta>`), quella di un acquisto nella posizione (`dal`).
* **A ogni ora piena** (al primo giro, circa mezzo minuto dopo): si guardano le candele a 1 minuto dell'ora finita (eseguito solo se il prezzo ha
  superato il livello di almeno lo 0,1%, come nella prova), si annullano gli ordini vecchi e si mettono i nuovi. Una moneta di cui non arrivano i
  dati si riprova al giro dopo, da sola.
* **sigma**: scarto tipo dei rendimenti orari delle 720 ore prima (almeno 500). Le chiusure si caricano all'avvio, poi se ne aggiunge una all'ora.
* **Universo**: le 100 monete della settimana calcolate dal paper di F5 o di G1 (nessuno scaricamento in più); finché non ci sono si aspetta.
* **Nessuno stop sul conto**, come nella prova: nel 2021-2024 lo stop a −35% la chiudeva nel crollo che poi recuperava. La liquidazione della borsa
  finta c'è. Il minimo del conto si misura a ogni giro.
* Interruttore `ops/paper_rete_acceso`; file in `data/paper_come_demo/`; Firebase in `/paper_come_demo/oab` e `/paper_come_demo/oac`, con gli stessi
  rami dei demo (`stato`, `giorni`, `diario`, `errore`), più `operazioni`.
"""
from __future__ import annotations

import json
import math
import os
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Callable, Optional
from urllib.parse import urlencode

import requests

from bot.portafoglio import demo_binance as demo
from bot.portafoglio.borsa_finta import PERCORSI_PUBBLICI, UN_MINUTO, UN_ORA, ClienteFinto, MercatoDemo
from bot.portafoglio.miscela import lunedi_di

RADICE = demo.RADICE
INTERRUTTORE = RADICE / "ops" / "paper_rete_acceso"
CARTELLA = RADICE / "data" / "paper_come_demo"
HOST = "https://fapi.binance.com"
# nome: (testo, scarti, ore di tenuta)
RETI = {"oab": ("Ordini sotto il prezzo, 4 ore", 8.0, 4), "oac": ("Ordini sotto il prezzo, 24 ore", 5.0, 24)}
CAPITALE, QUOTA, LEVA = 1_000.0, 0.02, 5
PASSA = 0.999                              # la candela deve scendere sotto il livello di almeno lo 0,1%
ORE_SIGMA, MINIMO_ORE = 720, 500
PER_GIRO = 25                              # quante monete si caricano a ogni giro all'avvio
OPERAZIONI_TENUTE = 100
TETTO_MOLTE_S = 30.0                       # C482: quanto può durare al massimo una lettura di molte monete; il resto al giro dopo
MINUTI_PER_RIPROVARE = 50                  # C483, C490: senza le candele di una moneta il suo ordine vecchio aspetta quasi tutta l'ora (è lì che i crolli sono lenti)
OGNI_VALUTAZIONE_S = 3600


class _ClienteVeroPubblico(demo.ClienteDemo):
    """Le letture pubbliche del mercato vero: senza chiave, senza firma, solo i percorsi di `borsa_finta.PERCORSI_PUBBLICI`."""

    NOME = "mercato_vero"

    @staticmethod
    def _url(percorso: str) -> str:
        if percorso not in PERCORSI_PUBBLICI:
            raise ValueError(f"solo letture pubbliche: {percorso}")
        return HOST + percorso


class MercatoVero(MercatoDemo):
    """Come `MercatoDemo`, sul mercato vero; in più le candele di molte monete insieme."""

    NOME = "mercato vero"
    MAKER, TAKER = 0.0002, 0.0005              # le commissioni del conto vero di Binance (il demo a mercato ne prende 0,0004)

    def __init__(self, http: Optional[Callable] = None, orologio: Callable[[], float] = time.time) -> None:
        super().__init__(**({"http": http} if http else {}), orologio=orologio)
        self._cliente = _ClienteVeroPubblico("", "", http=self._cliente.http)

    def molte(self, lavori: list, filo: int = 8) -> dict:
        """{chiave: risposta} di molte letture insieme (otto alla volta): solo quelle arrivate; una moneta che non c'è (400) vale []. Un solo
        tentativo per lettura (C481). Al primo 429 o 418, dopo tre guasti o oltre ``TETTO_MOLTE_S`` le letture non ancora partite non partono."""
        if self._guasto is not None and self.orologio() < self._guasto[0]:
            raise requests.ConnectionError(f"{self.NOME} non leggibile, si riprova dopo la pausa: {self._guasto[1]}")
        basta, inizio, guasti, limite = threading.Event(), time.monotonic(), [], []

        def uno(x):
            if basta.is_set() or time.monotonic() - inizio > TETTO_MOLTE_S:
                return x[0], None
            try:
                r = self._cliente.http("GET", self._cliente._url(x[1]) + "?" + urlencode(x[2]), timeout=8)
                if r.status_code == 200:
                    return x[0], r.json()
                if r.status_code == 400:
                    return x[0], []
                if r.status_code in (418, 429):
                    limite.append((r.status_code, demo._retry_after(r) or (600.0 if r.status_code == 418 else 120.0)))
                    basta.set()
                else:
                    guasti.append(f"HTTP {r.status_code}")
            except Exception as exc:  # noqa: BLE001
                guasti.append(type(exc).__name__)
            if len(guasti) >= 3:
                basta.set()
            return x[0], None
        with ThreadPoolExecutor(filo) as ex:
            out = {k: r for k, r in ex.map(uno, lavori) if r is not None}
        if limite:
            self._si_ferma(self.orologio(), f"HTTP {limite[0][0]}", max(x[1] for x in limite))
        elif len(guasti) >= 3:
            self._si_ferma(self.orologio(), guasti[0])
        return out


class BorsaRete(ClienteFinto):
    """La borsa finta per molti ordini rinnovati ogni ora: le candele arrivano tutte insieme (`MercatoVero.molte`), non una richiesta per ordine."""

    ORDINI_TENUTI_S = 2 * 3600

    def _guarda_le_candele(self, c: dict, o: dict, ora: int) -> None:
        return                                       # le guarda `guarda_candele`, con quelle già lette

    def in_attesa(self) -> list:
        """[(identificativo, moneta, ora dell'ordine)] degli ordini nel libro, dal conto della borsa (nessuna lettura dei prezzi)."""
        return [(o["id"], o["s"], int(o["cid"].split("-")[1])) for o in self._carica()["ordini"].values() if o["stato"] == "NEW"]

    def posizioni(self) -> dict:
        """{moneta: (quantità, prezzo, quando comprata in ms)}."""
        return {s: (v["q"], v["p"], int(v["dal"])) for s, v in self._carica()["posizioni"].items()}

    def liquidato(self) -> Optional[int]:
        return self._carica().get("liquidato")

    def guarda_candele(self, i: int, candele: list, passa: float) -> None:
        """L'ordine ``i`` si esegue al suo prezzo se una candela a 1 minuto intera dopo il suo arrivo scende sotto ``passa`` volte il livello."""
        c = self._carica()
        o = c["ordini"].get(str(i))
        if o is None or o["stato"] != "NEW":
            return
        for t, _, basso in candele:
            if t >= o["messo"] and basso <= o["limite"] * passa:
                self._fatto(c, o, t + UN_MINUTO)
                self._salva()
                return


class StoriaOre:
    """Le chiusure orarie delle monete dell'universo (per sigma e per il livello), una lista sola per i due conti."""

    def __init__(self, mercato: MercatoVero) -> None:
        self.mercato = mercato
        self.chiusure: dict = {}                    # moneta -> {ora dall'epoca: chiusura}

    def carica(self, monete: list, ora: int, massimo: int = PER_GIRO) -> None:
        """Le chiusure fino all'ora ``ora`` - 1 per le monete a cui mancano (al massimo ``massimo`` storie intere a giro); quello che non arriva
        si riprova al giro dopo."""
        leggere, pesanti = [], []
        for s in monete:
            c = self.chiusure.get(s, {})
            if (ora - 1) in c:
                continue
            una = (ora - 2) in c
            (leggere if una else pesanti).append((s, "/fapi/v1/klines", {"symbol": s, "interval": "1h", "endTime": ora * UN_ORA - 1, "limit": 2 if una else ORE_SIGMA + 1}))
        lavori = leggere + pesanti[:massimo]
        if not lavori:
            return
        for s, r in self.mercato.molte(lavori).items():
            c = self.chiusure.setdefault(s, {})
            for k in r:
                if int(k[6]) < ora * UN_ORA:         # solo candele finite
                    c[int(k[0]) // UN_ORA] = float(k[4])
            for h in [h for h in c if h < ora - ORE_SIGMA - 1]:
                del c[h]
            if (ora - 1) not in c:                   # la risposta c'è ma non la candela (contratto fermo): non si ordina e non si richiede ogni giro
                c[ora - 1] = float("nan")

    def pronta(self, s: str, ora: int) -> bool:
        return (ora - 1) in self.chiusure.get(s, {})

    def livello(self, s: str, ora: int, k: float) -> Optional[float]:
        """`chiusura(ora - 1) * exp(-k * sigma)`; sigma sui rendimenti delle ``ORE_SIGMA`` ore fino a ``ora`` - 1. None se i dati non bastano."""
        c = self.chiusure.get(s, {})
        p = c.get(ora - 1)
        if p is None or not math.isfinite(p):
            return None
        r = []
        for h in range(ora - ORE_SIGMA, ora):
            a, b = c.get(h - 1), c.get(h)
            if a and b and math.isfinite(a) and math.isfinite(b):
                r.append(math.log(b / a))
        if len(r) < MINIMO_ORE:
            return None
        m = sum(r) / len(r)
        return p * math.exp(-k * math.sqrt(sum((x - m) ** 2 for x in r) / (len(r) - 1)))


class PaperRete:
    """Un conto: tiene gli ordini di un'ora e vende quando scade la tenuta. Nel suo file solo il riassunto: ordini e posizioni sono della borsa."""

    def __init__(self, nome: str, fb, mercato: MercatoVero, storia: StoriaOre, cartella: Path = CARTELLA) -> None:
        self.nome, self.fb, self.mercato, self.storia = nome, fb, mercato, storia
        self.testo, self.k, self.ore = RETI[nome]
        self.ramo = f"/paper_come_demo/{nome}"
        self.file = Path(cartella) / f"{nome}.json"
        self.borsa = BorsaRete(f"paper_come_demo/{nome}", Path(cartella) / f"{nome}_borsa.json", mercato, saldo=CAPITALE, file_gemello=self.file)
        self._fermo_fino = 0.0
        self._viste: tuple = (0, set())               # (ora, monete già sistemate in quest'ora): solo per non ripetere i rifiuti

    # ---- il riassunto nel file ----
    def carica(self) -> dict:
        if not self.file.exists():
            return {}
        return json.loads(self.file.read_text(encoding="utf-8"))      # illeggibile: errore, mai un conto nuovo

    def salva(self, st: dict) -> None:
        self.file.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.file.with_suffix(".tmp")
        tmp.write_text(json.dumps(st), encoding="utf-8")
        tmp.replace(self.file)

    def _scrivi(self, ramo: str, valore) -> None:
        if self.fb is not None:
            try:
                self.fb.set_rtdb(f"{self.ramo}/{ramo}", valore)
            except Exception as exc:  # noqa: BLE001
                print(f"[paper_come_demo/{self.nome}] {ramo} non scritto su Firebase ({type(exc).__name__})")

    # ---- il giro ----
    def tick(self, now: float, universo: list) -> None:
        if now < self._fermo_fino:
            return
        try:
            self._giro(now, universo)
        except Exception as exc:  # noqa: BLE001
            self._fermo_fino = now + 60
            testo = demo.senza_firma(exc)[:300]
            print(f"[paper_come_demo/{self.nome}] errore, si riprova fra un minuto: {testo}")
            self._scrivi("errore", {"testo": testo, "ora": now})

    def _giro(self, now: float, universo: list) -> None:
        inizio, ora = time.monotonic(), int(now // 3600)
        st = self.carica() or {"dal": now, "operazioni": [], "fatte": 0, "minimo": CAPITALE, "massimo": CAPITALE}
        prima, tenute = json.dumps(st), set(self.borsa.posizioni())
        self._ordini_vecchi(now, ora)                 # C487: prima di ogni altra richiesta, che eseguirebbe adesso ciò che le candele datano meglio
        vendute = self._vendi_scadute(st, now)
        if not self.borsa.liquidato():
            self._ordini_nuovi(st, now, ora, universo, inizio)
        valore = float(self.borsa.chiedi("GET", "/fapi/v2/account", firmata=True)["totalMarginBalance"])
        comprate = [s.replace("USDT", "") for s in self.borsa.posizioni() if s not in tenute]
        if comprate:                                  # una riga sola: in un crollo possono essere cento
            print(f"[paper_come_demo/{self.nome}] comprate {len(comprate)}: {', '.join(comprate[:12])}{'…' if len(comprate) > 12 else ''}")
        st["minimo"], st["massimo"] = min(st["minimo"], valore), max(st["massimo"], valore)
        if now - float(st.get("ultima_valutazione", 0)) >= OGNI_VALUTAZIONE_S or comprate or vendute:
            st["ultima_valutazione"] = now
            self._valuta(st, now, valore)
        st.setdefault("acceso_dal", st["dal"])        # il conto della borsa finta esiste: se sparisce è un errore, non un conto nuovo
        if json.dumps(st) != prima:
            self.salva(st)
        if vendute:
            self._scrivi("operazioni", st["operazioni"])

    def _ordini_vecchi(self, now: float, ora: int) -> None:
        """Gli ordini delle ore finite: le candele della loro ora (un ordine vale solo per quella, anche se il bot è rimasto fermo), poi via."""
        vecchi = [x for x in self.borsa.in_attesa() if x[2] < ora]
        if not vecchi:
            return
        try:
            candele = self.mercato.molte([((i, s), "/fapi/v1/klines", {"symbol": s, "interval": "1m", "startTime": h * UN_ORA, "endTime": (h + 1) * UN_ORA - 1, "limit": 60})
                                          for i, s, h in vecchi])
        except requests.RequestException:
            candele = {}
        tardi = now - ora * 3600 > 60 * MINUTI_PER_RIPROVARE
        senza = []
        for i, s, _ in vecchi:
            if (i, s) in candele:
                self.borsa.guarda_candele(i, [(int(k[0]), float(k[2]), float(k[3])) for k in candele[(i, s)]], PASSA)
            elif not tardi:
                continue                              # si riprova al giro dopo
            else:
                senza.append(s)
            self._annulla(i, s)
        if senza:
            print(f"[paper_come_demo/{self.nome}] {len(senza)} ordini tolti senza le candele della loro ora: {', '.join(senza[:8])}")

    def _annulla(self, i: int, s: str) -> None:
        try:
            self.borsa.chiedi("DELETE", "/fapi/v1/order", {"symbol": s, "orderId": i}, firmata=True)
        except RuntimeError as exc:
            if demo.codice_d_errore(exc) != -2011:    # già eseguito: va bene così
                raise

    def _vendi_scadute(self, st: dict, now: float) -> int:
        fatte = 0
        for s, (q, p, dal) in self.borsa.posizioni().items():
            if now * 1000 < dal + self.ore * UN_ORA:
                continue
            try:
                r = self.borsa.chiedi("POST", "/fapi/v1/order", {"symbol": s, "side": "SELL", "type": "MARKET", "quantity": demo.testo(q), "reduceOnly": "true"}, firmata=True)
            except RuntimeError as exc:               # C484: un rifiuto non ferma le altre; si riprova al giro dopo
                print(f"[paper_come_demo/{self.nome}] {s} non venduta, si riprova: {demo.errore_breve(exc)}")
                self._scrivi("errore", {"testo": f"{s} non venduta: {demo.errore_breve(exc)}", "ora": now})
                continue
            fuori = float(r["avgPrice"])
            st["operazioni"] = (st["operazioni"] + [{"moneta": s, "comprata": dal / 1000, "a": p, "venduta": now, "fuori": fuori, "lordo": round(fuori / p - 1, 6)}])[-OPERAZIONI_TENUTE:]
            st["fatte"] += 1
            fatte += 1
        if fatte:
            self.salva(st)                            # la vendita è già nella borsa: il riassunto si salva subito
        return fatte

    def _ordini_nuovi(self, st: dict, now: float, ora: int, universo: list, inizio: float) -> None:
        """Un ordine per ogni moneta libera di quest'ora. Chi ha già un ordine o una posizione nella borsa si salta: rifarlo dopo un'interruzione
        non raddoppia niente."""
        if self._viste[0] != ora:
            self._viste = (ora, set())
        viste = self._viste[1]
        appena = {o["moneta"] for o in st["operazioni"] if o["venduta"] >= ora * 3600}     # venduta in quest'ora: di nuovo libera dalla prossima, come nella prova
        occupate = {s for _, s, _ in self.borsa.in_attesa()} | set(self.borsa.posizioni()) | appena
        mancano = [s for s in universo if s not in viste and s not in occupate]
        if not mancano:
            return
        try:
            self.storia.carica(mancano, ora)
        except requests.RequestException:
            return                                    # mercato giù: al giro dopo
        pronte = [s for s in mancano if self.storia.pronta(s, ora)]
        if not pronte:
            return
        c = self.borsa
        valore = float(c.chiedi("GET", "/fapi/v2/account", firmata=True)["totalMarginBalance"])
        filtri = demo.filtri(c.chiedi("GET", "/fapi/v1/exchangeInfo"))
        u = st.get("ultima_ora") or {}
        if u.get("ora") != ora:
            u = {"ora": ora, "ordini": 0, "sotto_il_minimo": [], "rifiutati": [], "senza_storia": 0, "universo": len(universo), "secondi_dopo_l_ora": round(now - ora * 3600, 1), "durata_s": 0.0}
        for s in pronte:
            livello = self.storia.livello(s, ora, self.k)
            if livello is None or s not in filtri:
                u["senza_storia"] += 1
                viste.add(s)
                continue
            tick, passo, qmin, vmin = filtri[s]
            prezzo = demo.arrotonda(livello, tick, "giu")
            q = demo.arrotonda(QUOTA * valore / prezzo, passo, "giu") if prezzo > 0 else 0.0
            if q < qmin or q * prezzo < vmin:
                u["sotto_il_minimo"].append(s)
                viste.add(s)
                continue
            try:
                if c._carica()["leve"].get(s) != LEVA:
                    c.chiedi("POST", "/fapi/v1/leverage", {"symbol": s, "leverage": LEVA}, firmata=True)
                c.chiedi("POST", "/fapi/v1/order", {"symbol": s, "side": "BUY", "type": "LIMIT", "timeInForce": "GTC", "quantity": demo.testo(q), "price": demo.testo(prezzo),
                                                    "newClientOrderId": f"rete-{ora}-{s}"[:36]}, firmata=True)
                u["ordini"] += 1
            except RuntimeError as exc:
                u["rifiutati"] = (u["rifiutati"] + [{"simbolo": s, "errore": demo.errore_breve(exc)}])[-20:]
            viste.add(s)                              # solo qui: con la rete giù a metà la moneta si riprova al giro dopo
        u["durata_s"] = round(u["durata_s"] + time.monotonic() - inizio, 1)
        st["ultima_ora"] = u

    def _valuta(self, st: dict, now: float, valore: float) -> None:
        tenute, attesa, u = len(self.borsa.posizioni()), len(self.borsa.in_attesa()), st.get("ultima_ora") or {}
        stato = "acceso"
        if self.borsa.liquidato():
            stato = f"liquidato il {time.strftime('%Y-%m-%d %H:%M', time.gmtime(self.borsa.liquidato() / 1000))} UTC: il conto è fermo"
        elif u and not u["ordini"] and not tenute and len(u["sotto_il_minimo"]) > u["universo"] / 2:
            stato = "fermo: il conto è troppo piccolo per gli ordini minimi di Binance"
        oggi, g = time.strftime("%Y-%m-%d", time.gmtime(now)), int(now // 86400)
        self._scrivi("stato", {"stato": stato, "equity": round(valore, 2), "capitale_iniziale": CAPITALE, "conto_ridotto": CAPITALE, "rendimento": valore / CAPITALE - 1,
                               "long": tenute, "short": 0, "ordini_in_attesa": attesa, "operazioni_chiuse": st["fatte"], "massimo": round(st["massimo"], 2),
                               "dal_massimo": valore / st["massimo"] - 1, "minimo": round(st["minimo"], 2), "aggiornato": now, "ultima_ora": u or None})
        self._scrivi(f"giorni/{oggi}", round(valore, 2))
        self._scrivi(f"diario/{oggi}", {"equity": round(valore, 2), "long": tenute, "short": 0,
                                        "entrate": demo.entrate_del_conto(self.borsa, g * 86400_000, int(now * 1000))})


class Reti:
    """I due conti: un mercato e una storia delle chiusure per tutti e due. Un errore di uno non tocca l'altro né il giro del bot."""

    def __init__(self, fb, mercato: Optional[MercatoVero] = None, cartella: Path = CARTELLA, interruttore: Path = INTERRUTTORE) -> None:
        self.mercato, self.interruttore = mercato or MercatoVero(), Path(interruttore)
        self.storia = StoriaOre(self.mercato)
        self.file_universo = Path(cartella) / "rete_universo.json"
        self.conti = {n: PaperRete(n, fb, self.mercato, self.storia, cartella) for n in RETI}

    def acceso(self) -> bool:
        if self.interruttore == INTERRUTTORE and os.environ.get("PYTEST_CURRENT_TEST"):
            return False
        return self.interruttore.exists()

    def universo(self, now: float, *fonti) -> list:
        """Le 100 monete della settimana: dalla memoria del paper di F5 o di G1 (`_ultimo_universo`, `_ultimo_risultato`) se sono di questa settimana,
        altrimenti dal file (l'ultima vista: un riavvio non le perde)."""
        lunedi = lunedi_di(int(now // 86400))
        for f in fonti:
            r, u = getattr(f, "_ultimo_risultato", None), getattr(f, "_ultimo_universo", None)
            if r is not None and u and lunedi_di(int(r[0])) == lunedi:
                dati = {"lunedi": lunedi, "monete": sorted(u)}
                if not self.file_universo.exists() or json.loads(self.file_universo.read_text(encoding="utf-8")) != dati:
                    self.file_universo.parent.mkdir(parents=True, exist_ok=True)
                    self.file_universo.write_text(json.dumps(dati), encoding="utf-8")
                return dati["monete"]
        try:
            return list(json.loads(self.file_universo.read_text(encoding="utf-8"))["monete"])
        except Exception:  # noqa: BLE001
            return []

    def tick(self, now: float, *fonti) -> None:
        if not self.acceso():
            return
        try:
            uni = self.universo(now, *fonti)
        except Exception as exc:  # noqa: BLE001
            print(f"[paper_rete] universo non letto: {type(exc).__name__}")
            return
        for n, c in self.conti.items():
            c.tick(now, uni)


def crea_reti(fb, mercato: Optional[MercatoVero] = None) -> Optional[Reti]:
    try:
        return Reti(fb, mercato)
    except Exception as exc:  # noqa: BLE001  (il paper non ferma mai il bot)
        print(f"[paper_rete] conti non creati: {type(exc).__name__}: {str(exc)[:200]}")
        return None
