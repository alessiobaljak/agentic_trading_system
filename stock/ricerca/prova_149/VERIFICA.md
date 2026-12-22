# Prova 149: controllo dei dati (22 dicembre 2026), scritto prima di calcolare qualunque rendimento

Fatto dalla stessa sessione che esegue la prova: non è la revisione. Esito: **il dato regge** (con i limiti sotto).

## Date di deposito dei bilanci
`companyfacts` dà per ogni valore la data di deposito; salvati solo i depositi entro il 31/12/2024. Si usa l'ultimo 10-K/10-Q depositato entro la
decisione e da non più di 120 giorni; il codice di settore è quello del modulo usato (`Financial Statement Data Sets`, anche delle società uscite).

## Società, legame col simbolo e copertura (`lega.py`, `copertura.py`)
* 1.232 società del settore con almeno un 10-K/10-Q; 1.193 con un candidato nei «fails»; **1.020 confermate sui prezzi** (prezzo dei «fails» entro
  il 5% della chiusura Alpaca in almeno l'80% dei confronti); 72 coppie contese scartate.
* Copertura (società-anno con flottante di almeno 20 milioni di $): **93,0% sul totale (4.883 su 5.253); uscite 89,1% (1.100 su 1.234)**;
  per anno dall'88,7% (2016) al 96,6% (2024). Soglia 80%: superata (`risultati/copertura.csv`, `non_coperte.csv`).
* Trappola 52 (simbolo di un'altra società): 60 legami a caso letti a mano, 60 sono la stessa società (`risultati/campione_legami.csv`); il solo nome
  del file non basta mai. Trappola 51: barre chieste con `asof` = ultimo giorno del simbolo; serie unite solo se concordano.
* Società uscite: comprese (i «fails» le hanno; Alpaca ha le barre fino all'ultimo giorno in borsa, non dopo).

## Numero di azioni alla data (`segnali.py`, `controllo_frazionamenti.py`, `controllo_flottante.py`)
* `dei:EntityCommonStockSharesOutstanding` dello stesso modulo del bilancio. Fra le società-mese liquide con bilancio recente (47.362): senza
  azioni 2.129 (4,5%), scartate per errore di unità 304, ricevute americane frazionarie 24.
* Controllo indipendente col flottante dichiarato (1.014 segnali): rapporto flottante / valore di borsa mediano 0,80, tre quarti sotto 0,96. I 42
  casi oltre 1,5 (10 società): quelli enormi sono errori di unità del **flottante** (×1000 o ×1.000.000), non delle azioni; restavano DBV
  (ricevute da mezza azione) e Nabriva (un decimo): escluse (lettura 23).

## Raggruppamenti
* Correzione col rapporto prezzo grezzo / prezzo rettificato per i frazionamenti di Alpaca fra copertina e decisione. Confronto col modulo dopo
  (solo controllo): sui segnali corretti le azioni successive sono da 1 a 13 volte quelle corrette, mai meno (aumenti di capitale dopo il
  raggruppamento, di solito). 16 società-mese avevano azioni già dopo il raggruppamento con la data di Alpaca successiva alla copertina
  (COGT e altre): non corrette due volte (lettura 22).
* Se ad Alpaca manca un raggruppamento, il valore di borsa risulta troppo alto: si perde un segnale, non se ne crea uno falso.

## Prezzi
* Salti oltre +150%/−80% dentro i periodi tenuti: 76, tutti con lo stesso salto nel prezzo grezzo (notizie di sperimentazioni); `risultati/salti.csv`.
  Prima della correzione tre serie unite da richieste diverse saltavano di migliaia di volte per fattori di rettifica diversi (CRTX/QNCX, BWV/ONCO,
  VLON/GRI): corretto.
* Dividendi straordinari: la rettifica proporzionale di Alpaca li gonfia (lettura 24), 13 giorni oltre 15 punti.

## Segnali (società-mese sotto 0,75 volte, liquide)
2016: 47; 2017: 56; 2018: 44; 2019: 60; 2020: 40; 2021: 30; 2022: 389; 2023: 262; 2024: 241. In media 3-5 società al mese fino al 2021: con il
tetto del 3% il paniere è piccolo per sei anni su nove.

## Limiti
* Il valore di borsa usa le azioni dell'ultima copertina: aumenti di capitale, fusioni inverse e «warrant prefinanziati» dopo o fuori da quel numero
  fanno sembrare la società più a sconto di quanto sia (è quello che dice la regola).
* La cassa è quella di un bilancio vecchio fino a circa 7 mesi: chi brucia cassa ne ha meno.
* Fuori: società estere che depositano 20-F/40-F; società che passano fuori borsa (i prezzi finiscono); diritti condizionati dopo una fusione.
* Commit delle regole non controllato con la storia di git (bloccata per l'area): il file è senza modifiche rispetto a quello salvato.

## Correzione scritta DOPO il primo calcolo (il controllo qui sopra era incompleto)
La frase «tutti con lo stesso salto nel prezzo grezzo (notizie)» era **sbagliata**: alcuni salti erano raggruppamenti non applicati (AVRO, NLNK,
RPHM, ABIO, SLRX, CUR e altri). Il prezzo grezzo e quello rettificato saltano insieme proprio quando la rettifica manca. Trovato dalle operazioni
più grandi, non da questo controllo. 27 correzioni (`frazionamenti.py`, `risultati/raggruppamenti_corretti.csv`, lettura 25); dopo, `controllo_mancati.py`
non trova altri salti senza volumi oltre 2,5 volte. I conteggi dei segnali dopo la correzione: 2016: 47; 2017: 56; 2018: 45; 2019: 62; 2020: 42; 2021: 30; 2022: 389; 2023: 262; 2024: 242. I salti di `risultati/salti.csv` scendono da 76 a 66.
