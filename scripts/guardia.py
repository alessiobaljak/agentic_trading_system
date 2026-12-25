"""La guardia del bot sulla macchina (25 dicembre 2026, revisione del conto vero, C456): la chiama l'agente ops a ogni minuto
(`scripts/ops_agent.py`), prima di tutto il resto.

* **Bot appeso o fermo**: il file `data/battito_bot`, che il bot tocca a ogni giro (`bot/core/segnale_di_vita.py`), è più vecchio di
  ``FERMO_DOPO_S``: un messaggio al telefono (uno per episodio), e uno quando torna.
* **Riavvio da solo**: solo se c'è il file `ops/guardia_riavvia_acceso` (lo decide il proprietario: di serie non c'è) e il bot è fermo da
  ``RIAVVIA_DOPO_S``: la voce `riavvia-bot` della lista bianca della macchina, una volta per episodio.
* **Disco quasi pieno**: un messaggio al giorno sotto ``DISCO_MINIMO_GB``: con il disco pieno il bot tiene lo stato in memoria e non manda
  ordini nuovi.

La macchina spenta non la vede: per quella c'è il servizio esterno. Nessun ordine, nessuna chiave di Binance.
"""
from __future__ import annotations

import json
import shutil
import time
from pathlib import Path
from typing import Callable, Optional

RADICE = Path(__file__).resolve().parents[1]
FILE_BATTITO = RADICE / "data" / "battito_bot"
FILE_STATO = RADICE / "data" / "guardia.json"
INTERRUTTORE_RIAVVIO = RADICE / "ops" / "guardia_riavvia_acceso"
VOCE_RIAVVIO = "riavvia-bot"
FERMO_DOPO_S = 600.0                   # un giro del bot dura mezzo minuto; a mezzanotte il paper più lungo circa 5 minuti
RIAVVIA_DOPO_S = 1200.0
DISCO_MINIMO_GB = 2.0
DISCO_OGNI_S = 86400.0


def giudica(now: float, eta_s: Optional[float], libero_gb: float, stato: dict, riavvio_acceso: bool) -> tuple:
    """(messaggi, riavvia): che cosa dire e se riavviare. ``eta_s`` None: il bot non ha mai scritto il battito (codice di prima), niente.
    ``messaggi``: coppie (tipo, testo); lo stato si aggiorna in `controlla`, solo per i messaggi arrivati davvero."""
    messaggi, riavvia = [], False
    if eta_s is not None:
        minuti = eta_s / 60
        if eta_s >= FERMO_DOPO_S:
            if not stato.get("fermo"):
                messaggi.append(("fermo", f"🔴 <b>Il bot non dà segni di vita da {minuti:.0f} minuti</b>: finché è così lo stop sul conto e il "
                                          f"pulsante «Chiudi tutto» non funzionano. Le posizioni si chiudono solo da Binance."))
            riavvia = bool(riavvio_acceso and eta_s >= RIAVVIA_DOPO_S and not stato.get("riavviato"))
        elif stato.get("fermo") or stato.get("riavviato"):
            messaggi.append(("tornato", "🟢 <b>Il bot è tornato vivo</b>: stop e pulsante funzionano di nuovo."))
    if libero_gb < DISCO_MINIMO_GB and now - float(stato.get("disco") or 0) >= DISCO_OGNI_S:
        messaggi.append(("disco", f"⚠️ <b>Disco della macchina quasi pieno</b>: restano {libero_gb:.1f} GB. Pieno del tutto, il bot non manda "
                                  f"ordini nuovi."))
    return messaggi, riavvia


def _leggi_stato(f: Path) -> dict:
    try:
        d = json.loads(f.read_text(encoding="utf-8"))
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


def _manda(testo: str) -> bool:
    from bot.execution.notifier import TelegramNotifier    # pigro: la configurazione del bot solo quando c'è da dire qualcosa
    return TelegramNotifier().send(testo)


def controlla(now: Optional[float] = None, manda: Callable[[str], bool] = _manda, riavvia_bot: Optional[Callable[[], bool]] = None,
              file_battito: Path = FILE_BATTITO, file_stato: Path = FILE_STATO, interruttore: Path = INTERRUTTORE_RIAVVIO,
              libero_gb: Optional[float] = None) -> dict:
    now = time.time() if now is None else now
    try:
        eta = max(0.0, now - file_battito.stat().st_mtime)
    except OSError:
        eta = None
    libero = shutil.disk_usage(RADICE).free / 1e9 if libero_gb is None else libero_gb
    prima = _leggi_stato(file_stato)
    stato = dict(prima)
    messaggi, riavvia = giudica(now, eta, libero, stato, interruttore.exists())
    for tipo, testo in messaggi:
        if not manda(testo):                           # non arrivato: si riprova al minuto dopo
            continue
        if tipo == "fermo":
            stato["fermo"] = now
        elif tipo == "tornato":
            stato.pop("fermo", None)
            stato.pop("riavviato", None)
        else:
            stato["disco"] = now
    if riavvia and riavvia_bot is not None:
        stato["riavviato"] = now                       # una volta sola per episodio, anche se non riesce
        print(f"[guardia] bot fermo da {eta / 60:.0f} minuti: riavvio {'chiesto' if riavvia_bot() else 'NON riuscito'}")
    if stato != prima:
        try:
            file_stato.parent.mkdir(parents=True, exist_ok=True)
            file_stato.write_text(json.dumps(stato), encoding="utf-8")
        except OSError as exc:                         # disco pieno: il messaggio si ripeterebbe ogni minuto, meglio che tacere
            print(f"[guardia] stato non scritto ({type(exc).__name__})")
    return stato
