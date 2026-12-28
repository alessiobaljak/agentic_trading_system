# Prova 308: vendere in attesa sulle fiammate delle monete appena quotate (28 dicembre 2026)

## Riepilogo
**Nessuna delle due varianti è promettente.** Il cancello è passato; entrambe battono le ore a caso, ma non guadagnano: netto a operazione +0,06% (A) e -0,12% (B), conto composto -0,6% e -9,0% in quattro anni, t 0,04 e -0,16. Solo sviluppo (2021-2024); il periodo chiuso non è stato toccato.

## La prova come è scritta, e scala di tempo
Scala: ordine limite di 24 ore eseguito sulle candele a 1 minuto, uscita dopo 72 ore, conto composto ora per ora, esame sulle settimane.

> ## Dati e universo
> * `research/src/vault.pannello_sviluppo()`; tutti i perpetui in USDT con la prima candela giornaliera dal 2021-01-01 (312 nel 2021-2024),
>   compresi quelli poi tolti; esclusi i non monete e le parti dopo un rilancio.
> * Candele a 1 ora (`ore_sviluppo`) e **candele a 1 minuto dei soli giorni con un ordine eseguito**: per le monete fuori dalle 100 possono
>   mancare; il ricercatore lo controlla per primo e, se mancano, le scarica dall'archivio pubblico. Senza minuti non si calcola.
> 
> ## Regole
> * Giorni di vita dal 3° al 31° (indice 2..30 dalla prima candela giornaliera). Alle 00:00 UTC, se non c'è una posizione sulla moneta,
>   ordine di vendita limite a `apertura × (1 + X)`, valido 24 ore.
> * Eseguito solo se il prezzo di un minuto **supera** il livello di almeno 0,02%; prezzo di esecuzione = il livello, mai meglio. Chi non
>   si esegue è perso, nessun inseguimento.
> * Protezione: ricompra a mercato a `prezzo di vendita × 1,30` (scarto doppio, 0,04%; se il minuto apre oltre, si paga l'apertura). Se il
>   minuto dell'esecuzione arriva anche alla protezione, è presa.
> * Uscita: a mercato 72 ore dopo l'esecuzione (o all'ultimo prezzo se il contratto chiude prima).
> * Spese: 0,02% in entrata; 0,05% più 0,02% di scarto in uscita; funding vero.
> * Conto: 5% del valore a operazione, al massimo 10 insieme (se sono di più nello stesso minuto, ordine alfabetico).
> 
> ## Varianti (2)
> * **A**: X = 25% (393 casi contati sul giornaliero, 183 monete, 279 giorni; 2021 113, 2022 28, 2023 104, 2024 148).
> * **B**: X = 15% (1.062 casi, 265 monete, 559 giorni; 287, 86, 268, 421).
> I casi contati sono giorni, prima della regola «una posizione per moneta»: le operazioni saranno meno.
> 
> ## Periodo ed esame
> 2021-2024 (sviluppo); il 2025-2026 resta chiuso (`research/VAULT.md`). Esame di sempre (`asticella.esame`, ogni anno positivo, t da 3,
> Sharpe corretto da 0,80). Perché non sia la prova 32 con un altro nome, deve **anche** battere: per ogni operazione, 200 vendite a
> un'ora a caso della stessa moneta fra il 3° e il 31° giorno, stesse uscita e protezione (percentile almeno 95).
> 
> ## Cosa si consegna
> Operazioni, lordo e netto a operazione, per anno, vinte, protezioni scattate, peggiore operazione, senza le 10 migliori e le 10
> peggiori, confronto con le ore a caso, conto composto e discesa, correlazione settimanale con F5 e rendimento nelle settimane di rialzo
> delle monete piccole (atteso: **non** è una compagna per i rialzi), nozionale a 1.000 USDT.
> 
> ## Chiuso prima del calcolo (28 dicembre 2026; verifica in `verifica_trecentoottesima.md`, nessun rendimento guardato)
> Le quattordici scelte proposte dalla verifica sono accettate, con una precisazione al punto 3. Le principali:
> * **Cancello**: A almeno 200 operazioni e 15 per anno; B almeno 400 e 40 per anno; minuti presenti per almeno il 95% degli eseguiti. Altrimenti «inconcludente». Eseguiti contati: A 391 (113 / 28 / 103 / 147), B 1.057 (287 / 84 / 266 / 420), minuti al 100%.
> * **Ore a caso**: 200 estrazioni per operazione (seme 308, stessa moneta, giorno di vita dal 3° al 31°, ora 0-23), vendita all'apertura con la stessa spesa d'entrata (0,02%), stesse uscita, protezione e funding; la media vera deve stare sopra il 95° percentile delle 200 medie.
> * **Ordine** attivo dal minuto 00:01; se apre già sopra è eseguito al livello; massimo del minuto ≥ livello × 1,0002. **Protezione** se il prezzo tocca 1,30 volte la vendita, anche nel minuto dell'esecuzione. **Uscita** all'apertura del minuto d'esecuzione + 4.320.
> * **Funding che manca** (11 casi di A, 15 di B): si cerca su Binance fino al 2024; se non c'è vale zero, e **la variante deve reggere anche senza quei casi** (chi vende monete nuove spesso paga: lo zero sarebbe generoso).
> * Il filtro di prezzo storico di Binance non si può sapere: una vendita sopra il prezzo è accettata con le regole di oggi; se la prova passa si controlla sul demo.
> * Settimane dal 4 gennaio 2021 al 29 dicembre 2024, ordini fino al 26 dicembre 2024. F5 solo descrittivo.

