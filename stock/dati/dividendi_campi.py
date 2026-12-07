"""I dividendi in contanti di Alpaca con i campi `special`, `foreign` e `sub_type` (schede I127 e I149 del banco di prova), e i titoli delle
notizie dell'archivio di Alpaca che parlano di dividendi (scheda I127).

L'archivio delle azioni societarie (`alpaca.azioni_societarie_di_piu`, tipo «azioni_allora») tiene per i dividendi solo la data di stacco
e l'importo. La risposta di Alpaca (`GET /v1/corporate-actions`, schema `cash_dividend`, documentazione riletta il 7 dicembre 2026) ha anche
`special` (dividendo speciale, una tantum) e `foreign` (estero), tutti e due obbligatori e veri o falsi, e `sub_type`, facoltativo
(«interest» o «return_of_capital»). Questo caricatore li tiene, con la cache **fuori dal repository**, un file per simbolo
(`archivio.cartella_dati() / SIMBOLO / dividendi_campi.csv.gz`).

Le richieste sono quelle dell'archivio: dal 1° novembre 2015, un anno alla volta, 50 simboli per richiesta, fino a 120 giorni dopo la fine
(`alpaca.OLTRE_LA_FINE`: un dividendo staccato prima della fine e pagato dopo arriva solo così). **I dividendi con lo stacco dal 1° gennaio
2025 si tolgono appena letti** (mai nella cache), e delle altre date della risposta (registrazione, pagamento, lavorazione) non si tiene
niente. Un valore che non è vero o falso (per esempio un campo che manca) resta vuoto (None): la scelta di cosa farne è di chi usa i dati.

Le notizie: i file del mese dell'archivio (`stock/dati/notizie.py`, scaricati dalla prova 28b; mai nel repository: licenza), **solo il
titolo** (non il riassunto) e solo quelle con «dividend» o «distribution» nel titolo, con l'ora (UTC) e i simboli; niente dal 1° gennaio
2025 (l'archivio finisce a dicembre 2024 e un controllo lo verifica).

    from stock.dati import dividendi_campi
    dividendi_campi.dividendi(["AAPL", "COST"])          # simbolo, stacco, importo, special, foreign, sub_type
    dividendi_campi.titoli_sui_dividendi({"COST"})       # indice: l'ora della notizia (UTC); simboli, titolo
"""
from __future__ import annotations

import re
from collections.abc import Iterable, Mapping, Sequence
from datetime import UTC, date, datetime, timedelta

import pandas as pd

from stock.dati import archivio

DAL = date(2015, 11, 1)                 # l'inizio dell'archivio delle azioni societarie (`rinnova_azioni.RICERCA`)
FINO = date(2024, 12, 31)               # dal 1° gennaio 2025 è il periodo chiuso: tolto appena letto
TIPO = "dividendi_campi"
COLONNE = ("simbolo", "stacco", "importo", "special", "foreign", "sub_type")
SUI_DIVIDENDI = re.compile(r"\b(?:dividend|distribution)s?\b", re.IGNORECASE)    # il filtro largo dei titoli (le schede filtrano ancora)
GRUPPO = 50


def _vero_o_falso(x) -> bool | None:
    return x if isinstance(x, bool) else None


def righe_della_risposta(ca: Mapping, voluti: Iterable[str]) -> list[dict]:
    """Le righe dei dividendi in contanti di una risposta di Alpaca (`corporate_actions`) per i simboli `voluti`: solo lo stacco fino al
    31 dicembre 2024 (gli altri si tolgono qui, appena letti), l'importo e i tre campi. Una riga senza la data di stacco o l'importo non si
    può usare e non si tiene."""
    voluti = set(voluti)
    out = []
    for x in ca.get("cash_dividends") or []:
        s = x.get("symbol")
        if s not in voluti:
            continue
        try:
            stacco = date.fromisoformat(str(x.get("ex_date"))[:10])
            importo = float(x.get("rate"))
        except (TypeError, ValueError):
            continue
        if stacco > FINO:
            continue
        out.append({"simbolo": s, "stacco": stacco, "importo": importo, "special": _vero_o_falso(x.get("special")),
                    "foreign": _vero_o_falso(x.get("foreign")), "sub_type": str(x.get("sub_type") or "")})
    return out


