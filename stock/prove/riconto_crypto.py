"""Il riconto con il conto delle crypto di tutte le prove delle azioni che hanno una serie salvata (`stock/prove/serie/`).

Decisione del proprietario dell'8 dicembre 2026 (`stock/METODO.md`, sezione 1, paragrafo «Il conto delle crypto decide anche qui»): lo
Sharpe corretto delle azioni si conta come nelle crypto, con la dispersione simmetrica (fuori dalla varianza i gruppi con il t sotto −3 e
sopra +3, che restano nel numero dei gruppi) e la probabilità sui giorni efficaci di Newey e West a 20 giorni di borsa; soglia 0,80. Le
prove già fatte si ricontano tutte; una che ora passasse l'esame intero va dal revisore separato prima del demo.

Il conto è quello del banco di prova (`stock/prove/banco.py`, `come_le_crypto`, importata e non riscritta) sulle serie del conto
dell'asticella preparate come il banco le prepara (`p070.esami`): tutte le serie salvate (le «_miscela» comprese, ognuna una prova),
passate oltre i contanti con il tasso dei buoni del Tesoro (DTB3 di FRED, `riesame_contanti.oltre_i_contanti` attraverso `p059.oltre`),
gruppi con la correlazione 0,5. Accanto, per ogni serie, la regola delle azioni (gli stessi gruppi e la stessa varianza simmetrica, i
ritardi di Newey e West 4·(n/100)^(2/9)) e lo Sharpe corretto di prima (`asticella.sharpe_corretto`, quello dell'esame fino all'8
dicembre).

**Una differenza dal banco, voluta**: i giorni dal 2 gennaio 2025 (il periodo chiuso) si tagliano appena letti, nelle serie e nel DTB3.
Le 10 serie «_chiuso» (tutte dal 2 gennaio 2025) restano vuote ed escono dal conto; il banco le contava (con i giorni del periodo chiuso).
Il loro peso si legge accanto: la soglia con i gruppi di qui e con 10 gruppi in più.

Nessun prezzo: le serie sono i rendimenti delle nostre prove; il DTB3 si scarica da FRED nella cache fuori dal repository
(`STOCK_DATI_DIR`, `fred/DTB3_fino_2024.csv`, già tagliato al 31 dicembre 2024). Uso: `python -m stock.prove.riconto_crypto` (scrive
`stock/prove/RICONTO_CRYPTO.md` e stampa al massimo 20 righe).
"""
from __future__ import annotations

import argparse
import io
import math
import re
from collections.abc import Mapping, Sequence
from datetime import UTC, date, datetime
from pathlib import Path

import pandas as pd
from scipy import stats

from stock.dati import archivio
from stock.prove.banco import RITARDI_SETTIMANE, come_le_crypto
from stock.prove.p001 import QUI, carica_serie
from stock.prove.p035 import sr
from stock.prove.p054 import DTB3
from stock.prove.p059 import oltre
from stock.simulatore import asticella

CHIUSO_DAL = date(2025, 1, 1)            # mai i giorni dal 2 gennaio 2025 (il primo giorno di borsa del periodo chiuso)
RHO = 0.5                                # la correlazione dei gruppi, come il banco
SOGLIA = asticella.SOGLIA                # 0,80
IN_PIU = 10                              # le serie «_chiuso» che il banco contava e qui escono: la lettura accanto della soglia
FILE_CACHE = Path("fred") / "DTB3_fino_2024.csv"
RAPPORTO = QUI / "RICONTO_CRYPTO.md"


# --- i dati --------------------------------------------------------------------------------------------------------------------------
def taglia(serie: pd.Series) -> pd.Series:
    """Solo i giorni prima del 2 gennaio 2025, senza i vuoti."""
    x = serie.dropna()
    return x[[d < CHIUSO_DAL for d in x.index]]


def serie_tagliate(tutte: Mapping[str, pd.Series] | None = None) -> tuple[dict[str, pd.Series], list[str], int]:
    """Tutte le serie salvate (`p001.carica_serie`), tagliate appena lette; le serie rimaste vuote escono (i nomi) e si contano i giorni
    tolti."""
    tutte = carica_serie() if tutte is None else tutte
    out, vuote, tolti = {}, [], 0
    for k, v in tutte.items():
        x = taglia(v)
        tolti += int(v.dropna().shape[0] - x.shape[0])
        if x.empty:
            vuote.append(k)
        else:
            out[k] = x
    return out, vuote, tolti


