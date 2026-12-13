# Prova 215 (LO) — solo acquisto: le monete che battono il mercato scelte da una procedura che impara in avanti

Regole di strategy-scout del 13 dicembre 2026 (mattina), scritte prima di ogni calcolo; numero confermato e committate dalla sessione principale lo stesso giorno (bozza in `bozze/regole_acquisto_imparato_2026-12-13.md`).

Bozza dello scout del 13 dicembre 2026 (mattina), **scritta prima di ogni calcolo**. La esegue strategy-researcher (modalità verifica prima); giudizio di backtest-auditor se
promettente. Numero provvisorio. **Per la priorità dei rialzi** (12 dicembre: «altre strategie» da affiancare a F5, per un motivo proprio, non solo perché Bitcoin sale).

## Il perché
* **Fonte**: Gu, Kelly e Xiu, «Empirical Asset Pricing via Machine Learning», Review of Financial Studies 2020 (alberi e reti battono i modelli lineari sui rendimenti attesi
  dell'azioni; il guadagno sta nel combinare molti ingredienti con interazioni, ma in azioni piccole e costose); in crypto: Fieberg e altri, CTREND (JFQA 2024), prove 3 e 10.
  Numeri non verificati sui testi. Idea del proprietario del 13 dicembre: «hai tutti i dati delle singole crypto [...] ragionamenti molto più complessi».
* **Già provato e perché riprovarla** (`--cerca` alberi, foresta, solo acquisto, imparat): M1/M2 (14), M6 (23), G20 (84), M4/M5 (17) sceglievano monete long-short dal 2022 con
  il rango del rendimento come obiettivo e si giudicavano come Sharpe assoluto; sono state «no» per il conto delle prove e il 2026 negativo. **Qui cambia**: (i) **solo acquisto**,
  mai vendite, quindi guadagna quando il mercato sale invece di essere neutra; (ii) l'obiettivo è il rendimento **meno quello mediano delle monete** della stessa settimana (il
  motivo proprio, non il mercato), diviso per la volatilità; (iii) sviluppo 2021-2024, apprendimento in avanti a finestra, 15 ingredienti noti, con il funding fra gli ingredienti ma
  la parte lunga di F5 sotto controllo di sovrapposizione (cancello 0); (iv) condizione «a mercato fermo» scritta. Resta il rischio di ripetere M1: probabilità bassa, detto prima.
* **Chi perde dall'altra parte**: chi compra monete già salite a leva (rincorsa) o chi vende presto le piccole illiquide; la combinazione di molti ingredienti cerca le monete dove
  i due effetti non sono in conflitto. Non si dà per vero: lo dicono i controlli.
* **Stima onesta su 1.000 USDT**: se riesce, +25 punti l'anno sul 100% investito (la parte lunga della miscela 25%: +60 USDT in miscela; da sola +250 USDT con discese
  da −50%); probabilità 0,05; **atteso circa 6 USDT l'anno**. A mercato fermo: +5-8 punti, probabilità 0,03.

## Periodo
Sviluppo: dal lunedì 4 gennaio 2021, settimane finite entro il 31 dicembre 2024 (anche per imparare). Dal 1° gennaio 2025: periodo chiuso, nessun uso (`research/VAULT.md`).
Prima del primo lunedì con **52 settimane finite** da cui imparare la procedura non compra (contanti): si giudica dal 4 gennaio 2021 se il pannello ha l'anno prima; altrimenti dal primo
lunedì possibile, e si scrive.

## Dati e motore
`sc.pannello()` (100 monete), `te.pannello_settimane`, `se.funding_7`, `ot.sigma_30`, `te.conto` (costi e funding vero). Nessun dato nuovo. Costi: 0,05% a mercato, 0,02% a
limite, scarto 0,01% su BTC, ETH, SOL e 0,02% sulle altre.

