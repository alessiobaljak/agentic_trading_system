"""La misura dei fatti gravi (idea 158), secondo `research/notizie/FATTI_GRAVI.md`, sezione «La misura» (punti 6-8).

Si lancia con: python3 -m research.notizie.fatti_gravi_misura
Scrive `research/notizie/fatti_gravi/MISURA.md` e `misura.json`; a schermo al massimo 20 righe.

Non è una prova del registro: non cambia le regole, le applica. Le scelte di lettura sono scritte in fondo a MISURA.md.

Dati: l'archivio pubblico data.binance.vision (file giornalieri `markPriceKlines` a 1 ora, come `research/src/dati.py` ma
giornalieri perché i mesi non sono finiti), con il controllo del CHECKSUM e l'impronta di ogni file; file in
`research/data/notizie_mark/` (mai committati). L'ora di partenza è l'ora del commit del foglio, letta dalla storia vera del
repository con `gh api` (la copia locale è troncata al 7 dicembre: vedi MISURA.md).
"""
from __future__ import annotations

import base64
import hashlib
import io
import json
import re
import statistics
import subprocess
import sys
import urllib.error
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Dict, List, Optional, Tuple

RADICE = Path(__file__).resolve().parents[2]
CARTELLA_FOGLI = RADICE / "research" / "notizie" / "fatti_gravi"
CARTELLA_DATI = RADICE / "research" / "data" / "notizie_mark"
REPO = "alessiobaljak/agentic_trading_system"
BASE = "https://data.binance.vision/data/futures/um/daily/markPriceKlines"
USER_AGENT = "research-dati/1.0 (misura notizie)"
UTC = timezone.utc
SEME = 0  # nessun elemento casuale: la misura è deterministica

SPESE_BTC_ETH_SOL = 0.0012
SPESE_ALTRE = 0.0014
GRANDI = ("BTCUSDT", "ETHUSDT", "SOLUSDT")
ORIZZONTI_GIORNI = (1, 3, 7)
MINIMO_ANTICIPATO = 15
CASI_GIUDIZIO = 40
CASI_STOP = 80
ALFA_BASE = 0.0228


# ---------------------------------------------------------------------------
# Dati: archivio giornaliero dei prezzi mark a un'ora
# ---------------------------------------------------------------------------

def _http(url: str) -> Optional[bytes]:
    richiesta = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(richiesta, timeout=60) as r:
            return r.read()
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return None
        raise


def _percorso_giorno(simbolo: str, giorno: date) -> Path:
    return CARTELLA_DATI / simbolo / f"{simbolo}-1h-{giorno.isoformat()}.zip"


def _file_impronte() -> Path:
    return CARTELLA_DATI / "impronte.json"


def carica_impronte() -> Dict[str, str]:
    p = _file_impronte()
    return json.loads(p.read_text()) if p.exists() else {}


def scarica_giorno(simbolo: str, giorno: date) -> Tuple[str, Optional[str]]:
    """Scarica (se serve) il file di un giorno. Ritorna (nome, impronta) o (nome, None) se l'archivio non lo ha (404).

    Il CHECKSUM remoto si confronta prima di scrivere; se non combacia solleva.
    """
    nome = f"{simbolo}-1h-{giorno.isoformat()}.zip"
    percorso = _percorso_giorno(simbolo, giorno)
    if percorso.exists():
        return nome, hashlib.sha256(percorso.read_bytes()).hexdigest()
    url = f"{BASE}/{simbolo}/1h/{nome}"
    contenuto = _http(url)
    if contenuto is None:
        return nome, None
    impronta = hashlib.sha256(contenuto).hexdigest()
    checksum = _http(url + ".CHECKSUM")
    if checksum is not None:
        atteso = checksum.decode("utf-8", "replace").split()[0].lower()
        if atteso != impronta:
            raise RuntimeError(f"CHECKSUM diverso per {nome}: atteso {atteso}, trovato {impronta}")
    percorso.parent.mkdir(parents=True, exist_ok=True)
    tmp = percorso.with_name(percorso.name + ".parziale")
    tmp.write_bytes(contenuto)
    tmp.replace(percorso)
    return nome, impronta


