"""I conti paper che si comportano come il demo di Binance (27 dicembre 2026).

Il proprietario: «basta terzi conti demo [...] fai in modo che i conti paper siano esattamente replicanti quelli del demo, così ogni volta non
devo aprire un conto demo». Per ogni strategia del paper c'è un conto da 1.000 USDT che esegue la sua decisione con lo stesso codice del
secondo demo (`demo_binance_2.DemoF5TC`), contro la borsa finta (`borsa_finta.ClienteFinto`) invece che contro Binance: stessi ordini
limite di un'ora e resto a mercato, stessi minimi e arrotondamenti, stesse monete che mancano, stesso stop a −35% e stessa ripartenza.
**Nessuna chiave, nessun ordine fuori dalla macchina, nessun soldo.**

* I vecchi paper (10.000 USDT, spese stimate) restano accesi: prendono le decisioni, scritte in `data/paper_<nome>.json`, che qui si
  eseguono così come sono. Una strategia nuova entra con una riga in ``STRATEGIE``: nessun conto demo da aprire.
* G1 e F5 con la tendenza (tetto 50%) girano anche sui due demo veri: il confronto con i loro due conti qui dice quanto la copia è fedele.
* Il conto finto ha 5.000 USDT e lavora come uno da 1.000, come i due demo.
* Tutti insieme: interruttore `ops/paper_come_demo_acceso`, capitale `ops/paper_come_demo_capitale`; file in `data/paper_come_demo/`;
  Firebase in `/paper_come_demo/<nome>/` (gli stessi rami dei demo). Gli allarmi restano su Firebase e nel log, non al telefono.
* Dopo lo stop ripartono tutti da soli alla prima decisione dopo il giorno dello stop, come il secondo demo (il primo demo, G1, aspetta il
  «riparti»: è l'unica differenza, e si vede solo dopo uno stop). Sotto il 65% del capitale non ripartono, come i demo: serve un capitale
  nuovo, per quel conto solo, in `ops/paper_come_demo_<nome>_capitale`.
"""
from __future__ import annotations

from pathlib import Path
from typing import Optional

from bot.portafoglio import demo_binance as demo
from bot.portafoglio.borsa_finta import ClienteFinto, MercatoDemo
from bot.portafoglio.demo_binance_2 import ETA_MASSIMA_DECISIONE_S as ETA_DEL_LUNEDI
from bot.portafoglio.demo_binance_2 import DemoF5TC

RADICE = demo.RADICE
RAMO = "paper_come_demo"
INTERRUTTORE = RADICE / "ops" / "paper_come_demo_acceso"
FILE_CAPITALE = RADICE / "ops" / "paper_come_demo_capitale"
CARTELLA = RADICE / "data" / RAMO
PRIMA_DECISIONE = 20815                    # lunedì 28 dicembre 2026: partono tutti dalla stessa decisione, non a metà settimana

# nome: (la strategia nei testi, il file della decisione, decide il lunedì?, il peso massimo per moneta ammesso)
STRATEGIE = {
    "f5": ("F5", "paper_f5.json", True, 0.90),
    "f5t": ("F5 con la tendenza", "paper_f5t.json", True, 1.60),            # senza tetto: una moneta può arrivare a tutto il lato (150%)
    "f5tc": ("F5 con la tendenza e il tetto al 30%", "paper_f5tc.json", True, 0.51),
    "f5tb": ("F5 con la tendenza e il tetto al 50%", "paper_f5tb.json", True, 0.51),
    "f5tl": ("F5 con la tendenza solo sulle comprate", "paper_f5tl.json", True, 0.51),
    "g1": ("G1", "paper_g1.json", False, 0.90),
    "g1t": ("G1 con la tendenza", "paper_g1t.json", False, 1.60),
    "g1tm": ("G1 con la tendenza a metà", "paper_g1tm.json", False, 0.90),
    "g11": ("G11", "paper_g11.json", False, 0.90),
    "g1n": ("G1 neutra", "paper_g1n.json", False, 0.90),
}


