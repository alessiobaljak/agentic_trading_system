# Risultati della prova 184 (la tendenza a più orizzonti, canali di Donchian a 9 orizzonti)

## Riepilogo
NON PROMETTENTE, tutte e due le varianti (esame in vigore, periodo di sviluppo 2021-2024, 208 settimane). A: rendimento composto +62,2%, discesa più grande -44,2%, Sharpe 0,41, t robusto 0,88, probabilità che non sia fortuna 0,005, 2022 negativo (-23%). B: +9,1%, discesa -52,6%, Sharpe 0,18, t robusto 0,38, probabilità 0,001, 2023 e 2024 negativi. Correlazione settimanale con F5: -0,19 (A), -0,15 (B); con G1: 0,00 (A), 0,06 (B): bassa, ma la prova non passa. Il periodo chiuso non è stato toccato.
Nota importante: questa idea (stesso studio, stessi nove orizzonti, stesse 20 monete) è già stata provata il 19 ottobre 2026 nel programma 6, seconda prova (`research/programma6/SECONDA.md`, sezione 2; codice `programma6/seconda.py`: PERIODI, segnale_moneta, pesi_regola). Le regole della 184 dicono «mai provata»: non è esatto. Non ho letto i risultati di quella prova.

## La prova come è scritta e scala di tempo
Regole: `research/programma7/CENTOTTANTAQUATTRESIMA.md` (commit f78610e). Scala: candele a 1 giorno, decisione alla mezzanotte UTC, ordine all'apertura del giorno dopo, tenuta apertura-apertura; settimane lunedì-domenica per l'esame. Sviluppo 1 gennaio 2021 - 31 dicembre 2024; 20 monete con più dollari scambiati nei 30 giorni, almeno 365 giorni di storia; nove orizzonti 5-360; pesi quota x (1/sigma) normalizzati sulle 20, tetto 25%; ribilancio se la variazione supera 1 punto; costi 0,05% + scarto (0,01% BTC, ETH, SOL; 0,02% le altre), funding vero.

## Implementazione
`research/programma7/centottantaquattresima.py`, non committato (richiesta del brief); il registro delle varianti riporta il commit HEAD al momento (nessun commit nuovo). Seme 184 (nessun elemento casuale). Dati solo con `vault.pannello_sviluppo()`; `vault.controlla_serie` prima di ogni salvataggio; `tests/test_vault.py` passa (4 test). Calcolo: circa 50 secondi.

## Varianti provate
2 (A solo acquisto, B acquisto e vendita), nessun errore. Registro: `research/trials/centottantaquattresima.csv` (2 righe + intestazione).

## Risultati (sviluppo 2021-2024, 1.461 giorni, 208 settimane)
| | A | B |
|---|---|---|
| rendimento composto | +62,2% | +9,1% |
| discesa più grande | -44,2% | -52,6% |
| Sharpe su 52 settimane | 0,41 | 0,18 |
| anni (composti) 2021/22/23/24 | +56,2 / -20,6 / +23,9 / +5,7% | +33,7 / -4,1 / -5,6 / -9,8% |
| anni sulla serie settimanale (esame) | +46,1 / -23,2 / +23,0 / +10,3% | +29,3 / +5,4 / -3,7 / -5,7% |
| t robusto / settimane efficaci | 0,88 / 243 | 0,38 / 230 |
| probabilità che non sia fortuna (soglia 0,80) | 0,005 | 0,001 |
| regola di prima del 27 novembre | stesso esito (non promettente) | non promettente |
| spese totali (4 anni) / con ordine limite | 2,7% / 1,5% | 5,7% / 3,2% |
| spese l'anno | 0,4-0,9% | 1,3-1,7% |
| costo medio per giro di peso | 0,068% | 0,068% |
| funding pagato (4 anni) | 25,8% | 28,4% |
| lordo (4 anni, somma) | 96,0% | 70,6% |
| entrate / uscite l'anno (2021-24) | 146-188 / 137-172 | 200-238 / 184-234 |
| esposizione media / tempo in contanti | 26% / 6% | 39% / 0% |
| rendimento con ordine limite | +64,2% | +11,8% |
| correlazione settimanale F5 / G1 (208 settimane comuni) | -0,19 / 0,00 | -0,15 / 0,06 |
Anno peggiore: A 2022 (-20,6%), B 2024 (-9,8%) e la discesa più grande del 2022. Il funding pagato sulle posizioni lunghe (circa 26% in 4 anni) mangia gran parte del lordo.

