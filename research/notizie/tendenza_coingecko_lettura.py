"""Prova 255 (TC): la lettura delle prime entrate nella lista «di tendenza» di CoinGecko.

Regole: `research/programma7/DUECENTOCINQUANTACINQUESIMA.md`, punti 1, 2 e 6. Dato: `research/notizie/archivio/tendenze.csv`
(ora UTC scritta, posizione, id, sigla, nome, rango), scritto a ogni giro da `research/notizie/raccolta.py`.

Si lancia con: python3 -m research.notizie.tendenza_coingecko_lettura
Scrive in `research/notizie/tendenze_coingecko/`: un foglio per giorno (`AAAA-MM-GG.md`, solo in aggiunta: una riga scritta non si
cambia, le righe nuove vanno sotto con la loro ora) e `LETTURA.md` (riepilogo, si riscrive). Va committato a ogni giro.
Non guarda nessun prezzo: il filtro sul volume (punto 3) e i rendimenti stanno in `tendenza_coingecko_misura.py`.

Non è una prova del registro: non cambia le regole, le applica. Le scelte di lettura sono scritte in fondo a LETTURA.md.
Solo gli eventi con l'ora vera dal 18 dicembre 2026 in poi; le righe fino al 17 dicembre non si usano per nessun rendimento
(si usano solo come memoria dei «7 giorni prima»).
"""
from __future__ import annotations

import bisect
import csv
import json
import re
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Callable, Dict, List, Optional, Tuple

RADICE = Path(__file__).resolve().parents[2]
QUI = RADICE / "research" / "notizie"
FILE_TENDENZE = QUI / "archivio" / "tendenze.csv"
CARTELLA = QUI / "tendenze_coingecko"
CARTELLA_DATI = RADICE / "research" / "data" / "notizie_mark"
FILE_COMMIT = CARTELLA_DATI / "commit_tendenze.json"
PERCORSO_REPO = "research/notizie/archivio/tendenze.csv"
UTC = timezone.utc

DAL = datetime(2026, 12, 18, tzinfo=UTC)          # primo istante degli eventi che contano
FINESTRA_GIORNI = 7                               # punto 1
RANGO_MASSIMO = 1000                              # punto 2
MARGINE_COMMIT = timedelta(hours=12)              # solo i giri scritti da DAL - margine possono avere l'ora vera dopo DAL

# punto 3: Bitcoin ed Ether mai; stablecoin e monete avvolte neppure (elenco fisso, scritto qui prima di ogni prezzo)
ESCLUSE_SIGLE = {
    "BTC", "ETH",
    "USDT", "USDC", "USDE", "FDUSD", "DAI", "TUSD", "USDD", "USD1", "PYUSD", "BUSD", "USDS", "FRAX", "USDG", "RLUSD", "USDP", "GUSD",
    "WBTC", "WETH", "STETH", "WSTETH", "WEETH", "CBBTC", "CBETH", "RETH", "WBETH", "WBNB", "BETH", "TBTC",
}
ESCLUSE_PAROLE_ID = ("wrapped", "bridged", "staked-ether", "usd-coin", "stablecoin")

Giro = Dict[str, object]   # {"ora": datetime, "righe": [dict]}


# ---------------------------------------------------------------------------
# Lettura del dato
# ---------------------------------------------------------------------------

