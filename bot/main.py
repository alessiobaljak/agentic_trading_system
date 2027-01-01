"""
Entry point del bot — processo persistente 24/7 (VPS Hetzner).

Loop principale:
  * ogni 4h     : market scan (tutto l'universo futures) + asset selection
  * ogni 1h     : regime detection
  * ogni 15m    : orchestratore -> decisione -> RISK GATE -> execution
  * ogni tick   : update posizioni (trailing/scale-out/SL/TP), kill switch, breaker
  * stato live  : scritto su Firebase RTDB (/bot_status, /positions)

DRY_RUN=True (default) => paper trading: nessun ordine reale, ma il learning gira.

Avvio:  python -m bot.main
"""
from __future__ import annotations

import time
import types
from datetime import datetime, timezone

from bot.config import settings, timeframe_hours
from bot.core.firebase_client import get_firebase, kw_chi, riga_letture
from bot.core.gate_fermo import ricerca_ferma
from bot.core.models import Direction, ExitReason, Regime, RiskSettings, epoch_utc
from bot.agents.market_scanner import MarketScanner
from bot.agents.onchain_agent import OnChainAgent
from bot.agents.price_agent import PriceAgent
from bot.agents.price_stream import PriceStream
from bot.agents.regime_detector import RegimeDetector
from bot.agents.sentiment_agent import SentimentAgent
from bot.execution.executor import ExecutionEngine
from bot.execution.exit_logic import (breakeven_after_tp1, ladder_multiples,
                                      lock_keep, trailing_reason)
from bot.execution.notifier import TelegramNotifier
from bot.execution.reconciler import (CLOSE_NOW, DROP_LOCAL, ExchangeState,
                                      Reconciler, blocks_trading)
from bot.learning import rifiutati
from bot.learning import selettore as sel
from bot.learning.adaptation import AdaptationEngine
from bot.learning.trade_logger import TradeLogger
from bot.orchestrator import Orchestrator
from bot.portafoglio.eventi import PaperEventi
from bot.portafoglio.demo_binance import DemoG1
from bot.portafoglio.demo_binance_2 import DemoF5TC
from bot.portafoglio.paper_come_demo import crea_conti_paper, crea_mercato_vero
from bot.portafoglio.paper_rete import crea_reti
from bot.core.segnale_di_vita import SegnaleDiVita
from bot.portafoglio.conto_vero import crea_conto_vero
from bot.portafoglio.f5 import PaperF5, PaperF5T, PaperF5TB, PaperF5TC, PaperF5TL, PaperG1, PaperG11, PaperG1N, PaperG1T, PaperG1TM
from bot.risk.circuit_breakers import CircuitBreakers
from bot.risk import kill_switch
from bot.risk.kill_switch import BotState
from bot.risk.correlation_guard import CorrelationGuard
from bot.risk.risk_manager import RiskManager


def fattore_timeframe(tf: str | None) -> float:
    """Quante barre del timeframe del BOT vale una barra del timeframe dato
    (26 set 2026): 1 per il timeframe del bot, 4 per una strategia a 1h in un
    bot a 15m. E' il moltiplicatore con cui cooldown e finestre dei verdetti,
    espressi in ORE derivate da ORCHESTRATOR_TIMEFRAME, si riportano in barre
    del timeframe della STRATEGIA. None/sconosciuto -> 1 (come prima)."""
    base = timeframe_hours(settings.ORCHESTRATOR_TIMEFRAME) or 1.0
    return timeframe_hours(tf or settings.ORCHESTRATOR_TIMEFRAME) / base


def verdetto_post_stop(after, entry: float, orig_stop: float, primo_gradino: float,
                       long: bool) -> dict:
    """Controfattuale DOPO uno stop (26 set 2026): il prezzo, una volta preso lo
    stop, e' tornato a favore fino al primo gradino della scala, o ha continuato
    contro? Scorre le candele DALL'uscita in avanti:
      - tocca il primo gradino PRIMA di andare un altro R contro -> 'rumore'
        (lo stop era dentro il rumore del mercato: la direzione era giusta);
      - va un altro R oltre lo stop prima -> 'inversione' (lo stop ha protetto);
      - entrambi nella stessa candela -> 'inversione' (ordine ignoto: il peggio,
        come fa il motore del gate);
      - nessuno dei due -> None: non ancora decidibile (il chiamante scrive
        'inversione' solo a finestra piena).
    `post_stop_mfe_r`: la migliore escursione a favore DALL'ENTRY in R dopo lo
    stop (negativa se il prezzo non e' mai tornato sopra l'entry). Solo misura."""
    R = abs(entry - orig_stop)
    if R <= 0:
        return {"verdict": None, "post_stop_mfe_r": None}
    contro = (orig_stop - R) if long else (orig_stop + R)
    best = None
    verdict = None
    for c in after:
        fav = c.high if long else c.low
        best = fav if best is None else (max(best, fav) if long else min(best, fav))
        if verdict is None:
            hit_up = (c.high >= primo_gradino) if long else (c.low <= primo_gradino)
            hit_dn = (c.low <= contro) if long else (c.high >= contro)
            if hit_dn:
                verdict = "inversione"
            elif hit_up:
                verdict = "rumore"
    mfe = None if best is None else round(((best - entry) if long else (entry - best)) / R, 3)
    return {"verdict": verdict, "post_stop_mfe_r": mfe}


def verdetti_classici(t: dict, reason, during, after, now: float, ex: float,
                      window_s: float, long: bool, tp, sl) -> bool:
    """I verdetti di sempre (trailing e post-stop), IDENTICI a prima del 1 ott
    2026: estratti qui solo per far stare accanto le misure nuove. Scrive
    sul posto in `t`; True se ha scritto un verdetto, False se aspetta."""
    if reason == "stop_loss":
        orig_stop = t.get("orig_stop") or sl
        tps = t.get("tp_prices") or []
        entry = float(t.get("entry_price", 0.0))
        R = abs(entry - float(orig_stop))
        primo = (float(tps[0]) if tps
                 else (entry + 1.5 * R if long else entry - 1.5 * R))
        res = verdetto_post_stop(after, entry, float(orig_stop), primo, long)
        if res["post_stop_mfe_r"] is None:
            return False   # R non calcolabile
        # 'rumore'/'inversione' toccati sono DEFINITIVI; ne' l'uno ne'
        # l'altro vale solo a finestra piena (-> 'inversione': non e'
        # tornato al primo gradino entro l'orizzonte)
        if res["verdict"] is None and now - ex < window_s:
            return False
        t["post_stop_verdict"] = res["verdict"] or "inversione"
        t["post_stop_mfe_r"] = res["post_stop_mfe_r"]
        # QUANDO e' stato dato (29 set 2026): senza, «verdetti nuovi
        # ieri» nel controllo del mattino si stimava dal giorno di uscita
        t["post_stop_verdict_at"] = float(now)
        return True
    res = trailing_reason(during, after, float(t.get("entry_price", 0.0)),
                          float(t.get("exit_price", 0.0)), float(sl), float(tp), long)
    # 'premature'/'protected' sono DEFINITIVI (TP o SL scattato dopo l'uscita)
    # -> si scrivono SUBITO, niente attesa di 24h. 'neutral' (ne' TP ne' SL)
    # e' valido solo a finestra piena; altrimenti aspetta piu' candele.
    # (Il verdetto alla maniera del GATE, con l'ultimo gradino e lo stop
    # ORIGINALE, e' `trailing_verdict_gate` in `cattura`: questo resta com'e'.)
    if res["verdict"] == "neutral" and now - ex < window_s:
        return False
    t["trailing_verdict"] = res["verdict"]
    t["trailing_miss_to_tp"] = res["miss_to_tp"]      # quanto tragitto lasciato sul tavolo
    t["trailing_knockout_atr"] = res["knockout_atr"]  # rumore (<1) vs inversione reale
    t["trailing_verdict_at"] = float(now)             # quando (29 set 2026, come sopra)
    return True


def _rtdb_muto(fb) -> bool:
    """Il RTDB del client non risponde (adesso)? Un client senza `degraded_for`
    (i finti dei test) vale «risponde»."""
    try:
        return float(fb.degraded_for()) > 0
    except Exception:  # noqa: BLE001
        return False


def foto_learning_giorno(fb, dati: dict, now: float, stato: dict | None) -> dict:
    """LA FOTO DEL GIORNO DEL LEARNING (29 set 2026). Il proprietario vuole
    leggere ogni mattina cosa il learning ha cambiato IERI (keep e scala per
    coppia, panchina, declassate, freno...), ma registro, pesi e referti si
    sovrascrivono: senza una foto datata «ieri» non esiste. Alla PRIMA
    pubblicazione del controllo di ogni giorno italiano si scrive su RTDB
    `/learning_giorni/{YYYY-MM-DD}` l'impronta di
    `bot/learning/apprendimento.impronta_giorno`, fatta coi `dati` appena letti
    per il controllo: NESSUNA lettura Firestore in piu'. Accanto, l'indice
    `/learning_indice/{YYYY-MM-DD}` = ora della foto, che il report legge in una
    chiamata. La legge `scripts/controllo.py` (voce ops `controllo`).

    `stato` = {"giorno": ultimo giorno scritto, "verificato": bool}, tenuto in
    RAM dal bot. Al riavvio (`verificato` falso) si guarda UNA volta la foglia
    `/learning_giorni/{giorno}/at` (pochi byte, RTDB): se la foto di oggi c'e'
    gia' non si riscrive. Dopo ogni scrittura si cancellano le foto piu'
    vecchie di 35 giorni. NON solleva mai: al massimo una riga di log.

    SI RIMANDA ALL'ORA DOPO, senza segnare il giorno (rilievi del 29 set):
      * se una lettura del controllo da cui e' fatta la foto e' fallita
        (`apprendimento.letture_mancanti`): una foto coi buchi farebbe inventare
        al report due mattine di cambi (panchine «uscite», ipotesi «sparite»);
      * se il RTDB non risponde: la foglia `at` letta dallo specchio (vuoto dopo
        un riavvio) direbbe «foto assente» anche quando c'e', e la foto delle
        00:05 verrebbe riscritta con lo stato di meta' giornata. Per questo,
        quando la scrittura fallisce, `verificato` torna falso: al tentativo
        dopo si rilegge la foglia prima di scrivere."""
    stato = dict(stato) if isinstance(stato, dict) else {"giorno": None, "verificato": False}
    try:
        from bot.core.tempo import giorno_locale
        from bot.learning.apprendimento import (FOTO_BASE, FOTO_INDICE, giorni_da_cancellare,
                                                impronta_giorno, letture_mancanti)
        from bot.learning.controllo import _figlio
        giorno = giorno_locale(now)
        if stato.get("giorno") == giorno:
            return stato
        mancano = letture_mancanti(dati)
        if mancano:
            print(f"[learning] foto del {giorno} rimandata: letture fallite ({', '.join(mancano)}): "
                  f"si riprova fra un'ora")
            return stato
        live = bool(getattr(fb, "is_live", False))
        if not stato.get("verificato"):
            gia = _figlio(fb, f"{FOTO_BASE}/{giorno}", "at")
            if gia is None and live and _rtdb_muto(fb):
                print(f"[learning] foto del {giorno} rimandata: RTDB non risponde, non si sa se "
                      f"c'e' gia': si riprova fra un'ora")
                return stato
            stato["verificato"] = True
            if gia is not None:
                stato["giorno"] = giorno          # scattata prima del riavvio
                return stato
        foto = impronta_giorno(dati, now)
        ok = fb.set_rtdb(f"{FOTO_BASE}/{giorno}", foto)
        if ok is False and live:
            stato["verificato"] = False           # al prossimo giro si rilegge la foglia `at`
            print(f"[learning] foto del {giorno} non scritta (RTDB non risponde): si riprova fra un'ora")
            return stato
        fb.set_rtdb(f"{FOTO_INDICE}/{giorno}", float(now))
        for vecchio in giorni_da_cancellare(giorno, stato.get("giorno")):
            fb.set_rtdb(f"{FOTO_BASE}/{vecchio}", None)
            fb.set_rtdb(f"{FOTO_INDICE}/{vecchio}", None)
        stato["giorno"] = giorno
        print(f"[learning] foto del {giorno} scritta: {len(foto.get('validate') or {})} validate, "
              f"{len(foto.get('pesi') or {})} pesi strategia×regime")
    except Exception as exc:  # noqa: BLE001
        print(f"[learning] foto del giorno saltata: {exc}")
    return stato


def fattori_size(decision, rmult, lmult, alloc_note, params,
                 tilt_sentiment=None, f_esplorativa=1.0, f_declassata=1.0,
                 peso_size=None) -> dict | None:
    """I fattori con cui la size di QUESTO trade e' stata decisa (26 set 2026),
    in un dizionario JSON-safe: moltiplicatore di rischio e di leva
    dell'allocazione (dentro la nota: convinzione, peso imparato,
    calibrazione/trust, FRENO per deriva, serie o pool), il tilt del sentiment,
    il fattore esplorativa, il fattore declassata e il `peso_size` del
    pavimento della panchina (26 set 2026, passo 2 e 4: None = sopra soglia),
    il size_multiplier finale della decisione e le note del risk manager (cosa
    ha limitato cosa). Senza, «perche' era cosi' piccolo?» non aveva risposta.
    Puro e fail-open: None se qualcosa non e' leggibile."""
    try:
        return {
            "risk_mult": round(float(rmult), 4),
            "lev_mult": round(float(lmult), 4),
            "alloc_note": str(alloc_note or "")[:300],
            "tilt_sentiment": (round(float(tilt_sentiment), 4)
                               if tilt_sentiment is not None else None),
            "esplorativa": round(float(f_esplorativa), 4),
            "declassata": round(float(f_declassata), 4),
            "peso_size": (round(float(peso_size), 4) if peso_size is not None else None),
            "size_multiplier": round(float(getattr(decision, "size_multiplier", 1.0)), 4),
            "confidence": (float(decision.confidence)
                           if getattr(decision, "confidence", None) is not None else None),
            "adjusted_confidence": getattr(decision, "adjusted_confidence", None),
            "risk_per_trade": (round(float(params.risk_per_trade), 6)
                               if getattr(params, "risk_per_trade", None) is not None else None),
            "capped_by_position_limit": bool(getattr(params, "capped_by_position_limit", False)),
            "risk_notes": [str(n)[:200] for n in (getattr(params, "notes", None) or [])][:10],
        }
    except Exception:  # noqa: BLE001
        return None


def portafoglio_ingresso(executor, circuit_breakers, direction) -> dict | None:
    """Com'e' il portafoglio nell'istante dell'apertura (26 set 2026): quante
    posizioni aperte, quanto rischio effettivo gia' impegnato (somma dei
    risk_effective_pct), quante nello stesso verso, e il PnL del giorno dai
    circuit breaker. Ogni voce e' None se non leggibile (fail-open): un trade
    aperto da solo e uno aperto come quinto nello stesso verso non sono lo
    stesso trade, e finora non si distinguevano."""
    out = {"posizioni_aperte": None, "rischio_aperto_pct": None,
           "stessa_direzione": None, "pnl_giorno": None}
    try:
        posizioni = list(getattr(executor, "open_positions", {}).values())
        out["posizioni_aperte"] = len(posizioni)
        out["rischio_aperto_pct"] = round(sum(
            float(getattr(p, "risk_effective_pct", 0.0) or 0.0) for p in posizioni), 6)
        out["stessa_direzione"] = sum(
            1 for p in posizioni if getattr(p, "direction", None) == direction)
    except Exception:  # noqa: BLE001
        pass
    try:
        _pnl = getattr(circuit_breakers, "day_pnl_pct", None) if circuit_breakers is not None else None
        out["pnl_giorno"] = round(float(_pnl), 6) if _pnl is not None else None
    except Exception:  # noqa: BLE001
        pass
    return out


def chiavi_aperte(opened: list, aperte: list | None) -> tuple[list[str], list[str]]:
    """(["SIM|strategia", ...], [id, ...]) di cio' che il ciclo ha davvero aperto
    (26 set 2026). Con `aperte` (posizioni) e' la lista vera; senza (chiamate
    legacy) si ricade sulle decisioni, come prima."""
    if aperte is not None:
        keys = [f"{p.symbol}|{p.strategy}" for p in aperte]
        ids = [str(getattr(p, "position_id", "") or "") for p in aperte]
        return keys, ids
    return [f"{d.asset}|{d.strategy}" for d in (opened or [])], []


def _primo_ingresso(trades: list[dict]) -> float | None:
    """Epoch del PRIMO ingresso fra i trade chiusi (entry_time ISO, altrimenti
    exit_ts meno la durata, altrimenti exit_ts); None senza trade leggibili."""
    out = []
    for t in trades or []:
        ts = None
        v = t.get("entry_time")
        if v:
            try:
                ts = datetime.fromisoformat(str(v).replace("Z", "+00:00")).timestamp()
            except (TypeError, ValueError):
                ts = None
        if ts is None and t.get("exit_ts") is not None:
            try:
                ts = float(t["exit_ts"]) - float(t.get("duration_seconds") or 0)
            except (TypeError, ValueError):
                ts = None
        if ts is not None:
            out.append(ts)
    return min(out) if out else None


#: ogni quanti secondi, AL MASSIMO, il loop chiede al registro se il gate lo ha
#: riscritto (26 set 2026): dichiarato qui, non tarato. Il loop gira ogni 30 s;
#: la domanda costa una lettura di un solo campo (`registro_cambiato`), quindi
#: 60 s e' un compromesso fra «entro un minuto dalla scrittura» e non chiedere
#: due volte la stessa cosa nello stesso minuto. La ricarica oraria resta la rete.
REGISTRO_CHECK_S = 60.0


def fattore_size_declassata(decision, adaptation) -> tuple[float, bool]:
    """(moltiplicatore, e' declassata) per una decisione (26 set 2026, passo 2):
    DECLASSATA_SIZE_MULT se il gate ha declassato la coppia validata
    (`adaptation.is_declassata`), 1 altrimenti. Un'esplorativa non e' mai
    declassata (non e' validata). Funzione di modulo, non metodo, per la stessa
    ragione di `fattori_size`: i TradingBot finti dei test non devono
    conoscerla. Fail-open in ogni direzione: interruttore spento, adattamento
    senza il metodo, errore -> size piena."""
    if not settings.DECLASSATE_ENABLED or getattr(decision, "esplorativa", False):
        return 1.0, False
    fn = getattr(adaptation, "is_declassata", None)
    try:
        dec = bool(fn(decision.asset, decision.strategy)) if callable(fn) else False
    except Exception:  # noqa: BLE001
        dec = False
    if not dec:
        return 1.0, False
    return max(0.0, min(1.0, float(settings.DECLASSATA_SIZE_MULT))), True


def contesto_btc(btc_snap) -> float | None:
    """`market_up` dallo snapshot di BTC dell'ultimo refresh_regime, con la
    STESSA regola di `feats_ingresso` del gate (EMA veloce sopra la lenta a 1
    ora -> 1.0, sotto -> 0.0): serve al FRENO PER GRUPPO (26 set 2026) per
    trovare il pool direzione x contesto della decisione. None se lo snapshot
    o gli indicatori a 1h mancano: il pool resta muto, non si inventa."""
    try:
        m = btc_snap.ind("1h") if btc_snap is not None else None
        if m is None or m.ema_fast is None or m.ema_slow is None:
            return None
        return 1.0 if float(m.ema_fast) > float(m.ema_slow) else 0.0
    except Exception:  # noqa: BLE001
        return None


def variabili_ingresso(btc_snap, asset, params, sparams: dict, tf: str, now: float):
    """Le 10 variabili d'ingresso del selettore (`feats_ingresso` del gate) sullo
    snapshot vivo della coin e su quello di BTC dell'ultimo refresh_regime:
    servono all'ombra del selettore E alla memoria del trade (25 set 2026).
    None se non calcolabili; mai un'eccezione."""
    try:
        from backtesting.engine import feats_ingresso   # pigro: pesante
        ora = datetime.fromtimestamp(now, tz=timezone.utc).hour
        return feats_ingresso(asset, tf, float(asset.price), float(params.stop_price),
                              types.SimpleNamespace(params=sparams or None),
                              btc_snap, hour=ora)
    except Exception:  # noqa: BLE001
        return None


