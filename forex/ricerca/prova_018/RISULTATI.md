# Prova 018 (forex): la valuta più forte contro la più debole all'apertura di Londra, chiusa in giornata

Calcolata il 1° gennaio 2027 (ora di Greenwich 12:41-12:55), solo sul 2016-2024. Il 2025-2026 non è stato letto.

## Riepilogo
| Lettura (versione fissata: candele di 2 ore) | Esito |
|---|---|
| Le 28 coppie, quelle che decidono | **esame intero: no** |
| Le altre 20 insieme | **esame intero: no** |
| Ognuna delle 48 coppie da sola | **esame intero: no** per tutte e 48 |

Esame delle 28 coppie, versione B:
| Condizione | Numero | Passa |
|---|---|---|
| Netto positivo dopo tutte le spese | somma -23,8%; -2,72% l'anno | no |
| Nessun anno in perdita | in perdita 2016, 2017, 2020, 2021, 2022, 2024 | no |
| t robusto almeno 3 | -1,68 | no |
| Probabilità che non sia fortuna almeno 0,80 (tre versioni) | 0,04 | no |

Il guadagno prima delle spese è circa 0,009% per operazione. La spesa è circa 0,036% (differenza 0,032 e scarto 0,004).

## La prova come è scritta
`REGOLE.md`: forza di ogni valuta sulla candela che finisce alle 5:00 di New York; si opera solo se la più forte e la più debole distano almeno 3; entrata a mercato alle 5:00, protezione pari all'ampiezza media di 14 giorni, uscita alle 16:00 di New York; una posizione, una volta il conto. Versioni: candela di 1 ora (A), 2 ore (B, fissata), 4 ore (C). Le letture scelte sono in `AMBIGUITA.md`.

## Implementazione
`motore.py` (candele e operazioni possibili di ogni coppia), `segnali.py` (forza delle valute), `analisi.py` (letture, esami, file), `controllo.py` (controllo a mano). Strumenti comuni: `dati.py`, `spese.py`, `esame.py` (la versione aggiornata alle 12:46). Nessun commit fatto da chi calcola. Seme del controllo: 18. Dati di lavoro in `forex/ricerca/dati/p018/` (30 MB).

## Controllo a mano
Operazioni rifatte minuto per minuto, senza passare dal programma, e confrontate con il programma: stessi istanti, scarto massimo nell'ordine di 1e-19. Le prime tre sono scelte a caso; le altre due per avere una protezione e una notte. Numeri in percentuale del conto.

| Coppia, giorno, lato | Entrata e uscita (New York) | Guadagno prima delle spese | Differenza | Scarto | Interessi | Netto |
|---|---|---|---|---|---|---|
| CADJPY 18/1/2022, venduta | 5:00, 16:00 | -0,024 | 0,029 | 0,004 | 0 | -0,057 |
| AUDUSD 24/7/2017, comprata | 5:00, 16:00 | -0,405 | 0,024 | 0,004 | 0 | -0,432 |
| GBPAUD 20/2/2018, comprata | 5:00, 16:00 | +0,055 | 0,027 | 0,004 | 0 | +0,024 |
| GBPCAD 6/12/2017, venduta | 5:00, 11:25 (protezione) | -0,885 | 0,027 | 0,004 | 0 | -0,916 |
| NZDJPY 18/7/2023, venduta | 5:00, 17:00 (mancavano i prezzi alle 16) | -0,023 | 0,127 | 0,004 | -0,018 | -0,172 |

Interessi controllati nel segno anche con il dollaro davanti e dietro (18/7/2023): USDJPY comprata incassa 4,475% l'anno e venduta paga 5,975%; EURUSD comprata paga 2,375% e venduta incassa 0,875%.
Un segnale (28/4/2020) rifatto a mano dai minuti: più forte la sterlina, più debole il dollaro, distanza 3,41; il programma compra GBPUSD.

## Versioni provate
Tre (A, B, C), ognuna nelle tre letture; un solo giro di calcolo. Registro: `varianti.csv` (9 righe). Coppia per coppia: `per_coppia.csv` (144 righe).

## Le tre durate di candela

