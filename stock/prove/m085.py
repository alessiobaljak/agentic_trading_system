"""Misura 85 — la miscela con la leva: quanto guadagnerebbe e quanto perderebbe con 1,25 e 1,5 volte il capitale (idea I85; regole:
`M085_miscela_con_la_leva.md`, scritte e committate prima del calcolo).

    python -m stock.prove.m085

È una misura, non una prova: nessun esame, nessuna serie nel conto dell'asticella, nessuna decisione sul demo. La serie della miscela con
i costi è `serie/P025_miscela.csv`; lo SPY rettificato di Yahoo e il DTB3 di FRED come la prova 54 (`p054.spy`, `p054.dtb3`). Ogni giorno
il rendimento con la leva L è L volte quello della miscela, meno il prestito su tutto (L − 1) al DTB3 del giorno prima più l'1,5% l'anno,
diviso 360, per i giorni di calendario dalla chiusura prima. Il repository è pubblico: nei risultati solo numeri nostri (rendimenti,
Sharpe, perdite, valori di un conto da 100'000), mai un prezzo.
"""
from __future__ import annotations

from datetime import UTC, date, datetime, timedelta

import numpy as np
import pandas as pd

from stock.prove.p001 import QUI, carica_serie
from stock.prove.p035 import sr
from stock.prove.p054 import contanti, dtb3, spy
from stock.prove.riesame_contanti import oltre_i_contanti

RISULTATI = QUI / "M085_risultati.md"
SERIE = "P025_miscela"
LEVE = (1.0, 1.25, 1.5)                 # la misura (1 è la miscela com'è, per controllo)
LEVE_FISSO = (1.25, 1.5, 2.0)           # da leggere accanto: il prestito al 6% fisso
LEVA_ACCANTO = 2.0                      # da leggere accanto: la leva 2 al DTB3 più l'1,5%
PIU = 0.015                             # il prestito: DTB3 del giorno prima più l'1,5% l'anno
FISSO = 0.06                            # accanto: il prestito al 6% fisso
CAPITALE = 100_000.0
ANNI_A_PARTE = (2020, 2022)
SLIT = 2e-4                             # lo slittamento della prova 54: solo per la stima, da leggere, del ribilanciamento della leva
GIORNI_ANNO = 365.25

AMBIGUITA = [
    "* **Il primo giorno.** Il prestito si paga anche sul primo rendimento della serie (dalla chiusura di borsa prima, presa dal "
    "calendario dello SPY di Yahoo): «ogni giorno su tutto (L − 1)», a sfavore.",
    "* **La chiusura prima** è il giorno prima nella serie della miscela (controllato: sono gli stessi giorni di borsa dello SPY di "
    "Yahoo). Il DTB3 «del giorno prima» è l'ultimo pubblicato con data prima del giorno (come `p054.contanti`).",
    "* **Il 6% fisso** si divide per 360 come il tasso della regola principale (con 365 costerebbe meno: a sfavore).",
    "* **La perdita massima** si conta partendo dai 100'000 iniziali (il capitale del primo giorno è il primo picco: un primo giorno in "
    "perdita conta). **Quanto è durata**: dal picco al primo giorno in cui il conto torna al picco, non al punto più basso (la lettura "
    "più lunga); se non torna, fino all'ultimo giorno, e si dice.",
    "* **L'anno peggiore** si cerca fra tutti gli anni di calendario della serie, compreso il 2016 (solo novembre e dicembre); gli anni in "
    "cui batte lo SPY si contano su tutti e 9 gli anni, 2016 compreso (l'elenco anno per anno è sotto). Il mese peggiore è il mese di "
    "calendario. Il 2020 e il 2022: il guadagno dell'anno e la perdita massima dentro l'anno, dal valore alla chiusura dell'anno prima.",
    "* **Il guadagno all'anno** è composto sui giorni di calendario (365,25) dalla chiusura prima del primo giorno all'ultimo giorno. "
    "**La volatilità** è la deviazione dei rendimenti giornalieri per √252.",
    "* **Lo Sharpe oltre i contanti**: la serie meno i contanti dello stesso giorno (`riesame_contanti.oltre_i_contanti`, il DTB3 del "
    "giorno prima /360, il primo giorno com'è), Sharpe annuo come la prova 35; lo stesso per lo SPY. I contanti della miscela restano a "
    "zero, come scritto nelle regole (a sfavore).",
    "* **La leva costante ogni giorno** («L volte il rendimento della miscela» ogni giorno) vorrebbe dire ritoccare la posizione ogni "
    "giorno; quei costi non sono nella regola e non sono nella tabella (a favore della leva): sotto ce n'è una stima da leggere.",
]