## Implementazione
`research/programma7/trecentoottesima.py`, regole al commit d7e22aa. **Il codice non è ancora committato.** Riproduzione: `python3 -m research.programma7.trecentoottesima CARTELLA_FUORI_DAL_REPOSITORY` (seme 308, circa 9 minuti).
Dati: 8.139 file di minuti richiesti per 264 monete (dal 3° al 34° giorno), 8.136 arrivati, 437 MB; i 3 assenti sono DOTECOUSDT 20-22 febbraio 2021. Funding mancante in casa (ICPUSDT, vecchie parti di BNXUSDT e TLMUSDT) trovato tutto sull'interfaccia pubblica di Binance (102 regolamenti per ciascuna): **nessun caso resta mancante**, quindi il controllo «senza quei casi» coincide con il risultato pieno.
I risultati sono in `risultati_trecentoottesima/`. Dopo il calcolo ho solo rinominato l'elenco delle operazioni in `elenco_operazioni_*` (il nome di prima faceva fallire `tests/test_vault.py`, che ora passa, 4 su 4); i numeri non sono cambiati.

## Varianti provate
2 (FN-A, FN-B), nessun'altra. Registro `research/trials/trecentoottesima.csv`: 2 varianti e 4 righe descrittive.

## Risultati
| | FN-A (+25%) | FN-B (+15%) |
|---|---|---|
| Eseguiti / operazioni | 388 / 313 | 1.041 / 721 |
| Saltate a conto pieno | 0 | 5 |
| Operazioni 2021 / 22 / 23 / 24 | 94 / 21 / 79 / 119 | 190 / 58 / 195 / 278 |
| Lordo a operazione | +0,23% | -0,08% |
| Netto a operazione | +0,06% | -0,12% |
| Funding medio (dentro il netto) | -0,07% | +0,05% |
| Mediana | +5,37% | +4,31% |
| Vinte | 58,1% | 59,8% |
| Protezioni scattate | 77 (25%) | 148 (21%) |
| Netto medio delle protette / delle altre | -30,4% / +10,0% | -30,3% / +7,7% |
| Peggiore | -38,5% (RAREUSDT, 17 agosto 2024) | -39,1% (LOOMUSDT, 14 ottobre 2023) |
| Netto per anno 2021 | +1,65% | -0,40% |
| 2022 | +2,02% | +4,34% |
| 2023 | -0,88% | -1,14% |
| 2024 | -0,91% | -0,14% |
| Senza le 10 migliori | -1,14% | -0,77% |
| Senza le 10 peggiori | +1,16% | +0,35% |
| Senza i casi di funding rimasto mancante | identico (0 casi) | identico (0 casi) |
| Senza le operazioni di ICP e delle vecchie BNX e TLM (informativo) | 7 tolte, +0,02% | 12 tolte, -0,14% |
| Senza DODOX, LUNA2, RENDER (netto, composto) | -0,06%, -2,5% | -0,18%, -10,9% |

### Confronto con le ore a caso (200 medie per variante)
| | media vera | media a caso | 95° percentile a caso | percentile del vero | passa |
|---|---|---|---|---|---|
| FN-A | +0,06% | -1,79% | -0,36% | 97,5 | sì |
| FN-B | -0,12% | -1,08% | -0,21% | 95,5 | sì, di poco |

