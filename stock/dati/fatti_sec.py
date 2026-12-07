"""I fatti delle aziende dalla SEC con la data di deposito di ogni valore: il caricatore comune del lotto 2 del banco di prova
(`stock/prove/banco_lotto2.py`, schede in `stock/prove/banco/SCHEDA_Ixxx.md`).

    SEC_CONTATTO="…" python -m stock.dati.fatti_sec      # riempie la cache con i fatti dei membri dell'S&P 500 2016-2024 (niente nel repo)

* **La fonte:** i fatti di ogni azienda, `https://data.sec.gov/api/xbrl/companyfacts/CIK##########.json`: per ogni elemento (per esempio
  `us-gaap:Revenues`) tutti i valori depositati, ognuno con il periodo (`start` e `end`; solo `end` per i valori a una data), la data di
  deposito (`filed`), la forma (`form`) e il numero del deposito (`accn`). Lo stesso periodo torna in più depositi: il bilancio dopo lo
  ripete come confronto, a volte corretto.
* **Il primo valore depositato:** per ogni elemento e periodo si tiene solo il valore del primo deposito (a pari giorno: prima la forma
  originale, poi la correzione «/A», poi il numero del deposito più piccolo). Un valore corretto dopo non entra mai, nemmeno dopo la sua
  data. Solo le forme dei bilanci (10-K, 10-Q, le correzioni «/A» e i periodi di transizione 10-KT, 10-QT) e solo i depositi fino al 31
  dicembre 2024 (dal 2025 è il periodo chiuso).
* **Le voci:** ogni voce delle schede (ricavi, utile, beni, ...) ha i suoi elementi in ordine (`VOCI`; ricavi e costo del venduto
  nell'ordine della prova 31, `conti.py`). Per ogni periodo vale il primo valore depositato fra tutti gli elementi della voce; a pari
  giorno, il primo elemento dell'ordine. Così un elemento nuovo che ripete un periodo vecchio dopo (per esempio i ricavi rifatti con le
  regole del 2018) non sostituisce il valore depositato allora.
* **I periodi:** i valori a una data e quelli che durano un trimestre (da 70 a 110 giorni) o un esercizio (da 340 a 390 giorni); i valori
  «da inizio anno» di 6 e 9 mesi non servono alle schede e si tolgono. `trimestri` mette in fila i trimestri dell'esercizio (il quarto =
  l'anno meno i primi tre, come dicono le schede, **solo se l'anno e i primi tre vengono dallo stesso elemento**: altrimenti niente quarto,
  e chi chiama lo conta; precisazione del 7 dicembre 2026, dopo la revisione e prima di qualsiasi calcolo).
* **La cache** sta fuori dal repository (`archivio.cartella_dati()`, di solito `~/stock_dati/sec/fatti_completi/`): per ogni azienda il
  file della SEC ridotto agli elementi di `VOCI`, compresso; se `VOCI` cresce, il file si riscarica. Nel repository non va niente: i
  segnali leggono i fatti dalla cache nel lavoro di GitHub.

La SEC chiede un indirizzo di contatto nell'intestazione: si legge solo dall'ambiente (`SEC_CONTATTO`, `dirigenti.intestazione`), mai in un
file; senza, il caricatore si ferma con un messaggio chiaro (`contatto`). Al massimo una richiesta al secondo.

Gli elenchi dei depositi (`https://data.sec.gov/submissions/CIK##########.json` e le pagine più vecchie, gli stessi file e la stessa
cartella di `bilanci.py`) danno il settore (`sic`), la sede (`addresses`) e i depositi con tipo, data di deposito e data di fine del
periodo (`elenco`, `settore`, `sede`, `depositi`).
"""
from __future__ import annotations

import gzip
import json
import time
import zlib
from collections.abc import Callable, Iterable, Mapping, Sequence
from datetime import date, timedelta
from pathlib import Path
from typing import Any, NamedTuple

import numpy as np
import pandas as pd
import requests

from stock.dati.archivio import cartella_dati

URL_FATTI = "https://data.sec.gov/api/xbrl/companyfacts/CIK{cik:010d}.json"
URL_ELENCHI = "https://data.sec.gov/submissions/{nome}"
FINO = date(2024, 12, 31)
ATTESA = 1.0                                     # secondi dopo ogni richiesta: al massimo una al secondo
FORME = frozenset({"10-K", "10-Q", "10-K/A", "10-Q/A", "10-KT", "10-QT", "10-KT/A", "10-QT/A"})
TRIMESTRE = (70, 110)                            # giorni di un trimestre (13 o 14 settimane, o tre mesi)
ESERCIZIO = (340, 390)                           # giorni di un esercizio (52 o 53 settimane, o un anno)
TOLLERANZA = 3                                   # giorni: un trimestre comincia il giorno dopo la fine del precedente, ± 3
QUI = Path(__file__).resolve().parents[1] / "prove" / "dati"

