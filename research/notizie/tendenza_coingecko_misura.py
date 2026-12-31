"""Prova 255 (TC): la misura in avanti, secondo `research/programma7/DUECENTOCINQUANTACINQUESIMA.md`, punti 3-5, 7-10 e 12.

Si lancia con: python3 -m research.notizie.tendenza_coingecko_misura
Scrive `research/notizie/tendenze_coingecko/MISURA.md` e `misura.json`; a schermo al massimo 20 righe.

Prende gli eventi dalla lettura (`tendenza_coingecko_lettura`), solo con l'ora vera dal 18 dicembre 2026, applica il filtro sul volume
(punto 3) e misura a 24, 72 e 168 ore (la principale è 72) contro il Bitcoin, con le spese e il funding vero. Due versi (su e giù).
Dati: prezzi mark a un'ora e candele a un'ora da data.binance.vision (file giornalieri, controllo CHECKSUM, impronte nel json);
funding dal file mensile di data.binance.vision, e se il mese non è ancora uscito dal registro del funding di Binance (se raggiungibile).
Se un dato manca il caso o l'orizzonte restano «incompleti» e non entrano nei numeri: mai riempiti. Nessun elemento casuale (seme 0).
"""
from __future__ import annotations

import csv
import gzip
import hashlib
import io
import json
import statistics
import sys
import urllib.request
import zipfile
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from research.notizie import fatti_gravi_misura as fg
from research.notizie import tendenza_coingecko_lettura as let

RADICE = let.RADICE
CARTELLA = let.CARTELLA
CARTELLA_DATI = RADICE / "research" / "data" / "notizie_tendenze"
UTC = timezone.utc
SEME = 0

ORIZZONTI_ORE = (24, 72, 168)
PRINCIPALE = 72
VOLUME_MINIMO = 5_000_000.0           # punto 3
CASI_GIUDIZIO = 30                    # punto 9
CASI_STOP = 150                       # punto 10
MEDIA_MINIMA = 0.01
QUOTA_MINIMA = 0.55
ALFA_BASE = 0.0228
BASE_KLINES = "https://data.binance.vision/data/futures/um/daily/klines"
BASE_FUNDING = "https://data.binance.vision/data/futures/um/monthly/fundingRate"
REST_FUNDING = "https://fapi.binance.com/fapi/v1/fundingRate"
VERSI = ("su", "giù")


# ---------------------------------------------------------------------------
# Dati
# ---------------------------------------------------------------------------

def _scarica(url: str, percorso: Path, impronte: Dict[str, str]) -> bool:
    """Scarica (se serve) un file con il CHECKSUM controllato. False se l'archivio non lo ha (404)."""
    if percorso.exists():
        impronte[percorso.name] = hashlib.sha256(percorso.read_bytes()).hexdigest()
        return True
    contenuto = fg._http(url)
    if contenuto is None:
        return False
    imp = hashlib.sha256(contenuto).hexdigest()
    checksum = fg._http(url + ".CHECKSUM")
    if checksum is not None and checksum.decode("utf-8", "replace").split()[0].lower() != imp:
        raise RuntimeError(f"CHECKSUM diverso per {percorso.name}")
    percorso.parent.mkdir(parents=True, exist_ok=True)
    tmp = percorso.with_name(percorso.name + ".parziale")
    tmp.write_bytes(contenuto)
    tmp.replace(percorso)
    impronte[percorso.name] = imp
    return True


def _righe_zip(percorso: Path) -> List[List[str]]:
    with zipfile.ZipFile(percorso) as z:
        nomi = [n for n in z.namelist() if n.lower().endswith(".csv")]
        if len(nomi) != 1:
            raise ValueError(f"{percorso}: attesi un solo csv, trovati {nomi}")
        testo = io.TextIOWrapper(z.open(nomi[0]), encoding="utf-8-sig", newline="").read()
    righe = [r.split(",") for r in testo.splitlines() if r.strip()]
    if righe and not righe[0][0].strip().lstrip("-").replace(".", "").isdigit():
        righe = righe[1:]
    return righe


