# Prova 352: il socio se ne va

## Riepilogo
**Non giudicabile.** Nel 2016-2024 la lettura scritta nelle regole trova **57 casi**; il minimo è **60 casi eseguiti**. I casi eseguiti non possono essere più di 57. Nessun rendimento è stato calcolato, di nessuna versione e nemmeno dello SPY.
Esame intero: non eseguito (né «passa» né «no»: non ci sono anni da contare).

## La prova come è scritta
`REGOLE.md` (congelate) e `AMBIGUITA.md` (chiuse il 1 gennaio 2027 alle 20:01, ora universale).

## Implementazione
- `../dati/p352/tmp/cand.py`: candidati 2016-2024 con gli stessi passi del conteggio 2022, e scarico dei testi dalla SEC (una richiesta ogni 2 secondi).
- `../dati/p352/tmp/leggi.py`: lettura con le espressioni prese da `regola.py` e regola di una volta ogni 60 sedute. Uscite: `cand.csv`, `casi_tutti.csv`.
- Nessun commit fatto da me.

## Conteggi
Comunicati 8-K con la voce 1.02 e senza le voci escluse: 2.925. Dopo prezzo e scambi: 850.

| Anno | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | Totale |
|---|---|---|---|---|---|---|---|---|---|---|
| Dopo prezzo e scambi | 89 | 85 | 109 | 84 | 126 | 151 | 61 | 72 | 73 | 850 |
| Casi dopo la lettura | 3 | 5 | 5 | 3 | 9 | 9 | 11 | 7 | 5 | 57 |

- Controllo sul 2022: stessi 61 candidati e stessi 11 casi.
- La regola di una volta ogni 60 sedute non toglie nessun caso.
- I filtri di entrata (divieto dopo un calo, barra mancante, massimo 10 aperti) non sono stati applicati: possono solo togliere casi.

## Venti casi letti a mano (presi a caso fra i 57, seme 352)
**3 sbagliati su 20** (la chiusura non è voluta dall'altra parte):
- Kellogg, 2017: la società stessa chiude un programma di cessione dei crediti (è un finanziamento).
- Natera, 2020: chiude Natera per inadempienza di Qiagen.
- Pacira, 2020: è Pacira che avvisa DePuy della fine dell'accordo.

Gli altri 17 sono giusti (chiude il socio o il licenziatario). Non ho letto i casi scartati dalla lettura: quanti casi veri perde non è verificato.

## Versioni provate
Dichiarate 3 (A, B, C), eseguite 0. Registro: `varianti.csv`.

## La lettura scritta prima
| Condizione | Numero |
|---|---|
| Minimo di 60 casi eseguiti | **al massimo 57: mancato** |
| Più dello SPY con discesa non peggiore | non calcolato |
| Due probabilità di battere lo SPY da 0,80 | non calcolate |
| Segnale rimescolato | non eseguito |
| Nessun anno in perdita, t robusto da 3 | non calcolati |

## Risultati per versione e per anno; sensibilità
Non calcolati.

## Anomalie e possibili errori
- 902 società del legame su 7.636 non sono nel file dei depositi: i loro comunicati mancano. Mancano solo 3 casi al minimo, quindi questo buco potrebbe in teoria cambiare l'esito «non giudicabile».
- In 21 testi su 850 il file salvato non comincia con «Item 1.02» (comincia dall'inizio del documento, come nel conteggio 2022): lì la lettura guarda la copertina. Il controllo di questi 21 testi è stato fermato da un blocco e non l'ho rifatto.
- Gli anni diversi dal 2022 danno da 3 a 9 casi contro 11: la lettura è stata costruita sui testi del 2022 e può perdere casi altrove (non verificato).
- **Blocco 1** (`prove_indipendenti`): all'inizio ha fermato un comando che univa lettura delle regole, elenco di cartelle e conteggio righe, con percorsi corti. Ho poi letto il file delle regole della mia prova con lo strumento di lettura e il percorso intero (e la scheda del mercato). La sessione lo sappia.
- **Blocco 2** (stesso controllo): ha fermato l'ispezione dei 21 testi senza intestazione. Passo abbandonato.
- I testi scaricati da me sono file di passaggio e vengono cancellati; restano quelli del 2022 che c'erano già.

## Versioni non previste che proporrei (non eseguite)
Nessuna. Una lettura diversa o una fonte di depositi più completa sarebbe una prova nuova o una modifica delle regole, che decide la sessione.

## Domande aperte
Completare i depositi per le 902 società mancanti e rifare solo il conteggio (nessun prezzo successivo è stato visto), oppure chiudere la prova come non giudicabile? La mia proposta: chiuderla, perché con 3 casi sbagliati su 20 i casi veri fra i 57 sarebbero circa 48.

## Letture scelte
Vedi `AMBIGUITA.md`.

## Fatti per la scheda
- Nel 2016-2024 i comunicati 8-K con la voce 1.02 e senza le voci 1.01, 2.01, 2.03, 3.03 e 5.01 sono 2.925; di società con prezzo da 5 $ e scambi da 2 milioni al giorno sono 850.
- In 21 di questi 850 la scritta «Item 1.02» non si trova nel testo del primo documento ripulito dalle etichette: chi legge a partire da quella scritta li deve gestire a parte.