def leggi_giri(percorso: Path = FILE_TENDENZE) -> List[Giro]:
    """I giri di tendenze.csv in ordine di ora. Una riga senza ora o senza id si salta."""
    per_ora: Dict[datetime, List[dict]] = {}
    with open(percorso, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            try:
                ora = datetime.strptime(r["ora"].strip(), "%Y-%m-%d %H:%M").replace(tzinfo=UTC)
                posizione = int(r["posizione"])
            except (KeyError, ValueError, AttributeError):
                continue
            idc = (r.get("id") or "").strip()
            if not idc:
                continue
            rango = (r.get("rango_capitalizzazione") or "").strip()
            per_ora.setdefault(ora, []).append({
                "posizione": posizione, "id": idc, "sigla": (r.get("sigla") or "").strip().upper(),
                "nome": (r.get("nome") or "").strip(), "rango": int(rango) if rango.isdigit() else None,
            })
    return [{"ora": o, "righe": sorted(per_ora[o], key=lambda x: x["posizione"])} for o in sorted(per_ora)]


def prime_entrate(giri: List[Giro]) -> List[dict]:
    """Punto 1: una moneta (per id) in un giro, non comparsa in nessun giro dei 7 giorni prima. Ritorna le righe con l'ora scritta."""
    viste: Dict[str, List[datetime]] = {}
    eventi = []
    for g in giri:
        ora = g["ora"]
        gia = set()
        for r in g["righe"]:
            if r["id"] in gia:
                continue
            gia.add(r["id"])
            precedenti = viste.get(r["id"], [])
            # ultimo giro prima di questo in cui la moneta compariva
            ultimo = precedenti[-1] if precedenti else None
            if ultimo is None or ora - ultimo > timedelta(days=FINESTRA_GIORNI):
                eventi.append({**r, "ora_scritta": ora, "prima_apparizione": ultimo is None})
        for i in gia:
            viste.setdefault(i, []).append(ora)
    return eventi


# ---------------------------------------------------------------------------
# L'ora vera: il più tardi fra l'ora scritta e l'ora del commit che ha portato la riga in git
# ---------------------------------------------------------------------------

def _orari_commit_gh() -> List[str]:
    from research.notizie import fatti_gravi_misura as fg
    out = fg._gh(["--paginate", f"repos/{fg.REPO}/commits?path={PERCORSO_REPO}&per_page=100",
                  "--jq", ".[] | .commit.committer.date"])
    return [x for x in out.split() if x]


def _orari_commit_locali() -> List[str]:
    r = subprocess.run(["git", "log", "--format=%cI", "--", PERCORSO_REPO], capture_output=True, text=True, cwd=RADICE, timeout=120)
    return [x for x in r.stdout.split() if x]


def orari_commit(serve_fino: datetime) -> Tuple[List[datetime], str]:
    """Orari dei commit che hanno toccato tendenze.csv, dal più vecchio. Storia vera (gh api) con cache su disco; se la
    cache non arriva a `serve_fino` si rilegge. Se gh non c'è, copia locale (può essere troncata: lo scrive la fonte)."""
    if FILE_COMMIT.exists():
        c = json.loads(FILE_COMMIT.read_text())
        orari = [datetime.fromisoformat(x) for x in c["orari"]]
        if orari and orari[-1] >= serve_fino:
            return orari, c.get("fonte", "cache")
    try:
        grezzi, fonte = _orari_commit_gh(), "storia vera del repository (gh api)"
    except Exception as e:                                                  # noqa: BLE001
        grezzi, fonte = _orari_commit_locali(), f"copia locale di git (gh non ha risposto: {str(e)[:60]}), può essere troncata"
    orari = sorted(datetime.fromisoformat(x.replace("Z", "+00:00")).astimezone(UTC) for x in grezzi)
    CARTELLA_DATI.mkdir(parents=True, exist_ok=True)
    FILE_COMMIT.write_text(json.dumps({"fonte": fonte, "orari": [o.isoformat() for o in orari]}, indent=0))
    return orari, fonte


def ora_vera_da_commit(ora_scritta: datetime, orari: List[datetime]) -> Optional[datetime]:
    """Il primo commit del file con ora >= ora scritta: è il primo che può portare la riga (le righe si aggiungono in coda).
    None se non c'è ancora (riga non ancora committata). L'ora vera è il più tardi fra ora scritta e quel commit."""
    i = bisect.bisect_left(orari, ora_scritta)
    if i >= len(orari):
        return None
    return max(ora_scritta, orari[i])


# ---------------------------------------------------------------------------
# Abbinamento al perpetuo (punto 2)
# ---------------------------------------------------------------------------

def prima_parola(nome: str) -> str:
    n = re.sub(r"[\u200b\u200c\u200d\ufeff]", "", nome or "").strip().lower()
    return re.split(r"[\s(]+", n)[0] if n else ""


def carica_elenco(mese: str) -> Optional[dict]:
    """L'elenco dei nomi del mese (`nomi_AAAA-MM.json`), o l'ultimo mese precedente che esiste; None se non c'è nessuno."""
    candidati = sorted(p for p in QUI.glob("nomi_*.json") if p.stem[5:] <= mese)
    if not candidati:
        return None
    return json.loads(candidati[-1].read_text())["elenco"]


def abbina(riga: dict, elenco: Optional[dict]) -> Tuple[Optional[str], str]:
    """(simbolo del perpetuo, motivo). Se il simbolo è None il motivo dice perché è scartata."""
    sigla = riga["sigla"]
    if elenco is None:
        return None, "nessun elenco dei nomi per il mese"
    if sigla in ESCLUSE_SIGLE or any(p in riga["id"].lower() for p in ESCLUSE_PAROLE_ID):
        return None, "esclusa (Bitcoin, Ether, stablecoin o moneta avvolta)"
    if riga["rango"] is None:
        return None, "rango non scritto"
    if riga["rango"] > RANGO_MASSIMO:
        return None, f"rango {riga['rango']} oltre {RANGO_MASSIMO}"
    candidati = [s for s, x in elenco.items() if x["sigla"].upper() == sigla]
    if not candidati:
        return None, "senza perpetuo nell'elenco"
    if len(candidati) > 1:
        return None, "AMBIGUA: più perpetui con la stessa sigla (" + ", ".join(candidati) + ")"
    s = candidati[0]
    if prima_parola(elenco[s]["nome"]) != prima_parola(riga["nome"]):
        return None, f"AMBIGUA: sigla uguale ma nome diverso («{riga['nome']}» contro «{elenco[s]['nome']}»)"
    return s, "abbinata"


def eventi_validi(giri: List[Giro], ora_vera_fn: Callable[[datetime], Optional[datetime]],
                  elenco_fn: Callable[[str], Optional[dict]], dal: datetime = DAL) -> dict:
    """Tutto il lavoro della lettura, senza rete: i dati esterni arrivano da due funzioni (ora vera, elenco dei nomi).

    Ritorna {"eventi": [...], "in_attesa_commit": [...], "prima_di_dal": n, "prime_entrate_totali": n}.
    Gli eventi con ora vera prima di `dal` si contano ma non si usano."""
    tutte = prime_entrate(giri)
    ris, attesa, prima = [], [], 0
    for e in tutte:
        if e["ora_scritta"] < dal - MARGINE_COMMIT:
            prima += 1
            continue
        vera = ora_vera_fn(e["ora_scritta"])
        if vera is None:
            attesa.append(e)
            continue
        if vera < dal:
            prima += 1
            continue
        simbolo, motivo = abbina(e, elenco_fn(vera.strftime("%Y-%m")))
        ris.append({**e, "ora_vera": vera, "simbolo": simbolo, "motivo": motivo})
    return {"eventi": ris, "in_attesa_commit": attesa, "prima_di_dal": prima, "prime_entrate_totali": len(tutte)}


# ---------------------------------------------------------------------------
# Scrittura (fogli solo in aggiunta)
# ---------------------------------------------------------------------------

def _chiave(e: dict) -> str:
    return f"{e['ora_scritta']:%Y-%m-%d %H:%M}|{e['id']}"


def _riga_foglio(e: dict) -> str:
    esito = ("abbinata (il volume si controlla nella misura)" if e["simbolo"] else "scartata: " + e["motivo"])
    return (f"| {e['ora_scritta']:%H:%M} | {e['ora_vera']:%H:%M:%S} | {e['sigla']} | {e['id']} | {e['rango'] if e['rango'] is not None else 'n/d'} | "
            f"{e['posizione']} | {e['simbolo'] or '-'} | {esito} | <!--{_chiave(e)}--> |")


def scrivi_fogli(eventi: List[dict], cartella: Path = CARTELLA, adesso: Optional[datetime] = None) -> Dict[str, int]:
    """Un foglio per giorno (giorno dell'ora vera). Se esiste, si aggiungono sotto solo le righe nuove con la loro ora."""
    cartella.mkdir(parents=True, exist_ok=True)
    adesso = adesso or datetime.now(UTC)
    per_giorno: Dict[str, List[dict]] = {}
    for e in eventi:
        per_giorno.setdefault(f"{e['ora_vera']:%Y-%m-%d}", []).append(e)
    aggiunte: Dict[str, int] = {}
    for giorno, lista in sorted(per_giorno.items()):
        f = cartella / f"{giorno}.md"
        testata = ("| ora scritta | ora vera (UTC) | sigla | id CoinGecko | rango | posizione | perpetuo | esito |\n"
                   "|---|---|---|---|---|---|---|---|")
        if f.exists():
            testo = f.read_text()
            nuove = [e for e in lista if f"<!--{_chiave(e)}-->" not in testo]
            if not nuove:
                continue
            blocco = (f"\n### Aggiunte scritte il {adesso:%Y-%m-%d %H:%M} UTC\n\n" + testata + "\n"
                      + "\n".join(_riga_foglio(e) for e in nuove) + "\n")
            f.write_text(testo.rstrip("\n") + "\n" + blocco)
            aggiunte[giorno] = len(nuove)
        else:
            testo = (f"# Prima entrata nella lista di tendenza di CoinGecko, {giorno} (prova 255)\n\n"
                     f"Scritto il {adesso:%Y-%m-%d %H:%M} UTC, **prima di qualunque prezzo del giorno**. Regole: "
                     "`research/programma7/DUECENTOCINQUANTACINQUESIMA.md`. Una riga non si cambia: le correzioni stanno sotto, con la loro ora.\n\n"
                     + testata + "\n" + "\n".join(_riga_foglio(e) for e in lista) + "\n")
            f.write_text(testo)
            aggiunte[giorno] = len(lista)
    return aggiunte


def scrivi_riepilogo(ris: dict, giri: List[Giro], fonte_commit: str, aggiunte: Dict[str, int]) -> None:
    ev = ris["eventi"]
    abbinati = [e for e in ev if e["simbolo"]]
    ambigue = [e for e in ev if e["motivo"].startswith("AMBIGUA")]
    adesso = datetime.now(UTC)
    L = ["# Prova 255, la lettura: prime entrate nella lista di tendenza di CoinGecko\n",
         f"Generato il {adesso:%Y-%m-%d %H:%M} UTC da `research/notizie/tendenza_coingecko_lettura.py`. Regole: "
         "`research/programma7/DUECENTOCINQUANTACINQUESIMA.md`. Dato: `research/notizie/archivio/tendenze.csv`.\n",
         f"* Giri letti: {len(giri)}, dal {giri[0]['ora']:%Y-%m-%d %H:%M} al {giri[-1]['ora']:%Y-%m-%d %H:%M} UTC.",
         f"* Prime entrate in tutto il dato (solo conteggio, nessun prezzo): {ris['prime_entrate_totali']}. "
         f"Con l'ora vera prima del 18 dicembre 2026: {ris['prima_di_dal']} (periodo non guardato: non si usano per nessun rendimento).",
         f"* **Eventi validi dal {DAL:%Y-%m-%d}: {len(ev)}** (abbinati a un perpetuo: {len(abbinati)}, scartati: {len(ev) - len(abbinati)}, "
         f"di cui ambigui: {len(ambigue)}).",
         f"* Prime entrate non ancora nel commit (senza ora vera, non contate): {len(ris['in_attesa_commit'])}.",
         f"* Fonte dell'ora del commit: {fonte_commit}.\n"]
    if not ev:
        L.append("**Oggi non ci sono eventi validi** (nessuna prima entrata con l'ora vera dal 18 dicembre 2026). I fogli giornalieri compaiono "
                 "quando ce ne sono.\n")
    else:
        L.append("## Eventi dal 18 dicembre, per giorno (ora vera)\n")
        L.append("| giorno | eventi | abbinati | scartati |")
        L.append("|---|---|---|---|")
        giorni = sorted({f"{e['ora_vera']:%Y-%m-%d}" for e in ev})
        for g in giorni:
            d = [e for e in ev if f"{e['ora_vera']:%Y-%m-%d}" == g]
            L.append(f"| {g} | {len(d)} | {sum(1 for e in d if e['simbolo'])} | {sum(1 for e in d if not e['simbolo'])} |")
        if ambigue:
            L.append("\n## Abbinamenti ambigui scartati (punto 2)\n")
            for e in ambigue:
                L.append(f"* {e['ora_vera']:%Y-%m-%d %H:%M} {e['sigla']} ({e['id']}): {e['motivo']}")
    if aggiunte:
        L.append("\n## Righe scritte in questo giro\n")
        for g, n in aggiunte.items():
            L.append(f"* {g}: {n} nuove")
    L.append("\n## Come ho letto le regole (scelte da controllare)\n")
    for riga in [
        "Le ore scritte in tendenze.csv sono UTC (il commit di un giro arriva 2-3 minuti dopo l'ora scritta, ed è in UTC).",
        "Ora vera = il più tardi fra l'ora scritta e il primo commit di `tendenze.csv` con ora uguale o dopo quella scritta (le righe si "
        "aggiungono in coda, quindi quello è il primo commit che può portare la riga). Si prende la storia vera con `gh api` perché la copia "
        "locale di git è troncata.",
        "Il «giorno» di un evento e il confine del 18 dicembre sono quelli dell'ora vera (UTC). Giri scritti più di 12 ore prima del 18 "
        "dicembre non si guardano nemmeno per l'ora del commit.",
        "Una moneta è la stessa se ha lo stesso id di CoinGecko (non la sigla). «Non comparsa nei 7 giorni prima»: nessun giro con quell'id "
        "negli ultimi 7 giorni (168 ore) prima dell'ora scritta del giro; vale anche per i giri del periodo non guardato (servono come memoria).",
        "Elenco dei nomi: quello del mese dell'ora vera; se manca, l'ultimo mese precedente. Sigla unica nell'elenco (più perpetui con la "
        "stessa sigla = ambigua), poi prima parola del nome uguale senza maiuscole (nome diverso = ambigua, scartata, scritta nel foglio).",
        "Esclusioni (punto 3): elenco fisso di sigle (Bitcoin, Ether, stablecoin, monete avvolte) più gli id che contengono «wrapped», "
        "«bridged», «stablecoin».",
        "Il filtro sul volume (5 milioni nelle 24 ore prima) e «perpetuo attivo» NON sono nel foglio: servono le candele del giorno, che "
        "Binance pubblica il giorno dopo, quindi il foglio (che va scritto prima di ogni prezzo) dice «abbinata» e il volume lo applica la "
        "misura con la stessa regola. Il foglio, per ogni giorno, sta in `research/notizie/tendenze_coingecko/AAAA-MM-GG.md` (le regole "
        "dicevano `research/notizie/tendenza/`: ho usato la cartella del compito).",
    ]:
        L.append(f"* {riga}")
    CARTELLA.mkdir(parents=True, exist_ok=True)
    (CARTELLA / "LETTURA.md").write_text("\n".join(L) + "\n")


def main() -> int:
    giri = leggi_giri()
    orari, fonte = ([], "non servita (nessun giro recente da leggere)")
    serve = giri[-1]["ora"]
    if any(g["ora"] >= DAL - MARGINE_COMMIT for g in giri):
        orari, fonte = orari_commit(serve)
    ris = eventi_validi(giri, lambda t: ora_vera_da_commit(t, orari), carica_elenco)
    aggiunte = scrivi_fogli(ris["eventi"])
    scrivi_riepilogo(ris, giri, fonte, aggiunte)
    ev = ris["eventi"]
    print(f"tendenza CoinGecko, lettura: giri {len(giri)}, prime entrate in tutto {ris['prime_entrate_totali']}, "
          f"prima del 18 dicembre {ris['prima_di_dal']}")
    print(f"eventi validi dal 18 dicembre: {len(ev)} (abbinati {sum(1 for e in ev if e['simbolo'])}), in attesa del commit {len(ris['in_attesa_commit'])}")
    print("scritti: research/notizie/tendenze_coingecko/LETTURA.md" + (" e i fogli del giorno" if aggiunte else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
