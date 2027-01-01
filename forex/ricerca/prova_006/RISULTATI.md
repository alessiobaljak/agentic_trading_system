# Prova 006 (forex): ordini a limite di notte. Risultati (2016-2024)

## Riepilogo
**Esame intero: no** (versione A, quella fissata).

| Condizione | Numero (A) | Esito |
|---|---|---|
| Guadagno netto positivo | -13,21% l'anno; 10.000 $ diventano 2.799 $ | no |
| Nessun anno in perdita | 9 anni su 9 in perdita (2016-2024) | no |
| t robusto da 3 | -11,26 | no |
| Probabilità che non sia fortuna da 0,80 (3 versioni) | 0,00 | no |

Nessuna versione si avvicina. Il 2025-2026 non è stato letto.

## La prova come è scritta
`REGOLE.md` (salvata prima del calcolo, non toccata). Letture scelte in `AMBIGUITA.md`, scritte prima di ogni rendimento.

## Implementazione
`motore.py` (regole), `conta.py` e `copertura.py` (solo conteggi), `mano.py` (controllo a mano), `esegui.py` (calcolo). Regole al commit ec790ea1; il programma non è in un commit (lo fa la sessione principale). Nessun numero a caso nel calcolo; il seme 6 serve solo a scegliere le tre operazioni del controllo. Tabelle intere: `TABELLE.txt`.

## Versioni provate: 3
A (k=1, obiettivo, stop 3s), B (k=1,5), C (k=1, senza obiettivo). Registro: `varianti.csv` (9 righe: le 3 versioni, ciascuna anche con differenza doppia e senza il per 3 delle notizie, che non sono versioni in più).

