# Prova 153: i titoli di Stato di fine mese aggiunti sopra uno SPY sempre investito, regole scritte prima, 23 dicembre 2026

## Perché, e cosa è già stato visto
La 88 (IEF comprato alla chiusura di T−3 e venduto alla chiusura di T0, l'ultimo giorno di borsa del mese) è la promossa con le prove esterne più solide: studio indipendente (Hartley e Schwarz 2019, *Predictable
End-of-Month Treasury Returns*: rendimenti positivi solo negli ultimi giorni del mese, per gli acquisti obbligati dei fondi indicizzati), e la New York Fed (settembre 2026, «Treasury Trading at the Close»)
trova che gli scambi si concentrano sempre di più a fine mese, fino al 2025. Da noi: Sharpe 1,00, t 3,26, nessun anno negativo nel 2016-2024, 2002-2015 t 3,41, legame con lo SPY 0,02. Ma da sola rende 4,4% l'anno.
Provata finora solo da sola, a leva, o al posto di una parte dello SPY (80/20: rende meno). **Mai provata**: aggiunta sopra lo SPY intero, per pochi giorni al mese. Il segnale e il 2016-2024 sono **già visti**;
anche il 2025-2026 della 88 è già stato aperto. La domanda è se il costo del prestito o dei fondi a leva si mangia il guadagno. Per questo si guardano anche gli anni dal 2003, e la conferma vera sarà in avanti.

## Dati
Yahoo prezzi rettificati (SPY, IEF, TLT dal 2002; TYD dal 2009), controllo con Alpaca 2016-2024 (trappola 48: dividendi). Contanti `ricerca/contanti.py`; per il 2003-2015 il DTB3 di FRED.

## Regola
SPY sempre al 100% del conto. Alla chiusura di T−3 si aggiunge la parte in titoli di Stato, alla chiusura di T0 si toglie. Quote riportate ai pesi solo in quei due momenti.

## Varianti (6)
| V | Nella finestra di fine mese |
|---|---|
| V1 | più IEF 100% del conto, comprato a debito |
| V2 | più TLT 45% a debito (stessa sensibilità ai tassi circa) |
| V3 | niente debito: SPY scende al 67%, TYD (3 volte i titoli a 7-10 anni) 33% |
| V4 | più TYD 33% a debito |
| V5 | come V1 con finestra di 5 giorni (T−5) |
| V6 | controllo: come V1 con la finestra spostata di 10 giorni di borsa dopo |

Versione **fissata ora**: **V1**. Accanto, senza giudicare: 2003-2015 separato (V3 e V4 dal 2009); il tasso di prestito a cui V1 pareggia con lo SPY; quanto rende la sola parte aggiunta, per anno; giorni di calendario a
debito l'anno; discesa di marzo 2020 e del 2022; esecuzione alle 15:40 al posto della chiusura se ci sono i minuti già scaricati (il demo ordina a quell'ora).

## Costi
Debito 6,75% l'anno su 360 giorni, giorni di calendario veri (finesettimana e feste compresi); SPY 0,02% per lato, IEF e TLT 0,02%, TYD 0,05% e accanto 0,10%; tassa SEC. Leva di notte mai oltre 2.

## Periodo, esame, lettura, consegne
* Esame `ricerca/prova_001/esame.py` con `contanti=` sul 2016-2024; accanto il **criterio del proprietario** (rendimento sul conto sopra lo SPY E discesa non peggiore). Si sa già che l'esame quasi certamente non passa,
  perché lo SPY perde nel 2018 e nel 2022.
* **Lettura fissata ora**: interessante solo se V1 passa il criterio nel 2016-2024, la parte aggiunta è positiva al netto del debito anche nel 2003-2015, e V6 non guadagna. In quel caso la sessione la manda al revisore e poi nel paper a
  tavolino; per il demo decide il proprietario. Il 2025-2026 si riporta soltanto se la sessione principale lo apre.
* Consegne: `prova.py`, `varianti.csv`, `risultati/`, `RISULTATI.md`, `VERIFICA.md`, `AMBIGUITA.md` (chiuse prima del calcolo), `verifiche_prova153.py`. Nessuna serie dal 2025.
