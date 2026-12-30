# Prova 262: azioni collegate dagli stessi grandi proprietari (Anton e Polk)

Regole scritte il 30 dicembre 2026, prima di ogni calcolo. Nessun rendimento guardato.

## Perché dovrebbe funzionare
Due società possedute dagli stessi gestori vengono comprate e vendute insieme quando quei gestori ricevono o perdono soldi: il prezzo si
sposta per la vendita forzata, non per notizie, e poi rientra. Chi compra dopo incassa il rientro da chi è stato costretto a vendere.
Fonte: Anton e Polk, «Connected Stocks», Journal of Finance 2014 (dati 1980-2008, società medio-grandi, portafogli dei fondi). La grandezza
dell'effetto non è stata ricontrollata in questo giro; dopo la pubblicazione può essersi ridotta.
Parenti nel registro: azioni 48, 144, 230 (stessi moduli 13F) e 79 (vendite forzate). Domanda diversa: non si copia nessun gestore; si usa
la proprietà in comune per dire quali cali e rialzi sono stati «trascinati» e devono rientrare.

Stima (giudizio, non misura): se riesce, da 3 a 6 punti l'anno sopra lo SPY; probabilità di superare tutto circa 0,07. È un adattamento:
i moduli 13F contengono anche gestori che replicano indici e arrivano con 45 giorni di ritardo.

## Dati (primo passo: verificare che siano raggiungibili; il controllo dello scout è stato fermato da un blocco)
* Moduli 13F: raccolte trimestrali gratuite della SEC (Form 13F Data Sets), o il codice già usato dalle prove 144 e 230.
* Numero del titolo (CUSIP) verso simbolo: file della SEC dei titoli non consegnati (fails-to-deliver), solo le righe fino al giorno del
  segnale; società con `stock/ricerca/legame.py`.
* Barre giornaliere di Alpaca 2016-2024 (senza volume zero, `correggi()` di `rettifiche.py`); SPY totale da Yahoo; contanti di `contanti.py`.
* Se il legame fra CUSIP e simbolo copre meno dell'80% dei titoli dell'universo in un anno qualsiasi, ci si ferma.

## Universo
A ogni fine mese le 500 azioni ordinarie più scambiate (mediana dei dollari su 60 sedute), prezzo grezzo da 5 $, senza fondi (elenco di
esclusione proprio), da `simboli_noti()`; nome vecchio e nuovo della stessa società contano una volta; SIC dalla SEC.

## Segnale (noto alla chiusura dell'ultima seduta del mese)
1. Ultimo trimestre 13F utilizzabile: chiuso da almeno 46 giorni; solo depositi originali (13F-HR) con data di deposito entro il giorno.
2. Si tengono i gestori con un numero di titoli dell'universo fra 10 e 200 (i più larghi somigliano a un indice).
3. Legame fra i e j = somma, sui gestori che hanno tutti e due, del valore posseduto di i e di j, diviso il valore di borsa di i più j
   (azioni da `azioni_frontespizio.parquet`, dove manca da `conti/`). Contano i 20 legami più forti di i con un altro SIC a due cifre.
4. Proprio(i) = rendimento di i meno SPY negli ultimi 3 mesi. Trascinato(i) = media degli stessi numeri dei 20 collegati, pesata col legame.
5. Quinti su Trascinato, poi dentro ogni quinto quinti su Proprio. Comprate: quinto basso di tutti e due. Vendute: quinto alto di tutti e due.

## Esecuzione, quote, spese
Ingresso all'apertura della prima seduta del mese dopo, si tiene fino all'apertura del mese seguente, parti uguali. Scarto 0,02% per lato
su SPY e sulle 100 più scambiate, 0,05% sulle altre; tasse sulle vendite; prestito dei corti 3% (accanto, solo informazione, a zero); debito
6,75% su 360 giorni sui lunghi oltre il 100% del conto, non ridotto dai corti; dividendi pagati e incassati; margine di Alpaca. Conto
10.000 $, allo scoperto solo quote intere (si conta quante posizioni non si aprono).

## Versioni (tre, registrate in `varianti.csv`)
* **V1, fissata**: 100% SPY + 30% comprate - 30% vendute.
* V2: 100% SPY + 50% - 50%.
* V3: senza corti né debito: 50% SPY + 50% comprate.

## Lettura scritta prima (V1), dal primo mese utile al 31 dicembre 2024
1. Criterio del proprietario: rende più dello SPY degli stessi giorni con discesa massima non peggiore.
2. Due probabilità almeno 0,80: (a) Sharpe sopra quello dello SPY, oltre i contanti (`confronto_spy` di `prova_001/esame.py` con
   `contanti=`); (b) la serie strategia meno SPY passata a `esame` con `sharpe_versioni=` delle tre differenze e `n_versioni=3`, usando la
   probabilità con lo sconto.
3. Segnale rimescolato: 200 giri in cui le coppie (Proprio, Trascinato) sono scambiate a caso fra i titoli dello stesso mese; il punto 1
   passa al massimo in 5 giri su 100.
4. Esame intero: `esame(x, confronto=spy, contanti=, sharpe_versioni=, n_versioni=3)` poi `giudizio.py`: al massimo un anno in perdita oltre
   gli interessi, t robusto da 3, probabilità da 0,80. Accanto: t e probabilità con i giorni efficaci mai sopra i giorni veri, e anni in
   perdita col guadagno composto.
Accanto, solo informazione: la versione con il solo Proprio (rovescio a 3 mesi), per vedere se il legame aggiunge qualcosa.

## Periodo chiuso
Si apre solo se passano tutti i punti e il revisore scrive PASS: stesso codice, una volta. Passa se nel 2025-2026 rende più dello SPY con
discesa non superiore, con netto positivo e Sharpe almeno metà di quello del 2016-2024.

## Cosa la farebbe fallire
Legami dominati dai gestori-indice; il ritardo di 45 giorni; effetto sparito dopo il 2014; il rimescolato che passa (il guadagno è il
semplice rovescio dei perdenti o il caso).