# voce → elementi us-gaap in ordine (a pari giorno di deposito vale il primo)
VOCI: dict[str, tuple[str, ...]] = {
    "ricavi": ("Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax", "SalesRevenueNet",
               "RevenueFromContractWithCustomerIncludingAssessedTax"),                       # l'ordine della prova 31
    "costo_del_venduto": ("CostOfRevenue", "CostOfGoodsAndServicesSold", "CostOfGoodsSold",
                          "CostOfGoodsAndServiceExcludingDepreciationDepletionAndAmortization"),  # l'ordine della prova 31
    "spese_generali": ("SellingGeneralAndAdministrativeExpense",),
    "spese_amministrative": ("GeneralAndAdministrativeExpense",),                 # le due parti, per chi non dà la somma
    "spese_di_vendita": ("SellingAndMarketingExpense", "SellingExpense"),
    "utile_lordo": ("GrossProfit",),                                             # la redditività lorda (I124, I66, I121), come la prova 31
    "utile_netto": ("NetIncomeLoss",),
    "utile_complessivo": ("ProfitLoss", "NetIncomeLoss"),                       # con la parte dei soci di minoranza, se c'è
    "utile_continuative": ("IncomeLossFromContinuingOperations",),
    "utile_cessate": ("IncomeLossFromDiscontinuedOperationsNetOfTax",
                      "IncomeLossFromDiscontinuedOperationsNetOfTaxAttributableToReportingEntity"),
    "utile_per_azione_diluito": ("EarningsPerShareDiluted", "EarningsPerShareBasicAndDiluted"),
    "ammortamenti": ("DepreciationDepletionAndAmortization", "DepreciationAndAmortization", "DepreciationAmortizationAndAccretionNet",
                     "Depreciation"),
    "flusso_operativo": ("NetCashProvidedByUsedInOperatingActivities",
                         "NetCashProvidedByUsedInOperatingActivitiesContinuingOperations"),
    "beni": ("Assets",),
    "attivo_corrente": ("AssetsCurrent",),
    "passivo_corrente": ("LiabilitiesCurrent",),
    "cassa_e_breve": ("CashCashEquivalentsAndShortTermInvestments",),
    "cassa": ("CashAndCashEquivalentsAtCarryingValue", "Cash"),
    "investimenti_a_breve": ("ShortTermInvestments",),
    "debito_a_breve": ("DebtCurrent",),
    "prestiti_a_breve": ("ShortTermBorrowings",),
    "carta_commerciale": ("CommercialPaper",),
    "debito_lungo_corrente": ("LongTermDebtCurrent",),
    "tasse_da_pagare": ("AccruedIncomeTaxesCurrent", "TaxesPayableCurrent"),
    "crediti": ("AccountsReceivableNetCurrent", "ReceivablesNetCurrent"),
    "immobilizzazioni": ("PropertyPlantAndEquipmentNet",
                         "PropertyPlantAndEquipmentAndFinanceLeaseRightOfUseAssetAfterAccumulatedDepreciationAndAmortization"),
    "debito_lungo": ("LongTermDebtNoncurrent", "LongTermDebtAndCapitalLeaseObligations"),
    "debito_lungo_totale": ("LongTermDebt",),                                     # con la parte corrente
    "patrimonio": ("StockholdersEquity", "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest"),
    "azioni_fine": ("CommonStockSharesOutstanding",),
}
UNITA = {"utile_per_azione_diluito": "USD/shares", "azioni_fine": "shares"}     # le altre voci in dollari ("USD")
COLONNE = ["cik", "voce", "elemento", "inizio", "fine", "giorni", "deposito", "forma", "numero", "valore"]


class Valore(NamedTuple):
    inizio: date | None          # None per un valore a una data
    fine: date
    deposito: date
    valore: float
    forma: str = ""              # la forma del primo deposito (10-K, 10-Q, ...)
    elemento: str = ""           # l'elemento us-gaap del valore (per il quarto trimestre: lo stesso dell'anno e dei primi tre)


class Trimestre(NamedTuple):
    esercizio: date              # l'inizio dell'esercizio
    numero: int                  # da 1 a 4
    inizio: date
    fine: date
    valore: float
    deposito: date               # quando è noto: per il quarto, il deposito più tardi fra l'anno e i primi tre


def elementi(voci: Iterable[str] | None = None) -> list[str]:
    """Gli elementi us-gaap delle voci (tutte, senza `voci`)."""
    return sorted({e for v in (VOCI if voci is None else voci) for e in VOCI[v]})