# --- senza rete -------------------------------------------------------------------------------------------------------------------
def giorni_di_calendario(calendario: list[date]) -> pd.Series:
    """Per ogni giorno di borsa dopo il primo, i giorni di calendario dalla chiusura prima."""
    return pd.Series({calendario[k]: (calendario[k] - calendario[k - 1]).days for k in range(1, len(calendario))}, dtype=float)


def tasso_del_prestito(calendario: list[date], tassi: pd.Series, piu: float = PIU) -> pd.Series:
    """Il costo di ogni giorno di borsa dopo il primo per un dollaro preso in prestito: il DTB3 del giorno prima più `piu` l'anno,
    diviso 360, per i giorni di calendario dalla chiusura prima (`p054.contanti` più lo spread)."""
    return contanti(calendario, tassi) + piu / 360 * giorni_di_calendario(calendario)


def tasso_fisso(calendario: list[date], annuo: float = FISSO) -> pd.Series:
    """Il costo di ogni giorno di borsa dopo il primo per un dollaro preso in prestito a un tasso fisso, diviso 360."""
    return annuo / 360 * giorni_di_calendario(calendario)


def con_la_leva(g: pd.Series, leva: float, prestito: pd.Series) -> pd.Series:
    """Il rendimento di ogni giorno con la leva: `leva` volte `g` meno il prestito su tutto (leva − 1), ogni giorno, anche quando la
    miscela non è investita. Con la leva 1 la serie com'è."""
    if leva == 1:
        return g.copy()
    p = prestito.reindex(g.index)
    if p.isna().any():
        raise ValueError(f"manca il costo del prestito per {int(p.isna().sum())} giorni (il primo: {p[p.isna()].index[0]})")
    return leva * g - (leva - 1) * p


def valori(g: pd.Series, inizio: date) -> pd.Series:
    """Il valore del conto, 1 alla chiusura `inizio` (prima del primo rendimento)."""
    return pd.concat([pd.Series([1.0], index=[inizio]), (1 + g).cumprod()])


def perdita_massima(g: pd.Series, inizio: date) -> dict:
    """La perdita massima dal picco (il capitale iniziale è il primo picco), il picco, il punto più basso, il ritorno al picco (None se
    non torna) e la durata in giorni di borsa dal picco al ritorno (o all'ultimo giorno)."""
    v = valori(g, inizio)
    x, d = v.to_numpy(), list(v.index)
    sotto = x / np.maximum.accumulate(x) - 1
    f = int(np.argmin(sotto))
    if sotto[f] >= 0:
        return {"dd": 0.0, "picco": None, "fondo": None, "recupero": None, "giorni": 0}
    p = int(np.argmax(x[: f + 1]))
    dopo = np.nonzero(x[f:] >= x[p])[0]
    r = f + int(dopo[0]) if len(dopo) else None
    return {"dd": float(sotto[f]), "picco": d[p], "fondo": d[f], "recupero": d[r] if r is not None else None,
            "giorni": (r if r is not None else len(x) - 1) - p}


def piu_lungo_sotto(g: pd.Series, inizio: date) -> dict:
    """Il periodo più lungo sotto il picco: dal picco al ritorno (o all'ultimo giorno), in giorni di borsa."""
    v = valori(g, inizio)
    x, d = v.to_numpy(), list(v.index)
    meglio = {"giorni": 0, "picco": None, "recupero": None}
    p = 0
    for k in range(1, len(x)):
        if x[k] >= x[p]:
            if k - p > meglio["giorni"] and k - p > 1:
                meglio = {"giorni": k - p, "picco": d[p], "recupero": d[k]}
            p = k
    if len(x) - 1 - p > meglio["giorni"]:
        meglio = {"giorni": len(x) - 1 - p, "picco": d[p], "recupero": None}
    return meglio