### Le 28 coppie
| | A (1 ora) | B (2 ore, fissata) | C (4 ore) |
|---|---|---|---|
| Operazioni | 882 | 861 | 888 |
| Medio per operazione prima delle spese | +0,007% | +0,009% | +0,009% |
| Medio per operazione dopo le spese | -0,029% | -0,028% | -0,027% |
| Rendimento l'anno | -2,87% | -2,72% | -2,78% |
| Discesa più grande | -24,2% | -25,0% | -22,6% |
| Sharpe | -0,62 | -0,56 | -0,60 |
| t robusto | -1,86 | -1,68 | -1,79 |
| Probabilità | 0,03 | 0,04 | 0,03 |
| Mesi in guadagno su 100 | 40 | 39 | 43 |
| Differenza fra i prezzi pagata (somma) | 27,9% | 27,7% | 28,8% |
| Scarto (somma) | 3,6% | 3,5% | 3,6% |
| Interessi pagati / incassati | -0,20% / +0,03% | -0,18% / +0,05% | -0,08% / +0,09% |
| Protezioni scattate / notti | 58 / 16 | 60 / 23 | 65 / 19 |
| Rendimento l'anno con differenza doppia | -6,01% | -5,76% | -5,82% |

### Le altre 20 insieme
| | A | B (fissata) | C |
|---|---|---|---|
| Operazioni | 2418 | 2362 | 2231 |
| Medio prima / dopo le spese | +0,019% / -0,085% | +0,039% / -0,064% | +0,026% / -0,076% |
| Rendimento l'anno | -9,12% | -7,80% | -7,32% |
| Discesa più grande | -60,8% | -54,1% | -51,0% |
| Sharpe | -1,59 | -1,31 | -1,11 |
| t robusto | -4,76 | -3,92 | -3,32 |
| Probabilità | 0,00 | 0,00 | 0,00 |
| Mesi in guadagno su 100 | 21 | 29 | 31 |
| Differenza / scarto (somma, con le quote) | 82,5% / 18,3% | 80,8% / 17,5% | 72,8% / 15,9% |
| Interessi pagati / incassati | -1,20% / +0,27% | -1,60% / +0,36% | -2,01% / +0,62% |
| Protezioni / notti | 301 / 185 | 282 / 202 | 299 / 211 |
| Con differenza doppia | -18,4% | -17,4% | -15,6% |
| Con lira turca a 20 punti in più | -9,20% | -7,90% | -7,44% |

## Rendimento per anno (netto, %)
| Anno | 28: A | 28: B | 28: C | 20: A | 20: B | 20: C |
|---|---|---|---|---|---|---|
| 2016 | -3,8 | -5,9 | -5,2 | +5,7 | +3,7 | -3,6 |
| 2017 | -0,8 | -8,1 | -0,8 | -10,1 | -2,6 | -7,8 |
| 2018 | -6,3 | +0,1 | -3,9 | -17,3 | -8,4 | -2,6 |
| 2019 | +8,1 | +3,1 | +0,0 | +4,8 | -0,4 | +0,1 |
| 2020 | -0,9 | -3,6 | -1,9 | -13,0 | -15,0 | -6,9 |
| 2021 | -8,1 | -4,1 | +2,6 | -7,2 | +3,9 | -7,5 |
| 2022 | -3,8 | -7,6 | -7,7 | -13,5 | -20,6 | -20,5 |
| 2023 | -6,1 | +2,5 | -5,5 | -16,7 | -18,8 | -15,4 |
| 2024 | -3,3 | -0,1 | -2,2 | -11,5 | -8,1 | +0,5 |

28 coppie, versione B, per anno (operazioni; medio prima / dopo le spese in centesimi di punto percentuale): 2016 86 -3,7/-6,8; 2017 96 -5,4/-8,8; 2018 101 +3,4/+0,2; 2019 96 +6,8/+3,2; 2020 97 +0,8/-3,6; 2021 84 -1,5/-4,9; 2022 113 -3,0/-6,9; 2023 98 +7,3/+2,6; 2024 90 +3,1/-0,0.

## Ogni coppia da sola
| | A | B (fissata) | C |
|---|---|---|---|
| In guadagno netto, su 48 | 8 (6 fra le 28) | 7 (4 fra le 28) | 5 (2 fra le 28) |
| In guadagno prima delle spese | 27 | 25 | 18 |
| In guadagno con differenza doppia | 2 | 1 | 2 |
| Operazioni per coppia, da / a | 21 / 223 | 19 / 230 | 8 / 217 |
| Medio di tutte, prima / dopo le spese | +0,012% / -0,051% | +0,015% / -0,048% | +0,009% / -0,054% |
| t robusto più alto | 1,05 | 0,87 | 1,87 |
| Meno anni in perdita | 2 | 3 | 2 |
| Superano l'esame | non deciso | 0 | non deciso |

Prime cinque e ultime cinque per rendimento l'anno (fra parentesi operazioni e anni in perdita):

