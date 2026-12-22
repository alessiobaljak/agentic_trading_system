"""Scrive RISULTATI.md dai file di risultati/. Lancio: PYTHONDONTWRITEBYTECODE=1 python3 -W ignore -m stock.ricerca.prova_150.scrivi"""
from pathlib import Path

import pandas as pd

from stock.ricerca.prova_150 import prova as P

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati"


def pc(x, d=1):
    return f"{x * 100:.{d}f}%".replace(".", ",")


def n(x, d=2):
    return f"{x:.{d}f}".replace(".", ",")


def tab(intest, righe):
    return ["| " + " | ".join(intest) + " |", "|" + "---|" * len(intest)] + ["| " + " | ".join(map(str, r)) + " |" for r in righe] + [""]


def si(b):
    return "sì" if b else "no"


def principale():
    T = pd.read_csv(RIS / "riepilogo.csv", keep_default_na=False).set_index("nome")
    A = pd.read_csv(RIS / "per_anno.csv")
    K = pd.read_csv(RIS / "correlazioni.csv", index_col=0)
    V, extra = list(P.VARIANTI), list(P.ACCANTO)
    xlu = P.prezzi("XLU", "yahoo")[0].pct_change().loc["2016":]
    regole = (QUI / "REGOLE.md").read_text(encoding="utf-8").strip()
    L = ["# Prova 150: le società dell'elettricità e del gas come spia del rischio, risultati (22 dicembre 2026)", "",
         "Periodo di sviluppo 2016-2024 (2.264 giorni di borsa). Il periodo chiuso (2025-2026) **non è stato aperto**. "
         "Non giudico la credibilità: scrivo i numeri, l'esame e il criterio.", "",
         "## Riepilogo", "",
         "**Nessuna delle 5 varianti passa, né l'esame né il criterio del proprietario.** La versione fissata V1 rende "
         f"{pc(T.annuo['V1'])} l'anno contro {pc(T.annuo_spy['V1'])} dello SPY, con discesa peggiore {pc(T.discesa['V1'])} contro "
         f"{pc(T.discesa_spy['V1'])}. Il controllo col segnale invertito (V6, non sceglibile) va meglio di tutte: "
         f"{pc(T.annuo['V6'])} l'anno e discesa {pc(T.discesa['V6'])}, ma non passa l'esame. Nei nostri anni il segnale dello studio "
         "ha funzionato al contrario.", "",
         "## La prova come è scritta e scala di tempo", "", "Citata da `REGOLE.md`:", ""]
    L += ["> " + r if r else ">" for r in regole.splitlines()] + ["", f"Scala di tempo: {P.SCALA}.", "",
         "## Implementazione", "",
         "In `stock/ricerca/prova_150/`: `scarica.py`, `controllo_dati.py`, `prova.py`, `verifiche_prova150.py` (7 verifiche, tutte "
         "passate), `scrivi.py`. Controllo dei dati in `VERIFICA.md`, letture in `AMBIGUITA.md` (scritte prima dei rendimenti). "
         "Numeri completi in `risultati/`. Non committato (lo fa la sessione principale). Seme 150 (nessun calcolo usa il caso).", "",
         "## Varianti provate", "",
         f"6 varianti dichiarate (5 più il controllo V6) e {len(extra)} righe «accanto» di sola informazione: 10 righe in "
         "`stock/ricerca/prova_150/varianti.csv`, nessuna fallita.", "",
         "## Risultati", "", "Rendimento annuo composto sul conto (costi, contanti e debito dentro). Sharpe e t: oltre i contanti, 252 giorni. "
         "«Prob. SPY» = probabilità di battere lo SPY (serve 0,80); t robusto (serve 3).", ""]
    nomi = {"V1": "V1 XLU / SPY (fissata)", "V2": "V2 XLU / SSO 75%", "V3": "V3 XLU / SPY al 150%", "V4": "V4 metà XLU / SPY",
            "V5": "V5 XLU / SPY, 13 sedute", "V6": "V6 controllo invertito", "I_V1_alpaca": "accanto: V1 su Alpaca",
            "O_V1_chiusura_t1": "accanto: V1 ordine in chiusura", "O_V1_apertura_t2": "accanto: V1 un giorno dopo",
            "I_V2_contanti_zero": "accanto: V2 contanti a zero"}
    righe = [[nomi[v], pc(T.annuo[v]), pc(T.discesa[v]), n(T.sharpe[v]), n(T.t[v]), n(T.p_spy[v]), T.anni_neg[v] or "nessuno",
              si(T.esame[v]), si(T.criterio[v])] for v in V + extra]
    righe.append(["**SPY negli stessi giorni**", pc(T.annuo_spy["V1"]), pc(T.discesa_spy["V1"]), n(T.sharpe_spy["V1"]), "", "", "", "", ""])
    L += tab(["Variante", "Rend. annuo", "Discesa peggiore", "Sharpe", "t robusto", "Prob. SPY", "Anni non positivi (esame)",
              "Esame", "Criterio"], righe)
    L += [f"Per confronto (non è una variante): XLU comprato e tenuto negli stessi giorni rende {pc(P.annuo(xlu))} l'anno con discesa "
          f"{pc(P.discesa(xlu))}. SPY su Alpaca: {pc(T.annuo_spy['I_V1_alpaca'])} e {pc(T.discesa_spy['I_V1_alpaca'])}.", "",
          "### Operazioni e costi", ""]
    L += tab(["Variante", "Ordini l'anno", "Cambi di lato l'anno", "Settimane-giorni con R > 0", "Costi l'anno", "Debito l'anno",
              "Volte il conto scambiate l'anno", "t a 65 ritardi", "Prob. non fortuna"],
             [[v, n(T.ordini_anno[v], 1), n(T.cambi_anno[v], 1), pc(T.quota_tempo_R_positivo[v]), pc(T.costi_anno[v], 2),
               pc(T.debito_anno[v], 2), n(T.rotazione_anno[v], 1), n(T.t_65[v]), n(T.p_fortuna[v])] for v in V])
    L += [f"V3: il conto non scende mai sotto il {pc(T.conto_su_posizioni_min['V3'])} delle posizioni (il margine chiede 25%): nessuna "
          "chiusura forzata.", "", "### Anno per anno (rendimento composto sul conto)", ""]
    anni = sorted(A.anno.unique())
    col = A.pivot(index="anno", columns="nome", values="conto")
    spy = A[A.nome == "V1"].set_index("anno").spy
    L += tab(["Anno"] + V + ["SPY"], [[a] + [pc(col[v][a]) for v in V] + [pc(spy[a])] for a in anni])
    ecc = A.pivot(index="anno", columns="nome", values="oltre_contanti_composto")
    som = A.pivot(index="anno", columns="nome", values="oltre_contanti_somma")
    L += ["### Anno per anno oltre i contanti: somma dei giorni (quella dell'esame) e composto (trappola 50)", ""]
    L += tab(["Anno"] + V, [[a] + [f"{pc(som[v][a])} / {pc(ecc[v][a])}" for v in V] for a in anni])
    L += ["Col composto, V1 e V3 avrebbero un anno negativo in più (2020). Non cambia nessun esito.", "",
          "### Misure accanto", ""]
    L += tab(["Variante", "Beta", "Giorni con SPY sotto -2%: media variante / SPY", "2018", "2020", "2022"],
             [[v, n(T.beta[v]), f"{pc(T.media_quei_giorni[v], 2)} / {pc(T.media_spy_quei_giorni[v], 2)} ({T.giorni_spy_sotto_2[v]} giorni)",
               pc(col[v][2018]), pc(col[v][2020]), pc(col[v][2022])] for v in V])
    L += ["Correlazione con le promosse (rendimenti giornalieri oltre i contanti, giorni comuni):", ""]
    L += tab(["Prova"] + V, [[i] + [n(K[v][i]) for v in V] for i in K.index])
    L += ["## Variante migliore e sensibilità alle vicine", "",
          f"Fra le varianti sceglibili la migliore è **V4** (metà XLU): {pc(T.annuo['V4'])} l'anno, discesa {pc(T.discesa['V4'])}, Sharpe "
          f"{n(T.sharpe['V4'])}, probabilità di battere lo SPY {n(T.p_spy['V4'])}. È la migliore perché tocca meno lo SPY: più si segue il "
          "segnale, peggio va (V1 sotto V4, V3 sotto V1).",
          f"Vicine: 13 sedute invece di 20 (V5) porta V1 da {pc(T.annuo['V1'])} a {pc(T.annuo['V5'])}; SSO al posto dello SPY (V2) a "
          f"{pc(T.annuo['V2'])}. Nessuna si avvicina allo SPY.",
          f"Ora dell'ordine: V1 rende {pc(T.annuo['V1'])} in apertura, {pc(T.annuo['O_V1_chiusura_t1'])} in chiusura, "
          f"{pc(T.annuo['O_V1_apertura_t2'])} un giorno dopo. L'esito non cambia. Le 15:45 non servono (V1 non passa).",
          f"Fonte: con Alpaca V1 rende {pc(T.annuo['I_V1_alpaca'])} (Yahoo {pc(T.annuo['V1'])}). L'esito non cambia; cambia quali anni "
          "vicini a zero risultano negativi (2018 contro 2020).", "",
          "## Anomalie e possibili errori nei dati", "",
          "1. Alpaca non ha la distribuzione del 18 marzo 2016 di XLU e SPY (più SPY 15/6/2018 e 20/12/2024 nell'elenco delle operazioni). "
          "È la trappola 48 già nota; la prova usa Yahoo.",
          "2. A Yahoo manca la distribuzione di SSO del 23 marzo 2016 (0,23% del prezzo): sotto soglia, penalizza di poco V2.",
          "3. Nessuna correzione a codice, letture o dati dopo aver visto i rendimenti.", "",
          "## Varianti non previste che proporrei (non eseguite)", "",
          "Nessuna da provare ora. Il risultato di V6 è stato visto sugli stessi anni: una prova «segnale invertito» (restare in XLU "
          "quando XLU va **peggio** dello SPY) sarebbe scelta dopo il risultato e potrebbe valere solo in avanti o su anni mai usati "
          f"(2007-2015). Anche così com'è, V6 non passa: t {n(T.t['V6'])}, probabilità di battere lo SPY {n(T.p_spy['V6'])}, 2018 "
          "negativo, e il segnale non ha lo studio dietro.", "",
          "## Domande aperte", "", "Nessuna che blocchi l'esito.", "",
          "## Letture delle regole che ho scelto (dettaglio in `AMBIGUITA.md`)", ""]
    amb = (QUI / "AMBIGUITA.md").read_text(encoding="utf-8")
    L += amb.split("## B. Regole (scritte prima di qualunque rendimento)")[1].strip().splitlines()
    L += ["", "Sui dati (parte A di `AMBIGUITA.md`): Yahoo fonte principale, Alpaca di controllo; si ferma solo per un errore di Yahoo o una "
          "differenza non spiegata."]
    (QUI / "RISULTATI.md").write_text("\n".join(L) + "\n", encoding="utf-8")


if __name__ == "__main__":
    principale()
    print("scritto", QUI / "RISULTATI.md")
