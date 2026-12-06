"""Prova 69 — la paura pagata troppo: lo SPY al 98% del conto quando la volatilità attesa dalle opzioni (il VIX) è molto sopra quella
vera dell'ultimo mese, contanti altrimenti (`P069_paura_pagata_troppo.md`, regole scritte e committate prima del calcolo; idea I112;
Bollerslev, Tauchen e Zhou, 2009).

    python -m stock.prove.p069            # VIX della CBOE, SPY rettificato di Yahoo, DTB3 di FRED: tutto in memoria
    python -m stock.prove.p069 --finta    # prova locale del programma con dati finti, senza rete (non è il risultato: non scrive niente)

L'ultimo giorno di borsa di ogni mese: la differenza = (VIX/100)² − 252 · la media dei quadrati dei rendimenti in logaritmi dello SPY
delle ultime 21 sedute; se è almeno la mediana delle differenze dei 60 mesi prima, lo SPY al 98% del conto, se no contanti; si esegue
alla chiusura del giorno di borsa dopo (il VIX chiude alle 16:15, dopo lo SPY). Nessun prezzo e nessun valore di indice entra nel
repository: tutto si legge in memoria, e quello che viene dal 1° gennaio 2025 in poi (il periodo chiuso e i giorni dopo, anche il DTB3)
si toglie appena letto; `calcola` lo controlla di nuovo e si ferma se ne trova. La forma è quella delle prove 59-67: i contanti al tasso
dei buoni del Tesoro (`p054.contanti`), ogni Sharpe, il t, i trimestri e l'asticella oltre i contanti (`p059.esame_da_sola` ed
`esame_miscela`), i due campioni (decide il 2016-2024, si legge il 1994-2015), le tre letture accanto (`simulatore/confronti.py`); i
costi come la prova 54 (`p054.conto`, copiato qui per contare anche i costi pagati). Nel conto: 2 prove (la strategia e la miscela).
"""
from __future__ import annotations

import bisect
import math
import sys
from collections.abc import Mapping, Sequence
from datetime import UTC, date, datetime, timedelta

import numpy as np
import pandas as pd

from stock.prove.p001 import CAPITALE, QUI, carica_serie, salva_serie
from stock.prove.p035 import commissione, dd, sr, tot
from stock.prove.p054 import contanti, dtb3, spy
from stock.prove.p059 import esame_da_sola, esame_miscela, esito, indice_cboe, oltre, per_anno, tabella, taglia
from stock.prove.p063 import ultimi_del_mese
from stock.simulatore import asticella, confronti

STUDIO = (date(1994, 1, 3), date(2015, 12, 31))       # da leggere con lo stesso esame, non decide
RICERCA = (date(2016, 1, 4), date(2024, 12, 31))      # decide
PEZZI = (("1994-2007", date(1994, 1, 1), date(2007, 12, 31)),   # gli anni dello studio: si leggono e basta
         ("2008-2015", date(2008, 1, 1), date(2015, 12, 31)))   # dopo lo studio: si scrivono a parte
PREVISIONE = (("2016-2024", date(2016, 1, 1), date(2024, 12, 31)), *PEZZI)
INIZIO = date(1993, 1, 1)                             # lo SPY di Yahoo parte alla fine di gennaio 1993
SPY_DAL_ENTRO = date(1993, 3, 1)                      # lo SPY deve partire entro qui (se no la storia del 1994 non è quella attesa)
CHIUSO_DAL = date(2025, 1, 1)                         # da qui in poi niente si usa: si toglie appena letto
SEDUTE = 21                                           # la varianza vera: le ultime 21 sedute
GIORNI_ANNO = 252
MESI = 60                                             # la mediana delle differenze dei 60 mesi prima
MESI_MINIMI = 12                                      # con meno di 12 mesi prima si sta fuori
QUOTA = 0.98                                          # lo SPY al 98% del conto
SLITTAMENTO = 2e-4                                    # 2 punti base per lato, all'asta di chiusura (come la prova 54)
VIX_VECCHIO_MAX = 5                                   # giorni di calendario: un VIX più vecchio alla decisione ferma il programma
ANNI_A_PARTE = (("il 2020", date(2020, 1, 1), date(2020, 12, 31)), ("aprile 2020", date(2020, 4, 1), date(2020, 4, 30)),
                ("il 2022", date(2022, 1, 1), date(2022, 12, 31)))