def per_anno(g: pd.Series) -> pd.Series:
    return (1 + g).groupby([x.year for x in g.index]).prod() - 1


def per_mese(g: pd.Series) -> pd.Series:
    return (1 + g).groupby([f"{x.year}-{x.month:02d}" for x in g.index]).prod() - 1


def misure(g: pd.Series, spy_r: pd.Series | None, tassi: pd.Series, inizio: date) -> dict:
    """Tutte le misure della regola per una serie: con `spy_r` None non si contano gli anni in cui batte lo SPY (è lo SPY)."""
    tot = float((1 + g).prod() - 1)
    anni, mesi = per_anno(g), per_mese(g)
    giorni = list(g.index)
    a_parte = {}
    for a in ANNI_A_PARTE:
        dentro = g[[x.year == a for x in giorni]]
        if len(dentro):
            k = giorni.index(dentro.index[0])
            a_parte[a] = (float(anni[a]), perdita_massima(dentro, giorni[k - 1] if k else inizio))
    batte = None
    if spy_r is not None:
        s = per_anno(spy_r).reindex(anni.index)
        batte = (int((anni > s).sum()), len(anni))
    return {"tot": tot, "anno": (1 + tot) ** (GIORNI_ANNO / (giorni[-1] - inizio).days) - 1,
            "vol": float(g.std(ddof=1) * np.sqrt(252)), "sr": float(sr(oltre_i_contanti(g, tassi))),
            "pm": perdita_massima(g, inizio), "sotto": piu_lungo_sotto(g, inizio),
            "anno_peggiore": (int(anni.idxmin()), float(anni.min())), "mese_peggiore": (str(mesi.idxmin()), float(mesi.min())),
            "batte": batte, "a_parte": a_parte, "finale": CAPITALE * (1 + tot), "anni": anni}


def ribilanciamento(g: pd.Series, leva: float, slit: float = SLIT) -> float:
    """Stima, da leggere, del costo all'anno di tenere la leva costante ogni giorno: dopo un giorno con rendimento r la posizione va
    ritoccata di circa L·(L − 1)·|r| del conto, a `slit` per dollaro scambiato. Non è nella regola."""
    return float((leva * (leva - 1) * g.abs() * slit).sum() / (len(g) / 252))


def _durata(pm: dict) -> str:
    if pm["picco"] is None:
        return "nessuna"
    fine = f"fino al {pm['recupero']}" if pm["recupero"] is not None else "non tornata al picco alla fine"
    return f"{pm['giorni']} giorni di borsa (dal {pm['picco']}, {fine})"


def _leva(x: float) -> str:
    return f"{x:g}".replace(".", ",")


def tabella(colonne: dict[str, dict]) -> list[str]:
    nomi = list(colonne)
    c = list(colonne.values())

    def riga(titolo, f):
        return f"| {titolo} | " + " | ".join(f(x) for x in c) + " |"
    righe = [
        "| | " + " | ".join(nomi) + " |", "|---|" + "---|" * len(nomi),
        riga("Guadagno totale", lambda x: f"{x['tot']:+.1%}"),
        riga("Guadagno all'anno", lambda x: f"{x['anno']:+.2%}"),
        riga("Volatilità all'anno", lambda x: f"{x['vol']:.1%}"),
        riga("**Sharpe oltre i contanti**", lambda x: f"**{x['sr']:.2f}**"),
        riga("**Perdita massima dal picco**", lambda x: f"**{x['pm']['dd']:.1%}**"),
        riga("Quanto è durata", lambda x: _durata(x["pm"])),
        riga("Il periodo più lungo sotto il picco", lambda x: _durata(x["sotto"])),
        riga("Anno peggiore", lambda x: f"{x['anno_peggiore'][1]:+.1%} ({x['anno_peggiore'][0]})"),
        riga("Mese peggiore", lambda x: f"{x['mese_peggiore'][1]:+.1%} ({x['mese_peggiore'][0]})"),
        riga("Anni in cui batte lo SPY", lambda x: f"{x['batte'][0]} su {x['batte'][1]}" if x["batte"] else "—"),
    ]
    for a in ANNI_A_PARTE:
        righe.append(riga(f"{a}: guadagno dell'anno", lambda x, a=a: f"{x['a_parte'][a][0]:+.1%}" if a in x["a_parte"] else "—"))
        righe.append(riga(f"{a}: perdita massima dentro l'anno",
                          lambda x, a=a: f"{x['a_parte'][a][1]['dd']:.1%}" if a in x["a_parte"] else "—"))
    righe.append(riga("**Valore finale di 100'000 dollari**", lambda x: f"**{x['finale']:,.0f}**".replace(",", "'")))
    return righe


