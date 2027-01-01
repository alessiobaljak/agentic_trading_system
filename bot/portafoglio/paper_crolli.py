"""Comprare le monete che crollano da sole, con un ordine lontano che segue il Bitcoin, nel paper (prova 348, versione C; 1° gennaio 2027).

La strategia (`research/programma7/TRECENTOQUARANTOTTESIMA.md`, revisione PASS `audits/reports/2027-01-01-PROVA_348.md`, 2025-2026 passato): su 50 monete un ordine d'acquisto fermo il 12% sotto il prezzo che la
moneta avrebbe se seguisse il Bitcoin; si riempie solo se la moneta cade molto più del resto. Si vende Bitcoin per lo stesso valore, e si rivende la moneta quando torna al rapporto di prima, o dopo 24 ore.

* **Il conto si fa sulle candele a 5 minuti finite** del mercato vero (`fapi.binance.com`, solo letture pubbliche, nessuna chiave, nessun ordine): gli ordini cambiano ogni cinque minuti con prezzi già noti, quindi
  guardare la candela appena finita dice esattamente se erano stati toccati. Le regole sono quelle del motore della prova (`trecentoquarantottesima.candidati` e `portafoglio`), candela per candela; la parità si
  controlla con `scripts/parita_crolli.py`. Dopo un fermo del bot si riprende dalla prima candela non vista: il conto non perde niente.
* **Gli altri ordini si tolgono 5 secondi dopo la decima posizione**: quando in una candela si riempiono più ordini dei posti liberi si leggono gli scambi singoli, e si entra nell'ordine vero dei secondi.
* **I riempimenti**: per ogni entrata si scrive quanto è stato scambiato sotto il livello in quella candela, contro il nostro ordine. È quello che il paper deve misurare.
* **Nessuno stop** sul conto, come nella prova. La liquidazione c'è: conto sotto il margine di mantenimento (2,5% del valore tenuto, come nella borsa finta) alla fine di una candela, e il conto si ferma lì.
* Conto da 1.000 USDT; file in `data/paper_mercato/crolli.json`; interruttore `ops/paper_crolli_acceso`; Firebase in `/paper_mercato/crolli` con gli stessi rami degli altri (`stato`, `giorni`, `diario`, `errore`) più `casi/<id>`.
"""
from __future__ import annotations

import calendar
import json
import math
import os
import time
from pathlib import Path
from typing import Optional

from bot.portafoglio import demo_binance as demo
from bot.portafoglio.borsa_finta import MANTENIMENTO
from bot.portafoglio.paper_rete import MercatoVero
from research.programma6.tipi_contratto import e_moneta_ricerca

RADICE = demo.RADICE
INTERRUTTORE = RADICE / "ops" / "paper_crolli_acceso"
CARTELLA = RADICE / "data" / "paper_mercato"
RAMO = "/paper_mercato/crolli"
BTC, CINQUE, GIORNO, ORA = "BTCUSDT", 300, 288, 12        # una candela in secondi; un giorno e un'ora in candele
CAPITALE, QUOTA, POSTI, MONETE, DISTANZA = 1_000.0, 0.10, 10, 50, 0.12
RITARDO_S = 5.0                            # gli altri ordini spariscono 5 secondi dopo la decima posizione (regola scritta prima)
LIMITE, MERCATO = 0.0002, 0.0005
MINIMO_MONETA = 5.0
FUORI = {f"{x}USDT" for x in ("USDC", "BUSD", "TUSD", "USDP", "FDUSD", "DAI", "EUR", "GBP", "UST", "USTC", "USDD", "USD1", "USDE", "BTCDOM", "DEFI", "BTC", "PAXG", "XAUT")}
DEFINITIVA_DOPO_S = 30                     # a 3-5 secondi dalla fine 11 candele su 51 non erano ancora definitive, a 20 nessuna (misurato il 1° gennaio 2027)
CANDELE_A_GIRO = 900                       # dopo un fermo lungo si recupera a pezzi
VOLUMI_A_GIRO = 120
PAGINE_A_GIRO, SECONDI_A_GIRO = 30, 25.0    # letture degli scambi singoli a giro (ogni pagina pesa 20 sul limite di Binance) e quanto possono durare: il resto al giro dopo, da dove si era
VOLTE_L_ORDINE = 10                        # si smette di contare quando sotto il livello è passato dieci volte il nostro ordine
SENZA_SCAMBI_S = 900                       # se gli scambi singoli non arrivano per un quarto d'ora si entra nell'ordine della ricerca, e si scrive
SENZA_DATI_S, POCHE, BUCO_S = 6 * 3600, 3, 1800        # fino a tre monete mute per sei ore di fila non fermano il conto; se tacciono in tante, o il bot non guardava da mezz'ora, le sei ore ripartono (C554)
FUNDING_ANCORA_S = 3 * 3600                # per quanto si rilegge il funding dopo l'uscita
CHIUSE_TENUTE = 400
OGNI_VALUTAZIONE_S = 900


