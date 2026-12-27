# Prova 306: verifica prima del calcolo (27 dicembre 2026)

Regole: `TRECENTOSEIESIMA.md`, commit 91b6059. **Nessun rendimento calcolato né guardato**: solo conteggi degli scatti e cancello 0. Nessuna variante eseguita, niente nel registro delle varianti, nessun commit.

**Esito: eseguibile.** Nessun punto blocca. Le scelte sotto chiudono le ambiguità; vanno confermate (o cambiate) prima del calcolo.

## Ambiguità e scelta proposta

1. **sigma e chiusura(t-1)**: chiuso dal testo, nessuna informazione dell'ora t. Come nella 305: scarto tipo su 720 ore fino a t-1, almeno 500 rendimenti validi; senza chiusura di t-1 non c'è ordine. L'universo del giorno è quello settimanale di F5; tolto BTCUSDT non si rimpiazza (99 monete). Il massimo orario, che il codice della 305 non carica, si legge a parte con `vault.ore_sviluppo`, con lo stesso taglio per i contratti rilanciati.
2. **Apertura del minuto 1**: se il minuto 1 manca, vale l'apertura del primo minuto esistente fra 1 e 59 (casi trovati: 0). Se l'ora apre già sopra L ma il minuto 1 apre sotto, l'ordine c'è (casi: 0). Un tocco solo nel minuto 0 non conta.
3. **Scatto e prezzo**: nessuno sguardo nel futuro. La decisione (il livello L) è nota prima dell'ora; la chiusura del minuto m serve solo come prezzo pagato, a sfavore. Lo scarto si conta come nella 305: costo di (0,05% + scarto) sul valore, in entrata e in uscita.
4. **Uscita**: chiusura del minuto m dell'ora t+H. Se quel minuto manca, l'ultima chiusura di quell'ora fino a m; se manca tutta l'ora (o il file), l'ultima chiusura oraria disponibile.
5. **Moneta occupata**: fino all'ora t+H compresa; nuovo ordine dall'ora t+H+1. Un ordine saltato a conto pieno non occupa la moneta.
6. **40 posizioni, stesso minuto**: la posizione occupa il posto fino al suo minuto d'uscita **compreso**; il posto serve a chi scatta da un minuto successivo (l'uscita è alla chiusura del minuto, lo scatto avviene durante). Ordine dentro l'ora: (minuto, nome alfabetico). Casi in cui cambia qualcosa: AS-A 2, AS-B 0, AS-C 5.
7. **Valore del conto a t-1**: realizzato più valore corrente delle aperte alle ultime chiusure orarie, con costi d'entrata e funding già pagato; il costo d'uscita si conta all'uscita (come nella 305). Il 5% è uguale per tutti gli ordini della stessa ora. Valore della posizione fissato all'entrata. Le regole non prevedono liquidazione: si riporta il minimo del conto sul valore delle posizioni.
8. **Funding**: si pagano i regolamenti delle ore da t+1 a t+H (l'entrata al minuto 1 o dopo salta quello delle t; l'uscita entro la chiusura dell'ora t+H non paga quello all'inizio di t+H+1). Stessa regola nel caso di riserva. Prezzo al pagamento: apertura dell'ora, come nella 305.
9. **Senza minuti**: la riserva si applica se quell'ora non ha minuti (file assente o ora vuota); nelle priorità vale minuto 59. Con i dati scaricati non serve mai in entrata; in uscita 1 caso (AS-C).
10. **Controllo 1, ore a caso**: si segue il testo alla lettera (apertura di t', chiusura dell'ora t'+H). Ore ammesse: stesso anno, dentro il periodo, con t'+H entro il 29 dicembre 2024. Moneta senza apertura in t' saltata; uscita mancante = ultima chiusura. Funding delle ore da t'+1 a t'+H. «Scatto» = operazione presa (non quelle saltate a conto pieno). Superare = strettamente sopra il 95° percentile. Nota: il caso dura H ore più una ora intera, il vero circa H ore.
11. **Controllo 2, contro Bitcoin**: si segue il testo (chiusura di BTCUSDT dell'ora t+H diviso chiusura dell'ora t, meno 1; senza costi né funding di Bitcoin). Nota: la finestra di Bitcoin comincia alla fine dell'ora t, l'operazione al minuto m: non coincidono (minuto mediano dello scatto: 38). Non è sguardo nel futuro nel segnale, è una misura sfasata.
12. **Controlli 3 e 5**: scarto 0,30% (e 0,50% descrittivo) per tutte le monete al posto di 0,01/0,02%, commissioni invariate, stesse operazioni. «Senza i 5 giorni migliori»: media delle operazioni rimaste, senza rifare il conto (il composto rifatto si riporta a parte, descrittivo).
13. **Stop del conto**: alla prima chiusura oraria con conto a −35% o peggio dal massimo, tutto chiuso a quella chiusura con costi a mercato; nessun ordine fino al lunedì dopo ore 00:00 UTC (se scatta di domenica, il giorno dopo); il massimo riparte dal valore alla ripartenza. Possono esserci più stop. Passa se il conto finale è sopra il capitale iniziale.
14. **Settimane e ultimo giorno**: 208 settimane dal 4 gennaio 2021 al 29 dicembre 2024; rendimento del giorno alla chiusura dell'ora 23. Ordini solo con t+H entro l'ultima ora del 29 dicembre.
15. **Base F5**: `base_F5.csv.gz` e `confronto_T1s_F5.csv.gz` hanno entrambi 1.456 giorni, 4 gennaio 2021 - 29 dicembre 2024: stesse date.
16. **Compagna**: i cinque criteri come nella 305, ma con **10.000 giri e seme 306** (il codice della 305 ha 200 giri: i valori si passano senza modificare il file). (b) e (d): discesa non più profonda, uguale va bene; (e) strettamente sopra. Bitcoin del criterio (d): `quota` e `riferimento_g1` come nella 305.
17. **Esame**: `asticella.esame` sulle 3 serie settimanali insieme, come nella 305.
18. **Descrittivi**: «dal minuto 5» = ordine attivo dal 5 al 59, con la regola dell'apertura sul minuto 5. «Discesa sui minuti»: tutte le posizioni aperte minuto per minuto, sulle chiusure dei minuti (e accanto sui minimi); i file di entrata e uscita coprono tutte le ore di tenuta. «Con BTC dentro» richiede di scaricare in più i minuti di Bitcoin dei suoi giorni.

## Cancello 0 (superato per tutte e tre)

File: 15.814 coppie moneta-giorno (258 monete), 846 MB, nessun errore e nessun file assente; ultimo giorno 28 dicembre 2024.

| variante | ore con massimo >= L | scatti | presi | saltati (conto pieno) | giorni UTC | giorni per anno 2021 / 2022 / 2023 / 2024 | copertura minuti |
|---|---|---|---|---|---|---|---|
| AS-A | 11.955 | 10.013 | 9.505 | 508 | 1.288 | 292 / 330 / 350 / 316 | 100% |
| AS-B | 2.644 | 2.341 | 2.271 | 70 | 801 | 164 / 202 / 268 / 167 | 100% |
| AS-C | 11.955 | 8.088 | 7.344 | 744 | 1.259 | 280 / 326 / 343 / 310 | 100% |

| variante | scatti per anno 2021 / 2022 / 2023 / 2024 | ore scartate: moneta occupata | ore scartate: minuto 1 già a L o sopra | ore scartate: tocco solo nel minuto 0 |
|---|---|---|---|---|
| AS-A | 1.699 / 2.747 / 3.213 / 2.354 | 1.883 | 42 | 17 |
| AS-B | 367 / 683 / 840 / 451 | 282 | 15 | 6 |
| AS-C | 1.347 / 2.260 / 2.566 / 1.915 | 3.812 | 40 | 15 |

I giorni sono contati su tutti gli scatti, saltati compresi (uguali anche contando solo i presi).

## Come sono stati contati
Script temporanei in `/tmp/claude-0/-home-user-agentic-trading-system/9da12ffe-13c5-5904-8f7e-5ce576103042/scratchpad/v306_script/`, minuti in `.../scratchpad/v306_min/` (fuori dal repository; se la cartella sparisce si riscaricano in circa 7 minuti). Dati di casa solo tramite il codice della 305 e `vault`. Di ogni minuto sono stati letti solo tempo, apertura e massimo.

## Un errore mio
Per cercare una funzione ho lanciato una ricerca di testo su tutta `research/`, che comprende `research/data`. L'ho interrotta appena me ne sono accorto; non ha mostrato nulla di quei file.