def calcola(m: pd.Series, chiusure_spy: pd.Series, tassi: pd.Series) -> dict:
    """Il conto intero, senza rete: `m` i rendimenti della miscela, `chiusure_spy` lo SPY rettificato (con almeno un giorno prima del
    primo rendimento), `tassi` il DTB3."""
    m = m.dropna().sort_index()
    prima = [x for x in chiusure_spy.index if x < m.index.min()]
    if not prima:
        raise ValueError("lo SPY non ha la chiusura prima del primo giorno della miscela")
    inizio = max(prima)
    cal = [inizio] + list(m.index)
    nel_periodo = {x for x in chiusure_spy.index if inizio <= x <= m.index.max()}
    mancano = sorted(set(cal) - set(chiusure_spy.index))
    if mancano:
        raise ValueError(f"lo SPY non ha {len(mancano)} giorni della miscela (il primo: {mancano[0]})")
    in_piu = sorted(nel_periodo - set(cal))
    x = chiusure_spy.reindex(cal).to_numpy(float)
    spy_r = pd.Series(x[1:] / x[:-1] - 1, index=pd.Index(m.index))
    prestito, fisso = tasso_del_prestito(cal, tassi), tasso_fisso(cal)
    principali = {f"L = {_leva(L)}": con_la_leva(m, L, prestito) for L in LEVE}
    accanto = {f"L = {_leva(LEVA_ACCANTO)}, DTB3 + 1,5%": con_la_leva(m, LEVA_ACCANTO, prestito),
               **{f"L = {_leva(L)}, 6% fisso": con_la_leva(m, L, fisso) for L in LEVE_FISSO}}
    anni_cal = (m.index.max() - inizio).days / GIORNI_ANNO
    return {
        "inizio": inizio, "dal": m.index.min(), "al": m.index.max(), "giorni": len(m), "in_piu_spy": in_piu,
        "principali": {k: misure(v, spy_r, tassi, inizio) for k, v in principali.items()},
        "accanto": {k: misure(v, spy_r, tassi, inizio) for k, v in accanto.items()},
        "spy": misure(spy_r, None, tassi, inizio),
        "uguale": float((principali[f"L = {_leva(1.0)}"] - m).abs().max()),
        "sr_grezzo": float(sr(m)), "sr_grezzo_spy": float(sr(spy_r)),
        "prestito_anno": float(prestito.sum() / anni_cal), "dtb3_anno": float(contanti(cal, tassi).sum() / anni_cal),
        "fisso_anno": float(fisso.sum() / anni_cal),
        "ribilanciamento": {L: ribilanciamento(m, L) for L in (1.25, 1.5, 2.0)},
        "zero": float((m == 0).mean()),
    }