MESI_NOMI = ("gen", "feb", "mar", "apr", "mag", "giu", "lug", "ago", "set", "ott", "nov", "dic")
NOME, NOME_MISCELA = "P069_paura", "P069_miscela"
PROVA_15 = "P015_SPY"
RISULTATI = QUI / "P069_risultati.md"
AMBIGUITA = [
    ("* **Il calendario** è quello dello SPY di Yahoo (lo strumento comprato): **il giorno della decisione** è l'ultimo giorno di borsa "
     "dello SPY in ogni mese (`p063.ultimi_del_mese`), **l'esecuzione** la chiusura del giorno di borsa dello SPY dopo (il primo del mese "
     "nuovo). Il VIX è la chiusura della CBOE dello stesso giorno della decisione; se il file della CBOE non ha quel giorno si prende "
     "l'ultima chiusura prima (nota a quell'ora; al massimo 5 giorni di calendario prima, se no ci si ferma): i giorni sono contati sotto. "
     "I giorni del solo VIX non servono."),
    ("* **La varianza vera** usa la chiusura rettificata di Yahoo (con i dividendi, come i dati delle regole): i 21 rendimenti in "
     "logaritmi fino al giorno della decisione compreso (22 chiusure), la media dei loro quadrati (senza togliere la media), per 252. Un "
     "giorno senza la chiusura di Yahoo esce dal calendario (il rendimento dopo copre i due giorni; contati sotto)."),
    ("* **I mesi prima** sono le decisioni prima di questa che hanno la differenza, in ordine: le ultime 60 (o tutte, da 12 a 59); la "
     "mediana di un numero pari di mesi è la media dei due centrali; «maggiore o uguale» vuol dire dentro anche alla pari. **Lo SPY di "
     "Yahoo parte alla fine di gennaio 1993**: la prima differenza è quella di fine marzo 1993 e la prima decisione con 12 mesi prima "
     "quella di fine marzo 1994; fino a lì, per le regole, si sta fuori (i giorni veri e le decisioni sono scritti sotto). Nel 2016-2024 "
     "i mesi prima sono sempre 60."),
    ("* **Due conti, ognuno in contanti fino alla sua prima esecuzione**, come scrivono le regole per il 2016-2024: il 2016-2024 parte "
     "dalla chiusura del 31 dicembre 2015 (la decisione di quel giorno si esegue alla chiusura del 4 gennaio 2016, e il suo costo sta nel "
     "rendimento del 4 gennaio), il 1994-2015 dalla chiusura del 31 dicembre 1993 (la decisione di quel giorno, fuori per poca storia, si "
     "esegue il 3 gennaio 1994). L'ultimo giorno nessuna vendita forzata. **Il 1994-2007 e il 2008-2015** sono pezzi del conto del "
     "1994-2015 (il 2008 parte con la posizione del dicembre 2007), letti con lo stesso esame."),
    ("* **Il 98% e i costi** con la funzione della prova 54 (`p054.conto`, copiata qui per tenere anche gli ordini; i test controllano che "
     "i rendimenti siano gli stessi): il 98% vale sul rendimento di ogni giorno (0,98 × lo SPY + 0,02 × i contanti); a ogni cambio lo "
     "slittamento di 2 punti base sulla parte comprata o venduta e la commissione di Interactive Brokers «fisso» sulle azioni intere (per "
     "difetto) di quella parte, al prezzo rettificato di Yahoo e al valore del conto della chiusura prima, pagati nel rendimento del "
     "giorno dell'esecuzione. Con i costi doppi raddoppiano tutti e due. Il prezzo rettificato negli anni lontani è sotto quello "
     "scambiato: qualche azione in più e una commissione un po' più alta (la lettura più cara)."),
    ("* **I contanti** rendono il DTB3 del giorno prima /360 per giorno di calendario (`p054.contanti`), anche il 2% non investito. **Il "
     "DTB3 è tagliato al 31 dicembre 2024 per tutto quello che riguarda la prova 69**. Solo l'asticella porta «oltre i contanti» le serie "
     "già salvate di altre prove con il DTB3 intero, come le prove 59-68 (alcune hanno giorni del 2025-2026: le aperture del periodo "
     "chiuso, risultati già visti, non prezzi): così l'asticella è la stessa delle prove prima (revisione separata del 6 dicembre)."),
    ("* **Tenere lo SPY** è lo SPY rettificato di Yahoo al 100% sugli stessi giorni. **Oltre i contanti** come la prova 59 "
     "(`p059.esame_da_sola` ed `esame_miscela`): ogni Sharpe, il t, i trimestri e l'asticella sui rendimenti meno i contanti dello stesso "
     "giorno; le serie salvate restano i rendimenti con i costi e con i contanti. I trimestri sono le finestre di `METODO.md` dal 2016 "
     "(dal 1994 per il 1994-2015 e il suo primo pezzo, dal 2008 per il secondo). **La miscela nuova** è 3/4 la miscela della prova 25 e "
     "1/4 la strategia con i costi, ogni giorno, sui giorni in comune. Nel 1994-2015 l'esame della miscela non si può fare (la miscela "
     "della prova 25 parte nel novembre 2016)."),
    ("* **I mesi dentro e fuori** sono i periodi fra un'esecuzione e la dopo (dalla chiusura dell'una alla chiusura dell'altra; l'ultimo "
     "finisce all'ultimo giorno del campione); il guadagno dello SPY di un mese è composto sui suoi giorni, «oltre i contanti» meno i "
     "contanti composti sugli stessi giorni. **La previsione dello studio**: per ogni decisione con la differenza, il guadagno dello SPY "
     "dalla chiusura del giorno della decisione a quella della decisione dopo (il mese di calendario dopo, come lo studio) meno i contanti "
     "degli stessi giorni, sulla differenza (in varianza annua), con l'errore di Newey-West (pesi di Bartlett, 4·(n/100)^(2/9) ritardi, "
     "come `confronti.alfa_beta`); un mese sta nel periodo del giorno in cui finisce (2016-2024: da gennaio 2016 a dicembre 2024). La "
     "decisione del dicembre 2024 non ha un mese dopo nei dati."),
    ("* **Il 2020 e il 2022** sono gli anni di calendario, **aprile 2020** il mese; accanto, mese per mese, la decisione eseguita al primo "
     "giorno di borsa del mese. **La correlazione con la prova 15** è sui rendimenti giornalieri (con i costi, non oltre i contanti, come "
     "la correlazione con la miscela) con la serie salvata `P015_SPY` (2016-2024) sui giorni in comune. **I costi pagati** sono in "
     "dollari del conto che parte da 100'000 all'inizio del campione."),
]


# --- il segnale e la decisione (senza rete) ----------------------------------------------------------------------------------------
def varianza_vera(chiusure: pd.Series, sedute: int = SEDUTE) -> pd.Series:
    """Per ogni giorno: 252 · la media dei quadrati dei rendimenti in logaritmi delle ultime `sedute` sedute fino al giorno compreso
    (`sedute` + 1 chiusure); NaN finché non ce ne sono abbastanza."""
    x = chiusure.sort_index().astype(float)
    lr = np.log(x).diff()
    return GIORNI_ANNO * (lr ** 2).rolling(sedute, min_periods=sedute).mean()


def vix_dei_giorni(vix: pd.Series, giorni: Sequence[date]) -> tuple[pd.Series, list[date]]:
    """La chiusura del VIX di ogni giorno; se la CBOE non ha quel giorno, l'ultima chiusura prima (al massimo `VIX_VECCHIO_MAX` giorni
    di calendario prima, se no ci si ferma). Restituisce anche i giorni presi da una chiusura prima."""
    v = vix.dropna().sort_index()
    date_v = list(v.index)
    out, prima = {}, []
    for g in giorni:
        j = bisect.bisect_right(date_v, g)
        if j == 0:
            raise ValueError(f"nessuna chiusura del VIX fino al {g}")
        d = date_v[j - 1]
        if (g - d).days > VIX_VECCHIO_MAX:
            raise ValueError(f"il VIX del {g} manca: l'ultima chiusura è del {d}, più di {VIX_VECCHIO_MAX} giorni prima")
        out[g] = float(v.iloc[j - 1])
        if d != g:
            prima.append(g)
    return pd.Series(out, dtype=float), prima


