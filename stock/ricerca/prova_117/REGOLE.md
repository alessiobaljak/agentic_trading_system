# Prova 117: La notte fra azioni dentro ogni settore, senza la scommessa sul settore (regole scritte prima del calcolo, 20 dicembre 2026)

**Dichiarazione 1: il segnale è GIÀ STATO VISTO.** È la media delle notti degli ultimi W = 252 giorni delle prove 6 (variante 3), 12 e 13. Nessun
segnale nuovo, nessuna finestra nuova: **famiglia «notte fra azioni»** (il conteggio delle famiglie non sale). Cambia solo come si scelgono lunghe
e corte. Costi d'asta, dati, universo, orari: quelli della prova 13 (variante 1, C_posizioni, `prova_013/risultati/costi_asta.csv`, non rimisurati).
**Dichiarazione 2: il periodo chiuso 2025-2026 della prova 13 è GIÀ STATO APERTO** (`prova_013/CHIUSO_2025_2026.md`) e la sessione ha visto che nel
2025-2026 le notti della 13 seguono la differenza chip meno software. Il periodo chiuso della 117 si potrà aprire, ma **non è una prova pulita**:
vale come conferma debole, non come prova indipendente. Il giudizio vero è il 2016-2024. Anche i giorni 2016-2024 sono gli stessi della 13.

## L'idea e il perché
Domanda (20 dicembre 2026): il guadagno della notte resta se si toglie la scommessa sul settore? Fatto visto: nel 2025-2026 le notti della 13
hanno correlazione con (SMH meno IGV, chip meno software) di 0,47 nel 2025 e 0,86 nel 2026, e con lo SPY di notte 0,69 e 0,62; le lunghe del
18/12/2026 sono quasi tutte chip, server, minatori di Bitcoin; le corte software e consumi. Se il segnale è solo «chi sta nel settore caldo», dentro
il settore sparisce. Scegliere dentro il gruppo è la forma classica per togliere il settore da un fattore (Moskowitz e Grinblatt 1999, *Journal of
Finance*, «Do industries explain momentum?»; Lou, Polk e Skouras 2019 lavorano sui titoli, non sui settori). Chi perde dall'altra parte è la stessa
tesi della 6 (chi vende alla chiusura per non tenere il rischio di notte); qui la tesi vale solo se vale anche fra titoli dello stesso mestiere.

## Dati, universo, segnale (identici alla 13)
* Universo: `dati_comuni.universo_mensile(500)`, `giornalieri_universo(500)`, prezzi aggiustati, un titolo entra se la chiusura prima del segnale è
  almeno 5 $; titoli con meno di 60 giorni di storia esclusi. Solo fino al 31 dicembre 2024 (`stock/VAULT.md`).
* Segnale alla chiusura di t−1: media delle notti (apertura aggiustata / chiusura aggiustata precedente − 1) dei 252 giorni già conclusi.
  Parità: ordine alfabetico. Entrata all'asta di chiusura di t−1, uscita all'asta d'apertura di t. Il venerdì il fine settimana è una notte sola.
* Costi: C_posizioni della 13 (zero se negativo) per gruppo (le 100 più scambiate / le altre 400, mediana a 60 giorni) e per asta, ogni notte su
  tutti i titoli in posizione; tassa SEC 0,00206% sulle vendite; prestito dei corti 3% l'anno sul valore venduto, giorni di calendario (come la 13,
  per poter confrontare). Per la regola «fare più dello SPY» con leva vedi sotto.

## I settori
* **Codice**: `stock/ricerca/dati/sec_sic.csv` (colonne cik, sic) unito a `dati/p22_sec/simboli_cik.json` (simbolo → cik), come la prova 91
  (`prova_091/prova.py` righe 140-150). Gruppi a 2 cifre del SIC, poi a 3 cifre. Il codice è quello di **oggi** (limite dichiarato: un titolo che ha
  cambiato mestiere è classificato col mestiere nuovo; nessuno sguardo nel futuro sul segnale, ma una piccola fuga sul gruppo).
