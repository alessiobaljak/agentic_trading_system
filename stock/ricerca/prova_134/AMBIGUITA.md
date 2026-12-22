# Prova 134: controlli e letture scelte, scritti PRIMA di qualsiasi rendimento (22 dicembre 2026)

## 0. Il moltiplicatore 10 (controllato sull'articolo)
Wilcox e Crittenden 2005, «Does Trend Following Work on Stocks?» (copia: cis.upenn.edu/~mkearns/finread/trend.pdf), sezione «Exit (stops)»:
«The following distribution shows the results from using an all time high entry along with a 10-unit ATR stop»; provati da 8 a 12, «The middle
setting of 10 was chosen for illustration purposes. There were no material differences». **Il numero 10 è confermato.** L'articolo non dice su
quanti giorni si calcola l'ampiezza media: si usano i 42 delle regole (dal lavoro del 2025).

## Ambiguità
Nessuna mi ferma. La più pesante è la prima: la segnalo anche nel rapporto.

1. **Quando e come si calcolano i pesi.** Le regole dicono «peso inverso alla volatilità a 42 giorni, tetto 5%, somma al massimo 100%», non
   quando si ricalcola. Letta come lo studio del 2025 citato dalle regole (riassunto cxoadvisory: «They recompute stock weights at each close to
   reflect new portfolio entries and exits and changes in expected stock volatilities»): **a ogni chiusura** i pesi di tutti i posseduti sono
   proporzionali a 1/volatilità, ciascuno al massimo 5%, somma = il più piccolo fra il massimo della variante e 5% × numero di titoli; si
   eseguono all'apertura dopo, con i costi su ogni scambio. L'altra lettura (peso fissato all'ingresso e poi lasciato correre) non è calcolata.
2. **Ampiezza media (ATR) e volatilità**: media semplice dell'escursione vera degli ultimi 42 giorni del titolo; deviazione standard delle
   ultime 42 rese. Lo stop parte dalla chiusura del giorno del segnale (chiusura - k × ATR) e sale soltanto.
3. **Massimo**: chiusura rettificata maggiore o uguale a tutte le chiusure precedenti dal 4/1/2016; «252 giorni di storia» = almeno 252 barre
   precedenti. V4: tutte le 251 precedenti (252 con oggi).
4. **Universo**: per il mese M, i 42 giorni di borsa fino all'ultimo di M-1; controvalore medio = somma (volume × prezzo medio non rettificati)
   / 42, i giorni senza scambi contano zero; serve aver scambiato l'ultimo giorno con chiusura non rettificata almeno 10 $. «Azioni ordinarie»:
   fuori ETF, fondi, ETN, unità, diritti, warrant, privilegiate, obbligazioni (dal nome); restano ADR, REIT e società a responsabilità limitata
   quotate (unità di «partnership»). Le «100 più scambiate» per il costo sono le prime 100 di quella classifica.
5. **Priorità** quando i segnali superano i posti: controvalore medio degli ultimi 42 giorni alla sera del segnale. I segnali scartati non si
   mettono in coda (tornano se il titolo è ancora al massimo). Le vendite decise la stessa sera liberano il posto.
6. **Giudizio dal 2017** (le regole delle varianti; dal 2016 non ci sono 252 giorni di storia). Conto in contanti il primo giorno del 2017.
7. **Contanti e debito**: la parte non investita rende i buoni del Tesoro (`contanti.py`), il debito (cassa negativa) paga 6,75%/360 per
   giorno di calendario. All'esame va il rendimento del conto, con `contanti=` (contati una volta sola).
8. **V5**: SPY = 100% meno la somma dei pesi delle azioni (mai sotto zero), riportato a quel peso ogni giorno. **V6**: SPY 100% più le
   posizioni di V1 con peso dimezzato; il debito è la parte oltre il 100%.
9. **Titolo sparito**: serie che finisce (o buco di oltre 10 giorni di borsa): si esce all'ultima chiusura. Caso accanto -30%: applicato se
   nelle ultime 21 chiusure il massimo supera il minimo di più del 5% (soglia mia: «ultimo mese non fermo»).
10. **Ordini**: si eseguono solo in un giorno con scambi; un acquisto senza barra il giorno dopo si annulla, una vendita aspetta la prima
    apertura. Costi: 0,02% (SPY e prime 100) o 0,05% per lato; tassa SEC 20,60 $ per milione su tutte le vendite di tutto il periodo.
11. **A caso**: ogni giorno tanti ingressi quanti i segnali eseguiti da V1 quel giorno, estratti fra i titoli dell'universo con 252 giorni di
    storia e non posseduti; stesso stop, stessi pesi, stessi costi. Seme 134. Il confronto è con V1.

## Pulizia dei dati (regole fissate prima dei rendimenti)
* Barre a volume zero tolte; un buco di oltre 10 giorni di borsa spezza la serie in due titoli (copre anche i 60 giorni a volume zero della
  prova 131).
* Stessa serie sotto più simboli o più «asof»: se oltre metà dei giorni (stessa chiusura e volume non rettificati) è già in una serie più
  lunga, si scarta.
* Rettifiche: (a) frazionamento noto (Alpaca, operazioni societarie) non applicato o applicato male: si usa (1+resa non rettificata) × fattore - 1;
  (b) rettificato oltre il 50% in un giorno con il non rettificato entro il 25% (prova 128): si usa il non rettificato; (c) rettificato e non
  rettificato diversi di oltre 8 punti, non rettificato entro il 25%, senza frazionamento, scorporo o dividendo che lo spieghi: si usa il non
  rettificato più il dividendo del giorno. Ogni correzione è una riga di `risultati/correzioni.csv`; i movimenti oltre il 60% rimasti sono in
  `risultati/da_guardare.csv`.

## Regole di pulizia aggiunte guardando i soli movimenti dei singoli titoli (sempre prima dei rendimenti di portafoglio)
1. **Scorpori di Alpaca**: Alpaca li registra spesso come «raggruppamenti» con fattore frazionario e li applica a rovescio (FNF -78% contro
   -27%, AAN -93% contro -71%, SRC -91% contro -13%). Scorporo noto (o falso raggruppamento) con rettificato oltre il 15% di perdita (o
   rotto): il giorno vale 0, né guadagno né perdita. Vale anche per gli scorpori non rettificati (ZWS, VYX...).
2. A mano: UHAL 10/11/2022 (9 azioni nuove per 1), IAC 1/7/2020, TRN 1/11/2018, SITC 2/7/2018, CNX 29/11/2017: giorno a 0. BHVN 4/10/2022,
   GRUB 15/6/2021, SPRT 14/9/2021, INBX 31/5/2024: la serie continua con un'altra società o un concambio non rettificato: si taglia il giorno
   prima.
3. Simboli di collaudo delle borse (ZVZZT, ZWZZT, ZJZZT, ZXZZT...) esclusi; barre finte (meno di 1.000 $ scambiati e salto oltre il 50%) tolte.
4. **Elenco dei titoli**: quello di Alpaca non ha le società uscite (mancano TWTR, FRC, SIVB, ATVI, ABMD...). Elenco usato: Alpaca + elenco
   Dolt della prova 131 + simboli dei moduli degli interni (prova 128) + operazioni societarie + tutti i simboli di 1-4 lettere (2016-2018).
   Quattordici società nascoste dal nome di un ETF che usa oggi lo stesso simbolo sono riammesse a mano (lista in `completa.py`).