class PaperComeDemo(DemoF5TC):
    """Il secondo demo, con la borsa finta al posto di Binance. Le classi vere le fa `_classe` (nome, strategia e limiti di ognuna)."""

    HOST = "borsa finta, prezzi pubblici di demo-fapi.binance.com"
    COMANDO_CHIUDI = COMANDO_RIPARTI = None              # nessun pulsante: chi li vuole usa i file ops/paper_come_demo_<nome>_...
    INTERRUTTORE_DI_SERIE, FILE_CAPITALE_DI_SERIE = INTERRUTTORE, FILE_CAPITALE
    MANCA_CHIAVE = "la borsa finta non è pronta"

    def __init__(self, fb, mercato: MercatoDemo, cartella: Path = CARTELLA, decisioni: Path = RADICE / "data", interruttore: Path = INTERRUTTORE,
                 file_capitale: Path = FILE_CAPITALE, ops: Path = RADICE / "ops") -> None:
        nome = self.CHIAVE
        self._capitali = (Path(ops) / f"{RAMO}_{nome}_capitale", Path(file_capitale))     # il suo, se c'è, poi quello di tutti
        stato = Path(cartella) / f"{nome}.json"
        c = ClienteFinto(self.NOME, Path(cartella) / f"{nome}_borsa.json", mercato, file_gemello=stato)
        super().__init__(fb, cliente=c, file_stato=stato, file_decisione=Path(decisioni) / self.FILE_DECISIONE,
                         interruttore=interruttore, file_chiudi=Path(ops) / f"{RAMO}_{nome}_chiudi_tutto",
                         file_riparti=Path(ops) / f"{RAMO}_{nome}_riparti", file_capitale=file_capitale, avvisa=lambda _t: None)

    @staticmethod
    def chiave_di_un_altro_conto() -> Optional[str]:
        return None                                      # nessuna chiave

    def capitale_voluto(self) -> Optional[float]:
        self.file_capitale = next((f for f in self._capitali if f.exists()), self._capitali[1])
        return super().capitale_voluto()

    def cliente(self) -> ClienteFinto:
        return self._cliente                             # sempre e solo la borsa finta: niente chiavi dall'ambiente (C474)

    def _puo_telefonare(self, tipo: str, now: float) -> bool:  # noqa: ARG002
        return False                                     # gli allarmi restano su Firebase e nel log, senza il segno «mandato al telefono» (C472)

    def lettura_oraria(self, c: ClienteFinto, st: dict, now: float) -> None:
        if st.get("conto_ridotto"):                      # prima del primo acquisto il conto è intero (5.000): niente letture da confondere (C479)
            super().lettura_oraria(c, st, now)

    def _riparti(self, st: dict) -> bool:  # noqa: ARG002
        """Qui non c'è un comando della dashboard da consumare: vale solo la ripartenza da sola dopo lo stop (C464; il file «riparti» lo legge
        già `_da_fermo`)."""
        return self._riparti_da_solo

    def _decisione_da_non_eseguire(self, st: dict, now: float, giorno: int, fuori: Optional[str]) -> bool:
        if not st.get("acceso_dal") and giorno < PRIMA_DECISIONE:
            return True                                  # si aspetta la prima decisione (da lunedì 28 dicembre), senza allarmi
        return super()._decisione_da_non_eseguire(st, now, giorno, fuori)


def _classe(nome: str) -> type:
    strategia, file_decisione, lunedi, peso = STRATEGIE[nome]
    return type(f"PaperComeDemo_{nome}", (PaperComeDemo,), {
        "CHIAVE": nome, "NOME": f"{RAMO}/{nome}", "STRATEGIA": strategia, "FILE_DECISIONE": file_decisione, "DECIDE_IL_LUNEDI": lunedi,
        "ETA_MASSIMA_DECISIONE_S": ETA_DEL_LUNEDI if lunedi else demo.ETA_MASSIMA_DECISIONE_S, "PESO_MASSIMO_MONETA": peso,
        "CHI_AL_TELEFONO": f"Paper come demo, {strategia}",
        "FILE_COMANDI_DI_SERIE": (RADICE / "ops" / f"{RAMO}_{nome}_chiudi_tutto", RADICE / "ops" / f"{RAMO}_{nome}_riparti")})


class ContiPaper:
    """I conti finti del bot: un mercato solo per tutti. Un errore di uno non tocca gli altri né il giro del bot."""

    def __init__(self, fb, mercato: Optional[MercatoDemo] = None, **posti) -> None:
        self.mercato = mercato or MercatoDemo()
        self.conti = {n: _classe(n)(fb, self.mercato, **posti) for n in STRATEGIE}

    def tick(self, now: float, *nomi: str) -> None:
        for n in nomi or tuple(self.conti):
            try:
                self.conti[n].tick(now)
            except Exception as exc:  # noqa: BLE001
                print(f"[{RAMO}/{n}] errore: {type(exc).__name__}: {str(exc)[:200]}")


def crea_conti_paper(fb) -> Optional[ContiPaper]:
    try:
        return ContiPaper(fb)
    except Exception as exc:  # noqa: BLE001  (i conti finti non fermano mai il bot)
        print(f"[{RAMO}] conti paper non creati: {type(exc).__name__}: {str(exc)[:200]}")
        return None