# --- la rete e la cache -----------------------------------------------------------------------------------------------------------------
def contatto() -> dict:
    """L'intestazione con il contatto per la SEC, letto solo dall'ambiente (`SEC_CONTATTO`, `dirigenti.intestazione`). Senza, il programma
    si ferma con un messaggio chiaro."""
    from stock.dati.dirigenti import intestazione
    try:
        return intestazione()
    except RuntimeError as e:
        raise SystemExit("fatti della SEC: manca SEC_CONTATTO nell'ambiente (un indirizzo di contatto, chiesto dalla SEC a chi scarica). "
                         "Nel lavoro di GitHub viene dal segreto SEC_CONTATTO; in locale: SEC_CONTATTO=\"progetto indirizzo@email\". "
                         "Non va mai scritto in un file.") from e


def _chiedi(url: str, intestazione: Mapping[str, str]) -> requests.Response:
    """Una richiesta alla SEC, poi una pausa (al massimo una al secondo); gli errori passeggeri si riprovano 5 volte, poi ci si ferma."""
    ultimo = None
    for n in range(5):
        try:
            r = requests.get(url, headers=dict(intestazione), timeout=120)
        except requests.RequestException as e:          # rete: si riprova
            ultimo = f"{type(e).__name__}"
            time.sleep(ATTESA + 2 ** (n + 1))
            continue
        time.sleep(ATTESA)
        if r.status_code in (200, 404):
            return r
        ultimo = str(r.status_code)
        time.sleep(2 ** (n + 1))
    raise SystemExit(f"fatti della SEC fermati: {url} non risponde ({ultimo}) dopo 5 prove. Rilanciare il lavoro.")


def cartella_fatti() -> Path:
    p = cartella_dati() / "sec" / "fatti_completi"
    p.mkdir(parents=True, exist_ok=True)
    return p


def ridotto(j: Mapping[str, Any], tenuti: Sequence[str]) -> dict:
    """Dei fatti di un'azienda, solo gli elementi us-gaap `tenuti` (con le loro unità)."""
    g = ((j or {}).get("facts") or {}).get("us-gaap") or {}
    return {"cik": (j or {}).get("cik"), "facts": {"us-gaap": {e: {"units": g[e].get("units", {})} for e in tenuti if e in g}}}


def fatti(cik: int, intestazione: Mapping[str, str] | None = None, tenuti: Sequence[str] | None = None) -> dict | None:
    """I fatti di un'azienda ridotti agli elementi di `VOCI`, dalla cache o dalla SEC (None se la SEC non li ha). Il file della cache
    scrive quali elementi tiene: se ne manca uno che serve, si riscarica."""
    tenuti = sorted(tenuti or elementi())
    p = cartella_fatti() / f"CIK{int(cik):010d}.json.gz"
    if p.exists():
        c = json.loads(gzip.decompress(p.read_bytes()))
        if set(tenuti) <= set(c.get("elementi", [])):
            return None if c.get("assente") else c["fatti"]
    r = _chiedi(URL_FATTI.format(cik=int(cik)), intestazione or contatto())
    if r.status_code == 404:
        p.write_bytes(gzip.compress(json.dumps({"elementi": tenuti, "assente": True}).encode()))
        return None
    j = ridotto(r.json(), tenuti)
    p.write_bytes(gzip.compress(json.dumps({"elementi": tenuti, "fatti": j}).encode()))
    return j


def _pagina(nome: str, intestazione: Mapping[str, str] | None) -> dict | None:
    """Una pagina degli elenchi dei depositi, nella stessa cartella di `bilanci.py` (`~/stock_dati/sec/<nome>`)."""
    p = cartella_dati() / "sec" / nome
    if p.exists():
        t = p.read_text()
        return json.loads(t) if t else None
    p.parent.mkdir(parents=True, exist_ok=True)
    r = _chiedi(URL_ELENCHI.format(nome=nome), intestazione or contatto())
    if r.status_code == 404:
        p.write_text("")
        return None
    p.write_text(r.text)
    return r.json()


def elenco(cik: int, intestazione: Mapping[str, str] | None = None, dal: date | None = None) -> dict | None:
    """L'elenco dei depositi di un'azienda. Con `dal`, anche le pagine dei depositi più vecchi che arrivano almeno a quel giorno
    (`filingTo`), unite all'elenco recente in `filings.pagine`."""
    j = _pagina(f"CIK{int(cik):010d}.json", intestazione)
    if j is None or dal is None:
        return j
    pagine = [j.get("filings", {}).get("recent", {})]
    for f in j.get("filings", {}).get("files", []) or []:
        a = f.get("filingTo")
        if a and date.fromisoformat(a) < dal:
            continue
        x = _pagina(f["name"], intestazione)
        if x:
            pagine.append(x)
    return {**j, "filings": {**j.get("filings", {}), "pagine": pagine}}


def settore(j: Mapping[str, Any] | None) -> int | None:
    """Il codice di settore SIC dell'elenco della SEC (quello di oggi)."""
    s = str((j or {}).get("sic") or "").strip()
    return int(s) if s.isdigit() else None


