# Prova 021: dopo la decisione di una banca centrale la valuta continua nella stessa direzione

Scritta il 1° gennaio 2027, prima di ogni calcolo di rendimento. Tipo: a evento, con un dato mai usato qui (il calendario delle decisioni).

## 1. Perché dovrebbe funzionare, e la fonte
* Una decisione che sorprende cambia il percorso atteso dei tassi. I grandi (fondi pensione, assicurazioni, tesorerie che si coprono) non riescono o non possono rifare le posizioni in un'ora: lo fanno nelle ore e nei giorni dopo, e il prezzo continua.
  **Chi paga**: chi deve aspettare comitati e limiti, e chi scommette sul ritorno immediato.
* Fonti: «Unconventional Monetary Policy and the Dollar: Conventional Signs, Unconventional Magnitudes», International Journal of Central Banking, vol. 14 n. 5 (ijcb.org/sites/default/files/journal/v14n5/ijcb-v14n5-unconventional-monetary-policy-and-dollar-conventional-signs-unconventional-magnitudes.pdf):
  dal riassunto della ricerca, dopo una sorpresa il dollaro si muove nell'ora e **ancora il giorno dopo**. Dati americani, politica non convenzionale, prima del nostro periodo. Estendere ad altre banche e ad altri anni è nostro.
