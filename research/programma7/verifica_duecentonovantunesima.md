# Prova 291 — verifica delle regole e programma della misura (23 dicembre 2026)

Regole: `DUECENTONOVANTUNESIMA.md`, commit `27bb82c` (22 dicembre). Nessun rendimento calcolato né guardato.

## Esito
**Eseguibile: sì**, con le scelte elencate sotto (da confermare e, se si vuole, scrivere nelle regole **prima del 28 dicembre**).
Il calcolo settimanale funziona; **l'esame finale oggi non si può chiamare** (vedi «Cosa manca», punto 1).

## Controlli di dati della sezione 4 (dati fino al 21 dicembre)
Il file di candele del 22 non era ancora uscito alle 08:28 UTC del 23: si è usato il giorno prima. Elenco completo con tipo e
tasso di ogni contratto: `risultati_duecentonovantunesima/controlli_2026-12-22.json`.

1. **Contratti ammessi: 83** (75 azioni e fondi, 5 metalli, 3 energia, nessuna valuta). Scartati: 159 per volume sotto 5 milioni,
   14 con meno di 30 giorni. Ben sopra 20.
2. **Funding dei 7 giorni zero o uguale al valore di base: 10,8%** (soglia 60%). La classifica non è vuota.
3. **Tasso di interesse: 0 per tutti gli ammessi** (campo `interestRate` di `premiumIndex`): quindi il «valore di base» è zero.
   Tipi: `TRADIFI_PERPETUAL` con `underlyingType` azioni (anche coreane, di Hong Kong, cinesi, di Taiwan) e materie prime.

## Prova a secco (lunedì 21 dicembre, non salvata)
Ammessi 81; comprati 17, venduti 16; peso massimo 28,7% del conto; zero o base 10%. La banda parte vuota.