def prepara_dati(richieste: set) -> Dict[str, Optional[str]]:
    """Scarica in parallelo tutte le coppie (simbolo, giorno); registra le impronte in impronte.json."""
    CARTELLA_DATI.mkdir(parents=True, exist_ok=True)
    impronte = carica_impronte()
    da_fare = sorted(richieste)
    with ThreadPoolExecutor(max_workers=8) as pool:
        for (nome, imp) in pool.map(lambda r: scarica_giorno(*r), da_fare):
            impronte[nome] = imp if imp else "assente"
    _file_impronte().write_text(json.dumps(impronte, indent=1, sort_keys=True))
    return impronte


_APERTURE: Dict[Tuple[str, date], Optional[Dict[int, float]]] = {}


def aperture_giorno(simbolo: str, giorno: date) -> Optional[Dict[int, float]]:
    """Apertura di ogni candela a un'ora del giorno (ms -> prezzo), o None se il file manca."""
    chiave = (simbolo, giorno)
    if chiave in _APERTURE:
        return _APERTURE[chiave]
    p = _percorso_giorno(simbolo, giorno)
    risultato: Optional[Dict[int, float]] = None
    if p.exists():
        with zipfile.ZipFile(p) as z:
            nomi = [n for n in z.namelist() if n.lower().endswith(".csv")]
            if len(nomi) != 1:
                raise ValueError(f"{p}: attesi un solo csv, trovati {nomi}")
            testo = io.TextIOWrapper(z.open(nomi[0]), encoding="utf-8-sig", newline="")
            righe = [r.split(",") for r in testo.read().splitlines() if r.strip()]
        if righe and not righe[0][0].strip().lstrip("-").replace(".", "").isdigit():
            righe = righe[1:]  # intestazione
        risultato = {}
        for r in righe:
            ts = int(float(r[0]))
            if ts > 10 ** 14:
                ts //= 1000
            risultato[ts] = float(r[1])
        if len(risultato) != 24:
            raise ValueError(f"{p}: {len(risultato)} candele invece di 24")
    _APERTURE[chiave] = risultato
    return risultato


def prezzo_apertura(simbolo: str, quando: datetime) -> Optional[float]:
    """Prezzo mark all'apertura della candela a un'ora che comincia a `quando` (UTC, ora intera)."""
    assert quando.minute == 0 and quando.second == 0
    giorno = quando.date()
    aperture = aperture_giorno(simbolo, giorno)
    if aperture is None:
        return None
    ms = int(quando.timestamp() * 1000)
    return aperture.get(ms)


# ---------------------------------------------------------------------------
# Storia dei commit (l'ora del commit è la prova)
# ---------------------------------------------------------------------------

def _gh(argomenti: List[str]) -> str:
    r = subprocess.run(["gh", "api", *argomenti], capture_output=True, text=True, timeout=120)
    if r.returncode != 0:
        raise RuntimeError(f"gh api fallito ({r.returncode}): {r.stderr[:200]}")
    return r.stdout


def _file_cache_commit() -> Path:
    return CARTELLA_DATI / "commit_orari.json"


def storia_commit(percorso_repo: str, cache: Dict[str, list]) -> list:
    """[(sha, ora ISO)] dal più vecchio al più nuovo, dalla storia vera del repository (gh api), con cache su disco."""
    if percorso_repo in cache:
        return cache[percorso_repo]
    out = _gh([
        "--paginate", f"repos/{REPO}/commits?path={percorso_repo}&per_page=100",
        "--jq", '.[] | "\\(.sha) \\(.commit.committer.date)"',
    ])
    voci = [riga.split() for riga in out.strip().splitlines()]
    voci = sorted(voci, key=lambda v: v[1])
    cache[percorso_repo] = voci
    return voci


def contenuto_a_commit(percorso_repo: str, sha: str, cache: Dict[str, str]) -> str:
    chiave = f"{sha}:{percorso_repo}"
    if chiave not in cache:
        cache[chiave] = _gh([f"repos/{REPO}/contents/{percorso_repo}?ref={sha}", "-H", "Accept: application/vnd.github.raw"])
    return cache[chiave]


def prima_ora_intera_dopo(t: datetime) -> datetime:
    """La prima ora intera strettamente dopo `t` (regola 6)."""
    base = t.replace(minute=0, second=0, microsecond=0)
    return base + timedelta(hours=1)