def differenze(chiusure: pd.Series, vix: pd.Series) -> pd.DataFrame:
    """Per ogni giorno della decisione (l'ultimo giorno di borsa del mese nel calendario dello SPY): il VIX, la varianza attesa
    (VIX/100)², la varianza vera e la differenza (attesa − vera). Usa solo i dati fino a quel giorno compreso."""
    ch = chiusure.sort_index()
    giorni = sorted(ultimi_del_mese(list(ch.index)))
    vera = varianza_vera(ch).reindex(giorni)
    v, prima = vix_dei_giorni(vix, giorni)
    attesa, presi = (v / 100) ** 2, set(prima)
    return pd.DataFrame({"vix": v.to_numpy(float), "attesa": attesa.to_numpy(float), "vera": vera.to_numpy(float),
                         "differenza": (attesa - vera).to_numpy(float), "vix_prima": [g in presi for g in giorni]},
                        index=pd.Index(giorni, name="giorno"))


def decidi(differenza: pd.Series, mesi: int = MESI, minimo: int = MESI_MINIMI) -> pd.DataFrame:
    """La decisione di ogni mese: dentro se la differenza è maggiore o uguale alla mediana delle differenze dei `mesi` mesi prima
    (questo escluso; con meno, quelle che ci sono, almeno `minimo`); fuori con meno di `minimo` mesi prima o senza la differenza."""
    righe, passate = [], []
    for g, x in differenza.sort_index().items():
        prima = passate[-mesi:]
        mediana = float(np.median(prima)) if prima else float("nan")
        dentro = bool(not pd.isna(x) and len(prima) >= minimo and x >= mediana)
        righe.append({"giorno": g, "differenza": x, "mediana": mediana, "mesi_prima": len(prima), "dentro": dentro})
        if not pd.isna(x):
            passate.append(float(x))
    return pd.DataFrame(righe, columns=["giorno", "differenza", "mediana", "mesi_prima", "dentro"]).set_index("giorno")


def esecuzioni(dec: pd.DataFrame, calendario: Sequence[date]) -> pd.DataFrame:
    """Per ogni decisione: il giorno di borsa dopo (alla chiusura si esegue) e la quota, 98% se dentro e 0 se fuori. La decisione
    dell'ultimo giorno del calendario non ha un giorno dopo e non si esegue."""
    pos = {g: i for i, g in enumerate(calendario)}
    righe = []
    for g, x in dec.iterrows():
        if g not in pos:
            raise ValueError(f"il giorno della decisione {g} non è nel calendario")
        i = pos[g]
        if i + 1 >= len(calendario):
            continue
        righe.append({"decisione": g, "giorno": calendario[i + 1], "dentro": bool(x["dentro"]), "quota": QUOTA if x["dentro"] else 0.0,
                      "mesi_prima": int(x["mesi_prima"])})
    return pd.DataFrame(righe, columns=["decisione", "giorno", "dentro", "quota", "mesi_prima"])


# --- il conto (senza rete) ---------------------------------------------------------------------------------------------------------
def conto(chiusure: pd.Series, quota: pd.Series, cassa: pd.Series, fattore: float = 1.0, costi: bool = True
          ) -> tuple[pd.Series, pd.DataFrame]:
    """`p054.conto` (gli stessi rendimenti: la quota decisa alla chiusura di ieri per il rendimento di oggi, il resto al rendimento dei
    contanti `cassa`; a ogni cambio slittamento e commissione di Interactive Brokers sulla parte comprata o venduta, pagati nel rendimento
    del giorno; un cambio alla chiusura del primo giorno si paga sul rendimento del secondo) che restituisce anche gli ordini, con i costi
    come parte del conto e in dollari di un conto che parte da 100'000."""
    r = chiusure.pct_change()
    giorni = list(chiusure.index)
    tenuta, v, out, da_pagare, ordini = 0.0, CAPITALE, {}, 0.0, []
    for k, g in enumerate(giorni):
        x = 0.0 if k == 0 else tenuta * float(r.loc[g]) + (1 - tenuta) * float(cassa.get(g, 0.0)) - da_pagare
        da_pagare = 0.0
        nuova = float(quota.get(g, tenuta))
        if nuova != tenuta:
            delta = abs(nuova - tenuta)
            prezzo = float(chiusure.loc[g])
            n = int(delta * v / prezzo)
            slit, comm = (fattore * delta * SLITTAMENTO, fattore * commissione(n, prezzo) / v) if costi else (0.0, 0.0)
            c = slit + comm
            if k == 0:
                da_pagare = c
            else:
                x -= c
            ordini.append({"giorno": g, "da": tenuta, "a": nuova, "azioni": n, "valore": v, "slittamento": slit, "commissione": comm,
                           "costo": c, "dollari": c * v})
        tenuta = nuova
        if k > 0:
            out[g] = x
            v *= 1 + x
    return (pd.Series(out, dtype=float),
            pd.DataFrame(ordini, columns=["giorno", "da", "a", "azioni", "valore", "slittamento", "commissione", "costo", "dollari"]))


def campione(chiusure: pd.Series, esec: pd.DataFrame, tassi: pd.Series, dal: date, al: date) -> dict:
    """Il conto di un campione dalla chiusura dell'ultimo giorno prima di `dal` ad `al`, in contanti fino alla prima esecuzione del
    campione: le tre serie (con i costi, costi doppi, senza costi), gli ordini, lo SPY e i contanti sugli stessi giorni, le esecuzioni
    e i giorni in mercato (la quota tenuta durante il rendimento di ogni giorno)."""
    ch = chiusure.sort_index()
    partenza = max(g for g in ch.index if g < dal)
    ch = ch[(ch.index >= partenza) & (ch.index <= al)]
    cal = list(ch.index)
    e = esec[(esec["giorno"] >= dal) & (esec["giorno"] <= al)].reset_index(drop=True)
    q = pd.Series(e["quota"].to_numpy(float), index=pd.Index(list(e["giorno"])))
    cassa = contanti(cal, tassi)
    varianti = {k: conto(ch, q, cassa, f, c) for k, f, c in (("costi", 1.0, True), ("costi doppi", 2.0, True), ("senza costi", 1.0, False))}
    tenuta = q.reindex(cal).ffill().fillna(0.0)
    return {"serie": {k: v[0] for k, v in varianti.items()}, "ordini": {k: v[1] for k, v in varianti.items()},
            "spy": ch.pct_change().iloc[1:], "cassa": cassa, "esecuzioni": e, "partenza": partenza,
            "in_mercato": pd.Series(tenuta.shift(1).iloc[1:].to_numpy(float) > 0, index=cal[1:])}