## Dati: da dove vengono
* Candele (giornaliere e a un'ora): file di `data.binance.vision`.
* Elenco dei contratti, tasso di interesse, intervalli e funding: `www.binance.com/fapi/v1/...`, che da qui risponde (è la strada
  già usata da `programma6/funding_api.py` e `tipi_contratto.py`); `fapi.binance.com` e la macchina non sono stati usati.
  Serve per forza: l'archivio non ha il file giornaliero del funding (prova di oggi: 404), solo quello a mese finito.
  Quindi **da qui si può sapere quali contratti esistono il 28 dicembre**.

## Come si lancia
`python3 -m research.programma7.duecentonovantunesima`
* **Lunedì 28 dicembre dopo le 13:00 e prima delle 15:00 UTC**: salva `risultati_duecentonovantunesima/decisioni/2026-12-28.json`.
  Va committato subito (è la data certa della decisione).
* Nei lunedì dopo, stesso comando: salva la decisione nuova e calcola le settimane chiuse. Una settimana si chiude il lunedì alle
  15:00 e il suo file esce il martedì: il lunedì 4 gennaio non c'è ancora niente; la prima settimana si vede **da martedì 5**.
* `FERMA: ...` dice quale file o dato manca: si rilancia più tardi. Non salva niente di parziale.
* `--controlli` e `--secco AAAA-MM-GG` non salvano decisioni. La prima volta scarica circa 8.000 piccoli file (1-2 minuti).

## Punti ambigui e scelta fatta nel programma
1. «Candela della domenica presente»: presente e con volume sopra zero. Se manca il **file** di un contratto in contrattazione,
   il programma si ferma (non lo scarta).
2. «30 giorni di vita»: quotato (`onboardDate`) da almeno 30 giorni prima di lunedì 00:00; le candele di prima non si usano.
3. «Mediana del volume dei 30 giorni»: volume in USDT, 30 giorni di calendario fino alla domenica, fine settimana compresi.
4. Volatilità: `ottava.sigma_30` (la stessa di F5), sulle chiusure fino alla domenica.
5. Nessun limite ai «primi 100» per volume (F5 lo ha, le regole di FT no).
6. «Perpetui che non sono monete»: `PERPETUAL` o `TRADIFI_PERPETUAL` in contrattazione, con «TradFi» o tipo diverso da COIN. Fuori
   `PREMARKET` e «Pre-IPO» (società non quotate) e gli indici con sottotipo «Crypto» (BTCDOM, ALL). Per il resto vale il tipo
   scritto da Binance, senza giudicare i singoli nomi. I fondi a leva (per esempio SOXL e TQQQ) restano dentro.
7. «Funding dei 7 giorni fino a lunedì 00:00»: pagamenti dopo lunedì precedente 00:00 e fino alle 00:00 di lunedì **comprese**.
8. «Uguale al valore di base»: somma dei 7 giorni uguale al tasso di interesse per il numero di pagamenti.
9. Controllo 2 (60%): ferma solo prima della partenza; dopo si registra la quota e basta.
10. Partenza: se una settimana ha meno di 20 contratti prima della partenza, la prova aspetta (quelle settimane non contano);
    dopo la partenza è una settimana in contanti e la banda riparte vuota, come in F5.
11. Tetto del 30%: `f5.tetto_per_moneta`, dopo il 150% per lato; il peso è quello al momento della decisione.
12. Decisione non fatta in tempo: si può salvare dopo (usa solo dati di prima di lunedì) ed è segnata «in ritardo». Limite: un
    contratto chiuso nel frattempo non comparirebbe più.
13. Borsa americana chiusa: segnata per i lunedì festivi ordinari (le chiusure straordinarie non sono previste).
14. Settimana: apertura dell'ora 15:00 di lunedì → apertura dell'ora 15:00 del lunedì dopo; funding pagati in mezzo, sul peso
    iniziale (come `terza.conto`); spese sul giro con i pesi che derivano col prezzo. Nessuna liquidazione né margine (il conto a
    portafoglio di F5 non li ha): con 300% un contratto al 30% che raddoppia contro pesa il 30% del conto.
15. Contratto tolto dal listino: chiuso all'ultima chiusura disponibile, con la spesa della chiusura.
16. Frazionamenti e adeguamenti: da qui non si leggono gli annunci. Se un prezzo salta (oltre 20% fra due ore o 40% nella
    settimana) il programma si ferma e chiede una riga in `risultati_duecentonovantunesima/adeguamenti.json`
    (`{"simbolo", "ora_utc": "AAAA-MM-GG HH:00", "nota"}`, oppure `"nessuno": true`). Un adeguamento piccolo sfuggirebbe:
    **gli annunci di Binance vanno guardati ogni lunedì**.
17. Sharpe su 52 settimane; discesa sulle chiusure settimanali; «senza le 3 settimane migliori» tolte per prezzo più funding per
    il criterio dell'esame, e per netto nel numero mostrato accanto.
18. Metalli: XAU, XAG, XPT, XPD, COPPER; energia: CL, BZ, NATGAS; tutti i tipi «EQUITY» sono «azioni e fondi».
19. Correlazione con F5: con le settimane di F5 in `programma6/paper/paper.json` (stesso lunedì, sfasate di 15 ore).
20. «Chiude» con almeno 26 settimane e netto composto negativo: il programma lo scrive, ma non smette da solo.

## Cosa manca
1. **L'esame** (`asticella.esame`): `asticella.periodo` taglia tutte le serie al **5 ottobre 2026**, quindi le settimane di FT
   (dal 28 dicembre) sparirebbero. Lo può sistemare solo la sessione principale; serve fra almeno 26 settimane. Non l'ho toccato.
   Va deciso allora anche cosa vuol dire «settimane» per il mazzo (FT è fuori dal periodo di tutte le altre serie).
2. Area del progetto e uso dalla Svizzera: domande già aperte nelle regole.
3. Niente fa partire il programma da solo il lunedì: va messo in un giro della sessione principale.
4. `RISULTATI_DUECENTONOVANTUNESIMA.md` e `trials/duecentonovantunesima.csv` nasceranno con la prima settimana chiusa (come chiesto).
5. Non committato: programma, test, `controlli_2026-12-22.json`, questo file.

## Verifiche
`tests/test_ft_duecentonovantunesima.py` (dati finti: niente dopo lunedì nella decisione, non si riscrive, tetto, meno di 20,
conto uguale a `terza.conto`, rapporto solo con una settimana chiusa), insieme a `test_vault.py` e
`test_strategie_restano_accese.py`: 13 passati. Non eseguita tutta la batteria di test. Il calcolo delle settimane chiuse è provato
**solo con dati finti** (non esiste ancora una settimana vera).