* Perché medio: uno studio solo, su una banca.
* Parente: forex 12 (candela forte all'ora dei dati economici). Domanda diversa: qui solo le **decisioni dei tassi**, con calendario, misurate sulla valuta contro un paniere e tenute fino al giorno dopo.

## 2. Dati
* Prezzi a un minuto HistData 2016-2024, spese da `spese.py`.
* **Calendario delle decisioni programmate 2016-2024** con data e ora di annuncio, dai siti delle banche (controllo del 1° gennaio 2027: rispondono Riserva federale, Banca centrale europea, Banca d'Inghilterra con il foglio dei voti, Banca del Giappone, Banca d'Australia, Banca nazionale svizzera, Riksbank, Norges Bank).
  Nuova Zelanda e Canada rifiutano la richiesta da qui (403): **restano fuori**, deciso ora. Va salvato in `dati/p021/` con l'indirizzo di ogni riga, **prima** di ogni rendimento, senza leggere commenti sui mercati.
* Ora di annuncio: quella scritta dalla banca, nel suo fuso, con la sua ora legale (comprese le modifiche negli anni). Banca del Giappone non ha un'ora fissa: si usa la finestra **11:00-14:00 di Tokyo**. Le riunioni d'emergenza fuori calendario **non** si contano.
* Se per una banca il calendario 2016-2024 non si completa, la banca resta fuori (scritto prima dei rendimenti).

## 3. Valute e coppie
* **Gruppo che si giudica: le 8 valute** USD, EUR, GBP, JPY, CHF, AUD, SEK, NOK (la loro banca decide).
* **Paniere**: la valuta che decide contro le altre sei fra USD, EUR, GBP, JPY, CHF, AUD, NZD, CAD (sette se la valuta è SEK o NOK: allora contro USD, EUR, GBP, JPY, CHF, AUD), in parti uguali, con le coppie che esistono nell'elenco; SEK e NOK solo contro USD ed EUR, che sono le loro coppie.
* Accanto: ogni valuta da sola; peso messicano e rand (banche del Messico e del Sudafrica), fuori dal giudizio.

## 4. Segnale
* Movimento della valuta: media dei rendimenti logaritmici delle coppie del paniere (col segno della valuta), dall'ultimo prezzo **prima** dell'ora di annuncio a quello **60 minuti dopo** (per il Giappone: dalle 11:00 alle 14:00 di Tokyo).
* **Segnale** se il valore assoluto supera **2 volte** la mediana del valore assoluto dello stesso movimento alla stessa ora locale nei 60 giorni di scambio precedenti senza decisione di quella banca. Lato = il segno del movimento.
* Se manca il prezzo in più di metà delle coppie del paniere, niente.

## 5. Entrata e uscita
* Entrata a mercato al primo prezzo del minuto dopo la fine della finestra (entro 5 minuti, altrimenti quella coppia salta). Acquisto a `vendita × (1 + differenza)`, vendita al prezzo di vendita, più lo scarto. Se la finestra finisce dopo le 16:00 di venerdì, niente.
* **Uscita alle 16:00 di New York del giorno di scambio dopo** quello dell'entrata (se è venerdì, il lunedì). Nessuno stop (una sola notte o un fine settimana); si scrive la perdita peggiore. Se manca il prezzo, al primo dopo.
* Interessi `spese.notte` per ogni notte attraversata. Entro 5 minuti dall'annuncio non si scambia mai; se un'entrata o uscita cade entro 5 minuti da un altro dato forte, differenza e scarto per 3.

## 6. Quote e leva
Conto di 10.000 $. Ogni evento vale **2,4 volte il conto**, diviso in parti uguali fra le coppie del paniere. Più eventi aperti insieme: somma al massimo **5 volte** (le quote nuove si riducono). Stessa ora per due banche: ognuna il suo paniere. Valuta da sola: stesse quote.

## 7. Versioni
* **A (fissata)**: uscita alle 16:00 di New York del giorno dopo.
* B: uscita alle 16:00 di New York del primo 16:00 dopo l'entrata (stesso giorno o giorno dopo per gli annunci in Asia).
* C: uscita alle 16:00 di New York del terzo giorno di scambio dopo l'entrata.

## 8. Il conto a mente (ipotesi dichiarate)
* Stima, **non contata** (il calendario non è ancora raccolto): circa 60 decisioni l'anno fra le 8 banche, un terzo supera la soglia: **circa 20 operazioni di paniere l'anno**, 180 in nove anni.
* Se la continuazione media sul paniere è 0,15% e spesa più interessi 0,03%: 20 × 0,12% × 2,4 = **circa 6% l'anno**. Il numero dello studio riguarda sorprese americane grandi (0,8% il giorno dopo nel riassunto): qui si assume molto meno. Con oscillazione di 0,4% per evento il t verrebbe circa 4. Probabilità che passi: **circa 7%**.
* Come può chiudere in guadagno ogni anno: 20 scommesse indipendenti l'anno con vantaggio di circa un terzo dell'oscillazione danno un anno negativo circa una volta su dieci per anno: **su nove anni è il punto più fragile** e va detto subito.

## 9. Esame, secondo periodo, cosa la fa fallire
* Serie del conto per ogni giorno di `calendario()`. **Esame** (`esame.py`): netto positivo; **nessun anno del 2016-2024 in perdita**; t robusto almeno 3; probabilità almeno 0,80 contando le versioni di questa prova. Si giudica A sulle 8 banche.
* Accanto: ogni banca da sola; i giorni 7 ottobre 2016, 3 gennaio 2019, 5 agosto 2024; quota del guadagno da una sola valuta; differenza doppia.
* **2025-2026**: stesso codice e calendario delle stesse banche, versione A; netto positivo, Sharpe almeno metà, discesa non oltre 1,5 volte.
* **Fallisce se**: il movimento della prima ora è già tutto; torna indietro il giorno dopo; il guadagno viene solo dal 2022 o da una banca; meno di 100 eventi in nove anni (allora non si può giudicare: dirlo).

## Chiuso prima del calcolo (sessione principale, 1° gennaio 2027)
* Dove le regole qui sopra non dicono altro valgono le «Scelte fisse» di `forex/README.md`. La differenza si paga una volta sola per giro.
* Accanto all'esame, `mesi_in_guadagno` (quanti mesi su 100 chiudono in guadagno).
* Il calendario si scrive in `forex/ricerca/prova_021/calendario.csv` (banca, data, ora locale dell'annuncio, indirizzo della pagina): sono date pubbliche, servono a chi rivede. Si salva prima di ogni prezzo.
* Le riunioni programmate poi annullate o spostate si segnano com'erano decise prima; quelle d'emergenza restano fuori.
