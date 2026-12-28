"""Tutte le strategie dallo stesso giorno, giorno per giorno, con i giorni in cui il mercato sale e quelli in cui scende.

Il proprietario, 25 dicembre 2026: «preferisco avere più dati da confrontare», e il suo dubbio: «quando il mercato sale questa strategia perde». Si parte dal 21 dicembre 2026, il
primo giorno con tutte le strategie accese. I valori vengono da `docs/state.md` salvato poco dopo la mezzanotte (la storia di git): si tengono in `equity.csv`, che si allunga e non si riscrive,
così una copia corta della storia non perde i giorni vecchi. Il mercato è la media semplice delle 100 monete più scambiate, da mezzanotte a mezzanotte UTC (candele di Gate.io, perché da
qui Binance non risponde), con il Bitcoin accanto. Solo numeri da guardare: nessuna scelta, nessuna soglia.
Dal 28 dicembre 2026, in una tabella a parte (`equity_mercato.csv`), i conti paper da 1.000 USDT sui dati del mercato vero (`bot/portafoglio/paper_come_demo.py`): partiti
insieme la mattina del 28, sono il confronto alla pari fra le strategie; il loro primo giorno va dalle 08:10 UTC alla mezzanotte.
Uso: python3 -m research.miglioramenti.confronto.confronto_giorni"""
from __future__ import annotations

import json
import re
import subprocess
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

QUI = Path(__file__).resolve().parent
RADICE = QUI.parents[2]
EQUITY, MERCATO, USCITA = QUI / "equity.csv", QUI / "mercato.csv", QUI / "CONFRONTO.md"
PRIMO = pd.Timestamp("2026-12-21")
EQUITY_MERCATO, PRIMO_MERCATO = QUI / "equity_mercato.csv", pd.Timestamp("2026-12-28")
SEZIONE_MERCATO = "## Conti paper come il demo, con i dati del mercato vero"
FINESTRA_S = 3 * 3600                          # lo stato più vicino alla mezzanotte, entro tre ore dopo
SEZIONI = [("F5", "## Paper F5 "), ("G1", "## Paper G1 "), ("G11", "## Paper G11 "), ("G1 neutra", "## Paper G1N "), ("Eventi", "## Paper N3 ed E4"),
           ("Demo 1 (G1)", "## G1 sul conto demo"), ("Demo 2 (F5 tendenza, tetto 50%)", "## F5 con la tendenza e il tetto al 50% sul secondo conto demo")]
RIGHE = [("G1 tendenza", "- G1 con la tendenza: "), ("G1 tendenza a metà", "- G1 con la tendenza a metà: "), ("F5 tendenza", "- F5 con la tendenza: "),
         ("F5 tendenza, tetto 30%", "- F5 con la tendenza e il tetto al 30%: "), ("F5 tendenza, tetto 50%", "- F5 con la tendenza e il tetto al 50%: ")]
ORDINE = ["F5", "F5 tendenza", "F5 tendenza, tetto 30%", "F5 tendenza, tetto 50%", "Demo 2 (F5 tendenza, tetto 50%)", "G1", "Demo 1 (G1)", "G1 neutra", "G1 tendenza", "G1 tendenza a metà", "G11", "Eventi"]


def leggi_stato(testo: str) -> dict:
    """I valori di ogni strategia da un `docs/state.md`."""
    num = lambda r: float(re.search(r"equity:? \**\$([\d,]+\.?\d*)", r).group(1).replace(",", ""))  # noqa: E731
    righe, out = testo.split("\n"), {}
    for nome, titolo in SEZIONI:
        for k, r in enumerate(righe):
            if r.startswith(titolo):
                e = next((x for x in righe[k + 1:k + 8] if x.startswith("- equity")), None)
                if e:
                    out[nome] = num(e)
                break
    for nome, inizio in RIGHE:
        r = next((x for x in righe if x.startswith(inizio)), None)
        if r and "equity" in r:
            out[nome] = num(r)
    return out


