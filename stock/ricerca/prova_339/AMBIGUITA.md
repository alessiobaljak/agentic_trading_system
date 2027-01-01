# Prova 339: ambiguità chiuse prima di ogni rendimento

Scritte il 1° gennaio 2027 alle 11:08 UTC dal ricercatore, prima di ogni rendimento e prima di leggere i casi estratti a caso.

## Eventi e testo
1. Ricerca a testo intero: le tre frasi, ciascuna con «per share» e «acquire», moduli 8-K, SC 13D, SC 13D/A, anno per anno 2016-2024. I moduli nuovi «SCHEDULE 13D» (dal 18/12/2024) non sono fra quelli scritti: restano fuori.
2. Bersaglio: nei 13D la società «Subject» della pagina indice; negli 8-K chi deposita (se più di uno, il primo che ha una serie di prezzi). Nessun filtro in più per chi negli 8-K è il compratore: lo misura il controllo dei 40 casi.
3. «La frase»: «non-binding proposal», «non-binding offer», «unsolicited proposal» scritte così (trattino o spazio). Prezzo: importo in dollari «per share» o «per ADS» nel paragrafo della frase, o in quello prima o dopo; prima il paragrafo della frase, poi il più vicino.
   Si escludono il valore nominale («par value») e i dividendi. In un intervallo vale il più basso. Con più frasi nel documento vale la prima con un prezzo valido. «Per unit» non conta (non è un'azione).
4. Scarto del paragrafo (frase o prezzo): parole «14a-8», «shareholder/stockholder proposal», oppure «acquire ... assets / division / business unit / segment».
5. d: prima seduta in cui il deposito è noto (accettato prima delle 15:30 di New York = quel giorno). Ora da `dati/p184/depositi.parquet` (UTC) o dalla pagina indice (New York).
6. «6 sedute prima»: chiusura di d-6, grezza per il rapporto di prezzo e per i 5 $; mediana degli scambi sulle 20 sedute d-25..d-6 (almeno 15 barre). Rendimento d-6..d con prezzi corretti (`correggi()`), meno IWM.
7. Le azioni di deposito estero (ADS) quotate sulle tre borse contano come azioni ordinarie; il rapporto dice quante sono. Fondi (nome con «Fund», «ETF», «ETN») e titoli di prova della borsa fuori.
8. Società e serie: `legame_tutte.parquet` (la società di `cik` con la serie valida a d-6; con più classi la più scambiata).
9. Contratto firmato: 8-K della società con voce 1.01 che contiene «Agreement and Plan of Merger» (ricerca a testo intero ristretta alla società). Noto entro d (e depositato nei 365 giorni prima): il caso si scarta. Noto dopo d nella seduta k: uscita alla chiusura di k+1.
10. «Una volta ogni 365 giorni»: contati fra depositi validi (che passano le regole 2-6).
11. Controllo dei 40: estrazione a caso (seme 339) fra i casi finali di V1; «valido» = proposta o offerta non ancora firmata di acquistare l'intera società bersaglio (o tutte le azioni che il proponente non ha).

## Conto
12. Calendario 2016-01-04 .. 2024-12-31 intero (i primi mesi fermi contano). SPY totale da `dati/SPY.csv`, IWM da `dati/yahoo_IWM.csv` (solo fino al 2024).
13. Uscita a 126 (V3: 63) sedute dopo l'entrata; serie finita prima: ultimo prezzo. Se manca la barra di entrata (d+1) il caso si salta. Stesso giorno: prima le uscite, poi le entrate in ordine di scambi mediani.
14. Quota: 8% (V2: 10%) del valore del conto alla chiusura di entrata, frazioni ammesse per i comprati. IWM a quote intere, obiettivo 50% del valore comprato, rifatto nei giorni con entrate o uscite e a fine mese (entrambe le gambe a peso);
    se a una chiusura comprato più venduto supera il 200% si riportano subito a peso.
15. Dove sta ogni costo (`conto.py`): scarto 0,02% IWM e 100 serie più scambiate (mediana a d-6), 0,05% le altre; tassa SEC 20,60 $/milione venduto; FINRA 0,000166 $/azione (max 8,30 $ per ordine) sulle vendite; registro 0,000003 $/azione e 0,0043 $/azione d'asta (prudenza);
    prestito IWM 3% l'anno sui giorni di calendario; dividendi dentro i prezzi corretti (anche quelli pagati su IWM); debito 6,75%/360 sul comprato oltre il 100% (il ricavato dei corti non lo riduce); contanti (1 - comprato, se positivo) al tasso di `contanti.py`;
    margine controllato ogni chiusura (comprati 25%, fondi 30%), sotto il minimo chiusura forzata. Adesioni volontarie (100 $): nessuna, si esce a mercato e non si aderisce a offerte. Accanto, solo informazione: prestito 0, prestito 15%, debito compensato.
16. Segnale rimescolato: per ogni caso preso, società a caso fra quelle con serie legata a una società, stesse regole di universo a d-6, scambi mediani fra metà e doppio; stessa entrata, stesso numero di sedute, stessa copertura; 100 giri, semi 1..100.
17. Esame: `esame(..., contanti=, sharpe_versioni=[V1,V2,V3], n_versioni=3)` e `giudizio.py`; accanto giorni efficaci non sopra quelli veri e anni col guadagno composto oltre gli interessi.

## Dopo il conteggio (1° gennaio 2027, 12:25 UTC)
La prova si è fermata prima di ogni rendimento (41 casi). I punti 12-17 (conto, spese, esame) sono scritti in `conto.py`, che non è mai stato eseguito.
