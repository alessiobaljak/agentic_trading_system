# Prova 002: risultati (2016-2024)

## Riepilogo
**esame intero: no (anni in perdita 2016, 2018, 2022; t robusto 0.54 sotto 3; probabilità 0.52 sotto 0,80)**. Si giudica la versione A. Il 2025-2026 non è stato letto.

| Condizione | Numero (A) | Esito |
|---|---|---|
| Guadagno netto positivo dopo tutte le spese | +1.47% l'anno (10.000 $ -> 11,402 $) | sì |
| Nessun anno in perdita | in perdita 2016, 2018, 2022 | no |
| t robusto almeno 3 | 0.54 | no |
| Probabilità che non sia fortuna almeno 0,80 | 0.52 (tre versioni) | no |

## La prova come è scritta
`REGOLE.md` (non toccata). Letture e posto di ogni spesa: `AMBIGUITA.md`, scritte prima di ogni rendimento.

## Implementazione
`prova.py` (segnali e conto), `calcola.py` (tre versioni, registro, serie), `controllo_mano.py`, `rapporto.py`; strumenti comuni `dati.py`, `spese.py`, `esame.py` non modificati. Commit di partenza: 5394f16a (il codice della prova non è ancora salvato in git). Nessun numero casuale nel calcolo; il seme 2 sceglie solo le tre operazioni del controllo.

## Controllo a mano (fatto prima del calcolo intero)
Tre operazioni di A scelte a caso, rifatte leggendo direttamente prezzi, tabella delle differenze e tassi. Ore di New York. I prezzi e il dettaglio notte per notte sono in `forex/ricerca/dati/p002/controllo_a_mano.txt` (fuori dal repository).

| Coppia | Lato | Entrata | Uscita | z | Movimento del prezzo | Lordo in dollari | Differenza entrata + uscita (intere, se ne paga metà) | Scarto | Notti / interessi | Netto a mano | Netto del programma |
|---|---|---|---|---|---|---|---|---|---|---|---|
| EURCHF | comprata | 2022-07-26 11:01 | 2022-08-23 11:01 (durata) | -2.54 | -1.4499% | -1.4481% | 0.0256% + 0.0256% | 0.002% x 2 | 20 / -0.0447% | -1.5222% | -1.5222% |
| EURCHF | comprata | 2021-10-01 11:01 | 2021-10-29 11:01 (durata) | -2.60 | -1.9440% | -1.9765% | 0.0184% + 0.0184% | 0.002% x 2 | 20 / -0.0389% | -2.0378% | -2.0378% |
| AUDNZD | comprata | 2018-06-14 11:01 | 2018-06-27 11:01 (ritorno) | -2.45 | +0.9598% | +0.9335% | 0.0255% + 0.0256% | 0.002% x 2 | 9 / -0.0302% | +0.8740% | +0.8740% |

Coincidono tutte e tre.

## Versioni provate
Tre (registro `varianti.csv`): A = 20 giorni, soglia 2, durata 20 (fissata); B = 60, 2, 40; C = 20, 1,5, 20.

