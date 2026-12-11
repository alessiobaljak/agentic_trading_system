"""La prova 61 nel periodo chiuso, solo la serie `P061_M_dieci` (la media di 200 sedute sulle 10 azioni più scambiate del mese).

Regole: `P061_indicatori_dei_trader.md` (il codice è lo STESSO di `p061.py`, importato senza cambiarlo: `conto`, `stati_di`, `media_200`,
`costi_per`, i costi, `elenchi_del_mese`, `letture`). L'apertura è scritta in `stock/vault/aperture.json` (chiave «P061»): il programma
chiama `vault.deve_essere_aperto("P061")` prima di leggere o scaricare qualsiasi dato. Regola del proprietario dell'11 dicembre 2026
(`METODO.md`, sezione 1, punto 2) scritta prima: **lo Sharpe annuo oltre i contanti, con i costi, più alto di quello dello SPY oltre i
contanti sugli stessi giorni → «passa i dati chiusi»**. Da leggere accanto (non cambiano l'esito): costi doppi, trimestri in guadagno,
perdita massima, le stesse 10 azioni tenute sempre, lo z di Jobson e Korkie con Memmel, le tre letture di `confronti.righe`.

    python -m stock.prove.p061_chiuso            # DTB3 di FRED, SPY di Yahoo, prezzi di Alpaca: gira su GitHub (azioni-ricerca)
    python -m stock.prove.p061_chiuso --finta    # prova locale con dati finti, senza rete (non scrive niente)

Scrive `stock/prove/P061_chiuso.md`, la serie `stock/prove/serie/P061_M_dieci_chiuso.csv` e l'elenco del mese 2025-01 … 2026-09
`stock/universo/dieci_di_allora_chiuso.csv` (solo simboli e posizioni: mai prezzi né volumi). I prezzi stanno fuori dal repository, in
archivi a parte (`TIPI`, `TIPI_ELENCO`).
"""
from __future__ import annotations

import re
import sys
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

from stock import vault
from stock.dati import alpaca, archivio
from stock.prove import p001, p061
from stock.prove.p001 import salva_serie
from stock.prove.p002_chiuso import FINE as FINE_DATI
from stock.prove.p002_chiuso import TRIMESTRI, ULTIMO
from stock.prove.p003 import prepara_titolo, scarti_misurati
from stock.prove.p011 import costi_per
from stock.prove.p027 import scarica
from stock.prove.p035 import dd, sr, tot
from stock.prove.p054 import dtb3
from stock.prove.p059 import per_anno, sui_giorni
from stock.prove.p061 import (
    Fonti,
    conto,
    elenchi_del_mese,
    giorni_ny,
    media_200,
    stati_di,
)
from stock.prove.riesame_contanti import oltre_i_contanti
from stock.simulatore import confronti
from stock.universo import costruisci
from stock.universo.costruisci import RINOMINATI

PROVA = "P061"
PRIMO_MESE, ULTIMO_MESE = "2025-01", "2026-09"
MESI = list(pd.period_range(PRIMO_MESE, ULTIMO_MESE, freq="M"))                  # 21 mesi
CHIUSO_DAL = date(2025, 1, 1)
ELENCO_DATI_DAL = datetime(2024, 9, 1, 4, tzinfo=UTC)                          # 63 giorni di borsa prima di gennaio 2025: da settembre 2024
ELENCO_DATI_AL = datetime(2026, 9, 1, 4, tzinfo=UTC)                           # l'ultimo mese guarda fino al 31 agosto 2026
COMPOSIZIONE_DAL = date(2024, 9, 1)
COMPOSIZIONE_AL = date(2026, 8, 31)
COMPOSIZIONE_ALMENO = date(2026, 6, 1)                                         # vedi AMBIGUITA: la composizione deve arrivare almeno qui
COMPOSIZIONE_DEV = Path.home() / "stock_dati" / "sp500_storico.csv"            # quella di `costruisci` (se c'è anche sul lavoro)
COMPOSIZIONE_CHIUSO = Path.home() / "stock_dati" / "sp500_storico_p061_chiuso.csv"
COMPOSIZIONE_ELENCO = "https://api.github.com/repos/fja05680/sp500/contents/"
COMPOSIZIONE_NOME = re.compile(r"Historical Components.*?\((\d{1,2})[-_.](\d{1,2})[-_.](\d{4})\).*\.csv$", re.IGNORECASE)
TIPI = {"raw": "1Day_p061_chiuso", "az": "azioni_p061_chiuso"}                 # un archivio a parte: 2010 → 30 settembre 2026
TIPI_ELENCO = {"raw": "1Day_p061_elenco_chiuso", "az": "azioni_p061_elenco_chiuso"}   # solo per i dollari scambiati dell'elenco del mese
UNIVERSO_CHIUSO = costruisci.QUI / "dieci_di_allora_chiuso.csv"
RISULTATI = p001.QUI / "P061_chiuso.md"
SERIE = "P061_M_dieci_chiuso"
NOME = "P061_M_dieci"
SPY_DAL = "2024-11-01"

