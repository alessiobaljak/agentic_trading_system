# Prova 123: fondi a leva su più classi, con la tendenza di ogni gamba (regole scritte prima del calcolo, 21 dicembre 2026, scout)

**Dichiarazione 1.** I segnali di tendenza (media a 200 giorni) sono classici e già visti sullo SPY (prove 28, 75, 108). Sono **nuovi** la combinazione e lo strumento: tre classi insieme (azioni, titoli di Stato lunghi, oro), tutte con fondi a leva (la leva è dentro il fondo), ognuna con la sua tendenza. Il periodo chiuso 2025-2026 non è stato visto per queste serie.
**Dichiarazione 2.** La 34 è la regola sul VIX già promossa (serie `prova_034/risultati/serie_nette.csv.gz`, B premio R=10 lungo o fuori): si usa solo come interruttore della gamba azionaria in V3, senza ritocchi.

## Perché (il perché forte)
* **Idea del proprietario del 21 dicembre**: «prova leve, stop loss, alternative; guarda dove le altre strategie hanno fallito». Dove hanno fallito (`ELENCO_PROVE.md`, righe per anno): le serie con Sharpe alto rendono meno dello SPY (la 96 12,4%, la 56 12,3%, la 50 10,3% contro 14,4%) e quasi tutte hanno **il 2022 negativo** (20, 36, 40, 50, 56, 96 e le lunghe sullo SPY): nel 2022 azioni e titoli di Stato sono scesi insieme. Una gamba di tendenza per classe esce dalla classe che scende e lascia il rendimento dei contanti.
* **Fonti**: forum Bogleheads, «HEDGEFUNDIE's excellent adventure» (febbraio 2019 e seguito; riassunto in `https://www.optimizedportfolio.com/hedgefundie-adventure/`): 55% UPRO (3× S&P 500) e 45% TMF (3× titoli di Stato a 20+ anni), ribilanciato ogni trimestre; nel 2022 ha perso circa il 40% (post r/Bogleheads di maggio 2022, letto nella ricerca web del 21 dicembre): il difetto noto è la mancanza di una regola per uscire. Ayres e Nalebuff, «Lifecycle Investing» (2010); Gayed e Bilello 2016 (prova 108, solo SPY); Hurst, Ooi e Pedersen 2017, «A Century of Evidence on Trend-Following Investing», *Journal of Portfolio Management*; Faber 2007, «A Quantitative Approach to Tactical Asset Allocation», *Journal of Wealth Management*. Video cercati il 21 dicembre su youtube.com (per esempio «200-Day MA Strategy: Rules & Backtest», `https://www.youtube.com/watch?v=dEZ6Wy_EYmU`, autore e data non letti): nessuno con regole su UPRO e TMF; nessuna regola presa da lì.
* **Chi perde dall'altra parte**: chi vende azioni e titoli di Stato nei crolli per margine (vendite forzate) e rientra tardi; il guadagno dei fondi a leva viene dal premio dei due mercati, la tendenza serve a non pagare il decadimento e i crolli lunghi.
* **Cercato nel registro** (per autore, titolo e parole UPRO, TMF, Hedgefundie, Bogleheads, tendenza): 108 (SSO e SPXL con la media a 200 giorni sullo SPY, rifugio contanti o IEF); 121 (fondi a leva sui segnali promossi); 28, 61, 73, 95 (tendenza e parità di rischio fra classi, **senza fondi a leva**; leva con margine solo in 95); 43 (corto dei fondi a leva). **Mai provato**: TMF e UGL, e la tendenza per gamba su tre classi con fondi a leva.
* **Stima del guadagno (non misura)**: V2 e V3 a 20-30% l'anno con discesa −30/−45% (la gamba azionaria tripla è dentro nei crolli veloci come il 2020: la media a 200 giorni è lenta); probabilità circa **20%** che almeno una variante faccia più dello SPY (14,4%) con discesa non oltre −34%; guadagno atteso circa **2 punti l'anno** (probabilità × circa 10 punti sopra lo SPY). I fondi a leva alzano le discese (prova 121).
* **Eseguibile su Alpaca**: sì, senza margine (la leva è nel fondo); quote frazionarie dei fondi quotati da verificare; con il conto da 1.000 € va bene. Scarto prudente 0,02% per lato (UPRO, TMF, TQQQ, SPY, TLT, GLD), 0,05% per UGL (scambi più bassi).