def leggi_dtb3(testo: str) -> pd.Series:
    """Il CSV di FRED (data, tasso in punti percentuali), senza i vuoti, tagliato prima del 2025 (come `p054.dtb3`)."""
    d = pd.read_csv(io.StringIO(testo))
    d = d.iloc[:, :2]
    d.columns = ["giorno", "tasso"]
    t = pd.Series(pd.to_numeric(d["tasso"], errors="coerce").to_numpy(float),
                  index=pd.Index(pd.to_datetime(d["giorno"]).dt.date)).dropna().sort_index()
    return t[[g < CHIUSO_DAL for g in t.index]]


def tassi(cartella: str | Path | None = None) -> tuple[pd.Series, str]:
    """Il DTB3 fino al 31 dicembre 2024: dalla cache fuori dal repository o, se manca, da FRED (con l'intestazione che FRED accetta,
    `sloos.INTESTAZIONI_FRED`) e poi nella cache, già tagliato. Senza DTB3 che copra il 2015-2024 ci si ferma."""
    f = archivio.cartella_dati(cartella) / FILE_CACHE
    if f.exists():
        t, fonte = leggi_dtb3(f.read_text()), f"DTB3 di FRED dalla cache ({FILE_CACHE})"
    else:
        import requests

        from stock.dati.sloos import INTESTAZIONI_FRED
        try:
            r = requests.get(DTB3, headers=INTESTAZIONI_FRED, timeout=120)
            r.raise_for_status()
        except Exception as e:                       # qualsiasi errore della rete: ci si ferma
            raise SystemExit(f"riconto fermato: il DTB3 di FRED non è disponibile ({type(e).__name__}: {str(e)[:150]})") from e
        t = leggi_dtb3(r.text)
        f.parent.mkdir(parents=True, exist_ok=True)
        t.rename("tasso").rename_axis("giorno").to_csv(f)
        fonte = f"DTB3 di FRED scaricato il {datetime.now(UTC):%Y-%m-%d}"
    if t.empty or t.index.min() > date(2015, 10, 1) or t.index.max() < date(2024, 12, 20):
        raise SystemExit("riconto fermato: il DTB3 non copre il 2015-2024")
    return t, f"{fonte}, dal {t.index.min()} al {t.index.max()}"


# --- il conto -------------------------------------------------------------------------------------------------------------------------
def prova_di(nome: str) -> str:
    """La prova di una serie dal nome del file: «P061_M_SPY_miscela» → «61»; «P067b_…» → «67b»; «BANCO_I118» → «banco I118»."""
    m = re.match(r"^P(\d{3})([a-z]?)_", nome)
    if m:
        return f"{int(m.group(1))}{m.group(2)}"
    m = re.match(r"^BANCO_(I\d+)", nome)
    return f"banco {m.group(1)}" if m else "—"


def file_dei_risultati(nome: str) -> str:
    """Il file dei risultati della prova della serie (per le condizioni dell'esame da guardare a mano)."""
    m = re.match(r"^P(\d{3}[a-z]?)_", nome)
    if m:
        return f"stock/prove/P{m.group(1)}_risultati.md"
    m = re.match(r"^BANCO_(I\d+)", nome)
    return f"stock/prove/banco/{m.group(1)}_risultati.md" if m else "—"


