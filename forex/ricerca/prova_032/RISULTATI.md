# Prova 032: risultati (2016-2024)

## Riepilogo
**Esame intero: no.** La versione fissata (A) perde dopo le spese: -5,00% l'anno, -36,9% in nove anni, sei anni in perdita (2017-2022), t robusto -1,09, probabilità 0,04.
Prima delle spese il guadagno medio per operazione è positivo (0,018% della posizione), ma la spesa media è circa il doppio (0,036%). Nessuna versione e nessun paniere passa; nessuna delle 48 coppie da sole chiude in guadagno.

## La prova come è scritta
`REGOLE.md`. Alle 8:14 di New York si misura il movimento di 7 valute contro dollaro dalle 15:00 del giorno prima; alle 8:20 si compra la più debole contro la più forte, si chiude alle 15:00. Fissata la A (filtro sulla dispersione, una coppia, 3 volte il conto). B senza filtro. C con filtro e due coppie a 1,5 volte.

## Implementazione
File in `forex/ricerca/prova_032/`, non salvati in git (commit di partenza `fc1ba920`): `estrai.py` (prezzi alle ore delle regole, in `dati/p032/`), `controllo.py` (dati), `controllo_mano.py` (tre operazioni), `calcola.py` (versioni e letture), `controllo_extra.py` (15 gennaio 2015 e lira turca).
Le letture delle regole e il posto di ogni spesa sono in `AMBIGUITA.md`, scritto prima di ogni rendimento.
Correzione durante il lavoro: in `calcola.py` la riga del 15 gennaio 2015 restituiva per errore un elenco vuoto. È stata corretta e quel giorno ricalcolato a parte; serie ed esami non cambiano.

## Controllo dei dati
* Giorni validi (tutte le 7 valute): fra 247 e 258 l'anno, tranne il 2023 con 142. Giorni lun-ven non validi nel 2016-2024: 160 su 2.348 (2016: 4, 2017: 2, 2018: 4, 2019: 5, 2020: 6, 2021: 4, 2022: 2, 2023: 118, 2024: 15).
* Incroci contro le due coppie col dollaro nello stesso istante (2014-2024): differenza mediana 0,005%; 99 casi su 100 sotto 0,055%; massimo 0,635% (2 casi oltre 0,5%, alle 15:00).

## Controllo a mano (tre operazioni della A, seme 32, rifatte dai prezzi a un minuto)
| Giorno | Più forte / più debole | Operazione | Entrata, uscita (New York; Greenwich) | Differenza, per 3 | Prima delle spese | Dopo le spese |
|---|---|---|---|---|---|---|
| 5 dicembre 2023 | yen +0,196% / australiano -0,848% | compra AUDJPY | 8:20-15:00; 13:20-20:00 | 0,0586%, sì all'entrata | +0,0384% | -0,0282% |
| 11 luglio 2017 | sterlina +0,225% / neozelandese -0,727% | vende GBPNZD | 8:20-15:00; 12:20-19:00 | 0,0337%, no | +0,6975% | +0,6600% |
| 3 ottobre 2023 | dollaro 0 / australiano -0,920% | compra AUDUSD | 8:20-15:00; 12:20-19:00 | 0,0786%, sì all'entrata | -0,0396% | -0,1261% |

A mano e programma coincidono. L'ora in Greenwich segue l'ora legale di New York. Nessuna delle tre ha una notte. Gli interessi sono stati controllati a parte il 15 marzo 2023 (notte tripla): EURUSD e USDJPY, comprata e venduta, a mano uguali a `spese.notte`, con il segno giusto. Non ci sono protezioni.

## Versioni provate
Tre (A, B, C), una esecuzione ciascuna. Nel registro `varianti.csv` ci sono anche le letture in più (tre panieri e le 48 coppie da sole).

