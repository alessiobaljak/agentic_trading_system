# Prova 007: si compra la valuta il cui rendimento a due anni è salito di più

Scritta il 1° gennaio 2027 (strategy-scout-forex), prima di ogni calcolo. Nessun rendimento guardato. Nessun risultato di altre strategie aperto.

## Perché dovrebbe funzionare
Il rendimento dei titoli di Stato a due anni dice cosa il mercato si aspetta dalla banca centrale nei mesi che vengono. Quando sale in un paese più che negli altri, i grandi investitori spostano i soldi lì lentamente (mandati, coperture decise a scadenze fisse, comitati): il cambio si muove a tappe e non tutto il giorno stesso. Chi paga: chi ribilancia e si copre con il calendario e non con la notizia.

Fonte: Andrew Ang e Joseph S. Chen, «Yield curve predictors of foreign exchange returns» (bozza del 13 marzo 2010, Columbia). Dal riassunto: le **variazioni** dei tassi e delle differenze fra scadenze prevedono i rendimenti delle valute fino a 12 mesi, con poca parentela con il guadagno sugli interessi. Il rapporto fra guadagno e oscillazione di 0,81 viene da un riassunto di una ricerca web. **Non ho letto il testo intero** (la pagina non rispondeva): le finestre e il titolo di Stato qui sotto sono scelte nostre, non dello studio. Lo studio è su dati vecchi.

Parente: forex 4 (differenza dei tassi, cioè il **livello**). Domanda diversa: la **variazione** recente del rendimento di mercato a due anni.

## Dati (gratuiti, senza chiave)
| Valuta | Serie | Dove | Controllo del 1° gennaio 2027 |
|---|---|---|---|
| USD | 2 anni | home.treasury.gov, «daily treasury rates», un file per anno | risponde, colonna «2 Yr» (2016) |
| EUR | 2 anni, titoli tedeschi | api.statistiken.bundesbank.de, serie `BBSIS.D.I.ZST.ZI.EUR.S1311.B.A604.R02XX.R.A.A._Z._Z.A` | risponde (2016) |
| GBP | 2 anni, curva nominale giornaliera | bankofengland.co.uk, `glcnominalddata.zip` | scaricabile (39 MB), fogli non ancora letti |
| JPY | 2 anni | mof.go.jp, `jgbcme_all.csv` | risponde, dal 1974 |
| AUD | 2 anni | rba.gov.au, `f2-data.csv`, serie `FCMYGBAG2D` | risponde (2016 presente) |
| SEK | 2 anni | api.riksbank.se, serie `SEGVB2YC` | risponde (2016) |

I file contengono anche il 2025-2026: si tagliano al 31 dicembre 2024 **appena letti**, prima di ogni altra cosa, e non si salvano righe dopo. Se una delle sei serie non copre tutto il periodo (dal 1° gennaio 2015 al 31 dicembre 2024, serve un anno di rincorsa), ci si ferma. Nessuna serie si sostituisce.

## Gruppo (deciso prima)
Sei valute: USD, EUR, GBP, JPY, AUD, SEK. Cinque coppie contro il dollaro: EURUSD, GBPUSD, USDJPY, AUDUSD, USDSEK. Sono le sei con la serie controllata; CHF, NZD, CAD e NOK restano fuori perché il dato non è stato verificato, non per risultati.

## Segnale
* Ogni settimana, al primo giorno di `calendario()` della settimana. Si usano solo i rendimenti **datati fino al giovedì della settimana prima** (così sono tutti pubblicati). Giorno mancante: ultimo valore disponibile, se ha al massimo 7 giorni; altrimenti la valuta esce dalla media di quella settimana e la sua posizione si chiude.
* Per ogni valuta e per ogni finestra (21, 63, 252 giorni di scambio): variazione del rendimento in punti. Si toglie la media delle sei. Si divide per la somma dei valori assoluti (così ogni finestra pesa uguale).
* Versione fissata: media dei tre pesi.