def riconta(tutte_o: Mapping[str, pd.Series], rho: float = RHO) -> pd.DataFrame:
    """Per ogni serie (già oltre i contanti) il conto nuovo (`come_le_crypto`), accanto la regola delle azioni e lo Sharpe corretto di
    prima, tutti sullo stesso insieme di serie."""
    righe = []
    for nome, x in tutte_o.items():
        cr = come_le_crypto(x, tutte_o, rho)
        prima = asticella.sharpe_corretto(x, dict(tutte_o), rho)
        n20, naz = cr["conti"]["20 giorni"], cr["conti"]["regola delle azioni"]
        righe.append({
            "serie": nome, "prova": prova_di(nome), "giorni": cr["giorni"], "sharpe_annuo": sr(x),
            "t_semplice": asticella.sharpe(x) * math.sqrt(cr["giorni"]),
            "prob_prima": prima["sharpe_corretto"], "prob_azioni": naz["probabilita"], "ritardi_azioni": naz["ritardi"],
            "prob_20": n20["probabilita"], "t_robusto_20": n20["t"], "efficaci_20": n20["giorni_efficaci"],
            "rapporto_20": n20["rapporto"], "passerebbe_crypto": n20["passerebbe"],
            "gruppi": cr["gruppi"], "in_v": cr["in_v"], "fuori_perdenti": cr["fuori_perdenti"],
            "fuori_vincenti": cr["fuori_vincenti"], "varianza": cr["varianza"], "soglia_giornaliera": cr["soglia_giornaliera"],
            "gruppi_perdenti_prima": prima["gruppi_perdenti"], "varianza_prima": prima["varianza"],
            "soglia_prima": prima["soglia_giornaliera"]})
    d = pd.DataFrame(righe)
    return d.sort_values(["prob_20", "t_robusto_20"], ascending=False, kind="mergesort").reset_index(drop=True)


def sharpe_che_serve(r: pd.Series, p: float = SOGLIA) -> float:
    """Lo Sharpe annuo con cui la serie `r` (una riga di `riconta`) arriverebbe alla probabilità `p` sui suoi giorni efficaci con 20
    giorni, con i rendimenti normali (asimmetria 0, curtosi 3: il denominatore della formula circa 1). Una lettura, non un conto."""
    return (float(r["soglia_giornaliera"]) + float(stats.norm.ppf(p)) / math.sqrt(int(r["efficaci_20"]) - 1)) * math.sqrt(252)


def soglia_con_in_piu(d: pd.DataFrame, in_piu: int = IN_PIU) -> tuple[float, float]:
    """Lo Sharpe annuo del migliore fra prove senza vantaggio con i gruppi di qui e con `in_piu` gruppi in più (stessa varianza): il peso
    delle serie del periodo chiuso che il banco contava."""
    g, v = int(d["gruppi"].iloc[0]), float(d["varianza"].iloc[0])
    return (asticella.soglia_per_caso(g, v) * math.sqrt(252), asticella.soglia_per_caso(g + in_piu, v) * math.sqrt(252))


# --- il rapporto ---------------------------------------------------------------------------------------------------------------------
# Le altre condizioni dell'esame delle serie sopra 0,80 con il conto nuovo, lette a mano nei file dei risultati e nel registro
# (`stock/REGISTRO.md`) dopo il primo calcolo: serie → testo con la fonte. Non sono calcolate qui.
ALTRE_CONDIZIONI: dict[str, str] = {}


def virgola(x: float, cifre: int = 2) -> str:
    return f"{x:.{cifre}f}".replace(".", ",").replace("-", "−")


def tabella(d: pd.DataFrame) -> list[str]:
    out = [("| # | serie | prova | giorni | Sharpe annuo oltre i contanti | probabilità di prima | regola delle azioni (ritardi) | "
            "**probabilità nuova (20 giorni)** | t robusto (20 giorni) |"),
           "|---:|---|---|---:|---:|---:|---:|---:|---:|"]
    for i, r in d.iterrows():
        segno = " (sopra)" if r.prob_20 >= SOGLIA else ""
        out.append(f"| {i + 1} | `{r.serie}` | {r.prova} | {r.giorni} | {virgola(r.sharpe_annuo)} | {virgola(r.prob_prima)} | "
                   f"{virgola(r.prob_azioni)} ({r.ritardi_azioni}) | **{virgola(r.prob_20)}**{segno} | {virgola(r.t_robusto_20)} |")
    return out