def volumi_giorno(simbolo: str, giorno: date, impronte: Dict[str, str]) -> Optional[Dict[int, float]]:
    """Volume in USDT (quote asset volume) di ogni candela a un'ora del giorno (ms -> volume), o None se il file manca."""
    p = CARTELLA_DATI / "klines" / simbolo / f"{simbolo}-1h-{giorno.isoformat()}.zip"
    if not _scarica(f"{BASE_KLINES}/{simbolo}/1h/{p.name}", p, impronte):
        return None
    out = {}
    for r in _righe_zip(p):
        ts = int(float(r[0]))
        if ts > 10 ** 14:
            ts //= 1000
        out[ts] = float(r[7])
    if len(out) != 24:
        raise ValueError(f"{p}: {len(out)} candele invece di 24")
    return out


def volume_24h_prima(simbolo: str, ora_vera: datetime, impronte: Dict[str, str]) -> Tuple[Optional[float], str]:
    """Volume del perpetuo nelle 24 candele a un'ora complete che finiscono all'ora piena dell'evento (punto 3).
    (volume, nota): volume None se un file manca (perpetuo non ancora attivo o file non ancora uscito)."""
    fine = ora_vera.replace(minute=0, second=0, microsecond=0)
    inizio = fine - timedelta(hours=24)
    tot = 0.0
    for g in sorted({inizio.date(), (fine - timedelta(hours=1)).date()}):
        v = volumi_giorno(simbolo, g, impronte)
        if v is None:
            return None, f"file delle candele del {g} non disponibile (perpetuo non attivo o file non ancora uscito)"
        for k in range(24):
            t = inizio + timedelta(hours=k)
            if t.date() == g:
                x = v.get(int(t.timestamp() * 1000))
                if x is None:
                    return None, f"candela mancante {t:%Y-%m-%d %H:%M}"
                tot += x
    return tot, "ok"


def funding_mese(simbolo: str, anno: int, mese: int, impronte: Dict[str, str]) -> Optional[List[Tuple[int, float]]]:
    """Settlement (ts ms, tasso) di un mese: file mensile di data.binance.vision; se non è ancora uscito, il registro del funding di
    Binance (REST) quando raggiungibile; altrimenti None (mai stimato)."""
    nome = f"{simbolo}-fundingRate-{anno:04d}-{mese:02d}.zip"
    p = CARTELLA_DATI / "funding" / simbolo / nome
    if _scarica(f"{BASE_FUNDING}/{simbolo}/{nome}", p, impronte):
        out = []
        for r in _righe_zip(p):
            ts = int(float(r[0]))
            if ts > 10 ** 14:
                ts //= 1000
            out.append((ts - ts % 1000, float(r[-1])))
        return sorted(out)
    inizio = int(datetime(anno, mese, 1, tzinfo=UTC).timestamp() * 1000)
    fine = int((datetime(anno + (mese == 12), mese % 12 + 1, 1, tzinfo=UTC)).timestamp() * 1000)
    cache = CARTELLA_DATI / "funding_rest" / simbolo / f"{anno:04d}-{mese:02d}.json"
    try:
        out, da = [], inizio
        while da < fine:
            url = f"{REST_FUNDING}?symbol={simbolo}&startTime={da}&endTime={fine}&limit=1000"
            r = fg._http(url)
            if not r:
                return None
            lista = json.loads(r)
            if not lista:
                break
            out += [(int(x["fundingTime"]) - int(x["fundingTime"]) % 1000, float(x["fundingRate"])) for x in lista]
            da = int(lista[-1]["fundingTime"]) + 1
            if len(lista) < 1000:
                break
    except Exception:                                                        # noqa: BLE001
        return None
    # il mese corrente non è finito: si usa solo per intervalli che finiscono prima di adesso (controllato da chi chiama)
    return sorted(set(out))


