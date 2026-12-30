# Prova 243: pacchetti piccoli pagati in contanti in un raggruppamento che fa uscire la società dalla borsa

Scritte il 30 dicembre 2026, prima di ogni calcolo. Parente (solo il nome): 147 «raggruppamento che arrotonda le frazioni all'intero». Domanda diversa: qui chi ha meno di N azioni
non riceve un'azione in più, ma viene **liquidato in contanti a un prezzo scritto** da una società che vuole ridurre i soci e smettere di depositare i bilanci.

## Perché dovrebbe funzionare
La società paga un sovrapprezzo per togliersi i piccoli soci. Il guadagno per conto è limitato a N-1 azioni (poche centinaia o migliaia di dollari): un fondo non può sfruttarlo,
un conto da 10.000 $ sì. Se dopo l'annuncio il prezzo di mercato resta sotto il prezzo di liquidazione, lo scarto paga il rischio che l'operazione venga annullata o cambiata.
Fonti: regola della SEC sulle operazioni di uscita dal mercato (modulo 13E-3); Wikipedia «Reverse stock split»; libro bianco SIFMA, dicembre 2025, sulla gestione delle frazioni.
Le fonti descrivono il meccanismo, **non** misurano un rendimento: quello è un ragionamento nostro. Stima: +1-5% l'anno sopra lo SPY, probabilità di passare circa 15% (stima, non misura).

## Dati
EDGAR (moduli SC 13E3, PRE 14A, DEF 14A, 8-K, con l'ora di accettazione), gratuito; prezzi e aste di Alpaca dal 2016 (le società uscite con `asof`, barre a volume zero buttate).
Disponibilità per questi moduli e **numero di casi: non controllati** (richiesta alla SEC fermata dal blocco). Primo passo del ricercatore: contare i casi. Sotto 30 casi il t da 3 è difficile: si calcola lo stesso e lo si scrive.

## Universo
Società quotate su NYSE, Nasdaq o NYSE American alla data del documento (mai fuori borsa). Il documento deve dire: chi ha meno di N azioni (o le frazioni) è pagato in contanti a un prezzo
fisso per azione (se è un intervallo: il più basso; se è una media di prezzi futuri: il caso si esclude), e **non** deve escludere chi tiene le azioni presso un intermediario.
Le decisioni di lettura dei documenti si prendono e si salvano **prima** di guardare il prezzo dopo il documento.

## Segnale, esecuzione, quote
* Segnale: l'ora di accettazione del documento. Entrata all'asta d'apertura della prima seduta successiva, solo se il prezzo dell'ultima chiusura nota è almeno il 3% sotto il prezzo di liquidazione
  (il filtro usa la chiusura precedente, non il prezzo d'asta).
* Quantità: N-1 azioni intere, al massimo il 10% del conto per caso, al massimo 100% fra tutti; in ordine di arrivo.
* Il conto sta in SPY; si vende SPY per comprare il caso e si ricompra all'incasso.
* Uscita: incasso al prezzo di liquidazione 20 sedute dopo la data di efficacia. Operazione annullata o cambiata sotto il prezzo pagato: vendita all'apertura dopo la notizia. Società che sparisce senza esito: ultimo prezzo trattato.
* Spese: commissioni 0, tasse SEC e FINRA sulle vendite, 0,05% per lato (nelle aste 0 più 0,0043 $ per azione), dividendi veri. Accanto, fuori dal criterio: scarto 1% per lato (titoli poco scambiati).

## Versioni (3)
* **V1 (fissata)**: entrata dopo il primo documento definitivo (DEF 14A o SC 13E3 finale).
* V2: entrata dopo il primo annuncio (8-K o documento preliminare).
* V3: entrata 5 sedute prima della data di efficacia annunciata.

## Lettura scritta prima (tutte le condizioni, su V1, 2016-2024)
1. Rende più dello SPY (rendimento totale, Yahoo) degli stessi giorni con discesa peggiore non superiore.
2. Probabilità di battere lo SPY, tutti e due i numeri almeno 0,80 (`stock/README.md`), con `stock/ricerca/prova_001/esame.py`: `contanti=`, `sharpe_versioni=`, `n_versioni=3`.
3. Segnale rimescolato, 100 giri: al posto di ogni caso un titolo a caso della stessa fascia di prezzo e di scambi, stesse date, stessi soldi e durata; il criterio del punto 1 deve passare in al massimo 5 giri.
4. Esame intero (`stock/ricerca/giudizio.py`): al massimo un anno in perdita oltre gli interessi sui contanti, t robusto da 3, probabilità da 0,80.
Conto di partenza 10.000 $. Si consegnano anche: numero di casi per anno, casi annullati, guadagno in dollari per caso.

## 2025-2026 (solo dopo esame e revisione)
Stesso codice: più dello SPY degli stessi giorni con discesa non superiore, e almeno 3 casi.

## Cosa la fa fallire
Pochi casi; l'intermediario non passa il pagamento a chi ha le azioni presso di lui (**Alpaca: non verificato**, va confermato prima del paper); il mercato azzera lo scarto il giorno stesso; un annullamento che costa più di molti incassi.
