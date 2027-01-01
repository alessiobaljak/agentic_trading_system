# Prova 331: vendere dopo i grandi regali di azioni. Risultati 2016-2024 (1° gennaio 2027)

## Riepilogo
**Esame intero: no.** La versione fissata perde il 5,16% l'anno (SPY degli stessi giorni +14,41%), con una discesa del 43,47% (SPY 33,72%). Anni in perdita: 2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024. Nessuna versione e nessuna informazione accanto cambia l'esito.

| Condizione scritta prima (V1) | Numero | Esito |
|---|---|---|
| 1. Più dello SPY con discesa non peggiore | -5,16% contro 14,41%; discesa -43,47% contro -33,72% | no |
| 2a. Probabilità che lo Sharpe sia sopra quello dello SPY | 0,000 (soglia 0,80) | no |
| 2b. Serie differenza con lo sconto per 3 versioni | 0,001 | no |
| 3. Segnale rimescolato: il criterio passa al massimo 5 volte su 100 | 0 su 100 | sì (ma il vero fa peggio del caso: 80 giri su 100 fanno almeno come la V1; mediana del caso -3,09% l'anno) |
| 4a. Nessun anno in perdita oltre gli interessi | 8 anni | no |
| 4b. t robusto almeno 3 | -2,61 (con i giorni efficaci non oltre i veri: -2,53) | no |
| 4c. Probabilità almeno 0,80, con lo sconto | 0,002 (senza sconto, giorni veri: 0,006) | no |

## La prova come è scritta
`REGOLE.md` (congelate): vendita allo scoperto dopo un deposito con regali (codice G) di almeno 1 milione di chi comanda, 126 giorni di borsa, coperta con IWM, al massimo 25 posizioni del 4%.

## Implementazione
`scarica.py` (regali con il verso, dalla SEC), `dati.py` (segnali e universo), `minimi.py` (minimi per la regola 201), `conto.py` (conto, esame, rimescolato); letture in `AMBIGUITA.md`. Nessun salvataggio in git da parte del ricercatore. Seme 331.
Rifare: `python3 -m stock.ricerca.prova_331.scarica`, poi `.dati`, `.minimi` (più volte finché «restano 0»), `.conto`.

## Versioni provate: 3 (registro `varianti.csv`)
| Versione | Operazioni | Annuo | Discesa | Sharpe | Spese (prestito + ordini) | SPY annuo, discesa, Sharpe | t | Anni in perdita |
|---|---|---|---|---|---|---|---|---|
| V1 (fissata) | 463 | -5,16% | -43,47% | -0,60 | 1.992 $ + 59 $ | 14,41%, -33,72%, 0,84 | -2,61 | 8 |
| V2 (deposito dopo almeno 30 giorni) | 421 | -5,50% | -45,99% | -0,70 | 1.771 $ + 54 $ | idem | -2,66 | 6 |
| V3 (almeno 5 milioni, 63 giorni) | 884 | -4,10% | -39,09% | -0,41 | 1.992 $ + 100 $ | idem | -1,84 | 7 |

V2 e V3: probabilità sopra lo SPY 0,000; differenza 0,001 e 0,002; con lo sconto 0,001 e 0,012. Conto finale da 10.000 $: V1 6.213 $, V2 6.014 $, V3 6.867 $.
Interessi sui contanti dentro il risultato: 171, 305, 213 $.

## Per anno (guadagno composto)
| Anno | V1 | V1 oltre interessi | V2 | V2 oltre interessi | V3 | V3 oltre interessi | SPY |
|---|---|---|---|---|---|---|---|
| 2016 | 8,98 | 8,67 | 8,08 | 7,77 | 10,28 | 9,96 | 12,00 |
| 2017 | -7,98 | -8,91 | -16,07 | -17,00 | -10,83 | -11,76 | 21,71 |
| 2018 | -11,87 | -13,81 | -13,15 | -15,10 | -10,40 | -12,34 | -4,57 |
| 2019 | -3,09 | -5,17 | 1,99 | -0,10 | -0,28 | -2,36 | 31,22 |
| 2020 | -8,18 | -8,54 | -13,86 | -14,22 | -12,43 | -12,79 | 18,33 |
| 2021 | -7,49 | -7,53 | 4,74 | 4,69 | -3,99 | -4,03 | 28,73 |
| 2022 | -7,24 | -9,27 | -0,77 | -2,80 | 18,64 | 16,60 | -18,18 |
| 2023 | -5,22 | -10,38 | -14,39 | -19,55 | -12,61 | -17,77 | 26,18 |
| 2024 | -2,87 | -7,96 | -2,35 | -7,44 | -10,34 | -15,43 | 24,89 |

Anni in perdita contati col guadagno composto oltre gli interessi: V1 gli stessi 8; V2 sono 7 (si aggiunge il 2019, che l'esame non conta); V3 gli stessi 7.

## Sensibilità (informazione, fuori dall'esame)
| | V1 annuo / discesa | V2 | V3 |
|---|---|---|---|
| Prestito 0 | -2,88 / -33,08 | -3,31 / -35,97 | -1,75 / -29,57 |
| Prestito 15% (cinque volte) | -14,27 / -74,99 | -13,11 / -72,00 | -12,26 / -70,14 |
| Senza i titoli oggi non facili | -4,74 / -45,83 | -3,77 / -38,30 | -6,44 / -50,68 |

**Il titolo venduto contro IWM, stesse date, media per operazione:** V1 +7,49% contro +5,88% (differenza +1,61 punti, cioè contro la vendita; mediana -0,07); V2 +2,03 punti; V3 +0,25. Qui non si vede il calo dello studio dopo il deposito.

## Come è andato il conto
V1: 24,7 posizioni in media (sempre pieno), gamba venduta vera 88% del conto, comprato più venduto al massimo 204% (6 giorni oltre il 200%; V2 219% e 32 giorni; V3 219% e 7 giorni).
V1: segnali persi per mancanza di posto 6.017, per titolo già aperto 391, per la regola 201 7, senza prezzo 16. Nessuna chiusura forzata. Uscite: 422 a tempo, 16 non più quotati, 25 a fine 2024.
Segnali (società e giorni): V1 6.894, V2 2.026, V3 2.901.

## Anomalie e possibili errori
1. `dati/p331/conta.py` (dello scout) somma anche le azioni ricevute in regalo (18.946 righe su 74.954): i conteggi nelle regole (9.835 casi) sono più alti del vero. Qui contano solo le azioni date via.
2. Fra un fine mese e l'altro il tetto del 200% si supera per scivolamento: le regole chiedono il riporto solo a fine mese.
3. Il filtro dei fondi per nome avrebbe tolto 6 società con un simbolo riusato oggi da un fondo: corretto prima dei rendimenti (`AMBIGUITA.md`, punto 10).
4. Per V1 i giorni efficaci dell'esame (2.409) sono più dei giorni veri (2.264): anche col limite non passa.

## Non verificato
I 38 depositi con regali oltre 500 milioni (il più grande 6,3 miliardi) non sono stati controllati a mano. Minimi mancanti nell'1,7% dei giorni (lì la regola 201 non scatta). La prestabilità del giorno non esiste sul passato. Le chiusure sono quelle delle barre di Alpaca, non sempre quelle d'asta. Chi smette di essere quotato è ricomprato all'ultima chiusura. Nessun revisore.

## Versioni non previste che proporrei
Nessuna.

## Domande aperte
Nessuna.

## Letture delle regole scelte
Tutte in `AMBIGUITA.md` (punti 1-20), scritte alle 08:40 UTC prima di ogni rendimento. Quelle che pesano di più: solo le azioni date via (1), le ripetizioni tolte (2), il 200% come blocco solo all'apertura (14).
