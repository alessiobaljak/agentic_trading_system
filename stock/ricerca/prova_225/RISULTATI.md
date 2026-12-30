# Prova 225: la salita prima della data di decisione sui farmaci

### Riepilogo
Non promettente. La versione fissata perde (10.000 $ diventano 9.357 $ contro 33.525 $ dello SPY, 2016-2024). Esame intero: no. Il 2025-2026 non si apre. La credibilità la valuta il revisore.

### La prova come è scritta e scala di tempo
Regole: `REGOLE.md` (V1: «30 sedute, coperta con XBI»; V2: «10 sedute prima»; V3: «prende il posto di SPY»). Scala giornaliera. Letture scelte: `AMBIGUITA.md`.

### Implementazione
`scarica.py`, `leggi.py`, `eventi.py`, `decisioni.py`, `controlli.py`, `prova.py` (nessun salvataggio in git; l'impronta del codice è in `varianti.csv`). Seme 225. Riproduzione: `python3 -m stock.ricerca.prova_225.prova`.

Dati: 2.360 documenti SEC; 717 eventi di 269 società; 687 con prezzi; 482 buoni (soglia 150); controllo a mano 38 date giuste su 40 (soglia 36); 92 eventi con decisione uscita prima.

### Versioni provate
Tre, tutte in `varianti.csv` (più una riga per una corsa interrotta senza risultati).

### Risultati (2016-2024, al netto di tutti i costi)
| Versione | Operazioni | Annuo | SPY | Discesa | Discesa SPY | Sharpe oltre interessi | Sharpe SPY | Prob. Sharpe sopra SPY | Prob. differenza | t | Anni in perdita |
|---|---|---|---|---|---|---|---|---|---|---|---|
| V1 | 436 | -0,74% | 14,41% | -40,8% | -33,7% | -0,06 | 0,73 | 0,009 | 0,008 | -0,19 | 2016, 2017, 2018, 2020, 2021, 2023 |
| V2 | 472 | -0,04% | 14,41% | -27,9% | -33,7% | -0,13 | 0,73 | 0,006 | 0,002 | -0,39 | 2016, 2017, 2018, 2020, 2021, 2023 |
| V3 | 436 | 10,31% | 14,41% | -51,3% | -33,7% | 0,43 | 0,73 | 0,172 | 0,159 | 1,31 | 2018, 2021 |

Contando gli anni col guadagno composto oltre gli interessi, gli anni in perdita sono gli stessi.

Lettura sulla V1:
1. Criterio del proprietario: no (-0,74% contro 14,41%; discesa -40,8% contro -33,7%).
2. Probabilità di battere lo SPY: no (0,009 e 0,008; soglia 0,80).
3. Segnale rimescolato: rispettata (il criterio passa 0 volte su 100), ma non dice niente: nessuna data, vera o finta, batte lo SPY. In 40 giri su 100 la data finta ha uno Sharpe almeno pari a quella vera (43 su 100 per il rendimento annuo; media finta -1,06% l'anno).
4. Esame intero: no (netto non positivo, t -0,19, probabilità 0,17, 6 anni in perdita).

Spese e uso del conto (V1): in media 5,7 posizioni, 57% del conto nei titoli, 47 eventi saltati per le 10 posizioni piene, 96 giorni con un piccolo debito, nessuna violazione del margine, tutte le coperture apribili con 10.000 $. Col debito compensato dallo scoperto (solo informazione): -0,66% l'anno, finale 9.422 $. Sulle 432 operazioni chiuse: titolo +2,12% medio (mediana +0,45%), XBI negli stessi giorni +1,48%; differenza media +0,64%, mediana -0,46%, prima di spese e prestito.

### Variante migliore e sensibilità
V3 rende di più perché tiene il resto in SPY, ma resta sotto lo SPY con discesa molto peggiore. V1 e V2 sono entrambe circa a zero: cambiare l'anticipo non cambia l'esito.

### Anomalie e possibili errori
* Due date lette male nel campione (una scadenza di debito, una riunione degli esperti); altri casi visti leggendo le decisioni (un giorno di lancio, una scadenza di debito). Non corrette.
* APRI, RDUS, DCTH: sotto lo stesso simbolo c'è un'altra storia in altri anni (tagliate, AMBIGUITA 19). Le altre prove che usano questi simboli dovrebbero saperlo.
* Operazione più grande: AMLX 2022, +246% (tenuta attraverso un rinvio); ITCI 2019, +179% (decisione uscita prima).
* Non verificati: decisioni nominate lontano dall'inizio del documento (visto un caso, Jazz 2020); date annunciate solo fuori dagli 8-K o con altre parole; prezzi d'asta; prestabilità di XBI.
* 30 eventi senza prezzi o senza società nel legame: possibile distorzione non misurata.

### Varianti non previste che proporrei (non eseguite)
Nessuna.

### Domande aperte
Nessuna domanda che blocchi.