def scarto(s: str) -> float:
    return 0.0001 if s in (BTC, "ETHUSDT", "SOLUSDT") else 0.0002


def giu(q: float, passo: float) -> float:
    return q if passo <= 0 else math.floor(q / passo + 1e-9) * passo


class PaperCrolli:
    """Un conto solo. Nel file: l'ultima candela vista, le posizioni aperte, il realizzato."""

    NOME = "paper_mercato/crolli"

    def __init__(self, fb, mercato: Optional[MercatoVero] = None, cartella: Path = CARTELLA, interruttore: Path = INTERRUTTORE, ritardo: Optional[float] = RITARDO_S) -> None:
        self.fb, self.mercato, self.interruttore, self.ritardo = fb, mercato or MercatoVero(), Path(interruttore), ritardo        # ritardo None: l'ordine della ricerca (parità)
        self.file = Path(cartella) / "crolli.json"
        self._fermo_fino = 0.0
        self._volumi: dict = {}
        self._corso: dict = {}                             # {(moneta, candela): dove si è arrivati a leggere}
        self._pagine, self._fino = PAGINE_A_GIRO, math.inf
        self._letti: dict = {}                             # {(moneta, candela): scambi già letti}

    # ---- file e Firebase ----
    def carica(self) -> dict:
        return json.loads(self.file.read_text(encoding="utf-8")) if self.file.exists() else {}          # illeggibile: errore, mai un conto nuovo

    def salva(self, st: dict) -> None:
        self.file.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.file.with_suffix(".tmp")
        tmp.write_text(json.dumps(st), encoding="utf-8")
        tmp.replace(self.file)

    def _scrivi(self, ramo: str, valore) -> bool:
        if self.fb is None:
            return True
        try:
            if self.fb.set_rtdb(f"{RAMO}/{ramo}", valore) is not False:
                return True
            print(f"[{self.NOME}] {ramo} non scritto su Firebase")
        except Exception as exc:  # noqa: BLE001
            print(f"[{self.NOME}] {ramo} non scritto su Firebase ({type(exc).__name__})")
        return False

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
        self._pagine, self._fino = PAGINE_A_GIRO, time.monotonic() + SECONDI_A_GIRO
        st = self.carica()
        if not st:
            nato = self.file.with_suffix(".nato")
            if nato.exists():
                raise RuntimeError(f"il conto è nato il {nato.read_text(encoding='utf-8').strip()} ma il suo file non c'è più: niente conto nuovo")
            prima = int(now // CINQUE)                     # la candela in corso: la prima intera è la prossima
            st = {"dal": (prima + 1) * CINQUE, "ultima": prima, "realizzato": 0.0, "base": CAPITALE, "aperte": [], "riposo": {}, "chiuse": [], "fatti": 0, "conti": {}, "universo": {}, "minimo": CAPITALE,
                  "massimo": CAPITALE, "da_scrivere": {}}
            self.salva(st)
            nato.write_text(time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime(now)), encoding="utf-8")
        fine = int((now - DEFINITIVA_DOPO_S) // CINQUE) - 1
        if not st.get("liquidato") and fine > st["ultima"]:
            self._candele(st, min(fine, st["ultima"] + CANDELE_A_GIRO), now)
            self.salva(st)
        for nome in list(st["da_scrivere"]):
            if not self._scrivi(f"casi/{nome}", st["da_scrivere"][nome]):
                break
            del st["da_scrivere"][nome]
        if now - float(st.get("ultima_valutazione", 0)) >= OGNI_VALUTAZIONE_S or st.pop("mosso", False):
            self._funding(st, now)
            st["ultima_valutazione"] = now
            self._valuta(st, now)
        self.salva(st)

    # ---- universo: le 50 monete più scambiate nei 30 giorni prima del mese ----
    def _universo(self, st: dict, mese: str, now: float) -> Optional[list]:
        if mese in st["universo"]:
            return st["universo"][mese]
        primo = calendar.timegm(time.strptime(mese + "-01", "%Y-%m-%d"))
        tutte = [x["symbol"] for x in self.mercato.regole().get("symbols", []) if x.get("quoteAsset", "USDT") == "USDT" and x.get("status") == "TRADING" and "_" not in x["symbol"]
                 and e_moneta_ricerca(x) and x["symbol"] not in FUORI]
        v = self._volumi.setdefault(mese, {})
        mancano = [s for s in tutte if s not in v][:VOLUMI_A_GIRO]
        if mancano:
            arrivate = self.mercato.molte([(s, "/fapi/v1/klines", {"symbol": s, "interval": "1d", "startTime": (primo - 30 * 86400) * 1000, "endTime": primo * 1000 - 1, "limit": 30}) for s in mancano])
            for s, k in arrivate.items():
                q = [float(x[7]) for x in k]
                v[s] = sum(q) / 30 if len(q) == 30 and min(q) > 0 else 0.0
            mute = sum(s not in v for s in tutte)
            if mute:                                       # il resto al giro dopo: le candele aspettano, ma non per sempre (C550)
                if not self._da_troppo(st, "senza_volumi", now, mute <= POCHE):
                    return None
                v.update({s: 0.0 for s in tutte if s not in v})
        st.pop("senza_volumi", None)
        st["universo"] = {mese: sorted((s for s in tutte if v[s] > 0), key=lambda s: (-v[s], s))[:MONETE]}
        self._volumi = {}
        print(f"[{self.NOME}] le {len(st['universo'][mese])} monete di {mese}: {', '.join(s[:-4] for s in st['universo'][mese][:12])}…")
        return st["universo"][mese]

    @staticmethod
    def _da_troppo(st: dict, nome: str, now: float, poche: bool) -> bool:
        """Vero se poche monete tacciono da sei ore di fila mentre Binance risponde alle altre e il bot guarda. Se tace Binance, o il bot era fermo, si aspetta: al ritorno i dati ci sono tutti."""
        da, visto = st.get(nome) or (now, now)
        st[nome] = [da if poche and 0 <= now - visto <= BUCO_S else now, now]
        return now - st[nome][0] >= SENZA_DATI_S

    # ---- le candele ----
    def _leggi(self, monete: set, da: int, a: int) -> dict:
        """{moneta: {candela: (apertura, massimo, minimo, chiusura)}} delle monete che hanno risposto."""
        r = self.mercato.molte([(s, "/fapi/v1/klines", {"symbol": s, "interval": "5m", "startTime": da * CINQUE * 1000, "endTime": (a + 1) * CINQUE * 1000 - 1, "limit": a - da + 1}) for s in sorted(monete)])
        return {s: {int(k[0]) // (CINQUE * 1000): tuple(float(x) for x in k[1:5]) for k in v} for s, v in r.items()}

    def _candele(self, st: dict, fine: int, now: float) -> None:
        mese = time.strftime("%Y-%m", time.gmtime((st["ultima"] + 1) * CINQUE))
        while time.strftime("%Y-%m", time.gmtime(fine * CINQUE)) != mese:      # mai due mesi insieme: cambia l'universo
            fine = fine // GIORNO * GIORNO - 1
        monete = self._universo(st, mese, now)
        if monete is None:
            return
        tutte = {BTC, *monete, *(p["s"] for p in st["aperte"])}
        x = self._leggi(tutte, st["ultima"] + 1 - ORA - 1, fine)
        if len(x) < len(tutte) or fine not in x[BTC]:      # il conto è a posteriori: aspettare non costa, ma non per sempre (C550)
            if not self._da_troppo(st, "senza_dati", now, BTC in x and len(tutte) - len(x) <= POCHE):
                return
            self._conta(st, "candele mancanti")
            print(f"[{self.NOME}] avanti senza {', '.join(sorted(tutte - set(x))) or 'l ultima candela di Bitcoin'}")
            x |= {s: {} for s in tutte - set(x)}
        st.pop("senza_dati", None)
        filtri = demo.filtri(self.mercato.regole())
        for k in range(st["ultima"] + 1, fine + 1):
            if not self._una(st, k, x, monete, filtri, now):
                break                                      # mancano gli scambi singoli: si riprende da qui
            st["ultima"] = k
            if st.get("liquidato"):
                break

    def _una(self, st: dict, k: int, x: dict, monete: list, filtri: dict, now: float) -> bool:
        """Una candela: prima la base della mezzanotte, poi le entrate (chi esce in questa candela occupa ancora il posto), poi le uscite."""
        b, prima = x[BTC].get(k), x[BTC].get(k - 1)
        ora = k // ORA * ORA - 1                           # l'ultima candela dell'ora intera prima: la sua chiusura è quella dell'ora
        bo = x[BTC].get(ora)
        if k % GIORNO == 0:
            st["base"] = self._conto(st, x, k)
        entrano, fermi = [], 0
        if b and prima and bo:
            occupate = {p["s"] for p in st["aperte"]}
            for s in monete:
                a, a1, ao = x[s].get(k), x[s].get(k - 1), x[s].get(ora)
                if not (a and a1 and ao):
                    continue
                r = ao[3] / bo[3]
                livello = r * prima[3] * (1 - DISTANZA)
                if a[0] >= livello > a[2]:
                    if s in occupate or k <= st["riposo"].get(s, -1):
                        fermi += 1
                    else:
                        entrano.append({"s": s, "t": k, "r": r, "L": livello, "c": a[3]})
        scelte = self._scegli(st, k, entrano, now) if entrano else []
        if scelte is None:
            return False
        if fermi:
            self._conta(st, "in riposo", fermi)
        for p in scelte:
            self._entra(st, p, b[3], filtri)
        for p in [p for p in st["aperte"] if p["t"] < k]:
            if k % ORA == 0 and (x[p["s"]].get(k) or p.get("pc")) and b:
                p["ore"][str(k)] = [(x[p["s"]].get(k) or (0, 0, 0, p["pc"]))[3], b[3]]      # il prezzo per il funding di quest'ora
            self._esce(st, p, k, x[p["s"]].get(k), b, prima, now)
        for p in st["aperte"]:
            if x[p["s"]].get(k):
                p["pc"] = x[p["s"]][k][3]
        if b:
            st["btc"] = b[3]
        if st["aperte"]:
            conto = self._conto(st, x, k + 1)
            st["minimo"], st["massimo"] = min(st["minimo"], conto), max(st["massimo"], conto)
            tenuto = sum(p["q"] * p["pc"] + p["qb"] * st["btc"] for p in st["aperte"])
            if conto <= MANTENIMENTO * tenuto:
                for p in st["aperte"]:
                    st["da_scrivere"][p["id"]] = self._mostra(p | {"u": k, "px": p["pc"], "bx": st["btc"], "tipo": "liquidata", "uscita": (k + 1) * CINQUE})
                st["liquidato"], st["realizzato"], st["aperte"], st["mosso"] = (k + 1) * CINQUE, -CAPITALE, [], True
                print(f"[{self.NOME}] conto liquidato alle {time.strftime('%H:%M', time.gmtime((k + 1) * CINQUE))} UTC")
        for s in [s for s, fino in st["riposo"].items() if fino < k]:
            del st["riposo"][s]
        return True

    def _conto(self, st: dict, x: dict, k: int) -> float:
        """Il conto all'inizio della candela ``k``, agli ultimi prezzi noti: come l'equity delle mezzanotti della prova (le spese d'uscita non ci sono ancora)."""
        tot = CAPITALE + st["realizzato"]
        for p in st["aperte"]:
            pb = (x[BTC].get(k - 1) or (0, 0, 0, st.get("btc", p["b0"])))[3]
            tot += p["q"] * (p.get("pc", p["L"]) - p["L"]) - p["qb"] * (pb - p["b0"]) - p["spese"] + sum(v for c, v in p["funding"].items() if int(c) < k)
        return tot

    # ---- chi entra, se sono troppi ----
    def _scegli(self, st: dict, k: int, entrano: list, now: float) -> Optional[list]:
        liberi = POSTI - len(st["aperte"])
        self._avanti = False
        if self.ritardo is not None and liberi > 0:
            for p in [p for p in entrano if (p["s"], k) not in self._letti]:
                if self._pagine <= 0 or time.monotonic() > self._fino:
                    break
                r = self._scambi(p, VOLTE_L_ORDINE * QUOTA * st["base"])
                if r is not None:
                    self._letti[(p["s"], k)] = r
        scambi = {p["s"]: self._letti[(p["s"], k)] for p in entrano if (p["s"], k) in self._letti}
        if self.ritardo is not None and liberi > 0 and len(scambi) < len(entrano):
            if self._avanti or "aspetta" not in st:
                st["aspetta"] = now                        # il quarto d'ora conta da quando non arriva più niente
            if now - st["aspetta"] < SENZA_SCAMBI_S:
                return None
            self._conta(st, "senza gli scambi singoli")
        st.pop("aspetta", None)
        self._letti, self._corso = {}, {}
        for p in entrano:
            p.update(scambi.get(p["s"], {}))
        if self.ritardo is None or len(scambi) < len(entrano):
            scelte = sorted(entrano, key=lambda p: (p["c"] / p["L"], p["s"]))[:max(0, liberi)]           # l'ordine severo della ricerca: prima chi è andato peggio
        else:
            entrano.sort(key=lambda p: (p["quando"], p["c"] / p["L"], p["s"]))
            scelte = entrano[:max(0, liberi)]
            if len(entrano) > liberi > 0:
                decima = scelte[-1]["quando"]
                scelte = [p for p in entrano if p["quando"] <= decima + self.ritardo]
        if len(entrano) > len(scelte):
            self._conta(st, "posti finiti", len(entrano) - len(scelte))
        return scelte

    def _scambi(self, p: dict, basta: float = math.inf) -> Optional[dict]:
        """Quando il prezzo è passato sotto il livello in questa candela e quanti USDT sono passati lì sotto (fino a ``basta``). None se non si è finito: si riprende dalla pagina dopo."""
        chiave = (p["s"], p["t"])
        c = self._corso.get(chiave)
        if c is None:
            inizio = p["t"] * CINQUE * 1000
            self._pagine -= 1
            minuti = self.mercato.molte([(p["s"], "/fapi/v1/klines", {"symbol": p["s"], "interval": "1m", "startTime": inizio, "endTime": inizio + CINQUE * 1000 - 1, "limit": 5})]).get(p["s"])
            sotto = [int(m[0]) for m in minuti or [] if float(m[3]) < p["L"]]
            if not sotto:
                return None
            c = self._corso[chiave] = {"fine": sotto[0] + 60_000, "da": {"startTime": sotto[0], "endTime": sotto[0] + 59_999}, "quando": None, "usdt": 0.0, "letti": 0, "pieno": None}
        while self._pagine > 0 and time.monotonic() <= self._fino:
            self._pagine -= 1
            r = self.mercato.molte([("x", "/fapi/v1/aggTrades", {"symbol": p["s"], "limit": 1000, **c["da"]})]).get("x")
            if r is None:
                return None
            r = [y for y in r if int(y["T"]) < c["fine"]]
            self._avanti, c["letti"] = self._avanti or bool(r), c["letti"] + len(r)
            for y in r:
                if float(y["p"]) < p["L"]:
                    c["quando"] = int(y["T"]) / 1000 if c["quando"] is None else c["quando"]
                    c["usdt"] += float(y["p"]) * float(y["q"])
                    if c["pieno"] is None and c["usdt"] >= basta / VOLTE_L_ORDINE:
                        c["pieno"] = round(int(y["T"]) / 1000 - c["quando"], 3)
            if len(r) < 1000 or c["usdt"] >= basta:
                del self._corso[chiave]
                return {"quando": c["quando"] or c["fine"] / 1000, "sotto": round(c["usdt"], 2), "pieno_in": c["pieno"]} if c["letti"] else None      # letto tutto senza un passaggio: l'ultimo del minuto, zero sotto
            c["da"] = {"fromId": int(r[-1]["a"]) + 1}
        return None

    # ---- entrata e uscita ----
    def _entra(self, st: dict, p: dict, b0: float, filtri: dict) -> None:
        valore = QUOTA * st["base"]
        _, passo, qmin, vmin = filtri.get(p["s"], (0.0, 0.0, 0.0, MINIMO_MONETA))
        _, passo_b, qmin_b, vmin_b = filtri[BTC]
        q, qb = giu(valore / p["L"], passo), giu(valore / b0, passo_b)
        if q * p["L"] < vmin or q < qmin or q <= 0:
            self._conta(st, "sotto i minimi")
            return
        if qb * b0 < vmin_b or qb < qmin_b:
            qb = 0.0                                       # si salta la sola copertura (regola del 1° gennaio 2027)
            self._conta(st, "senza copertura")
        p.update(id=f"{time.strftime('%Y%m%d-%H%M', time.gmtime(p['t'] * CINQUE))}-{p['s']}", q=q, qb=qb, b0=b0, pc=p.pop("c"), ore={}, funding={}, entrata=p["t"] * CINQUE,
                 spese=q * p["L"] * LIMITE + qb * b0 * (MERCATO + scarto(BTC)))
        st["aperte"].append(p)
        st["mosso"] = True
        st["da_scrivere"][p["id"]] = self._mostra(p)
        print(f"[{self.NOME}] comprata {p['s']} a {p['L']:g} ({q * p['L']:.0f} USDT), bitcoin venduto {qb * b0:.0f} USDT")

    def _esce(self, st: dict, p: dict, k: int, a: Optional[tuple], b: Optional[tuple], prima: Optional[tuple], now: float) -> None:
        prezzo = tipo = None
        if a and b:
            livello = p["r"] * prima[3] if prima else None
            if k <= p["t"] + GIORNO and livello and a[0] >= livello:
                prezzo, tipo = a[0], "apertura"
            elif k <= p["t"] + GIORNO and livello and a[1] > livello:
                prezzo, tipo = livello, "limite"
            elif k >= p["t"] + GIORNO:
                prezzo, tipo = a[3], "tempo"
        elif k >= p["t"] + 2 * GIORNO:                     # la moneta non c'è più da un giorno intero: l'ultimo prezzo noto
            prezzo, tipo = p["pc"], "sparita"
        if prezzo is None:
            return
        bx = b[3] if b else st["btc"]
        p.update(u=k, px=prezzo, bx=bx, tipo=tipo, uscita=(k + 1) * CINQUE, vista=now)
        p["spese"] += p["q"] * prezzo * (LIMITE if tipo == "limite" else MERCATO + scarto(p["s"])) + p["qb"] * bx * (MERCATO + scarto(BTC))
        st["aperte"] = [y for y in st["aperte"] if y is not p]
        st["riposo"][p["s"]] = k + GIORNO
        st["realizzato"] += self._netto(p)
        st["fatti"] += 1
        st["chiuse"] = [*st["chiuse"], p][-CHIUSE_TENUTE:]
        st["mosso"] = True
        st["da_scrivere"][p["id"]] = self._mostra(p)
        print(f"[{self.NOME}] venduta {p['s']} a {prezzo:g} ({tipo}), {self._netto(p):+.2f} USDT")

    @staticmethod
    def _netto(p: dict) -> float:
        return p["q"] * (p["px"] - p["L"]) - p["qb"] * (p["bx"] - p["b0"]) - p["spese"] + sum(p["funding"].values())

    def _funding(self, st: dict, now: float) -> None:
        """Il funding dei regolamenti fra l'entrata e l'uscita, al prezzo della candela del regolamento. Arriva con qualche minuto di ritardo: si rilegge per tre ore dopo l'uscita."""
        if st.get("liquidato"):
            return
        for p in st["chiuse"]:
            if now - p["vista"] >= FUNDING_ANCORA_S:
                p.pop("ore", None)                         # C553: non serve più, ed è un terzo del file
        vive = st["aperte"] + [p for p in st["chiuse"] if "ore" in p]
        lavori = [(s, "/fapi/v1/fundingRate", {"symbol": s, "startTime": min(p["entrata"] for p in vive) * 1000, "limit": 200}) for s in sorted({p["s"] for p in vive} | {BTC})] if any(p["ore"] for p in vive) else []
        if not lavori:
            return
        tassi = {s: {int(y["fundingTime"]) // (CINQUE * 1000): float(y["fundingRate"]) for y in r} for s, r in self.mercato.molte(lavori).items()}
        for p in vive:
            if p["s"] not in tassi or BTC not in tassi:
                continue
            prima = sum(p["funding"].values())
            for c, (pc, pb) in p["ore"].items():
                v = -p["q"] * pc * tassi[p["s"]].get(int(c), 0.0) + p["qb"] * pb * tassi[BTC].get(int(c), 0.0)
                if v:
                    p["funding"][c] = v
            dopo = sum(p["funding"].values())
            if "uscita" in p and dopo != prima:
                st["realizzato"] += dopo - prima
                st["da_scrivere"][p["id"]] = self._mostra(p)

    @staticmethod
    def _conta(st: dict, perche: str, quanti: int = 1) -> None:
        st["conti"][perche] = st["conti"].get(perche, 0) + quanti

    def _mostra(self, p: dict) -> dict:
        """Il caso su Firebase: quello che serve alla ricerca per rifarlo."""
        x = {k: p[k] for k in ("id", "s", "entrata", "L", "r", "q", "qb", "b0", "quando", "sotto", "pieno_in", "uscita", "px", "bx", "tipo") if k in p} | {"valore": round(p["q"] * p["L"], 2)}
        if "uscita" in p:
            x |= {"netto": round(self._netto(p), 4), "funding": round(sum(p["funding"].values()), 4), "spese": round(p["spese"], 4)}
        return x

    # ---- la dashboard ----
    def _valuta(self, st: dict, now: float) -> None:
        mark = {y["symbol"]: float(y["markPrice"]) for y in self.mercato.mark() if float(y.get("markPrice") or 0) > 0} if st["aperte"] else {}
        valore = CAPITALE + st["realizzato"] + sum(p["q"] * (mark.get(p["s"], p["pc"]) - p["L"]) - p["qb"] * (mark.get(BTC, st.get("btc", p["b0"])) - p["b0"]) - p["spese"] + sum(p["funding"].values())
                                                   for p in st["aperte"])
        st["minimo"], st["massimo"] = min(st["minimo"], valore), max(st["massimo"], valore)
        indietro = now - (st["ultima"] + 1) * CINQUE
        stato = "acceso"
        if st.get("liquidato"):
            stato = f"liquidato il {time.strftime('%Y-%m-%d %H:%M', time.gmtime(st['liquidato']))} UTC: il conto è fermo"
        elif indietro > 1800:
            stato = f"acceso, ma indietro di {indietro / 60:.0f} minuti: mancano i dati"
        misurate = [p for p in st["chiuse"] + st["aperte"] if "sotto" in p]
        chiuse = [self._netto(p) / (p["q"] * p["L"]) for p in st["chiuse"]]
        oggi = time.strftime("%Y-%m-%d", time.gmtime(now))
        self._scrivi("stato", {"stato": stato, "equity": round(valore, 2), "capitale_iniziale": CAPITALE, "conto_ridotto": CAPITALE, "rendimento": valore / CAPITALE - 1, "long": len(st["aperte"]),
                               "short": 1 if any(p["qb"] for p in st["aperte"]) else 0, "casi_aperti": len(st["aperte"]), "operazioni_chiuse": st["fatti"], "media_a_caso": sum(chiuse) / len(chiuse) if chiuse else None,
                               "pieni": sum(p["sotto"] >= p["q"] * p["L"] for p in misurate) / len(misurate) if misurate else None, "misurati": len(misurate), "non_fatti": st["conti"] or None,
                               "massimo": round(st["massimo"], 2), "dal_massimo": valore / st["massimo"] - 1, "minimo": round(st["minimo"], 2), "ultima_candela": (st["ultima"] + 1) * CINQUE, "aggiornato": now})
        self._scrivi(f"giorni/{oggi}", round(valore, 2))
        self._scrivi(f"diario/{oggi}", {"equity": round(valore, 2), "long": len(st["aperte"]), "short": 1 if any(p["qb"] for p in st["aperte"]) else 0})


def crea_crolli(fb, mercato: Optional[MercatoVero] = None) -> Optional[PaperCrolli]:
    try:
        return PaperCrolli(fb, mercato)
    except Exception as exc:  # noqa: BLE001  (il paper non ferma mai il bot)
        print(f"[{PaperCrolli.NOME}] conto non creato: {type(exc).__name__}: {str(exc)[:200]}")
        return None

