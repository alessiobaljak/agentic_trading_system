# Prova 87: i cambi del dividendo (chi lo alza, chi lo taglia), coperti con lo SPY (regole scritte prima del calcolo, 17 dicembre 2026)

## Perché
Un'azienda alza il dividendo solo se pensa di poter pagare quel livello per anni, e lo taglia solo se costretta: il dividendo è un messaggio dei dirigenti sugli utili futuri (Lintner 1956; Michaely, Thaler e Womack 1995, «Price reactions to dividend initiations and omissions», *Journal of Finance* 50(2); Boehme e Sorescu 2002, *Journal of Finance* 57(2), dicono che la spinta dopo l'annuncio si è ridotta: da ricontrollare, non letti per intero). Chi perde dall'altra parte: chi vende un'azione che ha appena alzato il dividendo senza leggerlo come notizia, e chi non vende subito un'azienda che taglia. La posizione dura un trimestre (rotazione bassa) e funziona nei rialzi e nei cali perché è coperta con lo SPY.
**Cercato nel registro** («dividendo», «Lintner», «Michaely», «aumento», 15, 22, 23): la **15** è il mese in cui si paga il dividendo (bocciata); la **22** e la **23** riacquisti e bilanci; il 46 e il 18 non hanno variazioni del dividendo. Mai provata la **variazione** del dividendo. **Famiglia nuova: «cambi del dividendo» (vicine: 15 e 23).**
Stima nostra: se regge, +2-3 punti l'anno oltre i contanti con Sharpe vicino a 0,5 (il lato corto dei tagli è piccolo); probabilità 0,04 (la spinta si è ridotta dopo la pubblicazione e i tagli sono pochi); guadagno atteso circa 0,10. **Ordine: secondo.** La domanda vera è se l'azione continua a salire per mesi dopo un aumento già noto.

