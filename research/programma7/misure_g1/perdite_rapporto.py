"""Scrive PERDITE_G1_F5.md e perdite_numeri.json dai file perdite_periodi_*.csv, perdite_famiglie.json e dalle letture della macchina.
Uso: python3 -m research.programma7.misure_g1.perdite_rapporto
Prima: perdite_g1_f5.py, poi perdite_famiglie.py tutto.
"""
from __future__ import annotations

import glob
import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma7.misure_g1.perdite_famiglie import NOMI, famiglia

QUI = Path(__file__).resolve().parent
RADICE = QUI.parents[2]


def paper_demo() -> pd.DataFrame:
    """Giorno per giorno paper G1 e demo dalle tabelle «G1: il demo contro il paper» delle letture della macchina (ultimo valore per giorno)."""
    rows = {}
    for f in sorted(glob.glob(str(RADICE / "ops/results/*stato*.md"))):
        ok = False
        for l in open(f, errors="ignore"):
            if l.startswith("|"):
                if l.startswith("| giorno"):
                    ok = "| demo |" in l and "paper G1" in l
                elif ok:
                    m = re.match(r"\| (2026-\d\d-\d\d) \| ([+-][\d.]+)% \| ([+-][\d.]+)% \|", l)
                    if m:
                        rows[m.group(1)] = (float(m.group(2)), float(m.group(3)), Path(f).name)
            else:
                ok = False
    return pd.DataFrame(rows, index=["demo", "paper", "file"]).T.astype({"demo": float, "paper": float})


def riga_tab(d: pd.Series) -> str:
    return (f"| {d.data} | {d.netto * 100:+.2f} | {d.prezzo_comprato * 100:+.2f} | {d.prezzo_venduto * 100:+.2f} | "
            f"{(d.funding_comprato + d.funding_venduto) * 100:+.2f} | {-d.spese * 100:+.2f} | {d.btc * 100:+.1f} | {d.mercato_100 * 100:+.1f} | "
            f"{d.fam} | {d.peggiori_3 if isinstance(d.peggiori_3, str) else ''} |")