## Gli ingredienti (14, noti il lunedì alle 00:00; stessa definizione della 213 dove c'è, ricavati dal pannello)
Per ogni moneta dell'universo di quel lunedì: 1 rendimento 7 giorni; 2 rendimento 28 giorni; 3 rendimento 90 giorni; 4 chiusura sul massimo dei 90 giorni; 5 volatilità 30 giorni;
6 volatilità propria 90 giorni (residuo dal beta a Bitcoin); 7 beta a Bitcoin 90 giorni; 8 logaritmo volume medio in dollari 30 giorni; 9 volume 7 su 30 giorni; 10 quota acquisti a
mercato a 7 giorni; 11 escursione media 7 giorni; 12 funding a 7 giorni (`se.funding_7`); 13 cambio del funding (S7 meno la media settimanale dei 28 giorni prima); 14 giorni dalla prima
candela (log, tetto 1.095). Ogni ingrediente si trasforma in rango percentuale fra le monete di quel lunedì (da −0,5 a +0,5) prima di imparare: così i livelli del mercato non entrano.
**Obiettivo**: (rendimento della settimana − mediana dei rendimenti delle monete di quel lunedì) / (σ30·√7); la settimana k entra fra quelle da cui imparare solo dal lunedì k+1.

## Le 2 varianti (fisse)
* **A — lineare con penalità**: `sklearn.linear_model.Ridge(alpha=100, fit_intercept=True)` sui 14 ranghi, da **tutte** le monete-settimane finite fino a 104 settimane prima di k
  (finestra mobile), riallenato ogni 4 lunedì.
* **B — alberi**: `HistGradientBoostingRegressor(max_depth=3, learning_rate=0.05, max_iter=200, min_samples_leaf=50, l2_regularization=1.0, early_stopping=False, random_state=215)`
  sugli stessi 14, finestra che cresce, riallenato ogni 4 lunedì.
**Portafoglio**: ogni lunedì le **10 monete** con la previsione più alta (a parità l'ordine dei simboli) in acquisto, esposizione 100%, pesi inverso di σ30, quantità ferme una
settimana; entra una moneta già in portafoglio solo se resta nelle prime 20 (banda come F5: evita il giro inutile); nessuna vendita; nessun interruttore sul mercato.

## Cancello 0
Contro F5: quota di monete **sullo stesso lato** della parte lunga di F5 (a caso circa 25%; si ferma e si scrive se sopra 40%) e correlazione per rango fra la previsione e −S7 (soglie
−0,3 e +0,5, con la previsione al contrario di F5 se sotto −0,3); contro il caso: quante monete diverse entrano in 4 anni (se meno di 15: pochi nomi, si scrive); giro medio a
settimana; beta della parte lunga a Bitcoin (si riporta).

## Cosa si misura e come si giudica
Per A, B e il paniere uguale delle 100 monete (riferimento: tutte comprate, stesso 100%) e Bitcoin da solo: composto l'anno, Sharpe, discesa, ogni anno 2021-2024, spese, esame in
vigore (`asticella.esame`), **miscela 75% F5 + 25% variante**, differenza con il paniere uguale (media e t robusto), conto senza la settimana migliore.
**Controllo contro il caso**: 200 giri (semi 215+i) con le previsioni mescolate fra le monete dentro ogni settimana, stesso portafoglio e costi (per B 20 giri con obiettivi mescolati,
modello rialleniato); percentile dello Sharpe.
**Condizione per dire promettente** (tutte): (1) Sharpe da sola ≥ 0,80 e t robusto ≥ 3, **ogni anno positivo**; (2) la miscela 75/25 con F5 ha Sharpe ≥ quello di F5 + 0,10 e discesa non più profonda di 3 punti;
(3) **a mercato fermo**: la parte nuova meno il paniere uguale (a pari esposizione) ha media positiva con t robusto ≥ 2 e il termine costante sul Bitcoin positivo con t ≥ 2; (4) sopra il
95° percentile dei controlli; (5) cancello 0 passato.

## Conto delle prove
Famiglia dei modelli di M (14, 23, 84) riletta in solo acquisto con obiettivo relativo: 2 varianti, conto +2 (la sessione principale conferma; se la considera la stessa famiglia di M, N invariato).

## Cosa si consegna
Come la 214 (file `duecentoquindicesima.py` provvisorio, risultati, trials). Un limite: se il tempo non basta per B (riallenamenti), si consegna A e si scrive. A schermo 20 righe.
Nessun dato dopo il 31 dicembre 2024.

## Riga del registro proposta
`215: LO: solo acquisto, le monete che battono la mediana scelte da una procedura che impara in avanti (Gu-Kelly-Xiu, RFS 2020; idea del proprietario del 13 dicembre): A Ridge su 14 ranghi,
B alberi, 10 monete, 100%, banda 10/20; condizione «a mercato fermo»; sviluppo fino al 31 dicembre 2024, periodo chiuso dal 2025.`
