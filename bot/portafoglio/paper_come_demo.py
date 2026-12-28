"""I conti paper che si comportano come il demo di Binance (27 dicembre 2026), dal 28 dicembre con i dati del mercato vero.

Il proprietario: «basta terzi conti demo [...] fai in modo che i conti paper siano esattamente replicanti quelli del demo, così ogni volta non
devo aprire un conto demo». Per ogni strategia del paper c'è un conto da 1.000 USDT che esegue la sua decisione con lo stesso codice del
secondo demo (`demo_binance_2.DemoF5TC`), contro la borsa finta (`borsa_finta.ClienteFinto`) invece che contro Binance: stessi ordini
limite di un'ora e resto a mercato, stessi minimi e arrotondamenti, stesse monete che mancano, stesso stop a −35% e stessa ripartenza.
**Nessuna chiave, nessun ordine fuori dalla macchina, nessun soldo.**

**Due gruppi (il proprietario, 28 dicembre 2026; backlog P69)**: il demo di Binance paga un funding circa doppio di quello vero e non ha tutte le
monete, quindi per scegliere una strategia non è un buon metro.
* ``MERCATO``, tutte le strategie: lo stesso codice con prezzi, monete, minimi, funding e commissioni del **mercato vero** (`paper_rete.MercatoVero`,
  solo letture pubbliche di `fapi`). Interruttore `ops/paper_mercato_acceso`, capitale `ops/paper_mercato_capitale`, file in `data/paper_mercato/`,
  Firebase in `/paper_mercato/<nome>/`. Sono i conti che si confrontano.
* ``GEMELLI``, G1 e F5 con la tendenza (tetto 50%): restano sui dati del **demo**, con i file e i rami del 27 dicembre: dicono quanto la copia è
  fedele ai due demo veri (backlog P67).

* I vecchi paper (10.000 USDT, spese stimate) restano accesi: prendono le decisioni, scritte in `data/paper_<nome>.json`, che qui si
  eseguono così come sono. Una strategia nuova entra con una riga in ``STRATEGIE``: nessun conto demo da aprire.
* G1 e F5 con la tendenza (tetto 50%) girano anche sui due demo veri: il confronto con i loro due conti qui dice quanto la copia è fedele.
* Il conto finto ha 5.000 USDT e lavora come uno da 1.000, come i due demo.
* I gemelli: interruttore `ops/paper_come_demo_acceso`, capitale `ops/paper_come_demo_capitale`; file in `data/paper_come_demo/`;
  Firebase in `/paper_come_demo/<nome>/`. I due gruppi hanno gli stessi rami dei demo. Gli allarmi restano su Firebase e nel log, non al telefono.
* Dopo lo stop ripartono tutti da soli alla prima decisione dopo il giorno dello stop, come il secondo demo (il primo demo, G1, aspetta il
  «riparti»: è l'unica differenza, e si vede solo dopo uno stop). Sotto il 65% del capitale non ripartono, come i demo: serve un capitale
  nuovo, per quel conto solo, in `ops/<gruppo>_<nome>_capitale`.
"""
from __future__ import annotations

from pathlib import Path
from typing import Optional

from bot.portafoglio import demo_binance as demo
from bot.portafoglio.borsa_finta import ClienteFinto, MercatoDemo
from bot.portafoglio.demo_binance_2 import ETA_MASSIMA_DECISIONE_S as ETA_DEL_LUNEDI
from bot.portafoglio.demo_binance_2 import DemoF5TC
from bot.portafoglio.paper_rete import MercatoVero

RADICE = demo.RADICE
RAMO, RAMO_MERCATO = "paper_come_demo", "paper_mercato"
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
GEMELLI = ("f5tb", "g1")                   # sui dati del demo restano solo le due strategie che girano anche sui demo veri