* **Copertura misurata prima di scrivere** (solo conteggio, nessun rendimento): sull'universo della 13 (1472 titoli diversi nel 2016-2024) 1298 hanno
  un codice (88%); in titoli-mese la quota con codice è **95,3%**. Mediana per mese: 52 gruppi a 2 cifre, 22 con almeno 6 membri; 123 gruppi a 3
  cifre, 33 con almeno 4 membri; i titoli in gruppi a 3 cifre con almeno 4 membri sono il 69% dei titoli con codice.
* **Titoli senza codice**: restano fuori dalle varianti per settore (non si scelgono, non si inventa un codice); si scrive per mese quanti sono e
  quanti giorni hanno meno di 40 titoli in posizione. Nella 13 di riferimento (V1) restano dentro come sempre.
* **Quanti per gruppo**: in un gruppo con n membri (col codice, nel mese, con segnale) si prendono k = floor(0,2 × n) lunghe (segnale più alto) e le
  stesse k corte (segnale più basso). Gruppi con k = 0 (n sotto 5) non entrano. K = somma dei k. Peso di ogni titolo 0,5/K (0,5 lungo e 0,5 corto in
  totale, come la 13): dentro ogni gruppo lunghe e corte sono sempre uguali in numero, quindi il peso netto di ogni gruppo è zero. Si scrive K medio
  (la 13 ne ha 50 per lato).
* Il segnale non si ricalcola per gruppo: è lo stesso segnale (media delle notti), solo l'ordine è dentro il gruppo.

## Le varianti (al massimo 6, tutte e sole queste; numero fisso)
| Nº | Nome | Come si scelgono lunghe e corte | Peso |
|---|---|---|---|
| V1 | La 13 originale (riferimento) | 50 migliori e 50 peggiori su tutto l'universo, rifatta con questo codice | 0,5 / 0,5 |
| V2 | Dentro il settore, 2 cifre | k = floor(0,2 n) per gruppo SIC a 2 cifre | 0,5 / 0,5 |
| V3 | Dentro il settore, 3 cifre | come V2 con 3 cifre (gruppi con n da 5) | 0,5 / 0,5 |
| V4 | Dentro il settore 2 cifre, neutra alla borsa | come V2 | lunghe 0,5; corte 0,5 × βL/βC, dove βL e βC sono i beta di notte medi (pesati) delle lunghe e delle corte, ciascuno da una regressione della notte del titolo sulla notte dello SPY nei 252 giorni prima (stessa finestra del segnale, solo notti concluse). Peso corte limitato fra 0,25 e 1,0; se βC ≤ 0,1 o βL ≤ 0 si usa 0,5 e si conta il giorno |
| V5 | La 13 neutra alla borsa, senza settori | come V1 | come V4, per separare l'effetto beta da quello del settore |
| V6 | Controllo a caso (settori mescolati) | come V2, ma il codice di ogni titolo è permutato a caso fra i titoli (una sola permutazione per titolo, tenuta per tutto il periodo, seme 117; i gruppi hanno le stesse dimensioni) | 0,5 / 0,5 |

Vietato cambiare W, la quota 0,2, i limiti 0,25-1,0, il numero 6.
**Come si legge**: V2 e V3 contro V1 e V6 dicono se il settore conta; V6 deve somigliare a V1 (tolta la struttura, resta la notte di tutti); V4 contro V5
dice quanto vale il beta dopo aver tolto il settore.