def leggi_cache_commit() -> dict:
    p = _file_cache_commit()
    return json.loads(p.read_text()) if p.exists() else {"storia": {}, "contenuti": {}}


def salva_cache_commit(c: dict) -> None:
    CARTELLA_DATI.mkdir(parents=True, exist_ok=True)
    _file_cache_commit().write_text(json.dumps(c, indent=1, sort_keys=True))


def ora_primo_commit_con(percorso_repo: str, riconosci, cache: dict) -> Tuple[datetime, str]:
    """Ora (UTC) e sigla del primo commit del file il cui contenuto soddisfa `riconosci(testo)`."""
    storia = storia_commit(percorso_repo, cache["storia"])
    if len(storia) == 1:
        sha, quando = storia[0]
        return datetime.fromisoformat(quando.replace("Z", "+00:00")), sha[:7]
    for sha, quando in storia:
        if riconosci(contenuto_a_commit(percorso_repo, sha, cache["contenuti"])):
            return datetime.fromisoformat(quando.replace("Z", "+00:00")), sha[:7]
    raise RuntimeError(f"nessun commit di {percorso_repo} contiene il caso")


# ---------------------------------------------------------------------------
# Statistiche
# ---------------------------------------------------------------------------

def statistiche(valori: List[float]) -> dict:
    n = len(valori)
    if n == 0:
        return {"n": 0, "media": None, "dev": None, "t": None}
    media = sum(valori) / n
    if n < 2:
        return {"n": n, "media": media, "dev": None, "t": None}
    dev = statistics.stdev(valori)
    t = media / (dev / n ** 0.5) if dev > 0 else None
    return {"n": n, "media": media, "dev": dev, "t": t}


def soglia_t_anticipata(f_o_n: float, per_casi: bool) -> float:
    """Φ⁻¹(1 − α) con α = 0,0228 × x²; x = n/40 (fatti gravi) oppure f (voce 14), con x al massimo 1."""
    x = f_o_n / CASI_GIUDIZIO if per_casi else f_o_n
    x = min(x, 1.0)
    alfa = ALFA_BASE * x * x
    return statistics.NormalDist().inv_cdf(1 - alfa)


# ---------------------------------------------------------------------------
# I fogli dei fatti gravi
# ---------------------------------------------------------------------------

RIGA_CASO = re.compile(r"^\|\s*([A-Z0-9]+USDT)\s*\|\s*sì\s*\|\s*(su|giù)\s*\|\s*(\d)\s*\|\s*([\d.,]+)\s*\|", re.M)


def leggi_foglio(testo: str) -> List[dict]:
    casi = []
    visti = set()
    for m in RIGA_CASO.finditer(testo):
        chiave = (m.group(1), m.group(2))
        if chiave in visti:
            continue
        visti.add(chiave)
        casi.append({
            "moneta": m.group(1), "direzione": m.group(2), "forza": int(m.group(3)),
            "ore": float(m.group(4).replace(",", ".")),
        })
    return casi


def costruisci_casi(cache: dict) -> List[dict]:
    """Tutte le righe «sì» dei fogli, con l'ora del commit, e il segno «già segnata nei 7 giorni prima»."""
    casi: List[dict] = []
    for f in sorted(CARTELLA_FOGLI.glob("2026-*.md")):
        giorno = date.fromisoformat(f.stem)
        testo = f.read_text()
        percorso_repo = f"research/notizie/fatti_gravi/{f.name}"
        for c in leggi_foglio(testo):
            def riconosci(t, c=c):
                return any(x["moneta"] == c["moneta"] and x["direzione"] == c["direzione"] for x in leggi_foglio(t))
            ora_commit, sha = ora_primo_commit_con(percorso_repo, riconosci, cache)
            c.update({"giorno": giorno.isoformat(), "commit": sha, "ora_commit": ora_commit.isoformat(),
                      "partenza": prima_ora_intera_dopo(ora_commit).isoformat(),
                      "aggiunto_da_correzione": False})
            casi.append(c)
    # i casi nati da una correzione (il primo commit del foglio non li conteneva)
    for c in casi:
        percorso_repo = f"research/notizie/fatti_gravi/{c['giorno']}.md"
        storia = storia_commit(percorso_repo, cache["storia"])
        if storia and storia[0][0][:7] != c["commit"]:
            c["aggiunto_da_correzione"] = True
    casi.sort(key=lambda c: (c["giorno"], c["moneta"]))
    # regola 5: già segnata nei 7 giorni prima nella stessa direzione -> non si conta di nuovo
    for c in casi:
        d = date.fromisoformat(c["giorno"])
        prima = [x for x in casi if x["moneta"] == c["moneta"] and x["direzione"] == c["direzione"]
                 and 0 < (d - date.fromisoformat(x["giorno"])).days <= 7]
        c["ripetuto"] = bool(prima)
        c["ripete"] = prima[0]["giorno"] if prima else None
    return casi


