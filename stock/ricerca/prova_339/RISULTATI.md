# Prova 339: risultati (1° gennaio 2027)

## Riepilogo
**Non misurabile.** Dopo le regole 1-7 restano **41 casi** nel 2016-2024; le regole ne chiedono almeno 150. Nessun rendimento della strategia è stato calcolato, nessuna versione è stata eseguita.
**Esame intero: no** (non calcolato; gli anni in perdita non sono noti). Lettura (più dello SPY, due probabilità, segnale rimescolato): non calcolata. Il 2025-2026 non si apre e non è stato letto.

## La prova come è scritta
`REGOLE.md`: comprare alla chiusura di d+1 chi ha ricevuto una proposta di acquisto non vincolante, con prezzo per azione fra 1,00 e 2,50 volte la chiusura di 6 sedute prima e un salto di almeno +5% oltre IWM.

## Implementazione (file; nessun salvataggio in git fatto)
`scarica.py` (SEC), `casi.py` (regole 1-7), `tavole.py` (prezzi), `limite.py` (controllo del conteggio), `conto.py` (il conto, **scritto e mai eseguito**), `AMBIGUITA.md`. Dati in `stock/ricerca/dati/p339/` (55 MB).
Dati prodotti qui: `casi.csv`, `imbuto.json`, `controllo_40.csv`.

## Versioni provate
Nessuna. Le tre dichiarate sono in `varianti.csv` come «non eseguita».

| Versione | Operazioni | L'anno | Discesa | Sharpe | Spese | SPY stessi giorni |
|---|---|---|---|---|---|---|
| V1, V2, V3 | non calcolate | - | - | - | - | non calcolato |

## L'imbuto
| Passo | Numero |
|---|---|
| Documenti trovati dalle tre frasi (8-K e 13D) | 1.437 (1.223 depositi) |
| Con un prezzo per azione vicino alla frase | 598 documenti (499 depositi) |
| Scartati: fuori calendario / senza serie di prezzi | 12 / 112 |
| Scartati: rapporto fuori 1-2,5 (conta i documenti) | 113 |
| Scartati: sotto 5 $ / scambi sotto 1 milione / salto sotto +5% | 101 / 38 / 56 |
| Depositi che passano le regole 2, 3, 5, 6 | 82 |
| Scartati: contratto già firmato | 28 |
| **Casi finali (una volta ogni 365 giorni)** | **41** |

Per anno: 2016 4, 2017 1, 2018 4, 2019 2, 2020 4, 2021 6, 2022 9, 2023 5, 2024 6. Da 13D: 15; da 8-K: 26.

## La conclusione non dipende dal modo di leggere i testi
`limite.py` toglie le regole sul testo (prezzo, rapporto, contratto firmato): tutti i depositi trovati, con universo e salto di +5%, uno ogni 365 giorni, fanno **130 casi**, ancora sotto 150 (senza nemmeno il salto: 264).
Il limite conta solo le società legate a una serie di prezzi. I 112 depositi con prezzo senza serie non colmano la distanza: con la stessa quota di passaggio degli altri aggiungerebbero circa 25 depositi (stima).

## Controllo dei 40 casi (`controllo_40.csv`)
**37 su 40** sono proposte di acquisto della società intera (minimo 32): passa. Il controllo l'ho fatto leggendo il passo del testo intorno alla frase (e il documento per i dubbi). I tre sbagliati:
* VRTU 10/9/2020: l'accordo con Baring è firmato e annunciato quel giorno, dopo le 15:30, quindi la regola 4 non lo vede;
* RILY 10/5/2023: il testo è l'accordo firmato di Franchise Group, il bersaglio assegnato (B. Riley) è sbagliato;
* CVI 11/11/2024: offerta parziale (al massimo 15 milioni di azioni).

## Sensibilità alle versioni vicine
Non calcolata.

## Anomalie e possibili errori
* Diversi depositi ripetono una proposta vecchia (MOMO 2016 cita la proposta del giugno 2015; TH 2024 la cita nei conti trimestrali): il salto di +5% può venire da altro.
* La regola 4, letta alla lettera, lascia passare l'accordo firmato e annunciato nella seduta d dopo le 15:30 o il giorno dopo (VRTU).
* Un solo caso è quotato come azione di deposito estero (MOMO).
* La SEC ha risposto più volte con errore 500 e una volta con 429 (troppe richieste, forse per gli altri agenti): ritentato dopo l'attesa, nessun documento mancante.
* La macchina si è riavviata durante lo scarico: ripreso dal punto in cui era.
* I moduli «SCHEDULE 13D» dal 18/12/2024 non sono fra quelli scritti nelle regole.

## Versioni non previste che proporrei (non eseguite)
Nessuna. Allargare frasi o moduli per arrivare a 150 casi sarebbe una prova nuova, con regole nuove scritte prima.

## Domande aperte
Nessuna.

## Non verificato
Nessun rendimento, esame o segnale rimescolato; `conto.py` mai eseguito; i 557 depositi senza prezzo riconosciuto non sono stati letti a mano (il limite di 130 li comprende); il prezzo preso dal testo non è stato ricontrollato caso per caso.

## Letture delle regole scelte
Sono in `AMBIGUITA.md`, punti 1-17, scritte prima di ogni rendimento.
