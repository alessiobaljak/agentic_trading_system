"""Il segnale di vita del bot (25 dicembre 2026, revisione del conto vero, C456).

Lo stop sul conto e il pulsante «chiudi tutto» vivono solo dentro il bot: se la macchina si spegne o il processo resta appeso, nessuno
protegge le posizioni. Il controllo di GitHub «ogni 15 minuti» in realtà gira ogni molte ore. Qui il bot, a ogni giro (al massimo una volta
ogni ``OGNI_S`` secondi):

* tocca un file sulla macchina (`data/battito_bot`), che la guardia dell'agente ops rilegge ogni minuto (`scripts/guardia.py`): copre il
  processo appeso;
* chiama l'indirizzo di un servizio esterno che avvisa quando il segnale smette (`SEGNALE_DI_VITA_URL` nel file delle chiavi della
  macchina; vuoto = niente): copre la macchina spenta o senza rete.

Si chiama dal giro del bot, mai da un filo a parte che gira da solo: un giro appeso deve far smettere il segnale. La chiamata esterna va in un
filo suo, con un tempo massimo, e non solleva né ferma mai niente. L'indirizzo è un segreto: non va mai nel log.
"""
from __future__ import annotations

import threading
from pathlib import Path
from typing import Callable, Optional

import requests

RADICE = Path(__file__).resolve().parents[2]
FILE_BATTITO = RADICE / "data" / "battito_bot"
OGNI_S = 55.0
TEMPO_MASSIMO_S = 10.0
AVVISO_NEL_LOG_OGNI_S = 3600.0


class SegnaleDiVita:
    def __init__(self, url: str = "", file: Path = FILE_BATTITO, http: Callable = requests.get) -> None:
        url = str(url or "").strip()
        self.url = url if url.startswith("https://") else ""
        self.file, self.http = Path(file), http
        self._ultimo: Optional[float] = None
        self._filo: Optional[threading.Thread] = None
        self._scritto_nel_log = 0.0
        if url and not self.url:
            print("[segnale_di_vita] indirizzo che non comincia con https: non si usa")

    def batti(self, now: float) -> bool:
        """Vero se in questo giro il segnale è partito. Non solleva mai."""
        try:
            if self._ultimo is not None and 0 <= now - self._ultimo < OGNI_S:
                return False
            self._ultimo = now
            try:
                self.file.parent.mkdir(parents=True, exist_ok=True)
                self.file.write_text(f"{now:.0f}\n", encoding="utf-8")
            except OSError as exc:
                self._nel_log(now, f"file del battito non scritto ({type(exc).__name__})")
            if self.url and not (self._filo and self._filo.is_alive()):
                self._filo = threading.Thread(target=self._chiama, args=(now,), name="segnale-di-vita", daemon=True)
                self._filo.start()
            return True
        except Exception as exc:  # noqa: BLE001
            print(f"[segnale_di_vita] errore: {type(exc).__name__}")
            return False

    def _chiama(self, now: float) -> None:
        try:
            r = self.http(self.url, timeout=TEMPO_MASSIMO_S)
            if not getattr(r, "ok", False):
                self._nel_log(now, f"il servizio risponde {getattr(r, 'status_code', '?')}")
        except Exception as exc:  # noqa: BLE001  (mai il testo dell'errore: può contenere l'indirizzo)
            self._nel_log(now, f"servizio non raggiunto ({type(exc).__name__})")

    def _nel_log(self, now: float, testo: str) -> None:
        if now - self._scritto_nel_log >= AVVISO_NEL_LOG_OGNI_S:
            self._scritto_nel_log = now
            print(f"[segnale_di_vita] {testo}")
