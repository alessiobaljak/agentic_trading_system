# Prova 195: punti non chiari e lettura scelta (scritti il 26/12/2026, prima di calcolare qualunque rendimento)

Nessun punto cambia il senso della prova. Dove c'erano due letture si è presa la più prudente.

## Annunci e trimestri
1. «Annunci attesi»: tutti gli 8-K con voce 2.02 della società (moduli 8-K, non le correzioni 8-K/A), uno ogni 45 giorni al massimo (il primo), più 364
   giorni dalla data di accettazione di New York. Se due finiscono sullo stesso trimestre vale il primo. Sono il denominatore della copertura, con o senza punteggio.
2. Trimestre di un anno prima (t−4): l'ultima fine di periodo nota che cade fra 115 giorni prima e 5 giorni dopo la data dell'8-K di un anno prima.
3. Le fini dei periodi nei file della SEC sono arrotondate a fine mese: la tolleranza di 20 giorni vale quindi «stesso mese». I 20 trimestri da t−4 a t−23
   devono essere di seguito (distanza fra una fine e la precedente di 2-4 mesi) e t−8, t−12, t−16, t−20 nello stesso mese di t−4. Chi ha le fini a metà mese che saltano di mese resta senza punteggio.
4. Voce: per ogni periodo `NetIncomeLoss`, se manca `ProfitLoss`; solo in dollari (USD). Quarto trimestre = anno (`qtrs=4` di un modulo 10-K) meno i tre
   trimestri precedenti; solo se non si può calcolare si usa il trimestre `qtrs=1` pubblicato per quel periodo.
5. «Valori accettati fino a quel momento»: accettazione entro le 16:00 di New York (13:00 nelle sedute corte) della seduta prima dell'entrata.
6. Soglia: 80° (o 90°) centile dei punteggi degli annunci attesi della stessa versione con data attesa nei 365 giorni di calendario prima del giorno
   del calcolo del punteggio (esclusi); «alto» = strettamente sopra. Nel 2016 l'universo ha solo i 500 grandi (la tavola dei medi comincia nel 2017):
   non si aggiungono società con l'universo di dopo.
7. «Seduta attesa»: la prima seduta nel giorno atteso o dopo. Entrata = attesa meno 5 (1, 10) sedute.
8. «Conti già usciti»: un 8-K 2.02 accettato fra 10 giorni prima della fine stimata di t e la chiusura del giorno di entrata: il segnale si salta.
9. Uscita della V0 e V3: la prima fra la chiusura della prima seduta che apre (9:30) dopo l'ora di accettazione dell'8-K (un 8-K prima delle 9:30 di una
   seduta vale per quella seduta) e la seduta attesa più 10. V1 e V2 escono a data fissa.

## Universo, simboli, prezzi
10. Universo: il titolo è nella tavola dei 500 o dei 1.000 nel giorno del calcolo del punteggio, con prezzo grezzo delle 15:30 (`P1`) almeno 5 $.
11. Società: la stessa regola della 184 (`legame`: ultimo modulo 3/4/5 con quel simbolo, prima del giorno, non oltre 540 giorni). Chi ha cambiato simbolo
    dopo resta fuori. Con due classi della stessa società si tiene il simbolo più corto (poi in ordine alfabetico).
12. Prezzi: file Alpaca «all» in casa (`alpaca_*_2015-01-01_2024-12-31_all`), altrimenti `dati/p167`; poi `correggi()`.
13. Simbolo riusato (deciso prima dei rendimenti): Alpaca dà sotto un simbolo la storia di chi lo porta oggi. Si toglie dall'universo ogni caso in cui,
    dopo quel giorno ed entro il 2024, un'altra società che prima aveva un simbolo diverso passa a quel simbolo (almeno 5 moduli 3/4/5 con esso, e almeno l'80% dei suoi moduli nel
    primo anno: è il caso COR; la soglia più larga di 2 moduli toglieva Ford, Agilent e Philip Morris per errori di battitura, visto sull'elenco, prima dei rendimenti).
    Usa un fatto successivo, ma solo per scartare un dato sbagliato, non per scegliere.
14. Controllo di valore di borsa: azioni del bilancio (ultimo dato accettato prima del giorno, non più vecchio di 400 giorni) per `P1`. Trattamento: vedi punto 19.

## Copertura, conto, lettura
15. Anno di un annuncio = anno del giorno di entrata. «Eventi scelti»: annunci con punteggio alto, prima del salto per conti già usciti (si riporta anche dopo).
16. Controllo 2: «annunci veri» = il primo 8-K 2.02 dopo 10 giorni prima della fine stimata di t (quello su cui esce la V0), fra gli annunci attesi con punteggio calcolabile
    o almeno con il trimestre riconosciuto; si conta la distanza in sedute fra il suo giorno e la seduta attesa. Si riporta accanto la quota contando
    anche come mancati gli attesi senza annuncio entro 60 giorni.
17. Il conto comincia alla prima seduta del primo anno giudicato, tutto in SPY; nessuna posizione aperta prima. Le posizioni aperte al 31/12/2024 valgono
    la chiusura di quel giorno. Lo SPY di confronto non paga spese (come nella 190).
18. Rimescolati: per ogni operazione segnalata un titolo a caso fra gli annunci attesi nella stessa settimana di calendario (della data attesa), stessa versione,
    con o senza punteggio, diverso dall'originale; stesse sedute di entrata e uscita; si rimescolano tutte e quattro le versioni (serve allo sconto) e si legge la V0, come nella 190.
19. Esito del controllo di valore di borsa (contato prima dei rendimenti, sulle operazioni scelte di tutte le versioni): 82 righe con valore sotto 50 milioni,
    nessuna sopra 3.500 miliardi, 1.823 senza numero di azioni. Guardati i casi: KO, MCD, PCAR, ROP, FLIR, GRMN ecc. sono azioni scritte in migliaia o milioni
    nel bilancio, oppure zero (POR, AZPN): è un errore di unità del bilancio, non del simbolo. EDSA è una società piccola vera. **Nessuno scartato.** Il controllo
    vede solo gli sbagli grossi: un simbolo riusato con valore verosimile lo ferma solo il punto 13.
20. Controllo 1: 27 su 30 identici (soglia 27). I 3 altri: RRGB (trimestre di 16 settimane: il rifacimento usava 20 giorni di tolleranza sul quarto trimestre;
    con 31 i 20 valori sono identici), PF (i trimestri del 2011 non sono in companyconcept), EIX (companyconcept ha un valore ripresentato nelle note, i file
    trimestrali solo quello del prospetto: punteggio 8,8 contro 9,0).
