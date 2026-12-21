# Prova 126: la rottura dei primi 5 minuti su QQQ, SPY e TQQQ, 2016-2024 (periodo chiuso NON aperto; non committato)

**Cosa può sbagliare**: (1) lo stop è controllato sulle barre al minuto, ma dentro il minuto non si sa se prima è toccato il minimo o il massimo: il minuto d'entrata ha tre letture e l'esito non cambia (V1 fra Sharpe −2,98 e −2,48); (2) lo scarto è la mediana del minuto delle 9:35 e 15:55 per anno, e per l'uscita con lo stop la mezza ampiezza del minuto in cui scatta: lo slittamento oltre il prezzo di stop nei minuti di crollo non è misurato (renderebbe peggio, non meglio); (3) prezzi aggiustati (`adjustment=all`), prestito dei corti e tassa FINRA non contati; (4) nessun dato prima del 4/1/2016 (Alpaca): i primi 15 giorni non hanno l'ATR; (5) l'ordine all'apertura del minuto 9:35 sul demo non è provato.

### Riepilogo
Esito secondo l'esame scritto prima: **NON promettente**. Nessuna delle 6 varianti passa l'esame né il criterio del proprietario: la regola dello studio del 2023 perde in ogni anno su QQQ, SPY e TQQQ (V1: −16,5% l'anno sul conto a leva 1, contro lo SPY +14,5%). La direzione della prima barra porta un po' di informazione (lordo +4,8 punti base per operazione, contro il costo di 12,8) ma non basta a pagare lo stop che scatta 86 volte su 100. Periodo chiuso: non aperto (nessuna variante passa il criterio). 37 righe in `varianti.csv`.

### La prova come è scritta (citata, non riformulata) e scala di tempo
`REGOLE.md`: «direzione dalla prima barra di 5 minuti, entrata subito dopo, stop corto in unità di ATR, uscita alla chiusura»; stop = 0,10 × ATR a 14 giorni, controllato dal minuto 9:35 sulle barre al minuto; uscita all'apertura del minuto 15:55; conto fisso 40.000 $, serie del tipo E (oltre i contanti, conto = contanti + L × serie). Scala di tempo: giornaliera, con barre al minuto per l'ingresso, lo stop e l'uscita. Letture scelte: `AMBIGUITA.md` (15 voci, nessuna bloccante).

### Implementazione (file, commit)
`scarica.py` (barre al minuto 9:30-15:59 di QQQ, SPY, TQQQ per 2264 giorni, circa 13 minuti; giornaliere), `prova.py` (parti `a` dati e scarto, `b` varianti e controlli, `c` direzione a caso, `asta` non ufficiale), `verifiche_prova126.py`, `VERIFICA.md`. Commit: non committato (come da brief). Seme 126.

### Varianti provate (numero totale, elenco, percorso del registro)
6 varianti (V1 QQQ 5 minuti; V2 SPY; V3 TQQQ; V4 QQQ senza stop; V5 QQQ 15 minuti; V6 QQQ con salto notturno concorde) + controlli a, b, c, d, e (2 letture), f + uscita all'asta (6, non ufficiale). Registro: `/home/user/agentic_trading_system/stock/ricerca/prova_126/varianti.csv` (37 righe: comprese due serie di dati e costi e due di V1-V6 scartate per errori miei di codice, segnalate da due righe «nota»; i risultati qui sotto sono quelli delle righe dopo l'ultima nota). Dati: 18 mezze giornate saltate; 2 giorni senza barra 9:35 e 2 senza 9:45 (per fondo); nessun frazionamento (TQQQ 2020-03-16 −25% è un vero crollo).