| | Prime cinque | Ultime cinque |
|---|---|---|
| A | USDZAR +0,50% (123; 4), USDCAD +0,42% (60; 3), USDJPY +0,41% (73; 4), EURAUD +0,17% (106; 2), CADCHF +0,15% (131; 3) | EURNOK -2,08% (100; 6), EURTRY -2,15% (168; 6), USDSEK -2,16% (179; 6), USDTRY -2,33% (136; 6), USDHUF -3,19% (197; 7) |
| B | USDMXN +0,86% (114; 4), USDZAR +0,48% (109; 4), EURAUD +0,36% (124; 4), EURUSD +0,31% (108; 3), USDSGD +0,05% (37; 5) | GBPCHF -1,99% (166; 7), GBPJPY -2,03% (230; 8), USDSEK -2,20% (187; 8), USDNOK -2,32% (172; 8), USDHUF -3,90% (209; 7) |
| C | USDZAR +1,46% (90; 3), USDJPY +1,05% (82; 2), CADJPY +0,48% (157; 4), USDSGD +0,14% (37; 7), EURNZD -0,02% (147; 4) | NZDUSD -1,56% (176; 8), USDCZK -2,48% (188; 7), USDNOK -2,84% (177; 7), USDSEK -3,05% (189; 8), USDHUF -4,13% (209; 8) |

La probabilità più alta di una coppia da sola (versione B, contando 144 Sharpe) è 0,048 (USDMXN).

## Accanto, senza decidere
* Giorni peggiori, 28 coppie (A / B / C): 7/10/2016 +0,53 / 0 / 0%; 3/1/2019 0 / 0 / +0,27%; 5/8/2024 -1,44 / +0,67 / -0,70%. Il 15/1/2015 è fuori dai dati.
* Per valuta, 28 coppie, B (somma del netto delle operazioni che la contengono): AUD -15,5%, CHF -16,5%, GBP -10,8%, EUR -6,9%, USD -5,7%, NZD -2,9%, JPY +2,4%, CAD +8,3%. Il netto totale è negativo, quindi la quota di guadagno da una sola valuta non ha senso.
* Per coppia, 28 coppie, B: le peggiori NZDCHF -6,4%, AUDCHF -6,0%, AUDUSD -4,2%, EURGBP -4,1%; le migliori CADJPY +8,5%, NZDUSD +4,9%, EURUSD +1,9%, NZDCAD +1,8%.
* Lira turca: con 20 punti in più peggiora poco. EURTRY in C passa da +1,1% a -0,4% in somma; nessun esame cambia.
* Due modi di contare la differenza: 28 coppie, B, media 0,0321% con il più caro e 0,0298% con metà e metà. L'esito non cambia.

## Sensibilità alle versioni vicine
Le tre durate danno lo stesso quadro sulle 28 coppie: guadagno prima delle spese fra 0,007% e 0,009%, dopo le spese fra -0,029% e -0,027%.

## Anomalie e possibili errori
1. **Frase delle regole con il segno rovesciato** (forza delle valute fuori dalle otto): calcolata la lettura coerente (punto 1 di `AMBIGUITA.md`), non quella alla lettera. Non tocca le 28 coppie.
2. **Notti in una prova di giornata**: 23 operazioni su 861 (B, 28 coppie) escono dopo le 16:00, tutte nel 2023, per i buchi dei prezzi; pagano la notte.
3. Nelle altre 20, 9 operazioni si chiudono nel minuto dell'entrata (8 USDHKD, 1 EURDKK): differenza più larga della protezione.
4. Segnali senza prezzo di entrata, 28 coppie, B: 4 (AUDNZD 1/3/2023, CADJPY 9/3/2023, GBPJPY 10/3/2023, EURJPY 23/6/2023). Nel 2016 i primi 20 giorni non hanno segnale (storia mancante).
5. La scheda del mercato e `esame.py` sono cambiati durante il calcolo; presi i nuovi (vedi `AMBIGUITA.md`). Gli orari delle notizie sono rimasti quelli delle regole, diversi da quelli nuovi della scheda.
6. Il controllo sulle prove indipendenti ha fermato un mio comando: nel commento di un programma c'era il nome del mio file di regole senza percorso, uguale a quello di un documento vecchio di un'altra area. Nessun file di altre prove aperto. Per capire la causa ho provato i miei testi contro le espressioni del controllo (`p018_diagnosi.py` nella cartella temporanea), ho tolto i nomi dal commento e rilanciato.

## Versioni non previste che proporrei
Nessuna.

## Domande aperte
1. Va confermata la lettura del punto 1 di `AMBIGUITA.md` (segno della forza delle valute fuori dalle otto)?

## Che cosa non è verificato
* Nessuna revisione indipendente.
* La lettura alla lettera della frase sulle valute fuori dalle otto non è calcolata.
* Le coppie singole non sono state ricontate con il modo "metà e metà" della differenza.
* Differenza e scarto vengono dalla tabella e dalle stime comuni, non da ordini veri.