def leggi_mercato(testo: str) -> dict:
    """I conti paper sui dati del mercato vero (e i due gemelli sul demo) da un `docs/state.md`: {nome: valore}."""
    out, dentro = {}, False
    for r in testo.split("\n"):
        if r.startswith("## "):
            dentro = r.startswith(SEZIONE_MERCATO)
        m = re.match(r"- (.+?): .*?equity ([\d,]+\.\d+) \(", r) if dentro else None
        if m:
            out[m[1]] = float(m[2].replace(",", ""))
    return out


def aggiorna_equity(file: Path = None, primo: pd.Timestamp = PRIMO, leggi=leggi_stato, colonne: list = None) -> pd.DataFrame:
    file = file or EQUITY
    prima = pd.read_csv(file, index_col=0, parse_dates=True) if file.exists() else pd.DataFrame()
    log = subprocess.run(["git", "log", f"--since={primo:%Y-%m-%d} 00:00 +0000", "--format=%h %ct", "--", "docs/state.md"], capture_output=True, text=True, cwd=RADICE).stdout.split("\n")
    commit = sorted((int(t), h) for h, t in (x.split() for x in log if x))
    nuove = {}
    for g in pd.date_range(primo, pd.Timestamp.now("UTC").tz_localize(None).normalize()):
        if g in prima.index:
            continue
        a = int(g.timestamp())
        c = next((h for t, h in commit if a + 600 <= t <= a + FINESTRA_S), None)      # dopo le 00:10: i paper del lunedì sono partiti
        if c:
            nuove[g] = leggi(subprocess.run(["git", "show", f"{c}:docs/state.md"], capture_output=True, text=True, cwd=RADICE).stdout)
    tab = pd.concat([prima, pd.DataFrame.from_dict(nuove, orient="index")]).sort_index()
    tab = tab[[c for c in ORDINE if c in tab]] if colonne is None else tab
    if len(tab):
        tab.to_csv(file, float_format="%.2f", index_label="mezzanotte")
    return tab


def _gate(nome: str) -> pd.Series:
    for _ in range(3):
        try:
            u = f"https://api.gateio.ws/api/v4/futures/usdt/candlesticks?contract={nome}_USDT&interval=1d&from={int(PRIMO.timestamp())}"
            with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "curl/8"}), timeout=20) as r:
                k = json.loads(r.read())
            return pd.Series({pd.Timestamp(int(x["t"]), unit="s"): float(x["c"]) / float(x["o"]) - 1 for x in k}, dtype=float)
        except Exception:  # noqa: BLE001
            time.sleep(1)
    return pd.Series(dtype=float)


def aggiorna_mercato() -> pd.DataFrame:
    prima = pd.read_csv(MERCATO, index_col=0, parse_dates=True) if MERCATO.exists() else pd.DataFrame()
    from research.programma6 import seconda as sc
    pan = sc.pannello()
    vol = np.nan_to_num(np.nanmean(np.where(np.isfinite(pan["quote_volume"][-8:]), pan["quote_volume"][-8:], 0), axis=0))
    top = [pan["simboli"][i][:-4].removeprefix("1000") for i in np.argsort(-vol)[:100]]
    with ThreadPoolExecutor(6) as ex:
        serie = dict(zip(top, ex.map(_gate, top)))
    oggi = pd.Timestamp.now("UTC").tz_localize(None).normalize()
    M = pd.DataFrame({k: v for k, v in serie.items() if len(v)}).sort_index()
    M = M[M.index < oggi]                          # solo giorni finiti
    nuovo = pd.DataFrame({"Bitcoin": M["BTC"], "media": M.mean(axis=1), "in_salita": (M > 0).sum(axis=1), "monete": M.notna().sum(axis=1)})
    tab = pd.concat([prima, nuovo[~nuovo.index.isin(prima.index)]]).sort_index()
    tab.to_csv(MERCATO, float_format="%.6f", index_label="giorno")
    return tab


def aggiorna_mercato_vero() -> pd.DataFrame:
    """I conti nuovi: le mezzanotti dal 29 dicembre, con davanti la partenza (1.000 USDT ciascuno, la mattina del 28)."""
    t = aggiorna_equity(EQUITY_MERCATO, PRIMO_MERCATO + pd.Timedelta(days=1), leggi_mercato, [])
    return pd.concat([pd.DataFrame(1000.0, index=[PRIMO_MERCATO], columns=t.columns), t]) if len(t) else t