AMBIGUITA = [
    ("* **L'elenco del mese 2025-01 … 2026-09** è fatto con lo stesso procedimento di `universo/costruisci.py` "
     "(`costruisci.dieci_di_allora`: i dollari scambiati = chiusura × volume non rettificati, media dei 63 giorni di borsa prima del mese, "
     "membri dell'S&P 500 l'ultimo giorno prima, una sola classe per azienda, prezzi di Alpaca con le stesse chiamate), in un archivio a "
     "parte. La composizione dell'indice per il 2025-2026 viene dal file `sp500_storico.csv` se c'è sul lavoro, altrimenti dal file "
     "più recente di https://github.com/fja05680/sp500 (la fonte scritta nel procedimento); se l'ultima data del file è prima del "
     "1° giugno 2026 il programma si ferma (la soglia l'ha scelta il programma: **da confermare nelle regole**)."),
    ("* **Il periodo**: i primi ordini all'apertura del primo giorno di borsa di gennaio 2025, il conto in contanti alla chiusura del "
     "giorno prima; fine al 30 settembre 2026 compreso, nessuna vendita forzata l'ultimo giorno. La media di 200 sedute si calcola su tutta "
     "la storia dal 2010 (una sola scarica fino al 30 settembre 2026: le chiusure rettificate tengono conto dei dividendi fino a quel giorno)."),
    ("* **Lo stesso codice di p061**: `conto`, `stati_di`, `media_200`, `costi_per`, i costi, `elenchi_del_mese`, `letture` sono quelli della "
     "prova; i titoli entrati fra i 10 nel 2025-2026 senza lo scarto misurato in `ESITO_CONTROLLI_UNIVERSO.md` pagano i costi dei "
     "non misurati di `p011.costi_per` (si contano sotto)."),
    ("* **L'esame**: Sharpe annuo (`p035.sr`, 252 giorni) oltre i contanti (`riesame_contanti.oltre_i_contanti`) con i costi, della "
     "strategia contro quello dello SPY (chiusura rettificata di Yahoo) sugli stessi giorni (l'intersezione dei giorni); «più alto» è "
     "strettamente maggiore. Nessuna soglia di probabilità, nessun t: solo il punto 2 dell'11 dicembre."),
    ("* **Da leggere**: i trimestri sono i sette di calendario del periodo chiuso (`p002_chiuso.TRIMESTRI`, come le prove 2, 14 e 15), "
     "oltre i contanti; le stesse 10 tenute sempre, i costi doppi e le tre letture come in `p061` (oltre i contanti)."),
    ("* **La serie salvata** `P061_M_dieci_chiuso` è come quelle di `p061`: rendimenti con i costi e con i contanti al tasso, sui giorni "
     "del periodo chiuso."),
]


def apri() -> None:
    """Prima di leggere o scaricare qualsiasi dato dopo il 2024: l'apertura deve essere scritta (`stock/VAULT.md`)."""
    vault.deve_essere_aperto(PROVA)


# --- l'elenco del mese (senza rete: la parte che si prova con i dati finti) ----------------------------------------------------------
def costruisci_elenco_da(dollari: dict[str, pd.Series], comp, giorni_borsa: list[date], mesi=MESI) -> pd.DataFrame:
    """Lo stesso procedimento di `costruisci.main`, sui mesi del periodo chiuso. Solo mese, posizione, simbolo."""
    return costruisci.dieci_di_allora(dollari, comp, giorni_borsa, mesi)