### Conto ed esame
| | FN-A | FN-B |
|---|---|---|
| Composto 2021-2024 | -0,64% | -8,95% |
| Discesa più grande (ora per ora / a settimana) | -18,8% / -17,4% | -33,9% / -32,4% |
| Composto per anno 2021 / 22 / 23 / 24 | +7,1 / +2,4 / -3,7 / -5,9% | -4,9 / +12,8 / -12,0 / -3,5% |
| Sharpe su 52 settimane | 0,02 | -0,08 |
| t robusto | 0,04 | -0,16 |
| Probabilità che non sia fortuna | 0,001 | 0,000 |
| Anni per l'esame (media settimanale per 52) | +7,6 / +2,5 / -3,4 / -5,6% | -3,7 / +12,5 / -11,9 / -1,9% |
| Esito | non promettente | non promettente |

Nozionale a 1.000 USDT: in media 52 (A) e 47 (B) USDT a operazione, massimo 59 e 58.

### F5 e rialzi delle monete piccole (descrittivo)
| | FN-A | FN-B |
|---|---|---|
| Correlazione settimanale con F5 | 0,23 | 0,18 |
| Correlazione con il rendimento delle monete piccole | -0,30 | -0,41 |
| 77 settimane di rialzo sopra +5%: media della variante (F5 +2,22%) | -0,34% | -0,84% |
| Altre settimane: media della variante | +0,21% | +0,45% |

Come atteso dalle regole, non è una compagna per i rialzi.

## Variante migliore e sensibilità
FN-A è la meno peggio. Le due soglie vicine dicono la stessa cosa: circa zero. FN-A è positiva solo grazie alle 10 operazioni migliori.

## Anomalie, possibili errori, e ciò che non torna
* Le due varianti battono le ore a caso ma il netto è circa zero: aspettare la fiammata è meglio che vendere in un momento qualunque, però vendere con protezione al +30% e uscita a 72 ore a un'ora qualunque perde da 1,1% a 1,8% a operazione.
* La prova 32 (monete nuove vendute, +4,29% a evento) non è confrontabile: lì si vende al 7° giorno contro Bitcoin, si tiene 30 giorni e la protezione è letta sulle ore.
* In casa mancano i file di funding dei primi mesi di ICPUSDT, BNXUSDT (vecchia) e TLMUSDT (vecchia), che Binance invece ha: **possibile buco del caricatore, da segnalare alla sessione principale**. Le prove passate con quelle monete in quei mesi usano il funding stimato.
* Le candele giornaliere hanno il buco noto dell'1-2 aprile 2022: nel controllo, una protezione di GMTUSDT si vede solo sui minuti.
* Controllo a parte su tutte le operazioni: livello = apertura × (1 + X) e massimo del giorno oltre il livello, nessun errore; protezioni coerenti con i massimi giornalieri (l'unica eccezione è il caso GMTUSDT sopra); uscite delle non protette dentro l'intervallo dell'ora nelle candele orarie di casa (197 e 467 verificabili).
* Il filtro storico di prezzo di Binance resta non verificabile (irrilevante: la prova non passa).

## Varianti non previste che proporrei
Nessuna.

## Domande aperte
1. Si colma in casa il funding dei primi mesi di ICPUSDT, BNXUSDT vecchia e TLMUSDT vecchia (tocca il caricatore, della sessione principale)?

## Letture delle regole che ho dovuto scegliere
Oltre alle quattordici della verifica (`verifica_trecentoottesima.md`), accettate prima del calcolo:
* Se all'apertura del minuto d'uscita a 72 ore il prezzo è già oltre la protezione, conta come protezione (scarto 0,04%).
* I minuti senza scambi si trattano come mancanti (uscita all'ultima chiusura con scambi).
* Nelle ore a caso, se il primo minuto dell'ora non ha scambi vale il primo minuto con scambi di quell'ora; le 200 estrazioni sono con reinserimento su (giorno, ora); seme 308 per ciascuna variante.
* «Senza DODOX, LUNA2, RENDER»: conto rifatto scegliendo di nuovo le operazioni. «Senza funding mancante»: stesse operazioni, tolti quei casi.
* Discesa più grande letta ora per ora; la settimanale è accanto.
