"""
Connectivity check per la CI (GitHub Actions).
(re-run trigger v2)

A differenza di verify_keys (che è informativo e non fallisce mai), questo script
ESCE CON CODICE != 0 se la connessione a Firebase non funziona — così l'esito del
workflow è un segnale binario per "GitHub riesce a comunicare con Firebase?".

Non stampa MAI valori segreti. Pensato per girare dentro GitHub Actions con i
GitHub Secrets iniettati come variabili d'ambiente.
"""
from __future__ import annotations

import sys

from bot.config import settings

OK = "✅ OK"
FAIL = "❌ FAIL"
SKIP = "➖ assente"


#: i controlli falliti di questo giro, per il riepilogo finale
_FALLITI: list[str] = []


def _line(name: str, status: str, detail: str = "") -> None:
    print(f"{status:<12} {name}" + (f"  — {detail}" if detail else ""))
    if status == FAIL:
        _FALLITI.append(name)


def _di_permesso(exc: BaseException) -> bool:
    """Vero se l'errore dice «non hai il permesso», e non rete caduta, quota finita o altro (C460)."""
    nomi = {c.__name__ for c in type(exc).__mro__}
    return bool(nomi & {"PermissionDenied", "PermissionDeniedError", "Unauthenticated", "UnauthenticatedError", "Forbidden", "Unauthorized"})


def _solo_lettura(fb) -> bool:
    """Vero se la chiave di GitHub NON puo' scrivere (il proprietario, 13 dicembre 2026: i lavori di GitHub possono solo leggere Firebase;
    chi scrive potrebbe approvare da se' la versione del conto vero, problema 54). Si prova a scrivere in `_healthcheck`: deve
    essere rifiutato per permesso su Realtime Database e su Firestore; un altro errore non prova niente."""
    prove = {"Firestore": lambda: fb.set_doc("_healthcheck", "github_ci", {"ok": True, "src": "github_actions"})}
    if settings.FIREBASE_RTDB_URL:
        prove["RTDB"] = lambda: fb._db.reference("/_healthcheck/github_ci").set({"ok": True})   # set_rtdb nasconde l'errore
    scritti, dubbi = [], []
    for nome, scrivi in sorted(prove.items()):
        try:
            scrivi()
            scritti.append(nome)
        except Exception as exc:  # noqa: BLE001
            if not _di_permesso(exc):
                dubbi.append(f"{nome}: {type(exc).__name__}")
    _line("Firebase, sola lettura", FAIL if scritti or dubbi else OK,
          f"la chiave puo' ancora scrivere su {' e '.join(scritti)}: e' quella piena, va cambiata" if scritti else
          f"non provato, un altro errore ({', '.join(dubbi)}): rilanciare" if dubbi else
          "scritture rifiutate per permesso, come deve essere")
    return not (scritti or dubbi)


def check_firebase() -> bool:
    """Ritorna True se Firebase si legge e non si puo' scrivere (dal 25 dicembre 2026; prima lettura e scrittura)."""
    if not settings.FIREBASE_SERVICE_ACCOUNT:
        _line("Firebase", FAIL, "secret FIREBASE_SERVICE_ACCOUNT NON impostato")
        return False
    try:
        from bot.core.firebase_client import resolve_service_account
        if resolve_service_account(settings.FIREBASE_SERVICE_ACCOUNT) is None:
            raise ValueError("vuoto")
    except Exception as exc:  # noqa: BLE001
        _line("Firebase", FAIL, f"FIREBASE_SERVICE_ACCOUNT non valido: {str(exc)[:60]}")
        return False
    try:
        from bot.core.firebase_client import FirebaseClient
        fb = FirebaseClient()
        if not fb.is_live:
            _line("Firebase", FAIL, "init non riuscito (credenziali/permessi)")
            return False
        fb.get_doc("dashboard", "controllo")            # Firestore: solleva se la lettura non e' ammessa
        dettaglio, letto = "Firestore letto", True
        if settings.FIREBASE_RTDB_URL:
            letto = isinstance(fb.get_rtdb("/bot_status"), dict)
            dettaglio += " + RTDB letto" if letto else " (RTDB: /bot_status non letto)"
        else:
            dettaglio += " (RTDB_URL assente — impostalo per lo stato live)"
        _line("Firebase, lettura", OK if letto else FAIL, dettaglio)
        return _solo_lettura(fb) and letto
    except Exception as exc:  # noqa: BLE001
        _line("Firebase", FAIL, str(exc)[:140])
        return False