def elenco_valido(u: pd.DataFrame) -> bool:
    """Tutti i 21 mesi, ognuno con 10 posti da 1 a 10."""
    if list(u.columns) != ["mese", "posizione", "simbolo"] or sorted(u["mese"].unique()) != [str(m) for m in MESI]:
        return False
    return all(sorted(x["posizione"]) == list(range(1, 11)) and x["simbolo"].is_unique for _, x in u.groupby("mese"))


def composizione_scaricata() -> Path:
    """Il file più recente di fja05680/sp500 (nome con la data, «Historical Components & Changes(MM-DD-YYYY).csv»), salvato fuori dal
    repository. Solo simboli: informazione pubblica."""
    import requests
    r = requests.get(COMPOSIZIONE_ELENCO, timeout=60, headers={"User-Agent": "ricerca"})
    r.raise_for_status()
    trovati = []
    for x in r.json():
        m = COMPOSIZIONE_NOME.search(x.get("name", ""))
        if m:
            trovati.append((date(int(m.group(3)), int(m.group(1)), int(m.group(2))), x["download_url"]))
    if not trovati:
        nomi = [x.get("name", "") for x in r.json()] if isinstance(r.json(), list) else [str(r.json())[:300]]
        raise ValueError("nessun file «Historical Components ... (MM-DD-YYYY).csv» nel repository fja05680/sp500; "
                         f"nomi trovati: {', '.join(nomi[:40])}")
    r2 = requests.get(max(trovati)[1], timeout=120, headers={"User-Agent": "ricerca"})
    r2.raise_for_status()
    COMPOSIZIONE_CHIUSO.parent.mkdir(parents=True, exist_ok=True)
    COMPOSIZIONE_CHIUSO.write_text(r2.text)
    return COMPOSIZIONE_CHIUSO


def composizione():
    """La composizione dell'S&P 500 con le date dei cambi; deve arrivare almeno a `COMPOSIZIONE_ALMENO` (altrimenti ci si ferma)."""
    apri()
    for p in (COMPOSIZIONE_DEV, COMPOSIZIONE_CHIUSO):
        if p.exists():
            comp = costruisci.carica_composizione(p)
            if comp and comp[-1][0] >= COMPOSIZIONE_ALMENO:
                return comp
    try:
        comp = costruisci.carica_composizione(composizione_scaricata())
    except Exception as e:                                  # qualsiasi errore della rete o del file: ci si ferma
        raise p061.fermata("la composizione dell'S&P 500 del 2025-2026 (fja05680/sp500)", e) from e
    if not comp or comp[-1][0] < COMPOSIZIONE_ALMENO:
        raise SystemExit(f"prova 61 (periodo chiuso) fermata: la composizione dell'S&P 500 arriva al {comp[-1][0] if comp else '—'}, "
                         f"prima del {COMPOSIZIONE_ALMENO}: l'elenco del mese non si fa con una composizione vecchia.")
    return comp


def elenco_chiuso() -> pd.DataFrame:
    """L'elenco del mese 2025-01 … 2026-09: se il file `dieci_di_allora_chiuso.csv` c'è ed è intero lo si usa (stesso elenco a ogni
    lancio), altrimenti lo si costruisce con i prezzi di Alpaca e lo si scrive (solo simboli e posizioni)."""
    apri()
    if UNIVERSO_CHIUSO.exists():
        u = pd.read_csv(UNIVERSO_CHIUSO)
        if elenco_valido(u):
            return u
    comp = composizione()
    tutti = set(costruisci.membri_al(comp, COMPOSIZIONE_DAL)) | set().union(
        *[m for d, m in comp if COMPOSIZIONE_DAL <= d <= COMPOSIZIONE_AL])
    simboli = sorted(tutti)
    try:
        rimandati = scarica(simboli, TIPI_ELENCO["raw"], TIPI_ELENCO["az"], None, dal=ELENCO_DATI_DAL, al=ELENCO_DATI_AL)
        cal = list(alpaca.calendario("2024-09-01", "2026-08-31").index)
    except Exception as e:                                  # qualsiasi errore della rete: ci si ferma
        raise p061.fermata("Alpaca (i dollari scambiati dell'elenco del mese 2025-2026)", e) from e
    if rimandati:
        raise SystemExit(f"prova 61 (periodo chiuso) fermata: errori passeggeri di Alpaca per {', '.join(rimandati[:10])}"
                         f"{' …' if len(rimandati) > 10 else ''}; i file già scaricati restano: rilanciare il lavoro.")
    dollari = {}
    for t in simboli:
        df = archivio.carica(t, TIPI_ELENCO["raw"])
        if df is not None and not df.empty:
            dollari[t] = costruisci.dollari_giornalieri(df)
    u = costruisci_elenco_da(dollari, comp, cal)
    if not elenco_valido(u):
        raise SystemExit("prova 61 (periodo chiuso) fermata: l'elenco del mese non ha 21 mesi da 10 azioni "
                         f"(mesi {u['mese'].nunique()}, righe {len(u)}): i dati non bastano.")
    u.to_csv(UNIVERSO_CHIUSO, index=False)
    return u


