# Prova 302: letture scelte

Chiuse il 31 dicembre 2026 alle 15:04 UTC, prima di ogni rendimento. Sempre la lettura più ovvia e prudente.

## Universo
1. Serie di `dati/barre_complete.parquet` (`serie_complete.py`), prezzi passati da `correggi()`. Le 1.000 con la mediana più alta di `dollari` nelle 63 sedute che finiscono il giorno PRIMA dell'entrata (l'ordine all'asta di chiusura si manda prima delle 16:00); almeno 5 $ alla chiusura grezza del giorno prima. Giorni senza barra contano zero.
2. Fondi: nel file di barre i fondi quotati non ci sono (mancano SPY, IWM, QQQ, XLF). Si tolgono inoltre i nomi che dicono ETF, ETN, FUND, SPDR, ISHARES, PROSHARES, DIREXION, VANGUARD.
3. Società della serie: `attacca_serie()`. Con due classi della stessa società nell'universo conta solo la più scambiata.

## Comunicato ed entrata
4. Ogni modulo «8-K» (non le correzioni) con voce 2.02 è un comunicato, anche un'anticipazione dei risultati. Ora da `dati/p184/depositi.parquet` (ora universale, convertita in New York); per le società che lì mancano si chiede alla SEC.
5. Prima seduta intera = la prima la cui apertura (09:30) è uguale o successiva all'ora del comunicato; l'entrata è la seduta dopo quella.
6. Una società già in portafoglio non si ricompra al comunicato successivo.

## Riacquisti e intensità
7. Si usa l'ultimo bilancio (10-Q, 10-K e correzioni) accettato prima delle 15:45 di New York del giorno di entrata, con periodo chiuso da non più di 200 giorni. Valore di `PaymentsForRepurchaseOfCommonStock` alla data di fine periodo; dal secondo trimestre si toglie il valore dall'inizio dell'anno del deposito di tre mesi prima. Se la voce manca ma il deposito ha il flusso di cassa dell'attività, il valore dall'inizio dell'anno è zero. Differenza negativa o deposito precedente assente: non si sa (né ricompratrice né «zero»).
8. Numero di azioni: frontespizio (dal giorno dopo `depositato`; se manca, 75 giorni dopo la data), altrimenti `conti/` (`CommonStockSharesOutstanding`, poi media ponderata), al massimo 540 giorni vecchio, almeno 1 milione. Corretto per i frazionamenti veri (`dati/p253/frazionamenti.parquet`) avvenuti dopo. Prezzo: chiusura grezza del giorno prima.

## Uscita
9. Fine dell'ultimo trimestre = campo `period` (arrotondato a fine mese dalla SEC) dell'ultimo 10-Q o 10-K accettato prima dell'entrata, più multipli di tre mesi fino a contenere il giorno di entrata. Uscita: ultima seduta prima del giorno 15 del mese in cui quel trimestre finisce. Se l'entrata cade quel giorno o dopo, si salta.

## Quote, copertura, inizio
10. Ogni posizione vale il 2,5% (V2 il 5%) del conto alla chiusura di entrata, poi non si ribilancia. Posti liberi: 40; chi esce alla stessa asta libera il posto. Fra candidati dello stesso giorno prima l'intensità più alta.
11. Copertura IWM di V1 e V2: ogni giorno alla chiusura si porta a tante quote intere (per difetto) quante il valore dei lunghi aperti. Prezzi e dividendi di IWM e SPY da Yahoo (la chiusura è quella d'asta).
12. Inizio: la prima seduta con 63 sedute di storia alle spalle e un candidato. SPY parte dalla chiusura di quel giorno, come il conto.
13. V3: per ogni lunga aperta, una corta aperta lo stesso giorno, scelta fra le società dell'universo con comunicato che dà quella stessa entrata e riacquisti dell'ultimo trimestre esattamente zero, dalla più scambiata; esce il giorno della sua lunga. Se non ce ne sono abbastanza, restano meno corte (si conta). Quote intere per difetto (accanto le frazioni).

## Prezzi delle aste
14. Entrata e uscita all'asta di chiusura vera (Alpaca). Se manca o dista più del 5% dalla chiusura della barra, vale la barra (si conta). Senza barra il giorno di entrata l'evento si salta; senza barra il giorno di uscita (sospesa o uscita dalla borsa) si chiude all'ultima chiusura.

## Spese: dove sta ciascuna (`conto.py`)
* Commissione 0. Scarto e slittamento 0 (solo aste). Tassa SEC 20,60 $ per milione venduto, FINRA 0,000166 $ per azione venduta (massimo 8,30 $), 0,0043 $ per azione per lato: funzione `spese`.
* Prestito 3% l'anno (giorni di calendario su 360) su tutti i corti, IWM compresa; accanto prestito zero.
* Interesse 6,75% su 360 giorni di calendario sui lunghi oltre il conto, il ricavato dei corti non lo riduce (accanto compensato).
* Margine ogni giorno: lunghi 25%, IWM e corti da 5 $: il più alto fra 5 $ a quota e il 30%; sotto 5 $: il più alto fra 2,50 $ e il 100%; sotto il minimo si chiude tutto alla chiusura del giorno.
* Contanti: la parte del conto non impegnata nei lunghi (conto meno valore dei lunghi, se positiva) rende il tasso di `contanti.py`; il ricavato dei corti non rende.
* Dividendi: dentro i prezzi corretti («all» per i titoli, `Adj Close` per IWM): i lunghi li incassano, i corti li pagano.
* Adesione a operazioni volontarie (100 $): non si aderisce a niente, costo zero.

## Segnale rimescolato e controllo
15. Ogni mese del comunicato: fra tutti gli eventi dell'universo con un'uscita valida si estraggono tanti eventi quante sono le ricompratrici vere, e a loro si danno a caso le intensità vere di quel mese. 100 giri, seme 302.
16. Finestra chiusa: per ogni operazione eseguita di V1, stessa società comprata all'asta di uscita e venduta alla sua entrata successiva (il comunicato dopo), stessa quota, stessi 40 posti, stessa copertura.
17. «Seconda probabilità»: serie differenza strategia meno SPY con lo sconto per tre versioni (`esame(x - spy)`), come chiede `stock/README.md`.