## Variante migliore e sensibilità
A è meglio di B su ogni misura. Non ci sono varianti vicine ammesse dalle regole, quindi nessuna sensibilità misurata. Con A nessuna soglia dell'esame è raggiunta (2022 negativo, t 0,88, probabilità 0,005).

## Anomalie e possibili errori
* Duplicato di fatto della seconda prova del programma 6 (vedi Riepilogo): cambia il conto delle «famiglie nuove» (non è un'idea mai provata). Differenze dalle regole di allora: uscita al punto di mezzo senza stop che sale, pesi 1/sigma sulle 20, universo giornaliero, tetto 25%.
* Poche monete all'inizio del 2021: i canali da 250 e 360 giorni si riempiono tra fine 2020 e 2021 (il pannello parte il 1° gennaio 2020), quindi la quota in gennaio-dicembre 2021 è calcolata con meno orizzonti; la 360 è disponibile pienamente solo dal 2021 per le monete già presenti nel 2020. Universo medio 19,7 monete.
* Avviso innocuo di divisione per zero nel tetto di esposizione (sostituita dal valore corretto).
* Nessun errore di motore o dati trovato.

## Varianti non previste che proporrei (non eseguite)
Nessuna. (Il funding sulle posizioni lunghe pesa molto: solo un'idea da guardare dopo, non una variante.)

## Domande aperte
1. Il duplicato con la seconda prova del programma 6 va contato come famiglia nuova o come ripetizione? Lo decide la sessione principale.
2. Il periodo chiuso resta chiuso: la prova non passa, quindi nessuna apertura.

## Letture delle regole che ho dovuto scegliere
1. «Massimo dei massimi» = massimo degli high; canale basso = minimo dei low; punto di mezzo = (massimo degli high + minimo dei low)/2 dei L giorni t-L..t-1 (senza t); servono L giorni pieni, altrimenti nessun segnale.
2. Il segnale del giorno t (chiusura di t, canali fino a t-1) decide per il giorno t+1 (ordine all'apertura di t+1).
3. Uscita senza stop che sale: ogni giorno si guarda il punto di mezzo di quel giorno (canale dei L giorni prima); dentro non si ricalcola altro.
4. Universo: somma dei dollari scambiati nei 30 giorni fino a t compreso; storia: almeno 365 giorni di candele nel pannello fino a t; sigma = deviazione standard (ddof 1) dei 30 rendimenti fino a t; la somma di 1/sigma è sulle monete dell'universo con sigma valida.
5. Tetto 25%: taglio del peso, il resto resta in contanti (non ridistribuito). Somma assoluta al massimo 100%.
6. Ribilancio: solo se la variazione supera 1 punto (0,01), con eccezione: obiettivo zero e posizione presente = si chiude sempre (altrimenti piccole posizioni non uscirebbero mai). Con un solo orizzonte (peso circa 0,5%) la moneta non entra mai: effetto vero della regola scritta.
7. Costi: commissione e scarto sul valore scambiato; la versione con ordine limite usa 0,02% + lo stesso scarto, calcolata sugli stessi scambi (pesi che derivano dal conto a mercato).
8. B: corti simmetrici (chiusura sotto il canale basso, uscita sopra il punto di mezzo); quota = (lunghi - corti)/9 per moneta.
9. Contanti senza rendimento; funding con il segno della posizione (corti incassano se positivo).
10. Settimane per l'esame: solo lunedì-domenica intere dal 4 gennaio 2021 al 29 dicembre 2024 (la settimana del 30 dicembre arriva nel 2025). Correlazioni con F5 e G1 sulle settimane comuni (serie `risultati_ventiquattresima/settimane_F5.csv.gz`, `risultati_prima/settimane_G1.csv.gz`, non a giorni).

## Riga 184 proposta
`184: TE: la tendenza a più orizzonti (canali di Donchian a 9 orizzonti, 20 monete, pesi dalla volatilità; Zarattini, Pagani e Barbon 2025): A solo acquisto, B acquisto e vendita; sviluppo 2021-2024: NON PROMETTENTE (A: +62,2%, discesa -44,2%, Sharpe 0,41, t robusto 0,88, probabilità 0,005, 2022 negativo; B: +9,1%, Sharpe 0,18); correlazione con F5 -0,19 e con G1 0,00; periodo chiuso non aperto; di fatto ripete la seconda prova del programma 6 (19 ottobre 2026).`