def info_others() -> None:
    """Controlli informativi (non bloccanti) degli altri servizi."""
    import requests
    # Anthropic (serve al learning notturno + orchestratore)
    if settings.ANTHROPIC_API_KEY:
        try:
            import anthropic
            # STESSE intestazioni del client vero (`bot.ai.client`), non un client
            # costruito a mano: una prova che chiama l'API in modo diverso da come
            # la chiama il sistema risponde a un'altra domanda. E' lo stesso errore
            # gia' pagato con la sonda sui segnali, che contava su candele da un'ora
            # mentre il bot gira a quindici minuti.
            from bot.ai.client import _headers
            from bot.ai.spesa import registra
            resp = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY,
                                       default_headers=_headers()).messages.create(
                model=settings.ANTHROPIC_MODEL, max_tokens=5,
                messages=[{"role": "user", "content": "ping"}])
            # anche la prova si paga (poco): nel conto della spesa AI (29 set
            # 2026). Non solleva, quindi non puo' trasformare un OK in FAIL.
            registra(resp, "ai-connettivita")
            ws = " (workspace impostato)" if settings.ANTHROPIC_WORKSPACE_ID else ""
            _line("Anthropic", OK, f"model={settings.ANTHROPIC_MODEL}{ws}")
        except Exception as exc:  # noqa: BLE001
            # messaggio completo per diagnosi (nessun segreto qui)
            _line("Anthropic", FAIL, f"model={settings.ANTHROPIC_MODEL} :: {str(exc)[:300]}")
    else:
        _line("Anthropic", SKIP)
    # Telegram (alert)
    if settings.TELEGRAM_BOT_TOKEN and settings.TELEGRAM_CHAT_ID:
        try:
            r = requests.get(
                f"https://api.telegram.org/bot{settings.TELEGRAM_BOT_TOKEN}/getMe", timeout=10)
            _line("Telegram", OK if r.status_code == 200 else FAIL, f"HTTP {r.status_code}")
        except Exception as exc:  # noqa: BLE001
            _line("Telegram", FAIL, str(exc)[:100])
    else:
        _line("Telegram", SKIP)

    # Binance Futures — endpoint PUBBLICI (nessuna chiave): klines + futures-data.
    try:
        r = requests.get("https://fapi.binance.com/fapi/v1/klines",
                         params={"symbol": "BTCUSDT", "interval": "1d", "limit": 2}, timeout=10)
        ok = r.status_code == 200 and isinstance(r.json(), list)
        _line("Binance klines (pubblico)", OK if ok else FAIL, f"HTTP {r.status_code}")
    except Exception as exc:  # noqa: BLE001
        _line("Binance klines (pubblico)", FAIL, str(exc)[:100])
    try:
        r = requests.get("https://fapi.binance.com/futures/data/globalLongShortAccountRatio",
                         params={"symbol": "BTCUSDT", "period": "1h", "limit": 1}, timeout=10)
        ok = r.status_code == 200 and isinstance(r.json(), list)
        _line("Binance futures-data OI/LS (pubblico)", OK if ok else FAIL, f"HTTP {r.status_code}")
    except Exception as exc:  # noqa: BLE001
        _line("Binance futures-data OI/LS (pubblico)", FAIL, str(exc)[:100])

    # CoinGecko — fonte sentiment GRATUITA e senza chiave (sostituisce LunarCrush).
    try:
        r = requests.get("https://api.coingecko.com/api/v3/coins/bitcoin",
                         params={"localization": "false", "tickers": "false",
                                 "market_data": "false", "community_data": "false",
                                 "developer_data": "false"}, timeout=10)
        ok = r.status_code == 200 and "sentiment_votes_up_percentage" in r.json()
        _line("CoinGecko sentiment (gratis)", OK if ok else FAIL, f"HTTP {r.status_code}")
    except Exception as exc:  # noqa: BLE001
        _line("CoinGecko sentiment (gratis)", FAIL, str(exc)[:100])

    # LunarCrush / Coinglass / NewsAPI — testati solo se la chiave è presente.
    if settings.LUNARCRUSH_API_KEY:
        h = {"Authorization": f"Bearer {settings.LUNARCRUSH_API_KEY}"}
        try:
            # prova endpoint per-coin; se non-200 prova la lista (spesso nel free tier)
            r = requests.get("https://lunarcrush.com/api4/public/coins/BTC/v1",
                             headers=h, timeout=10)
            detail = f"coins/BTC -> HTTP {r.status_code}"
            if r.status_code != 200:
                r2 = requests.get("https://lunarcrush.com/api4/public/coins/list/v1",
                                  headers=h, timeout=10)
                detail += f" | coins/list -> HTTP {r2.status_code}"
                ok = r2.status_code == 200
            else:
                ok = True
            _line("LunarCrush (opzionale)", OK if ok else FAIL, detail)
        except Exception as exc:  # noqa: BLE001
            _line("LunarCrush", FAIL, str(exc)[:100])
    else:
        _line("LunarCrush (opzionale)", SKIP)

    if settings.COINGLASS_API_KEY:
        try:
            r = requests.get("https://open-api-v3.coinglass.com/api/futures/supported-coins",
                             headers={"coinglassSecret": settings.COINGLASS_API_KEY}, timeout=10)
            _line("Coinglass (opzionale)", OK if r.status_code == 200 else FAIL, f"HTTP {r.status_code}")
        except Exception as exc:  # noqa: BLE001
            _line("Coinglass (opzionale)", FAIL, str(exc)[:100])
    else:
        _line("Coinglass (opzionale)", SKIP)

    if settings.NEWSAPI_KEY:
        try:
            r = requests.get("https://newsapi.org/v2/everything",
                             params={"q": "bitcoin", "pageSize": 1, "apiKey": settings.NEWSAPI_KEY},
                             timeout=10)
            _line("NewsAPI", OK if r.status_code == 200 else FAIL, f"HTTP {r.status_code}")
        except Exception as exc:  # noqa: BLE001
            _line("NewsAPI", FAIL, str(exc)[:100])
    else:
        _line("NewsAPI", SKIP)