def spese(moneta: str) -> float:
    return SPESE_BTC_ETH_SOL if moneta in GRANDI else SPESE_ALTRE


def rendimento(simbolo: str, a: datetime, b: datetime) -> Optional[float]:
    pa, pb = prezzo_apertura(simbolo, a), prezzo_apertura(simbolo, b)
    if pa is None or pb is None:
        return None
    return pb / pa - 1


def misura_caso(c: dict) -> None:
    partenza = datetime.fromisoformat(c["partenza"])
    c["orizzonti"] = {}
    for g in ORIZZONTI_GIORNI:
        fine = partenza + timedelta(days=g)
        r = rendimento(c["moneta"], partenza, fine)
        if r is None:
            c["orizzonti"][str(g)] = None
            continue
        rb = 0.0 if c["moneta"] == "BTCUSDT" else rendimento("BTCUSDT", partenza, fine)
        if rb is None:
            c["orizzonti"][str(g)] = None
            continue
        segno = 1 if c["direzione"] == "su" else -1
        lordo = segno * (r - rb)
        c["orizzonti"][str(g)] = {"moneta": r, "bitcoin": rb, "lordo": lordo, "netto": lordo - spese(c["moneta"])}


def richieste_dati(casi: List[dict]) -> set:
    ris = set()
    for c in casi:
        partenza = datetime.fromisoformat(c["partenza"])
        for g in (0,) + ORIZZONTI_GIORNI:
            t = partenza + timedelta(days=g)
            for s in {c["moneta"], "BTCUSDT"}:
                ris.add((s, t.date()))
    return ris


def valori(casi, g, campo="netto", filtro=lambda c: True, solo_contati=True):
    out = []
    for c in casi:
        if solo_contati and c["ripetuto"]:
            continue
        o = c["orizzonti"].get(str(g))
        if o is None or not filtro(c):
            continue
        out.append((c, o[campo]))
    return out


def blocco(casi, g, filtro=lambda c: True):
    v_net = valori(casi, g, "netto", filtro)
    v_lor = valori(casi, g, "lordo", filtro)
    s = statistiche([x for _, x in v_net])
    s["giuste"] = sum(1 for _, x in v_lor if x > 0)
    s["quota_giuste"] = s["giuste"] / s["n"] if s["n"] else None
    per_giorno: Dict[str, List[float]] = {}
    for c, x in v_net:
        per_giorno.setdefault(c["giorno"], []).append(x)
    sg = statistiche([sum(v) / len(v) for v in per_giorno.values()])
    s["giorni"] = sg["n"]
    s["t_giorni"] = sg["t"]
    s["media_giorni"] = sg["media"]
    return s


def esito(s: dict) -> Tuple[str, Optional[float]]:
    n = s["n"]
    soglia = soglia_t_anticipata(n, True) if n else None
    ok_base = s["media"] is not None and s["media"] >= 0.01 and s["quota_giuste"] is not None and s["quota_giuste"] >= 0.55
    if n >= CASI_GIUDIZIO:
        if ok_base and s["t"] is not None and s["t"] >= 2:
            return "serve", 2.0
        if n >= CASI_STOP:
            return "non serve (80 casi: la lettura si ferma)", 2.0
        return "non serve", 2.0
    if n >= MINIMO_ANTICIPATO and ok_base and s["t"] is not None and s["t"] >= soglia:
        return "serve subito", soglia
    return "in corso", soglia


def pct(x: Optional[float], d: int = 2) -> str:
    return "n/d" if x is None else f"{x * 100:+.{d}f}%"


def num(x: Optional[float], d: int = 2) -> str:
    return "n/d" if x is None else f"{x:.{d}f}"