def tabella(righe: Iterable[Mapping]) -> pd.DataFrame:
    """Le righe in una tabella (una riga uguale due volte conta una volta), in ordine di simbolo e di stacco; controllata: nessuno stacco
    dopo il 31 dicembre 2024."""
    d = pd.DataFrame(list(righe), columns=list(COLONNE))
    d = d.astype({"special": object, "foreign": object})
    d = d.drop_duplicates().sort_values(["simbolo", "stacco"], kind="stable").reset_index(drop=True)
    if len(d) and max(d["stacco"]) > FINO:
        raise SystemExit("dividendi con i campi: uno stacco del periodo chiuso è rimasto (non si usa)")
    return d


def _richieste(gruppo: Sequence[str], dal: date, a_richiesta: date) -> list[dict]:
    """Tutte le pagine delle richieste di un gruppo di simboli, un anno alla volta."""
    from stock.dati import alpaca
    righe: list[dict] = []
    da = dal
    while da <= a_richiesta:
        fino = min(a_richiesta, da + timedelta(days=360))
        parametri = {"symbols": ",".join(gruppo), "types": "cash_dividend", "start": da.isoformat(), "end": fino.isoformat(),
                     "limit": 1000}
        while True:
            j = alpaca._get(f"{alpaca.DATI_URL}/v1/corporate-actions", parametri)
            righe += righe_della_risposta(j.get("corporate_actions") or {}, gruppo)
            token = j.get("next_page_token")
            if not token:
                break
            parametri["page_token"] = token
        da = fino + timedelta(days=1)
    return righe


def scarica(simboli: Sequence[str], dal: date = DAL, al: date = FINO, a_gruppi_di: int = GRUPPO) -> dict[str, pd.DataFrame]:
    """Le richieste ad Alpaca (servono le chiavi: solo nel lavoro di GitHub), `a_gruppi_di` simboli alla volta, un anno alla volta, fino a
    120 giorni dopo `al`; per ogni simbolo la sua tabella (vuota se Alpaca non ha dividendi). Se Alpaca rifiuta un gruppo (non per un
    errore passeggero), i simboli si chiedono uno alla volta; un simbolo rifiutato da solo non ha la tabella (e nemmeno la cache: chi usa i
    dati lo conta). Un errore passeggero dopo tutti i tentativi ferma tutto: si rilancia il lavoro."""
    from stock.dati import alpaca
    from stock.prove.p027 import aspetta_fuori_dagli_ordini, passeggero
    a_richiesta = min(al + alpaca.OLTRE_LA_FINE, datetime.now(UTC).date())
    out: dict[str, pd.DataFrame] = {}
    for i in range(0, len(simboli), a_gruppi_di):
        gruppo = list(simboli[i:i + a_gruppi_di])
        aspetta_fuori_dagli_ordini()
        try:
            per_gruppo: dict[str, list[dict]] = {s: [] for s in gruppo}
            for r in _richieste(gruppo, dal, a_richiesta):
                per_gruppo[r["simbolo"]].append(r)
        except alpaca.ErroreAlpaca as e:
            if passeggero(e):
                raise SystemExit(f"dividendi con i campi: errore passeggero di Alpaca ({str(e)[:80]}): rilanciare il lavoro") from e
            per_gruppo = {}
            for s in gruppo:
                try:
                    per_gruppo[s] = _richieste([s], dal, a_richiesta)
                except alpaca.ErroreAlpaca as e1:
                    if passeggero(e1):
                        raise SystemExit(f"dividendi con i campi: errore passeggero di Alpaca ({str(e1)[:80]}): rilanciare il lavoro"
                                         ) from e1
                    print(f"dividendi con i campi: {s} rifiutato da Alpaca ({str(e1)[:60]})", flush=True)
        out.update({s: tabella(r) for s, r in per_gruppo.items()})
    return out