def testo(c: dict, fonte: str = "") -> list[str]:
    colonne = {**c["principali"], "Tenere lo SPY": c["spy"]}
    acc = {**c["accanto"], "Tenere lo SPY": c["spy"]}
    nomi_anni = list(c["principali"]) + list(c["accanto"])
    tutte = {**c["principali"], **c["accanto"]}
    anni = sorted(c["spy"]["anni"].index)
    righe_anni = ["| Anno | " + " | ".join(nomi_anni) + " | Tenere lo SPY |", "|---|" + "---|" * (len(nomi_anni) + 1)]
    for a in anni:
        nome = f"{a} (da novembre)" if a == c["dal"].year and c["dal"].month > 1 else str(a)
        righe_anni.append(f"| {nome} | " + " | ".join(f"{tutte[k]['anni'][a]:+.1%}" for k in nomi_anni)
                          + f" | {c['spy']['anni'][a]:+.1%} |")
    rib = ", ".join(f"L = {_leva(L)} circa {v:.2%}" for L, v in c["ribilanciamento"].items())
    return [
        "# Misura 85 — la miscela con la leva: risultati", "",
        f"Calcolato da `python -m stock.prove.m085` il {datetime.now(UTC):%Y-%m-%d %H:%M} UTC con le regole di "
        f"`M085_miscela_con_la_leva.md` (committate prima). La serie `serie/P025_miscela.csv` (con i costi, contanti a zero) dal "
        f"{c['dal']} al {c['al']} ({c['giorni']} giorni di borsa; la chiusura prima è del {c['inizio']}); lo SPY rettificato di Yahoo "
        f"sugli stessi giorni{fonte}. Prestito: DTB3 del giorno prima più l'1,5% l'anno, diviso 360, per i giorni di calendario dalla "
        f"chiusura prima, ogni giorno su tutto (L − 1). È una misura: nessun esame, nessuna serie nel conto, nessuna decisione.", "",
        f"* Il prestito al DTB3 più l'1,5% è costato in media il **{c['prestito_anno']:.2%} l'anno** per dollaro preso in prestito (il "
        f"DTB3 da solo {c['dtb3_anno']:.2%}); al 6% fisso il {c['fisso_anno']:.2%} (il 6% diviso 360 per i giorni di calendario).",
        f"* Giorni con la miscela a rendimento esattamente zero (tutta in contanti): {c['zero']:.1%}. Il prestito su tutto (L − 1) si "
        "paga ogni giorno anche quando solo una parte della miscela è investita.", "",
        "## La misura (L = 1 è la miscela com'è)", "", *tabella(colonne), "",
        "## Da leggere accanto: la leva 2 e il prestito al 6% fisso", "", *tabella(acc), "",
        "## Anno per anno", "", *righe_anni, "",
        "## Controlli", "",
        f"* L = 1 è la serie della prova 25: differenza massima giorno per giorno {c['uguale']:.1e}. Lo Sharpe senza togliere i "
        f"contanti (come la prova 25) è {c['sr_grezzo']:.2f}, lo SPY {c['sr_grezzo_spy']:.2f} (prova 25: 1,08 e 0,89; la prova 25 "
        f"usava lo SPY di Alpaca, qui quello di Yahoo: guadagno totale dello SPY {c['spy']['tot']:+.1%} contro +219,0%).",
        "* Giorni di borsa dello SPY di Yahoo che non sono nella serie della miscela: "
        + (", ".join(str(x) for x in c["in_piu_spy"]) if c["in_piu_spy"] else "nessuno") + ".",
        f"* Da leggere, fuori dalla regola: tenere la leva costante ogni giorno chiederebbe di ritoccare la posizione di circa "
        f"L·(L − 1)·|rendimento| del conto al giorno; a 2 punti base per dollaro (lo slittamento della prova 54) costerebbe {rib} "
        f"l'anno, che la tabella non toglie.", "",
        "## Le scelte dove la regola lascia spazio (la lettura più a sfavore della leva)", "", *AMBIGUITA, "",
        "Nessuna decisione qui: la scelta della leva e del capitale del demo è del proprietario (e ogni cambio al demo passa dal revisore).",
    ]


# --- con la rete -------------------------------------------------------------------------------------------------------------------
def main() -> None:
    m = carica_serie()[SERIE]
    dal, al = m.index.min(), m.index.max()
    ch = spy(str(dal - timedelta(days=20)), str(al))
    ch = ch[ch.index <= al]
    tassi = dtb3()
    if tassi.empty or tassi.index.min() >= dal or tassi.index.max() < al - timedelta(days=10):
        raise SystemExit("misura 85 fermata: il DTB3 di FRED non copre il periodo della miscela")
    c = calcola(m, ch, tassi)
    fonte = f"; il DTB3 di FRED (dal {tassi.index.min()} al {tassi.index.max()})"
    righe = testo(c, fonte)
    RISULTATI.write_text("\n".join(righe) + "\n")
    print("\n".join(tabella({**c["principali"], "Tenere lo SPY": c["spy"]})))
    print(f"Scritto {RISULTATI.relative_to(QUI.parent.parent)}")


if __name__ == "__main__":
    main()