## Entrata, uscita, quote
* Si scambia il primo giorno della settimana alle **10:00 di New York** (Londra e New York aperte insieme). Si porta ogni coppia al peso nuovo: si scambia solo la differenza.
* Il peso di ogni valuta diversa dal dollaro è la posizione sulla sua coppia contro il dollaro (segno rovesciato per USDJPY e USDSEK); il dollaro è il resto.
* Leva: la somma dei valori assoluti delle cinque posizioni è **4 volte** il conto (10.000 $). Nessuno stop, nessun obiettivo.
* Prezzo mancante alle 10:00 (primo minuto entro 15 minuti): quella coppia resta com'era fino alla settimana dopo.
* Le posizioni si valutano ogni giorno alla chiusura delle 17:00 di New York.

## Spese
`spese.differenza` (metà per ogni ordine, sul valore scambiato), `spese.scarto` per ordine, per 3 entro 5 minuti da un dato forte, `spese.notte` per ogni notte (mercoledì tripla; USDCAD non c'è). Accanto: lo stesso conto con la differenza doppia.

## Versioni (al massimo tre)
* **A (fissata)**: media delle finestre 21, 63, 252.
* B: solo 63.
* C: solo 252.

Decide la A. B e C si contano nella probabilità e non possono sostituirla.

## Il conto a mente
* 52 ribilanciamenti l'anno; si scambia circa il 30% del libro ogni volta (stima).
* Se lo studio ha ragione: rapporto 0,8 per un'oscillazione del conto di circa il 12% l'anno (stima mia, leva 4) = circa 10% l'anno.
* Meno il margine dell'intermediario 0,75% × 4 = 3% l'anno, meno differenza e scarto circa 0,6%. Resta circa **6% l'anno**. Con l'effetto dimezzato: 1-2%.
* Come può chiudere in guadagno ogni anno: solo se in ogni anno le banche centrali si muovono in modo diverso fra loro; negli anni di tassi tutti fermi vicino a zero il segnale è rumore. È il punto debole, e il rapporto 0,8 è sotto quello che serve per t 3 in nove anni (circa 1).
* Probabilità di passare l'esame: **circa 5%**.

## Esame (scritto per esteso)
Sul 2016-2024, serie giornaliera netta del conto su tutti i giorni di `calendario()` (`esame.esame`): 1) guadagno netto positivo dopo tutte le spese; 2) **nessun anno in perdita**; 3) t robusto almeno 3; 4) probabilità che non sia fortuna almeno 0,80, contando le tre versioni di questa prova. Accanto, senza decidere: 7 ottobre 2016, 3 gennaio 2019, 5 agosto 2024, 15 gennaio 2015 (fuori periodo: come posizione ipotetica non si calcola), quota del guadagno per valuta, differenza doppia.

## 2025-2026 (solo dopo esame e revisione)
Stessa versione A, stesso codice: guadagno netto positivo, rapporto fra guadagno e oscillazione almeno la metà di quello del 2016-2024, discesa massima non oltre 1,5 volte.

## La fa fallire
Un anno in perdita; t sotto 3; guadagno che viene tutto dal 2022; guadagno che viene tutto dagli interessi e non dal cambio (va scritta la divisione); una serie di rendimenti che non copre il periodo; dati del 2025-2026 usati nel calcolo.

## Chiuso prima del calcolo (sessione principale, 1° gennaio 2027)
* Il primo giorno lavorativo del mese alle 10:00 di New York esce un dato americano forte: gli ordini di quel giorno pagano differenza e scarto **per 3**.
* Prima di ogni rendimento si controllano i dati: copertura 2015-2024 di ogni serie, buchi, unità, date. Se una serie manca ci si ferma e si scrive quale.
* La leva si misura quando si ribilancia; fra un lunedì e l'altro le quantità restano ferme. Con una valuta fuori, le altre si riportano a 4 volte il conto.