def sede(j: Mapping[str, Any] | None) -> str | None:
    """Il codice postale (le prime 5 cifre) dell'indirizzo «business» dell'elenco della SEC (la sede di oggi); None se non è americano."""
    b = ((j or {}).get("addresses") or {}).get("business") or {}
    z = "".join(ch for ch in str(b.get("zipCode") or "") if ch.isdigit())[:5]
    return z if len(z) == 5 and not b.get("isForeignLocation") else None


def depositi(j: Mapping[str, Any] | None) -> pd.DataFrame:
    """I depositi di un elenco (con le pagine vecchie se ci sono): forma, data di deposito, data di fine del periodo (vuota se manca)."""
    pagine = ((j or {}).get("filings") or {}).get("pagine")
    if pagine is None:
        pagine = [((j or {}).get("filings") or {}).get("recent") or {}]
    righe = []
    for p in pagine:
        forme, dep, fine = p.get("form", []), p.get("filingDate", []), p.get("reportDate", [])
        for k in range(len(forme)):
            f = fine[k] if k < len(fine) else ""
            righe.append((forme[k], date.fromisoformat(dep[k]), date.fromisoformat(f) if f else None))
    d = pd.DataFrame(righe, columns=["forma", "deposito", "fine_periodo"])
    return d.drop_duplicates().sort_values(["deposito", "forma"], kind="stable").reset_index(drop=True)


# --- dai fatti alle tabelle ----------------------------------------------------------------------------------------------------------------
def righe(j: Mapping[str, Any] | None, cik: int, voci: Iterable[str] | None = None) -> pd.DataFrame:
    """Tutti i valori depositati delle voci (prima di scegliere il primo): solo le forme dei bilanci, i depositi fino al 31 dicembre 2024,
    i valori a una data e quelli di un trimestre o di un esercizio."""
    g = ((j or {}).get("facts") or {}).get("us-gaap") or {}
    pezzi = []
    for voce in (VOCI if voci is None else voci):
        unita = UNITA.get(voce, "USD")
        for ordine, e in enumerate(VOCI[voce]):
            v = ((g.get(e) or {}).get("units") or {}).get(unita) or []
            if v:
                d = pd.DataFrame(v)
                d["voce"], d["elemento"], d["ordine"] = voce, e, ordine
                pezzi.append(d)
    if not pezzi:
        return pd.DataFrame(columns=[*COLONNE, "ordine"])
    d = pd.concat(pezzi, ignore_index=True)
    for c in ("start", "accn", "form", "filed", "end", "val"):
        if c not in d:
            d[c] = None
    d = d[d["form"].isin(FORME) & d["end"].notna() & d["filed"].notna() & d["val"].notna()]
    out = pd.DataFrame({"cik": int(cik), "voce": d["voce"].to_numpy(object), "elemento": d["elemento"].to_numpy(object),
                        "inizio": pd.to_datetime(d["start"], errors="coerce").to_numpy("datetime64[ns]"),
                        "fine": pd.to_datetime(d["end"], errors="coerce").to_numpy("datetime64[ns]"),
                        "deposito": pd.to_datetime(d["filed"], errors="coerce").to_numpy("datetime64[ns]"),
                        "forma": d["form"].to_numpy(object), "numero": d["accn"].astype(str).to_numpy(object),
                        "valore": pd.to_numeric(d["val"], errors="coerce").to_numpy(float), "ordine": d["ordine"].to_numpy(int)})
    out = out[out["fine"].notna() & out["deposito"].notna() & np.isfinite(out["valore"])]
    limite = np.datetime64(FINO, "ns")
    out = out[(out["deposito"] <= limite) & (out["fine"] <= limite)]
    giorni = (out["fine"] - out["inizio"]).dt.days
    out = out.assign(giorni=giorni.fillna(0).astype(int))
    tieni = out["inizio"].isna() | giorni.between(*TRIMESTRE) | giorni.between(*ESERCIZIO)
    return out[tieni].reset_index(drop=True)


def primi_valori(d: pd.DataFrame) -> pd.DataFrame:
    """Per ogni elemento e periodo il primo valore depositato (a pari giorno: la forma originale prima della correzione «/A», poi il numero
    del deposito più piccolo)."""
    if not len(d):
        return d
    d = d.assign(_correzione=d["forma"].str.endswith("/A").astype(int))
    d = d.sort_values(["cik", "voce", "elemento", "inizio", "fine", "deposito", "_correzione", "numero"], kind="stable",
                      na_position="first")
    return d.drop_duplicates(["cik", "voce", "elemento", "inizio", "fine"], keep="first").drop(columns="_correzione")