def tabelle(eq: pd.DataFrame, me: pd.DataFrame) -> tuple:
    """(rendimenti per giorno, riassunto). Il giorno g va dalla sua mezzanotte alla successiva; servono tutti e due i valori."""
    r = (eq.shift(-1) / eq - 1)[(eq.index.to_series().shift(-1) - eq.index.to_series()) == pd.Timedelta(days=1)]
    r = r[r.index.isin(me.index)]
    su = me.loc[r.index, "media"] > 0
    comp = lambda x: (1 + x).prod() - 1 if len(x) else np.nan  # noqa: E731
    s = pd.DataFrame({"totale": r.apply(comp), "giorni in guadagno": (r > 0).sum(), "mercato che sale": r[su].apply(comp), "mercato che scende": r[~su].apply(comp),
                      "giorno peggiore": r.min(), "giorno migliore": r.max()})
    return r, s, int(su.sum())


def main() -> int:
    eq, me = aggiorna_equity(), aggiorna_mercato()
    r, s, n_su = tabelle(eq, me)
    p = lambda x: "—" if pd.isna(x) else f"{100 * x:+.1f}%"  # noqa: E731
    m = me.loc[r.index]
    comp = lambda x: (1 + x).prod() - 1  # noqa: E731
    L = ["# Il confronto dallo stesso giorno (21 dicembre 2026)", "",
         f"{len(r)} giorni finiti, dal {r.index[0]:%d/%m} al {r.index[-1]:%d/%m}: il mercato è salito in {n_su} e sceso in {len(r) - n_su}. Bitcoin {p(comp(m['Bitcoin']))}, media di 100 monete {p(comp(m['media']))}. "
         "Script `confronto_giorni.py`. Pochi giorni: servono a guardare, non a decidere.", "",
         "| strategia | totale | giorni in guadagno | nei giorni in cui il mercato sale | nei giorni in cui scende | giorno peggiore | giorno migliore |", "|---|---|---|---|---|---|---|"]
    L += [f"| {k} | {p(x['totale'])} | {int(x['giorni in guadagno'])} su {len(r)} | {p(x['mercato che sale'])} | {p(x['mercato che scende'])} | {p(x['giorno peggiore'])} | {p(x['giorno migliore'])} |" for k, x in s.iterrows()]
    L += ["", "## Giorno per giorno", "", "| giorno | Bitcoin | media 100 | in salita | " + " | ".join(r.columns) + " |", "|---" * (4 + len(r.columns)) + "|"]
    L += [f"| {g:%d/%m} | {p(m.loc[g, 'Bitcoin'])} | {p(m.loc[g, 'media'])} | {int(m.loc[g, 'in_salita'])} su {int(m.loc[g, 'monete'])} | " + " | ".join(p(v) for v in x) + " |" for g, x in r.iterrows()]
    nuovi = aggiorna_mercato_vero()
    if len(nuovi) > 1:
        r2, s2, su2 = tabelle(nuovi, me)
        m2 = me.loc[r2.index]
        L += ["", "## I conti paper sui dati del mercato vero (1.000 USDT, partiti insieme la mattina del 28 dicembre)", "",
              f"{len(r2)} giorni, dal {r2.index[0]:%d/%m} (dalle 08:10 UTC) al {r2.index[-1]:%d/%m}: il mercato è salito in {su2} e sceso in {len(r2) - su2}. Bitcoin {p(comp(m2['Bitcoin']))}, "
              f"media di 100 monete {p(comp(m2['media']))}. I «gemelli» usano i dati del demo e sono partiti la notte prima: servono solo a misurare la copia.", "",
              "| strategia | totale | giorni in guadagno | ultimo giorno | giorno peggiore | giorno migliore |", "|---|---|---|---|---|---|"]
        L += [f"| {k} | {p(x['totale'])} | {int(x['giorni in guadagno'])} su {len(r2)} | {p(r2[k].iloc[-1])} | {p(x['giorno peggiore'])} | {p(x['giorno migliore'])} |" for k, x in s2.iterrows()]
    USCITA.write_text("\n".join(L) + "\n")
    print("\n".join(L[2:]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