# --------------------------------------------------------------------------- #
# LA CATTURA DEI DATI MANCANTI (1 ott 2026, bot/learning/cattura.py)           #
# --------------------------------------------------------------------------- #
# Funzioni di modulo, non metodi, per la stessa ragione di `fattori_size`: i
# TradingBot finti dei test non devono conoscerle. Tutte SOLO misura e
# FAIL-OPEN: nessuna puo' fermare il ciclo, aprire o chiudere qualcosa.
def pubblica_versione(bot) -> None:
    """VERSIONE E IMPOSTAZIONI IN VIGORE. A ogni avvio: il commit (git,
    fail-open), l'impronta delle impostazioni e gli INTERRUTTORI per nome (lista
    scritta a mano in `bot.learning.cattura.INTERRUTTORI`: MAI tutte le
    impostazioni, che contengono le chiavi) in RTDB
    `/avvii_config/{avviato_at intero}`, una scrittura per avvio. Sui trade va
    solo {commit, config_hash}: cosi' un trade si lega alle regole con cui e'
    stato aperto. Non solleva mai."""
    try:
        from bot.learning.cattura import versione_avvio
        v = versione_avvio(float(bot._avviato_at))
        bot._versione = v
        bot.fb.set_rtdb(f"/avvii_config/{int(bot._avviato_at)}", v)
        print(f"[main] versione dell'avvio: commit {v.get('commit')}, config {v.get('config_hash')}")
    except Exception as exc:  # noqa: BLE001
        print(f"[main] versione dell'avvio non registrata: {exc}")


def versione_trade(bot) -> dict | None:
    """{commit, config_hash} dell'avvio, per la posizione (None se manca)."""
    v = getattr(bot, "_versione", None)
    if not isinstance(v, dict):
        return None
    return {"commit": v.get("commit"), "config_hash": v.get("config_hash")}


def promessa_della_decisione(adaptation, decision) -> dict | None:
    """La promessa del registro per la coppia della decisione, da cio' che
    l'adattamento ha gia' in RAM (`promessa_per`). None se non c'e' o se
    l'adattamento non la sa dire (i finti dei test). Mai un'eccezione."""
    try:
        fn = getattr(adaptation, "promessa_per", None)
        return fn(decision.asset, decision.strategy) if callable(fn) else None
    except Exception:  # noqa: BLE001
        return None


def conta_giorno(bot, chiave: str, n: float = 1, now: float | None = None) -> None:
    """Somma `n` al contatore `chiave` del giorno italiano di `now` (riga
    `giorni/{data}`). Solo RAM, tiene gli ultimi 3 giorni. Fail-open."""
    try:
        from bot.core.tempo import giorno_locale
        from bot.learning.cattura import conti_vuoti
        now = time.time() if now is None else now
        g = giorno_locale(now)
        conti = getattr(bot, "_conti_giorno", None)
        if not isinstance(conti, dict):
            conti = {}
            bot._conti_giorno = conti
        c = conti.get(g)
        if c is None:
            c = conti[g] = conti_vuoti()
            c["dal"] = float(now)
            for vecchio in sorted(conti)[:-3]:
                conti.pop(vecchio, None)
        c[chiave] = c.get(chiave, 0) + n
    except Exception:  # noqa: BLE001
        pass


def conta_ciclo(bot, decisioni: int, aperti: int, now: float) -> None:
    """I contatori del giorno per un ciclo di decisione: decisioni
    dell'orchestratore, posizioni aperte, rifiuti del ciclo (quelli
    dell'orchestratore e di `_try_open`, lo stesso contatore di
    /decision_status) e scarti silenziosi. Solo RAM, fail-open."""
    try:
        conta_giorno(bot, "decisioni", int(decisioni), now)
        conta_giorno(bot, "aperti", int(aperti), now)
        orch = getattr(bot, "orchestrator", None)
        rif = getattr(orch, "rifiuti_ciclo", None)
        if callable(rif):
            conta_giorno(bot, "rifiutati", sum(int(r.get("n") or 0) for r in rif()), now)
        sil = getattr(orch, "scarti_silenziosi_ciclo", None)
        if callable(sil):
            conta_giorno(bot, "scarti_silenziosi", sum(int(r.get("n") or 0) for r in sil()), now)
    except Exception:  # noqa: BLE001
        pass


def scrivi_riga_del_giorno(bot, dati: dict, trades: list, now: float) -> None:
    """UNA RIGA AL GIORNO, PER SEMPRE. Alla prima pubblicazione del controllo
    di ogni giorno italiano si scrive la riga del giorno PRIMA in Firestore
    `giorni/{YYYY-MM-DD}` (una scrittura al giorno, nessuna lettura Firestore:
    i `dati` sono quelli appena letti per il controllo, i contatori sono in
    RAM; al primo tentativo del processo si guarda una foglia RTDB per non
    riscrivere dopo un riavvio). A differenza della foto del learning su RTDB
    (cancellata dopo 35 giorni) questa non scade. Non solleva mai."""
    try:
        from bot.core.tempo import giorno_locale, inizio_giorno_locale
        from bot.learning.cattura import riga_giorno, scrivi_riga_giorno
        stato = getattr(bot, "_riga_giorno", None)
        if not isinstance(stato, dict):
            stato = {"giorno": None, "verificato": False}
        ieri = giorno_locale(inizio_giorno_locale(now) - 1.0)
        if stato.get("giorno") == ieri:
            return
        conti = getattr(bot, "_conti_giorno", None)
        riga = riga_giorno(ieri, dati, (conti if isinstance(conti, dict) else {}).get(ieri), now,
                           float(getattr(bot, "_decision_interval_s", 0) or 0),
                           versione=getattr(bot, "_versione", None), trades=trades)
        ok, verificato = scrivi_riga_giorno(bot.fb, ieri, riga, bool(stato.get("verificato")))
        stato["verificato"] = verificato
        if ok:
            stato["giorno"] = ieri
            print(f"[giorni] riga del {ieri}: cicli {riga.get('cicli')}/{riga.get('cicli_attesi')}, "
                  f"aperti {riga.get('aperti')}, rifiutati {riga.get('rifiutati')}, "
                  f"riavvii {riga.get('riavvii')}")
        bot._riga_giorno = stato
    except Exception as exc:  # noqa: BLE001
        print(f"[giorni] riga del giorno saltata: {exc}")