def main() -> int:
    cache = leggi_cache_commit()
    casi = costruisci_casi(cache)
    salva_cache_commit(cache)
    impronte = prepara_dati(richieste_dati(casi))
    for c in casi:
        misura_caso(c)
    contati = [c for c in casi if not c["ripetuto"]]

    principale = blocco(casi, 7)
    es, soglia = esito(principale)
    righe_orizzonti = {str(g): blocco(casi, g) for g in ORIZZONTI_GIORNI}
    sotto = {
        "forza 2": blocco(casi, 7, lambda c: c["forza"] == 2),
        "forza 1": blocco(casi, 7, lambda c: c["forza"] == 1),
        "notizia di meno di 6 ore": blocco(casi, 7, lambda c: c["ore"] < 6),
        "notizia di più di 12 ore": blocco(casi, 7, lambda c: c["ore"] > 12),
        "solo su": blocco(casi, 7, lambda c: c["direzione"] == "su"),
        "solo giù": blocco(casi, 7, lambda c: c["direzione"] == "giù"),
        "senza VVV del 26 novembre": blocco(casi, 7, lambda c: not (c["moneta"] == "VVVUSDT" and c["giorno"] == "2026-11-26")),
        "solo i casi aggiunti da una correzione": blocco(casi, 7, lambda c: c["aggiunto_da_correzione"]),
    }

    uscita = {
        "regole": "research/notizie/FATTI_GRAVI.md, punti 6-8 (e la regola del 12 dicembre 2026 nel punto 7)",
        "seme": SEME, "generato": datetime.now(UTC).isoformat(timespec="seconds"),
        "dati_fino_a": "ultimo file giornaliero disponibile nell'archivio (vedi impronte)",
        "casi_scritti": len(casi), "casi_contati": len(contati),
        "principale_7_giorni": principale, "esito": es, "soglia_t_oggi": soglia,
        "orizzonti": righe_orizzonti, "sotto_gruppi_7_giorni": sotto,
        "casi": casi,
        "impronte_file_usati": {k: v for k, v in impronte.items() if any(
            k.startswith(c["moneta"]) or k.startswith("BTCUSDT") for c in casi)},
    }
    (CARTELLA_FOGLI / "misura.json").write_text(json.dumps(uscita, indent=1, ensure_ascii=False, default=str))

    # --- MISURA.md ---
    L: List[str] = []
    L.append("# La misura dei fatti gravi (idea 158)\n")
    L.append(f"Regole: `research/notizie/FATTI_GRAVI.md`, punti 6-8. Script: `research/notizie/fatti_gravi_misura.py`. "
             f"Generato il {uscita['generato']} UTC. Prezzi mark a un'ora da data.binance.vision (file giornalieri, impronte in `misura.json`).\n")
    L.append(f"**Esito: {es.upper()}.** Casi segnati {len(casi)}, contati (senza i ripetuti nei 7 giorni) {len(contati)}, "
             f"con i 7 giorni completi {principale['n']}. Media netta a 7 giorni {pct(principale['media'])}, "
             f"t sui casi {num(principale['t'])}, t con i giorni insieme {num(principale['t_giorni'])} ({principale['giorni']} giorni), "
             f"direzione giusta {principale['giuste']}/{principale['n']} ({pct(principale['quota_giuste'], 0)}), "
             f"soglia del t di oggi {num(soglia)} (da {MINIMO_ANTICIPATO} casi; a 40 casi 2). Prima dei 40 casi non si dice mai «non serve».\n")
    L.append("## Per orizzonte (casi contati, rendimento netto: segno girato per «giù», meno il Bitcoin, spese tolte)\n")
    L.append("| orizzonte | casi | media netta | t sui casi | giorni | t con i giorni insieme | direzione giusta |")
    L.append("|---|---|---|---|---|---|---|")
    for g in ORIZZONTI_GIORNI:
        s = righe_orizzonti[str(g)]
        L.append(f"| {g} giorni | {s['n']} | {pct(s['media'])} | {num(s['t'])} | {s['giorni']} | {num(s['t_giorni'])} | "
                 f"{s['giuste']}/{s['n']} ({pct(s['quota_giuste'], 0)}) |")
    L.append("\n## A 7 giorni, per gruppo\n")
    L.append("| gruppo | casi | media netta | t | direzione giusta |")
    L.append("|---|---|---|---|---|")
    for nome, s in sotto.items():
        qg = f"{s['giuste']}/{s['n']} ({pct(s['quota_giuste'], 0)})" if s["n"] else "n/d"
        L.append(f"| {nome} | {s['n']} | {pct(s['media'])} | {num(s['t'])} | {qg} |")
    L.append("\n## Ogni caso\n")
    L.append("Rendimenti netti. «Partenza» = prima ora intera dopo il commit. «n/c» = orizzonte non finito (mancano i giorni nell'archivio). "
             "«ripetuto» = già segnata nei 7 giorni prima nella stessa direzione: non si conta.\n")
    L.append("| giorno | moneta | dir. | forza | ore | partenza (UTC) | commit | 1 giorno | 3 giorni | 7 giorni | nota |")
    L.append("|---|---|---|---|---|---|---|---|---|---|---|")
    for c in casi:
        def cella(g):
            o = c["orizzonti"].get(str(g))
            return "n/c" if o is None else pct(o["netto"])
        note = []
        if c["ripetuto"]:
            note.append(f"ripetuto (già il {c['ripete']}): non conta")
        if c["aggiunto_da_correzione"]:
            note.append("aggiunto da una correzione")
        L.append(f"| {c['giorno']} | {c['moneta']} | {c['direzione']} | {c['forza']} | {c['ore']:g} | "
                 f"{c['partenza'][5:16].replace('T', ' ')} | {c['commit']} | {cella(1)} | {cella(3)} | {cella(7)} | {'; '.join(note)} |")
    L.append("\n## Come ho letto le regole (scelte da controllare)\n")
    for riga in [
        "L'ora del commit viene dalla storia vera del repository (`gh api`, cartella di scambio dei dati `research/data/notizie_mark/commit_orari.json`): "
        "la copia locale di git è troncata al 7 dicembre e dice per tutti i fogli vecchi «7 dicembre 05:22», che metterebbe la partenza dopo i prezzi. "
        "Per un caso aggiunto da una correzione conta il primo commit che lo contiene (11-26: HYPE e VVV alle 04:24:46).",
        "Partenza: la prima ora intera strettamente dopo il commit; l'apertura della candela a quell'ora. Fine: apertura della candela a partenza + 1, 3, 7 giorni. "
        "Rendimento semplice, moneta meno Bitcoin (per il Bitcoin niente da togliere). Segno girato per «giù», poi si tolgono le spese una volta (0,12% BTC, ETH, SOL; 0,14% le altre).",
        "«Direzione giusta» = rendimento con il segno e senza le spese (ma già meno il Bitcoin) maggiore di zero.",
        "Regola dei 7 giorni: un «sì» non conta se la stessa moneta aveva un «sì» nella stessa direzione da 1 a 7 giorni prima (anche se quello non contava).",
        "VVV del 26 novembre conta (terza correzione del foglio); sopra c'è anche la riga «senza VVV».",
        "La soglia del t prima dei 40 casi vale solo da 15 casi con i 7 giorni completi; sotto i 15 casi si scrive per confronto ma l'esito è «in corso».",
        "Funding non incluso (limite scritto dalla regola 6). Date senza foglio (9 e 10 dicembre): mattine saltate, non recuperate.",
        "Un orizzonte è completo solo se esistono nell'archivio il file del giorno di partenza e quello del giorno di arrivo.",
    ]:
        L.append(f"* {riga}")
    (CARTELLA_FOGLI / "MISURA.md").write_text("\n".join(L) + "\n")

    print(f"fatti gravi: casi segnati {len(casi)}, contati {len(contati)}, con 7 giorni completi {principale['n']}")
    print(f"media netta 7 giorni {pct(principale['media'])}; t {num(principale['t'])}; t giorni {num(principale['t_giorni'])}; "
          f"giuste {pct(principale['quota_giuste'], 0)}; soglia oggi {num(soglia)}; esito: {es}")
    for g in (1, 3):
        s = righe_orizzonti[str(g)]
        print(f"  {g} giorno/i: n {s['n']}, media {pct(s['media'])}, t {num(s['t'])}")
    print("scritti: research/notizie/fatti_gravi/MISURA.md e misura.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