def universo_chiuso() -> pd.DataFrame:
    """Come `p061.universo`: il simbolo di oggi per chi l'ha cambiato (`RINOMINATI`)."""
    u = elenco_chiuso()
    u["simbolo"] = u["simbolo"].replace(RINOMINATI)
    return u


# --- le fonti dei dati -------------------------------------------------------------------------------------------------------------------
def tassi_chiuso(finta: bool = False) -> tuple[pd.Series, str]:
    """Il DTB3 di FRED fino al periodo chiuso; senza FRED, o se non copre fino al 30 settembre 2026, ci si ferma."""
    apri()
    if finta:
        return (pd.Series(2.0, index=[d.date() for d in pd.bdate_range("1990-01-02", "2026-12-31")]),
                "DTB3 finto al 2% fisso (FRED non interrogato)")
    try:
        t = dtb3()
        if t.empty or t.index.min() > date(2024, 12, 1) or t.index.max() < ULTIMO - timedelta(days=10):
            raise ValueError(f"il DTB3 non copre fino al {ULTIMO} (dal {t.index.min() if not t.empty else '—'} al "
                             f"{t.index.max() if not t.empty else '—'})")
    except Exception as e:                                  # qualsiasi errore della rete o del file: ci si ferma
        raise p061.fermata("il tasso dei buoni del Tesoro (DTB3 di FRED)", e) from e
    return t, f"DTB3 di FRED dal {t.index.min()} al {t.index.max()}"


def spy_chiuso() -> pd.DataFrame:
    """Le barre al giorno dello SPY di Yahoo da novembre 2024 al 30 settembre 2026; senza Yahoo ci si ferma."""
    apri()
    try:
        x = p061.spy_barre(SPY_DAL, ULTIMO.isoformat())
        g = giorni_ny(x)
        x = x[g <= ULTIMO]
        g = g[g <= ULTIMO]
        if x.empty or g.min() > date(2024, 12, 31) or g.max() < ULTIMO - timedelta(days=10) or x["rettificata"].isna().any():
            raise ValueError("lo SPY di Yahoo non copre fino al 30 settembre 2026")
    except Exception as e:                                  # qualsiasi errore della rete o del file: ci si ferma
        raise p061.fermata("lo SPY di Yahoo (periodo chiuso)", e) from e
    return x


def prezzi_chiusi(simboli: list[str]) -> tuple[dict, dict, list[str]]:
    """Come `p061.prezzi_veri`: le barre al giorno di Alpaca dal 2010 al 30 settembre 2026, in un archivio a parte fuori dal repository."""
    apri()
    try:
        rimandati = scarica(simboli, TIPI["raw"], TIPI["az"], None, dal=p061.ALPACA_DAL, al=FINE_DATI)
    except Exception as e:                                  # qualsiasi errore della rete: ci si ferma
        raise p061.fermata("Alpaca (le barre al giorno delle azioni del periodo chiuso)", e) from e
    if rimandati:
        raise SystemExit(f"prova 61 (periodo chiuso) fermata: errori passeggeri di Alpaca per {', '.join(rimandati)}; i file già "
                         "scaricati restano: rilanciare il lavoro.")
    barre, rett, senza = {}, {}, []
    for s in simboli:
        try:
            barre[s], rett[s], _ = prepara_titolo(s, ULTIMO, TIPI["raw"], TIPI["az"])
            if barre[s].empty:
                raise ValueError("nessuna barra")
        except Exception as e:  # noqa: BLE001 — titolo senza prezzi: si conta
            barre.pop(s, None)
            rett.pop(s, None)
            senza.append(f"{s} ({type(e).__name__})")
    return barre, rett, senza