def per_voce(d: pd.DataFrame) -> pd.DataFrame:
    """Per ogni voce e periodo il primo valore depositato fra i suoi elementi; a pari giorno, il primo elemento dell'ordine di `VOCI`."""
    if not len(d):
        return pd.DataFrame(columns=COLONNE)
    d = d.sort_values(["cik", "voce", "inizio", "fine", "deposito", "ordine"], kind="stable", na_position="first")
    d = d.drop_duplicates(["cik", "voce", "inizio", "fine"], keep="first")
    return d[COLONNE].sort_values(["cik", "voce", "fine", "inizio"], kind="stable", na_position="first").reset_index(drop=True)


def tabella_di(j: Mapping[str, Any] | None, cik: int, voci: Iterable[str] | None = None) -> pd.DataFrame:
    """I valori di un'azienda: per ogni voce e periodo il primo valore depositato."""
    return per_voce(primi_valori(righe(j, cik, voci)))


def con_la_data(t: pd.DataFrame) -> pd.DataFrame:
    """La tabella per il banco: nell'indice il giorno da cui il valore si può usare, il giorno dopo il deposito (un valore depositato il
    giorno D, forse dopo la chiusura, entra nelle decisioni dal giorno dopo: «depositato prima di D»)."""
    t = t.sort_values(["deposito", "cik", "voce", "fine"], kind="stable")
    return t.set_index(pd.DatetimeIndex(t["deposito"] + pd.Timedelta(days=1), name="pubblico"))


def tabella(ciks: Iterable[int], voci: Iterable[str], finta: bool = False, intestazione: Mapping[str, str] | None = None,
            avanzamento: bool = False) -> pd.DataFrame:
    """I valori delle voci per le aziende (codici SEC), con il primo valore depositato per periodo e il giorno da cui si usa nell'indice.
    Con `finta` i fatti finti di `fatti_finti`, senza rete; altrimenti la cache o la SEC (serve `SEC_CONTATTO`, anche con la cache
    piena: lo chiede la scheda)."""
    voci = list(voci)
    h = None if finta else (intestazione or contatto())
    pezzi = []
    ciks = sorted({int(c) for c in ciks})
    for k, cik in enumerate(ciks):
        j = fatti_finti(cik) if finta else fatti(cik, h)
        t = tabella_di(j, cik, voci)
        if len(t):
            pezzi.append(t)
        if avanzamento and k % 100 == 99:
            print(f"fatti della SEC: {k + 1} aziende su {len(ciks)}", flush=True)
    t = pd.concat(pezzi, ignore_index=True) if pezzi else pd.DataFrame(columns=COLONNE)
    for c in ("inizio", "fine", "deposito"):
        t[c] = pd.to_datetime(t[c])
    return con_la_data(t)


# --- dai valori ai periodi --------------------------------------------------------------------------------------------------------------
def per_azienda(t: pd.DataFrame, ciks: Iterable[int] | None = None) -> dict[int, dict[str, list[Valore]]]:
    """Codice → voce → i valori (inizio, fine, deposito, valore, forma, elemento) in ordine di fine."""
    if ciks is not None:
        t = t[t["cik"].isin(list(ciks))]
    if not len(t):
        return {}
    voce_cod, nomi = pd.factorize(t["voce"])
    cik = t["cik"].to_numpy(np.int64)
    ini = t["inizio"].to_numpy("datetime64[D]")
    fin = t["fine"].to_numpy("datetime64[D]")
    dep = t["deposito"].to_numpy("datetime64[D]")
    val = t["valore"].to_numpy(float)
    frm = t["forma"].to_numpy(object)
    ele = (t["elemento"] if "elemento" in t else pd.Series([""] * len(t))).to_numpy(object)
    o = np.lexsort((dep, fin, voce_cod, cik))
    cik, voce_cod, ini, fin, dep, val, frm, ele = cik[o], voce_cod[o], ini[o], fin[o], dep[o], val[o], frm[o], ele[o]
    tagli = np.flatnonzero((np.diff(cik) != 0) | (np.diff(voce_cod) != 0)) + 1
    out: dict[int, dict[str, list[Valore]]] = {}
    for a, b in zip(np.concatenate([[0], tagli]), np.concatenate([tagli, [len(cik)]])):
        out.setdefault(int(cik[a]), {})[str(nomi[voce_cod[a]])] = [
            Valore(i, f, d, v, str(m), str(e)) for i, f, d, v, m, e in zip(ini[a:b].tolist(), fin[a:b].tolist(), dep[a:b].tolist(),
                                                                           val[a:b].tolist(), frm[a:b].tolist(), ele[a:b].tolist())]
    return out


def durata(v: Valore) -> int | None:
    return None if v.inizio is None else (v.fine - v.inizio).days