def testo(d: pd.DataFrame, n_lette: int, vuote: Sequence[str], tolti: int, fonte: str) -> list[str]:
    sopra = d[d.prob_20 >= SOGLIA]
    sopra_az = d[d.prob_azioni >= SOGLIA]
    sopra_prima = d[d.prob_prima >= SOGLIA]
    r0 = d.iloc[0]
    s_qui, s_piu = soglia_con_in_piu(d)
    nomi = ", ".join(f"`{s}` ({virgola(p)}, t robusto {virgola(t)})" for s, p, t in zip(sopra.serie, sopra.prob_20, sopra.t_robusto_20))
    cresce, scende = int((d.prob_20 > d.prob_prima + 1e-12).sum()), int((d.prob_20 < d.prob_prima - 1e-12).sum())
    if int(r0.fuori_vincenti) == 0:
        perche = ("nessun gruppo ha il t sopra +3, quindi la varianza e la soglia sono quelle di prima: la differenza viene solo dai giorni "
                  "efficaci (sale con il rapporto sopra 1, quando i giorni vicini si compensano; scende sotto 1, quando si somigliano)")
    else:
        perche = ("la varianza simmetrica toglie anche i gruppi che vincono (la soglia scende); i giorni efficaci alzano o abbassano "
                  "secondo il rapporto")
    righe = [
        "# Il riconto delle prove delle azioni con il conto delle crypto", "",
        (f"Calcolato da `python -m stock.prove.riconto_crypto` il {datetime.now(UTC):%Y-%m-%d %H:%M} UTC. Decisione del proprietario "
         "dell'8 dicembre 2026 (`stock/METODO.md`, sezione 1, «Il conto delle crypto decide anche qui»): lo Sharpe corretto si conta "
         "come nelle crypto (dispersione simmetrica: fuori dalla varianza i gruppi con il t sotto −3 e sopra +3, che restano nel numero "
         f"dei gruppi; probabilità sui giorni efficaci di Newey e West a {RITARDI_SETTIMANE} giorni di borsa); soglia "
         f"{virgola(SOGLIA)}. Il conto è `banco.come_le_crypto`, importata. **Da leggere: non è un giudizio.** Una prova che passasse "
         "l'esame intero va dal revisore separato prima di ogni passo."), "",
        "## In breve", "",
        (f"* **Serie ricontate: {len(d)}** (lette {n_lette} in `stock/prove/serie/`; uscite {len(vuote)} perché tutte nel periodo "
         f"chiuso: {', '.join(f'`{v}`' for v in vuote) or 'nessuna'}; giorni dal 2 gennaio 2025 tagliati appena letti: {tolti})."),
        (f"* **Sopra {virgola(SOGLIA)} con il conto nuovo (20 giorni): {len(sopra)}**" + (f": {nomi}." if len(sopra) else ".")),
        (f"* Accanto: sopra {virgola(SOGLIA)} con la regola delle azioni (stessa varianza simmetrica, ritardi 4·(n/100)^(2/9)) "
         f"{len(sopra_az)}" + (f" ({', '.join(f'`{s}`' for s in sopra_az.serie)})" if len(sopra_az) else "") +
         f"; con lo Sharpe corretto di prima {len(sopra_prima)}" +
         (f" ({', '.join(f'`{s}`' for s in sopra_prima.serie)})" if len(sopra_prima) else "") + "."),
        (f"* La probabilità nuova è più alta di quella di prima in {cresce} serie su {len(d)} e più bassa in {scende}: {perche}. "
         f"Il cambio più grande: {virgola(float((d.prob_20 - d.prob_prima).abs().max()), 3)}."),
        (f"* **Quanto manca**: la più alta è `{r0.serie}` (prova {r0.prova}) con {virgola(r0.prob_20)}, Sharpe annuo "
         f"{virgola(r0.sharpe_annuo)} oltre i contanti su {r0.giorni} giorni; per 0,80 sui suoi {int(r0.efficaci_20)} giorni efficaci "
         f"servirebbe uno Sharpe annuo di circa {virgola(sharpe_che_serve(r0))} (con i rendimenti normali; il migliore fra "
         f"{int(r0.gruppi)} gruppi di prove senza vantaggio ha {virgola(r0.soglia_giornaliera * math.sqrt(252))})."),
        "",
        "## Il conto", "",
        (f"* **Le serie**: tutte quelle salvate (`p001.carica_serie`), le «_miscela» comprese (ognuna una prova, come nel banco), "
         f"passate oltre i contanti con `p059.oltre` (il rendimento dei contanti dello stesso giorno, `riesame_contanti.oltre_i_contanti`) "
         f"con il {fonte}."),
        (f"* **I gruppi** (`asticella.gruppi`, correlazione {virgola(RHO, 1)}): {int(r0.gruppi)}; con il conto nuovo nella varianza "
         f"{int(r0.in_v)}, fuori {int(r0.fuori_perdenti)} con il t sotto −3 e {int(r0.fuori_vincenti)} con il t sopra +3; varianza "
         f"{r0.varianza:.3e} (prima: fuori solo i {int(r0.gruppi_perdenti_prima)} gruppi sotto −3, varianza {r0.varianza_prima:.3e}). "
         f"Sharpe annuo del migliore fra prove senza vantaggio: {virgola(r0.soglia_giornaliera * math.sqrt(252))} con il conto nuovo, "
         f"{virgola(r0.soglia_prima * math.sqrt(252))} con quello di prima."),
        (f"* **La differenza dal banco**: il banco contava anche le {len(vuote)} serie «_chiuso» con i giorni del periodo chiuso; qui "
         f"escono (mai i giorni dal 2 gennaio 2025). Con {IN_PIU} gruppi in più e la stessa varianza la soglia annua passerebbe da "
         f"{virgola(s_qui)} a {virgola(s_piu)} (lettura accanto, non calcolata nelle probabilità)."),
        ("* **Le colonne**: «giorni» quelli della serie prima del 2025; «Sharpe annuo» oltre i contanti (`p035.sr`); «probabilità di "
         "prima» lo Sharpe corretto dell'esame fino all'8 dicembre (`asticella.sharpe_corretto`), sulle serie di oggi (nei file dei "
         "risultati c'è quello del giorno della prova, con meno serie nel conto); «regola delle azioni» il conto nuovo "
         "con i ritardi di Newey e West della regola delle azioni; «probabilità nuova» con 20 giorni; «t robusto» lo Sharpe giornaliero "
         "per la radice dei giorni efficaci (20 giorni). «(sopra)» = probabilità nuova ≥ 0,80. Ordinate dalla probabilità nuova più "
         "alta."),
        "",
        "## Le altre condizioni dell'esame delle serie sopra 0,80", "",
    ]
    if len(sopra) == 0:
        righe.append("Nessuna serie sopra 0,80 con il conto nuovo: niente da guardare.")
    for s in sopra.serie:
        righe.append(f"* `{s}` (prova {prova_di(s)}, `{file_dei_risultati(s)}`): "
                     + ALTRE_CONDIZIONI.get(s, "**da guardare a mano** (non ancora scritto)."))
    righe += ["", "## Tutte le serie", "", *tabella(d), ""]
    return righe