def _scrivi(d: pd.DataFrame, simbolo: str, cartella=None) -> None:
    p = archivio.percorso(simbolo, TIPO, cartella)
    p.parent.mkdir(parents=True, exist_ok=True)
    x = d.drop(columns=["simbolo"]).copy()
    x["stacco"] = [g.isoformat() for g in x["stacco"]]
    for c in ("special", "foreign"):
        x[c] = ["" if v is None else str(bool(v)) for v in x[c]]
    x.to_csv(p, index=False, compression="gzip")


def _leggi(simbolo: str, cartella=None) -> pd.DataFrame:
    x = pd.read_csv(archivio.percorso(simbolo, TIPO, cartella), dtype=str, keep_default_na=False)
    righe = [{"simbolo": simbolo, "stacco": date.fromisoformat(r["stacco"]), "importo": float(r["importo"]),
              "special": {"True": True, "False": False}.get(r["special"]), "foreign": {"True": True, "False": False}.get(r["foreign"]),
              "sub_type": r["sub_type"]} for r in x.to_dict("records")]
    return tabella(r for r in righe if r["stacco"] <= FINO)


def dividendi(simboli: Iterable[str], cartella=None) -> pd.DataFrame:
    """I dividendi in contanti dei `simboli` con i tre campi, dalla cache fuori dal repository; quelli che mancano si chiedono ad Alpaca e
    si tengono nella cache. Colonne: simbolo, stacco (data), importo (dollari per azione di allora), special e foreign (vero, falso o
    None), sub_type (testo, vuoto se non c'è). I simboli che Alpaca ha rifiutato sono in `attrs["senza"]`."""
    simboli = sorted(set(simboli))
    mancano = [s for s in simboli if not archivio.percorso(s, TIPO, cartella).exists()]
    for i in range(0, len(mancano), 500):
        for s, d in scarica(mancano[i:i + 500]).items():
            _scrivi(d, s, cartella)
        print(f"dividendi con i campi: {min(i + 500, len(mancano))} su {len(mancano)}", flush=True)
    con = [s for s in simboli if archivio.percorso(s, TIPO, cartella).exists()]
    out = tabella(r for s in con for r in _leggi(s, cartella).to_dict("records"))
    out.attrs["senza"] = tuple(s for s in simboli if s not in set(con))
    return out


def titoli_sui_dividendi(simboli: Iterable[str] | None = None, mesi: Sequence[tuple[int, int]] | None = None) -> pd.DataFrame:
    """Le notizie dell'archivio di Alpaca (2016-2024, o i `mesi` dati) con «dividend» o «distribution» nel **titolo** e, se dati, almeno
    uno dei `simboli`: indice l'ora della notizia (UTC), colonne simboli (una tupla) e titolo. Senza tutti i mesi dell'archivio ci si ferma
    (prima `python -m stock.prove.p028b`). Niente dal 1° gennaio 2025 (controllato)."""
    from stock.dati import notizie
    elenco = list(mesi) if mesi is not None else notizie.mesi(2016, 2024)
    mancano = notizie.mancanti(0, 0, elenco)
    if mancano:
        raise SystemExit(f"mancano {len(mancano)} mesi dell'archivio delle notizie (dal {mancano[0][0]}-{mancano[0][1]:02d}): prima "
                         "`python -m stock.prove.p028b`")
    voluti = None if simboli is None else set(simboli)
    pezzi = []
    for a, m in elenco:
        df = pd.read_csv(notizie._file(a, m), usecols=["creata", "simboli", "titolo"], dtype=str, keep_default_na=False)
        df = df[df["titolo"].str.contains(SUI_DIVIDENDI)]
        sim = [tuple(x.split()) for x in df["simboli"]]
        dentro = [voluti is None or bool(voluti.intersection(x)) for x in sim]
        pezzi.append(pd.DataFrame({"simboli": [x for x, k in zip(sim, dentro) if k], "titolo": df["titolo"][dentro].tolist()},
                                  index=pd.DatetimeIndex(pd.to_datetime(df["creata"][dentro], utc=True, format="ISO8601"), name="creata")))
    out = pd.concat(pezzi) if pezzi else pd.DataFrame(columns=["simboli", "titolo"], index=pd.DatetimeIndex([], tz="UTC", name="creata"))
    out = out[out.index < pd.Timestamp(FINO + timedelta(days=1), tz="America/New_York")]
    return out.sort_index(kind="stable")
