# Prova 308: vendere dopo le azioni date in privato
Scritta il 31 dicembre 2026 da strategy-scout-azioni, prima di ogni calcolo di rendimento.

## Perché dovrebbe funzionare
Una società che vende azioni nuove direttamente a pochi compratori, fuori borsa, di solito lo fa con uno sconto e perché ha bisogno di
soldi. All'annuncio il mercato spesso festeggia (qualcuno di informato mette denaro), poi il titolo va peggio delle società simili:
chi compra in privato ha lo sconto e può coprirsi, chi compra in borsa paga l'ottimismo. Inoltre quelle azioni, una volta
registrate, arrivano in vendita sul mercato.

Fonte: Michael Hertzel, Michael Lemmon, James Linck e Lynn Rees, «Long-Run Performance Following Private Placements of Equity»,
Journal of Finance, 2002, volume 57, numero 6 (https://ssrn.com/abstract=294042): reazione buona all'annuncio e andamento cattivo
dopo, su operazioni degli anni 1980-1996. Studio vecchio: la regola può non reggere più.

Parenti (solo il nome): 27 (allarmi nei documenti), 220 (obbligazioni convertibili), 257 (chi dovrà emettere azioni), 285 (società
veicolo). Domanda diversa: conta la vendita privata già fatta, dichiarata alla voce 3.02.

## Dati e disponibilità
* Moduli 8-K con la voce 3.02 («Unregistered Sales of Equity Securities»): ricerca nel testo della SEC
  (`https://efts.sec.gov/LATEST/search-index`, campo `items`, con `forms=8-K` e date), dal 2015, gratuita; al massimo una richiesta
  ogni 2 secondi. Controllata il 31/12/2026: 3.598 comunicati nel 2021 e 2.712 nel 2023 contengono il titolo della voce. Si tiene
  solo chi ha «3.02» nel campo `items`, scorrendo a pagine di 100 e a fette di un mese. L'ora di accettazione si prende
  dall'indice del deposito; se manca, il segnale vale dalla seduta dopo la data di deposito.
* Prezzi e società: `ricerca/dati/barre_complete.parquet` e `attacca_serie()` di `ricerca/serie_complete.py`, con `correggi()`;
  barre a volume zero tolte. IWM con le stesse fonti; SPY totale da `ricerca/dati/SPY.csv`.
* Limite da dichiarare: sotto l'1% delle azioni (5% per le società piccole) il comunicato non è obbligatorio.

## Universo
Azioni ordinarie americane, chiusura non sotto 5 $ e controvalore mediano di 60 sedute almeno 1 milione di $ il giorno del segnale.
Esclusi fondi, società veicolo (codice settore 6770) e i comunicati con la voce 2.01 (azioni date per comprare un'altra società).
Stessa società: un nuovo comunicato mentre la posizione è aperta non aggiunge peso e non allunga.

## Segnale, entrata, uscita, quote, spese
* Segnale: deposito del comunicato; noto all'ora di accettazione (dopo le 16:00 di New York conta dalla seduta dopo).
* Entrata allo scoperto alla chiusura della quinta seduta dopo il segnale; uscita alla chiusura dopo 126 sedute. Società sparita:
  ultimo prezzo disponibile (contate a parte le uscite per acquisto e per fallimento).
* Corti: 100% del conto diviso in parti uguali fra le posizioni aperte, al massimo il 5% a titolo; comprato IWM per lo stesso
  valore. Pesi rimessi a posto il primo giorno del mese.
* Spese di `stock/README.md`: 0,05% per lato (0,02% su IWM), tasse SEC e FINRA, prestito 3% l'anno (accanto, solo informazione,
  prestito zero e prestito 15%), dividendi, margine dei corti con chiusura forzata, interessi sui contanti come in
  `prova_001/esame.py`. Il segno di «prestabile» di oggi non si usa per il passato; si riporta quante posizioni sono su titoli oggi
  non prestabili.
* Conto di 10.000 $: allo scoperto solo quote intere; si riporta quante posizioni non si potrebbero aprire.

## Versioni (tre, fissata la 1)
1. **Fissata**: tenuta 126 sedute.
2. Tenuta 63 sedute.
3. Tenuta 252 sedute.

## Lettura e esame (scritti prima)
Sulla versione fissata, 2016-2024 (segnali del 2015 compresi solo per le posizioni già aperte a inizio 2016):
* rende più dello SPY degli stessi giorni con una discesa non peggiore;
* le due probabilità di battere lo SPY almeno 0,80, con `ricerca/prova_001/esame.py` (`contanti=`, `sharpe_versioni=`,
  `n_versioni=3`, solo le versioni di questa prova);
* esame intero di `ricerca/giudizio.py`: nessun anno del 2016-2024 in perdita oltre gli interessi sui contanti, t robusto da 3,
  probabilità da 0,80;
* segnale rimescolato: per ogni evento la società si scambia con un'altra dell'universo presa a caso nello stesso giorno, con
  controvalore simile (stesso quinto), 1.000 giri; il criterio passa al massimo 5 volte su 100. Si riporta quante volte il giro
  rimescolato rende quanto la versione vera (una vendita di piccole società a caso coperta con IWM può guadagnare da sola).
Nessun modello stimato.

## Periodo chiuso, per passare
Stesso codice: la versione fissata rende più dello SPY degli stessi giorni con una discesa non superiore.

## Cosa la farebbe fallire
Una strategia coperta difficilmente rende più dello SPY; nel 2020-2021 le piccole società che raccolgono soldi sono salite molto e i
corti possono perdere forte; molti titoli sono difficili da prestare e costano più del 3%. Stima dello scout che passi tutto: molto
bassa, circa 1 su 30. Se riesce, qualche punto l'anno con poco legame con la borsa.

## Nota della sessione (31 dicembre 2026, prima di ogni calcolo)
* **Prezzi e società**: al posto di `barre_complete.parquet` si usa `ricerca/dati/barre_tutte.parquet` (stesse colonne) e, per le società, `attacca_serie(d, L=pd.read_parquet(".../dati/legame_tutte.parquet"))`:
  nel primo file mancano molte società piccole, e chi c'è può esserci perché è diventato grande dopo. La prova non parte finché il file nuovo non è pronto e controllato.
* **Corti sulle società piccole**: come dice `stock/README.md`, il costo del prestito si conta a lotti interi di 100 azioni per i titoli difficili da prestare; accanto, solo informazione, il conto senza chi oggi non è prestabile.
* Il limite di comprati più venduti è il 200% del conto all'apertura (`stock/README.md`): la versione scritta lo rispetta.