def fonti_vere_chiuso() -> Fonti:
    return Fonti(spy_chiuso, universo_chiuso, prezzi_chiusi)


def fonti_finte_chiuso(seme: int = 61) -> Fonti:
    """Solo per la prova locale e i test, senza rete: lo SPY da novembre 2024 a settembre 2026; le azioni dell'elenco vero del
    dicembre 2024 (`dieci_di_allora.csv`: solo simboli) con prezzi a caso dal 4 gennaio 2016 al 30 settembre 2026; l'elenco del mese
    2025-2026 finto: gli stessi 10, con due cambi (da luglio 2025 due titoli diversi) e un simbolo senza prezzi da marzo a maggio 2026."""
    rng = np.random.default_rng(seme)
    cal = [d.date() for d in pd.bdate_range("2015-12-01", ULTIMO.isoformat()) if (d.month, d.day) not in p061.FESTE_FINTE]
    n_spy = [d for d in cal if d >= date(2024, 11, 1)]
    close = 500.0 * np.exp(np.cumsum(rng.normal(0.0003, 0.01, len(n_spy))))
    spy_df = pd.DataFrame({"open": close, "high": close * 1.002, "low": close * 0.998, "close": close, "volume": 1e6,
                           "rettificata": close, "dividendo": 0.0, "frazionamento": 1.0},
                          index=pd.DatetimeIndex([pd.Timestamp(d) for d in n_spy]).tz_localize(p061.NY))
    dev = pd.read_csv(p061.UNIVERSO)
    ultimi = list(dev[dev["mese"] == dev["mese"].max()].sort_values("posizione")["simbolo"])
    altri = [s for s in dev["simbolo"].unique() if s not in ultimi][:2]
    righe = []
    for m in MESI:
        el = list(ultimi)
        if m >= pd.Period("2025-07", "M"):
            el[-2:] = altri
        if pd.Period("2026-03", "M") <= m <= pd.Period("2026-05", "M"):
            el[-1] = "SENZAPREZZI"
        righe += [{"mese": str(m), "posizione": i + 1, "simbolo": s} for i, s in enumerate(el)]
    u = pd.DataFrame(righe)

    def universo() -> pd.DataFrame:
        u2 = u.copy()
        u2["simbolo"] = u2["simbolo"].replace(RINOMINATI)
        return u2

    def azioni(simboli: list[str]) -> tuple[dict, dict, list[str]]:
        barre, rett, senza = {}, {}, []
        cal_az = [d for d in cal if d >= date(2016, 1, 4)]
        for k, s in enumerate(sorted(simboli)):
            if s == "SENZAPREZZI":
                senza.append(f"{s} (FileNotFoundError)")
                continue
            m = len(cal_az)
            x = np.random.default_rng(seme + k).normal(0.0006, 0.02, m)
            ch = (20 + 80 * rng.random()) * np.exp(np.cumsum(x))
            ap = np.r_[ch[0], ch[:-1]] * (1 + rng.normal(0, 0.003, m))
            t = pd.DatetimeIndex([pd.Timestamp(d) + pd.Timedelta(hours=5) for d in cal_az]).tz_localize("UTC")
            barre[s] = pd.DataFrame({"open": ap, "high": np.maximum(ap, ch) * 1.003, "low": np.minimum(ap, ch) * 0.997, "close": ch,
                                     "dividendo": 0.0, "frazionamento": 1.0}, index=t)
            rett[s] = pd.Series(ch, index=pd.Index(cal_az))
        return barre, rett, senza
    return Fonti(lambda: spy_df, universo, azioni)


