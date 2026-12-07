# Scheda I155 — il premio del volume alto dopo una settimana di scambi insoliti

Scritta il 7 dicembre 2026 **prima di qualsiasi calcolo** su questa idea, con le regole comuni di `prove/BANCO.md`. Idea I155 di
`REGISTRO.md`, lotto 1 della coda della prova sui dati. Conta come **2 prove** (da sola e nella miscela).

## 1. L'idea e la fonte

Una settimana con molti più scambi del solito fa conoscere l'azione a più persone, che poi la comprano: il prezzo sale nelle settimane
dopo. Una settimana insolitamente tranquilla fa il contrario.

* Gervais, Kaniel e Mingelgrin, «The High Volume Return Premium», bozza del Rodney L. White Center (Wharton) n. 001-99, 1999:
  https://rodneywhitecenter.wharton.upenn.edu/wp-content/uploads/2014/04/9901.pdf (sezioni 2-3, tabelle 2 e 3); pubblicato nel
  *Journal of Finance* 2001.
* Kaniel, Ozoguz e Starks, «The high volume return premium: Cross-country evidence», *Journal of Financial Economics* 103 (2012).

## 2. La forma

**A**, passo **mensile**, con il segnale **settimanale** dello studio (una settimana contro le 9 prima; tenuta di 20 giorni di borsa,
cioè circa un mese).

## 3. Il segnale esatto

* **Quando:** alla chiusura dell'ultimo giorno di borsa di ogni mese (giorno D).
* **Il volume in dollari** di ogni giorno: chiusura non rettificata × volume non rettificato (tutte le borse, Alpaca).
* **Le settimane:** blocchi di 5 giorni di borsa contati all'indietro da D: il blocco 1 sono gli ultimi 5 giorni fino a D, i blocchi da 2
  a 10 i 45 giorni prima. V_k = somma del volume in dollari del blocco k. Servono tutti i 50 giorni.
* **Il segnale** = V_1 / media(V_2, …, V_10).
* **Il verso:** si compra il 20% con il segnale **più alto** (settimana con volume insolitamente alto), si vende allo scoperto il 20% **più
  basso**; al massimo 50 per lato.

## 4. I dati

* Barre giornaliere di Alpaca nel lavoro di GitHub (volume di tutte le borse). Nessun caricatore nuovo.
* 50 giorni di borsa dal 4 gennaio 2016 bastano a metà marzo: decisioni da fine **marzo 2016** a fine novembre 2024.

## 5. La famiglia

**Nuova: «volume insolito»** (l'attenzione misurata con gli scambi).

## 6. La previsione scritta prima (non decide)

Scettico del 7 dicembre (`IDEE_DA_SSRN_CATALOGO.md`, sezione 4, riga 29): t **circa 0** con i costi (da −0,9 a +0,7 per la variante
migliore, il solo lato comprato coperto con lo SPY); con i costi doppi da −0,9 a −2,5. Nello studio, versione settimanale, grandi: +0,90%
a 20 giorni (t 4,93), 1963-1996.

## 7. I punti che la forma lascia aperti, chiusi prima

* **Il rapporto con la media delle 9 settimane** al posto della regola dello studio («la settimana è la più alta delle 10», il 10% più
  alto di 10 valori): la regola dello studio dà due gruppi di sì o no, la forma A chiede un ordinamento; il rapporto ordina nello stesso
  verso.
* **La formazione solo a fine mese:** lo studio forma ogni giorno o settimana; qui la settimana è sempre l'ultima del mese.
* **Entrambi i lati** (la costruzione «a investimento zero» dello studio), non il solo lato comprato coperto con lo SPY che lo scettico
  dava come migliore: una sola variante, quella dello studio.
* **Nessun filtro** sul rendimento della settimana (la variante «rendimento normale» dello studio non si usa).