class PaperComeDemo(DemoF5TC):
    """Il secondo demo, con la borsa finta al posto di Binance. Le classi vere le fa `_classe` (gruppo, nome, strategia e limiti di ognuna)."""

    GRUPPO = RAMO
    COMANDO_CHIUDI = COMANDO_RIPARTI = None              # nessun pulsante: chi li vuole usa i file ops/<gruppo>_<nome>_...
    MANCA_CHIAVE = "la borsa finta non è pronta"

    def __init__(self, fb, mercato: MercatoDemo, cartella: Optional[Path] = None, decisioni: Path = RADICE / "data", interruttore: Optional[Path] = None,
                 file_capitale: Optional[Path] = None, ops: Path = RADICE / "ops") -> None:
        nome, gruppo = self.CHIAVE, self.GRUPPO
        cartella, interruttore = cartella or RADICE / "data" / gruppo, interruttore or self.INTERRUTTORE_DI_SERIE
        file_capitale = file_capitale or self.FILE_CAPITALE_DI_SERIE
        self._capitali = (Path(ops) / f"{gruppo}_{nome}_capitale", Path(file_capitale))     # il suo, se c'è, poi quello di tutti
        stato = Path(cartella) / f"{nome}.json"
        c = ClienteFinto(self.NOME, Path(cartella) / f"{nome}_borsa.json", mercato, file_gemello=stato)
        super().__init__(fb, cliente=c, file_stato=stato, file_decisione=Path(decisioni) / self.FILE_DECISIONE,
                         interruttore=interruttore, file_chiudi=Path(ops) / f"{gruppo}_{nome}_chiudi_tutto",
                         file_riparti=Path(ops) / f"{gruppo}_{nome}_riparti", file_capitale=file_capitale, avvisa=lambda _t: None)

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

    def _filtri_degli_ordini(self, info: dict, st: dict, now: float, ribilancio: bool = False) -> dict:
        """Sul mercato vero passi e minimi sono già quelli veri di oggi, come nel conto vero: la copia salvata (`filtri_conto_vero.json`) serve
        solo a rendere il demo severo come il mercato vero."""
        return demo.filtri(info) if self.GRUPPO == RAMO_MERCATO else super()._filtri_degli_ordini(info, st, now, ribilancio)

    def _decisione_da_non_eseguire(self, st: dict, now: float, giorno: int, fuori: Optional[str]) -> bool:
        if not st.get("acceso_dal") and giorno < PRIMA_DECISIONE:
            return True                                  # si aspetta la prima decisione (da lunedì 28 dicembre), senza allarmi
        return super()._decisione_da_non_eseguire(st, now, giorno, fuori)


def _classe(nome: str, gruppo: str = RAMO) -> type:
    strategia, file_decisione, lunedi, peso = STRATEGIE[nome]
    return type(f"{gruppo}_{nome}", (PaperComeDemo,), {
        "GRUPPO": gruppo, "HOST": f"borsa finta, prezzi pubblici di {'fapi' if gruppo == RAMO_MERCATO else 'demo-fapi'}.binance.com",
        "INTERRUTTORE_DI_SERIE": RADICE / "ops" / f"{gruppo}_acceso", "FILE_CAPITALE_DI_SERIE": RADICE / "ops" / f"{gruppo}_capitale",
        "CHIAVE": nome, "NOME": f"{gruppo}/{nome}", "STRATEGIA": strategia, "FILE_DECISIONE": file_decisione, "DECIDE_IL_LUNEDI": lunedi,
        "ETA_MASSIMA_DECISIONE_S": ETA_DEL_LUNEDI if lunedi else demo.ETA_MASSIMA_DECISIONE_S, "PESO_MASSIMO_MONETA": peso,
        "CHI_AL_TELEFONO": f"Paper come demo, {strategia}",
        "FILE_COMANDI_DI_SERIE": (RADICE / "ops" / f"{gruppo}_{nome}_chiudi_tutto", RADICE / "ops" / f"{gruppo}_{nome}_riparti")})


class ContiPaper:
    """Un gruppo di conti finti: un mercato solo per tutti. Un errore di uno non tocca gli altri né il giro del bot."""

    def __init__(self, fb, mercato: Optional[MercatoDemo] = None, gruppo: str = RAMO, nomi: Optional[tuple] = None, **posti) -> None:
        self.mercato, self.gruppo = mercato or (MercatoVero() if gruppo == RAMO_MERCATO else MercatoDemo()), gruppo
        if (gruppo == RAMO_MERCATO) != isinstance(self.mercato, MercatoVero):
            raise ValueError(f"{gruppo}: mercato sbagliato ({self.mercato.NOME})")
        self.conti = {n: _classe(n, gruppo)(fb, self.mercato, **posti) for n in nomi or tuple(STRATEGIE)}

    def tick(self, now: float, *nomi: str) -> None:
        for n in nomi or tuple(self.conti):
            if n not in self.conti:                      # i gemelli sono solo due
                continue
            try:
                self.conti[n].tick(now)
            except Exception as exc:  # noqa: BLE001
                print(f"[{self.gruppo}/{n}] errore: {type(exc).__name__}: {str(exc)[:200]}")


def crea_conti_paper(fb, mercato: Optional[MercatoVero] = None) -> list:
    """I due gruppi, prima quello che si confronta. Quello che non nasce manca e basta: i conti finti non fermano mai il bot."""
    out = []
    for gruppo, m, nomi in ((RAMO_MERCATO, mercato, None), (RAMO, None, GEMELLI)):
        try:
            out.append(ContiPaper(fb, m, gruppo, nomi))
        except Exception as exc:  # noqa: BLE001
            print(f"[{gruppo}] conti paper non creati: {type(exc).__name__}: {str(exc)[:200]}")
    return out


def crea_mercato_vero() -> Optional[MercatoVero]:
    """Le letture pubbliche di `fapi`, una memoria e una pausa dopo i guasti per tutti i conti finti che le usano (anche `paper_rete`)."""
    try:
        return MercatoVero()
    except Exception as exc:  # noqa: BLE001
        print(f"[{RAMO_MERCATO}] mercato non creato: {type(exc).__name__}")
        return None