### Risultati (leva 1; lettura media; 2016-2024, SPY +14,5% / discesa −34%; `risultati/risultati.json`)
| Variante | Sharpe oltre i contanti | t robusto | anni negativi | annuo sul conto | discesa | operazioni/anno | lordo / netto per operazione | costo | quota allo stop | esame | criterio |
|---|---|---|---|---|---|---|---|---|---|---|---|
| V1 QQQ | −2,48 | −8,3 | 9 su 9 | −16,5% | −82% | 246 | +4,8 / −8,0 bp | 12,8 bp | 86% | no | no |
| V2 SPY | −3,29 | −9,9 | 9 su 9 | −15,4% | −78% | 245 | +1,0 / −7,6 | 8,7 | 87% | no | no |
| V3 TQQQ | −2,52 | −7,5 | 9 su 9 | −45,0% | −100% | 241 | +13,3 / −24,5 | 37,7 | 87% | no | no |
| V4 QQQ senza stop | −0,90 | −3,0 | 7 su 9 (2016 e 2018 positivi) | −13,0% | −78% | 246 | +3,9 / −5,9 | 9,9 | 0% | no | no |
| V5 QQQ 15 min | −3,58 | −10,3 | 9 su 9 | −21,0% | −88% | 246 | +2,0 / −10,3 | 12,3 | 88% | no | no |
| V6 QQQ con salto | −1,24 | −3,9 | 8 su 9 (solo 2016) | −5,0% | −44% | 117 | +6,9 / −6,0 | 12,8 | 84% | no | no |
Leve 2 e 4 (lineari): V1 −32% / −56% con discesa −97% / −100%; nessuna variante ha una leva con discesa non oltre −34% (V6 a leva 1: −44%): il criterio resta falso a ogni leva. 2018 e 2022 di V1: −21,6% e −38,5% (oltre i contanti).
**Controlli (V1)**: (a) direzione contraria Sharpe −4,85 (lordo −0,3 bp: la direzione vale qualcosa); (b) direzione a caso, 200 estrazioni seme 126: 95° percentile annuo −19,1% e Sharpe −2,94, mediana −21,5%: V1 (−16,5%, −2,48) li batte, ma tutti perdono; (c) scarto doppio: Sharpe −7,61; (d) senza i 10 giorni migliori (che valgono +35,6% del conto): −3,46; (e) intervallo delle tre letture: Sharpe −2,98 (prudente), −2,48 (media), −2,57 (ottimista); (f) correlazione di V1 con lo SPY −0,015, con la 13 −0,007 (2036 giorni). Non ufficiale, uscita all'asta (chiusura 15:59, scarto 0): V1 −2,33, V4 −0,38 (t −1,2, annuo −5,4%): resta negativo (`risultati/uscita_all_asta_non_ufficiale.json`).

### Variante migliore e sua sensibilità alle varianti vicine
Per Sharpe la «migliore» è V4 (senza stop, −0,90; all'asta −0,38) ma resta negativa e perde in 7 anni su 9; V6 perde meno (−5% l'anno, 117 operazioni). Le varianti vicine (SPY, TQQQ, 15 minuti, tre letture, asta) sono tutte più o meno negative allo stesso modo: l'esito non dipende dalle letture scelte. Nessuna variante è candidata per il periodo chiuso (`risultati/scelta_chiuso.json`: candidate = vuoto).

### Anomalie e possibili errori di motore o dati
Nessun errore di motore o dati. Alpaca non ha il 2015 (ATR assente per 15 giorni, scritto). Le barre del sip esistono anche dopo la chiusura anticipata: le mezze giornate si riconoscono dal volume, non dalle barre. Due miei errori di codice (mezza giornata; SPY del primo giorno mancante) corretti prima di leggere i risultati e annotati nel registro.

### Varianti non previste che proporrei (non eseguite)
(1) solo il lato corto di V6 o V4, per vedere se il guadagno vale più dei costi dove la borsa scende; (2) stop più largo (30-50% dell'ATR): il 86% degli stop dice che 10% è dentro il rumore del minuto; (3) entrata con ordine limite (commissione e scarto più bassi) invece che a mercato; (4) uscita 15:59 all'asta anche per V4 con leva, ma solo se la 124 e la 126 non fossero già un segnale che la famiglia «rottura dell'apertura» non copre i costi.

### Domande aperte
(1) Va bene la lettura del criterio con discesa −34% fisso (ufficiale) accanto a quella con la discesa dello SPY (−33,8%)? Non cambia nulla qui (nessuna passa). (2) Le regole chiedono un RISULTATI di al massimo 20 righe e il brief le sezioni complete: ho tenuto le sezioni. (3) La famiglia «rottura dell'apertura» (19, 37, 38, 89, 100, 124, 126) è tutta negativa: serve ancora provarla?