class TradingBot:
    def __init__(self) -> None:
        self.fb = get_firebase()
        self.price = PriceAgent()
        # il paper di F5 (docs/backlog.md, P16): un portafoglio suo, acceso solo dal file ops/paper_f5_acceso,
        # fuori dal kill switch del vecchio paper; non manda ordini veri
        self.paper_f5 = PaperF5(self.fb)
        # G1, F5 decisa ogni giorno (research/programma7/PRIMA.md): interruttore suo, ops/paper_g1_acceso
        self.paper_g1 = PaperG1(self.fb)
        # G11, G1 con il funding fresco, accanto a G1 per il confronto (richiesta del proprietario del 23 ottobre)
        self.paper_g11 = PaperG11(self.fb)
        # G1N, G1 neutra al mercato (prova 88): nel paper dal 25 ottobre a confronto con G1; per i soldi veri resta G1 (REVISIONE_G1N.md)
        self.paper_g1n = PaperG1N(self.fb)
        # G1 con la tendenza dei 20 giorni di ogni moneta (prova 275), pieno e a meta' peso: nel paper accanto a G1 per decisione del
        # proprietario del 19 dicembre 2026; solo un confronto, partono dalla decisione di G1 e non comandano nessun conto
        self.paper_g1t = PaperG1T(self.fb)
        self.paper_g1tm = PaperG1TM(self.fb)
        self.paper_g1t.fonte = self.paper_g1
        self.paper_g1tm.fonte = self.paper_g1
        # F5 con la tendenza dei 20 giorni (prova 278, revisione PASS tecnico): nel paper accanto a F5, parte dalla sua decisione del lunedi'
        self.paper_f5t = PaperF5T(self.fb)
        self.paper_f5t.fonte = self.paper_f5
        # F5 con la tendenza e il tetto del 30% per moneta (prova 282, revisione PASS tecnico): nel paper accanto, dalla decisione di F5
        self.paper_f5tc = PaperF5TC(self.fb)
        self.paper_f5tc.fonte = self.paper_f5
        # lo stesso con il tetto del 50% (prova 282, variante B), accanto, per confrontare i due tetti in avanti
        self.paper_f5tb = PaperF5TB(self.fb)
        self.paper_f5tb.fonte = self.paper_f5
        # e con la tendenza solo sulle monete comprate (prova 302, revisione PASS tecnico)
        self.paper_f5tl = PaperF5TL(self.fb)
        self.paper_f5tl.fonte = self.paper_f5
        # G1 con ordini veri sul conto demo di Binance (Binance Demo Trading): interruttore ops/demo_binance_acceso, chiavi del
        # conto demo nel .env; parla solo con demo-fapi.binance.com
        self.demo_g1 = DemoG1(self.fb)
        # F5 con la tendenza e il tetto (il paper F5TC qui sopra) con ordini veri sul SECONDO conto demo di Binance (richiesta del
        # proprietario del 20 dicembre 2026): interruttore ops/demo_binance_2_acceso, chiavi BINANCE_DEMO2_API_KEY e
        # BINANCE_DEMO2_API_SECRET nell'ambiente del bot; parla solo con demo-fapi.binance.com; ramo, file e comandi suoi
        # (bot/portafoglio/demo_binance_2.py)
        self.demo_f5tc = DemoF5TC(self.fb)
        # un conto paper da 1.000 USDT per ogni strategia, con lo stesso codice dei due demo contro una borsa finta (il proprietario, 27 dicembre
        # 2026: «basta terzi conti demo»): nessuna chiave e nessun ordine fuori dalla macchina. Dal 28 dicembre lavorano con i dati del mercato vero
        # (interruttore ops/paper_mercato_acceso); G1 e F5 con la tendenza hanno anche un gemello sui dati del demo (ops/paper_come_demo_acceso)
        mercato_vero = crea_mercato_vero()
        self.conti_paper = crea_conti_paper(self.fb, mercato_vero)
        # gli ordini d'acquisto in attesa molto sotto il prezzo (prova 305, revisione PASS tecnico): due conti paper con la borsa finta e i
        # prezzi pubblici del mercato vero; nessuna chiave e nessun ordine fuori dalla macchina; interruttore ops/paper_rete_acceso
        self.reti = crea_reti(self.fb, mercato_vero)
        # vendere le monete appena entrate nella lista di tendenza, coperte da altre dieci (prova 339, revisione PASS, sì del proprietario del 31 dicembre 2026):
        # conto paper da 1.000 USDT con la borsa finta e i prezzi pubblici del mercato vero; interruttore ops/paper_tendenza_acceso
        # importata qui: legge due file della ricerca, e se uno non si carica il bot e i demo partono lo stesso (C515)
        try:
            from bot.portafoglio.paper_tendenza import crea_tendenza
            self.tendenza = crea_tendenza(self.fb, mercato_vero)
        except Exception as exc:  # noqa: BLE001
            self.tendenza = None
            print(f"[paper_mercato/tendenza] conto non creato: {type(exc).__name__}: {str(exc)[:200]}")
        # comprare le monete che crollano da sole, con un ordine lontano che segue il Bitcoin (prova 348, passa il 2021-2024, la revisione e il 2025-2026; 1° gennaio 2027): conto paper da 1.000 USDT calcolato
        # sulle candele finite del mercato vero, solo letture pubbliche; interruttore ops/paper_crolli_acceso
        try:
            from bot.portafoglio.paper_crolli import crea_crolli
            self.crolli = crea_crolli(self.fb, mercato_vero)
        except Exception as exc:  # noqa: BLE001
            self.crolli = None
            print(f"[paper_mercato/crolli] conto non creato: {type(exc).__name__}: {str(exc)[:200]}")
        # G1 sul conto vero di Binance (fase 2 del piano, docs/conto_vero.md): NASCE SPENTO. Ordini veri solo con l'interruttore
        # ops/conto_vero_acceso, DRY_RUN falso, il codice della versione approvata dal proprietario su Firebase (dalla dashboard)
        # e il capitale letto dal saldo USDT dei future, al massimo 1.000 USDT (3 dicembre 2026; prima 300); parla solo
        # con fapi.binance.com. Creato senza poter fermare il bot (problema 71): se la creazione fallisce, demo e paper partono lo
        # stesso e si riprova a ogni giro
        self.conto_vero = crea_conto_vero(self.fb)
        # il segnale di vita per la guardia della macchina e per il servizio esterno (25 dicembre 2026, C456)
        self.segnale_di_vita = SegnaleDiVita(settings.SEGNALE_DI_VITA_URL)
        # e il paper di N3 ed E4 (le strategie a eventi): interruttore suo, ops/paper_eventi_acceso
        self.paper_eventi = PaperEventi(self.fb)
        # stream dei trade in tempo reale: da' al paper la SEQUENZA dei prezzi, non
        # solo gli estremi aggregati di una candela. Degradazione automatica su REST.
        self.stream = PriceStream() if settings.EXEC_PRICE_STREAM_ENABLED else None
        # range della finestra rigiocata per ultima (rete di sicurezza post-replay)
        self._last_path_range: tuple[float | None, float | None] = (None, None)
        self.onchain = OnChainAgent()
        self.sentiment = SentimentAgent()
        self.scanner = MarketScanner(self.price, self.sentiment)
        self.regime_detector = RegimeDetector()
        self.adaptation = AdaptationEngine(self.fb)
        self.orchestrator = Orchestrator(self.adaptation)
        self.orchestrator.fb = self.fb   # ombra dei rifiuti (26 set 2026, J6): registra i segnali scartati
        self.circuit_breakers = CircuitBreakers.from_dict(self.fb.get_rtdb("/risk_state"))
        self.risk = RiskManager(self.circuit_breakers)
        # guard di correlazione: era codice MORTO (0 import) fino all'audit del 04/08
        self.corr_guard = CorrelationGuard()
        self._price_cache: dict[str, tuple[float, list]] = {}   # symbol -> (ts, closes)
        self.executor = ExecutionEngine(self.fb)
        self.logger = TradeLogger(self.fb)
        self.notifier = TelegramNotifier()
        # RICONCILIAZIONE: il thread RILEVA (deve funzionare anche se questo loop e'
        # bloccato, che e' proprio quando serve di piu'); le AZIONI le applica il
        # loop, perche' mutare le posizioni da un thread mentre il loop le itera
        # introdurrebbe una race — un secondo modo di divergere dalla realta'
        # proprio nel componente che deve impedirlo. Inerte in DRY_RUN.
        self.reconciler = Reconciler(self._exchange_state, self._internal_state,
                                     notifier=self.notifier, firebase=self.fb)

        self.selected: dict = {}        # symbol -> AssetSnapshot
        self.regime = None
        # confidenza dell'ULTIMA classificazione di regime: viaggia su ogni trade
        # per poter misurare, piu' avanti, se predice davvero l'esito. Finche' non
        # e' dimostrato, non tocca size ne' leva.
        self.regime_confidence: float | None = None
        self.last_scan = 0.0
        self.last_regime = 0.0
        self.last_decision = 0.0
        self.last_adapt_reload = 0.0
        self.last_trailing_eval = 0.0
        self.last_weight_refresh = 0.0
        self.last_orario = 0.0          # orologio del ramo orario (controllo), mai azzerato dalle chiusure
        # True se in QUESTO ciclo si e' chiuso un trade DETERMINATO dalla strategia
        # (SL/TP/trailing/time): fa ricalcolare i pesi SUBITO (learning event-driven).
        self._closed_this_cycle = False
        # intervallo tra decisioni = durata del timeframe unico (es. 1h -> 3600s).
        # Cosi' l'orchestratore agisce a OGNI candela chiusa del timeframe validato.
        _tf_secs = {"1m": 60, "5m": 300, "15m": 900, "30m": 1800, "1h": 3600, "4h": 14400}
        self._decision_interval_s = _tf_secs.get(settings.ORCHESTRATOR_TIMEFRAME, 3600)
        # ultima lettura dell'ombra: serve al veto (passo 2). Resta None finche'
        # l'ombra non ha risposto, e in quel caso il veto non puo' scattare.
        self._last_shadow: dict | None = None
        # IL SELETTORE IN OMBRA (25 set 2026, docs/disegno_cervello.md punto 2,
        # passo 2). `_selettore` e' `selector/current` letto da Firestore (modello
        # + soglia), ricaricato ogni ora con il registro; `_btc_snap` e' lo
        # snapshot di BTC dell'ultimo refresh_regime, riusato come contesto di
        # mercato (`market_up`) con la STESSA funzione delle variabili del gate.
        # Il selettore qui NON decide: annota p su ogni apertura e basta.
        # `_selettore_avviso_at`: un errore dell'ombra si stampa al massimo una
        # volta l'ora, per non riempire il log di una cosa che non cambia nulla.
        self._selettore: dict | None = None
        self._btc_snap = None
        self._selettore_avviso_at = 0.0
        # istante in cui lo stream si e' ripreso da un buco (None = niente attesa)
        self._stream_recovered_at: float | None = None
        self._coin_cooldown: dict[str, float] = {}    # symbol -> epoch in cooldown
        self._strat_streak: dict[str, int] = {}       # strategia -> stop consecutivi
        self._strat_cooldown: dict[str, float] = {}   # strategia -> epoch in panchina
        # IL CONTROLLO ORARIO (25 set 2026, docs/controllo_schema.md): quando e'
        # stato pubblicato l'ultimo `dashboard/controllo` (guard >= 3300 s: una
        # volta l'ora, mai a ogni trade), l'istante di avvio del processo (figlio
        # /bot_status/avviato_at + anello /avvii) e gli istanti dei cicli finiti
        # in errore (contatore /bot_status/errori_ciclo_1h). Il registro letto
        # da `_publish_drift` si tiene da parte per non rileggerlo un'ora dopo.
        self._last_controllo_at = 0.0
        self._avviato_at = time.time()
        self._errori_ciclo: list[float] = []
        self._registro_cache: dict | None = None
        # LA FOTO DEL GIORNO DEL LEARNING (29 set 2026, `foto_learning_giorno`):
        # il giorno italiano gia' fotografato e se al riavvio si e' gia' guardato
        # su RTDB (None = mai guardato: una lettura di una foglia, poi solo RAM)
        self._foto_learning: dict | None = None
        # LA RICARICA ALLA SCRITTURA (26 set 2026): quando e' stata fatta l'ultima
        # domanda «il registro e' cambiato?» (al massimo ogni REGISTRO_CHECK_S) e
        # se, dopo una ricarica, va riletto una volta ancora il documento delle
        # spec (vedi _ricarica_registro_se_cambiato)
        self._registro_check_at = 0.0
        self._registro_rileggi_spec = False
        # quando e' girata l'ultima passata giornaliera degli scaduti (28 set 2026)
        self._scaduti_at = 0.0
        # IL BENCHMARK BTC DAL PRIMO GIORNO DEL PAPER (28 set 2026): l'ultimo
        # tentativo di scrivere /account/btc_inizio (al massimo uno l'ora) e se
        # e' gia' scritto (da quel momento non si rilegge piu' nulla)
        self._btc_inizio_tentato_at = 0.0
        self._btc_inizio_fatto = False
        # LA CATTURA DEI DATI MANCANTI (1 ott 2026, bot/learning/cattura.py).
        # `_versione`: {commit, config_hash, interruttori} di QUESTO avvio,
        # calcolata in `_publish_avvio`; sul trade va solo {commit, config_hash}.
        # `_conti_giorno`: i contatori del giorno italiano in RAM (cicli,
        # decisioni, aperti, rifiutati, scarti silenziosi, secondi di stream
        # giu'), da cui la riga `giorni/{data}`; `_riga_giorno`: l'ultimo
        # giorno scritto e se la foglia RTDB e' gia' stata guardata.
        self._versione: dict | None = None
        self._conti_giorno: dict[str, dict] = {}
        self._riga_giorno: dict = {"giorno": None, "verificato": False}
        # L'EMERGENZA ANNUNCIATA UNA VOLTA (audit del 26 novembre 2026, salute-3): `_emergency_close` manda il Telegram e scrive su
        # Firebase solo se chiude qualcosa o se l'emergenza e' nuova (un pulsante STOP premuto: `/commands/kill_switch` vero, letto
        # da `bot_state`; oppure uno stato che passa a EMERGENCY mentre il bot gira). All'avvio un'emergenza gia' scritta non e'
        # nuova: e' stata annunciata quando e' successa.
        self._emergenza_annunciata = True
        self._kill_switch_letto = False
        # IL VECCHIO SISTEMA FERMO (audit del 26 novembre 2026, salute-4): l'ultimo stato stampato nel log (None = mai) e l'orologio
        # del suo ramo orario (il contatore delle letture Firestore e lo stato «running» quando il vecchio sistema e' fermo)
        self._vecchio_fermo_stampato: bool | None = None
        self._orario_vecchio_fermo_at = 0.0

    # ------------------------------------------------------------------ #
    def read_user_risk(self) -> RiskSettings:
        """Rilegge i parametri regolabili da Firebase PRIMA di ogni nuovo trade."""
        doc = self.fb.get_doc("user_risk_settings", "current", **kw_chi(self.fb, "rischio"))
        if not doc:
            return RiskSettings(leverage=settings.DEFAULT_LEVERAGE,
                                risk_per_trade=settings.DEFAULT_RISK_PER_TRADE)
        try:
            return RiskSettings(**doc)
        except Exception:  # noqa: BLE001
            return RiskSettings()

    def account_equity(self) -> float:
        """Equity corrente. In DRY_RUN usa un valore di paper (o da Firebase)."""
        eq = self.fb.get_rtdb("/account/equity")
        return float(eq) if eq else 1000.0

    def _used_margin(self) -> float:
        """Margine bloccato dalle posizioni aperte = somma(notional_RESIDUO/leva).
        Usa la quantita' RESIDUA: come Binance, quando una fetta (TP parziale) si
        chiude il suo margine si LIBERA subito e torna disponibile per nuovi trade."""
        usato = sum(p.remaining_qty * p.entry_price / max(p.leverage, 1.0)
                    for p in self.executor.open_positions.values())
        # e il margine che un ordine limite in attesa riserva (13 ott 2026),
        # come su Binance per un ordine appoggiato sul libro
        usato += sum(o.pos.quantity * o.prezzo / max(o.pos.leverage, 1.0)
                     for o in getattr(self.executor, "ordini_limite", {}).values())
        return usato

    def _price_series(self, symbol: str, max_age_s: float = 1800.0) -> list:
        """Chiusure orarie recenti per la correlazione, con cache breve.

        Senza cache servirebbero N+1 chiamate a ogni decisione; con le posizioni
        aperte che cambiano di rado, mezz'ora di validita' e' abbondante."""
        now = time.time()
        hit = self._price_cache.get(symbol)
        if hit and now - hit[0] < max_age_s:
            return hit[1]
        try:
            candles = self.price.get_candles(symbol, "1h",
                                             limit=settings.CORRELATION_LOOKBACK_BARS)
        except Exception:  # noqa: BLE001
            return []
        closes = [c.close for c in candles]
        self._price_cache[symbol] = (now, closes)
        return closes

    def _correlation_blocks(self, symbol: str) -> str | None:
        """Motivo del blocco se aprire `symbol` creerebbe un grappolo di posizioni
        correlate, altrimenti None. FAIL-OPEN: senza storico non blocca nulla."""
        if not settings.CORRELATION_GUARD_ENABLED or not self.executor.open_positions:
            return None
        cand = self._price_series(symbol)
        if len(cand) < 3:
            return None
        opens = {sym: self._price_series(sym)
                 for sym in self.executor.open_positions if sym != symbol}
        opens = {k: v for k, v in opens.items() if len(v) >= 3}
        if not opens:
            return None
        ok, reason = self.corr_guard.can_open(symbol, cand, opens)
        return None if ok else reason

    def _directional_risk_blocks(self, direction, add_risk: float) -> str | None:
        """Motivo del blocco se il rischio nello STESSO verso supererebbe il tetto.

        Il cap sul NUMERO di posizioni non protegge: 5 long correlati rischiano
        quanto un unico trade con size 5x. Qui si somma il rischio vero di ognuna
        (distanza dallo stop ORIGINALE x quantita' residua)."""
        cap = settings.MAX_DIRECTIONAL_RISK_PCT
        if cap <= 0:
            return None
        eq = self.account_equity()
        if eq <= 0:
            return None
        same = sum(abs(p.entry_price - (p.orig_stop or p.stop_price)) * p.remaining_qty
                   for p in self.executor.open_positions.values()
                   if p.direction == direction)
        # e gli ordini limite in attesa nello stesso verso (13 ott 2026): se si
        # riempiono diventano rischio, quindi contano gia' adesso
        same += sum(abs(o.prezzo - (o.pos.orig_stop or o.pos.stop_price)) * o.pos.quantity
                    for o in getattr(self.executor, "ordini_limite", {}).values()
                    if o.pos.direction == direction)
        total = (same + max(0.0, add_risk)) / eq
        if total > cap:
            return (f"rischio direzionale {total*100:.1f}% > tetto {cap*100:.1f}% "
                    f"({direction.value}: gia' {same/eq*100:.1f}% impegnato)")
        return None

    def _sync_stream_symbols(self) -> None:
        """Tiene lo stream iscritto ESATTAMENTE ai simboli con posizioni aperte."""
        if self.stream is None:
            return
        try:
            # anche i simboli con un ordine limite in attesa (13 ott 2026): il
            # riempimento si giudica sul range dello stream
            self.stream.set_symbols(set(self.executor.open_positions)
                                    | set(getattr(self.executor, "ordini_limite", {})))
        except Exception as exc:  # noqa: BLE001
            print(f"[main] sync stream simboli fallito: {exc}")

    def _price_path(self, symbol: str, pos) -> list[float]:
        """Sequenza ORDINATA dei prezzi dall'ultima lettura, dallo stream.

        E' cio' che permette al paper di cogliere OGNI variazione nell'ordine in cui e'
        avvenuta, invece di schiacciarla in un massimo/minimo. Vuota se lo stream non
        c'e'/non e' sano o se il replay e' disattivato -> il chiamante usa il range
        aggregato delle candele. Memorizza anche il range della stessa finestra
        (`_last_path_range`) da usare come rete di sicurezza dopo il replay."""
        self._last_path_range = (None, None)
        if not (settings.EXEC_WICK_FILLS_ENABLED and settings.EXEC_PATH_REPLAY_ENABLED):
            return []
        if self.stream is None or not self.stream.is_healthy():
            return []
        path, hi, lo, truncated = self.stream.take(symbol)
        if hi is None:
            return []
        self._last_path_range = (hi, lo)
        if truncated:
            print(f"[main] percorso {symbol} troncato al tetto di punti: "
                  f"la coda e' coperta solo dagli estremi")
        return path

    def _wick_range(self, symbol: str, pos) -> tuple[float | None, float | None]:
        """Estremi (high/low) toccati dal prezzo da quando l'abbiamo guardato l'ultima volta.

        Serve per la PARITA' con il GATE, che riempie TP/SL quando l'OMBRA tocca il
        livello: il bot campiona ogni ~30s e da solo non vedrebbe i movimenti tra due
        letture. E' anche il comportamento del Binance REALE, dove gli ordini TP/SL
        restano appoggiati sul book ed è l'ombra a eseguirli.

        Due fonti, in ordine di qualita':
          1. STREAM WebSocket — vede ogni singolo trade, e il range e' esattamente la
             finestra [tick precedente, ora]. E' la fonte che risolve anche l'ORDINE
             dei prezzi dentro il minuto.
          2. candele 1m via REST — vede gli estremi ma non il loro ordine. Ripiego se
             lo stream non e' sano. Scarta le candele APERTE PRIMA dell'ingresso: il
             prezzo di prima che entrassimo non puo' riempire i nostri TP.

        (None, None) se non ci sono dati -> l'executor ricade sul solo mark price."""
        if not settings.EXEC_WICK_FILLS_ENABLED:
            return None, None
        # 1) stream in tempo reale: e' la fonte MIGLIORE (vede ogni trade, e il range
        # e' esattamente la finestra dal tick precedente a ora). take_range azzera,
        # quindi nessuna sovrapposizione tra tick.
        if self.stream is not None and self.stream.is_healthy():
            hi, lo = self.stream.take_range(symbol)
            if hi is not None:
                return hi, lo
        # 2) ripiego: candele 1m via REST (vede gli estremi, non il loro ordine)
        try:
            candles = self.price.get_candles(
                symbol, "1m", limit=max(2, settings.EXEC_WICK_LOOKBACK_1M))
        except Exception:  # noqa: BLE001
            return None, None
        fresh = [c for c in candles if c.open_time >= pos.entry_time]
        if not fresh:
            return None, None
        return max(c.high for c in fresh), min(c.low for c in fresh)

    def _settle_realized(self) -> None:
        """Accredita all'equity i PnL realizzati (fette scale-out + chiusure) accumulati
        dall'executor in questo tick — come Binance, ogni fill realizza sul saldo."""
        for delta in self.executor.pop_realized():
            self.apply_realized_pnl(delta)

    def reconcile_equity(self) -> float:
        """All'avvio ricalcola l'equity dalla fonte di verità (i trade chiusi):
        equity = capitale iniziale + somma di TUTTI i PnL realizzati. Così è
        sempre coerente coi trade chiusi (anche quelli chiusi prima di questa
        logica) e si auto-corregge dopo ogni riavvio."""
        base = self.fb.get_rtdb("/account/starting_equity")
        if base:
            base = float(base)
        else:
            # (25 set 2026) il capitale iniziale finiva su RTDB solo con
            # `scripts/reset_paper.py`: senza, il controllo orario non sapeva da
            # dove partisse il rendimento e doveva dire «default 1000». Si scrive
            # UNA volta e mai piu': e' la base con cui l'equity torna.
            base = 1000.0
            self.fb.set_rtdb("/account/starting_equity", base)
        trades = self.logger.all_since(0.0)
        realized = sum(float(t.get("pnl", 0.0)) for t in trades)
        # + PnL delle FETTE gia' realizzate su posizioni ANCORA aperte (scale-out):
        # il loro trade non e' ancora loggato, ma il netto e' gia' in equity. Cosi'
        # dopo un restart a meta' trade l'equity resta coerente (nessun salto).
        open_realized = sum(p.realized_net for p in self.executor.open_positions.values())
        eq = base + realized + open_realized
        self.fb.set_rtdb("/account/equity", eq)
        # (25 set 2026) l'inizio del paper, scritto UNA volta: il primo ingresso
        # fra i trade chiusi, o adesso se il paper non ha ancora un trade.
        if not self.fb.get_rtdb("/account/paper_started_at"):
            self.fb.set_rtdb("/account/paper_started_at", _primo_ingresso(trades) or time.time())
        print(f"[main] equity riconciliata: {eq:.2f} (base {base:.2f} + realizzato "
              f"{realized:+.2f} + fette aperte {open_realized:+.2f})")
        return eq

    def _log_closed(self, closed) -> None:
        """Registra un trade CHIUSO in modo non perdibile (WAL). Quando arriviamo
        qui la posizione e' gia' stata rimossa da memoria e da /positions: se
        logger.log fallisse (Firestore transitorio) il trade sparirebbe per sempre
        (equity mai piu' riconciliabile). Quindi: 1) record su RTDB /unlogged_trades,
        2) Firestore + equity, 3) cancella il WAL. I resti vengono recuperati da
        _replay_unlogged() all'avvio."""
        wal_path = f"/unlogged_trades/{closed.trade_id}"
        data = closed.model_dump(mode="json")
        try:
            if self.fb.set_rtdb(wal_path, data) is False and self.fb.is_live:
                # il WAL e' finito solo nello specchio in memoria: non sopravvive a
                # un riavvio. Va DETTO, perche' e' esattamente la finestra in cui un
                # trade chiuso puo' sparire, e un silenzio qui la renderebbe invisibile.
                print(f"[main] WAL non durevole per {closed.trade_id} "
                      f"(Firebase muto): il trade e' a rischio fino al log su Firestore")
        except Exception:  # noqa: BLE001
            pass          # WAL best-effort: senza, si procede come prima
        self.logger.log(closed)
        # NB: l'equity NON viene aggiornata qui: il PnL (fette + residuo) e' gia'
        # accreditato via _settle_realized() dagli eventi di realizzo dell'executor,
        # evitando il doppio conteggio con le fette parziali dello scale-out.
        try:
            self.fb.set_rtdb(wal_path, None)
        except Exception:  # noqa: BLE001
            pass

    def _replay_unlogged(self) -> None:
        """Completa i log rimasti a meta' (crash/errore tra chiusura e Firestore).
        Va chiamato PRIMA di reconcile_equity: cosi' l'equity ricalcolata include
        anche i trade recuperati (niente doppio conteggio del PnL)."""
        try:
            pending = self.fb.get_rtdb("/unlogged_trades") or {}
        except Exception:  # noqa: BLE001
            return
        if not isinstance(pending, dict):
            return
        from bot.core.models import ClosedTrade
        for tid, data in list(pending.items()):
            try:
                self.logger.log(ClosedTrade(**data))
                self.fb.set_rtdb(f"/unlogged_trades/{tid}", None)
                print(f"[main] trade {tid} recuperato dal WAL")
            except Exception as exc:  # noqa: BLE001
                print(f"[main] replay WAL {tid} fallito: {exc}")

    def apply_realized_pnl(self, pnl: float) -> float:
        """Aggiorna l'equity col PnL realizzato di un trade chiuso e la persiste.
        Così il sizing dei trade successivi compone (equity sale -> rischio in $
        sale, e viceversa) e la dashboard mostra l'equity vera."""
        new_eq = self.account_equity() + float(pnl)
        self.fb.set_rtdb("/account/equity", new_eq)
        return new_eq

    def bot_state(self) -> BotState:
        """Stato operativo richiesto dalla dashboard, letto a ogni tick.

        La dashboard SCRIVE su Firebase e il bot LEGGE: non c'e' nessun canale
        diretto da tenere aperto, quindi il comando arriva anche se la VPS e' lenta
        o mezza bloccata. Il vecchio flag booleano continua a valere EMERGENCY.

        Dal 27 novembre 2026 (audit del 26 novembre, salute-3) si ricorda anche se il flag booleano era vero (un pulsante STOP
        premuto, da consumare) e, fuori dall'emergenza, che la prossima emergenza sara' nuova (`_emergency_close`).
        """
        grezzo = self.fb.get_rtdb("/commands/bot_state")
        legacy = self.fb.get_rtdb("/commands/kill_switch")
        state = kill_switch.resolve(grezzo, legacy)
        self._kill_switch_letto = bool(legacy)
        if state is not BotState.EMERGENCY:
            self._emergenza_annunciata = False
        return state

    def kill_switch_active(self) -> bool:
        """Compatibilita': True quando lo stato blocca le nuove posizioni."""
        return kill_switch.blocks_new_positions(self.bot_state())

    # ------------------------------------------------------------------ #
    def maybe_scan(self, now: float) -> None:
        if now - self.last_scan < settings.SCAN_INTERVAL_HOURS * 3600 and self.selected:
            return
        print("[main] market scan...")
        # UNIVERSO LIVE = le coin VALIDATE in GATE 1 (le uniche tradabili), non un
        # top-N per volume. Cosi' ogni coppia validata ha la possibilita' di generare
        # un segnale a ogni ciclo, invece di restare invisibile perche' fuori dai piu'
        # liquidi. Il filtro liquidita' dello scanner resta (scarta le illiquide).
        # In bootstrap (registro non ancora caricato) si ricade sullo scan per volume.
        coins = sorted(self.adaptation.validated_coins())
        if coins:
            # le validate non si scartano per volume: hanno gia' battuto i loro costi
            results = self.scanner.scan(symbols=coins, sempre_ammesse=set(coins))
            regime = self.regime or self.refresh_regime(now)
            selected = self.scanner.select_assets(results, regime, top_n=len(results))
        else:
            results = self.scanner.scan()
            regime = self.regime or self.refresh_regime(now)
            selected = self.scanner.select_assets(results, regime)
        self.selected = {r.symbol: r.snapshot for r in selected}
        self._publish_asset_scores(selected)
        self.last_scan = now
        print(f"[main] valutate {len(self.selected)} coin validate "
              f"({len(coins)} nel registro): {list(self.selected.keys())}")

    def _regime_history(self, assessment, now: float) -> dict:
        """Durata del regime e probabilita' di cambio, dalla storia recente.

        Il detector e' senza stato (e deve restarlo: lo usa anche il backtest, dove
        una memoria di processo non avrebbe senso). Durata e stabilita' sono quindi
        una proprieta' del BOT, che le ricava da una finestra scorrevole su RTDB.

        `change_probability` e' una stima grezza e dichiarata tale: la frazione di
        letture recenti che NON concordano con l'etichetta corrente, corretta al
        ribasso quando il regime dura da molto. Non e' una probabilita' calibrata —
        e' un indicatore di instabilita', e come tale va letto.
        """
        keep = 48                                  # ~2 giorni di letture orarie
        hist = self.fb.get_rtdb("/regime_history") or []
        if not isinstance(hist, list):
            hist = []
        hist = [h for h in hist if isinstance(h, dict)][-keep:]
        hist.append({"ts": now, "regime": assessment.primary.value,
                     "confidence": round(assessment.confidence, 3)})
        self.fb.set_rtdb("/regime_history", hist[-keep:])

        cur = assessment.primary.value
        streak = 0
        for h in reversed(hist):
            if h.get("regime") != cur:
                break
            streak += 1
        window = hist[-12:]
        disagree = sum(1 for h in window if h.get("regime") != cur) / max(1, len(window))
        # piu' il regime dura, meno pesa il disaccordo residuo della finestra
        change_p = disagree * (1.0 / (1.0 + streak / 12.0))
        return {"regime_duration_readings": streak,
                "regime_change_probability": round(min(1.0, change_p), 3)}

    def refresh_regime(self, now: float):
        btc = self.price.build_snapshot("BTCUSDT")
        # il contesto di mercato per l'ombra del selettore (25 set 2026): e' lo
        # stesso snapshot da cui nasce il regime, non una seconda lettura
        if btc:
            self._btc_snap = btc
        fng = self.onchain.fear_greed()
        detail: dict = {}
        if btc:
            assessment = self.regime_detector.detect_detailed(btc, fng)
            # l'etichetta resta quella di detect(): detect_detailed la riusa, non la
            # ricalcola, cosi' non puo' divergere da quella che opera nel gate.
            self.regime = assessment.primary
            self.regime_confidence = assessment.confidence
            detail = {**assessment.as_dict(), **self._regime_history(assessment, now)}
        self.last_regime = now
        btc_close = float(btc.price) if (btc and getattr(btc, "price", None)) else None
        self.fb.set_rtdb("/bot_status", {
            "state": "running", "regime": self.regime.value if self.regime else None,
            # lettura RICCA: confidenza, secondario, segnali a favore e contro,
            # durata e instabilita'. Solo osservabilita': non tocca size ne' leva
            # finche' non e' dimostrato che predice l'esito (vedi detect_detailed).
            "regime_detail": detail,
            "dry_run": settings.DRY_RUN, "updated_at": now,
            # SOLO osservabilita' (dashboard Sentiment): il Fear & Greed corrente.
            # Gia' calcolato sopra per il regime; qui e' un semplice output, non
            # influenza alcuna decisione/learning.
            "fear_greed": fng,
            # osservabilita': lo stream prezzi e' vivo? Se False il bot sta usando le
            # candele REST (funziona, ma non risolve l'ORDINE dei prezzi nel minuto).
            "price_stream": (self.stream.is_healthy() if self.stream is not None else False),
            # (25 set 2026, controllo orario) i FIGLI che il loop scrive a parte
            # vanno anche qui: `set` sul nodo lo riscrive intero, e per un attimo
            # il battito spariva (la dashboard vedeva il bot offline). Con
            # `heartbeat: now` nel dict il buco non c'e' piu'; `avviato_at` ed
            # `errori_ciclo_1h` sopravvivono alla riscrittura per lo stesso motivo.
            "heartbeat": now,
            "avviato_at": self._avviato_at,
            "errori_ciclo_1h": self._errori_ciclo_1h(now),
            # la chiusura di BTC: alimenta l'anello /btc_history (200 punti orari)
            # da cui il controllo ricava BTC a 24 h e a 7 giorni senza Binance.
            "btc_close": btc_close,
        })
        if btc_close is not None:
            self._btc_history(btc_close, now)
        return self.regime

    def _btc_history(self, close: float, now: float) -> None:
        """Anello RTDB `/btc_history` di 200 punti `{ts, close}` (uno l'ora, come
        `_regime_history`): e' il benchmark che il controllo orario puo' dare
        senza candele — GitHub non raggiunge Binance, la VPS si'."""
        keep = 200
        try:
            hist = self.fb.get_rtdb("/btc_history") or []
            if not isinstance(hist, list):
                hist = []
            hist = [h for h in hist if isinstance(h, dict)][-(keep - 1):]
            hist.append({"ts": now, "close": float(close)})
            self.fb.set_rtdb("/btc_history", hist[-keep:])
        except Exception as exc:  # noqa: BLE001
            print(f"[main] anello BTC non aggiornato: {exc}")

    def _btc_inizio_paper(self, now: float | None = None) -> None:
        """IL BENCHMARK BTC DAL PRIMO GIORNO DEL PAPER (28 set 2026, chiesto dal
        proprietario): scrive UNA volta in RTDB `/account/btc_inizio = {ts, close}`
        la prima candela 1h di BTCUSDT che APRE a/dopo `/account/paper_started_at`
        (`ts` = la sua apertura, `close` = la sua chiusura). Il controllo orario
        la confronta con l'ultima chiusura di BTC e pubblica «BTC tenuto dal primo
        giorno +X%, noi Y%»: senza, «il paper perde il 7%» non dice se il mercato
        ha fatto meglio o peggio di noi.

        Perche' qui e non nel controllo: il controllo e' puro e gira anche da
        GitHub, che Binance non lo raggiunge; il bot si'. Un valore scritto che
        non corrisponde piu' all'inizio del paper (`ts` fuori da [inizio, inizio
        + 1 h), per esempio dopo un reset) si riscrive. Se fallisce (rete, candela
        non ancora chiusa, inizio del paper non ancora scritto) riprova al massimo
        una volta l'ora. Non solleva mai: e' osservabilita', non trading."""
        now = time.time() if now is None else now
        if getattr(self, "_btc_inizio_fatto", False):
            return
        if now - getattr(self, "_btc_inizio_tentato_at", 0.0) < 3600:
            return
        self._btc_inizio_tentato_at = now
        try:
            inizio = self.fb.get_rtdb("/account/paper_started_at")
            inizio = float(inizio) if inizio else None
            if inizio is None:
                print("[benchmark] inizio del paper non ancora scritto: riprovo fra un'ora")
                return
            gia = self.fb.get_rtdb("/account/btc_inizio")
            if isinstance(gia, dict):
                try:
                    ts, close = float(gia.get("ts")), float(gia.get("close"))
                    if close > 0 and inizio <= ts < inizio + 3600:
                        self._btc_inizio_fatto = True
                        return
                except (TypeError, ValueError):
                    pass
            candele = self.price.get_candles("BTCUSDT", "1h", limit=3,
                                             start_ms=int(inizio * 1000))
            scelta = None
            for c in candele or []:
                apre = epoch_utc(c.open_time)
                if apre >= inizio:
                    scelta = (apre, c)
                    break
            if scelta is None:
                print("[benchmark] nessuna candela BTC 1h dopo l'inizio del paper: riprovo fra un'ora")
                return
            apre, c = scelta
            # la candela deve essere CHIUSA: una chiusura ancora in formazione non
            # e' il prezzo del primo giorno, e scritta una volta resterebbe li'
            if c.close_time is not None and epoch_utc(c.close_time) > now:
                print("[benchmark] la prima candela del paper non e' ancora chiusa: riprovo fra un'ora")
                return
            if not (c.close and float(c.close) > 0):
                return
            valore = {"ts": float(apre), "close": float(c.close)}
            self.fb.set_rtdb("/account/btc_inizio", valore)
            self._btc_inizio_fatto = True
            print(f"[benchmark] BTC all'inizio del paper: {valore['close']:.2f} "
                  f"(candela 1h delle {datetime.fromtimestamp(apre, timezone.utc):%Y-%m-%d %H:%M} UTC)")
        except Exception as exc:  # noqa: BLE001
            print(f"[benchmark] BTC all'inizio del paper non scritto ({exc}): riprovo fra un'ora")

    def _errori_ciclo_1h(self, now: float | None = None) -> int:
        """Quanti cicli sono finiti in errore nell'ultima ora (finestra in RAM)."""
        now = time.time() if now is None else now
        self._errori_ciclo = [t for t in self._errori_ciclo if now - t <= 3600]
        return len(self._errori_ciclo)

    def _publish_avvio(self) -> None:
        """(25 set 2026) `/bot_status/avviato_at` come FIGLIO e l'anello `/avvii`
        degli ultimi 20 avvii: e' cio' che permette al controllo orario di contare
        i riavvii delle 24 ore senza leggere il journal.

        Revisione del 27 novembre 2026, problema 218: anche `/bot_status/dry_run` (il valore di QUESTO processo), a ogni avvio.
        Prima lo scriveva solo `refresh_regime`, nel giro del vecchio sistema: con il vecchio sistema fermo
        (`_vecchio_sistema_fermo`) lo stato in cima (`scripts/state_snapshot.py`, `sezione_del_bot`) e la dashboard
        (ReconcilerStatus.tsx) avrebbero mostrato il DRY_RUN del processo di prima. Si scrive, non si cambia: il valore resta
        quello di `settings.DRY_RUN`."""
        try:
            self.fb.set_rtdb("/bot_status/dry_run", settings.DRY_RUN)
        except Exception as exc:  # noqa: BLE001
            print(f"[main] DRY_RUN non scritto su RTDB: {exc}")
        try:
            self.fb.set_rtdb("/bot_status/avviato_at", self._avviato_at)
            ring = self.fb.get_rtdb("/avvii") or []
            if not isinstance(ring, list):
                ring = []
            ring = [float(x) for x in ring if isinstance(x, (int, float))][-19:]
            ring.append(self._avviato_at)
            self.fb.set_rtdb("/avvii", ring)
        except Exception as exc:  # noqa: BLE001
            print(f"[main] avvio non registrato su RTDB: {exc}")
        pubblica_versione(self)

    def _stream_recovery_guard(self, now: float) -> bool:
        """True se il bot deve ASTENERSI dal decidere perche' lo stream si e' appena
        ripreso da un buco.

        Alla riconnessione gli indicatori del bot poggiano su una serie con un
        pezzo mancante: le candele del buco arrivano dal REST, ma i valori
        calcolati durante l'interruzione sono stati costruiti su dati parziali.
        Decidere subito significherebbe operare su indicatori che non
        corrispondono al mercato. Si aspettano due candele COMPLETE — il tempo che
        la finestra si riempia di nuovo con dati veri.

        Non e' un blocco: le posizioni aperte continuano a essere gestite
        normalmente, si sospende solo l'APERTURA di nuove.
        """
        if self.stream is None:
            return False
        gap = self.stream.downtime_seconds()
        if gap > 0:
            # buco IN CORSO: il bot lavora sulle candele REST, che vedono gli
            # estremi ma non l'ordine dei prezzi. Si continua a operare (degradati),
            # perche' fermarsi del tutto per un problema di rete e' peggio.
            self._stream_recovered_at = None
            return False
        last = getattr(self.stream, "_last_gap_s", 0.0) or 0.0
        if last <= 0:
            return False
        # primo tick dopo il recupero: si annota l'istante e si aspetta
        if getattr(self, "_stream_recovered_at", None) is None:
            self._stream_recovered_at = now
            missed = self.stream.missed_candles(timeframe_hours(settings.ORCHESTRATOR_TIMEFRAME))
            print(f"[main] stream ripreso dopo {last:.0f}s ({missed} candele perse): "
                  f"nessuna nuova posizione per 2 candele")
        wait_s = 2 * self._decision_interval_s
        if now - self._stream_recovered_at < wait_s:
            return True
        self._stream_recovered_at = None
        self.stream._last_gap_s = 0.0        # buco assorbito
        return False

    def _firebase_guard(self, now: float) -> float:
        """Secondi di silenzio di Firebase oltre i quali NON si apre piu'. 0 = si opera.

        Perche' non ci si ferma del tutto: le posizioni aperte vivono nella memoria
        dell'executor e si chiudono coi prezzi di Binance. Firebase non serve per
        gestirle — serve per RACCONTARLE (dashboard, stato, storico). Smettere di
        gestirle perche' il database e' muto sarebbe la reazione peggiore possibile:
        lascerebbe stop e take-profit senza sorveglianza per un problema che non li
        riguarda.

        Perche' pero' non si APRE: col RTDB muto non si legge piu' /commands, e li'
        dentro c'e' il kill switch. Aprire una posizione mentre il freno dell'utente
        e' scollegato aggiunge rischio che nessuno puo' piu' fermare. E' la stessa
        regola del reconciler: nell'incertezza si gestisce cio' che c'e', non si
        aggiunge altro.

        La soglia (default 5 minuti) esiste perche' una singola richiesta persa non
        e' un guasto: e' rete. Si giudica la durata.
        """
        soglia = settings.FIREBASE_DEGRADED_BLOCK_SECONDS
        if soglia <= 0:
            return 0.0
        down = self.fb.degraded_for(now) if hasattr(self.fb, "degraded_for") else 0.0
        return down if down >= soglia else 0.0

    def _record_shadow(self, opened: list, now: float, aperte: list | None = None) -> None:
        """Registra cosa avrebbe fatto il modello, accanto a cosa ha fatto il bot.

        NON influenza nulla: nessun percorso legge questo documento per operare.
        Serve a rispondere con dei numeri, fra qualche settimana, alla domanda
        "l'LLM aggiungerebbe valore?" — che oggi non ha risposta, perche' una
        decisione di un modello non e' riproducibile e quindi non e' backtestabile.

        `opened`: le DECISIONI del ciclo; `aperte`: le POSIZIONI davvero aperte
        (26 set 2026). Prima si registrava solo la prima decisione, anche se
        poi un controllo l'aveva rifiutata: in parita' si aprono piu' segnali per
        ciclo e l'ombra ne vedeva uno solo. Ora `actual_all` elenca tutte le
        coppie aperte e `trade_ids` i loro id (per accoppiare i trade chiusi
        senza indovinarli dal tempo); `actual` resta la prima, come stringa,
        perche' scripts/shadow_report.py e scripts/ai_status.py la leggono cosi'.
        """
        if not settings.AI_SHADOW_ENABLED:
            return
        try:
            from bot.ai.shadow import compare, propose_shadow
            signals = self.orchestrator.collect_signals(self.selected, self.regime)
            if not signals:
                return
            risks = [p.risk_effective_pct for p in self.executor.open_positions.values()]
            shadow = propose_shadow(
                signals, self.regime,
                risk={"open_risk_pct": sum(risks), "equity": self.account_equity(),
                      "open_positions": len(self.executor.open_positions),
                      "day_pnl": self.circuit_breakers.day_pnl_pct * 100
                      if hasattr(self.circuit_breakers, "day_pnl_pct") else 0.0},
                alerts=[f.event for f in getattr(self.reconciler, "findings", [])],
                recent=self.logger.recent(10))
            self._last_shadow = shadow
            if not shadow:
                return
            actual_all, trade_ids = chiavi_aperte(opened, aperte)
            actual = actual_all[0] if actual_all else None
            # verdetto: se la scelta dell'ombra e' fra le aperte e' un accordo,
            # anche quando non e' la prima della lista
            _scelta = shadow.get("choice")
            _confronto = _scelta if (_scelta and _scelta in actual_all) else actual
            self.fb.set_doc("ai_shadow", str(int(now)), {
                **shadow, "actual": actual, "verdict": compare(shadow, _confronto),
                "actual_all": actual_all, "trade_ids": trade_ids,
                "signals_available": len(signals),
                "regime": self.regime.value if self.regime else None,
            })
        except Exception as exc:  # noqa: BLE001
            # diagnostica: un suo errore non deve MAI fermare il trading
            print(f"[ai-shadow] non registrata: {exc}")

    def _internal_state(self) -> tuple[dict, float | None]:
        """Cosa il bot CREDE di avere: quantita' residue e saldo di riferimento."""
        return ({s: p.remaining_qty for s, p in self.executor.open_positions.items()},
                self.account_equity())

    def _exchange_state(self) -> ExchangeState:
        """Fotografia dell'exchange. Solo in live: in DRY_RUN non c'e' nulla da
        leggere e il reconciler e' comunque spento."""
        client = getattr(self.executor, "_client", None)
        if client is None:
            return ExchangeState(reachable=False)
        positions: dict[str, float] = {}
        protective: dict[str, int] = {}
        duplicates: dict[str, list] = {}
        balance = None
        for p in (client.futures_position_information() or []):
            qty = float(p.get("positionAmt", 0) or 0)
            if abs(qty) > 0:
                positions[p.get("symbol")] = qty
        for o in (client.futures_get_open_orders() or []):
            sym = o.get("symbol")
            # ordini che PROTEGGONO: stop e take profit, non le entry pendenti
            if str(o.get("type", "")).upper() in {"STOP_MARKET", "TAKE_PROFIT_MARKET",
                                                  "STOP", "TAKE_PROFIT"}:
                protective[sym] = protective.get(sym, 0) + 1
                duplicates.setdefault(sym, []).append(o.get("orderId"))
        for b in (client.futures_account_balance() or []):
            if b.get("asset") == settings.QUOTE_ASSET:
                balance = float(b.get("balance", 0) or 0)
        return ExchangeState(True, positions, protective,
                             {k: v for k, v in duplicates.items() if len(v) > 1}, balance)

    def _apply_reconciliation(self) -> bool:
        """Applica le azioni rilevate dal thread. Ritorna True se si deve stare fermi.

        Qui, nel loop, perche' toccare le posizioni da un thread mentre il loop le
        itera sarebbe una race condition: il reconciler diventerebbe la causa del
        tipo di problema che deve prevenire.
        """
        findings = list(self.reconciler.findings)
        if not findings:
            return False
        for f in findings:
            pos = self.executor.open_positions.get(f.symbol) if f.symbol else None
            if f.action == CLOSE_NOW and pos is not None:
                mark = self._mark_for(f.symbol) or pos.entry_price
                closed = self.executor.force_close_all({f.symbol: mark},
                                                       ExitReason.KILL_SWITCH)
                self._settle_realized()
                for t in closed:
                    self._log_closed(t)
                print(f"[reconciler] {f.symbol} chiusa: posizione senza protezione")
            elif f.action == DROP_LOCAL and pos is not None:
                # esiste solo nella nostra testa: si allinea lo stato, NON si chiude
                # (non c'e' niente da chiudere) e la coin va in quarantena
                self.executor.open_positions.pop(f.symbol, None)
                self.fb.set_rtdb(f"/positions/{f.symbol}", None)
                self._coin_cooldown[f.symbol] = time.time() + 1800
                print(f"[reconciler] {f.symbol}: stato locale allineato (fantasma)")
        return blocks_trading(findings)

    def _mark_for(self, symbol: str) -> float | None:
        """Prezzo corrente per una posizione, con ripiego sullo snapshot."""
        p = self.price.get_mark_price(symbol)
        if p is None:
            snap = self.selected.get(symbol)
            p = snap.price if snap else None
        return p

    def _emergency_close(self) -> None:
        """Livello 3: chiusura immediata a mercato di tutto, e il bot resta fermo.

        E' l'unico caso in cui il costo dell'uscita immediata e' preferibile al
        rischio di restare. Dopo, `bot_state` NON torna a normal da solo: ripartire
        richiede un gesto esplicito dalla dashboard, altrimenti un'emergenza
        rientrata in silenzio rimetterebbe il bot a operare senza che nessuno abbia
        deciso che si puo'.

        Il messaggio e le tre scritture solo se ha chiuso qualcosa (posizioni o ordini limite) o se l'emergenza e' nuova: un
        pulsante STOP appena premuto (il flag `/commands/kill_switch` vero, da consumare) o uno stato passato a EMERGENCY mentre il
        bot gira (audit del 26 novembre 2026, salute-3: prima, con lo stato fermo in EMERGENCY, a ogni giro di 30-40 secondi
        partivano un Telegram «EMERGENCY CLOSE, 0 posizioni» e tre scritture su Firebase).
        """
        prices = {s: p for s in list(self.executor.open_positions.keys())
                  if (p := self._mark_for(s)) is not None}
        ordini = len(getattr(self.executor, "ordini_limite", None) or {})
        closed = self.executor.force_close_all(prices, ExitReason.KILL_SWITCH)
        self._settle_realized()
        for t in closed:
            self._log_closed(t)
        nuova = getattr(self, "_kill_switch_letto", False) or not getattr(self, "_emergenza_annunciata", True)
        if not closed and not ordini and not nuova:
            return                             # niente da chiudere ed emergenza gia' annunciata: nessun messaggio
        realized = sum(t.pnl for t in closed)
        self.notifier.send(
            f"🚨 <b>EMERGENCY CLOSE</b>\n{len(closed)} posizioni chiuse a mercato\n"
            + ("\n".join(f"• {t.symbol} {t.pnl:+.2f}" for t in closed) or "• nessuna")
            + f"\n<b>PnL realizzato: {realized:+.2f} USDT</b>"
            f"\n{datetime.now(timezone.utc):%Y-%m-%d %H:%M UTC}"
            "\nIl bot resta FERMO: riattivazione manuale dalla dashboard.")
        # il flag booleano storico si consuma (era "one shot"), lo stato resta
        self.fb.set_rtdb("/commands/kill_switch", False)
        self.fb.set_rtdb("/commands/bot_state", BotState.EMERGENCY.value)
        self.fb.set_rtdb("/bot_active", False)
        self._emergenza_annunciata = True
        self._kill_switch_letto = False

    def _tighten_stops_for_exit(self) -> None:
        """Livello 2: stop stretti a 0.3 ATR, uscita graduale.

        Non chiude a mercato: le posizioni escono da sole al primo movimento
        avverso, mentre quelle che stanno correndo continuano a correre. Lo stop si
        muove SOLO se si avvicina al prezzo — allontanarlo allargherebbe la perdita
        possibile proprio mentre si sta cercando di uscire.
        """
        moved = []
        for sym, pos in list(self.executor.open_positions.items()):
            mark = self._mark_for(sym)
            if mark is None:
                continue
            new_stop = kill_switch.protect_stop(
                mark, pos.stop_price, pos.atr or 0.0,
                pos.direction == Direction.LONG, settings.KILL_PROTECT_ATR_MULT)
            if abs(new_stop - pos.stop_price) > 1e-12:
                pos.stop_price = new_stop
                moved.append(f"{sym} → {new_stop:g}")
        if moved:
            print(f"[kill] STOP AND PROTECT: stop stretti su {len(moved)} posizioni")
            self.notifier.send("🟠 <b>STOP AND PROTECT</b>\nstop stretti a "
                               f"{settings.KILL_PROTECT_ATR_MULT:g} ATR:\n"
                               + "\n".join(f"• {m}" for m in moved))
        self._publish_decision_status(
            {"outcome": "flat", "reason": "uscita graduale in corso (STOP AND PROTECT)"})

    def _recent_stops(self, lookback_days: float | None = None) -> dict[str, int]:
        """Stop loss per coin nella finestra recente. Serve alla quarantena: una
        coin che ci stoppa piu' volte di fila e' choppy per le NOSTRE strategie,
        indipendentemente da quanto sia bella nel punteggio."""
        days = settings.ASSET_BLACKLIST_LOOKBACK_DAYS if lookback_days is None else lookback_days
        out: dict[str, int] = {}
        try:
            for t in self.logger.all_since(time.time() - days * 86400):
                if str(t.get("exit_reason")) == ExitReason.STOP_LOSS.value:
                    out[t.get("symbol", "?")] = out.get(t.get("symbol", "?"), 0) + 1
        except Exception as exc:  # noqa: BLE001
            print(f"[scanner] storico stop non leggibile: {exc}")
        return out

    def _publish_asset_scores(self, results: list) -> None:
        """Pubblica il punteggio di OGNI asset valutato, col dettaglio dei sei
        fattori e gli eventuali motivi di esclusione.

        E' osservabilita', non una decisione: il punteggio non filtra nulla finche'
        non e' dimostrato che predice l'esito. Averlo scritto a ogni scan permette
        di verificarlo nel tempo — e intanto rende leggibile PERCHE' una coin e'
        nell'universo e un'altra no.
        """
        try:
            stops = self._recent_stops()
            _validate = self.adaptation.validated_coins()
            rows = []
            for r in results[:80]:
                excl = self.scanner.exclusions(
                    r.snapshot, stops.get(r.symbol, 0),
                    validata=r.symbol in _validate)
                rows.append({"symbol": r.symbol, "score": round(r.score, 4),
                             "components": {k: round(v, 3) for k, v in r.components.items()},
                             "excluded": excl, "recent_stops": stops.get(r.symbol, 0)})
            rows.sort(key=lambda x: -x["score"])
            self.fb.set_doc("asset_scores", "current",
                            {"updated_at": time.time(), "assets": rows,
                             "exclusions_enforced": not settings.BACKTEST_PARITY})
        except Exception as exc:  # noqa: BLE001
            print(f"[scanner] punteggi non pubblicati: {exc}")

    def refresh_selected_snapshots(self) -> None:
        fng = self.onchain.fear_greed()
        for sym in list(self.selected.keys()):
            # pacing leggero: ~7 richieste/coin x 200 coin per ciclo e' vicino al
            # weight limit Binance (2400/min); 50ms/coin spalma il burst senza
            # allungare il ciclo in modo percettibile (10s su 200 coin).
            time.sleep(0.05)
            snap = self.price.build_snapshot(sym)
            if snap:
                snap.regime = self.regime
                snap.fear_greed = fng
                # NB: niente sentiment per-coin qui. Le strategie usano SOLO indicatori
                # tecnici (RSI/Bollinger/MACD/…), non il sentiment: evitarlo permette di
                # valutare l'INTERO mercato liquido a ogni ciclo senza saturare CoinGecko.
                self.selected[sym] = snap

    # ------------------------------------------------------------------ #
    def _range_ordine(self, symbol: str, ordine) -> tuple[float | None, float | None]:
        """Gli estremi del prezzo da quando l'ordine limite e' in attesa (13 ott
        2026): come `_wick_range`, ma la finestra parte da `ordine.messo_at`.
        (None, None) senza dati -> l'executor usa il solo prezzo vivo."""
        if not settings.EXEC_WICK_FILLS_ENABLED:
            return None, None
        if self.stream is not None and self.stream.is_healthy():
            hi, lo = self.stream.take_range(symbol)
            if hi is not None:
                return hi, lo
        try:
            candles = self.price.get_candles(
                symbol, "1m", limit=max(2, settings.EXEC_WICK_LOOKBACK_1M))
        except Exception:  # noqa: BLE001
            return None, None
        da = datetime.fromtimestamp(float(ordine.messo_at), tz=timezone.utc)
        fresh = [c for c in candles if c.open_time >= da]
        if not fresh:
            return None, None
        return max(c.high for c in fresh), min(c.low for c in fresh)

    def _gestisci_ordini_limite(self, now: float) -> None:
        """Un tick per ogni ordine limite in attesa (13 ott 2026): riempito se il
        prezzo attraversa il limite, scaduto alla fine della candela."""
        ordini = getattr(self.executor, "ordini_limite", None)
        if not ordini:
            return
        for sym, ordine in list(ordini.items()):
            price = self.price.get_mark_price(sym)
            if price is None:
                snap = self.selected.get(sym) or self.price.build_snapshot(sym)
                price = snap.price if snap else None
            if price is None:
                continue
            hi, lo = self._range_ordine(sym, ordine)
            try:
                pos = self.executor.update_ordini_limite(sym, price, high=hi, low=lo, now=now)
            except Exception as exc:  # noqa: BLE001
                print(f"[limite] {sym}: errore nell'aggiornamento dell'ordine: {exc}")
                continue
            if pos is not None:
                self._dopo_riempimento_limite(pos)
            elif sym not in ordini:
                self._sync_stream_symbols()   # scaduto -> disiscrivi il simbolo

    def _dopo_riempimento_limite(self, pos) -> None:
        """Quello che `_try_open` fa subito dopo un'apertura a mercato, fatto al
        riempimento dell'ordine limite (13 ott 2026)."""
        print(f"[limite] {pos.symbol} {pos.strategy} {pos.direction.value}: "
              f"riempito a {pos.entry_price}")
        if getattr(pos, "esplorativa", False):
            print(f"[esplorativa] {pos.symbol} {pos.strategy} {pos.direction.value} (ordine limite)")
        if getattr(pos, "declassata", False):
            print(f"[declassata] {pos.symbol} {pos.strategy} {pos.direction.value} (ordine limite)")
        self._sync_stream_symbols()
        if self.stream is not None:
            self.stream.reset(pos.symbol)
        self._publish_decision_status(
            {"outcome": "opened",
             "reason": f"aperta {pos.symbol} {pos.direction.value} ({pos.strategy}), "
                       f"ordine limite riempito a {pos.entry_price}"})
        try:
            self.notifier.trade_opened(
                pos.symbol, pos.strategy, pos.direction.value,
                pos.entry_price, pos.quantity, pos.leverage,
                pos.stop_price, pos.take_profit_price, dry_run=getattr(self.executor, "dry_run", True))
        except Exception as exc:  # noqa: BLE001
            print(f"[limite] notifica non inviata: {exc}")

    def trading_cycle(self, now: float) -> None:
        self._closed_this_cycle = False   # reset: settato se chiude un trade di strategia
        # 0) ORDINI LIMITE IN ATTESA (13 ott 2026): si riempiono se il prezzo
        # attraversa il limite entro la candela, altrimenti scadono (saltati)
        self._gestisci_ordini_limite(now)
        # 1) gestione posizioni aperte (trailing/scale-out/SL/TP)
        # Usa il MARK PRICE FRESCO a ogni tick (1 richiesta): le posizioni vanno
        # gestite sul prezzo vivo, non sullo snapshot che si aggiorna ogni 15m.
        for sym, pos in list(self.executor.open_positions.items()):
            price = self.price.get_mark_price(sym)
            if price is None:
                snap = self.selected.get(sym) or self.price.build_snapshot(sym)
                price = snap.price if snap else None
            if price is None:
                continue
            # PERCORSO dei prezzi dall'ultima lettura. Se lo stream lo fornisce, si
            # rigioca punto per punto (ordine reale, come Binance); altrimenti si usa
            # il range aggregato delle candele 1m (estremi senza ordine -> il peggio).
            path = self._price_path(sym, pos)
            if path:
                closed = self.executor.update_position_path(sym, path, price)
                # rete di sicurezza: un estremo filtrato dallo zigzag (o la coda di un
                # percorso troncato) verrebbe comunque colto dal range aggregato
                if closed is None and self._last_path_range != (None, None):
                    hi, lo = self._last_path_range
                    closed = self.executor.update_position(sym, price, high=hi, low=lo)
            else:
                hi, lo = self._wick_range(sym, pos)
                closed = self.executor.update_position(sym, price, high=hi, low=lo)
            if closed is not None:
                self._sync_stream_symbols()   # posizione chiusa -> disiscrivi il simbolo
            # accredita subito all'equity le fette realizzate (TP parziali) e/o la
            # chiusura finale — come Binance, ogni fill va sul saldo all'istante.
            self._settle_realized()
            if closed:
                eq = self.account_equity()
                # uscita DETERMINATA dalla strategia -> il learning va ricalcolato ora
                self._closed_this_cycle = True
                self._log_closed(closed)
                self.notifier.trade_closed(
                    closed.symbol, closed.strategy, closed.direction.value,
                    closed.exit_price, closed.pnl, closed.pnl_pct,
                    closed.exit_reason.value, dry_run=getattr(self.executor, "dry_run", True))
                was_sl = closed.exit_reason in (ExitReason.STOP_LOSS,)
                # cooldown anti-whipsaw: dopo uno STOP, la coin è "calda"/choppy →
                # non rientrare su quella coin per qualche ora (evita il tritacarne).
                # In BARRE del timeframe della STRATEGIA (26 set 2026): COOLDOWN_HOURS
                # e' derivato da ORCHESTRATOR_TIMEFRAME (4 barre), e per un trade a
                # 1h le stesse 4 barre sono 4 ore, non 1. Moltiplicatore 1 a 15m.
                _ftf = fattore_timeframe(getattr(closed, "timeframe", None))
                if was_sl:
                    self._coin_cooldown[closed.symbol] = now + settings.COOLDOWN_HOURS * 3600 * _ftf
                # adattamento real-time: una STRATEGIA che perde N volte di fila va
                # in panchina (il bot NON si ferma, continua con le altre strategie).
                st = closed.strategy
                if was_sl:
                    self._strat_streak[st] = self._strat_streak.get(st, 0) + 1
                    if self._strat_streak[st] >= settings.STRATEGY_LOSS_STREAK:
                        self._strat_cooldown[st] = now + settings.STRATEGY_COOLDOWN_HOURS * 3600 * _ftf
                        self._strat_streak[st] = 0
                        # in PARITA' la panchina non si applica (vedi `disabled` nel
                        # ciclo): la riga lo dice, invece di far credere che la
                        # strategia sia ferma (1 ott 2026, backlog K9)
                        if settings.BACKTEST_PARITY:
                            print(f"[main] strategia {st}: {settings.STRATEGY_LOSS_STREAK} "
                                  f"stop consecutivi (panchina spenta in parita': continua "
                                  f"a operare)")
                        else:
                            print(f"[main] strategia {st} in panchina dopo "
                                  f"{settings.STRATEGY_LOSS_STREAK} stop consecutivi")
                else:  # vincita -> la strategia funziona di nuovo
                    self._strat_streak[st] = 0
                    self._strat_cooldown.pop(st, None)
                self._save_adapt_state()  # persiste i cooldown (sopravvivono ai riavvii)
                # perdita giornaliera come % del CAPITALE (USDT/equity), NON come
                # somma dei rendimenti-su-margine (che la leva amplifica ~Nx e
                # faceva scattare il breaker troppo presto).
                self.circuit_breakers.register_trade_result(closed.pnl / eq if eq else 0.0, was_sl)
                self._persist_risk_state()

        # 1b) chiusura MANUALE di singole posizioni (richiesta dalla dashboard).
        # La dashboard scrive /commands/close_position/{symbol}=true; qui chiudiamo
        # quelle posizioni al mark price con PnL corretto (come un TP/SL), poi
        # azzeriamo il comando. Non tocca la logica di trading: agisce SOLO su
        # richiesta esplicita dell'utente.
        close_req = self.fb.get_rtdb("/commands/close_position") or {}
        if isinstance(close_req, dict) and close_req:
            for sym in list(close_req.keys()):
                pos = self.executor.open_positions.get(sym)
                if pos is None:
                    continue
                price = self.price.get_mark_price(sym)
                if price is None:
                    snap = self.selected.get(sym) or self.price.build_snapshot(sym)
                    price = snap.price if snap else pos.entry_price
                eq = self.account_equity()
                closed = self.executor._close(pos, price, ExitReason.MANUAL)
                self._settle_realized()
                self._log_closed(closed)
                self.notifier.trade_closed(
                    closed.symbol, closed.strategy, closed.direction.value,
                    closed.exit_price, closed.pnl, closed.pnl_pct,
                    closed.exit_reason.value, dry_run=getattr(self.executor, "dry_run", True))
                self.circuit_breakers.register_trade_result(
                    closed.pnl / eq if eq else 0.0, False)
                self._persist_risk_state()
            self.fb.set_rtdb("/commands/close_position", None)

        # 2) kill switch — prezzi FRESCHI per ogni posizione aperta: gli snapshot
        # possono essere vecchi di 15m/4h e il fallback all'entry price registrerebbe
        # un PnL finto proprio nel percorso di emergenza.
        # STREAM appena ripreso: gli indicatori poggiano ancora su una serie con
        # un pezzo mancante. Si aspettano due candele complete prima di decidere.
        if self._stream_recovery_guard(now):
            self._publish_decision_status(
                {"outcome": "flat",
                 "reason": "stream appena ripreso: attesa di 2 candele complete "
                           "prima di riprendere le aperture"})
            return

        # FIREBASE MUTO: si continua a gestire cio' che e' aperto (punto 1, che non
        # ha bisogno del database), ma passata la soglia non si apre altro.
        degraded = self._firebase_guard(now)
        if degraded:
            self._publish_decision_status(
                {"outcome": "flat",
                 "reason": f"Firebase irraggiungibile da {degraded:.0f}s: kill switch "
                           f"non leggibile, nessuna nuova posizione"})
            return

        # RICONCILIAZIONE: applica le azioni rilevate dal thread e, se lo stato e'
        # incerto, non si aggiunge rischio finche' non c'e' un reset esplicito.
        if self._apply_reconciliation():
            self._publish_decision_status(
                {"outcome": "flat",
                 "reason": "riconciliazione: divergenza con l'exchange, nuove "
                           "posizioni bloccate fino al reset"})
            return

        state = self.bot_state()
        if state is BotState.EMERGENCY:
            self._emergency_close()
            return
        if state is BotState.STOPPING:
            # uscita GRADUALE: gli stop si stringono e le posizioni escono da sole
            # al primo movimento avverso, senza regalare lo spread di una chiusura
            # a mercato. Quelle che stanno correndo continuano a correre.
            self._tighten_stops_for_exit()
            return
        if state is BotState.PAUSED:
            # niente di nuovo, ma le posizioni aperte restano gestite dal punto (1)
            # qui sopra: SL/TP, scale-out e orizzonte continuano a funzionare.
            self._publish_decision_status(
                {"outcome": "flat", "reason": "bot in PAUSA: nessuna nuova posizione"})
            return

        # 3) nuova decisione a OGNI CANDELA CHIUSA del timeframe, ALLINEATA al
        # confine dell'orologio (xx:00/15/30/45), non a "N secondi dall'avvio del
        # processo": gli indicatori sono su barre chiuse (parita' col backtest),
        # quindi si decide subito dopo la chiusura della barra, come nel gate.
        itv = self._decision_interval_s
        boundary = (now // itv) * itv          # apertura della candela corrente
        if boundary <= self.last_decision or now - boundary < 5.0:
            return                             # barra non ancora chiusa/gia' decisa
        self.last_decision = boundary
        if not self.regime or not self.selected:
            return

        conta_giorno(self, "cicli", 1, now)   # riga del giorno (1 ott 2026), solo RAM
        self.refresh_selected_snapshots()
        memory = self._load_memory()
        recent = self.logger.recent(20)
        # strategie temporaneamente in panchina (adattamento real-time).
        # In parita' col backtest il bench e' disattivato (il bt non lo ha).
        disabled = set() if settings.BACKTEST_PARITY else {
            s for s, until in self._strat_cooldown.items() if now < until}
        # PARITA' COL BACKTEST: il backtest apre OGNI segnale di ogni coppia (non
        # "il migliore del ciclo"). In parita' apriamo TUTTI i segnali validi del
        # ciclo (uno per coin); altrimenti la singola decisione migliore (LLM/fallback).
        if settings.BACKTEST_PARITY:
            # quante posizioni ESPLORATIVE sono gia' aperte (25 set 2026, F1bis):
            # l'orchestratore applica il tetto ESPLORATIVE_MAX_APERTE su questo numero
            opened = [d for d in self.orchestrator.decide_all(
                self.selected, self.regime, disabled=disabled, boundary=boundary,
                esplorative_aperte=self._esplorative_aperte())]
            # `boundary` e' il confine della candela CHIUSA che ha prodotto la
            # decisione: viaggia sul trade come `signal_candle_ts` (26 set 2026)
            aperte = []
            for d in opened:
                _p = self._try_open(d, now, signal_candle_ts=boundary)
                if _p is not None:
                    aperte.append(_p)
            # OMBRA: il modello dice cosa AVREBBE fatto, e resta li'. Dopo il giro
            # delle aperture, cosi' non aggiunge latenza alla decisione vera.
            self._record_shadow(opened, now, aperte=aperte)
            conta_ciclo(self, len(opened), len(aperte), now)
            self._publish_decision_status()
            return
        decision = self.orchestrator.decide(self.selected, self.regime, memory, recent,
                                            disabled=disabled)
        if decision is None:
            conta_ciclo(self, 0, 0, now)
            self._publish_decision_status()  # flat: motivo già in last_status
            return
        _aperta = self._try_open(decision, now, signal_candle_ts=boundary)
        conta_ciclo(self, 1, 1 if _aperta is not None else 0, now)

    # ------------------------------------------------------------------ #
    def _esplorative_aperte(self) -> int:
        """Quante posizioni aperte sono ESPLORATIVE (25 set 2026, F1bis): il
        numero su cui l'orchestratore applica il tetto ESPLORATIVE_MAX_APERTE."""
        try:
            return sum(1 for p in self.executor.open_positions.values()
                       if getattr(p, "esplorativa", False))
        except Exception:  # noqa: BLE001
            return 0

    @staticmethod
    def fattore_size_esplorativa(decision) -> float:
        """Il moltiplicatore di size di una decisione (25 set 2026, F1bis): un
        quarto (ESPLORATIVA_SIZE_MULT) per un'esplorativa, 1 per una validata.
        Puro: e' la sola aritmetica del paper esplorativo dentro `_try_open`."""
        if getattr(decision, "esplorativa", False):
            return max(0.0, min(1.0, float(settings.ESPLORATIVA_SIZE_MULT)))
        return 1.0

    def _try_open(self, decision, now: float, signal_candle_ts: float | None = None):
        """Apre UNA posizione dalla decisione (controlli + risk gate + executor).
        Se un controllo fallisce fa 'return' (salta questa decisione; in parita' il
        loop continua con le altre). Ritorna la Position aperta, o None.

        `signal_candle_ts` (26 set 2026): confine della candela chiusa che ha
        prodotto la decisione; sul trade diventa `signal_candle_ts` e `latenza_s`.

        Una decisione ESPLORATIVA (25 set 2026, F1bis) passa da TUTTI gli stessi
        controlli di una validata (cooldown, tetto per coin, correlazione, risk
        gate, rischio direzionale, margine): cambia solo la size, moltiplicata
        per ESPLORATIVA_SIZE_MULT prima del risk gate, e la marca sulla posizione."""
        # I RIFIUTI NEL LOG (25 set 2026, backlog H5). Ogni scarto prima
        # dell'apertura lascia UNA riga uniforme «[rifiuto] coin strategia
        # direzione: motivo». Prima finiva solo in RTDB /decision_status, che
        # ogni ciclo sovrascrive: da fuori non si poteva contare quante volte il
        # cooldown, il tetto per coin o il risk gate avessero fermato un segnale
        # — e H5 (i segnali non aperti rendono piu' di quelli aperti?) ha
        # bisogno proprio di quel conteggio. Solo log: nessun controllo cambia.
        def _rifiuto(motivo: str) -> None:
            print(f"[rifiuto] {decision.asset} {decision.strategy} "
                  f"{decision.direction.value}: {motivo}")
            # e lo stesso contatore dell'orchestratore (25 set 2026): i conteggi
            # per motivo finiscono in /decision_status e nel controllo orario
            try:
                self.orchestrator.conta_scarto(motivo, now)
                # e l'OMBRA del rifiuto (26 set 2026, J6): prezzo, stop, scala e
                # motivo, cosi' 24-96 ore dopo si sa com'e' andata
                _a = self.selected.get(decision.asset)
                rifiutati.registra_decisione(self.fb, decision, motivo,
                                             entry=(_a.price if _a else None), now=now,
                                             adaptation=self.adaptation)
            except Exception:  # noqa: BLE001
                pass

        if decision.asset in self.executor.open_positions:
            _rifiuto("posizione gia' aperta su questa coin")
            self._publish_decision_status(
                {"outcome": "flat", "reason": f"{decision.asset} già aperto"})
            return
        cd_until = self._coin_cooldown.get(decision.asset, 0.0)
        # ANCHE IN PARITA'. Era escluso perche' il gate non aveva il cooldown; dal 21
        # settembre 2026 ce l'ha (backtesting/engine.py, stessa COOLDOWN_HOURS), e
        # quel giorno il paper senza freno ha fatto tre short consecutivi sulla
        # stessa coin in salita. Qui la quarantena e' PER COIN, nel motore per
        # strategia: dal vivo e' piu' stretta, perche' blocca anche le strategie
        # gemelle che si mettono in fila dopo lo stop di una sorella. Divergenza
        # nella direzione sicura (meno trade), voluta.
        if now < cd_until:
            _rifiuto(f"cooldown dopo stop ({int((cd_until - now) / 60)}m)")
            self._publish_decision_status(
                {"outcome": "flat",
                 "reason": f"cooldown su {decision.asset} dopo stop ({int((cd_until - now) / 60)}m)"})
            return
        # TETTO DI PERDITA PER COIN AL GIORNO (bot/risk/daily_cap.py): regola di
        # portafoglio, attiva anche in parita' — diverge nella direzione sicura.
        if settings.RISK_PER_COIN_DAY > 0:
            from bot.risk.daily_cap import coin_bloccata
            try:
                _recenti = self.logger.recent(100)
            except Exception:  # noqa: BLE001
                _recenti = []
            _blocco = coin_bloccata(_recenti, decision.asset, now,
                                    self.account_equity(), settings.RISK_PER_COIN_DAY)
            if _blocco:
                _rifiuto(f"tetto per coin al giorno: {_blocco}")
                self._publish_decision_status({"outcome": "flat", "reason": _blocco})
                return
        # cap sul NUMERO di posizioni: in parita' disattivato (il bt non lo ha).
        if not settings.BACKTEST_PARITY and len(self.executor.open_positions) >= settings.MAX_OPEN_POSITIONS:
            _rifiuto(f"max posizioni ({settings.MAX_OPEN_POSITIONS})")
            self._publish_decision_status(
                {"outcome": "flat",
                 "reason": f"raggiunto il max di posizioni ({settings.MAX_OPEN_POSITIONS})"})
            return
        # short-circuit: conto gia' pienamente investito -> inutile valutare oltre.
        # Non pubblica lo stato (lo fa il giro, a fine ciclo) ma nel log resta
        # un rifiuto come gli altri: e' il «margine esaurito» che H5 vuole contare.
        if settings.BACKTEST_PARITY and self._used_margin() >= self.account_equity():
            _rifiuto("margine esaurito (conto pienamente investito)")
            return

        asset = self.selected.get(decision.asset)
        if not asset:
            _rifiuto("snapshot asset mancante")
            self._publish_decision_status({"outcome": "flat", "reason": "snapshot asset mancante"})
            return

        # VETO dell'ombra (passo 2). Il modello puo' solo dire "questo no", mai
        # "prendi quest'altro": e' l'unico ruolo operativo falsificabile a
        # posteriori, e un veto sbagliato costa un'occasione, non una perdita.
        # DISARMATO finche' AI_VETO_ENABLED resta false.
        if settings.AI_VETO_ENABLED and self._last_shadow:
            from bot.ai.shadow import veto_reason
            _v = veto_reason(self._last_shadow, f"{decision.asset}|{decision.strategy}")
            if _v:
                _rifiuto(f"veto AI: {str(_v)[:80]}")
                self._publish_decision_status(
                    {"outcome": "flat", "reason": f"veto AI su {decision.asset}: {_v}"})
                return

        # ESCLUSIONI STRUTTURALI dell'asset (funding insostenibile, spread, coin in
        # quarantena dopo troppi stop). Inerti sotto BACKTEST_PARITY come cooldown e
        # panchina: il gate non le modella, e filtrare in live cio' che il gate ha
        # validato creerebbe la stessa divergenza promesso/eseguito che stiamo
        # combattendo. Fuori parita' (soldi veri) sono un presidio di rischio.
        if not settings.BACKTEST_PARITY:
            _snap = self.selected.get(decision.asset)
            if _snap is not None:
                # una coin VALIDATA non si esclude per spread: quel costo il gate
                # gliel'ha gia' fatto battere tre volte (vedi market_scanner.exclusions)
                _excl = self.scanner.exclusions(
                    _snap, self._recent_stops().get(decision.asset, 0),
                    validata=decision.asset in self.adaptation.validated_coins())
                if _excl:
                    _rifiuto(f"esclusione strutturale: {'; '.join(_excl)}")
                    self._publish_decision_status(
                        {"outcome": "flat",
                         "reason": f"{decision.asset} escluso: {'; '.join(_excl)}"})
                    return

        # DIVERSIFICAZIONE: aprire la 5a posizione correlata alle altre 4 non e'
        # diversificare, e' quintuplicare la stessa scommessa. Guard collegato
        # all'audit del 04/08 (prima era codice morto).
        corr_reason = self._correlation_blocks(decision.asset)
        if corr_reason:
            _rifiuto(f"correlazione: {corr_reason}")
            self._publish_decision_status({"outcome": "flat", "reason": corr_reason})
            return

        # sentiment/social SOLO per la coin che sta per essere tradata.
        try:
            sent = self.sentiment.get_sentiment(decision.asset)
            asset.sentiment_score = sent.get("sentiment_score")
            asset.social_volume = sent.get("social_volume")
        except Exception:  # noqa: BLE001
            pass

        # SENTIMENT TILT (live-only, come il trend tilt): se il sentiment della coin
        # e' CONTRO la direzione del trade, apri piu' piccolo (solo riduzione, mai
        # aumento). Niente dato -> nessuna penalita'. Non nel backtest -> parita' GATE1.
        _tilt_sent = None
        if settings.SENTIMENT_TILT_ENABLED and asset.sentiment_score is not None:
            f = self._sentiment_size_factor(asset.sentiment_score, decision.direction)
            _tilt_sent = float(f)
            if f < 1.0:
                decision.size_multiplier = max(0.0, min(1.0, decision.size_multiplier * f))

        # RISK GATE — ultimo controllo prima dell'ordine.
        # Size e leva GUIDATE DAI DATI: convinzione del segnale × peso appreso della
        # strategia nel regime (adaptation.allocation). I cap di sicurezza (volatilita',
        # hard cap, 10%/posizione) restano tetto invalicabile dentro il risk manager.
        user = self.read_user_risk()
        # il FRENO PER GRUPPO (26 set 2026, passo 4) trova i pool della decisione
        # dal regime della coin, dal contesto BTC di adesso (stessa regola del
        # gate: `contesto_btc`) e dalla direzione: fail-open se mancano
        rmult, lmult, alloc_note = self.adaptation.allocation(
            decision.strategy, asset.regime or self.regime or Regime.SIDEWAYS,
            decision.confidence, drift_key=(asset.symbol, decision.strategy),
            contesto=contesto_btc(getattr(self, "_btc_snap", None)),
            direzione=decision.direction.value)
        # PAPER ESPLORATIVO (25 set 2026, F1bis): un quarto della size, PRIMA dei
        # cap del risk manager (che possono solo ridurre ancora). La leva resta
        # quella dell'allocazione: e' la size che limita il danno, non la leva.
        # LE DECLASSATE (26 set 2026, passo 2): stessa strada, stesso quarto
        # (DECLASSATA_SIZE_MULT). Una validata non e' mai esplorativa; se lo
        # fossero entrambe vale il MINIMO dei due, mai il prodotto.
        _f_esp = self.fattore_size_esplorativa(decision)
        _f_dec, _declassata = fattore_size_declassata(decision, self.adaptation)
        _f_rid = min(_f_esp, _f_dec)
        if _f_rid < 1.0:
            rmult *= _f_rid
            if _f_esp < 1.0:
                alloc_note += f" · esplorativa x{_f_esp:g}"
            if _declassata:
                alloc_note += f" · declassata x{_f_dec:g}"
        # IL PAVIMENTO DELLA PANCHINA (26 set 2026, passo 4): il peso sotto
        # soglia non ha rifiutato, ha dato `peso_size`; si applica qui, sulla
        # size, come i due fattori sopra (la leva resta dell'allocazione)
        _peso_size = getattr(decision, "peso_size", None)
        if _peso_size is not None and float(_peso_size) < 1.0:
            rmult *= max(0.0, min(1.0, float(_peso_size)))
            alloc_note += f" · panchina x{float(_peso_size):.2f}"
        params = self.risk.evaluate(decision, user, asset, self.account_equity(),
                                    volatility_sigma=self._volatility_sigma(asset),
                                    risk_mult=rmult, lev_mult=lmult, alloc_note=alloc_note)
        if not params.approved:
            print(f"[main] trade bloccato dal gate: {params.reject_reason}")
            _rifiuto(f"risk gate: {params.reject_reason}")
            self._publish_decision_status(
                {"outcome": "flat", "reason": f"bloccato dal risk gate: {params.reject_reason}"})
            return

        # ESPOSIZIONE DIREZIONALE: qui il rischio del trade e' noto (distanza dallo
        # stop x quantita'), quindi si puo' sommare a quello gia' impegnato nello
        # stesso verso. Il cap sul NUMERO di posizioni non protegge da 5 scommesse
        # identiche; questo si'.
        trade_risk = abs(asset.price - params.stop_price) * params.quantity
        dir_reason = self._directional_risk_blocks(decision.direction, trade_risk)
        if dir_reason:
            print(f"[main] trade bloccato: {dir_reason}")
            _rifiuto(dir_reason)
            self._publish_decision_status({"outcome": "flat", "reason": dir_reason})
            return

        # REALISMO PRODUZIONE: Binance rifiuta l'ordine se il margine libero non copre
        # il margine iniziale richiesto. Il paper fa lo stesso -> nessuna apertura che
        # in reale verrebbe respinta, niente over-allocazione oltre l'equity.
        new_margin = params.quantity * asset.price / max(params.leverage, 1.0)
        used = self._used_margin()
        eq = self.account_equity()
        if used + new_margin > eq:
            _rifiuto(f"margine insufficiente (usato {used:.0f} + nuovo {new_margin:.0f} "
                     f"> equity {eq:.0f})")
            self._publish_decision_status(
                {"outcome": "flat",
                 "reason": (f"margine insufficiente (Binance rifiuterebbe): usato {used:.0f} + "
                            f"nuovo {new_margin:.0f} > equity {eq:.0f}")})
            return

        # scala di TP, break-even e keep del profit-lock tarati per QUESTA coppia dal
        # GATE (se l'ha gia' ri-validata). Assente -> None -> l'executor usa il
        # default globale (o, per il keep, quello imparato per strategia), cioe'
        # esattamente il piano con cui quella coppia e' stata validata: registro
        # misto ma coerente. Il keep per coppia e' del 25 set 2026.
        _sparams = self.adaptation.params_for(asset.symbol).get(decision.strategy, {})
        # L'OMBRA DEL SELETTORE (25 set 2026): DOPO tutti i rifiuti e PRIMA
        # dell'ordine, cosi' vede esattamente i trade che si aprono. Calcola p e
        # la annota; non puo' fermare ne' ridurre niente (mai un'eccezione: dentro
        # e' tutto fail-open, p None se qualcosa manca). Il timeframe e' quello
        # della strategia, lo stesso che l'executor usa per gli indicatori.
        _tf_strat = self.adaptation.timeframe_for(decision.strategy) or settings.ORCHESTRATOR_TIMEFRAME
        _feats = variabili_ingresso(getattr(self, "_btc_snap", None), asset, params, _sparams,
                                    _tf_strat, now)
        _sel_p, _sel_soglia = self._ombra_selettore(
            decision, asset, params, _sparams, _tf_strat, now, feats=_feats)
        # LE MISURE D'INGRESSO (26 set 2026): i fattori di size con cui si apre e
        # com'e' il portafoglio in quel momento. Solo memoria, mai una decisione;
        # fail-open: un errore qui non ferma l'apertura.
        _size_factors = fattori_size(decision, rmult, lmult, alloc_note, params,
                                     tilt_sentiment=_tilt_sent, f_esplorativa=_f_esp,
                                     f_declassata=_f_dec, peso_size=_peso_size)
        _portafoglio = portafoglio_ingresso(getattr(self, "executor", None),
                                            getattr(self, "circuit_breakers", None),
                                            decision.direction)
        pos = self.executor.open_position(asset, decision.strategy, decision.direction,
                                          params, confidence=decision.confidence,
                                          regime_confidence=self.regime_confidence,
                                          scale_r_mults=ladder_multiples(_sparams),
                                          sl_to_breakeven=breakeven_after_tp1(_sparams),
                                          profit_lock_keep=lock_keep(_sparams),
                                          timeframe=self.adaptation.timeframe_for(decision.strategy),
                                          selector_p=_sel_p, selector_soglia=_sel_soglia,
                                          esplorativa=bool(getattr(decision, "esplorativa", False)),
                                          # la marca delle declassate (26 set 2026, passo 2)
                                          declassata=bool(_declassata),
                                          # memoria del trade (25 set 2026): variabili
                                          # d'ingresso e regola in chiaro
                                          feats_at_entry=_feats,
                                          regola=getattr(decision, "reasoning", None) or None,
                                          size_factors=_size_factors,
                                          portafoglio_at_entry=_portafoglio,
                                          signal_candle_ts=signal_candle_ts,
                                          # la cattura dei dati mancanti (1 ott 2026):
                                          # solo annotazioni, tutte fail-open
                                          versione=versione_trade(self),
                                          promessa_gate=promessa_della_decisione(
                                              getattr(self, "adaptation", None), decision),
                                          regime_globale=getattr(self, "regime", None))
        if pos is None and decision.asset in getattr(self.executor, "ordini_limite", {}):
            # INGRESSO A LIMITE NEL PAPER (13 ott 2026): l'ordine e' messo, la
            # posizione nascera' (o no) nei prossimi tick; qui solo stream e stato
            ordine = self.executor.ordini_limite[decision.asset]
            print(f"[limite] {decision.asset} {decision.strategy} {decision.direction.value}: "
                  f"ordine a {ordine.prezzo} valido fino a "
                  f"{datetime.fromtimestamp(ordine.scadenza, tz=timezone.utc).strftime('%H:%M:%S')} UTC")
            self._sync_stream_symbols()
            if self.stream is not None:
                self.stream.reset(decision.asset)
            self._publish_decision_status(
                {"outcome": "ordine_limite",
                 "reason": (f"ordine limite {decision.asset} {decision.direction.value} "
                            f"a {ordine.prezzo} ({decision.strategy})")})
            return None
        if pos is not None:
            if getattr(decision, "esplorativa", False):
                # la riga che distingue nel log un trade esplorativo da uno delle
                # validate (25 set 2026, F1bis): stessa forma di «[rifiuto]»
                print(f"[esplorativa] {pos.symbol} {pos.strategy} {pos.direction.value} "
                      f"size x{_f_esp:g}")
            if _declassata:
                # la riga delle declassate (26 set 2026, passo 2): stessa forma
                print(f"[declassata] {pos.symbol} {pos.strategy} {pos.direction.value} "
                      f"size x{_f_dec:g}")
            self._sync_stream_symbols()
            # i prezzi accumulati PRIMA dell'ingresso non possono riempire i suoi TP
            if self.stream is not None:
                self.stream.reset(pos.symbol)
            self._publish_decision_status(
                {"outcome": "opened",
                 "reason": f"aperta {pos.symbol} {pos.direction.value} ({pos.strategy})"})
            self.notifier.trade_opened(
                pos.symbol, pos.strategy, pos.direction.value,
                pos.entry_price, pos.quantity, pos.leverage,
                pos.stop_price, pos.take_profit_price, dry_run=getattr(self.executor, "dry_run", True))
        return pos

    # ------------------------------------------------------------------ #
    # Il selettore in ombra (25 set 2026, passo 2 del disegno)              #
    # ------------------------------------------------------------------ #
    def _load_selettore(self) -> None:
        """Rilegge `selector/current` (pubblicato da scripts/selettore_report.py)
        e lo tiene in `self._selettore`. Chiamato all'avvio e ogni ora, insieme
        al registro. Fail-open in tutti i sensi: documento assente o di un'altra
        versione -> ombra spenta (p None) e una riga nel log; Firebase che non
        risponde -> si tiene il modello letto l'ora prima, non si spegne."""
        try:
            doc = self.fb.get_doc("selector", "current", **kw_chi(self.fb, "selettore"))
            nuovo = sel.valida_pubblicato(doc)
            if nuovo is None:
                if self._selettore is not None or doc:
                    print("[selettore] selector/current assente o non leggibile: ombra spenta")
                self._selettore = None
                return
            if (self._selettore or {}).get("generato_at") != nuovo.get("generato_at"):
                print(f"[selettore] modello caricato: {nuovo.get('righe')} righe, "
                      f"soglia {nuovo['soglia']:.2f}, verdetto {nuovo.get('verdetto')}, "
                      f"stato {nuovo.get('stato')}, generato {nuovo.get('generato_at')} "
                      f"-> solo ombra, non decide")
            self._selettore = nuovo
        except Exception as exc:  # noqa: BLE001 — l'ombra non ferma il bot
            print(f"[selettore] lettura di selector/current fallita ({exc}): "
                  f"tengo {'il modello precedente' if self._selettore else 'ombra spenta'}")

    def _variabili_ingresso(self, asset, params, sparams: dict, tf: str, now: float):
        """Vedi `variabili_ingresso` (funzione di modulo): qui solo lo snapshot BTC."""
        return variabili_ingresso(getattr(self, "_btc_snap", None), asset, params, sparams, tf, now)

    def _ombra_selettore(self, decision, asset, params, sparams: dict, tf: str,
                         now: float, feats: dict | None = None) -> tuple[float | None, float | None]:
        """(p, soglia) del selettore per il trade che sta per aprirsi, o (None, None).

        Le variabili sono calcolate con `feats_ingresso` di backtesting/engine.py,
        la STESSA funzione del gate, sullo snapshot vivo della coin (`asset`) e su
        quello di BTC dell'ultimo refresh_regime (`market_up`): parita' come per
        tutto il resto. Differenze dal vivo, dette qui perche' contano quando si
        leggera' la calibrazione: lo stop e' quello del risk gate (`params`), non
        quello grezzo della strategia; l'ora e' quella della decisione, non
        dell'apertura della candela (sul 15m coincide quasi sempre); lo snapshot
        BTC puo' avere fino a un'ora (REGIME_INTERVAL_MINUTES). Se manca una
        variabile obbligatoria p e' None e il log dice quale. Mai un'eccezione:
        un errore stampa al massimo una riga l'ora e ritorna (None, None)."""
        if not self._selettore:
            return None, None
        sym, strat = decision.asset, decision.strategy
        direzione = getattr(decision.direction, "value", decision.direction)
        try:
            ora = datetime.fromtimestamp(now, tz=timezone.utc).hour
            if feats is None:
                feats = variabili_ingresso(getattr(self, "_btc_snap", None), asset, params,
                                           sparams, tf, now)
            if feats is None:
                raise ValueError("variabili d'ingresso non calcolabili")
            riga = sel.riga_dal_vivo(sym, strat, direzione,
                                     asset.regime or self.regime or Regime.SIDEWAYS,
                                     ora, feats, entry_ts=now)
            p = sel.prob(self._selettore["modello"], riga)
            soglia = float(self._selettore["soglia"])
            if p is None:
                mancanti = sel.variabili_mancanti(riga)
                print(f"[selettore] {sym} {strat} {direzione}: p non calcolabile "
                      f"(mancano dal vivo: {', '.join(mancanti) or '?'})")
                return None, None
            esito = "avrebbe aperto" if p >= soglia else "NON avrebbe aperto"
            print(f"[selettore] {sym} {strat} {direzione} p={p:.2f} soglia={soglia:.2f} "
                  f"-> {esito} (ombra: apre comunque)")
            return round(float(p), 4), soglia
        except Exception as exc:  # noqa: BLE001 — l'ombra non tocca l'apertura
            if now - self._selettore_avviso_at >= 3600:
                self._selettore_avviso_at = now
                print(f"[selettore] ombra fallita su {sym} {strat} ({exc}): p None "
                      f"(al massimo un avviso l'ora)")
            return None, None

    # ------------------------------------------------------------------ #
    def _ricarica_registro_se_cambiato(self, now: float) -> bool:
        """IL REGISTRO SI RICARICA QUANDO IL GATE LO SCRIVE, non un'ora dopo
        (26 set 2026, piano del 26 set 15:xx). Il loop chiama questo metodo a
        ogni iterazione (30 s); al massimo ogni REGISTRO_CHECK_S chiede a
        `adaptation.registro_cambiato()` se `strategy_registry/validated.updated_at`
        e' diverso da quello dell'ultima lettura, e se si' ricarica cio' che la
        ricarica oraria ricarica (pesi, registro, spec generate, selettore) e
        riparte l'orologio dell'ora. Prima una coppia validata, declassata o
        sostituita dal giro delle 03:30 restava «alla vecchia» fino a 59 minuti.

        La discovery scrive il registro nel merge e le spec nuove SUBITO DOPO
        (`persist_specs`): se la ricarica cade in quei secondi, una coppia
        appena validata potrebbe non avere ancora la sua spec. Per questo al
        controllo successivo (un minuto dopo) si rileggono le spec una volta
        ancora, che costa un documento piccolo. Fail-open in tutto: un errore
        nella domanda lascia la ricarica oraria com'e'. Ritorna True se ha
        ricaricato."""
        if now - getattr(self, "_registro_check_at", 0.0) < REGISTRO_CHECK_S:
            return False
        self._registro_check_at = now
        if getattr(self, "_registro_rileggi_spec", False):
            self._registro_rileggi_spec = False
            try:
                self.adaptation.load_generated()
            except Exception as exc:  # noqa: BLE001
                print(f"[main] spec non rilette dopo la ricarica: {exc}")
        try:
            cambiato = bool(self.adaptation.registro_cambiato())
        except Exception as exc:  # noqa: BLE001
            print(f"[main] controllo del registro saltato: {exc}")
            return False
        if not cambiato:
            return False
        print("[main] registro riscritto dal gate: ricarico pesi, registro, spec e selettore")
        self.adaptation.load_weights()
        self.adaptation.load_params()
        self.adaptation.load_generated()
        self._load_selettore()
        self.last_adapt_reload = now
        self._registro_rileggi_spec = True
        return True

    def _load_adapt_state(self) -> None:
        """Ricarica cooldown coin/strategia da Firebase: così SOPRAVVIVONO ai
        riavvii del bot (prima erano solo in memoria e si azzeravano a ogni restart)."""
        d = self.fb.get_rtdb("/adapt_state") or {}
        try:
            self._coin_cooldown = {k: float(v) for k, v in (d.get("coin_cooldown") or {}).items()}
            self._strat_streak = {k: int(v) for k, v in (d.get("strat_streak") or {}).items()}
            self._strat_cooldown = {k: float(v) for k, v in (d.get("strat_cooldown") or {}).items()}
            n = sum(1 for v in self._coin_cooldown.values() if v > time.time())
            m = sum(1 for v in self._strat_cooldown.values() if v > time.time())
            print(f"[main] cooldown ricaricati: {n} coin, {m} strategie in panchina"
                  + (" (spenta in parita': non si applica)" if settings.BACKTEST_PARITY else ""))
        except Exception as exc:  # noqa: BLE001
            print(f"[main] cooldown non ricaricati: {exc}")

    def _save_adapt_state(self) -> None:
        now = time.time()
        # tieni solo i cooldown ancora attivi (pulizia)
        self._coin_cooldown = {k: v for k, v in self._coin_cooldown.items() if v > now}
        self._strat_cooldown = {k: v for k, v in self._strat_cooldown.items() if v > now}
        self.fb.set_rtdb("/adapt_state", {
            "coin_cooldown": self._coin_cooldown,
            "strat_streak": self._strat_streak,
            "strat_cooldown": self._strat_cooldown,
            "updated_at": now,
        })

    def _load_memory(self):
        from bot.core.models import MemoryReport
        doc = self.fb.get_doc("memory", "30", **kw_chi(self.fb, "memoria"))
        if not doc:
            return None
        try:
            return MemoryReport(**doc)
        except Exception:  # noqa: BLE001
            return None

    @staticmethod
    def _volatility_sigma(asset) -> float:
        """Stima grezza della volatilità in sigma da ATR/prezzo su 1h."""
        i = asset.ind("1h")
        if not i or not i.atr or not asset.price:
            return 0.0
        atr_pct = i.atr / asset.price
        # mappa atr_pct in "sigma": 1% ~ 1σ, 3% ~ 3σ (euristica documentata)
        return atr_pct / 0.01

    @staticmethod
    def _sentiment_size_factor(sentiment: float, direction: Direction) -> float:
        """Fattore di size in [SENTIMENT_TILT_FLOOR, 1.0] dal sentiment (0..1, 0.5
        neutro). Sentiment allineato alla direzione -> 1.0; contrario -> riduce fino
        al floor. Come il trend tilt: usa solo la parte CONTRARIA (min(0, align)),
        quindi puo' solo RIDURRE la size, mai aumentarla."""
        s = max(0.0, min(1.0, sentiment))
        align = (s - 0.5) * 2.0 if direction == Direction.LONG else (0.5 - s) * 2.0  # [-1,1]
        return max(settings.SENTIMENT_TILT_FLOOR,
                   1.0 + settings.SENTIMENT_TILT_STRENGTH * min(0.0, align))

    def _persist_risk_state(self) -> None:
        self.fb.set_rtdb("/risk_state", self.circuit_breakers.to_dict())

    def _publish_decision_status(self, extra: dict | None = None) -> None:
        """Pubblica su Firebase l'esito dell'ultima decisione (perché flat/aperto),
        così è leggibile dalla dashboard senza SSH."""
        status = dict(self.orchestrator.last_status)
        if extra:
            status.update(extra)
        if status:
            # I CONTEGGI dei rifiuti per motivo (25 set 2026, contratto §3.5):
            # del ciclo e delle ultime 24 ore, come liste [{motivo, n}] (niente
            # motivi come chiavi: il RTDB rifiuta `.#$[]/`). `rifiuti_24h_dal`
            # dice da quando conta la finestra (si azzera al riavvio).
            try:
                status["rifiuti_ciclo"] = self.orchestrator.rifiuti_ciclo()
                status["rifiuti_24h"] = self.orchestrator.rifiuti_24h()
                status["rifiuti_24h_dal"] = self.orchestrator.rifiuti_24h_dal
            except Exception:  # noqa: BLE001
                pass
            # GLI SCARTI SILENZIOSI (1 ott 2026): segnali caduti senza «[rifiuto]»
            # (esplorativa dietro una validata, secondo segnale sulla stessa
            # coin nello stesso giro). Chiavi nuove, i conteggi dei rifiuti sopra
            # non cambiano
            try:
                status["scarti_silenziosi_ciclo"] = self.orchestrator.scarti_silenziosi_ciclo()
                status["scarti_silenziosi_24h"] = self.orchestrator.scarti_silenziosi_24h()
            except Exception:  # noqa: BLE001
                pass
            self.fb.set_rtdb("/decision_status", status)

    # ------------------------------------------------------------------ #
    def evaluate_pending_trailing(self, now: float, window_h: float = 24.0,
                                  max_eval: int = 15, max_nuovi: int = 10) -> None:
        """B1 (learning dal paper): assegna il verdetto trailing (prematuro/protetto)
        alle uscite TRAILING recenti che non ce l'hanno ancora, dal prezzo SUCCESSIVO
        reale (Binance). Il dato si accumula sui trade -> il learning potra' usarlo.
        Gira sul VPS (ha Binance), non nel learning notturno su GitHub (geo-bloccato).

        Dal 26 set 2026 anche il controfattuale DOPO UNO STOP (`post_stop_verdict`
        'rumore'/'inversione' e `post_stop_mfe_r`, vedi `verdetto_post_stop`), e
        le candele sono del timeframe del TRADE, con una finestra in BARRE:
        `window_h` e' in ore del timeframe del bot (24h = 96 barre a 15m) e si
        scala col fattore del timeframe (96h per un trade a 1h). Prima si
        leggevano 300 candele di ORCHESTRATOR_TIMEFRAME e la finestra era di 24
        ore fisse: per un trade a 1h erano 24 barre invece di 96.

        LA CATTURA DEI DATI MANCANTI (1 ott 2026, `bot.learning.cattura`): sulle
        STESSE candele, tre misure in piu' (solo misura, nessuna decisione):
        il verdetto trailing alla maniera del gate (`trailing_verdict_gate`),
        cosa ha fatto il prezzo dopo l'uscita per OGNI uscita (`post_exit_*`) e
        il motore del gate rigiocato sul segnale (`motore_*`). I verdetti di
        sempre restano identici: stesso budget (`max_eval`), stesse regole. Un
        trade che aspetta SOLO le misure nuove scarica candele solo quando le 96
        barre dopo l'uscita sono chiuse (una volta, di solito) e con un budget
        suo (`max_nuovi` chiamate per giro). Scritture: nella stessa
        `logger.aggiorna` dei verdetti quando capitano insieme, altrimenti una
        per trade. Nessuna lettura Firestore (i trade vengono dalla cache)."""
        from bot.learning import cattura
        try:
            trades = self.logger.recent(limit=100)
        except Exception:  # noqa: BLE001
            return
        done = 0
        nuovi = 0
        chiamate_nuove = 0
        for t in trades:
            reason = t.get("exit_reason")
            # trailing_stop E scale_out: entrambi tagliano il "runner" prima del TP
            # finale -> il controfattuale (tenere fino a TP3?) allena il keep trailing.
            # stop_loss: il controfattuale post-stop (rumore/inversione).
            # Oltre `max_eval` verdetti scritti nel giro, i verdetti di sempre
            # aspettano il giro dopo (come prima, quando qui c'era un `break`).
            vecchio = False
            if done < max_eval:
                if reason in ("trailing_stop", "scale_out"):
                    vecchio = t.get("trailing_verdict") is None
                elif reason == "stop_loss":
                    vecchio = t.get("post_stop_verdict") is None
            quali = cattura.pendenti(t)
            if not vecchio and not quali:
                continue
            tp, sl, ex = t.get("take_profit_price"), t.get("stop_price"), t.get("exit_ts")
            if tp is None or sl is None or ex is None:
                vecchio = False   # dati mancanti per i verdetti di sempre
            if ex is None or (not vecchio and not quali):
                continue
            tf = t.get("timeframe") or settings.ORCHESTRATOR_TIMEFRAME
            tf_s = timeframe_hours(tf) * 3600.0
            window_s = window_h * 3600 * fattore_timeframe(tf)
            entry_ts = ex - float(t.get("duration_seconds", 0) or 0)
            # le candele arrivano fino a ORA: ne servono abbastanza da coprire
            # dall'ingresso (per `during`) a oggi, e almeno l'orizzonte del gate
            # (96 barre = HORIZON_BARS del motore) piu' un margine
            needed = max(96 + 8, int((now - entry_ts) / tf_s) + 8)
            if needed > 1000:
                continue   # troppo vecchio per le candele disponibili: non decidibile
            if not vecchio:
                # solo misure nuove: si scarica quando sono complete, col budget loro
                if chiamate_nuove >= max_nuovi or not cattura.pronto_per_post(t, now, tf_s):
                    continue
                chiamate_nuove += 1
            try:
                candles = self.price.get_candles(t.get("symbol", ""), tf, limit=needed)
            except Exception:  # noqa: BLE001
                continue
            during = [c for c in candles if entry_ts <= c.open_time.timestamp() <= ex]
            after = [c for c in candles if ex <= c.open_time.timestamp() <= ex + window_s]
            long = str(t.get("direction", "")).lower() == "long"
            scritto_vecchio = False
            # servono un paio di candele DOPO l'uscita per il controfattuale
            if vecchio and len(after) >= 2:
                scritto_vecchio = verdetti_classici(t, reason, during, after, now, ex,
                                                    window_s, long, tp, sl)
            scritto_nuovo = cattura.cattura_dopo_uscita(t, candles, during, after, now, tf,
                                                        tf_s, window_s, long)
            if not (scritto_vecchio or scritto_nuovo):
                continue
            try:
                # riscrive il doc coi campi nuovi E allinea la cache dei trade
                # (28 set 2026): `recent` non rilegge piu' Firestore a ogni candela
                self.logger.aggiorna(t)
                if scritto_vecchio:
                    done += 1
                else:
                    nuovi += 1
            except Exception:  # noqa: BLE001
                pass
        if done:
            print(f"[main] verdetti (trailing/post-stop) assegnati a {done} trade paper")
        if nuovi:
            print(f"[cattura] misure dopo l'uscita (post-uscita/motore/verdetto gate) "
                  f"aggiunte a {nuovi} trade paper")


    # ------------------------------------------------------------------ #
    def _publish_drift(self, trades: list[dict]) -> None:
        """Confronta il vissuto del paper con la promessa del gate e pubblica i
        verdetti su `drift/current`. Da li' due strade:
          * SUBITO: adaptation frena size/leva delle coppie in deriva (allocation);
          * alla passata successiva: optimize/discover leggono le derive CONFERMATE
            e le contano come fallimento -> auto-purge se anche la storia le boccia.
        E' l'anello che mancava: il paper non tara i parametri (li consumerebbe come
        training set) ma FALSIFICA cio' che il gate aveva promesso."""
        if not settings.DRIFT_ENABLED:
            return
        try:
            from bot.core.firebase_client import decode_pairs
            from bot.learning.drift import compute_drift, drifted_keys
            reg = self.fb.get_doc("strategy_registry", "validated", **kw_chi(self.fb, "registro")) or {}
            self._registro_cache = reg          # lo riusa il controllo orario
            # i pool del freno per gruppo (26 set 2026) hanno bisogno delle spec
            # generate (famiglia) e delle chiavi validate (riferimento promesso)
            doc = compute_drift(trades, decode_pairs(reg.get("pairs")),
                                specs=getattr(self.adaptation, "_generated_specs", None),
                                validated=reg.get("validated") or None)
            doc["updated_at"] = time.time()
            # DA QUANDO il freno globale e' acceso (25 set 2026, contratto §3.4):
            # `global.dal` e' l'istante del PRIMO verdetto `drift` consecutivo,
            # ereditato dal documento precedente finche' il verdetto non cambia.
            # Senza, ogni ora il documento diceva solo «drift», mai da quanto.
            glob = doc.get("global") or {}
            if glob.get("verdict") == "drift":
                prima = (self.fb.get_doc("drift", "current", **kw_chi(self.fb, "deriva")) or {}).get("global") or {}
                dal = prima.get("dal") if prima.get("verdict") == "drift" else None
                glob["dal"] = float(dal) if dal else doc["updated_at"]
            self.fb.set_doc("drift", "current", doc)
            self.adaptation._drift = doc          # effetto immediato, senza reload
            n = len(drifted_keys(doc))
            if n:
                print(f"[drift] {n} coppie in deriva confermata -> size/leva frenate, "
                      f"evidenza al gate alla prossima passata")
        except Exception as exc:  # noqa: BLE001
            print(f"[drift] calcolo saltato: {exc}")

    def _publish_referti(self, trades: list[dict]) -> None:
        """Aggrega i referti (post_mortem) dei trade chiusi per strategia, coin e
        direzione e pubblica su `learning/referti` le IPOTESI con regole
        dichiarate (bot/learning/referti.py). Il paper qui PROPONE soltanto: la
        discovery legge il documento e prova le ipotesi come varianti sulla
        storia, nel gate. Nessun parametro cambia da questo metodo (backlog F1/B8:
        il paper non e' un training set). Chiesto dal proprietario il 23 set 2026
        dopo 8 giorni di paper con 6 chiusi in perdita: «deve imparare e
        adattarsi tutti i giorni», ma con criterio."""
        try:
            from bot.learning.referti import aggiorna_storia, aggrega_referti, riassunto_ipotesi
            doc = aggrega_referti(trades)
            doc["updated_at"] = time.time()
            self.fb.set_doc("learning", "referti", doc)
            # la STORIA delle ipotesi (26 set 2026, J9): prima comparsa di ogni
            # «strategia|tipo», cosi' le regole dei referti si possono giudicare
            self.fb.set_doc("learning", "ipotesi_storia",
                            aggiorna_storia(self.fb.get_doc("learning", "ipotesi_storia", **kw_chi(self.fb, "referti")) or {},
                                            doc, time.time()))
            righe = riassunto_ipotesi(doc)
            if righe:
                print(f"[referti] {len(righe)} ipotesi dai referti del paper -> varianti "
                      f"al prossimo giro del gate: " + " | ".join(righe))
        except Exception as exc:  # noqa: BLE001
            print(f"[referti] calcolo saltato: {exc}")

    def _publish_calibration(self, trades: list[dict]) -> None:
        """Verifica che la confidenza dei segnali predica l'esito e pubblica il
        verdetto su `calibration/current`.

        La usiamo per modulare size e leva: se non predicesse nulla staremmo
        dimensionando le posizioni su un numero senza significato. Il verdetto
        RESTRINGE la sua influenza verso il neutro — mai la inverte."""
        if not settings.CALIBRATION_ENABLED:
            return
        from bot.learning.calibration import calibrate
        doc = calibrate(trades)
        doc["updated_at"] = time.time()
        self.fb.set_doc("calibration", "current", doc)
        self.adaptation._calibration = doc          # effetto immediato
        if doc.get("trust", 1.0) < 1.0:
            print(f"[calibrazione] {doc['verdict']}: {doc.get('note', '')} "
                  f"-> influenza confidenza x{doc['trust']:.2f}")

    def refresh_weights(self, now: float, orario: bool = False) -> None:
        """Ricalcola i pesi strategia×regime dai TRADE su Firestore (nessun Binance)
        e li salva. Stessa identica logica del job notturno (finestra 30g,
        metrics.compute_weights), ma ogni ora: cosi' le perdite recenti frenano una
        strategia in poche ore invece di aspettare la notte. E' aritmetica sul nostro
        registro (win/loss gia' scritti), quindi giralo pure sul VPS nel loop.

        `orario=True` SOLO dal ramo orario del loop (ogni 3600 s): e' il gancio
        del controllo (`_publish_controllo`) e del contatore errori_ciclo_1h, che
        non devono girare dopo ogni chiusura (25 set 2026)."""
        from bot.learning import metrics
        try:
            trades = self.logger.all_since(now - 30 * 86400)
            weights = metrics.compute_weights(trades)
            if weights:
                self.adaptation.save_weights(weights)   # save_weights ricarica anche in RAM
                print(f"[main] pesi ricalcolati: {len(weights)} coppie strat×regime "
                      f"da {len(trades)} trade (30g)")
            # DERIVA dopo i pesi e in un try SUO: e' diagnostica, un suo errore non
            # deve mai impedire il ricalcolo dei pesi (che e' il learning primario).
            try:
                self._publish_drift(trades)
            except Exception as exc:  # noqa: BLE001
                print(f"[drift] pubblicazione saltata: {exc}")
            # anche questa e' diagnostica: in un try suo, non deve fermare i pesi
            try:
                self._publish_calibration(trades)
            except Exception as exc:  # noqa: BLE001
                print(f"[calibrazione] pubblicazione saltata: {exc}")
            # REFERTI aggregati -> ipotesi per il gate: diagnostica, in un try suo,
            # non deve fermare i pesi. Il paper propone, il gate decide.
            try:
                self._publish_referti(trades)
            except Exception as exc:  # noqa: BLE001
                print(f"[referti] pubblicazione saltata: {exc}")
            # B2 — il TRAILING impara: keep del profit-lock per-strategia dai verdetti
            # (premature/protected + rumore vs inversione). Campione insufficiente ->
            # mappa senza quella strategia -> default globale validato dal gate.
            keep = metrics.compute_trailing_keep(trades)
            self.executor.trailing_keep = keep
            if keep:
                self.fb.set_rtdb("/trailing_keep", keep)   # visibilita' dashboard/debug
                print(f"[main] trailing keep adattato per {len(keep)} strategie: {keep}")
            # IL CONTROLLO ORARIO (25 set 2026): solo dal gancio orario, mai dal
            # ricalcolo dopo ogni chiusura; in un try suo, e' osservabilita'.
            if orario:
                try:
                    self.fb.set_rtdb("/bot_status/errori_ciclo_1h", self._errori_ciclo_1h(now))
                    self._publish_controllo(trades, now)
                except Exception as exc:  # noqa: BLE001
                    print(f"[controllo] pubblicazione saltata: {exc}")
        except Exception as exc:  # noqa: BLE001
            print(f"[main] refresh_weights fallito: {exc}")

    def _publish_controllo(self, trades: list[dict], now: float | None = None) -> None:
        """Il documento orario `dashboard/controllo` (+ specchio RTDB `/controllo`),
        dal contratto docs/controllo_schema.md: salute, paper, learning e le
        anomalie con i due semafori. E' cio' che la dashboard mostra ogni ora al
        posto di quattro comandi ops letti a mano (25 set 2026).

        Guard `_last_controllo_at` (>= 3300 s): una volta l'ora anche se il ramo
        orario venisse chiamato piu' spesso. Il documento vuole TUTTI i trade
        chiusi: dal 28 set 2026 arrivano dalla cache in memoria di `TradeLogger`
        (`all_since(0.0)`: nessuna lettura Firestore), e `carica_dati` non li
        rilegge quando li riceve. Il registro e' quello letto da `_publish_drift`
        un attimo prima (cache), altrimenti si legge come fa lui. Tutto in un
        try suo: un errore qui non tocca pesi, deriva o trading."""
        now = time.time() if now is None else now
        if now - self._last_controllo_at < 3300:
            return
        try:
            from bot.learning.controllo import (carica_dati, costruisci_controllo,
                                                pubblica_controllo)
            t0 = time.time()
            reg = self._registro_cache
            if reg is None:
                reg = self.fb.get_doc("strategy_registry", "validated", **kw_chi(self.fb, "registro")) or {}
            trades = self.logger.all_since(0.0)
            dati = carica_dati(self.fb, now, trades=trades, registro=reg,
                               cache_trade=getattr(self.logger, "ultima_verifica", None))
            doc = costruisci_controllo(dati, now, "bot", settings_da_bot=True,
                                       durata_ms=int((time.time() - t0) * 1000))
            pubblica_controllo(self.fb, doc)
            self._last_controllo_at = now
            m = doc["meta"]
            print(f"[controllo] pubblicato: sistema {m['semaforo_sistema']}, paper "
                  f"{m['semaforo_paper']}, {len(doc['salute'].get('anomalie') or [])} "
                  f"anomalie, {m['durata_ms']} ms"
                  + (f", sezioni fallite: {m['errori']}" if m.get("errori") else ""))
            # LA FOTO DEL GIORNO (29 set 2026): alla prima pubblicazione di ogni
            # giorno italiano, gli stessi `dati` diventano la foto del learning
            # su RTDB. Non solleva mai (fail-open dentro la funzione)
            self._foto_learning = foto_learning_giorno(self.fb, dati, now,
                                                       getattr(self, "_foto_learning", None))
            # LA RIGA DEL GIORNO (1 ott 2026): stessi `dati`, una scrittura al
            # giorno in Firestore `giorni/{data}`; non solleva mai
            scrivi_riga_del_giorno(self, dati, trades, now)
        except Exception as exc:  # noqa: BLE001
            print(f"[controllo] pubblicazione saltata: {exc}")

    def _timeframes_in_uso(self) -> set[str]:
        """I timeframe delle spec generate e delle esplorative in RAM (di solito
        {15m} o {15m, 1h}): dimensionano la finestra dell'ombra dei rifiutati
        (28 set 2026). Fail-open: vuoto se l'adattamento non li sa."""
        try:
            specs = dict(getattr(self.adaptation, "_generated_specs", {}) or {})
            specs.update(getattr(self.adaptation, "_esplorative_specs", {}) or {})
            return {str(v.get("timeframe")) for v in specs.values()
                    if isinstance(v, dict) and v.get("timeframe")}
        except Exception:  # noqa: BLE001
            return set()

    # ------------------------------------------------------------------ #
    def _manutenzione_oraria(self, now: float) -> None:
        """Il ramo orario delle LETTURE FIRESTORE (28 set 2026, dopo la quota
        esaurita alle 06:18 UTC): stampa il contatore delle ultime 24 ore per
        chiamante (`[firebase] letture ultime 24 h: ...`), fa la verifica
        giornaliera della cache dei trade (conteggio + ricarica intera, vedi
        `TradeLogger.manutenzione`) e una volta al giorno chiude i segnali
        rifiutati in attesa da piu' di 5 giorni (`rifiutati.chiudi_scaduti`).
        Ogni pezzo in un try suo: e' manutenzione, non deve fermare il ciclo."""
        try:
            if hasattr(self.fb, "letture"):
                print(riga_letture(self.fb.letture(now)))
        except Exception as exc:  # noqa: BLE001
            print(f"[firebase] contatore letture non stampato: {exc}")
        try:
            self.logger.manutenzione(now)
        except Exception as exc:  # noqa: BLE001
            print(f"[trades] manutenzione della cache saltata: {exc}")
        try:
            if now - getattr(self, "_scaduti_at", 0.0) >= 86400:
                self._scaduti_at = now
                rifiutati.chiudi_scaduti(self.fb, now)
        except Exception as exc:  # noqa: BLE001
            print(f"[rifiutati] passata degli scaduti saltata: {exc}")

    def _vecchio_sistema_fermo(self) -> bool:
        """IL VECCHIO SISTEMA FERMO (audit del 26 novembre 2026, salute-4). Con `ops/gate_fermo` (la ricerca del gate ferma dal 13
        ottobre 2026; `GATE_FERMO_IGNORA=1` la riaccende) il giro del vecchio sistema non parte: niente regime, scansioni, verdetti
        del trailing e dei rifiutati, pesi, controllo orario, ricarica del registro e ciclo di trading. Prima, ogni giorno, sei
        scansioni da circa 154 secondi l'una tenevano fermo il ciclo (e con lui le protezioni del demo), con circa 3.400 richieste
        a Binance e 3.900 letture Firestore che non servivano a niente (misure dell'audit sui log 0743-0775; le letture anche
        nella riga «letture ultime 24 h» della risposta 0777: 3.915, tutte del vecchio sistema).

        Solo se il vecchio paper non ha niente aperto: con posizioni o ordini limite aperti il giro resta quello di prima (stop,
        take profit, scadenze vanno gestiti). Paper, demo, conto vero, eventi e battito non c'entrano: girano fuori da questo
        giro e restano identici. Fail-open come `ricerca_ferma`: nel dubbio il vecchio giro parte, come prima. Il documento del
        controllo orario (`dashboard/controllo`), senza il bot, lo ripubblica il ripiego di GitHub (`scripts/state_snapshot.py
        --publish-controllo`, quando quello del bot ha piu' di 90 minuti), che rilegge da Firestore tutti i vecchi trade."""
        try:
            fermo = ricerca_ferma() is not None
            if fermo and (getattr(self.executor, "open_positions", None) or getattr(self.executor, "ordini_limite", None)):
                fermo = False
        except Exception:  # noqa: BLE001
            fermo = False
        if fermo != getattr(self, "_vecchio_fermo_stampato", None):
            self._vecchio_fermo_stampato = fermo
            print("[main] vecchio sistema FERMO (ops/gate_fermo, nessuna posizione del vecchio paper): niente regime, scansioni, "
                  "pesi, controllo orario e ciclo di trading; restano i suoi comandi dalla dashboard. Paper, demo, conto vero "
                  "ed eventi girano come prima" if fermo else
                  "[main] vecchio sistema acceso: regime, scansioni, pesi, controllo orario e ciclo di trading girano")
        return fermo

    def _giro_vecchio_fermo(self, now: float) -> None:
        """Il giro del vecchio sistema quando e' fermo (`_vecchio_sistema_fermo`): restano i suoi comandi dalla dashboard, come
        nel ciclo di trading (una richiesta di chiusura senza posizioni si azzera; il pulsante STOP si consuma e si conferma una
        volta, `_emergency_close`), e una volta l'ora il contatore delle letture Firestore nel log, che misura il risparmio,
        `/bot_status/state` («running») e `/bot_status/dry_run` (``settings.DRY_RUN``; revisione del 27 novembre 2026, problema
        218): li scriveva `refresh_regime`; il chip «VIVO» in cima alla dashboard (TopVitals.tsx) vuole il primo, la riga
        «DRY_RUN» in cima allo stato (scripts/state_snapshot.py) e la dashboard (ReconcilerStatus.tsx) il secondo; restano giusti
        anche se qualcuno cancella `/bot_status` (scripts/reset_paper.py)."""
        close_req = self.fb.get_rtdb("/commands/close_position") or {}
        if isinstance(close_req, dict) and close_req:
            self.fb.set_rtdb("/commands/close_position", None)
        if self.bot_state() is BotState.EMERGENCY:
            self._emergency_close()
        if now - getattr(self, "_orario_vecchio_fermo_at", 0.0) >= 3600:
            self._orario_vecchio_fermo_at = now
            self.fb.set_rtdb("/bot_status/state", "running")
            self.fb.set_rtdb("/bot_status/dry_run", settings.DRY_RUN)
            try:
                if hasattr(self.fb, "letture"):
                    print(riga_letture(self.fb.letture(now)))
            except Exception as exc:  # noqa: BLE001
                print(f"[firebase] contatore letture non stampato: {exc}")

    # ------------------------------------------------------------------ #
    def _conti_come_demo(self, *nomi: str) -> None:
        """I conti paper di queste strategie, subito dopo la loro decisione (come i demo). Non solleva mai."""
        try:
            for gruppo in getattr(self, "conti_paper", None) or ():
                gruppo.tick(time.time(), *nomi)
        except Exception as exc:  # noqa: BLE001
            print(f"[main] conti paper come il demo: {exc}")

    def _fra_un_giro_e_l_altro(self, conto_vero: bool = True) -> None:
        """Fra il giro di un paper (o di un conto) e l'altro, dal 25 dicembre 2026. A mezzanotte ogni paper che ribilancia scarica per 4-5
        minuti e il giro intero ne dura circa 14: senza questo il conto vero restava tutto quel tempo senza stop e senza pulsante (punto 14
        del primo avvio) e il segnale di vita taceva. Il conto vero rigira solo se dal suo ultimo giro è passato almeno un minuto (nei
        giri normali mai). Non solleva mai."""
        try:
            now = time.time()
            segnale = getattr(self, "segnale_di_vita", None)
            if segnale is not None:
                segnale.batti(now)
            ultimo = getattr(self, "_conto_vero_girato", None)
            if conto_vero and self.conto_vero is not None and ultimo is not None and now - ultimo >= 60:
                try:
                    self.conto_vero.tick(now)
                finally:
                    self._conto_vero_girato = time.time()
        except Exception as exc:  # noqa: BLE001
            print(f"[main] errore fra un giro e l'altro: {exc}")

    def run(self, max_iterations: int | None = None, sleep_s: float = 30.0) -> None:
        # il riconciliatore confronta il vecchio esecutore con Binance: con il ramo reale bloccato (executor.py, _init_binance) non c'e'
        # niente da confrontare anche con DRY_RUN falso (revisione dell'8 novembre 2026, problema 63)
        if not getattr(self.executor, "dry_run", True) and self.reconciler.start():
            print(f"[main] reconciler attivo (ogni "
                  f"{settings.RECONCILE_INTERVAL_SECONDS:g}s)")
        print(f"[main] avvio bot @ {datetime.now(timezone.utc).isoformat()} "
              f"DRY_RUN={settings.DRY_RUN}")
        self._replay_unlogged()   # recupera log a meta' PRIMA di riconciliare
        self.reconcile_equity()
        self._publish_avvio()     # avviato_at + anello /avvii (controllo orario)
        self._load_adapt_state()
        self._load_selettore()    # l'ombra del selettore (solo annota, non decide)
        # esce dalla manutenzione: il bot e' di nuovo su -> il monitoraggio "offline"
        # torna attivo da solo (vedi scripts/monitor.py).
        self.fb.set_rtdb("/commands/maintenance", False)
        # stream prezzi: iscritto alle posizioni RIPRISTINATE dal restart
        if self.stream is not None:
            self.stream.start()
            self._sync_stream_symbols()
        self.notifier.send(f"🟢 Bot avviato (DRY_RUN={settings.DRY_RUN})")
        it = 0
        while max_iterations is None or it < max_iterations:
            now = time.time()
            try:
                # IL VECCHIO SISTEMA FERMO (audit del 26 novembre 2026, salute-4): con ops/gate_fermo e niente di aperto nel
                # vecchio paper restano solo i suoi comandi dalla dashboard (`_vecchio_sistema_fermo`); paper, demo, conto vero,
                # eventi e battito, qui sotto, non cambiano
                if self._vecchio_sistema_fermo():
                    self._giro_vecchio_fermo(now)
                else:
                    # ricarica pesi + parametri ottimizzati (dal job notturno) ogni 6h
                    # rete di sicurezza: verdetto trailing (B1) ~ogni barra, cosi' i verdetti
                    # disponibili vengono scritti in fretta anche senza nuove chiusure.
                    if now - self.last_trailing_eval >= self._decision_interval_s:
                        self.evaluate_pending_trailing(now)
                        self.last_trailing_eval = now
                        # e l'esito simulato dei segnali RIFIUTATI (26 set 2026, J6):
                        # stessa fonte di candele, al massimo 20 chiamate per giro
                        try:
                            rifiutati.valuta_pendenti(self.fb, self.price.get_candles, now,
                                                      timeframes=self._timeframes_in_uso())
                        except Exception as exc:  # noqa: BLE001
                            print(f"[rifiutati] valutazione saltata: {exc}")
                    # RETE DI SICUREZZA tempo-based: ricalcolo orario cosi' il recupero
                    # in prova (probation, tempo-dipendente) avanza anche senza chiusure.
                    # Il ricalcolo PRINCIPALE e' event-driven: subito dopo ogni trade
                    # chiuso (vedi dopo trading_cycle).
                    # Il ramo orario ha un SUO orologio (`last_orario`): quello dei pesi
                    # viene azzerato dal ricalcolo dopo ogni chiusura, e con una
                    # chiusura all'ora il ramo non partiva mai -> il controllo orario
                    # e' rimasto fermo 2 h 43 la mattina del 25 set 2026 (screenshot
                    # del proprietario) mentre il bot era vivo e imparava a ogni trade.
                    if now - self.last_orario >= 3600:
                        # la manutenzione delle letture PRIMA del controllo (28 set
                        # 2026): la verifica giornaliera della cache dei trade deve
                        # essere gia' fatta quando il controllo la pubblica
                        self._manutenzione_oraria(now)
                        # il prezzo di BTC all'inizio del paper (28 set 2026): una
                        # volta sola, PRIMA del controllo che lo pubblica
                        self._btc_inizio_paper(now)
                        # `orario=True`: SOLO qui parte il controllo orario (mai dal
                        # ricalcolo dopo ogni chiusura, qui sotto)
                        self.refresh_weights(now, orario=True)
                        self.last_weight_refresh = now
                        self.last_orario = now
                    # ricarica il REGISTRO validato (coppie GATE 1 + specs generate +
                    # params) OGNI ORA: cosi' il bot aggancia in fretta le nuove coppie
                    # validate e il flag "ready" appena la copertura cresce, senza
                    # aspettare 6h. Costo trascurabile (pochi doc). L'orario override.
                    if now - self.last_adapt_reload >= settings.ADAPT_RELOAD_SECONDS:
                        self.adaptation.load_weights()
                        self.adaptation.load_params()
                        self.adaptation.load_generated()
                        # e il modello del selettore in ombra (25 set 2026): stesso
                        # ritmo del registro, stesso «fail-open» (dentro ha il suo try)
                        self._load_selettore()
                        self.last_adapt_reload = now
                    # e fra un'ora e l'altra, APPENA il gate riscrive il registro
                    # (26 set 2026): una domanda al minuto, vedi il metodo
                    self._ricarica_registro_se_cambiato(now)
                    if now - self.last_regime >= settings.REGIME_INTERVAL_MINUTES * 60 or not self.regime:
                        self.refresh_regime(now)
                    self.maybe_scan(now)
                    self.trading_cycle(now)
                    # LEARNING EVENT-DRIVEN: se in questo ciclo si e' chiuso un trade
                    # (determinato dalla strategia), ricalcola i pesi SUBITO invece di
                    # aspettare la finestra oraria -> adattamento immediato ad ogni esito.
                    if self._closed_this_cycle:
                        # 1) assegna i verdetti trailing ora disponibili (premature/protected
                        #    definitivi appena ci sono 2 candele dopo l'uscita), poi
                        # 2) ricalcola i pesi + il trailing-keep con i dati freschi.
                        self.evaluate_pending_trailing(time.time())
                        self.last_trailing_eval = time.time()
                        self.refresh_weights(time.time())
                        self.last_weight_refresh = time.time()
                        self._closed_this_cycle = False
            except Exception as exc:  # noqa: BLE001
                print(f"[main] errore nel ciclo: {exc}")
                # contato: il controllo orario pubblica quanti nell'ultima ora
                # (/bot_status/errori_ciclo_1h) e avvisa oltre 3 (25 set 2026)
                self._errori_ciclo.append(time.time())
            finally:
                # minuti di stream giu' per la riga del giorno (1 ott 2026): una
                # STIMA dichiarata, il tempo fra due iterazioni in cui lo stream
                # risulta non sano (risoluzione: un giro del loop, ~30 s)
                try:
                    _t = time.time()
                    _prima = getattr(self, "_stream_check_at", None) or _t
                    self._stream_check_at = _t
                    if self.stream is not None and not self.stream.is_healthy():
                        conta_giorno(self, "stream_giu_s", max(0.0, _t - _prima), _t)
                except Exception:  # noqa: BLE001
                    pass
                # heartbeat SEMPRE aggiornato a ogni iterazione, anche se il ciclo
                # ha lanciato un'eccezione o lo scan ha bloccato a lungo: indica
                # "il loop è vivo", non "il ciclo è andato a buon fine".
                self.fb.set_rtdb("/bot_status/heartbeat", time.time())
                self._fra_un_giro_e_l_altro(conto_vero=False)
            # il paper di F5 fuori dal ciclo di trading: un suo errore non lo tocca, e lo STOP del vecchio paper non lo
            # ferma (ha l'interruttore suo)
            # L'ORDINE DEI GIRI (audit del 26 novembre 2026, ordini-7 e salute-2): ogni conto subito dopo il paper di cui esegue
            # la decisione, prima degli altri paper. A mezzanotte ogni paper che ribilancia scarica le candele di circa 500
            # contratti per 4-5 minuti: prima il demo aspettava anche G11 e G1 neutra e mandava gli ordini circa 9 minuti dopo il
            # prezzo del paper di G1, e il lunedi' il conto vero sarebbe partito circa 14 minuti dopo il prezzo di F5 (00:23 contro
            # 00:09; orari dei log 0727-0775 nell'audit). Il conto vero legge solo la decisione di F5 (data/paper_f5.json, di
            # nuovo dal 3 dicembre 2026, decisione del proprietario; dal 28 novembre al 3 dicembre quella di G1, dal 25 al 28 F5;
            # niente eventi sul conto vero): gira subito dopo il paper di F5, prima del paper di G1 e del demo, che legge il file
            # di G1 e, con ops/demo_binance_eventi_acceso, le operazioni a eventi del giro prima, come prima (tests/test_main_audit.py).
            try:
                self.paper_f5.tick(time.time())
            except Exception as exc:  # noqa: BLE001
                print(f"[paper_f5] errore: {exc}")
            self._fra_un_giro_e_l_altro(conto_vero=False)       # il conto vero gira subito dopo le F5 con la tendenza
            # F5 con la tendenza e con i due tetti subito dopo F5 (23 dicembre 2026; prima giravano dopo G1 e il demo, il lunedì 5 minuti
            # più tardi): partono dalla sua decisione appena presa, senza scaricare niente, e il conto vero qui sotto può eseguire quella
            # con il tetto al 50% (`conto_vero.STRATEGIA_TENDENZA`, pronta e spenta) allo stesso prezzo del paper
            try:
                self.paper_f5t.tick(time.time())
            except Exception as exc:  # noqa: BLE001
                print(f"[paper_f5t] errore: {exc}")
            try:
                self.paper_f5tc.tick(time.time())
            except Exception as exc:  # noqa: BLE001
                print(f"[paper_f5tc] errore: {exc}")
            try:
                self.paper_f5tb.tick(time.time())
            except Exception as exc:  # noqa: BLE001
                print(f"[paper_f5tb] errore: {exc}")
            try:
                if self.conto_vero is None:
                    self.conto_vero = crea_conto_vero(self.fb)
                if self.conto_vero is not None:
                    self.conto_vero.tick(time.time())
            except Exception as exc:  # noqa: BLE001
                print(f"[conto_vero] errore: {exc}")
            self._conto_vero_girato = time.time()
            # il secondo conto demo esegue la decisione del paper con il tetto al 50% (F5TB): prima del paper di G1, che a mezzanotte
            # scarica per 4-5 minuti, come ogni conto subito dopo il paper che esegue (audit del 26 novembre 2026, ordini-7); un suo
            # errore non ferma il giro
            try:
                self.demo_f5tc.tick(time.time())
            except Exception as exc:  # noqa: BLE001
                print(f"[demo_binance_2] errore: {exc}")
            self._conti_come_demo("f5", "f5t", "f5tc", "f5tb")
            try:
                self.paper_f5tl.tick(time.time())
            except Exception as exc:  # noqa: BLE001
                print(f"[paper_f5tl] errore: {exc}")
            self._conti_come_demo("f5tl")
            self._fra_un_giro_e_l_altro()
            try:
                self.paper_g1.tick(time.time())
            except Exception as exc:  # noqa: BLE001
                print(f"[paper_g1] errore: {exc}")
            self._fra_un_giro_e_l_altro()
            try:
                self.demo_g1.tick(time.time())
            except Exception as exc:  # noqa: BLE001
                print(f"[demo_binance] errore: {exc}")
            self._conti_come_demo("g1")
            try:
                if getattr(self, "reti", None) is not None:
                    self.reti.tick(time.time(), self.paper_f5, self.paper_g1, self.paper_f5tl)
            except Exception as exc:  # noqa: BLE001
                print(f"[paper_rete] errore: {exc}")
            try:
                if getattr(self, "tendenza", None) is not None:
                    self.tendenza.tick(time.time())
            except Exception as exc:  # noqa: BLE001
                print(f"[paper_tendenza] errore: {exc}")
            try:
                if getattr(self, "crolli", None) is not None:
                    self.crolli.tick(time.time())
            except Exception as exc:  # noqa: BLE001
                print(f"[paper_crolli] errore: {exc}")
            self._fra_un_giro_e_l_altro()
            # G1T e G1TM subito dopo G1 e il demo: partono dalla decisione di G1 appena presa (nessuno scaricamento, pochi secondi),
            # cosi' comprano quasi alla stessa ora di G1 (revisione del 19 dicembre 2026, C401 e C402)
            try:
                self.paper_g1t.tick(time.time())
            except Exception as exc:  # noqa: BLE001
                print(f"[paper_g1t] errore: {exc}")
            self._conti_come_demo("g1t")
            self._fra_un_giro_e_l_altro()
            try:
                self.paper_g1tm.tick(time.time())
            except Exception as exc:  # noqa: BLE001
                print(f"[paper_g1tm] errore: {exc}")
            self._conti_come_demo("g1tm")
            self._fra_un_giro_e_l_altro()
            try:
                self.paper_g11.tick(time.time())
            except Exception as exc:  # noqa: BLE001
                print(f"[paper_g11] errore: {exc}")
            self._conti_come_demo("g11")
            self._fra_un_giro_e_l_altro()
            # la miscela F5 e G11 del conto vero (bot/portafoglio/miscela.py, spenta finché `conto_vero.STRATEGIA` è «F5»): decide con
            # il file di G11 del giorno, quindi il conto vero gira una seconda volta subito dopo il paper di G11, come ogni conto dopo il
            # paper di cui esegue la decisione (audit del 26 novembre 2026, ordini-7; revisione del 18 dicembre, C389). Con F5 niente.
            try:
                if self.conto_vero is not None and getattr(self.conto_vero, "STRATEGIA", None) == "F5+G11":
                    self.conto_vero.tick(time.time())
            except Exception as exc:  # noqa: BLE001
                print(f"[conto_vero] errore: {exc}")
            try:
                self.paper_g1n.tick(time.time())
            except Exception as exc:  # noqa: BLE001
                print(f"[paper_g1n] errore: {exc}")
            self._conti_come_demo("g1n")
            self._fra_un_giro_e_l_altro()
            try:
                self.paper_eventi.tick(time.time())
            except Exception as exc:  # noqa: BLE001
                print(f"[paper_eventi] errore: {exc}")
            self._fra_un_giro_e_l_altro()
            it += 1
            if max_iterations is not None and it >= max_iterations:
                break
            time.sleep(sleep_s)


def main() -> None:
    from bot.config import controlla_avvio
    controlla_avvio(settings)
    TradingBot().run()


if __name__ == "__main__":
    main()