def main() -> int:
    print("=" * 60)
    print("CONNECTIVITY CHECK (eseguito da GitHub Actions)")
    print("Nessun valore segreto viene stampato.")
    print("=" * 60)
    firebase_ok = check_firebase()
    info_others()
    print("=" * 60)
    # IL RIEPILOGO DEI FALLITI, e non e' cosmetica. Il 19 settembre questo script
    # ha stampato «RISULTATO: GitHub <-> Firebase OK ✅» mentre la chiave Anthropic
    # era morta da sei giorni: chi guardava solo l'ultima riga — o il pallino verde
    # del workflow — vedeva un sistema sano. Il codice d'uscita resta legato a
    # Firebase (e' il contratto di questo controllo), ma cio' che e' rotto va
    # NOMINATO, non lasciato a chi scorre venti righe all'indietro.
    if _FALLITI:
        print(f"⚠️  {len(_FALLITI)} controlli FALLITI: {' · '.join(_FALLITI)}")
        print("   (il codice d'uscita riguarda solo Firebase: un fallimento qui non")
        print("    ferma il workflow, ma qualcosa NON funziona e va guardato)")
    if firebase_ok:
        print("RISULTATO: GitHub ↔ Firebase OK ✅")
        return 0
    print("RISULTATO: GitHub NON riesce a comunicare con Firebase ❌")
    print("→ Controlla il secret FIREBASE_SERVICE_ACCOUNT (Settings → Secrets → Actions).")
    return 1


if __name__ == "__main__":
    sys.exit(main())
