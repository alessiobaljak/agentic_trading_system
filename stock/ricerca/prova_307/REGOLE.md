# Prova 307: il silenzio del dirigente che vende sempre
Scritta il 31 dicembre 2026 da strategy-scout-azioni, prima di ogni calcolo di rendimento.

## Perché dovrebbe funzionare
Un dirigente che vende ogni anno nello stesso mese (per spese, tasse, per non avere tutto in un titolo) lo fa senza informazioni. Se
quest'anno, in quel mese, non vende, è probabile che sappia qualcosa di buono che il prezzo non ha ancora. Il mercato guarda le
vendite fatte, non quelle mancate: chi vende quei titoli dopo il silenzio vende a chi ne sa di più.

Fonte: Claire Yurong Hong e Frank Weikai Li, «The Information Content of Sudden Insider Silence», Journal of Financial and Quantitative
Analysis, 2019, volume 54, numero 4 (https://ssrn.com/abstract=2701254). Il riassunto dichiara un guadagno anomalo fra il 6 e il 10 per
cento l'anno (comprati i silenziosi dopo vendite abituali, venduti i silenziosi dopo acquisti abituali), più forte nelle società poco
seguite. Lo scout ha letto solo il riassunto: le definizioni qui sotto sono sue e valgono così.

Parenti (solo il nome): 24, 128, 129 (acquisti dei dirigenti), 297 (vendite dopo la maturazione). Domanda diversa: conta una vendita
che **non** c'è, non un'operazione fatta.

## Dati e disponibilità
* Moduli 3, 4 e 5: archivi trimestrali della SEC «Insider Transactions Data Sets», dal 2006, gratuiti
  (`https://www.sec.gov/files/structureddata/data/insider-transactions-data-sets/AAAAqN_form345.zip`), raggiunti il 31/12/2026. Si
  scaricano dal 2012 al 2024, si tengono le colonne che servono in `stock/ricerca/dati/p307/`, gli archivi si cancellano.
* Prezzi e società: `ricerca/dati/barre_complete.parquet` e `attacca_serie()` di `ricerca/serie_complete.py`, con `correggi()` di
  `ricerca/rettifiche.py`; barre a volume zero tolte. SPY totale da `ricerca/dati/SPY.csv`.
* Casi contati (solo conteggi, anno 2023, prima dei filtri di prezzo e scambi): fra 45 e 100 società silenziose al mese e fra 56 e 151
  con il venditore abituale che ha venduto. Dopo l'universo saranno meno (numero da riportare mese per mese).

## Universo
Azioni ordinarie americane fra le prime 2.000 per controvalore mediano di 60 sedute, chiusura non sotto 5 $, a fine del mese del
segnale. Esclusi fondi quotati e società veicolo. FB e META e simili contano una volta.

## Segnale e quando è noto
* Persona = coppia (dirigente o socio `RPTOWNERCIK`, società `ISSUERCIK`).
* **Venditore abituale per il mese m dell'anno t**: ha almeno una vendita sul mercato (codice S, tabella non derivata) e nessun
  acquisto (codice P) nel mese m in ciascuno degli anni t-1, t-2, t-3.
* **Ancora dentro**: ha depositato almeno un modulo 3, 4 o 5 per quella società nei 12 mesi fino alla fine del mese m.
* **Società silenziosa**: almeno un venditore abituale ancora dentro e nessuno dei suoi venditori abituali ha vendite o acquisti nel
  mese m. **Società attiva**: almeno un venditore abituale ha venduto nel mese m.
* Contano solo i moduli depositati entro il quarto giorno di calendario del mese m+1. Il segnale è noto quella sera.

## Entrata, uscita, quote, spese
* Entrata alla chiusura della quinta seduta del mese m+1; uscita alla chiusura della quinta seduta del mese m+2 (chi resta non si
  scambia: si riporta solo il peso al valore giusto). Società sparita: ultimo prezzo disponibile, contata.
* Pesi uguali dentro ogni gamba, al massimo il 5% del conto per titolo; il resto della gamba resta in contanti.
* Spese di `stock/README.md`: 0,05% per lato (0,02% sulle 100 più scambiate e su SPY), tasse SEC e FINRA, prestito 3% l'anno sui
  corti, debito 6,75% l'anno sui comprati oltre il 100% del conto (il ricavato dei corti non lo riduce), dividendi pagati e incassati,
  margine dei corti con chiusura forzata, interessi sui contanti come in `prova_001/esame.py`.
* Conto di 10.000 $. Allo scoperto solo quote intere: si riporta quante posizioni corte non si potrebbero aprire (con circa 50 titoli
  per gamba ognuna vale circa 200 $).

## Versioni (tre, fissata la 1)
1. **Fissata**: comprate le silenziose per il 100% del conto, vendute allo scoperto le attive per il 100%. Il confronto con le attive
   isola il silenzio (stesso tipo di società, stesso mese).
2. Silenziose 100% comprate, IWM venduto allo scoperto 100%.
3. SPY 100% del conto, più silenziose 50% e attive vendute 50% (totale 200%, il tetto di notte).

## Lettura e esame (scritti prima)
Sulla versione 1, 2016-2024 (le versioni 2 e 3 si riportano accanto e non salvano la 1):
* rende più dello SPY degli stessi giorni con una discesa non peggiore;
* le due probabilità di battere lo SPY almeno 0,80 (Sharpe sopra lo SPY e serie differenza con lo sconto), con
  `ricerca/prova_001/esame.py` (`contanti=`, `sharpe_versioni=`, `n_versioni=3`, solo le versioni di questa prova);
* esame intero di `ricerca/giudizio.py`: nessun anno del 2016-2024 in perdita oltre gli interessi sui contanti, t robusto da 3,
  probabilità da 0,80;
* segnale rimescolato: ogni mese le etichette «silenziosa» e «attiva» si mescolano fra le stesse società, stessi numeri, 1.000 giri;
  il criterio (più dello SPY con discesa non peggiore) passa al massimo 5 volte su 100. Si riporta anche quante volte il giro
  rimescolato rende quanto la versione vera.
Nessun modello stimato. Solo con tutto passato e PASS del revisore si apre il periodo chiuso.

## Periodo chiuso, per passare
Stesso codice: la versione 1 rende più dello SPY degli stessi giorni con una discesa non superiore.

## Cosa la farebbe fallire
Una gamba comprata e una venduta di società simili difficilmente rende quanto lo SPY degli anni buoni; lo studio finisce prima del
periodo di prova e l'effetto può essersi ridotto; è più forte nelle società piccole, care o impossibili da vendere allo scoperto. Stima
dello scout che passi tutto: bassa, circa 1 su 20. Se riesce, qualche punto l'anno con poco legame con la borsa.

## Nota della sessione (31 dicembre 2026, prima di ogni calcolo)
* **Prezzi e società**: al posto di `barre_complete.parquet` si usa `ricerca/dati/barre_tutte.parquet` (stesse colonne) e, per le società, `attacca_serie(d, L=pd.read_parquet(".../dati/legame_tutte.parquet"))`:
  nel primo file mancano molte società piccole, e chi c'è può esserci perché è diventato grande dopo. La prova non parte finché il file nuovo non è pronto e controllato.
* **Moduli dei dirigenti**: gli archivi della SEC si scaricano come scritto; in casa c'è già `ricerca/dati/p196/ins/` (dal terzo trimestre 2016, senza i nomi dei soci e senza la quantità), da usare solo come controllo delle date.
