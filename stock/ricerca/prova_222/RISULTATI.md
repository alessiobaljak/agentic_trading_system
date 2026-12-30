# Prova 222: il balzo del terzo venerdì

## Riepilogo
**Prova ferma al controllo dei dati. Nessun rendimento calcolato, nessuna versione giudicata.** Non è una bocciatura e non è un «esame intero»: l'esame non è stato eseguito.

In Alpaca mancano tre dividendi di SPY, tutti in un terzo venerdì, cioè in un giorno dell'evento:

| Stacco | Dividendo (ricavato dalla serie Yahoo salvata) | In `corporate-actions` | Nelle barre corrette di Alpaca |
|---|---|---|---|
| 18 marzo 2016 | 1,050 $ | manca | manca |
| 15 giugno 2018 | 1,246 $ | manca | manca |
| 20 dicembre 2024 | 1,966 $ | manca | c'è |

Senza correzione, la notte comprata di quei giorni segnerebbe una perdita finta di circa mezzo punto sul lato SPY, contro un effetto cercato di circa 0,1 punti. Il confronto con lo SPY perderebbe gli stessi dividendi.

## La prova come è scritta
Regole in `REGOLE.md` (non toccate). «Dati: barre giornaliere (apertura e chiusura d'asta) e al minuto di Alpaca per SPY e QQQ dal 2016 [...], dividendi compresi». Scala: aste giornaliere e barra delle 09:31.

## Implementazione
`dati.py` (scarico e controlli, fino al 31/12/2024, dati in `stock/ricerca/dati/p222/`, meno di 1 MB). Il codice delle versioni (`prova.py`) non è stato scritto. Non salvato in git.

## Varianti provate
Nessuna calcolata. `varianti.csv` registra A, B e C come «non calcolata».

## Controlli dei dati
| Controllo | Esito |
|---|---|
| Sedute 2016-2024 | 2.264, dal 4/1/2016 al 31/12/2024 |
| Eventi | 108, di cui 2 di giovedì (18/4/2019 e 14/4/2022); il primo 15/1/2016 |
| Aste mancanti (SPY, QQQ) | 0 |
| Barre delle 09:31 nei 469 venerdì (tutti) e barre a volume zero | nessuna mancante, nessuna a volume zero |
| Chiusura d'asta contro chiusura Yahoo | SPY al massimo 11 punti base (11 giorni oltre 5); QQQ al massimo 3 |
| Chiusura della **barra** giornaliera Alpaca contro Yahoo | SPY fino a 287 punti base (81 giorni oltre 5); QQQ fino a 9 |
| Dividendi SPY | 33 in Alpaca contro 36 in Yahoo: **fallito** |
| Dividendi QQQ | 37 in Alpaca, 36 ricavati da Yahoo (in più il 21/9/2020, presente anche nelle barre corrette di Alpaca) |

Il primo giro del controllo segnalava anche «prezzi lontani»: viene dalla chiusura delle barre giornaliere, non dalle aste. Il 12 marzo 2020 l'asta e Yahoo danno 248,11, la barra 255,24. Le regole chiedono i prezzi d'asta, quindi questo non ferma la prova.

## Risultati, variante migliore, lettura
Non calcolati. I quattro punti della lettura non hanno un numero. «Esame intero»: non eseguito.

## Anomalie e possibili errori di dati
1. **Alto**: in Alpaca (sia `corporate-actions` sia barre `adjustment=all`) mancano gli stacchi di SPY del 18/3/2016 e del 15/6/2018; il 20/12/2024 manca solo in `corporate-actions`. Il buco riguarda chiunque usi il rendimento totale di SPY da Alpaca.
2. **Medio**: la chiusura delle barre giornaliere di Alpaca di SPY non è la chiusura d'asta (fino a 2,9 punti percentuali nel marzo 2020).
3. Un comando di scrittura è stato bloccato dal controllo delle aree perché il percorso di destinazione era in una variabile non risolta. Ripetuto con lo stesso strumento e il percorso per esteso, dentro la cartella autorizzata.

## Proposta per riprendere (non eseguita)
Aggiungere a mano in `dati.py` i tre dividendi mancanti (importi da confermare sul sito del gestore del fondo, oppure da Yahoo come sopra; fonte scritta nel codice), e rieseguire con le letture già fissate in `AMBIGUITA.md`. Le regole dicono «di Alpaca»: usare una seconda fonte è una scelta di chi ha scritto la prova.

## Domande aperte
1. «Si autorizza l'uso di una seconda fonte (Yahoo o il gestore del fondo) per i tre dividendi di SPY mancanti in Alpaca (18/3/2016, 15/6/2018, 20/12/2024)?»

## Letture delle regole
Tutte in `AMBIGUITA.md`, scritte prima di ogni rendimento. Non verificato: data e ora del salvataggio in git delle regole (storia di git esclusa dall'incarico; il file risulta salvato e non modificato).
