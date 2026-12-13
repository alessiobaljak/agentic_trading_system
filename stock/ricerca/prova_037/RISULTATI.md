# Prova 37: la skill da trader così com'è, 4 varianti (rapporto)

Dati e codice: `stock/ricerca/prova_037/`. Regole: `REGOLE.md` (commit 762ceb3), letture scelte: `VERIFICA.md`. Non giudico la credibilità: la valuta il revisore; la promozione la decide il proprietario.

## Riepilogo
* Varianti calcolate **4** su 4 (fallite: 0); registro `varianti.csv`. Giorni di borsa nella serie: 2245 (dal 2016-02-01 al 31/12/2024), titoli: i 100 più scambiati del mese prima.
* **Esito secondo l'esame scritto prima** (esame di `prova_001/esame.py` con confronto SPY a 0,80 **e** probabilità con sconto N = 4 almeno 0,80): 1 di serie: **non promettente**; 2 con volume: **non promettente**; 3 obiettivo 1R: **non promettente**; 4 macchina del tempo: **non promettente**.
* Sharpe netto: 1 di serie -0.34; 2 con volume -0.96; 3 obiettivo 1R -0.99; 4 macchina del tempo -1.25. Sharpe dello SPY sugli stessi giorni: 0.89.
* Rendimento medio annuo (somma dei guadagni netti dei giorni diviso 5.000 $, senza composizione): 1 di serie -4.8%; 2 con volume -14.8%; 3 obiettivo 1R -11.0%; 4 macchina del tempo -17.9%.

## La prova come è scritta (citata) e scala di tempo
«Si rifà sul passato **la catena delle skill installate** (`trader-entry`, `trader-exit`, `trader-budget`, `trader-risk`, `trader-timemachine`) con i loro **valori di serie**, senza ritocchi, e la si giudica con il metodo di sempre. Il «trader che decide a mano» si simula come la skill gli dice di decidere: prende il trade solo se la «macchina del tempo» dà un verdetto a favore.» Catena: intervallo d'apertura dei primi 15 minuti, entrata alla prima chiusura di una barra da 5 minuti sopra il massimo (09:45-15:30), prezzo = apertura del minuto dopo; stop = metà intervallo, obiettivo = entrata + 2 × rischio, uscita alle 15:55; conto 5.000 $, rischio 50 $ a operazione, ordine massimo 4.000 $, posizione massima 75%, riserva 10%, azioni intere; al massimo 3 operazioni al giorno, perdita massima del giorno 150 $, guadagno/rischio almeno 1; scarto 0,02% per lato, tasse SEC e FINRA sulle vendite. Scala di tempo: **minuti** (barre da 5 minuti per il segnale, barre al minuto per entrata e uscita), tutto dentro la seduta, nessuna posizione la notte.

## Implementazione (file, commit)
`scarica.py` (scarico a gruppi dei minuti e delle barre da 5 minuti, un file per giorno in `stock/ricerca/dati/p37_*`, ignorato da git; riusa i minuti della prova 19), `motore.py` (segnale, piano, misura, storia della macchina del tempo, operazione, costi), `prova.py` (esegue le 4 varianti, registra, esame, sconto), `scrivi.py` (questo file), `test_prova037_motore.py` (10 controlli: piano, misura, segnale e storia confrontati con le funzioni delle skill importate come libreria su migliaia di casi inventati; operazione, costi, aggregazione, contanti). Commit di base al lancio: a395a69 (il codice della prova è committato dalla sessione principale dopo il rapporto).

