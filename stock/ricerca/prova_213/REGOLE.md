# Prova 213: ciò che va bene in questo mese del calendario (stagionalità fra titoli e fra settori)

Regole scritte il 29 dicembre 2026, prima di ogni calcolo di rendimento. Ogni strategia è indipendente (`REGOLE_COMUNI.md`, sezione 4).

## Perché dovrebbe funzionare
Chi è andato meglio degli altri in un certo mese tende a rifarlo nello stesso mese degli anni dopo. I motivi proposti sono flussi e notizie che tornano a
calendario (conti, dividendi, domanda stagionale, vendite per tasse, cambi di umore): chi deve scambiare in quel mese paga, chi arriva prima incassa.

Fonti:
* Heston e Sadka, «Seasonality in the cross-section of stock returns», Journal of Financial Economics, 2008 (w4.stern.nyu.edu/finance/docs/pdfs/Seminars/063f-sadka.pdf).
* Keloharju, Linnainmaa, Nyberg, «Return Seasonalities», Journal of Finance, 2016 (la trovano anche fra settori, paesi e materie prime).
* Video: «Research Overview: Stock Return Seasonality» (youtube.com/watch?v=xnTroYH2qxQ), solo rassegna, senza regole di entrata e uscita.
Studi vecchi: dopo la pubblicazione possono reggere meno; non ho trovato una misura pulita sui grandi titoli dopo il 2010.

Parenti per nome: 195 (mese dei conti), 102 (vendi a maggio), 11 (tendenza fra settori), 136 (gennaio). Domanda diversa: l'ordine fra titoli secondo lo
**stesso mese del calendario** negli anni prima.

## Dati (gratuiti)
* V1: prezzi mensili rettificati di Yahoo fino al 31 dicembre 2024 (controllati il 29 dicembre: XLE dal 1998, EWJ dal 1996, KBE dal 2005, XOP dal 2006).
* V2: barre Alpaca dal 2016 (anche società uscite), `rettifiche.correggi()`, via le barre a volume zero, società da `legame.py`.
* SPY dalle stesse fonti; contanti da `stock/ricerca/contanti.py`.

## Universo
* V1, fondi di settore e industria (lista chiusa): XLB XLE XLF XLI XLK XLP XLU XLV XLY IYR IYZ VNQ IBB XBI SOXX IGV IYT ITA IHI KBE KRE KIE XHB ITB XME XOP OIH XRT GDX.
  Un fondo entra quando ha 5 anni dello stesso mese.
* V2, le 500 azioni ordinarie americane con più scambio in dollari nei 12 mesi prima, prezzo almeno 5 $ (lista rifatta ogni mese).

## Segnale, esecuzione, quote
* Segnale del mese m, noto alla chiusura dell'ultima seduta del mese prima (usa solo anni precedenti): per ogni titolo, la media negli anni prima di
  (suo rendimento nel mese m meno la media dell'universo in quel mese m). V1: fino a 10 anni, minimo 5. V2: tutti gli anni dal 2016, minimo 3.
* Entrata e uscita: aste di chiusura dell'ultima seduta del mese; si tiene un mese. Si scambia solo la differenza con il portafoglio del mese prima.
* V1: 100% nei 5 fondi col segnale più alto, parti uguali.
* V2: 70% SPY più 30% nelle 50 azioni col segnale più alto, parti uguali. Fino a dicembre 2018 (mancano 3 anni) è 100% SPY.
* Spese per lato: V1 0,05% (0,02% sui fondi fra i 100 titoli più scambiati); V2 0,02% fra i 100 più scambiati, 0,05% le altre; tasse SEC e FINRA; dividendi incassati.

## Versioni (due, scritte ora; fissata V1)
V1 (fondi) e V2 (azioni).

## Lettura scritta prima (2016-2024)
V1 passa solo se valgono tutte:
1. rendimento annuo composto sopra lo SPY degli stessi giorni **e** discesa più grande non peggiore (criterio del proprietario);
2. probabilità, con lo sconto per le 2 versioni, che lo Sharpe di V1 sia sopra quello dello SPY almeno 0,80 (`prova_001/esame.py`, `esame(x, confronto=spy, contanti=c, sharpe_versioni=[V1,V2], n_versioni=2)`);
3. la serie differenza V1 meno SPY, con lo sconto per le 2 versioni, ha probabilità almeno 0,80 (`n_versioni=2`).
4. con il segnale rimescolato (sotto) la condizione 1 passa al massimo in 5 giri su 100.
Accanto, sempre riportato e fuori dalla lettura: l'esame intero (ogni anno positivo, t da 3), come dice `stock/VAULT.md` (23 dicembre 2026).
Si riportano le due versioni. Controllo per informazione (fuori dall'esame): stessa V1 ordinata con gli **altri** 11 mesi al posto del mese m.
**Segnale rimescolato**: 1.000 volte, il mese m si ordina con il segnale di un mese del calendario pescato a caso (una permutazione dei 12 mesi per giro,
senza punti fissi); si conta quante volte passano le condizioni 1, 2 e 3, e la 1 da sola.

## Periodo chiuso (solo se passa e il revisore dice PASS)
Stesso codice, solo V1: nel 2025-2026 rende più dello SPY degli stessi giorni con discesa non peggiore.

## Cosa la farebbe fallire
Effetto consumato dopo la pubblicazione; fra soli 29 fondi il segnale è quasi rumore; 5 fondi hanno discese più forti dello SPY.

## Stima di chi propone (giudizio, non misura)
Se riesce: 1-3 punti l'anno sopra lo SPY. Probabilità di passare il criterio del proprietario 0,2; tutta la lettura 0,07.

## Correzione prima del calcolo (sessione principale, 29 dicembre 2026)
La condizione 2 chiedeva l'esame intero, con ogni anno positivo: per `stock/VAULT.md` quello si riporta accanto, e la lettura è il criterio del proprietario più la probabilità. Aggiunta la soglia del segnale
rimescolato (condizione 4). Nessun rendimento guardato.