# --- il calcolo -----------------------------------------------------------------------------------------------------------------------
def calcola_chiuso(f: Fonti, tassi: pd.Series) -> dict:
    """La media di 200 sedute sulle 10 azioni del mese, dal primo giorno di borsa di gennaio 2025 al 30 settembre 2026, con le tre
    varianti di costo; le stesse 10 tenute sempre; lo SPY sugli stessi giorni. Stesse funzioni di `p061.calcola_con`."""
    sb = f.spy()                                         # prima Yahoo, poi Alpaca
    gs = giorni_ny(sb)
    sb, gs = sb[gs <= ULTIMO], gs[gs <= ULTIMO]
    rett_spy = pd.Series(sb["rettificata"].to_numpy(float), index=pd.Index(gs))
    u = f.universo()
    simboli = sorted(u["simbolo"].unique())
    barre, rett, senza = f.azioni(simboli)
    elenchi = elenchi_del_mese(u)

    def elenco_dieci(d: date) -> list[str]:
        return elenchi.get(f"{d:%Y-%m}", [])
    giorni_az = sorted(d for d in set().union(*[set(giorni_ny(b)) for b in barre.values()]) if d <= ULTIMO)
    primo = min(d for d in giorni_az if d >= CHIUSO_DAL)
    avvio = max(d for d in giorni_az if d < primo)       # l'ultimo giorno di borsa di dicembre 2024: la prima decisione
    barre_dieci = {s: b[giorni_ny(b) >= avvio] for s, b in barre.items()}
    barre_dieci = {s: b for s, b in barre_dieci.items() if len(b)}
    scarti = scarti_misurati(p061.ESITO_SCARTI)
    non_misurati = sorted(s for s in barre_dieci if s not in scarti)
    costi_dieci = costi_per(sorted(barre_dieci), scarti, 1)
    st = stati_di(rett, media_200)
    p = conto(barre_dieci, st, elenco_dieci, p061.POSTI, costi_dieci, tassi, primo, ULTIMO)
    sp = sui_giorni(rett_spy, p["cal"])[0]
    p["spy"] = sp[(sp.index >= primo) & (sp.index <= ULTIMO)]
    sempre = {s: {d: True for d in x.index} for s, x in rett.items()}
    tenere = conto(barre_dieci, sempre, elenco_dieci, p061.POSTI, costi_dieci, tassi, primo, ULTIMO, varianti=p061.VARIANTI[:1])
    storia = {s: (x.index.min(), x.index.max(), len(x)) for s, x in rett.items()}
    return {"p": p, "tenere": tenere, "simboli": simboli, "senza": senza, "storia": storia, "non_misurati": non_misurati,
            "senza_storia": p061.senza_storia(elenchi, rett), "elenchi": elenchi, "primo": primo, "avvio": avvio,
            "spy_dal": gs.min(), "spy_al": gs.max(), "giorni_spy": len(gs)}


def esame(c: dict, tassi: pd.Series) -> dict:
    """L'esame scritto prima (11 dicembre 2026, punto 2): Sharpe annuo oltre i contanti, con i costi, più alto di quello dello SPY
    oltre i contanti sugli stessi giorni. Accanto, da leggere: costi doppi, trimestri, perdita massima, le stesse 10 tenute sempre."""
    p, t = c["p"], c["tenere"]
    g = p["g"]
    go = {k: oltre_i_contanti(v, tassi) for k, v in g.items()}
    spy_o = oltre_i_contanti(p["spy"], tassi)
    comuni = go["costi"].index.intersection(spy_o.index)
    a, b = go["costi"].loc[comuni], spy_o.loc[comuni]
    q = [tot(go["costi"][(go["costi"].index >= x) & (go["costi"].index < y)]) for x, y in TRIMESTRI
         if ((go["costi"].index >= x) & (go["costi"].index < y)).any()]
    t_o = oltre_i_contanti(t["g"]["costi"], tassi)
    return {"go": go, "spy_o": spy_o, "comuni": comuni, "sr": sr(a), "sr_spy": sr(b), "passa": bool(sr(a) > sr(b)),
            "sr_doppi": sr(go["costi doppi"]), "q": q, "ds": confronti.differenza_sharpe(a, b),
            "tenere_o": t_o, "ds_tenere": confronti.differenza_sharpe(go["costi"], t_o), "lett": p061.letture(p)}