def annui(valori: Iterable[Valore]) -> dict[date, Valore]:
    """Fine dell'esercizio → il valore dell'esercizio (da 340 a 390 giorni); con due periodi annui con la stessa fine, il primo depositato
    (poi il più vicino a 365 giorni)."""
    out: dict[date, Valore] = {}
    for v in sorted((x for x in valori if x.inizio is not None and ESERCIZIO[0] <= durata(x) <= ESERCIZIO[1]),
                    key=lambda x: (x.fine, x.deposito, abs(durata(x) - 365))):
        out.setdefault(v.fine, v)
    return out


def a_data(valori: Iterable[Valore], giorno: date, tolleranza: int = TOLLERANZA) -> Valore | None:
    """Il valore a una data del `giorno` (lo stesso giorno, altrimenti il più vicino entro `tolleranza` giorni; a pari distanza il giorno
    prima)."""
    migliore = None
    for v in valori:
        if v.inizio is not None:
            continue
        d = abs((v.fine - giorno).days)
        if d <= tolleranza and (migliore is None or (d, v.fine) < migliore[0]):
            migliore = ((d, v.fine), v)
    return None if migliore is None else migliore[1]


def trimestri(valori: Sequence[Valore], fattore: Callable[[date], float] | None = None,
              persi: list[Valore] | None = None) -> list[Trimestre]:
    """I trimestri dell'esercizio in fila, dai valori di un trimestre (da 70 a 110 giorni) e di un esercizio. Gli esercizi cominciano dove
    comincia un valore annuo o il giorno dopo la fine di uno; il primo trimestre comincia con l'esercizio (± 3 giorni), il secondo e il
    terzo il giorno dopo la fine del precedente (± 3 giorni). **Il quarto = l'anno meno i primi tre** (le schede), con il deposito più tardi
    fra i quattro, **solo se l'anno e i primi tre vengono dallo stesso elemento** (un elemento diverso può avere un altro perimetro, per
    esempio i ricavi con gli altri ricavi): altrimenti niente quarto, e il valore dell'anno va in `persi` (per contarli). Un valore di tre
    mesi che finisce con l'esercizio non si usa. `fattore(deposito)` moltiplica ogni valore prima del conto (per l'utile per azione: la base
    dei frazionamenti)."""
    f = fattore or (lambda d: 1.0)
    anni = sorted(annui(valori).values(), key=lambda v: v.fine)
    tri: dict[date, list[Valore]] = {}
    for v in valori:
        if v.inizio is not None and TRIMESTRE[0] <= durata(v) <= TRIMESTRE[1]:
            tri.setdefault(v.inizio, []).append(v)

    def cerca(giorno: date) -> Valore | None:
        c = [x for k in range(-TOLLERANZA, TOLLERANZA + 1) for x in tri.get(giorno + timedelta(days=k), [])]
        return min(c, key=lambda x: (abs((x.inizio - giorno).days), x.deposito, abs(durata(x) - 91))) if c else None
    inizi: list[date] = []
    for s in sorted({a.inizio for a in anni} | {a.fine + timedelta(days=1) for a in anni}):
        if not inizi or (s - inizi[-1]).days > TOLLERANZA:
            inizi.append(s)
    out: dict[date, Trimestre] = {}
    for s in inizi:
        anno = min((a for a in anni if abs((a.inizio - s).days) <= TOLLERANZA), key=lambda a: abs((a.inizio - s).days), default=None)
        catena: list[Trimestre] = []
        elementi_di: list[str] = []                                   # l'elemento di ognuno dei primi tre
        giorno = s
        for n in (1, 2, 3):
            r = cerca(giorno)
            if r is None or (anno is not None and (anno.fine - r.fine).days < TRIMESTRE[0]):
                break
            catena.append(Trimestre(s, n, r.inizio, r.fine, r.valore * f(r.deposito), r.deposito))
            elementi_di.append(r.elemento)
            giorno = r.fine + timedelta(days=1)
        if anno is not None and len(catena) == 3 and TRIMESTRE[0] <= (anno.fine - catena[-1].fine).days <= TRIMESTRE[1]:
            if any(e != anno.elemento for e in elementi_di):          # elementi diversi: niente quarto, e si conta
                if persi is not None:
                    persi.append(anno)
            else:
                catena.append(Trimestre(s, 4, catena[-1].fine + timedelta(days=1), anno.fine,
                                        anno.valore * f(anno.deposito) - sum(c.valore for c in catena),
                                        max(anno.deposito, *(c.deposito for c in catena))))
        for c in catena:
            out.setdefault(c.fine, c)
    return [out[k] for k in sorted(out)]


def consecutivi(t: Sequence[Trimestre]) -> bool:
    """I trimestri sono uno dopo l'altro, senza buchi (ognuno comincia il giorno dopo la fine del precedente, ± 3 giorni)."""
    return all(abs((b.inizio - a.fine).days - 1) <= TOLLERANZA for a, b in zip(t, t[1:]))


# --- i fatti finti (prova locale e test, senza rete) --------------------------------------------------------------------------------
def _accn(cik: int, d: date, n: int) -> str:
    return f"{cik % 10 ** 10:010d}-{d.year % 100:02d}-{n:06d}"