## Dati (Yahoo, `dati_comuni.giornalieri_yahoo`, fino al 31/12/2024)
UPRO, TMF, TQQQ, UGL (oro 2×), SPY, QQQ, TLT, GLD. Controllato il 21/12: TMF e UGL rispondono (storia dal 2009; UPRO e TQQQ già in `dati/p43_yahoo_*`); la media a 200 giorni è calcolata dal 2015. Contanti: `contanti.py` (il conto guadagna i contanti). Giorni senza prezzo di un fondo: la gamba sta ferma e si conta.

## Segnale e ordini
* Segnale deciso alla **chiusura del giorno t**; ordine all'**apertura di t+1** (Open aggiustato), scarto per lato come sopra.
* Gamba azionaria: SPY (o QQQ in V4) chiusura **sopra** la media semplice a 200 giorni → dentro; altrimenti contanti. Gamba titoli di Stato: TLT sopra la sua media a 200 giorni. Gamba oro: GLD sopra la sua. Nessuna banda.
* Pesi fissati dall'alto (nessuna stima dai dati); la quota di una gamba spenta resta in contanti (non va alle altre). Ribilancio ai pesi: il primo giorno di borsa del trimestre e ogni volta che una gamba cambia stato.

## Le varianti (6, tutte e sole queste)
| V | Gamba azionaria | Titoli di Stato | Oro | Note |
|---|---|---|---|---|
| V1 | UPRO 55% sempre | TMF 45% sempre | – | HFEA classico, ribilancio al trimestre (forum) |
| V2 | UPRO 55% con tendenza SPY | TMF 45% con tendenza TLT | – | HFEA con tendenza |
| V3 | UPRO 55% dentro quando la regola 34 è dentro **e** SPY sopra la media | TMF 45% con tendenza TLT | – | interruttore VIX |
| V4 | TQQQ 55% con tendenza QQQ | TMF 45% con tendenza TLT | – | Nasdaq al posto dell'S&P |
| V5 | UPRO 40% con tendenza | TMF 30% con tendenza | UGL 30% con tendenza GLD | tre classi |
| V6 | UPRO 55% con tendenza | – (contanti) | – | isola la gamba dei titoli di Stato |
Accanto (non varianti): UPRO tenuto, TMF tenuto, QQQ tenuto, SPY tenuto (QQQ batte lo SPY nel 2016-2024 col senno di poi: solo confronto), HFEA 40/60 originale.

## Misure, controllo, esame
* Su 2016-2024, stessi giorni dello SPY: annuo sul conto, discesa massima, Sharpe oltre i contanti, t robusto, anni non positivi, giorni dentro per gamba, cambi l'anno, costi pagati. **Criterio del proprietario**: annuo sopra lo SPY e sopra 14,4%, discesa non oltre quella dello SPY (−34%). **Esame** (`prova_001/esame.py` con `contanti=`, `stock/METODO.md`): Sharpe, t robusto da 3, ogni anno positivo, probabilità da 0,80 contro lo SPY. Dichiarato prima: il 2018 e il 2022 con ogni probabilità non sono positivi; criterio e esame si giudicano separati.
* **Controllo contro la fortuna**: per ogni gamba 200 serie di tendenza spostate in modo circolare di k giorni (k fra 21 e 250, seme 123) con lo stesso numero di giorni dentro; la tendenza vale se la variante vera sta sopra il 95° percentile delle spostate. Si guardano anche le differenze V2 − V1 (la tendenza aiuta?) e V6 − V2 (la gamba dei titoli di Stato aiuta?).
* **Quadratura**: V1 deve tornare ai rendimenti dei fondi pesati ricostruiti a parte (scarto 0,5 punti l'anno); un fondo mancante nel 2016 si scrive.
* **Versione per il periodo chiuso** (fissata ora): la variante con **annuo più alto fra quelle che passano il criterio del proprietario** nel 2016-2024; se nessuna passa, il periodo chiuso non si apre. Una volta sola (`vault.segna_apertura`).
* Famiglia **nuova «fondi a leva su più classi con tendenza»** (vicine 108, 121, 28, 61, 95).

## Cosa NON prova
TMF nel rialzo dei tassi 2022 è dentro il 2016-2024 (bene), ma il 2025-2026 resta chiuso; i fondi cambiano commissioni e contratti swap; la media a 200 giorni è lenta nei crolli come il 2020 (si vede nelle discese).

## Consegna
`RISULTATI.md` (al massimo 20 righe, «cosa può sbagliare» in cima), `varianti.csv` (6 righe + accanto), `prova.py`, `VERIFICA.md`, serie giornaliere in `risultati/`.