## Risultati per versione
| | A (fissata) | B | C |
|---|---|---|---|
| Operazioni (comprate) | 734 (376) | 2.188 (1.047) | 1.468 (760) |
| Rendimento l'anno | -5,00% | -19,80% | -6,92% |
| Totale composto | -36,9% | -86,2% | -47,5% |
| Discesa più grande | -48,0% | -88,3% | -54,0% |
| Sharpe | -0,36 | -1,14 | -0,74 |
| **Esame: netto positivo** | no | no | no |
| **Esame: anni in perdita** | 2017-2022 (6) | tutti (9) | 2017-2022 e 2024 (7) |
| **Esame: t robusto (almeno 3)** | -1,09 | -3,42 | -2,21 |
| **Esame: probabilità (almeno 0,80)** | 0,04 | 0,00 | 0,00 |
| Mesi in guadagno su 100 | 42,6 | 36,1 | 37,0 |
| Media per operazione prima delle spese | +0,0182% | +0,0083% | +0,0096% |
| Differenza fra i prezzi | 0,0313% | 0,0314% | 0,0323% |
| Scarto | 0,0048% | 0,0049% | 0,0048% |
| Media per operazione dopo le spese | -0,0179% | -0,0280% | -0,0275% |
| Somma sul conto: prima delle spese | +40,0% | +54,2% | +21,1% |
| Differenza pagata / scarto pagato | 68,8% / 10,7% | 205,8% / 32,1% | 71,1% / 10,7% |
| Interessi pagati / incassati | 0 / 0 | 0 / 0 | 0,02% / 0 |
| Differenza doppia: rendimento l'anno, t | -12,0%, -2,97 | -36,2%, -7,13 | -14,0%, -4,75 |
| Giorno peggiore alle 17:00 | -6,0% (23 set 2022) | -6,0% (23 set 2022) | -4,4% (18 mar 2020) |
| Perdita peggiore dentro il giorno | -8,3% (18 mar 2020) | -8,3% (18 mar 2020) | -5,4% (18 mar 2020) |
| Leva massima | 3,0 | 3,0 | 3,0 |

Le percentuali per operazione sono sul valore della posizione; le somme e i rendimenti sono sul conto. Con la differenza doppia tutti gli anni sono in perdita in tutte e tre.

## Rendimento per anno (conto composto, %)
| | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|
| A | +3,31 | -9,30 | -3,87 | -14,04 | -7,61 | -0,38 | -15,97 | +4,98 | +0,33 |
| B | -4,49 | -27,68 | -20,95 | -15,13 | -22,15 | -23,20 | -29,09 | -4,16 | -26,88 |
| C | +4,89 | -9,13 | -12,45 | -11,87 | -4,51 | -3,64 | -18,17 | +4,88 | -9,59 |
| Operazioni A | 86 | 82 | 92 | 83 | 92 | 76 | 101 | 44 | 78 |
| A, media per operazione prima delle spese (%) | +0,044 | -0,009 | +0,016 | -0,028 | +0,006 | +0,030 | -0,007 | +0,105 | +0,056 |
| A, media dopo le spese (%) | +0,016 | -0,038 | -0,012 | -0,059 | -0,025 | 0,000 | -0,052 | +0,039 | +0,004 |

## Quando la spesa va per 3
Nella A 155 entrate su 734 cadono in una finestra "per 3" (85 pagano anche la differenza per 3, le comprate); nessuna uscita. La causa è la lettura 6 di `AMBIGUITA.md`: da luglio 2022 le 8:20 di New York sono a 5 minuti dalle 14:15 di Francoforte. Il costo aggiunto è 14,4% del conto (somma semplice) nella A, 42,2% nella B, 15,0% nella C.
L'esito non dipende da questa scelta: senza quel costo la somma della A resterebbe negativa (circa -25%) e gli anni 2017-2021 non cambiano in modo apprezzabile.

## Valute e coppie (versione A)
* Risultato netto per valuta, metà di ogni operazione a ciascuna (somma sul conto, %): dollaro +5,5; neozelandese +5,9; euro -4,5; australiano -4,9; canadese -4,8; franco -7,6; yen -12,9; sterlina -16,3.
* Prima delle spese il neozelandese vale circa metà del guadagno (+20,4 su +40,0).
* Incroci in guadagno: 9 su 28. Primi cinque: NZDJPY +16,7, AUDUSD +11,5, NZDUSD +5,2, NZDCAD +3,4, USDCAD +1,5. Ultimi cinque: CADJPY -14,9, AUDJPY -11,7, GBPJPY -11,6, GBPCHF -6,0, GBPNZD -4,8.
* Senza i 5 giorni migliori la somma passa da -39,5% a -63,0%.

