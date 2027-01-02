# Prova 366 — comprare il crollo della mattina in un'azione appena salita molto (regole scritte il 2 gennaio 2027, prima di ogni calcolo)

## Perché dovrebbe funzionare, e la fonte
* Un'azione piccola sale di almeno il 50% in cinque sedute: dentro ci sono molti piccoli compratori, spesso a debito, con la protezione appena sotto il prezzo. La mattina in cui gira, protezioni e vendite forzate del
  broker arrivano insieme e vendono a qualunque prezzo. Chi tiene un ordine d'acquisto molto più sotto fornisce contanti a chi è obbligato a vendere, e viene pagato dal rimbalzo. Lo paga chi è costretto a uscire.
* Fonte: Timothy Sykes, «morning panic pattern» (https://timothysykes.com/blog/morning-panic-pattern/ e https://timothysykes.com/blog/dip-buy-morning-panics/), insegnato in molti video (`FONTI.md`, righe 1-5):
  salita di almeno il 50%, calo in apertura di preferenza del 30-35% o più, si vende su un rimbalzo del 15-30%. Nessuno studio la misura: i guadagni dichiarati non contano.
* Di nostro, per renderla calcolabile: l'ordine a prezzo fisso al posto della lettura del libro degli ordini, la finestra 9:30-11:00, l'uscita in chiusura, l'universo. Sono scelte dichiarate, non prese dai dati.
* Parenti (solo nomi; domanda diversa): 151 (comprare all'apertura i crolli senza notizia, sopra lo SPY), 168 (ordini limite sotto il prezzo in asta d'apertura), 282 e 305 (ripresa dopo una pausa di borsa), 351 (ordine
  limite nella seduta serale). Qui: solo dopo una salita di almeno il 50%, ordine lontano del 30% durante la seduta, uscita in giornata.

## Dati e disponibilità
* Corse: `stock/ricerca/dati/barre_tutte.parquet` (gratuito, già in casa). Minuti e giornaliere corrette per i soli frazionamenti: Alpaca storico (`feed=sip`, `adjustment=split`), provate oggi per 2019, 2021 e 2022.
  Barre da 1 minuto dei soli casi: circa 300 giorni di borsa con casi in tutto il periodo, poche centinaia di richieste.
* Difetti da gestire: prezzi rettificati (`stock/ricerca/rettifiche.py`), barre a volume zero buttate, titoli di prova CBX, IGZ, ZBZX e IBO fino al 2018 tolti, fondi tolti col nome (comprese le scritte Bull, Bear,
  Daily, Ultra, 2X, 3X). `barre_tutte` non ha chi non ha mai avuto due mesi sopra 0,5 milioni di dollari al giorno: le fiammate di un giorno solo di titoli mai scambiati mancano. Si chiede ad Alpaca col simbolo di
  oggi senza `asof` e il caso si tiene solo se la salita torna anche lì (almeno 45%).

## Universo e segnale (noto alla chiusura di T-1)
* Chiusura di T-1 almeno 1,5 volte quella di cinque sedute prima (prezzi corretti); prezzo grezzo di T-1 almeno 2 $; mediana degli scambi delle ultime 5 sedute (T-1 compresa) almeno 5 milioni di dollari; società (no fondi).
* Prima delle 9:30 di T: per ogni candidato il prezzo limite L = 70% della chiusura di T-1 (corretta per un frazionamento che vale da T).

## Entrata, uscita, quote, spese
* **Entrata**: un programma guarda i prezzi di tutti i candidati fra le 9:30 e le 10:59 di New York. Nella prima barra da 1 minuto con minimo a L o sotto manda un ordine d'acquisto limite a L (valido fino alle 11:00).
  Nel calcolo si esegue solo se in una barra DOPO quella il minimo scende almeno 1 centesimo sotto L; prezzo: il più basso fra L e l'apertura di quella barra. Un titolo fermo per una pausa si esegue alla ripresa,
  alle stesse condizioni. Un solo acquisto per titolo e giorno; titoli presi in ordine di orario; a pari minuto prima quello con più scambi mediani.
* **Quote**: 25% del conto per titolo, al massimo 4 titoli al giorno (100% del conto, senza debito), quote intere. Contanti fermi al tasso dei buoni del Tesoro.
* **Uscita**: nessuno stop. Vedi le versioni; ciò che resta si vende all'asta di chiusura di T. Niente notte. Se il titolo è sospeso fino a sera, si vende al primo prezzo disponibile dopo; se non c'è prezzo, vale zero.
* **Spese**: commissioni 0; scarto e slittamento 0,05% in acquisto e 0,05% sulla vendita a obiettivo; all'asta 0 di scarto più 0,0043 $ per azione; tasse SEC e FINRA di `stock/README.md`. Accanto, solo come
  informazione: scarto 0,50% per lato; esecuzione solo se il prezzo passa L di almeno l'1%.

## Le versioni (tre; **A è la fissata**)
* **A**: calo del 30% (L = 70%); vendita limite al 15% sopra il prezzo pagato (controllata dalle barre dopo quella dell'acquisto), altrimenti in chiusura.
* **B**: come A senza obiettivo: sempre in chiusura.
* **C**: come A con L = 80% della chiusura di T-1 (più occasioni).

## Casi contati (2 gennaio 2027; solo salita e minimo, nessun rendimento) — `dati/p366/tmp/conta.py`
| Anno | Corse (titolo-giorno) | Minimo del giorno sotto il 70% | Di cui fra 9:30 e 11:00 | Entro 4-5 al giorno | Già sotto il limite in apertura |
|---|---|---|---|---|---|
| 2019 | 651 | 8 | 5 | 5 | 3 |
| 2021 | 2.400 | 95 | 51 | 47 (tetto 5; con 4 un po' meno) | 6 |
| 2022 | 1.371 | 54 | 27 | 27 | 10 |

* I conteggi «fra 9:30 e 11:00» usano barre da 30 minuti e sono un tetto: la regola dell'ordine mandato dopo il tocco ne eseguirà un po' meno.
* **Dieci casi letti a mano** (2021): AMC 28/1 (apre già sotto il limite), TOON 28/1, POLA 28/1, LGMK 12/2, ZKIN 23/2, NCTY 23/2, WKEY 25/3 (apre già sotto), MRIN 30/6, PHUN 26/10, PTPI 30/11. Tutte società piccole
  dopo una salita vera, prezzo grezzo da 2 a 82 $; i prezzi corretti alti vengono da raggruppamenti di azioni successivi e non toccano i rapporti.
* **Minimo di casi**: 150 esecuzioni della versione A nel 2016-2024 (circa 200 attese: è una stima, contati solo tre anni). Sotto 150 la prova non si giudica e vale come non passata.

## Il conto a mente
Anno medio circa 25-45 operazioni × 25% del conto = da 6 a 11 volte il conto. Con 2,5% netto medio a operazione: da 15% a 28%, contro circa il 14% l'anno dello SPY nel 2016-2024. Ci arriva **solo** se il
guadagno medio netto supera circa il 2%; lo studio che lo dica non c'è. Negli anni calmi (2019: 5 casi) resta quasi tutto in contanti. Rischio di una posizione: nessuno stop, un -40% in giornata costa il 10% del conto.

## Coerenza con l'esame
Niente borsa di notte e contanti quando non ci sono casi: in un anno di borsa che cade può chiudere in guadagno se i rimbalzi dopo le vendite forzate pagano più dei titoli che continuano a cadere (nel 2022 i casi ci
sono: 27). Con così poche operazioni un anno sfortunato è possibile.

## La lettura, scritta prima
1. **Criterio del proprietario** sulla versione A, 2016-2024: rende più dello SPY degli stessi giorni (rendimento totale) con una discesa peggiore non superiore.
2. **Le due probabilità di battere lo SPY, tutte e due almeno 0,80** (`stock/ricerca/prova_001/esame.py` con `contanti=`, `sharpe_versioni=`, `n_versioni=3`).
3. **Segnale rimescolato** (200 giri): stesso numero di operazioni al mese, comprate a mercato allo stesso minuto su un altro candidato dello stesso giorno (o, se non c'è, del mese) che non ha toccato L, con la stessa
   uscita: il criterio 1 passa al massimo 5 volte su 100.
4. **Esame intero** (`stock/ricerca/giudizio.py`): nessun anno del 2016-2024 in perdita (guadagno contato oltre gli interessi sui contanti), t robusto da 3, probabilità da 0,80.

## Per passare il 2025-2026 (una volta sola, stesso codice)
Più dello SPY degli stessi giorni con discesa non peggiore; nessun anno in perdita oltre gli interessi; Sharpe almeno la metà di quello del 2016-2024; almeno 30 esecuzioni.

## Cosa la fa fallire
Un anno in perdita; i titoli comprati che continuano a scendere fino a sera (offerte di azioni nuove, notizie di frode); il guadagno che sparisce chiedendo che il prezzo passi L dell'1% o con scarto 0,50%;
il risultato fatto da meno di 10 operazioni (si riporta il conto senza le 10 migliori).