## Varianti provate
Totale **4** (nessun'altra): 1 di serie; 2 con volume; 3 obiettivo 1R; 4 macchina del tempo. Registro: `stock/ricerca/prova_037/varianti.csv` (una riga per variante, in sola aggiunta). Serie giornaliere nette: `risultati/serie_nette.csv.gz`; ogni operazione: `risultati/operazioni.csv.gz`; tutti i numeri: `risultati/risultati.json`.

1. skill di serie (obiettivo 2R); 2. in più volume della barra d'entrata ≥ 1,5 × la media delle barre dell'intervallo; 3. obiettivo 1R; 4. come la 1 ma solo se la storia a 60 giorni dello stesso titolo dà «obiettivo prima» in almeno il 38,3% delle sedute che toccano un lato.

## Risultati
| variante | operazioni | rend. annuo (somma) | rend. annuo (composto) | discesa max | discesa max $ | Sharpe | t robusto | p vs SPY | p sconto N=4 | p sconto N=52 | anni non positivi | passa esame e confronto | promettente |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 di serie | 6677 | -4.8% | -5.6% | -52.4% | -3374 | -0.34 | -1.11 | 0.00 | 0.01 | 0.00 | 2016,2018,2019,2022 | no | no |
| 2 con volume | 6272 | -14.8% | -14.8% | -78.1% | -7141 | -0.96 | -2.98 | 0.00 | 0.00 | 0.00 | 2016,2018,2019,2020,2021,2022,2023,2024 | no | no |
| 3 obiettivo 1R | 6717 | -11.0% | -10.9% | -66.5% | -5239 | -0.99 | -3.23 | 0.00 | 0.00 | 0.00 | 2016,2017,2018,2019,2021,2022,2023 | no | no |
| 4 macchina del tempo | 6321 | -17.9% | -17.3% | -83.0% | -8423 | -1.25 | -4.63 | 0.00 | 0.00 | 0.00 | 2016,2017,2018,2019,2020,2021,2022,2023,2024 | no | no |

Sharpe su 252 giorni di borsa. Il t robusto usa i giorni efficaci (ritardi 20); con 65 ritardi: 1 di serie -1.08; 2 con volume -2.99; 3 obiettivo 1R -2.91; 4 macchina del tempo -5.16. «p vs SPY» = probabilità di battere lo SPY (senza sconto). Motivi per cui l'esame non è passato: 1 di serie: netto non positivo; anni non positivi 2016,2018,2019,2022; t robusto -1.11 sotto 3; probabilita' 0.14 sotto 0,80 | 2 con volume: netto non positivo; anni non positivi 2016,2018,2019,2020,2021,2022,2023,2024; t robusto -2.98 sotto 3; probabilita' 0.00 sotto 0,80 | 3 obiettivo 1R: netto non positivo; anni non positivi 2016,2017,2018,2019,2021,2022,2023; t robusto -3.23 sotto 3; probabilita' 0.00 sotto 0,80 | 4 macchina del tempo: netto non positivo; anni non positivi 2016,2017,2018,2019,2020,2021,2022,2023,2024; t robusto -4.63 sotto 3; probabilita' 0.00 sotto 0,80.

### Com'è fatta l'operazione media
| variante | operazioni | quota vinti (netto) | quota vinti (lordo) | R medio lordo | R medio netto | tocca l'obiettivo | tocca lo stop | nessuno dei due | guadagno medio $ (lordo) | netto medio $ | costo medio $ | costo medio (punti base) | valore medio $ | peggiore $ |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 di serie | 6677 | 39.7% | 40.2% | 0.026 | -0.046 | 21.8% | 52.4% | 25.8% | 0.41 | -0.32 | 0.73 | 4.2 | 1721 | -56 |
| 2 con volume | 6272 | 40.9% | 42.1% | -0.003 | -0.061 | 14.5% | 40.5% | 45.0% | -0.22 | -1.05 | 0.83 | 4.2 | 1965 | -59 |
| 3 obiettivo 1R | 6717 | 50.3% | 50.6% | 0.012 | -0.060 | 45.6% | 44.7% | 9.8% | 0.02 | -0.73 | 0.74 | 4.2 | 1756 | -56 |
| 4 macchina del tempo | 6321 | 39.1% | 39.6% | 0.002 | -0.071 | 20.3% | 51.5% | 28.2% | -0.44 | -1.26 | 0.83 | 4.2 | 1949 | -58 |

### Giorni in guadagno
| variante | giorni della serie | giorni con operazioni | giorni in guadagno (su tutti i giorni) | giorni in guadagno (fra quelli con operazioni) | volatilità annua |
|---|---|---|---|---|---|
| 1 di serie | 2245 | 2245 | 42.4% | 42.4% | 14.1% |
| 2 con volume | 2245 | 2217 | 43.3% | 43.9% | 15.4% |
| 3 obiettivo 1R | 2245 | 2245 | 49.1% | 49.1% | 11.0% |
| 4 macchina del tempo | 2245 | 2226 | 41.4% | 41.8% | 14.4% |

### Rendimento medio annuo per anno (somma, senza composizione)
| variante | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|
| 1 di serie | -19.5% | 0.3% | -17.2% | -19.0% | 3.6% | 9.7% | -24.5% | 6.6% | 15.8% |
| 2 con volume | -10.9% | 16.6% | -18.5% | -11.9% | -4.8% | -42.5% | -22.9% | -17.9% | -20.2% |
| 3 obiettivo 1R | -15.8% | -5.9% | -22.4% | -24.5% | 5.1% | -2.2% | -24.5% | -10.2% | 1.2% |
| 4 macchina del tempo | -15.0% | -13.2% | -26.9% | -19.1% | -17.5% | -0.8% | -21.1% | -32.7% | -15.0% |

### Dall'idea all'ordine (conti delle varianti, somma su tutti i giorni)
«segnali» = titoli con un segnale in giornata; i rifiuti sono prima dell'ordine (non contano fra le 3 operazioni del giorno).

| variante | segnali | piano rifiutato (stop troppo stretto) | rifiutata dalla misura | blocco del rischio | senza minuto d'entrata | macchina: meno di 20 sedute o nessuna tocca un lato | macchina: verdetto contrario | giorni-entrata con perdita già realizzata ≥ 150 $ |
|---|---|---|---|---|---|---|---|---|
| 1 di serie | 129820 | 4 | 24725 | 2 | 0 | 0 | 0 | 0 |
| 2 con volume | 26928 | 2 | 5054 | 6 | 0 | 0 | 0 | 0 |
| 3 obiettivo 1R | 129820 | 4 | 20160 | 6 | 0 | 0 | 0 | 0 |
| 4 macchina del tempo | 129820 | 4 | 5865 | 9 | 0 | 696 | 56825 | 0 |

Motivi del rifiuto della misura: 1 di serie: rifiutato: contanti 24589, rifiutato: rischio 131, rifiutato: posizione 5 | 2 con volume: rifiutato: contanti 4981, rifiutato: rischio 68, rifiutato: posizione 5 | 3 obiettivo 1R: rifiutato: contanti 20043, rifiutato: rischio 112, rifiutato: posizione 5 | 4 macchina del tempo: rifiutato: contanti 5818, rifiutato: rischio 46, rifiutato: posizione 1.

## Variante migliore e sua sensibilità alle varianti vicine
Migliore per Sharpe netto: **1 di serie**, Sharpe -0.34, 6677 operazioni, probabilità con sconto N = 4: 0.01, N = 52: 0.00. Le altre tre differiscono dalla variante 1 per una sola cosa (volume, obiettivo, macchina del tempo): Sharpe rispetto alla variante 1 → 2 con volume -0.96 (-0.62); 3 obiettivo 1R -0.99 (-0.66); 4 macchina del tempo -1.25 (-0.91).

## Anomalie e possibili errori di motore o dati
* **Nessun errore trovato** nel motore, nei dati o nei caricatori. Controlli fatti: 10 test (`test_prova037_motore.py`) che confrontano piano, misura, segnale e storia della macchina del tempo con le funzioni delle skill importate come libreria (migliaia di casi inventati, tutti uguali); controllo indipendente (`controllo_indipendente.py`, rifatto a mano con pandas e cicli semplici): **400 operazioni a caso su 400 identiche** (prezzo pagato, minuto e prezzo d'uscita, esito; `risultati/controllo_indipendente.txt`); le 18 mezze giornate del 2016-2024 riconosciute dai dati (18 su 18, nessun falso); titoli senza dati nei file: 0.
* **Quasi tutte le operazioni si aprono nei primi minuti**: nella variante 1, 6.083 operazioni su 6.677 hanno la barra del segnale iniziata prima delle 10:00 (entrata fra le 09:50 e le 10:00); con la barra iniziata dopo le 13:00 sono solo 34. È la regola (primo segnale della giornata dopo le 09:45), non un errore. Il R lordo medio per ora d'entrata scende sotto zero dopo mezzogiorno (poche operazioni).
* **Tre operazioni al giorno quasi sempre**: nella variante 1, 2.187 giorni su 2.245 hanno 3 operazioni, 58 ne hanno 2. Il tetto di 3 è sempre il limite che scatta, non la mancanza di segnali (circa 58 titoli al giorno su 100 danno un segnale).
* **Rifiuti prima dell'ordine**: in variante 1 la misura rifiuta 24.725 segnali, quasi tutti («contanti» 24.589) perché con un conto di soli contanti le posizioni ancora aperte lasciano poco per la seconda e la terza (lettura 9 di `VERIFICA.md`); 131 per il rischio (un'azione costa più di 50 $ di rischio), 5 per la posizione. Il piano rifiutato per stop troppo stretto: 4. Blocchi del controllo del rischio: 2. Il valore medio di un'operazione è circa 1.700-1.950 $ su 5.000 $.
* **Perdita già realizzata di 150 $ prima di un'entrata: 0 volte** in tutte le varianti: la differenza fra la lettura delle regole e quella del codice (`VERIFICA.md` riga 8) non cambia nulla.
* **Prezzo pagato contro prezzo del piano**: la differenza media fra l'apertura del minuto dopo e la chiusura della barra del segnale è −0,16 punti base (mediana 0): piccola; uscite nello stesso minuto dell'entrata: 0,2% (una fra mille). La lettura 1 di `VERIFICA.md` sposta quindi poco.
* **La macchina del tempo** (variante 4) usa in media 41 sedute complete (60 giorni di calendario), di cui in media 14 toccano un lato; la quota «obiettivo prima» media dei trade presi è 45%; la macchina scarta il 44% dei segnali valutati (56.825) e rifiuta di giudicare 696 (meno di 20 sedute o nessuna seduta tocca un lato). Con 14 sedute utili il verdetto è molto rumoroso: la variante filtrata non è migliore della non filtrata.
* Limiti dichiarati: i 100 titoli più scambiati e non i circa 6.000 della skill; parte a 10.000 percorsi non rifatta; seconda lettura con i costi della prova 30 non fatta (nessun risultato di quella prova); prezzi aggiustati per frazionamenti e dividendi.

## Varianti non previste che proporrei (non eseguite)
1. **Piano sul prezzo pagato** (stop, obiettivo e azioni sull'apertura del minuto dopo e non sulla chiusura della barra): è la lettura letterale delle regole, differisce di −0,16 punti base in media.
2. **Storia a 60 sedute** invece di 60 giorni di calendario (la lettura letterale delle regole; circa 41 sedute nel codice): cambierebbe il numero di sedute che toccano un lato.
3. **Senza il limite dei contanti** (ogni operazione dimensionata sui 5.000 $ interi): isola quanto pesa la lettura 9.
4. **Obiettivo che vale solo se superato di un centesimo** (come la prova 19) e **costi doppi**, per vedere quanto regge il guadagno lordo (R lordo medio +0,026 nella variante 1, costo medio 0,07 R).
5. **Più titoli** (i 500 dell'universo, o i circa 6.000 dello scanner): richiede un nuovo scarico (circa 5 volte quello fatto qui).

## Domande aperte
1. La storia della macchina del tempo deve contare 60 giorni di calendario (come il codice, scelto) o 60 sedute (lettura letterale delle regole)? Cambia solo la variante 4.
2. Il piano (stop, obiettivo, azioni) va fatto sul prezzo del segnale (come la skill, scelto) o sul prezzo pagato (lettura letterale delle regole)? Differenza media −0,16 punti base.
3. Il conto è di soli contanti, quindi le operazioni aperte insieme sono limitate dai contanti rimasti (scelto, come `trader-risk`): va bene o le tre operazioni si dimensionano ognuna sui 5.000 $?
4. Si vuole una seconda lettura con i costi misurati della prova 30 (quando ci sarà un rapporto) e una con più di 100 titoli?

## Letture delle regole che ho dovuto scegliere (elenco completo in `VERIFICA.md`)
Prezzo del piano = chiusura della barra del segnale, prezzo pagato = apertura del minuto dopo (1); minuto senza scambi → primo minuto con scambi (2); intervallo d'apertura con le barre presenti (3);
60 giorni di calendario e almeno 20 sedute complete per la macchina del tempo (4); storia fino al 15:55 senza limite delle 15:30 (5); soglia 38,33% senza minimo di sedute (6); parte a 10.000 percorsi non rifatta (7);
perdita del giorno = rischio impegnato agli stop, come il codice (8); conto di soli contanti (9); tre operazioni = le prime tre ordinate, a pari barra per rango di scambi (10); mezze giornate riconosciute dai dati (11);
uscita alle 15:55 all'apertura del minuto (12); stop con salto all'apertura, obiettivo al tocco (13); 0,02% per lato anche allo stop, tasse come la prova 19 (14); serie dal 1° febbraio 2016 (15); prezzi aggiustati (16);
sconto N = 4 con V dei 4 Sharpe, N = 52 con i 48 Sharpe della famiglia della prova 19 (17); «promettente» = esame e confronto passati e probabilità N = 4 almeno 0,80 (18); quota vinti sul netto, R sul rischio del piano (19).