## Dati (verificati, nessun rendimento)
`stock/ricerca/dati/chiuso_p15_dividendi_alpaca.csv.gz` (colonne `symbol, ex_date, process_date, rate, special, foreign`; si usano solo le righe con `ex_date` fino al 31/12/2024: 22.369 righe, 828 simboli, 2.342-2.677 righe l'anno 2016-2024, 0 `rate` vuoti; 111 speciali e 1.870 estere, **escluse**). Prezzi: `dati_comuni.giornalieri_universo(500)` e `universo_mensile(500)` (le 500 azioni più scambiate in dollari del mese prima, fondi esclusi); contanti `contanti_giornalieri(indice)`; SPY `dati/SPY.csv`. Nessun dato nuovo da scaricare. Il dato è l'**ex_date**: il dividendo si conosce da prima (alla dichiarazione), quindi leggerlo all'ex_date è in ritardo e prudente. Per i corti fuori dalle 500 più scambiate (non ne servono) vale `dati/titoli_alpaca.csv` (vendibile oggi, non storico: limite scritto).

## Segnale (ogni fine trimestre)
Decisioni all'ultimo giorno di borsa di marzo, giugno, settembre e dicembre, dal **30 giugno 2017**: ogni titolo dell'universo del mese con **almeno 2 stacchi regolari** negli ultimi 13 mesi. `rate_ora` = il tasso dell'ultimo stacco regolare con `ex_date` ≤ giorno della decisione; `rate_prima` = quello dell'ultimo stacco regolare con `ex_date` ≤ giorno della decisione − 330 giorni (se manca, il titolo non entra). **d = rate_ora / rate_prima − 1.** Il 2016 non decide (serve un anno di storia): gli anni giudicati sono 2017 (da luglio) - 2024; l'anno 2017 si legge come mezzo anno e si dice.
Ordine all'**apertura** del giorno dopo, tenuta fino all'apertura della decisione del trimestre dopo; pesi uguali dentro ogni gamba, nessun titolo oltre il 10% della gamba.

## Costi
0,01% per lato a mercato all'apertura + 0,02% di scarto sui titoli (0,01% su SPY) come le prove 4 e 31, più la tassa SEC sulle vendite; prestito del corto 1% l'anno sullo SPY e 2% sui titoli (accanto 0%/3%). Si paga solo quando la posizione cambia.

## Varianti (5, tutte e sole queste)
1. **Lungo i dividendi che crescono, coperto con lo SPY**: lungo il quinto più alto di `d` fra i titoli con `d > 0` (almeno 10 titoli, se meno quel trimestre si sta fuori), corto SPY per lo stesso valore, dollaro per dollaro.
2. **Lungo e corto**: come la 1 e **venduti allo scoperto** i titoli con `d ≤ −10%` (tagli; almeno 5 titoli, se meno la gamba corta è lo SPY); le due gambe dello stesso valore.
3. **Aumenti forti**: lungo i titoli con `d ≥ +10%` (tutti, non il quinto), coperto con lo SPY.
4. **Tagli da soli**: corto i titoli con `d ≤ −10%`, lungo SPY per lo stesso valore (il lato della cattiva notizia).
5. **Controllo a caso**: 1.000 estrazioni (seme 7) dei titoli della gamba lunga della 1 fra i titoli con `d` calcolabile, stesso numero per trimestre, coperti con lo SPY; la 1 si confronta con la distribuzione.
Perché 5: la base (1), il lato corto aggiunto (2), la soglia fissa (3), il lato dei tagli da solo (4), il caso (5). Nessuna soglia ritoccata dopo.

## L'esame (luglio 2017 - 31 dicembre 2024, contro lo SPY tenuto)
`stock/ricerca/prova_001/esame.py` **con `contanti=contanti_giornalieri(indice)`**. Tipo di serie: **in pari (lunga e corta dello stesso valore), già oltre i contanti, tipo E**, come la 13 e la 61. Sharpe, t robusto da 3, probabilità con sconto **N = 7** (5 + le famiglie vicine 15 e 23; accanto, senza giudicare, N = 5 e N = tutte fino alla 85) almeno 0,80; **ogni anno solare positivo**; la 1 sopra il 90° percentile del controllo (5); batte lo SPY tenuto con probabilità almeno 0,80 **oppure** (la strategia è in pari: l'obiettivo è quello della regola del 15 dicembre) batte la base accanto allo SPY con quote fisse 20/80, scritto qui solo come lettura accanto.
Accanto, senza giudicare: titoli per gamba per trimestre; `d` medio delle gambe; guadagno medio per trimestre e quota di trimestri positivi; anni 2018, 2020, 2022; beta rispetto allo SPY (dovrebbe stare fra −0,2 e +0,2: se no, lo si dice); contributo delle gambe da sole (lungo contro SPY, corto contro SPY).
Il periodo chiuso (dal 1/1/2025) non si legge (`VAULT.md`).

## Cosa si consegna
`prova.py`, `RISULTATI.md` (max 25 righe, «cosa può sbagliare» in cima), `varianti.csv` (5 righe), `risultati/controllo_dati.md` (righe usate, titoli per trimestre, righe senza `rate_prima`), test: nessuno stacco con `ex_date` dopo la decisione; `rate_prima` è l'ultimo stacco regolare a 330 giorni o più; speciali ed estere escluse; ordine all'apertura del giorno dopo; le due gambe dello stesso valore; il prestito paga i corti; controllo a caso con seme 7; nessun dato dopo il 31/12/2024.

## Nota della sessione principale (17 dicembre 2026, prima del calcolo)
Decidono l'esame comune (`prova_001/esame.py` con `contanti=`, «ogni anno positivo») e il confronto con lo SPY con probabilità 0,80. La
«regola delle compagne» (base 20/80) è una decisione dell'area crypto: qui si calcola e si scrive solo accanto, non decide. N come scritto sopra.
Tassi: i file già in `stock/ricerca/dati/` (p61_fred_DFF.csv, p61_fred_DTB3.csv), niente scarichi da FRED.