## L'esame (come la 13, scritto prima)
* Rendimenti giornalieri netti, giorni di borsa 2016-2024. Niente sconto per le prove. Probabilità che lo Sharpe oltre i contanti sia sopra 0 sui
  giorni efficaci (ritardi di 20 giorni, controllo a 65) almeno **0,80**; anni solari positivi **tutti**; t robusto (ritardi di 20) almeno **3**;
  batte lo SPY tenuto negli stessi giorni (Sharpe, probabilità 0,80) e beta verso lo SPY fra −0,3 e +0,3. Si scrivono: rendimento annuo, Sharpe,
  discesa più grande, beta, alfa con il suo t, giorni in guadagno, 5 anni peggiori, 2020-2024 a parte, risultato senza costi.
* **Due misure nuove (scritte prima)**:
  1. Correlazione dei rendimenti di notte della variante con (SMH meno IGV, di notte) e con lo SPY di notte, **anno per anno** 2016-2024 (e, nel
     periodo chiuso, 2025 e 2026), per ogni variante. Lettura scritta prima: «la scommessa sul settore è tolta» se la correlazione con
     (SMH − IGV) di V2 o V3 ha valore assoluto sotto 0,2 in ogni anno dove quella di V1 è sopra 0,3; con lo SPY, sotto 0,2 per V4. Si scrive anche
     se il rendimento resta: «il guadagno resta» se lo Sharpe di V2 o V3 è almeno metà di quello di V1 e il t robusto almeno 2.
  2. **Regola del proprietario del 20 dicembre «fare più dello SPY»**: rendimento annuo sul conto più alto di quello dello SPY nel 2016-2024 (stessi
     giorni), calcolato (a) senza leva e (b) con leva L = 1,5 e 2 (pesi × L). Il debito per comprare oltre il 100% costa 6,75% l'anno su 360 giorni
     (`stock/README.md`): le lunghe valgono 0,5 L del conto (con L ≤ 2 non superano il 100%), quindi il debito è zero; per prudenza si scrive anche il
     caso con il debito del 6,75% sull'intero valore delle lunghe. Il prestito dei corti resta 3% (come la 13). Costi, tasse e prestito crescono con L.
     Anche anni positivi, discesa e Sharpe si rifanno con la leva. «Fa più dello SPY» vale solo se il rendimento annuo con L ≤ 2 è sopra lo SPY
     **e** t e anni positivi reggono.
* Passa una variante solo se soddisfa tutto l'esame. Ogni variante si registra, anche fallita. Famiglia già conteggiata: nessun aumento di N.
* **Cosa non prova**: gli ordini d'asta sul demo (come la 13); il codice SIC di oggi su dati del passato; il costo d'asta dei titoli piccoli di ogni
  settore (le lunghe e corte per settore pescano più spesso fuori dalle prime 100 azioni: si scrive la quota delle posizioni per gruppo di costo).

## Il periodo chiuso (scritto prima)
Resta chiuso (`stock/VAULT.md`). Si apre una volta sola, per la variante che passa esame e revisione, con lo stesso codice: da 1° gennaio 2025
rendimento netto positivo, Sharpe almeno metà di quello di sviluppo, discesa più grande non oltre 1,5 volte, Sharpe sopra lo SPY, beta fra −0,3 e
+0,3. **Non è pulito**: la 13 su quel periodo è già stata vista e i settori caldi del 2025-2026 sono noti; il risultato si legge come conferma debole
(vedi dichiarazione 2).

## Cosa si consegna
`RISULTATI.md` (al massimo 20 righe), `varianti.csv` (6 righe), `prova.py` (riusa i dati della 13: nessun scarico nuovo salvo SMH e IGV), serie dei
rendimenti per variante, tabella delle correlazioni per anno, tabella della copertura SIC per mese, `VERIFICA.md` con le ambiguità chiuse prima del
calcolo (per esempio: titolo con meno di 252 notti per il beta: escluso dal beta e dal segnale, come nella 13).
**Dati che servono**: tutti già in casa (`sec_sic.csv`, `simboli_cik.json`, giornalieri dell'universo, SPY); SMH e IGV giornalieri da scaricare
gratis da Alpaca per la misura di correlazione. Nessun costo.