BASE_PREMIO = "https://data.binance.vision/data/futures/um/daily/premiumIndexKlines"


def premio_serie(simbolo: str, da: datetime, a: datetime, impronte: Dict[str, str]):
    """Indice del premio a 1 ora (chiusura), indice = ora dall'epoca. Prima `premio_ore` del paper del programma 6 (importata, non
    cambiata); se non ha i file di quel simbolo, gli stessi file giornalieri da data.binance.vision in questa cartella dati."""
    import pandas as pd
    from research.programma6.paper.aggiorna import premio_ore
    try:
        p = premio_ore(simbolo)
    except Exception:                                                        # noqa: BLE001
        p = pd.Series(dtype=float)
    if not p.empty and p.index.max() * 3600 >= int((a - timedelta(hours=8)).timestamp()):
        return p
    ore, giorno = {}, da.date() - timedelta(days=1)
    while giorno <= a.date():
        f = CARTELLA_DATI / "premio" / simbolo / f"{simbolo}-1h-{giorno.isoformat()}.zip"
        if _scarica(f"{BASE_PREMIO}/{simbolo}/1h/{f.name}", f, impronte):
            for r in _righe_zip(f):
                ts = int(float(r[0]))
                if ts > 10 ** 14:
                    ts //= 1000
                ore[ts // 3_600_000] = float(r[4])
        giorno += timedelta(days=1)
    return pd.Series(ore).sort_index() if ore else pd.Series(dtype=float)


def funding_stimato(simbolo: str, da: datetime, a: datetime, impronte: Dict[str, str]) -> Optional[float]:
    """Funding stimato dal premio orario (formula del paper, `funding_da_premio` importata senza cambiarla), un tasso per ognuno
    degli intervalli di 8 ore il cui regolamento (a fine intervallo) cade in [da, a). None se mancano ore di premio."""
    from research.programma6.paper.aggiorna import funding_da_premio
    p = premio_serie(simbolo, da, a, impronte)
    if p.empty:
        return None
    tot = 0.0
    k = int(da.timestamp()) // 3600 // 8 - 1
    while True:
        regola = (k + 1) * 8 * 3600
        if regola >= int(a.timestamp()):
            break
        if regola >= int(da.timestamp()):
            parte = p[(p.index // 8) == k]
            if len(parte) < 8:
                return None
            tot += float(funding_da_premio(parte).iloc[0])
        k += 1
    return tot


def somma_funding(simbolo: str, da: datetime, a: datetime, impronte: Dict[str, str]) -> Optional[Tuple[float, bool]]:
    """(somma dei tassi dei settlement in [da, a), stimato?). Mese per mese: il vero dal file mensile (o dal registro di Binance se
    raggiungibile); dove manca, la stima dal premio, segnata «funding stimato». None se nemmeno la stima si può fare."""
    ms = lambda t: int(t.timestamp() * 1000)
    totale, stimato = 0.0, False
    inizio = da
    while inizio < a:
        fine_mese = datetime(inizio.year + (inizio.month == 12), inizio.month % 12 + 1, 1, tzinfo=UTC)
        fine = min(a, fine_mese)
        m = funding_mese(simbolo, inizio.year, inizio.month, impronte)
        if m and max(t for t, _ in m) >= ms(fine) - 8 * 3600 * 1000:
            totale += sum(x for t, x in m if ms(inizio) <= t < ms(fine))
        else:
            st = funding_stimato(simbolo, inizio, fine, impronte)
            if st is None:
                return None
            totale += st
            stimato = True
        inizio = fine
    return totale, stimato


# ---------------------------------------------------------------------------
# Statistiche e giudizio (punto 9)
# ---------------------------------------------------------------------------

def soglia_t(n: int) -> float:
    """Φ⁻¹(1 − α/2), α = 0,0228 × min(1; n/60)². 2,76 a 30 casi, 2,57 a 40, 2,41 a 50, 2,28 da 60 in su."""
    x = min(1.0, n / 60)
    return statistics.NormalDist().inv_cdf(1 - ALFA_BASE * x * x / 2)


def blocco(casi: List[Tuple[dict, dict]]) -> dict:
    """casi: [(evento, misura dell'orizzonte)]. Media netta, direzione giusta, t sui casi e t con i casi del giorno insieme."""
    net = [m["netto"] for _, m in casi]
    s = fg.statistiche(net)
    s["giuste"] = sum(1 for _, m in casi if m["lordo"] > 0)
    s["quota_giuste"] = s["giuste"] / s["n"] if s["n"] else None
    per_giorno: Dict[str, List[float]] = {}
    for e, m in casi:
        per_giorno.setdefault(f"{e['ora_vera']:%Y-%m-%d}", []).append(m["netto"])
    sg = fg.statistiche([sum(v) / len(v) for v in per_giorno.values()])
    s["giorni"], s["t_giorni"] = sg["n"], sg["t"]
    ts = [t for t in (s["t"], sg["t"]) if t is not None]
    s["t_minimo"] = min(ts) if len(ts) == 2 else None      # vale il più basso; se uno manca non si può dire
    s["soglia_t"] = soglia_t(s["n"]) if s["n"] else None
    return s


def serve(s: dict) -> bool:
    return (s["n"] >= CASI_GIUDIZIO and s["media"] is not None and s["media"] >= MEDIA_MINIMA
            and s["quota_giuste"] is not None and s["quota_giuste"] >= QUOTA_MINIMA
            and s["t_minimo"] is not None and s["t_minimo"] >= s["soglia_t"])


def verdetto(per_verso: Dict[str, dict]) -> str:
    if any(serve(s) for s in per_verso.values()):
        return "SERVE (almeno un verso)"
    n = max((s["n"] for s in per_verso.values()), default=0)
    if n >= CASI_STOP:
        return "NON SERVE (150 casi senza che nessun verso serva: la misura si ferma)"
    if n >= CASI_GIUDIZIO:
        return "IN CORSO (30 casi o più, nessun verso serve ancora; prima di 150 non si dice «non serve»)"
    return f"IN CORSO ({n} casi con le 72 ore complete: il giudizio comincia da {CASI_GIUDIZIO})"


def del_giorno(giudizio: str, adesso: datetime, finiti_senza_file: int) -> str:
    """Il giudizio vale solo di lunedì (punto 9) e solo con tutti i casi già finiti contati (revisione del 31 dicembre 2026): il 31 dicembre, giovedì, la
    misura diceva «SERVE» mentre MAGMA, salita di quasi dieci volte, era già finita ma aspettava il file dei prezzi di Binance."""
    if giudizio.startswith("SERVE") and (adesso.weekday() != 0 or finiti_senza_file):
        return (f"SOLO UN'INDICAZIONE, non un giudizio: sopra la soglia, ma il giudizio vale di lunedì e con tutti i casi finiti contati "
                f"({finiti_senza_file} aspettano ancora il file dei prezzi)")
    return giudizio


# ---------------------------------------------------------------------------
# Misura di un evento
# ---------------------------------------------------------------------------

def ingresso(ora_vera: datetime) -> datetime:
    """Punto 4: apertura della prima ora intera dopo l'ora vera, più un'ora."""
    return fg.prima_ora_intera_dopo(ora_vera) + timedelta(hours=1)


def spese(simbolo: str) -> float:
    return fg.spese(simbolo)


def misura_orizzonte(e: dict, ore: int, impronte: Dict[str, str]) -> Optional[dict]:
    """Rendimenti dei due versi a `ore` ore, o None se un dato manca (orizzonte incompleto)."""
    ing = ingresso(e["ora_vera"])
    usc = ing + timedelta(hours=ore)
    s = e["simbolo"]
    r, rb = fg.rendimento(s, ing, usc), fg.rendimento("BTCUSDT", ing, usc)
    if r is None or rb is None:
        return None
    sc_, sb_ = somma_funding(s, ing, usc, impronte), somma_funding("BTCUSDT", ing, usc, impronte)
    if sc_ is None or sb_ is None:
        return None
    (fc, st_c), (fb, st_b) = sc_, sb_
    out = {"moneta": r, "bitcoin": rb, "funding_moneta": fc, "funding_bitcoin": fb, "funding_stimato": bool(st_c or st_b)}
    for verso, segno in (("su", 1), ("giù", -1)):
        lordo = segno * (r - rb)
        # su = lunga la moneta e corto Bitcoin: paga fc e incassa fb; giù il contrario. Il costo del funding ha il segno del verso.
        costo_funding = segno * (fc - fb)
        out[verso] = {"lordo": lordo, "netto": lordo - spese(s) - costo_funding,
                      "netto_senza_funding_bitcoin": lordo - spese(s) - segno * fc}
    return out


def prepara_mark(eventi: List[dict]) -> None:
    ric = set()
    for e in eventi:
        ing = ingresso(e["ora_vera"])
        for ore in (0,) + ORIZZONTI_ORE:
            t = ing + timedelta(hours=ore)
            for s in (e["simbolo"], "BTCUSDT"):
                ric.add((s, t.date()))
        for s in (e["simbolo"], "BTCUSDT"):
            ric.add((s, (ing - timedelta(hours=24)).date()))
    fg.prepara_dati(ric)


def rendimento_24h_prima(e: dict) -> Optional[float]:
    ing = ingresso(e["ora_vera"])
    return fg.rendimento(e["simbolo"], ing - timedelta(hours=24), ing)


def con_articoli(e: dict, elenco: dict) -> Optional[bool]:
    """Punto 7: ci sono articoli che citano la moneta nelle 24 ore prima dell'ora vera (archivio notizie, visti)? None se manca l'archivio."""
    from research.notizie import raccolta
    cerca = raccolta.citatore(elenco)
    fine = e["ora_vera"]
    inizio = fine - timedelta(hours=24)
    trovato, letto = False, False
    for g in sorted({inizio.date(), fine.date()}):
        f = RADICE / "research" / "notizie" / "archivio" / f"{g.isoformat()}.jsonl.gz"
        if not f.exists():
            continue
        letto = True
        with gzip.open(f, "rt", encoding="utf-8") as fh:
            for riga in fh:
                if not riga.strip():
                    continue
                a = json.loads(riga)
                try:
                    visto = datetime.strptime(a["visto"], "%Y-%m-%d %H:%M:%S").replace(tzinfo=UTC)
                except (KeyError, ValueError):
                    continue
                if inizio < visto <= fine and e["simbolo"] in cerca(f"{a.get('titolo', '')} {a.get('sommario', '')}"):
                    return True
    return False if letto else None


# ---------------------------------------------------------------------------
# Pubblicazione
# ---------------------------------------------------------------------------

def pct(x: Optional[float], d: int = 2) -> str:
    return fg.pct(x, d)


def num(x: Optional[float], d: int = 2) -> str:
    return fg.num(x, d)


def main() -> int:
    giri = let.leggi_giri()
    orari, fonte = ([], "non servita")
    if any(g["ora"] >= let.DAL - let.MARGINE_COMMIT for g in giri):
        orari, fonte = let.orari_commit(giri[-1]["ora"])
    ris = let.eventi_validi(giri, lambda t: let.ora_vera_da_commit(t, orari), let.carica_elenco)
    ev = [e for e in ris["eventi"] if e["simbolo"]]
    scartati_lettura = len(ris["eventi"]) - len(ev)
    adesso = datetime.now(UTC)
    impronte: Dict[str, str] = {}

    ammessi, scartati_volume, in_attesa_volume = [], [], []
    if ev:
        CARTELLA_DATI.mkdir(parents=True, exist_ok=True)
        for e in ev:
            vol, nota = volume_24h_prima(e["simbolo"], e["ora_vera"], impronte)
            e["volume_24h"], e["nota_volume"] = vol, nota
            if vol is None:
                (in_attesa_volume if "non ancora uscito" in nota else scartati_volume).append(e)
            elif vol >= VOLUME_MINIMO:
                ammessi.append(e)
            else:
                scartati_volume.append(e)
        prepara_mark(ammessi)
        for e in ammessi:
            ing = ingresso(e["ora_vera"])
            e["ingresso"] = ing
            e["misure"] = {str(o): misura_orizzonte(e, o, impronte) for o in ORIZZONTI_ORE}
            e["rend_24h_prima"] = rendimento_24h_prima(e)
            elenco = let.carica_elenco(e["ora_vera"].strftime("%Y-%m"))
            e["articoli"] = con_articoli(e, elenco) if elenco else None

    def casi(verso: str, ore: int, filtro=lambda e: True):
        return [(e, {**e["misure"][str(ore)][verso]}) for e in ammessi
                if e["misure"][str(ore)] is not None and filtro(e)]

    per_ore = {str(o): {v: blocco(casi(v, o)) for v in VERSI} for o in ORIZZONTI_ORE}
    principale = per_ore[str(PRINCIPALE)]
    finiti_senza_file = sum(1 for e in ammessi if e["misure"][str(PRINCIPALE)] is None and e["ingresso"] + timedelta(hours=PRINCIPALE) <= adesso)
    giudizio = del_giorno(verdetto(principale), adesso, finiti_senza_file)
    gruppi = {
        "posizione 1-3": lambda e: e["posizione"] <= 3, "posizione 4-15": lambda e: e["posizione"] > 3,
        "rango sotto 300": lambda e: e["rango"] < 300, "rango 300 o più": lambda e: e["rango"] >= 300,
        "salita 24 ore prima oltre +15%": lambda e: e["rend_24h_prima"] is not None and e["rend_24h_prima"] > 0.15,
        "salita 24 ore prima non oltre +15%": lambda e: e["rend_24h_prima"] is not None and e["rend_24h_prima"] <= 0.15,
        "con articoli nelle 24 ore prima": lambda e: e["articoli"] is True,
        "senza articoli nelle 24 ore prima": lambda e: e["articoli"] is False,
    }
    sotto = {nome: {v: blocco(casi(v, PRINCIPALE, f)) for v in VERSI} for nome, f in gruppi.items()} if ammessi else {}

    uscita = {
        "regole": "research/programma7/DUECENTOCINQUANTACINQUESIMA.md", "seme": SEME, "generato": adesso.isoformat(timespec="seconds"),
        "fonte_ora_commit": fonte, "giudizio": giudizio, "finiti_senza_file": finiti_senza_file,
        "eventi_validi_dal_18_dicembre": len(ris["eventi"]), "scartati_dalla_lettura": scartati_lettura,
        "ammessi": len(ammessi), "scartati_volume_o_non_attivi": len(scartati_volume), "in_attesa_dei_file_del_volume": len(in_attesa_volume),
        "in_attesa_commit": len(ris["in_attesa_commit"]),
        "soglie_t": {str(n): round(soglia_t(n), 2) for n in (30, 40, 50, 60)},
        "per_orizzonte_ore": per_ore, "gruppi_72_ore": sotto,
        "casi": [{k: (v.isoformat() if isinstance(v, datetime) else v) for k, v in e.items()} for e in ev],
        "impronte_file_usati": impronte,
    }
    CARTELLA.mkdir(parents=True, exist_ok=True)
    (CARTELLA / "misura.json").write_text(json.dumps(uscita, indent=1, ensure_ascii=False, default=str))

    L: List[str] = ["# Prova 255, la misura: monete che entrano nella lista di tendenza di CoinGecko\n",
                    f"Regole: `research/programma7/DUECENTOCINQUANTACINQUESIMA.md`. Script: `research/notizie/tendenza_coingecko_misura.py` "
                    f"(legge gli eventi da `tendenza_coingecko_lettura.py`). Generato il {adesso:%Y-%m-%d %H:%M} UTC. Seme {SEME}.\n",
                    f"**Giudizio: {giudizio}.**\n",
                    f"* Eventi validi (ora vera dal 18 dicembre 2026): {len(ris['eventi'])}; scartati dalla lettura (senza perpetuo, ambigui, "
                    f"esclusi): {scartati_lettura}; abbinati {len(ev)}.",
                    f"* Ammessi dopo il volume (almeno 5 milioni di USDT nelle 24 ore prima): {len(ammessi)}; scartati (volume basso o perpetuo non attivo): "
                    f"{len(scartati_volume)}; in attesa dei file del volume: {len(in_attesa_volume)}; in attesa del commit: {len(ris['in_attesa_commit'])}.",
                    f"* Soglia del t (punto 9): {', '.join(f'{n} casi {soglia_t(n):.2f}' for n in (30, 40, 50, 60))} (da 60 in su 2,28). "
                    f"Il verso serve con media netta a 72 ore almeno +1%, direzione giusta almeno 55% e t (il più basso fra t sui casi e t con i giorni insieme) sopra soglia.\n"]
    if not ev:
        L.append("**Oggi non ci sono eventi validi** (nessuna prima entrata abbinata a un perpetuo con l'ora vera dal 18 dicembre 2026): "
                 "nessun rendimento calcolato, nessun prezzo guardato. Le righe fino al 17 dicembre non si usano.\n")
    else:
        L.append("## Per orizzonte e per verso (casi ammessi con l'orizzonte completo; netto = segno del verso, meno Bitcoin, meno spese, funding vero)\n")
        L.append("| ore | verso | casi | media netta | t sui casi | giorni | t con i giorni insieme | direzione giusta | serve |")
        L.append("|---|---|---|---|---|---|---|---|---|")
        for o in ORIZZONTI_ORE:
            for v in VERSI:
                s = per_ore[str(o)][v]
                qg = f"{s['giuste']}/{s['n']} ({pct(s['quota_giuste'], 0)})" if s["n"] else "n/d"
                L.append(f"| {o}{' (principale)' if o == PRINCIPALE else ''} | {v} | {s['n']} | {pct(s['media'])} | {num(s['t'])} | {s['giorni']} | "
                         f"{num(s['t_giorni'])} | {qg} | {('sì' if serve(s) else 'no') if o == PRINCIPALE else '-'} |")
        L.append("\n## Solo descrittivo (punto 7), a 72 ore, non entra nel giudizio\n")
        L.append("| gruppo | verso | casi | media netta | t | direzione giusta |")
        L.append("|---|---|---|---|---|---|")
        for nome, d in sotto.items():
            for v in VERSI:
                s = d[v]
                qg = f"{s['giuste']}/{s['n']} ({pct(s['quota_giuste'], 0)})" if s["n"] else "n/d"
                L.append(f"| {nome} | {v} | {s['n']} | {pct(s['media'])} | {num(s['t'])} | {qg} |")
        L.append("\nNon calcolati in questa versione: la quota degli eventi nel lato venduto di G1 quel giorno (serve leggere `ops/results`) e la "
                 "correlazione fra i casi dello stesso giorno (il t con i giorni insieme la tiene già in conto).\n")
        L.append("## Ogni caso\n")
        L.append("| ora vera | sigla | perpetuo | pos. | rango | volume 24 h (USDT) | ingresso | 24 ore su | 72 ore su | 72 ore giù | 168 ore su | nota |")
        L.append("|---|---|---|---|---|---|---|---|---|---|---|---|")
        for e in ev:
            ok = e in ammessi
            def c(o, v):
                m = e.get("misure", {}).get(str(o)) if ok else None
                return "n/c" if m is None else pct(m[v]["netto"])
            nota = ("funding stimato" if ok and any(m and m["funding_stimato"] for m in e["misure"].values()) else "") if ok else ("scartato: volume sotto 5 milioni o perpetuo non attivo" if e in scartati_volume else "in attesa del file del volume")
            vol = "n/d" if e.get("volume_24h") is None else f"{e['volume_24h'] / 1e6:.1f} mln"
            ing = f"{ingresso(e['ora_vera']):%m-%d %H:%M}"
            L.append(f"| {e['ora_vera']:%m-%d %H:%M} | {e['sigla']} | {e['simbolo']} | {e['posizione']} | {e['rango']} | {vol} | {ing} | "
                     f"{c(24, 'su')} | {c(72, 'su')} | {c(72, 'giù')} | {c(168, 'su')} | {nota} |")
    L.append("\n## Come ho letto le regole (scelte da controllare)\n")
    for riga in [
        "Eventi, ora vera e abbinamento: gli stessi di `tendenza_coingecko_lettura.py` (vedi `LETTURA.md`).",
        "Volume: somma del volume in USDT (campo «quote asset volume») delle 24 candele a un'ora complete che finiscono all'ora piena dell'evento. "
        "«Perpetuo attivo alla data»: i file delle candele esistono per quelle 24 ore; se mancano perché il giorno non è ancora uscito l'evento "
        "resta «in attesa», se mancano perché il perpetuo non c'era è scartato.",
        "Ingresso: apertura della prima ora intera strettamente dopo l'ora vera, più un'ora; uscita 24, 72, 168 ore dopo l'ingresso (apertura della candela del mark).",
        "Rendimento: mark della moneta meno mark di Bitcoin; verso giù = segno girato. Spese 0,14% (0,12% per BTC, ETH, SOL) una volta, come nei fatti gravi.",
        "Funding: la mossa è «moneta contro Bitcoin», quindi il funding si prende su tutte e due le gambe: per «su» si paga il funding della moneta e si "
        "incassa quello di Bitcoin (somma dei tassi dei settlement fra ingresso, incluso, e uscita, escluso); per «giù» il contrario. Il json tiene anche "
        "il netto senza la gamba Bitcoin. Il funding si prende dal file mensile di data.binance.vision, e per il mese in corso dal registro del funding di Binance "
        "se raggiungibile; dove manca (mese in corso) si usa la stima dal premio orario del paper del programma 6 (`premio_ore` e `funding_da_premio`, importate senza cambiarle), e quei casi sono segnati «funding stimato» (colonna «nota» e campo `funding_stimato` del json): quando esce il file del mese si rilancia e il numero diventa vero. Se manca anche il premio, l'orizzonte resta incompleto.",
        "Direzione giusta: rendimento lordo (con segno, meno Bitcoin, senza spese e senza funding) maggiore di zero.",
        "Il giudizio considera solo i casi con le 72 ore complete (e funding disponibile); la soglia del t usa n = i casi del verso; 150 casi: "
        "il conteggio per il verdetto «non serve» usa il verso con più casi.",
        "Articoli (punto 7): quelli dell'archivio con ora «visto» nelle 24 ore prima dell'ora vera, con la regola di `raccolta.citatore`.",
    ]:
        L.append(f"* {riga}")
    (CARTELLA / "MISURA.md").write_text("\n".join(L) + "\n")

    print(f"tendenza CoinGecko, misura: eventi validi {len(ris['eventi'])}, abbinati {len(ev)}, ammessi {len(ammessi)}, "
          f"in attesa del volume {len(in_attesa_volume)}, in attesa del commit {len(ris['in_attesa_commit'])}")
    for v in VERSI:
        s = principale[v]
        print(f"  72 ore {v}: casi {s['n']}, media {pct(s['media'])}, t {num(s['t_minimo'])} (soglia {num(s['soglia_t'])})")
    print(f"giudizio: {giudizio}")
    print("scritti: research/notizie/tendenze_coingecko/MISURA.md e misura.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