def composto(x: pd.Series) -> float:
    return float((1 + x).prod() - 1)


def periodi(c: Mapping) -> pd.DataFrame:
    """I mesi del campione: da un'esecuzione alla dopo (l'ultimo fino all'ultimo giorno), dentro o fuori, con il guadagno dello SPY e
    dei contanti composto sui loro giorni."""
    e, sp, cassa = c["esecuzioni"], c["spy"], c["cassa"]
    giorni = list(sp.index)
    righe = []
    for i in range(len(e)):
        a = e["giorno"].iloc[i]
        b = e["giorno"].iloc[i + 1] if i + 1 < len(e) else giorni[-1]
        da, a_ = bisect.bisect_right(giorni, a), bisect.bisect_right(giorni, b)
        d = giorni[da:a_]
        if not d:
            continue
        s, k = composto(sp.loc[d]), composto(cassa.reindex(d).fillna(0.0))
        righe.append({"da": a, "a": b, "dentro": bool(e["dentro"].iloc[i]), "mesi_prima": int(e["mesi_prima"].iloc[i]), "spy": s,
                      "cassa": k, "oltre": s - k, "giorni": len(d)})
    return pd.DataFrame(righe, columns=["da", "a", "dentro", "mesi_prima", "spy", "cassa", "oltre", "giorni"])