## Giorni particolari (risultato sul conto)
| Giorno | A | B | C |
|---|---|---|---|
| 15 gennaio 2015 (solo informazione) | -4,27% (compra EURCHF) | -4,27% | -1,35% |
| 7 ottobre 2016 | +0,63% | +0,63% | +0,28% |
| 3 gennaio 2019 | +1,00% | +1,00% | +0,90% |
| 5 agosto 2024 | +3,79% | +3,79% | +1,90% |

Il 15 gennaio 2015 usa la differenza di gennaio 2016: la spesa vera di quel giorno era certamente molto più alta. Perdita dentro il giorno: -4,4% nella A.

## Letture in più (non decidono)
| | Paniere 28 | Paniere altre 20 | Paniere 48 |
|---|---|---|---|
| Rendimento l'anno | -2,70% | -6,52% | -4,31% |
| Discesa | -23,3% | -45,5% | -33,4% |
| Netto positivo | no | no | no |
| Anni in perdita | 2017-2024 (8) | tutti (9) | tutti (9) |
| t robusto | -5,78 | -11,60 | -9,84 |
| Probabilità (6 prove contate) | 0,00 | 0,00 | 0,00 |
| Mesi in guadagno su 100 | 30,6 | 8,3 | 11,1 |
| Operazioni | 21.061 | 14.751 | 35.812 |
| Media prima delle spese | +0,0040% | -0,0012% | +0,0018% |
| Differenza + scarto | 0,0365% | 0,0808% | 0,0547% |
| Media dopo le spese | -0,0325% | -0,0819% | -0,0529% |

Coppie da sole: in guadagno 0 su 48; guadagno medio prima delle spese positivo in 33; passano l'esame 0 (probabilità calcolata su 48). Tutti i numeri sono in `per_coppia.csv`.
* Prime cinque: EURUSD -3,7% (t -0,34), EURNZD -13,1%, GBPUSD -13,8%, EURCHF -14,1%, USDCAD -14,7%.
* Ultime cinque: ZARJPY -71,1%, USDZAR -64,9%, USDTRY -64,8%, EURTRY -56,0%, EURPLN -55,0%.

**Lira turca.** Nelle coppie da sole ci sono notti non previste (uscita dopo le 17:00 per prezzi mancanti). Con l'interesse più alto di 20 punti per chi vende lire: USDTRY una notte, -0,06% in più; EURTRY cinque notti, -0,28% in più. L'esito non cambia.

## Sensibilità alle versioni vicine
Senza filtro (B) la media per operazione prima delle spese è circa la metà e il risultato molto peggiore. Con due coppie (C) la seconda coppia abbassa la media. Nessuna delle tre si avvicina al guadagno.

## Anomalie e possibili errori
* Il 2023 ha solo 142 giorni validi: i buchi noti della fonte tolgono quasi metà dell'anno.
* Le operazioni per anno (44-101) sono vicine alle 85 previste dal conto a mente, tranne il 2023.
* Nessuna entrata mancata sull'incrocio. Nessuna uscita in ritardo nella A; una nella C (una notte).
* Non ho trovato errori negli strumenti comuni.

## Non verificato
* La differenza fra i prezzi è quella della tabella (mesi a campione), non quella dei minuti scambiati.
* Nella perdita dentro il giorno la differenza usata per chiudere una vendita non è moltiplicata per 3, e gli interessi non entrano nel percorso.
* I prezzi non sono stati confrontati con una seconda fonte, oltre alla coerenza fra incroci.
* Nessun revisore; niente 2025-2026.

## Versioni non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
Nessuna.

## Fatti per la scheda
1. Sugli incroci fra le otto valute più scambiate, il prezzo dell'incrocio e quello ricavato dalle due coppie col dollaro nello stesso istante differiscono in mediana di 0,005% e in 99 casi su 100 di meno di 0,055% (2014-2024, 8:14, 8:20 e 15:00 di New York).
2. Nel 2023 solo 142 giorni hanno insieme, per tutte le sette coppie principali, il prezzo prima delle 15:00 del giorno prima (entro 30 minuti) e quello delle 8:14 (entro 5 minuti) di New York.
3. Da luglio 2022 le 8:15 di New York sono di norma le 14:15 di Francoforte: un ordine alle 8:20 sta sul bordo della finestra in cui la spesa va per 3.