# --- il testo -------------------------------------------------------------------------------------------------------------------------
def testo(c: dict, e: dict, fonte_tassi: str) -> list[str]:
    p, g, le, ds, dt = c["p"], c["p"]["g"], e["lett"], e["ds"], e["ds_tenere"]
    gc, sp, o = g["costi"], p["spy"], e["go"]["costi"]
    st = c["storia"]
    inizi = pd.Series({s: x[0] for s, x in st.items()})
    anni, anni_spy = per_anno(gc), per_anno(sp)
    q = e["q"]
    tg = c["tenere"]["g"]["costi"]
    nmesi = len(c["elenchi"])
    return [
        "# Prova 61 — il periodo chiuso (la media di 200 sedute sulle 10 azioni più scambiate del mese)", "",
        (f"Calcolato UNA volta da `python -m stock.prove.p061_chiuso` il {datetime.now(UTC):%Y-%m-%d %H:%M} UTC, con lo stesso codice di "
         "`p061.py` e le regole di `P061_indicatori_dei_trader.md`. Apertura: `stock/vault/aperture.json`, chiave «P061» (regola del "
         "proprietario dell'11 dicembre 2026, `METODO.md` sezione 1, punto 2). **Esame scritto prima**: Sharpe annuo oltre i contanti, "
         "con i costi, più alto di quello dello SPY oltre i contanti sugli stessi giorni. Lo SPY di Yahoo, le azioni di Alpaca, "
         f"{fonte_tassi}. Nessun prezzo nel repository."), "",
        "**Le ambiguità chiuse così** (scelte nel programma prima dell'esecuzione):", "", *p061_ambiguita(), "",
        "## Esito", "",
        (f"**{('passa i dati chiusi' if e['passa'] else 'bocciata nei dati chiusi')}**: Sharpe annuo oltre i contanti, con i costi, "
         f"**{e['sr']:.2f}** contro **{e['sr_spy']:.2f}** dello SPY, sugli stessi {len(e['comuni'])} giorni."), "",
        "## I numeri", "", "| | La strategia | Tenere lo SPY |", "|---|---|---|",
        f"| Giorni | {len(gc)} ({gc.index.min()} → {gc.index.max()}) | {len(sp)} |",
        (f"| Guadagno totale senza costi / con i costi / costi doppi | {tot(g['senza costi']):+.1%} / {tot(gc):+.1%} / "
         f"{tot(g['costi doppi']):+.1%} | {tot(sp):+.1%} |"),
        f"| **Sharpe annuo oltre i contanti, con i costi** | **{e['sr']:.2f}** (senza costi {sr(e['go']['senza costi']):.2f}) | {e['sr_spy']:.2f} |",
        f"| Sharpe oltre i contanti con i costi doppi (da leggere, > 0) | {e['sr_doppi']:.2f} | — |",
        (f"| Trimestri in guadagno oltre i contanti (da leggere) | {sum(x > 0 for x in q)} su {len(q)} "
         f"({', '.join(f'{x:+.1%}' for x in q)}) | — |"),
        f"| Perdita massima dal picco (da leggere) | {dd(gc):.1%} | {dd(sp):.1%} |",
        f"| Volatilità annua | {gc.std(ddof=1) * np.sqrt(252):.1%} | {sp.std(ddof=1) * np.sqrt(252):.1%} |",
        f"| La parte dei posti dentro; l'esposizione media | {le['dentro']:.1%}; {le['esposizione']:.1%} | 100% |",
        f"| Entrate l'anno (acquisti eseguiti) | {le['entrate'] / le['anni']:.1f} ({le['entrate']} in {le['anni']:.1f} anni) | — |",
        (f"| I costi pagati (commissioni; scarto e slittamento; in rendimento l'anno) | {le['commissioni']:,.0f} $; "
         f"{le['scarto']:,.0f} $; {le['costo_anno']:.2%} | — |"),
        (f"| Anno per anno | {' '.join(f'{y}: {x:+.1%}' for y, x in anni.items())} | "
         f"{' '.join(f'{y}: {x:+.1%}' for y, x in anni_spy.items())} |"),
        (f"| Entrate ridotte per i contanti; voluti e non comprati (giorni); ordini rifiutati; senza barra; uscite rimandate; "
         f"liquidati | {le['ridotti']}; {le['non_comprati']}; {le['rifiutati']}; {le['senza_barra']}; {le['rimandate']}; "
         f"{le['liquidati']} | — |"), "",
        (f"* **Lo Sharpe contro quello dello SPY come differenza** (Jobson e Korkie con Memmel, {ds['giorni']} giorni): {ds['sr_a']:.2f} "
         f"contro {ds['sr_b']:.2f}, differenza {ds['differenza_anno']:+.2f}, correlazione {ds['rho']:.2f}, **z {ds['z']:.2f}** (p a una "
         f"coda {ds['p']:.3f})."),
        *confronti.righe(o, e["spy_o"]),
        (f"* **Contro le stesse 10 tenute sempre** (oltre i contanti, {dt['giorni']} giorni): Sharpe {dt['sr_a']:.2f} contro "
         f"{dt['sr_b']:.2f}, differenza {dt['differenza_anno']:+.2f}, correlazione {dt['rho']:.2f}, z {dt['z']:.2f} (p a una coda "
         f"{dt['p']:.3f}). Le stesse 10 tenute sempre: guadagno {tot(tg):+.1%}, perdita massima {dd(tg):.1%}."), "",
        "## I dati", "",
        (f"* **Lo SPY**: {c['giorni_spy']} giorni di Yahoo dal {c['spy_dal']} al {c['spy_al']}."),
        (f"* **Le azioni**: {len(c['simboli'])} titoli in {nmesi} mesi (dal {min(c['elenchi'])} al {max(c['elenchi'])}); senza prezzi "
         f"{len(c['senza'])}" + (f" ({', '.join(c['senza'])})" if c["senza"] else "")
         + f"; storia di Alpaca dal {inizi.min()}. Il conto parte in contanti alla chiusura del {c['avvio']}, i primi ordini il "
         f"{c['primo']}."),
        (f"* **Costi**: titoli senza lo scarto misurato (pagano i costi dei non misurati): {len(c['non_misurati'])}"
         + (f" ({', '.join(c['non_misurati'])})" if c["non_misurati"] else "") + "."),
        ("* **Titolo-mesi dell'elenco senza le 200 chiusure** prima del primo giorno del mese (fuori per la regola): "
         f"{c['senza_storia']['M']} su {sum(len(x) for x in c['elenchi'].values())}."),
        f"* **Serie salvata**: `stock/prove/serie/{SERIE}.csv` (rendimenti con i costi e con i contanti al tasso).", "",
        "Passa → revisore separato sul programma → proposta al proprietario per il demo. Non passa → bocciata; un ritocco è una prova "
        "nuova, e per quell'idea il periodo chiuso già visto non vale più (`stock/VAULT.md`, punto 4)."]