def _mesi(d: date, n: int) -> date:
    m = d.month - 1 + n
    return date(d.year + m // 12, m % 12 + 1, 1)


def fatti_finti(cik: int) -> dict:
    """I fatti di un'azienda finta nel formato della SEC (`companyfacts`), dal 2008 al 2025, per la prova locale e i test: esercizi che
    finiscono a fine dicembre, marzo, giugno o settembre; i 10-Q 40 giorni dopo il trimestre e i 10-K 60 giorni dopo l'esercizio, con i
    confronti dell'anno prima rifatti dell'1-2% (i valori corretti dopo, che non devono entrare); i valori «da inizio anno» di 6 e 9 mesi e
    i tre mesi del quarto trimestre nel 10-K (che non si usano); i ricavi con l'elemento nuovo dal 2018 per metà delle aziende; l'utile
    lordo scritto (`GrossProfit`) nei 10-K di un terzo delle aziende."""
    rng = np.random.default_rng(zlib.crc32(str(cik).encode()))
    fine_mese = (12, 3, 6, 9)[cik % 4]
    base = float(rng.uniform(2e9, 2e10))
    stagione = rng.permutation([0.85, 0.95, 1.05, 1.15])
    azioni = float(rng.uniform(1e8, 1e9))
    margine, peso_spese = float(rng.uniform(0.3, 0.6)), float(rng.uniform(0.1, 0.3))
    continuative = cik % 3 == 0
    fatti: dict[str, list[dict]] = {}

    def metti(elemento: str, riga: dict, unita: str = "USD") -> None:
        fatti.setdefault(elemento, {}).setdefault(unita, []).append(riga)

    def ricavi_el(fine: date) -> str:
        return "RevenueFromContractWithCustomerExcludingAssessedTax" if cik % 2 == 0 and fine >= date(2018, 1, 1) else (
            "SalesRevenueNet" if cik % 2 == 0 else "Revenues")
    n = 0
    for anno in range(2008, 2026):
        fine_es = date(anno, fine_mese, 1)
        fine_es = _mesi(fine_es, 1) - timedelta(days=1)                # l'ultimo giorno del mese
        inizio_es = _mesi(date(fine_es.year - 1, fine_es.month, 1), 1)
        crescita = 1.05 ** (anno - 2008) * float(rng.uniform(0.9, 1.1))
        q_ric = [base / 4 * crescita * stagione[k] * float(rng.uniform(0.95, 1.05)) for k in range(4)]
        q_utile = [r * float(rng.uniform(-0.05, 0.2)) for r in q_ric]
        beni = [2.0 * base * crescita * float(rng.uniform(0.95, 1.05)) for _ in range(4)]
        az = azioni * (1 - 0.01 * (anno - 2008))
        bordi = [(inizio_es if k == 0 else _mesi(inizio_es, 3 * k), _mesi(inizio_es, 3 * (k + 1)) - timedelta(days=1)) for k in range(4)]
        for k in range(4):
            q0, q1 = bordi[k]
            dieci_k = k == 3
            dep = q1 + timedelta(days=60 if dieci_k else 40)
            forma, fp = ("10-K", "FY") if dieci_k else ("10-Q", f"Q{k + 1}")
            n += 1
            acc = _accn(cik, dep, n)
            comune = {"accn": acc, "fy": anno, "fp": fp, "form": forma, "filed": dep.isoformat()}

            def durata_(el, a, b, v, unita="USD", prima=None):
                metti(el, {"start": a.isoformat(), "end": b.isoformat(), "val": v, **comune}, unita)
                if prima is not None:                                     # il confronto dell'anno prima, rifatto
                    pa, pb, pv = prima
                    metti(el, {"start": pa.isoformat(), "end": pb.isoformat(), "val": pv, **comune}, unita)

            def istante(el, b, v, prima=None):
                metti(el, {"end": b.isoformat(), "val": v, **comune})
                if prima is not None:
                    metti(el, {"end": prima[0].isoformat(), "val": prima[1], **comune})
            p0, p1 = _mesi(date(q0.year - 1, q0.month, 1), 0), _mesi(date(q1.year - 1, q1.month, 1), 1) - timedelta(days=1)
            if dieci_k:
                a_ric, a_ut = sum(q_ric), sum(q_utile)
                pa0 = _mesi(date(inizio_es.year - 1, inizio_es.month, 1), 0)
                pa1 = inizio_es - timedelta(days=1)
                durata_(ricavi_el(fine_es), inizio_es, fine_es, round(a_ric), prima=(pa0, pa1, round(a_ric / 1.05 * 1.02)))
                durata_(ricavi_el(fine_es), q0, q1, round(q_ric[3]))                # i tre mesi del quarto trimestre: non si usano
                durata_("CostOfRevenue", inizio_es, fine_es, round(a_ric * (1 - margine)))
                if cik % 3 == 1:                                            # l'utile lordo scritto, per un terzo delle aziende
                    durata_("GrossProfit", inizio_es, fine_es, round(a_ric * margine))
                durata_("SellingGeneralAndAdministrativeExpense", inizio_es, fine_es, round(a_ric * peso_spese))
                durata_("NetIncomeLoss", inizio_es, fine_es, round(a_ut), prima=(pa0, pa1, round(a_ut * 1.02)))
                durata_("ProfitLoss", inizio_es, fine_es, round(a_ut * 1.01))
                if continuative:
                    durata_("IncomeLossFromContinuingOperations", inizio_es, fine_es, round(a_ut * 1.01))
                durata_("EarningsPerShareDiluted", inizio_es, fine_es, round(a_ut / az, 2), "USD/shares")
                durata_("DepreciationDepletionAndAmortization", inizio_es, fine_es, round(a_ric * 0.05))
                durata_("NetCashProvidedByUsedInOperatingActivities", inizio_es, fine_es, round(a_ut + a_ric * 0.05 * rng.uniform(0.5, 1.5)))
            else:
                durata_(ricavi_el(q1), q0, q1, round(q_ric[k]), prima=(p0, p1, round(q_ric[k] / 1.05 * 1.01)))
                if k > 0:                                                   # da inizio anno: 6 e 9 mesi, non si usano
                    durata_(ricavi_el(q1), inizio_es, q1, round(sum(q_ric[:k + 1])))
                durata_("CostOfRevenue", q0, q1, round(q_ric[k] * (1 - margine)))
                durata_("SellingGeneralAndAdministrativeExpense", q0, q1, round(q_ric[k] * peso_spese))
                durata_("NetIncomeLoss", q0, q1, round(q_utile[k]), prima=(p0, p1, round(q_utile[k] * 1.01)))
                durata_("EarningsPerShareDiluted", q0, q1, round(q_utile[k] / az, 2), "USD/shares")
            b = beni[k]
            prima_b = (p1, round(b / 1.05 * 1.02)) if dieci_k else None
            istante("Assets", q1, round(b), prima_b)
            istante("AssetsCurrent", q1, round(b * 0.4 * rng.uniform(0.9, 1.1)))
            istante("LiabilitiesCurrent", q1, round(b * 0.3 * rng.uniform(0.9, 1.1)))
            istante("CashAndCashEquivalentsAtCarryingValue", q1, round(b * 0.1 * rng.uniform(0.5, 1.5)))
            if cik % 5 == 0:
                istante("ShortTermInvestments", q1, round(b * 0.03))
            istante("DebtCurrent", q1, round(b * 0.05 * rng.uniform(0.5, 1.5)))
            if cik % 7 != 0:
                istante("AccruedIncomeTaxesCurrent", q1, round(b * 0.01))
            istante("AccountsReceivableNetCurrent", q1, round(sum(q_ric) * 0.15 * rng.uniform(0.8, 1.2)))
            istante("PropertyPlantAndEquipmentNet", q1, round(b * 0.3 * rng.uniform(0.9, 1.1)))
            istante("LongTermDebtNoncurrent", q1, round(b * 0.25 * rng.uniform(0.8, 1.2)))
            istante("StockholdersEquity", q1, round(b * 0.4 * rng.uniform(0.8, 1.2)))
            metti("CommonStockSharesOutstanding", {"end": q1.isoformat(), "val": round(az), **comune}, "shares")
    return {"cik": cik, "entityName": f"FINTA {cik}", "facts": {"us-gaap": {e: {"units": u} for e, u in fatti.items()}}}


# --- i codici dei membri e lo scarico in anticipo ----------------------------------------------------------------------------------
def ciks_dei_simboli(simboli: Iterable[str] | None = None) -> list[int]:
    """I codici SEC di allora dei simboli (`dati/P039_codici.csv.gz`, dai moduli dei dirigenti, come la prova 39); tutti senza `simboli`."""
    c = pd.read_csv(QUI / "P039_codici.csv.gz", dtype={"simbolo": str}, keep_default_na=False)
    if simboli is not None:
        c = c[c["simbolo"].isin(set(simboli))]
    return sorted(set(c["cik"].astype(int)))


def main() -> None:
    h = contatto()
    ciks = ciks_dei_simboli()
    t = tabella(ciks, VOCI, intestazione=h, avanzamento=True)
    sic = [settore(elenco(c, h)) for c in ciks]
    print(f"aziende {len(ciks)}, con i fatti {t['cik'].nunique()}; righe {len(t)}; con il settore {sum(x is not None for x in sic)}; "
          f"per voce: {t.groupby('voce')['cik'].nunique().to_dict()}")


if __name__ == "__main__":
    main()