def main(argv: Sequence[str] | None = None) -> pd.DataFrame:
    a = argparse.ArgumentParser(prog="python -m stock.prove.riconto_crypto", description=__doc__.splitlines()[0])
    a.add_argument("--senza-file", action="store_true", help="non scrive RICONTO_CRYPTO.md (stampa soltanto)")
    args = a.parse_args(argv)
    tutte = carica_serie()
    tagliate, vuote, tolti = serie_tagliate(tutte)
    t, fonte = tassi()
    tutte_o = oltre(tagliate, t)
    d = riconta(tutte_o)
    if not args.senza_file:
        RAPPORTO.write_text("\n".join(testo(d, len(tutte), vuote, tolti, fonte)) + "\n")
    sopra = d[d.prob_20 >= SOGLIA]
    print(f"serie lette {len(tutte)}, ricontate {len(d)} (uscite {len(vuote)}, giorni tagliati {tolti}); {fonte}")
    print(f"gruppi {int(d.gruppi.iloc[0])}, fuori sotto −3 {int(d.fuori_perdenti.iloc[0])}, sopra +3 {int(d.fuori_vincenti.iloc[0])}")
    print(f"sopra {SOGLIA:.2f} con 20 giorni: {len(sopra)}; con la regola delle azioni: {int((d.prob_azioni >= SOGLIA).sum())}; "
          f"con lo Sharpe corretto di prima: {int((d.prob_prima >= SOGLIA).sum())}")
    for _, r in d.head(12).iterrows():
        print(f"  {r.serie:32s} giorni {r.giorni:5d} SR {r.sharpe_annuo:5.2f} prima {r.prob_prima:.2f} azioni {r.prob_azioni:.2f} "
              f"20g {r.prob_20:.2f} t {r.t_robusto_20:5.2f}")
    if not args.senza_file:
        print(f"rapporto in {RAPPORTO.relative_to(QUI.parents[1])}")
    return d


if __name__ == "__main__":
    main()