## Risultati per versione
| | A | B | C |
|---|---|---|---|
| Operazioni (l'anno) | 465 (52) | 201 (22) | 616 (68) |
| Rendimento l'anno | +1.47% | +5.07% | +0.71% |
| Discesa più grande | -25.08% | -20.11% | -22.52% |
| Sharpe (260 giorni) | 0.18 | 0.47 | 0.12 |
| t robusto | 0.54 | 1.42 | 0.36 |
| Probabilità che non sia fortuna | 0.52 | 0.83 | 0.45 |
| Anni in perdita | 2016, 2018, 2022 | 2018, 2019, 2022, 2023 | 2016, 2018, 2022 |
| Operazioni in guadagno | 64% | 68% | 67% |
| Lordo medio / netto medio per operazione (punti base) | 10.2 / 3.7 | 34.9 / 24.7 | 8.3 / 1.9 |
| Giorni di scambio tenuti in media | 11.9 | 25.7 | 11.1 |
| Uscite per ritorno / durata / fine periodo | 360 / 102 / 3 | 134 / 64 / 3 | 487 / 126 / 3 |
| Movimento lordo (somma, % del conto) | +47.38% | +70.21% | +51.00% |
| Differenza fra i prezzi pagata | -12.90% | -5.53% | -17.05% |
| Scarto degli ordini pagato | -1.86% | -0.80% | -2.46% |
| Interessi della notte pagati | -17.44% | -16.45% | -22.30% |
| Interessi della notte incassati | +2.04% | +2.25% | +2.51% |
| Netto, somma dei giorni | +19.78% | +50.75% | +14.60% |
| Leva più alta raggiunta | 5.37 | 5.43 | 5.46 |
| Operazione peggiore | -6.63% (EURGBP, 2020-02-27) | -5.92% (EURGBP, 2016-06-24) | -6.63% (EURGBP, 2020-02-27) |
| Giorno peggiore del conto | -4.66% (2020-03-18) | -4.65% (2020-03-18) | -4.66% (2020-03-18) |

Le voci delle spese sono in percentuale del conto di ciascun momento, sommate operazione per operazione.

## Per anno
| Anno | A | B | C | Operazioni entrate A / B / C |
|---|---|---|---|---|
| 2016 | -8.30% | +7.46% | -4.72% | 48 / 19 / 67 |
| 2017 | +0.26% | +10.46% | +8.17% | 51 / 20 / 72 |
| 2018 | -11.82% | -6.82% | -10.23% | 52 / 25 / 65 |
| 2019 | +9.90% | -4.58% | +5.51% | 60 / 24 / 81 |
| 2020 | +10.43% | +20.11% | +3.23% | 60 / 24 / 75 |
| 2021 | +4.65% | +7.20% | +5.83% | 52 / 24 / 71 |
| 2022 | -13.08% | -1.96% | -15.63% | 53 / 26 / 65 |
| 2023 | +13.92% | -2.55% | +9.25% | 31 / 12 / 45 |
| 2024 | +11.83% | +20.06% | +8.45% | 58 / 27 / 75 |

## Per coppia (contributo al conto, somma; operazioni; peggiore)
| Coppia | A | B | C |
|---|---|---|---|
| AUDNZD | -11.75%; 96; -3.57% | +1.46%; 35; -3.62% | -7.16%; 126; -3.57% |
| AUDCAD | +12.80%; 103; -4.40% | +19.71%; 45; -4.88% | -0.17%; 128; -4.40% |
| NZDCAD | -6.31%; 82; -5.72% | -4.18%; 34; -4.45% | -5.62%; 117; -5.72% |
| EURGBP | +25.17%; 97; -6.63% | +26.14%; 46; -5.92% | +24.70%; 129; -6.63% |
| EURCHF | -0.14%; 87; -3.24% | +7.62%; 41; -4.50% | +2.86%; 116; -3.26% |

Versione A per anno di uscita e coppia (somma dei contributi delle operazioni chiuse in quell'anno; non coincide esattamente con l'anno di calendario):

| Anno | AUDNZD | AUDCAD | NZDCAD | EURGBP | EURCHF |
|---|---|---|---|---|---|
| 2016 | -2.38% | -5.19% | -0.22% | -0.58% | -0.11% |
| 2017 | -0.06% | +6.07% | +0.78% | -3.10% | -1.33% |
| 2018 | -0.02% | -3.62% | -12.55% | +6.47% | -2.12% |
| 2019 | +0.04% | +5.40% | +4.12% | -1.29% | +0.93% |
| 2020 | -1.64% | +5.89% | +7.96% | -0.07% | +1.44% |
| 2021 | -0.46% | -2.07% | +3.58% | +6.25% | -3.91% |
| 2022 | -7.21% | -5.42% | -12.13% | +11.15% | +1.42% |
| 2023 | +1.81% | +4.60% | +1.50% | +1.53% | +2.63% |
| 2024 | -1.84% | +7.14% | +0.64% | +4.82% | +0.90% |

## Per valuta (somma dei contributi delle coppie che la contengono; ogni operazione conta per tutte e due le valute)
| Valuta | A | B | C | Esposizione più alta in A (volte il conto) |
|---|---|---|---|---|
| AUD | +1.05% | +21.17% | -7.34% | 2.18 |
| NZD | -18.05% | -2.72% | -12.78% | 2.18 |
| CAD | +6.49% | +15.53% | -5.80% | 2.21 |
| EUR | +25.03% | +33.76% | +27.56% | 2.11 |
| GBP | +25.17% | +26.14% | +24.70% | 1.07 |
| CHF | -0.14% | +7.62% | +2.86% | 1.07 |

EURGBP da sola dà +25.17% su un totale di +19.78% in A: senza quella coppia le altre quattro insieme sono in perdita. Nessuna coppia è stata tolta.

## Conti accanto (non decidono e non sono versioni)
| | A | B | C |
|---|---|---|---|
| differenza doppia: rendimento l'anno; t; probabilità; anni in perdita | +0.02%; 0.19; 0.38; 2016, 2017, 2018, 2022 | +4.43%; 1.27; 0.78; 2018, 2019, 2022, 2023 | -1.18%; -0.06; 0.29; 2016, 2018, 2022 |
| differenza e scarto per 3: rendimento l'anno; t; probabilità; anni in perdita | -1.81%; -0.27; 0.23; 2016, 2017, 2018, 2022 | +3.61%; 1.07; 0.72; 2018, 2019, 2022, 2023 | -3.57%; -0.61; 0.14; 2016, 2018, 2020, 2022 |
| senza differenza e scarto: rendimento l'anno; t; probabilità; anni in perdita | +3.15%; 0.95; 0.68; 2016, 2018, 2022 | +5.80%; 1.60; 0.87; 2018, 2019, 2022, 2023 | +2.93%; 0.84; 0.64; 2016, 2018, 2022 |

| Giorno (rendimento del conto) | A | B | C | Posizioni di A aperte quel giorno (+1 comprata, -1 venduta) |
|---|---|---|---|---|
| 2016-06-24 | -0.56% | -0.60% | -0.55% | AUDNZD +1, AUDCAD -1, NZDCAD -1, EURGBP -1, EURCHF +1 |
| 2016-10-07 | -1.86% | -2.98% | -1.89% | AUDNZD -1, AUDCAD -1, NZDCAD +1, EURGBP -1 |
| 2019-01-03 | -0.46% | +0.28% | -0.61% | AUDNZD +1, AUDCAD +1, NZDCAD +1, EURCHF +1 |
| 2024-08-05 | -1.33% | -0.24% | -1.34% | AUDNZD +1, AUDCAD +1, EURGBP -1, EURCHF +1 |
| 2015-01-15 | fuori periodo | fuori periodo | fuori periodo | i dati partono dal 2016 |

## Sensibilità alle versioni vicine
Finestra più lunga (B) rende di più ma perde in quattro anni; soglia più bassa (C) rende meno di A. Nessuna delle tre passa.

## Anomalie e possibili errori
* Nessun errore trovato negli strumenti comuni. Controllo dei prezzi (81 coppie-anno usate, conversioni comprese): nessun doppione né candela incoerente, al massimo 3 prezzi isolati scartati in un anno.
* Giorni senza p per coppia (su 2336): AUDNZD 65, AUDCAD 52, NZDCAD 64, EURGBP 64, EURCHF 55. Entrate perse per prezzo mancante in A: 28 (B 45, C 79). Uscite oltre le 11:10 in A: 6.
* Un'uscita per durata di C (EURGBP, prevista il 30/11/2020) è avvenuta al primo prezzo disponibile, il giorno di scambio dopo.
* La leva supera di poco 5 (massimo 5.46): le posizioni sono di 1 volta il conto all'entrata e le perdite successive riducono il conto. Le regole dicono «al massimo 5 volte»: nessun ritaglio applicato (lettura 6).
* Le operazioni sono molte più della stima delle regole (circa 52 l'anno in A contro 35): non cambia nulla nella prova.
* Il moltiplicatore per 3 nei dati forti non è applicato nel conto giudicato (lettura 10); applicato a tutti gli ordini, A passa in perdita: l'esito «no» non cambia.
* La conversione in dollari usa la chiusura del giorno (`in_dollari`), successiva di qualche ora allo scambio: tocca solo la conversione, non il segnale.

## Versioni non previste che proporrei (non eseguite)
Nessuna: scegliere coppie o parametri dopo aver visto questi numeri sarebbe adattamento.

## Domande aperte
Nessuna.

## Non verificato
Revisione indipendente; calendario dei dati forti e delle riunioni; differenze e scarto sono quelli della tabella comune (non rimisurati); solo tre operazioni rifatte a mano; 2025-2026 non letto.

## Letture delle regole scelte
Le dieci di `AMBIGUITA.md`.
