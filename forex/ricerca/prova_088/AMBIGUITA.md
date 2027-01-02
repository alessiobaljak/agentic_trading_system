# Prova 88: letture scelte prima di ogni rendimento

Scritto il 2027-01-02 17:25 (UTC). Nessuna cambia la domanda.

## Dati
1. Cambi della Banca centrale europea riscaricati e tagliati al 31/12/2024 nella riga di lettura; uguali al file trovato in `dati/p088/tmp/bce.parquet` (scarto massimo 0). Tassi e prezzi al consumo dalle fonti del punto 4; i file della cartella `tmp` usati solo come confronto (salvo la lettura 15).
2. Storia 1976-1998: ultimo valore di ogni mese delle serie giornaliere FRED. Rand dal 1° aprile 1995, peso dal 1° gennaio 1996. Corona ceca, fiorino e lira: solo Banca centrale europea. Il peso fra il 1999 e il 2007 manca (la sua storia europea comincia nel 2008): quei mesi non entrano.
3. Variazioni (tendenza e variazione del mese dopo) dentro una sola fonte: nel 1999 la tendenza non c'è. La media del cambio reale di 54-66 mesi prima è un rapporto fra livelli e può unire le due fonti; servono tutti i 13 mesi.
4. Prezzi al consumo: mese t-2, anche per i mesi della media. Australia e Nuova Zelanda: ultimo mese di un trimestre chiuso non oltre t-2.

## Segnale
5. Variazione del cambio semplice (non logaritmo). La media di z si toglie sulle valute del conto (13; 16 nella versione C), il dollaro non conta e ha guadagno atteso 0. I due pesi si imparano insieme, sulle valute del conto.
6. Tasso: `spese.tassi()` alla data della decisione.
7. Modello del movimento: un livello per valuta e un coefficiente comune, stimato con i mesi finiti. Per i mesi passati dei legami si usano i coefficienti di oggi, con lo stesso minimo di un quarto. Rendimenti giornalieri semplici.
8. «Il suo rischio stimato si alza del 20%»: il rischio è la radice (punto 5 delle regole), quindi s x 1,2, ripetuto. Il limite del 18% si misura con il rischio non alzato.
9. Costo nella scelta: due volte 0,00015 / 0,00025 / 0,0004 (il «due volte» vale per tutti e tre).
10. «x di prima» nella scelta = la posizione decisa il mese prima dopo limiti e soglia (senza la deriva dei prezzi): le decisioni non dipendono dal guadagno del conto. Se per una coppia il prezzo manca per tutti i giorni ammessi, resta il valore vecchio.
11. Soglia 0,02 all'esecuzione: si confronta la posizione voluta con quella VERA (quote x prezzo / conto), e si scambia fino alla voluta. Così la deriva si corregge quando supera 0,02.

## Ordini e conto
12. 16:35 di Francoforte = fuso Europe/Berlin; prezzo = apertura del primo minuto presente fra 16:35 e 17:35. Se manca, stesso orario nei tre giorni di scambio dopo.
13. Conto iniziale 10.000 $; quota convertita in unità con il conto della sera prima e il cambio in dollari della sera prima. Valutazione ogni sera alle 17:00 di New York; il guadagno di ogni giorno si converte in dollari al cambio di quella sera.
14. Chiusura finale: 31 dicembre 2024 alle 16:35 di Francoforte (senza prezzo: chiusura del giorno).
15. «15 gennaio 2015 con le posizioni del momento»: posizioni della versione A decise a fine 2014 partendo da zero, con i tassi di fine 2014 (da `tmp/tassi.parquet`, controllato sui giorni in comune; yen 0,05, Singapore americano meno 0,75); solo movimento dei prezzi.
16. Margine dimezzato e differenza doppia: stesse posizioni decise, cambia solo il conto. Differenza doppia = tutta `spese.differenza`, commissione compresa.
17. Coppie da sole: pesi e media di z della versione A; per corona ceca, fiorino, lira, corona danese e dollaro di Hong Kong si applicano gli stessi. Guadagno atteso della coppia contro il suo margine di `spese.py`; posizione 1, -1 o 0.
18. Guadagno per valuta: ogni coppia va alla valuta che non è il dollaro; gli incroci metà e metà. «Senza peso» = lo stesso conto tolto il guadagno delle coppie con il peso.

## Dove sta ogni spesa della scheda
| Spesa | Dove |
|---|---|
| Differenza, con commissione dentro, pagata da chi compra all'ora dell'acquisto | `conto.py`, `spese.differenza` su ogni ordine di acquisto |
| Scarto di ogni ordine | `conto.py`, `spese.scarto` |
| Notizie forti (differenza e scarto per 3, commissione no): riunioni di `banche_centrali.csv` entro 5 minuti e le ore fisse della scheda | `conto.py`, funzione `forti` |
| Allargamento 16:55-17:00 di New York | dentro `spese.differenza` (gli ordini non cadono lì) |
| Interessi della notte con margine, notte tripla mercoledì (giovedì dollaro-canadese) | `conto.py`, `spese.notte` |
| Lira, +20 punti a chi è venduto | `conto.py`, opzione `lira` |
| Conversione in dollari | `conto.py`, cambio della sera |

## Controlli del punto 13
(scritti il 2027-01-02 17:35 UTC, prima di ogni rendimento delle versioni)

Anche le ore fisse della scheda (8:30, 10:00, 14:00 di New York; 7:00 o 9:30 e 12:00 di Londra; 13:45 o 14:15 di Francoforte) contano come notizie forti, entro 5 minuti prima o dopo.

1. Date: tre decisioni a caso (ottobre 2017, maggio 2020, maggio 2024) rifatte con i dati tagliati al giorno, versioni A, B, C: posizioni identiche (scarto massimo 2e-13); prezzi al consumo fermi a due mesi prima; tutte le decisioni sono l'ultimo giorno del mese con un cambio.
2. Massimo: cinque mesi a caso rifatti con un programma generale: differenza del valore massimo al più 4e-12.
3. Dimensioni di B: valore medio 2,17 volte il conto contro 2,6 del punto 9 (0,83): né il doppio né la metà. (A 3,77, C 3,42.)
4. Segni: dollaro-peso, chi è venduto incassa (+1,4% l'anno) e chi è comprato paga (-5,4%); australiano-dollaro, comprato incassa (+0,9%), venduto paga (-2,4%).
5. Guadagni attesi a caso, 200 volte: prima delle spese media +0,21% l'anno con errore 0,26 (zero); dopo le spese -4,72% l'anno.
6. Un acquisto, una vendita e una notte tripla rifatti a mano: ora, prezzo, differenza, scarto e interessi uguali al conto.
7. Entrate slittate (ordini voluti): A 13 su 1.012, tutte nel 2023 ed entro le 17:35; B 17 su 483 (16 nel 2023, 1 nel 2021; 4 al giorno dopo); C 20 su 1.019 (19 nel 2023, 1 nel 2024; 4 al giorno dopo). Nessun ordine perso.

## Correzioni dopo il primo calcolo (17:46 UTC)
* Lettura accanto del 15 gennaio 2015: il primo conto usava per l'euro il tasso principale della Banca dei regolamenti (+0,05); `spese.py` usa il tasso sui depositi. Rifatto con -0,20: la perdita alle 17:00 di New York passa da -18,3% a -16,5%. Non tocca le tre versioni.
* In `calcolo.py`, dopo il calcolo, cambiate solo le parole di una riga del registro delle coppie da sole e il modo di contarle; nessun numero cambia.