| | A | B | C |
|---|---|---|---|
| Operazioni (l'anno) | 4.765 (529) | 1.818 (202) | 4.765 (529) |
| Rendimento l'anno | -13,21% | -5,10% | -13,69% |
| Discesa più grande | -72,3% | -38,1% | -73,4% |
| Sharpe (260 giorni) | -4,72 | -2,56 | -4,59 |
| t robusto | -11,26 | -6,83 | -10,77 |
| Probabilità | 0,00 | 0,00 | 0,00 |
| Guadagno prima di differenza e scarto, punti base per operazione | -2,15 | -2,13 | -2,26 |
| Differenza pagata, punti base | 2,94 | 2,80 | 3,01 |
| Scarto, punti base | 0,24 | 0,23 | 0,26 |
| Netto, punti base | -5,33 | -5,15 | -5,53 |
| Interessi incassati / pagati, % del conto in 9 anni | 0,0007 / 0,0024 | 0 / 0 | 0,0007 / 0,0024 |
| Operazioni vinte | 33,1% | 34,7% | 31,7% |
| Differenza doppia: rendimento l'anno | -15,82% | -6,69% | -15,89% |
| Senza il per 3: rendimento l'anno | -11,69% | -4,65% | -11,98% |

Il guadagno è negativo **anche prima di differenza e scarto** (con questa regola di riempimento, che dipende essa stessa dalla differenza): la regola con differenza zero non è stata calcolata.

## Per anno (%)
| Anno | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|
| A | -11,16 | -12,91 | -12,05 | -13,59 | -21,61 | -13,62 | -15,53 | -4,11 | -13,22 |
| B | -5,12 | -5,25 | -5,09 | -4,54 | -9,83 | -5,33 | -4,80 | -0,66 | -4,97 |
| C | -14,32 | -12,16 | -11,37 | -13,06 | -22,89 | -14,21 | -16,14 | -4,20 | -13,56 |

Il 2023 ha meno operazioni per i buchi nei dati.

## Per coppia, valuta, uscita, ora (versione A)
* Tutte le 10 coppie perdono: da EURUSD (-2,56 punti base per operazione) a GBPCHF (-8,50).
* Nessuna valuta da sola spiega la perdita: tolta una qualunque resta fra -66% e -88% di somma sul conto (contro -127%).
* Uscite: obiettivo 478 operazioni (+37,5% del conto), ore 07:00 di Londra 3.770 (-92,5%), stop 517 (-71,9%, cioè il 10,8% delle operazioni; in B il 27%).
* Per ora di entrata a New York: perdono tutte (19: -7,4 punti base; 20: -5,3; 21: -5,4; 22: -4,0; 23: -5,8). La perdita non viene solo dai minuti dopo le 19.
* Venduto 2.905 operazioni (-5,47), comprato 1.860 (-5,10).

## Notti particolari (versione A, % del conto)
23-24 giugno 2016: -1,45. 7 ottobre 2016: -3,23 (la notte peggiore). 3 gennaio 2019: -0,69. 5 agosto 2024: -0,69. Il 15 gennaio 2015 è fuori dai dati (e la mossa del franco fu dopo l'ora di uscita).

## Controllo a mano di tre operazioni (fatto prima del calcolo intero)
Rifatte dai file dei prezzi senza usare `motore.py` per i conti, una per tipo di uscita, scelte a caso. I prezzi sono in `forex/ricerca/dati/p006/mano.txt` (fuori dal repository). Ore in Greenwich salvo dove scritto; interessi zero perché nessuna passa le 17:00 di New York.

| coppia | lato | riempimento (New York) | uscita (Greenwich / Londra) | tipo | s | differenza, punti base | scarto, punti base | interessi | netto a mano, punti base | netto motore | uguali |
|---|---|---|---|---|---|---|---|---|---|---|---|
| CADCHF | vende | Wed 18/03/2020 20:37 | 01:22 / 01:22 | obiettivo | 0.3704% (20 notti) | 5.062 | 0.00 | 0 | +36.874 | +36.874 | sì |
| USDCAD | compra | Sun 27/11/2016 20:18 | 02:37 / 02:37 | stop | 0.1436% (20 notti) | 1.878 | 0.20 | 0 | -29.038 | -29.039 | sì |
| GBPUSD | vende | Tue 25/12/2018 21:21 | 07:00 / 07:00 | ora | 0.1888% (20 notti) | 1.681 | 0.20 | 0 | +2.564 | +2.564 | sì |

## Conteggi e dati
* Notti possibili 23.470 (2.347 per 10 coppie). Saltate: 684 senza P0, 767 senza 20 notti valide (avvio di gennaio 2016 e buchi del 2023). In EURUSD: 59 notti del 2023 senza P0 e 114 senza s.
* Due livelli nello stesso minuto: 0. Ordini rifiutati per le quote: 0. Con queste 10 coppie ogni valuta compare in 4 coppie sole e 10 posizioni fanno 5 volte: i due limiti non possono scattare.
* Massimo di posizioni insieme: A 9 (4,5 volte il conto), B 8, C 10 (5 volte).
* Uscite a ora in ritardo di oltre 5 minuti: A 4. Operazioni con interessi: A 3.

## Sensibilità alle versioni vicine
Con k=1,5 si perde meno perché le operazioni sono meno della metà; il netto per operazione è quasi uguale (-5,15 contro -5,33). Con o senza obiettivo cambia poco.

## Anomalie e possibili errori
* Nessun errore trovato negli strumenti comuni.
* Cercando nel codice un calendario delle notizie, la ricerca ha mostrato una riga di commento sull'esito di un'altra prova (`prova_002/rapporto.py`). Non è stata usata: le regole erano già fisse e nessuna scelta ne dipende. Il file non è stato aperto oltre le righe trovate (solo codice).
* Il controllo a mano usa la stessa lettura delle regole del programma: verifica i conti, non le letture.

## Non verificato
Revisione indipendente; calendario dei dati e delle riunioni (il per 3 è applicato a tutte le uscite delle 07:00 con la sterlina dal 2020); differenze e scarto sono quelli comuni, non rimisurati; solo tre operazioni rifatte a mano; prezzo di acquisto ricostruito dal solo prezzo di vendita e dalla tabella, non dai prezzi veri minuto per minuto.

## Versioni non previste che proporrei
Nessuna.

## Domande aperte
Nessuna.

## Letture delle regole
Vedi `AMBIGUITA.md` (nove punti).