def regressione(x: np.ndarray, y: np.ndarray, ritardi: int | None = None) -> dict:
    """y = a + b · x con i minimi quadrati; il t di b con l'errore di Newey-West (pesi di Bartlett; ritardi di
    `confronti.ritardi_newey_west` se non dati) e l'R²."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    n = len(x)
    q = confronti.ritardi_newey_west(n) if ritardi is None else ritardi
    if n < 10 or float(np.var(x)) == 0:
        return {"a": float("nan"), "b": float("nan"), "t": float("nan"), "r2": float("nan"), "n": n, "ritardi": q}
    m = np.column_stack([np.ones(n), x])
    inv = np.linalg.inv(m.T @ m)
    b = inv @ m.T @ y
    e = y - m @ b
    u = m * e[:, None]
    s = u.T @ u
    for k in range(1, q + 1):
        g = u[k:].T @ u[:-k]
        s += (1 - k / (q + 1)) * (g + g.T)
    v = inv @ s @ inv
    se = math.sqrt(v[1, 1]) if v[1, 1] > 0 else float("nan")
    sst = float(((y - y.mean()) ** 2).sum())
    return {"a": float(b[0]), "b": float(b[1]), "t": float(b[1] / se) if se == se else float("nan"),
            "r2": 1 - float(e @ e) / sst if sst > 0 else float("nan"), "n": n, "ritardi": q}


def previsione(dec: pd.DataFrame, chiusure: pd.Series, cassa: pd.Series, dal: date, al: date) -> dict:
    """La regressione dello studio: il guadagno dello SPY oltre i contanti dalla chiusura di ogni decisione a quella della decisione dopo,
    sulla differenza della prima; i mesi che finiscono fra `dal` e `al`."""
    giorni = list(dec.index)
    xs, ys, fine = [], [], []
    for a, b in zip(giorni, giorni[1:]):
        x = dec.loc[a, "differenza"]
        if not (dal <= b <= al) or pd.isna(x):
            continue
        s = float(chiusure.loc[b] / chiusure.loc[a] - 1)
        k = composto(cassa[(cassa.index > a) & (cassa.index <= b)])
        xs.append(float(x))
        ys.append(s - k)
        fine.append(b)
    return {**regressione(np.array(xs), np.array(ys)), "dal": fine[0] if fine else None, "al": fine[-1] if fine else None}


# --- i dati (con e senza rete) -----------------------------------------------------------------------------------------------------
def prima_del_chiuso(x: pd.Series) -> pd.Series:
    """Tutto prima del 1° gennaio 2025: il periodo chiuso e i giorni dopo si tolgono appena letti."""
    x = x.sort_index()
    return x[x.index < CHIUSO_DAL]


def storia(x: pd.Series) -> pd.Series:
    """Dal 1993 al 2024 (dal 1° gennaio 2025 in poi niente si usa)."""
    x = prima_del_chiuso(x)
    return x[x.index >= INIZIO]


def controlla_chiuso(**serie: pd.Series) -> None:
    """Il controllo esplicito prima del calcolo: nessun giorno dal 1° gennaio 2025 in poi; se no ci si ferma."""
    for nome, x in serie.items():
        if len(x) and max(x.index) >= CHIUSO_DAL:
            raise ValueError(f"{nome}: giorni dal {CHIUSO_DAL} in poi (il periodo chiuso): non si usano")


def fermata(cosa: str, e: Exception) -> SystemExit:
    return SystemExit(f"prova 69 fermata: {cosa} non è disponibile ({type(e).__name__}: {str(e)[:150]}). L'esame non si fa senza: "
                      "rilanciare il lavoro quando la fonte risponde.")


# Il DTB3 intero, letto una volta: serve SOLO a portare «oltre i contanti» le serie già salvate di altre prove nell'asticella, come
# fanno le prove 59-68 (alcune hanno giorni del 2025-2026: le aperture del periodo chiuso). La prova 69 non lo usa per sé (revisione
# separata del 6 dicembre 2026: con l'ultimo tasso del 2024 l'asticella sarebbe stata un po' più larga di quella delle prove prima).
TASSI_INTERI: dict[str, pd.Series] = {}


def tassi_dei_buoni() -> tuple[pd.Series, str]:
    """Il DTB3 di FRED, tagliato al 31 dicembre 2024; senza FRED, o se non copre dal 1993 alla fine del 2024, ci si ferma."""
    try:
        t = dtb3()
        if t.empty or t.index.min() > INIZIO or t.index.max() < RICERCA[1] - timedelta(days=10):
            raise ValueError(f"il DTB3 non copre il 1993-2024 (dal {t.index.min() if not t.empty else '—'} al "
                             f"{t.index.max() if not t.empty else '—'})")
    except Exception as e:                              # qualsiasi errore della rete o del file: ci si ferma
        raise fermata("il tasso dei buoni del Tesoro (DTB3 di FRED)", e) from e
    TASSI_INTERI["DTB3"] = t                            # solo per l'asticella delle serie di altre prove (come le prove 59-68)
    t = prima_del_chiuso(t)
    return t, f"DTB3 di FRED dal {t.index.min()} al {t.index.max()} (tagliato prima del 2025)"


def vix_storia() -> pd.Series:
    """Il VIX della CBOE dal 1993 al 2024; senza il file, o se non copre il 1993-2024, ci si ferma."""
    try:
        x = indice_cboe("VIX")
        if x.empty or x.index.min() > INIZIO or x.index.max() < RICERCA[1] - timedelta(days=10):
            raise ValueError(f"il file non copre il 1993-2024 (dal {x.index.min() if not x.empty else '—'} al "
                             f"{x.index.max() if not x.empty else '—'})")
    except Exception as e:                              # noqa: BLE001
        raise fermata("il file VIX della CBOE", e) from e
    return storia(x)


def spy_storia() -> tuple[pd.Series, list[date]]:
    """Lo SPY rettificato di Yahoo dal 1993 al 2024, senza i giorni senza chiusura (restituiti); se non copre il 1993-2024 o ha
    chiusure non positive, ci si ferma."""
    try:
        x = storia(spy(INIZIO.isoformat(), RICERCA[1].isoformat()))
        vuoti = [g for g in x.index if pd.isna(x.loc[g])]
        x = x.dropna()
        if x.empty or x.index.min() > SPY_DAL_ENTRO or x.index.max() < RICERCA[1] - timedelta(days=10):
            raise ValueError(f"lo SPY di Yahoo non copre il 1993-2024 (dal {x.index.min() if not x.empty else '—'} al "
                             f"{x.index.max() if not x.empty else '—'})")
        if (x <= 0).any() or x.index.duplicated().any():
            raise ValueError("lo SPY di Yahoo ha chiusure non positive o giorni doppi")
    except Exception as e:                              # noqa: BLE001
        raise fermata("lo SPY di Yahoo", e) from e
    return x, vuoti


def dati_finti(seme: int = 69) -> dict:
    """Dati finti per la prova locale (`--finta`), senza rete: giorni feriali senza qualche festa; lo SPY a caso dal 29 gennaio 1993;
    il VIX che torna alla media e segue un po' la volatilità vera, senza la chiusura di un ultimo giorno del mese (31 maggio 2017) e di
    un giorno qualunque; anni dopo il 2024 (che si tolgono); il DTB3 al 2% fisso."""
    rng = np.random.default_rng(seme)
    borsa = [d.date() for d in pd.bdate_range("1990-01-02", "2026-11-30") if (d.month, d.day) not in {(1, 1), (7, 4), (12, 25)}]
    n = len(borsa)
    x = np.zeros(n)
    for i in range(1, n):
        x[i] = 0.97 * x[i - 1] + rng.normal(0, 0.07)
    vix = 18 * np.exp(x)
    r = rng.normal(0.0004, 1.0, n) * (vix / 100 / np.sqrt(252)) * 0.85
    sp = pd.Series(30 * np.exp(np.cumsum(r)), index=borsa)
    vix_s = pd.Series(np.clip(vix * rng.lognormal(0, 0.05, n), 9, 80), index=borsa)
    return {"vix": vix_s.drop([date(2017, 5, 31), date(2009, 3, 10)]), "spy": sp[sp.index >= date(1993, 1, 29)],
            "tassi": pd.Series(2.0, index=[d.date() for d in pd.bdate_range("1985-01-02", "2026-12-31")])}


# --- il calcolo --------------------------------------------------------------------------------------------------------------------
def calcola(vix: pd.Series, spy_ch: pd.Series, tassi: pd.Series) -> dict:
    """Le differenze e le decisioni dal 1993 al 2024, le esecuzioni, i due conti (2016-2024 e 1994-2015, con i costi, i costi doppi e
    senza costi), lo SPY e i contanti sugli stessi giorni, i mesi dentro e fuori, i pezzi del 1994-2015 e la previsione dello studio.
    Con un giorno dal 2025 in un dato ci si ferma (il controllo esplicito del periodo chiuso)."""
    controlla_chiuso(VIX=vix, SPY=spy_ch, DTB3=tassi)
    spy_ch = spy_ch.sort_index()
    if spy_ch.isna().any() or (spy_ch <= 0).any():
        raise ValueError("lo SPY ha chiusure mancanti o non positive")
    cal = list(spy_ch.index)
    dif = differenze(spy_ch, vix)
    dec = decidi(dif["differenza"]).join(dif[["vix", "attesa", "vera", "vix_prima"]])
    esec = esecuzioni(dec, cal)
    cassa = contanti(cal, tassi)
    camp = {}
    for nome, (dal, al) in (("ricerca", RICERCA), ("studio", STUDIO)):
        c = campione(spy_ch, esec, tassi, dal, al)
        c["periodi"] = periodi(c)
        camp[nome] = c
    stu = camp["studio"]
    pezzi = {nome: {"serie": {k: taglia(v, dal, al) for k, v in stu["serie"].items()}, "spy": taglia(stu["spy"], dal, al),
                    "cassa": taglia(stu["cassa"], dal, al), "periodi": stu["periodi"][(stu["periodi"]["da"] >= dal)
                                                                                      & (stu["periodi"]["da"] <= al)]}
             for nome, dal, al in PEZZI}
    prev = {nome: previsione(dec, spy_ch, cassa, dal, al) for nome, dal, al in PREVISIONE}
    con_diff = dec[dec["differenza"].notna()]
    con_storia = dec[dec["mesi_prima"] >= MESI_MINIMI]
    return {"campioni": camp, "pezzi": pezzi, "previsione": prev, "decisioni": dec, "esecuzioni": esec, "cal": cal,
            "primo_spy": cal[0], "prima_differenza": con_diff.index[0] if len(con_diff) else None,
            "prima_con_storia": con_storia.index[0] if len(con_storia) else None,
            "vix_prima": [g for g in dec.index[dec["vix_prima"].to_numpy(bool)] if STUDIO[0] <= g <= RICERCA[1]]}


# --- i testi -----------------------------------------------------------------------------------------------------------------------
def elenco(x: Sequence[date], quanti: int = 10) -> str:
    if not x:
        return "nessuno"
    return ", ".join(map(str, x[:quanti])) + (f" e altri {len(x) - quanti}" if len(x) > quanti else "") + f" ({len(x)})"


def dollari(x: float) -> str:
    return f"{x:,.0f}".replace(",", "'")


def t_media(x: pd.Series) -> float:
    s = x.std(ddof=1) if len(x) > 1 else 0.0
    return float(x.mean() / s * math.sqrt(len(x))) if s > 0 else float("nan")


def righe_decisioni(c: Mapping, nome: str) -> str:
    e, o = c["esecuzioni"], c["ordini"]["costi"]
    dentro = e["dentro"].astype(bool)
    poca = int((~dentro & (e["mesi_prima"] < MESI_MINIMI)).sum())
    return (f"* **{nome}**: {len(e)} decisioni eseguite nel campione, **{int(dentro.sum())} dentro e {int((~dentro).sum())} fuori** (di "
            f"cui {poca} fuori per meno di {MESI_MINIMI} mesi di storia); {len(o)} ordini (le volte che la decisione cambia); in mercato "
            f"il {c['in_mercato'].mean():.0%} dei giorni.")


def righe_spy_mesi(p: pd.DataFrame, nome: str) -> str:
    parti = []
    for etichetta, m in (("dentro", p["dentro"].astype(bool)), ("fuori", ~p["dentro"].astype(bool))):
        x = p[m]
        if not len(x):
            parti.append(f"nessun mese {etichetta}")
            continue
        o = x["oltre"]
        parti.append(f"{len(x)} mesi {etichetta}: lo SPY in media {x['spy'].mean():+.2%} al mese, oltre i contanti {o.mean():+.2%} (t "
                     f"{t_media(o):.2f}), sopra i contanti nel {(o > 0).mean():.0%}")
    return f"* **{nome}**: " + "; ".join(parti) + "."


def tabella_previsione(prev: Mapping[str, dict]) -> list[str]:
    righe = ["| Mesi del guadagno | Mesi | Pendenza: guadagno oltre i contanti del mese dopo per 0,01 di differenza | t di Newey-West "
             "(ritardi) | R² |", "|---|---|---|---|---|"]
    for nome, x in prev.items():
        periodo = f"{nome} ({x['dal']:%Y-%m} → {x['al']:%Y-%m})" if x["dal"] else nome
        righe.append(f"| {periodo} | {x['n']} | {x['b'] * 0.01:+.2%} | {x['t']:.2f} ({x['ritardi']}) | {x['r2']:.3f} |")
    return righe


def tabella_pezzi(pezzi: Mapping[str, dict], e_pezzi: Mapping[str, dict]) -> list[str]:
    righe = ["| Pezzo del 1994-2015 (da leggere) | Sharpe oltre i contanti con i costi | Tenere lo SPY | Sharpe corretto | Costi doppi | "
             "Trimestri in guadagno | Guadagno (lo SPY) | Perdita massima (lo SPY) | Mesi dentro / fuori | Esito con lo stesso esame |",
             "|---|---|---|---|---|---|---|---|---|---|"]
    for nome, p in pezzi.items():
        e = e_pezzi[nome]
        gc, sp, per = p["serie"]["costi"], p["spy"], p["periodi"]
        n_dentro = int(per["dentro"].astype(bool).sum())
        righe.append(f"| {nome} | {sr(e['go']['costi']):.2f} | {sr(e['spy_o']):.2f} | {e['ast']['sharpe_corretto']:.2f} | "
                     f"{sr(e['go']['costi doppi']):.2f} | {e['quota']:.0%} | {tot(gc):+.1%} ({tot(sp):+.1%}) | {dd(gc):.1%} "
                     f"({dd(sp):.1%}) | {n_dentro} / {len(per) - n_dentro} | {esito(e['passa'])} |")
    return righe


def righe_a_parte(c: Mapping) -> list[str]:
    s, sp, ca, p = c["serie"]["costi"], c["spy"], c["cassa"], c["periodi"]
    righe = []
    for nome, dal, al in ANNI_A_PARTE:
        a, q = taglia(s, dal, al), taglia(sp, dal, al)
        mesi = p[(p["da"] >= dal) & (p["da"] <= al)]
        stati = ", ".join(f"{MESI_NOMI[x.month - 1]} {'dentro' if d else 'fuori'}" for x, d in zip(mesi["da"], mesi["dentro"]))
        righe.append(f"* **{nome}**: la strategia con i costi {tot(a):+.1%} (perdita massima {dd(a):.1%}), tenere lo SPY {tot(q):+.1%} "
                     f"(perdita massima {dd(q):.1%}), i contanti {tot(taglia(ca, dal, al)):+.1%}. Le decisioni eseguite al primo giorno "
                     f"del mese: {stati or 'nessuna'}.")
    return righe


def riga_prova_15(gc: pd.Series, p15: pd.Series | None) -> str:
    if p15 is None:
        return "* **La correlazione con la prova 15 sullo SPY**: la serie `P015_SPY` non c'è."
    comuni = gc.index.intersection(p15.index)
    if len(comuni) < 10:
        return "* **La correlazione con la prova 15 sullo SPY**: meno di 10 giorni in comune."
    corr = float(np.corrcoef(gc.loc[comuni].to_numpy(float), p15.loc[comuni].to_numpy(float))[0, 1])
    return (f"* **La correlazione con la prova 15 sullo SPY** (`serie/P015_SPY.csv`, i rendimenti giornalieri sui {len(comuni)} giorni in "
            f"comune dal {min(comuni)} al {max(comuni)}): **{corr:.2f}**.")


def righe_costi(c: Mapping, nome: str) -> str:
    o, o2 = c["ordini"]["costi"], c["ordini"]["costi doppi"]
    if not len(o):
        return f"* **{nome}**: nessun ordine, nessun costo."
    return (f"* **{nome}**: {len(o)} ordini all'asta di chiusura; **costi pagati {dollari(o['dollari'].sum())} dollari** su un conto "
            f"partito da 100'000 (slittamento {dollari((o['slittamento'] * o['valore']).sum())}, commissioni "
            f"{dollari((o['commissione'] * o['valore']).sum())}); in media {o['costo'].mean():.3%} del conto per ordine; con i costi doppi "
            f"{dollari(o2['dollari'].sum())} dollari.")


def righe_dati(c: Mapping, spy_vuoti: Sequence[date]) -> list[str]:
    dec = c["decisioni"]
    ric = dec[(dec.index >= date(2015, 12, 1)) & (dec.index <= RICERCA[1])]
    neg = int((ric["differenza"] < 0).sum())
    return [f"* Giorni di borsa dello SPY dal 1994 al 2024: {sum(STUDIO[0] <= g <= RICERCA[1] for g in c['cal'])}; il primo giorno dello "
            f"SPY di Yahoo {c['primo_spy']}; giorni senza la chiusura di Yahoo (fuori): {elenco(list(spy_vuoti))}. Decisioni (l'ultimo "
            f"giorno di borsa del mese) dal 1993 al 2024: {len(dec)}; la prima con la differenza {c['prima_differenza']}, la prima con "
            f"almeno {MESI_MINIMI} mesi prima {c['prima_con_storia']}. Decisioni con il VIX della chiusura prima (la CBOE non ha il "
            f"giorno), dal 1994: {elenco(c['vix_prima'])}.",
            f"* Le decisioni dal dicembre 2015 al dicembre 2024 ({len(ric)}): il VIX in media {ric['vix'].mean():.1f}; la varianza attesa "
            f"in media {ric['attesa'].mean():.4f}, quella vera {ric['vera'].mean():.4f}; la differenza in media "
            f"{ric['differenza'].mean():.4f} (mediana {ric['differenza'].median():.4f}), **negativa** (la volatilità vera sopra quella "
            f"attesa) in {neg} mesi; i mesi prima da {int(ric['mesi_prima'].min())} a {int(ric['mesi_prima'].max())}."]


def testo_risultati(c: dict, e_ric: dict, e_stu: dict, e_pezzi: dict, mi: dict, tutte: Mapping[str, pd.Series], fonte_tassi: str,
                    spy_vuoti: Sequence[date], p15: pd.Series | None) -> list[str]:
    ric, stu = c["campioni"]["ricerca"], c["campioni"]["studio"]
    gc = ric["serie"]["costi"]
    dal_2025 = sorted(k for k, v in tutte.items() if len(v) and max(v.index) >= CHIUSO_DAL)
    return ["# Prova 69 — risultati", "",
            f"Calcolato da `python -m stock.prove.p069` il {datetime.now(UTC):%Y-%m-%d %H:%M} UTC con le regole di "
            f"`P069_paura_pagata_troppo.md` (committate prima). VIX della CBOE, SPY rettificato di Yahoo, {fonte_tassi} (i contanti: il "
            f"valore del giorno prima, /360 per giorno di calendario). Periodo che decide dal {gc.index.min()} al {gc.index.max()}; da "
            f"leggere dal {stu['serie']['costi'].index.min()} al {stu['serie']['costi'].index.max()}. **Ogni Sharpe, il t, i trimestri e "
            f"l'asticella sono oltre i contanti** (`METODO.md`, sezione 4). Nel conto dell'asticella: {len(tutte)} serie, tutte oltre i "
            f"contanti ({len(dal_2025)} con giorni dal 2025, già salvate da altre prove: lì i contanti al DTB3 di quei giorni, come le prove 59-68).", "",
            "**Le ambiguità chiuse così** (scelte nel programma prima della prima esecuzione):", "", *AMBIGUITA, "",
            "## I dati e le decisioni", "", *righe_dati(c, spy_vuoti),
            righe_decisioni(ric, "2016-2024"), righe_decisioni(stu, "1994-2015"), "",
            "## L'esame da sola", "", *tabella(ric, e_ric, "2016-2024 (decide)", True), "",
            *confronti.righe(e_ric["go"]["costi"], e_ric["spy_o"]), "",
            *tabella(stu, e_stu, "1994-2015 (si legge)", False), "",
            *confronti.righe(e_stu["go"]["costi"], e_stu["spy_o"]), "",
            "## Per entrare nella miscela (2016-2024)", "",
            f"Giorni in comune con la miscela della prova 25 dal {mi['comuni'].min()} al {mi['comuni'].max()} ({len(mi['comuni'])}), tutto "
            f"oltre i contanti: Sharpe della parte {mi['sr_parte']:.2f}, con i costi doppi {mi['sr_parte2']:.2f}; correlazione con la "
            f"miscela **{mi['corr']:.2f}** (soglia 0,3); miscela nuova (3/4 la miscela, 1/4 la parte) **{mi['sr_nuova']:.2f}** contro "
            f"{mi['sr_miscela']:.2f} della miscela e {mi['sr_spy']:.2f} del tenere lo SPY; **t dello Sharpe della parte "
            f"{mi['t_parte']:.2f}, senza marzo 2020 {mi['t_senza']:.2f}** (soglia 1,3 tutti e due); **miscela nuova più alta nel "
            f"{mi['vinte']:.0%} dei campionamenti** (2000 a blocchi di 20 giorni, soglia 80%). **Esito della miscela: "
            f"{esito(mi['entra'])}**", "",
            "## Da leggere accanto (non cambiano l'esito)", "",
            "Quanti mesi dentro e quanti fuori sono sopra; il guadagno dello SPY nei mesi dentro e in quelli fuori (i periodi fra "
            "un'esecuzione e la dopo):", "",
            righe_spy_mesi(ric["periodi"], "2016-2024"), righe_spy_mesi(stu["periodi"], "1994-2015"),
            *(righe_spy_mesi(p["periodi"], n) for n, p in c["pezzi"].items()), "",
            "La previsione dello studio: il guadagno dello SPY del mese dopo, oltre i contanti, sulla differenza (Bollerslev, Tauchen e "
            "Zhou la trovano positiva nel 1990-2007):", "", *tabella_previsione(c["previsione"]), "",
            "Il 1994-2007 (gli anni dello studio: si legge e basta) e il 2008-2015 (dopo lo studio) a parte, pezzi del conto del "
            "1994-2015:", "", *tabella_pezzi(c["pezzi"], e_pezzi), "",
            *righe_a_parte(ric), "",
            riga_prova_15(gc, p15), "",
            "I costi pagati:", "", righe_costi(ric, "2016-2024"), righe_costi(stu, "1994-2015"), "",
            "Anno per anno, la strategia con i costi (lo SPY fra parentesi):", "",
            "* 2016-2024: " + ", ".join(f"{y} {x:+.1%} ({per_anno(ric['spy']).get(y, float('nan')):+.1%})"
                                         for y, x in per_anno(gc).items()) + ".",
            "* 1994-2015: " + ", ".join(f"{y} {x:+.1%} ({per_anno(stu['spy']).get(y, float('nan')):+.1%})"
                                         for y, x in per_anno(stu['serie']['costi']).items()) + ".", "",
            "## Esito", "",
            f"* **Da sola (2016-2024): {esito(e_ric['passa'])}.** Il 1994-2015 con lo stesso esame (da leggere): {esito(e_stu['passa'])}.",
            f"* **Per entrare nella miscela (2016-2024): {esito(mi['entra'])}.**", "",
            ("Se passa uno dei due esami: revisore separato, poi il periodo chiuso una volta, con la regola di questa prova (se il "
             "revisore la giudica la stessa famiglia della prova 15, che il periodo chiuso l'ha già aperto, la conferma viene solo dai "
             "giorni in avanti). Nel conto: 2 prove (la strategia e la miscela).")]


# --- il programma ------------------------------------------------------------------------------------------------------------------
def main(finta: bool = False):
    if finta:
        f = dati_finti()
        tassi, fonte_tassi = prima_del_chiuso(f["tassi"]), "DTB3 finto al 2% fisso"
        vix, prezzi, spy_vuoti = storia(f["vix"]), storia(f["spy"]), []
    else:
        tassi, fonte_tassi = tassi_dei_buoni()                 # prima FRED, poi la CBOE, poi Yahoo: senza uno ci si ferma
        vix = vix_storia()
        prezzi, spy_vuoti = spy_storia()
    c = calcola(vix, prezzi, tassi)
    ric, stu = c["campioni"]["ricerca"], c["campioni"]["studio"]
    gc = ric["serie"]["costi"]

    prima = {k: v for k, v in carica_serie().items() if not k.startswith("P069_")}
    miscela = prima["P025_miscela"]
    comuni = miscela.index.intersection(gc.index)
    nuove = {NOME: gc, NOME_MISCELA: 0.75 * miscela.loc[comuni] + 0.25 * gc.loc[comuni]}
    if finta:                                                  # nella prova locale niente si scrive: le due serie in memoria
        tutte = {**prima, **nuove}
    else:
        for k, v in nuove.items():
            salva_serie(k, v)
        salvate = carica_serie()
        tutte = {k: salvate[k] for k in [*prima, *nuove]}
    tutte_o = oltre(tutte, TASSI_INTERI.get("DTB3", tassi))   # l'asticella come le prove 59-68
    e_ric = esame_da_sola(ric["serie"], ric["spy"], tutte_o, tassi, date(2016, 1, 1), CHIUSO_DAL)
    e_stu = esame_da_sola(stu["serie"], stu["spy"], tutte_o, tassi, date(1994, 1, 1), date(2016, 1, 1))
    e_pezzi = {nome: esame_da_sola(p["serie"], p["spy"], tutte_o, tassi, dal, al + timedelta(days=1))
               for (nome, dal, al), p in zip(PEZZI, c["pezzi"].values())}
    mi = esame_miscela(gc, ric["serie"]["costi doppi"], miscela, ric["spy"], tassi)
    corto = [
        (f"2016-2024: Sharpe oltre i contanti {sr(e_ric['go']['costi']):.2f} contro {sr(e_ric['spy_o']):.2f} dello SPY; corretto "
         f"{e_ric['ast']['sharpe_corretto']:.2f} (soglia {asticella.SOGLIA:.2f}); costi doppi {sr(e_ric['go']['costi doppi']):.2f}; "
         f"trimestri {e_ric['quota']:.0%} → {esito(e_ric['passa'])}"),
        (f"1994-2015 (da leggere): Sharpe {sr(e_stu['go']['costi']):.2f} contro {sr(e_stu['spy_o']):.2f}; corretto "
         f"{e_stu['ast']['sharpe_corretto']:.2f}; trimestri {e_stu['quota']:.0%} → {esito(e_stu['passa'])}"),
        (f"miscela: corr {mi['corr']:.2f}, nuova {mi['sr_nuova']:.2f} contro {mi['sr_miscela']:.2f}, t {mi['t_parte']:.2f}/"
         f"{mi['t_senza']:.2f}, campionamenti {mi['vinte']:.0%} → {esito(mi['entra'])}"),
        "previsione dello studio (t di Newey-West): " + ", ".join(f"{n} {x['t']:.2f}" for n, x in c["previsione"].items())]
    if finta:
        e = ric["esecuzioni"]
        print(f"PROVA LOCALE con dati finti, senza rete (FRED, CBOE e Yahoo non interrogati; {fonte_tassi}): non è il risultato, nessun "
              f"file scritto.")
        print(f"2016-2024: {int(e['dentro'].sum())} mesi dentro e {int((~e['dentro'].astype(bool)).sum())} fuori, "
              f"{len(ric['ordini']['costi'])} ordini, costi {dollari(ric['ordini']['costi']['dollari'].sum())} dollari su 100'000; VIX "
              f"della chiusura prima in {len(c['vix_prima'])} decisioni; prima decisione con {MESI_MINIMI} mesi prima "
              f"{c['prima_con_storia']}")
        print("\n".join(corto))
        return
    RISULTATI.write_text("\n".join(testo_risultati(c, e_ric, e_stu, e_pezzi, mi, tutte, fonte_tassi, spy_vuoti,
                                                   prima.get(PROVA_15))) + "\n")
    print("\n".join(corto + [f"risultati in {RISULTATI.name}"]))


if __name__ == "__main__":
    main(finta="--finta" in sys.argv)