def main() -> int:
    L = []
    num = {}
    fam = json.load(open(QUI / "perdite_famiglie.json"))
    dfs = {}
    for n in ("G1", "F5"):
        d = pd.read_csv(QUI / f"perdite_periodi_{n}.csv")
        d["anno"] = d.data.str[:4].astype(int)
        d["fam"] = d.apply(famiglia, axis=1)
        dfs[n] = d
    L.append("# Le perdite di G1 (giorni) e F5 (settimane): perché si perde\n")
    L.append("Misura descrittiva del 7 dicembre 2026 (richiesta del proprietario: «analizzare dall'inizio ad oggi [...] tutti i giorni in cui abbia perso»). "
             "Non è una prova e non cambia nessuna regola. Script: `research/programma7/misure_g1/perdite_g1_f5.py` (scomposizione), `perdite_famiglie.py` (famiglie), "
             "`perdite_rapporto.py` (questo testo), `perdite_moneta_ex_ante.py` (monete a mezzanotte, solo 2021-2023). Numeri: `perdite_numeri.json`, `perdite_famiglie.json`, "
             "righe per giorno/settimana in `perdite_periodi_G1.csv` e `perdite_periodi_F5.csv`.\n")
    L.append("## Cosa è stato misurato, e con quali dati")
    L.append("* **Serie**: le stesse della ricerca a 200% (ogni lato 100% del conto), **senza lo stop del conto vero**, spese a limite (0,02%) con scarto 0,01% su BTC, ETH, SOL e 0,02% sulle altre "
             "(confermati il 7 novembre), funding vero dove c'è. Motore e pannello di `capitale_finale.py` (`AGGIUNTA_CAPITALE_FINALE.md`, prove 158 e 174). "
             "**Parità**: il netto di ogni giorno (G1, 2155 giorni confrontabili) e di ogni settimana (F5, 308) coincide con `risultati_capitale_finale/giorni_G1_G1.csv.gz` e "
             "`settimane_F5_F5_senza_stop.csv.gz` con differenza massima 5e-16 e 1e-16.")
    L.append("* **Periodo**: G1 dal 4 gennaio 2021 al 29 novembre 2026 (2.156 giorni); F5 dal lunedì 4 gennaio 2021 al lunedì 23 novembre 2026 (308 settimane, l'ultima finisce il 29 novembre). "
             "Dopo il 29 novembre la ricerca non ha liste complete delle 100 monete: restano solo paper e demo (sezione finale). Il 200% è quello della ricerca; il 300% del bot da oggi moltiplica tutto per 1,5 senza cambiare le famiglie.")
    L.append("* **Scomposizione** di ogni periodo (in punti di capitale, somma = netto): prezzo del lato comprato, prezzo del lato venduto, funding (comprato e venduto; + = incassato), spese; "
             "accanto Bitcoin e la media delle 100 monete dell'universo del periodo (stesso orizzonte dei pesi) e le monete che hanno pesato di più. "
             "Le spese a limite sono ripartite fra i due lati in proporzione alle spese a mercato.")
    L.append("* **Famiglie**: per ogni periodo in perdita si prende la voce più negativa fra prezzo comprato, prezzo venduto, funding, spese. Il prezzo venduto è «A rialzo forte di una moneta venduta» se la moneta "
             "venduta peggiore fa da sola almeno metà della perdita di prezzo del lato venduto; altrimenti «B rimbalzo del mercato, lato venduto più forte» (media delle 100 monete sopra zero) o «C monete vendute salgono contro il mercato». "
             "Il prezzo comprato è «D calo del mercato, lato comprato» (media sotto zero) o «E lato comprato peggio del mercato». Poi «F funding contro» e «G spese». Regole scritte nel codice prima dei numeri.")
    L.append("* **Peso di una famiglia** = somma dei netti dei suoi periodi in perdita / somma di tutte le perdite (in punti sommati, non composti).\n")
    # ---------- generale
    L.append("## 1. Il quadro")
    L.append("| | G1 (giorni) | F5 (settimane) |\n|---|---|---|")
    g, f = dfs["G1"], dfs["F5"]
    def q(d):
        p = d[d.netto < 0]
        return {"periodi": len(d), "in_perdita": len(p), "perdita_pt": -p.netto.sum() * 100, "guadagno_pt": d[d.netto > 0].netto.sum() * 100,
                "perdita_media_pt": -p.netto.mean() * 100, "peggiore_pt": p.netto.min() * 100, "mediana_pt": -p.netto.median() * 100,
                "funding_su_perdite_pt": (p.funding_comprato + p.funding_venduto).sum() * 100, "spese_su_perdite_pt": -p.spese.sum() * 100,
                "prezzo_comprato_su_perdite_pt": p.prezzo_comprato.sum() * 100, "prezzo_venduto_su_perdite_pt": p.prezzo_venduto.sum() * 100,
                "quota_20_peggiori": -p.netto.nsmallest(20).sum() / -p.netto.sum()}
    qg, qf = q(g), q(f)
    num["G1"], num["F5"] = qg, qf
    for k, t in (("periodi", "periodi"), ("in_perdita", "periodi in perdita"), ("perdita_pt", "perdite sommate (punti)"), ("guadagno_pt", "guadagni sommati (punti)"),
                 ("perdita_media_pt", "perdita media (punti)"), ("mediana_pt", "perdita mediana (punti)"), ("peggiore_pt", "periodo peggiore (punti)"),
                 ("quota_20_peggiori", "quota delle perdite fatta dalle 20 peggiori")):
        a, b = qg[k], qf[k]
        fm = (lambda x: f"{x * 100:.0f}%") if k == "quota_20_peggiori" else (lambda x: f"{x:,.0f}" if k in ("periodi", "in_perdita") else f"{x:.2f}")
        L.append(f"| {t} | {fm(a)} | {fm(b)} |")
    L.append("\nDentro le perdite, il contributo di ogni voce (punti, somma sui periodi in perdita; + aiuta, − fa male):\n")
    L.append("| voce | G1 | F5 |\n|---|---|---|")
    for k, t in (("prezzo_comprato_su_perdite_pt", "prezzo lato comprato"), ("prezzo_venduto_su_perdite_pt", "prezzo lato venduto"),
                 ("funding_su_perdite_pt", "funding (comprato + venduto)"), ("spese_su_perdite_pt", "spese")):
        L.append(f"| {t} | {qg[k]:+.1f} | {qf[k]:+.1f} |")
    L.append("\n**Lettura**: le perdite vengono quasi tutte dal **prezzo**, e dentro il prezzo dal lato venduto che perde più di quanto il comprato guadagna. Il funding nei periodi in perdita **aiuta** (è positivo) e le spese sono quasi zero: "
             "«funding che si gira» e «spese» non spiegano le perdite (famiglie F e G: 0% e 0%).\n")
    # per anno
    L.append("### Per anno (punti sommati)")
    L.append("| anno | G1 giorni in perdita | G1 perdite | G1 guadagni | F5 sett. in perdita | F5 perdite | F5 guadagni |\n|---|---|---|---|---|---|---|")
    for a in range(2021, 2027):
        r = []
        for d in (g, f):
            x = d[d.anno == a]
            r += [f"{(x.netto < 0).sum()}/{len(x)}", f"{-x[x.netto < 0].netto.sum() * 100:.1f}", f"{x[x.netto > 0].netto.sum() * 100:.1f}"]
        L.append(f"| {a} | " + " | ".join(r) + " |")
    # ---------- famiglie
    L.append("\n## 2. Le famiglie di perdita (peso sul totale delle perdite)")
    for n in ("G1", "F5"):
        L.append(f"\n### {n}")
        L.append("| famiglia | periodi tutto | perdita (punti) | **peso** tutto | peso 2021-2023 | peso 2024-oggi | perdita media | mercato medio (100 monete) | Bitcoin medio |\n|---|---|---|---|---|---|---|---|---|")
        for k in NOMI:
            t, a, b = fam[n]["tutto"]["famiglie"][k], fam[n]["2021-2023"]["famiglie"][k], fam[n]["2024-oggi"]["famiglie"][k]
            L.append(f"| {k} {t['nome']} | {t['periodi']} | {t['perdita_pt']:.1f} | **{t['quota_perdite'] * 100:.0f}%** | {a['quota_perdite'] * 100:.0f}% | {b['quota_perdite'] * 100:.0f}% | "
                     f"{t['perdita_media_pt']:.2f} | {t['mercato_medio_pct']:+.2f}% | {t['btc_medio_pct']:+.2f}% |")
    num["famiglie"] = fam
    # ---------- giorni di mercato
    L.append("\n## 3. Cosa faceva il mercato nei periodi in perdita")
    L.append("Perdite per grandezza del movimento del mercato (valore assoluto della media delle 100 monete nello stesso periodo; quinti dell'intero periodo):\n")
    L.append("| quinto | G1 movimento medio | G1 peso sulle perdite | G1 perdita media | F5 movimento medio | F5 peso sulle perdite | F5 perdita media |\n|---|---|---|---|---|---|---|")
    cl = {}
    for n, d in (("G1", g), ("F5", f)):
        d = d.copy()
        d["abs"] = d.mercato_100.abs()
        d["quinto"] = pd.qcut(d["abs"], 5, labels=False)
        p = d[d.netto < 0]
        tot = -p.netto.sum()
        cl[n] = {int(k): (x["abs"].mean() * 100, -x[x.netto < 0].netto.sum() / tot, -x[x.netto < 0].netto.mean() * 100)
                 for k, x in d.groupby("quinto")}
    for k in range(5):
        a, b = cl["G1"][k], cl["F5"][k]
        L.append(f"| {k + 1} | {a[0]:.1f}% | {a[1] * 100:.0f}% | {a[2]:.2f} | {b[0]:.1f}% | {b[1] * 100:.0f}% | {b[2]:.2f} |")
    num["quinti_movimento_mercato"] = cl
    L.append("\nMercato su o giù, nei periodi in perdita:\n")
    L.append("| | G1 su | G1 giù | F5 su | F5 giù |\n|---|---|---|---|---|")
    r = []
    for d in (g, f):
        p = d[d.netto < 0]
        for s in (p.mercato_100 > 0, p.mercato_100 <= 0):
            r.append(f"{s.sum()} periodi, {-p[s].netto.sum() / -p.netto.sum() * 100:.0f}% delle perdite")
    L.append("| perdite | " + " | ".join(r) + " |")
    for n, d in (("G1", g), ("F5", f)):
        bc = np.polyfit(d.mercato_100, d.prezzo_comprato, 1)[0]
        bs = np.polyfit(d.mercato_100, -d.prezzo_venduto, 1)[0]
        bn = np.polyfit(d.mercato_100, d.netto, 1)[0]
        num[f"beta_{n}"] = {"comprato": bc, "venduto": bs, "netto": bn, "correlazione_netto_mercato": float(np.corrcoef(d.mercato_100, d.netto)[0, 1])}
        L.append(f"\n{n}: contro la media delle 100 monete il lato comprato ha beta {bc:.2f}, il venduto {bs:.2f} (per unità di peso), il netto {bn:+.3f} (correlazione {np.corrcoef(d.mercato_100, d.netto)[0, 1]:+.2f}).")
    L.append("\n**Lettura**: la strategia è quasi neutra al mercato in media (beta del netto vicino a zero); le perdite non vengono da un beta strutturale ma dai periodi in cui il mercato si muove molto e i due panieri "
             "(le monete col funding più alto, vendute; quelle col funding più basso, comprate) non si muovono insieme: nei periodi in perdita, se il mercato sale il paniere venduto sale più del comprato, se il mercato scende il comprato cala più del venduto. "
             "Le perdite dei periodi di rialzo (famiglia B) sono la parte più grossa; quelle dei periodi di calo (D) la seconda.\n")
    # ---------- marcatore: moneta venduta che corre (non esclusivo)
    L.append("\n### 3b. La moneta venduta che corre, comunque la si classifichi")
    L.append("La famiglia A guarda solo se UNA moneta fa da sola metà del danno del lato venduto. Qui un secondo sguardo, non esclusivo (si sovrappone a B e D): i periodi in cui la **moneta venduta peggiore** ha reso più di **+20% in un giorno (G1)** o **+50% in una settimana (F5)** (soglie scelte prima, vedi le regole della prova 179).\n")
    L.append("| | periodi con la soglia superata | di cui in perdita | perdita di questi (punti) | **peso sul totale delle perdite** | netto medio quando la soglia è superata | netto medio negli altri |\n|---|---|---|---|---|---|---|")
    mk = {}
    for n, d, sg in (("G1", g, 0.20), ("F5", f, 0.50)):
        for nome, x in (("2021-2023", d[d.data < "2024"]), ("2024-oggi", d[d.data >= "2024"]), ("tutto", d)):
            p_ = x[x.netto < 0]
            m_ = p_.peggiore_venduta_rend > sg
            sup = x.peggiore_venduta_rend > sg
            mk[f"{n}_{nome}"] = {"soglia": sg, "periodi_soglia": int(sup.sum()), "in_perdita": int(m_.sum()), "perdita_pt": float(-p_[m_].netto.sum() * 100),
                                 "quota": float(-p_[m_].netto.sum() / -p_.netto.sum()), "netto_medio_soglia_pt": float(x[sup].netto.mean() * 100), "netto_medio_altri_pt": float(x[~sup].netto.mean() * 100)}
            v = mk[f"{n}_{nome}"]
            L.append(f"| {n} {nome} (soglia +{sg * 100:.0f}%) | {v['periodi_soglia']} | {v['in_perdita']} | {v['perdita_pt']:.1f} | **{v['quota'] * 100:.0f}%** | {v['netto_medio_soglia_pt']:+.2f} | {v['netto_medio_altri_pt']:+.2f} |")
    num["moneta_venduta_che_corre"] = mk
    L.append("\n**Lettura**: guardata così, la moneta venduta che corre pesa **molto di più** della famiglia A (G1 35-42%, F5 43-64% delle perdite): nei periodi in cui capita il netto medio è negativo (G1 -0,6/-0,7 contro +0,26/+0,34 negli altri periodi; F5 -0,9/-1,2 contro +1,5 circa). "
             "In gran parte coincide con i rialzi del mercato (famiglia B): le monete vendute (funding alto, affollate) sono quelle che esplodono. Non è un segnale che si conosce prima (si vede solo a giorno o settimana chiusi), ma è un danno **tagliabile durante il periodo** con un'uscita sulla moneta.\n")
    # ---------- venti peggiori
    for n, d in (("G1", g), ("F5", f)):
        L.append(f"\n## 4{'a' if n == 'G1' else 'b'}. Le 20 peggiori di {n} ({'giorni' if n == 'G1' else 'settimane, lunedì della settimana'})")
        L.append("Punti di capitale. Colonne: netto, prezzo comprato, prezzo venduto, funding (tutto), spese, Bitcoin %, media 100 monete %, famiglia, le 3 monete che pesano di più (V venduta / C comprata, peso, rendimento, punti).\n")
        L.append("| data | netto | prezzo comprato | prezzo venduto | funding | spese | Bitcoin | 100 monete | fam. | monete peggiori |\n|---|---|---|---|---|---|---|---|---|---|")
        w = d.nsmallest(20, "netto")
        for _, r_ in w.iterrows():
            L.append(riga_tab(r_))
        num[f"venti_peggiori_{n}"] = w[["data", "netto", "prezzo_comprato", "prezzo_venduto", "spese", "btc", "mercato_100", "fam"]].to_dict(orient="records")
        L.append(f"\nFamiglie delle 20 peggiori: " + ", ".join(f"{k} {v}" for k, v in w.fam.value_counts().items()) + ".")
    # ---------- paper e demo
    pdm = paper_demo()
    gg = g.set_index("data")
    pdm["ricerca"] = (gg.netto * 100).reindex(pdm.index)
    L.append("\n## 5. Paper e demo (solo dove i dati sono nel repository)")
    L.append("**Fonte**: tabelle «G1: il demo contro il paper, giorno per giorno» delle letture `ops/results/*stato*.md` (ultimo valore scritto per giorno; il 6 e l'8 novembre mancano). "
             "Sono **solo variazioni giornaliere dell'equity**: nel repository **non ci sono** i pesi dei giorni passati del paper (le letture dicono che non sono su Firebase), quindi **la scomposizione per lato, prezzo, funding e monete non si può fare per il paper e il demo**; "
             "per gli stessi giorni si guarda la ricerca (sezione 4). Il paper di F5 ha solo il totale (+19,49% il 4 dicembre, `0809-5dic-stato-paper-f5.md`) e il conto per settimana **non c'è**: manca.")
    ok = pdm.dropna(subset=["ricerca"])
    corr = float(np.corrcoef(ok.paper, ok.ricerca)[0, 1])
    pp = pdm[pdm.paper < 0]
    L.append(f"\nPaper G1: {len(pdm)} giorni letti dal 25 ottobre al 7 dicembre, {len(pp)} in perdita (somma {pp.paper.sum():.2f} punti), contro {(pdm.paper > 0).sum()} in guadagno (somma {pdm[pdm.paper > 0].paper.sum():.2f}). "
             f"Demo (dal 25 ottobre con regimi diversi: 280 poi 1.000 USDT): {(pdm.demo < 0).sum()} giorni in perdita su {len(pdm)}. Correlazione fra paper e ricerca sui {len(ok)} giorni in comune (fino al 29 novembre): {corr:.2f}.\n")
    L.append("Giorni in perdita del paper G1 (punti dell'equity), con demo e ricerca dello stesso giorno e, per i giorni in cui la ricerca c'è, la famiglia:\n")
    L.append("| giorno | paper | demo | ricerca | famiglia (ricerca) | prezzo comprato / venduto (ricerca) | Bitcoin / 100 monete |\n|---|---|---|---|---|---|---|")
    for dd, r_ in pp.iterrows():
        if dd in gg.index:
            x = gg.loc[dd]
            fa = famiglia(x) if x.netto < 0 else "ricerca in guadagno"
            L.append(f"| {dd} | {r_.paper:+.2f} | {r_.demo:+.2f} | {r_.ricerca:+.2f} | {fa} | {x.prezzo_comprato * 100:+.2f} / {x.prezzo_venduto * 100:+.2f} | {x.btc * 100:+.1f} / {x.mercato_100 * 100:+.1f} |")
        else:
            L.append(f"| {dd} | {r_.paper:+.2f} | {r_.demo:+.2f} | non c'è | oltre i dati della ricerca | - | - |")
    peggiori = pp.nsmallest(5, "paper")
    num["paper_demo"] = {"giorni_letti": int(len(pdm)), "giorni_paper_in_perdita": int(len(pp)), "somma_perdite_paper_pt": float(pp.paper.sum()),
                         "correlazione_paper_ricerca": corr, "giorni_in_comune": int(len(ok)), "demo_giorni_in_perdita": int((pdm.demo < 0).sum())}
    L.append("\nDove il paper e la ricerca divergono molto (per esempio il 29 novembre demo -0,81 contro paper -2,72), la differenza è l'esecuzione (monete mancanti sul demo, minimi di Binance: `misure_g1/voce11_rapporto.md`), non una causa di perdita nuova.")
    L.append("\n## 6. Cosa manca, detto chiaro")
    L.append("* Paper e demo **per lato, prezzo, funding e moneta**: non nel repository (pesi dei giorni passati non salvati). Si può avere solo in avanti, salvando ogni sera i pesi (proposta nel rapporto alla sessione).")
    L.append("* Paper F5 per settimana: solo il totale. Demo prima del 9 novembre: regime diverso (280 USDT, eventi), non confrontabile.")
    L.append("* Dopo il 29 novembre la ricerca non ha le liste delle 100 monete: gli ultimi 8 giorni di paper e demo restano senza scomposizione.")
    L.append("* Le serie sono a 200% senza stop; col 300% e con lo stop del conto vero i numeri cambiano di scala, non di famiglia (le prove 158 e 174 hanno mostrato che la leva non cambia la qualità).\n")
    L.append("## 7. Cosa si capisce (e cosa no)")
    L.append("1. **Il lato venduto è dove si perde**: nei periodi in perdita il prezzo venduto perde circa 3,8 volte quanto il comprato guadagna in G1 (-1.342 contro +357 punti) e 8,6 volte in F5 (-397 contro +46); è il paniere delle monete con funding alto, cioè le più affollate sul rialzo.")
    L.append("2. **Funding e spese non c'entrano** (famiglie F e G: 0%); il funding anzi è positivo anche nei periodi in perdita.")
    L.append("3. **Una moneta sola che fa da sola metà del danno** (A) pesa l'8-10%; ma guardando la moneta venduta peggiore in generale (sezione 3b) i periodi con una moneta venduta oltre +20% al giorno (G1) o +50% a settimana (F5) valgono il 35-42% (G1) e il 43-64% (F5) delle perdite. Le due cure già provate (tetto al 20% del lato, prova 152; uscita per 3 o 7 giorni dopo +20% **a giorno chiuso**, prova 156) non hanno battuto G1; **non è mai stata provata un'uscita durante il giorno o la settimana**.")
    L.append("4. **Il grosso (B + D, 91% per G1, 91% per F5) è il mercato che si muove forte con i due panieri che non si compensano**: non si prevede dal funding, dal giorno prima, dalla perdita di ieri (correlazioni sotto 0,07 per G1; per F5 fino a 0,26 su sole 156 settimane del 2021-2023; script `perdite_moneta_ex_ante.py`) né dalla singola moneta a mezzanotte "
             "(rendimento dei 7 giorni prima, agitazione: differenze di ±0,2% al giorno fra quinti, senza ordine). La sola cosa che anticipa la **grandezza** (non il segno) è l'agitazione recente (correlazione 0,25-0,33 con il valore assoluto), ed è già stata provata come freno (prove 42, 155, 173: no).")
    sez = QUI / "perdite_f5_giorni_sezione.md"
    if sez.exists():
        L.append(sez.read_text())
    (QUI / "PERDITE_G1_F5.md").write_text("\n".join(L) + "\n")
    (QUI / "perdite_numeri.json").write_text(json.dumps(num, indent=1, ensure_ascii=False, default=lambda o: float(o) if hasattr(o, "__float__") else str(o)))
    print("scritto PERDITE_G1_F5.md,", len(L), "righe")
    return 0


if __name__ == "__main__":
    sys.exit(main())