def p061_ambiguita() -> list[str]:
    return AMBIGUITA


def main(finta: bool = False):
    apri()                                                # prima di ogni dato dopo il 2024
    tassi, fonte_tassi = tassi_chiuso(finta)              # prima di Yahoo e di Alpaca: senza FRED ci si ferma subito
    f = fonti_finte_chiuso() if finta else fonti_vere_chiuso()
    c = calcola_chiuso(f, tassi)
    e = esame(c, tassi)
    corto = [f"{NOME} (periodo chiuso {c['primo']} → {c['p']['g']['costi'].index.max()}): Sharpe oltre i contanti con i costi "
             f"{e['sr']:.2f} contro {e['sr_spy']:.2f} dello SPY → {'passa i dati chiusi' if e['passa'] else 'bocciata nei dati chiusi'}",
             f"costi doppi {e['sr_doppi']:.2f}; trimestri {sum(x > 0 for x in e['q'])} su {len(e['q'])}; perdita massima "
             f"{dd(c['p']['g']['costi']):.1%}; z contro lo SPY {e['ds']['z']:.2f}; contro le stesse 10 tenute sempre z "
             f"{e['ds_tenere']['z']:.2f}"]
    if finta:
        print(f"PROVA LOCALE con dati finti, senza rete (FRED, Yahoo e Alpaca non interrogati; {fonte_tassi}): non è il risultato, "
              "nessun file scritto.")
        print("\n".join(corto))
        return
    salva_serie(SERIE, c["p"]["g"]["costi"])
    RISULTATI.write_text("\n".join(testo(c, e, fonte_tassi)) + "\n")
    print("\n".join(corto + [f"risultati in {RISULTATI.name}"]))


if __name__ == "__main__":
    main(finta="--finta" in sys.argv)
