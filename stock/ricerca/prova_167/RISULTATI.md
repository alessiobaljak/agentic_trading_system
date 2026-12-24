# Prova 167: la notte fra 1.500 azioni (risultati del periodo di sviluppo, 24/12/2026)

### Riepilogo
- Giorni comuni: 2.036, dal 28/11/2016 al 31/12/2024. Niente dati dal 2025.
- La lettura che decide è quella fra prezzi d'asta ufficiali. **La versione fissata prima (V2) non supera la definizione di «vincente»**: mesi in guadagno
  72,4 su 100 (ne servono 75). Giorni 60,3, nessun anno negativo, probabilità con lo sconto 1,00.
- **V4 (solo titoli dal 501 al 1.500) supera le quattro condizioni dello sviluppo** con costo zero sopra l'asta: giorni 60,3 (soglia 60), mesi 75,5
  (soglia 75). Margini minimi, non era la versione fissata, e senza interessi fa giorni 58,3 e mesi 73,5.
- **Con soli 0,02% in più per lato nessuna versione passa** e il guadagno oltre gli interessi va a circa zero o sotto (V1 +1,98%, tutte le altre negative).
  Il guadagno si azzera fra 0,4 e 2,5 punti base per lato.
- Non ho giudicato la credibilità.

### La prova come è scritta
`REGOLE.md` (citata): «come la 13 ma n = 1.500», sei versioni, «V0 fissata prima: V2», esame `prova_001/esame.py` con `n_versioni=6`. Aggiunta
`../prova_162/AGGIUNTA_ASTE.md`: decide la notte da asta di chiusura ad asta d'apertura, senza C_posizioni. Scala: una operazione a notte.
La verifica con la storia di git che le regole fossero salvate prima non è stata fatta: è bloccata per quest'area.

### Implementazione
`prova.py` (passi `a`, `b`, `c`, `notti`, `n2`, `v`), `scarica.py`, `test_prova167_regole.py` (5 test, passano, circa 1 s), `AMBIGUITA.md`.
Serie nette oltre gli interessi: `risultati/serie.csv` (asta) e `risultati/serie_barre.csv` (barre); il conto rende serie + colonna `contanti`.
Nessun salvataggio in git.

### Varianti provate
6 versioni e la 13 di riferimento, ognuna in 4 letture (asta, asta +0,02%, asta +0,05%, barre con C_posizioni), parte C (3 versioni × 4 capitali × 4
letture) e un controllo non versione. Registro: `varianti.csv` (77 righe).

### Risultati: asta (decide)
Percentuali; «oltre» = oltre gli interessi. Giorni, settimane, mesi sul conto con interessi.

| | annuo oltre | Sharpe | t robusto | discesa | giorni | settimane | mesi | giorno peggiore | giorni per recuperarlo | anni non positivi (oltre) | anni conto negativi | azzera (p.b./lato) | prob. con sconto |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| V1 50+50 | 12,80 | 1,61 | 4,07 | -9,5 | 57,1 | 63,8 | 70,4 | -4,85 | 99 | 2016 | 2016 | 2,45 | 0,99 |
| **V2 100+100 (fissata)** | 10,23 | 1,63 | 4,50 | -8,1 | 60,3 | 67,8 | 72,4 | -4,17 | 106 | nessuno | nessuno | 1,97 | 1,00 |
| V3 150+150 | 8,32 | 1,56 | 4,59 | -7,1 | 60,2 | 68,8 | 73,5 | -3,52 | 109 | 2016 | 2016 | 1,61 | 1,00 |
| V4 solo 501-1500 | 8,65 | 1,72 | 5,01 | -5,4 | 60,3 | 65,2 | 75,5 | -3,67 | 110 | nessuno | nessuno | 1,67 | 1,00 |
| V5 50 + SPY | 7,06 | 0,98 | 2,14 | -28,9 | 54,4 | 56,3 | 58,2 | -4,80 | 171 | 2022, 2023 | 2022 | 1,41 | 0,80 |
| V6 50 su 500 + SPY | 1,89 | 0,35 | 0,95 | -25,0 | 53,8 | 53,9 | 59,2 | -3,22 | 397 | 2018, 2019, 2022, 2023 | 2018, 2019, 2022 | 0,40 | 0,27 |
| 13 (riferimento) | 7,18 | 1,04 | 3,26 | -10,1 | 58,0 | 60,0 | 66,3 | -3,35 | 118 | 2019, 2023 | nessuno | 1,42 | 0,90 |

Il giorno peggiore è per tutte il 23/2/2021 (movimento vero: i titoli al rialzo, V2, fanno -8,9% di media nella notte, SPY -0,6%).
SPY sugli stessi giorni: Sharpe 0,73, 12,2% l'anno oltre gli interessi, discesa -33,8%. Il conto V2 rende 12,6% l'anno, V4 11,0%.
Beta contro lo SPY fra -0,03 e 0,05 (notte: fino a 0,14 in V6). V5 senza il prestito sullo SPY: 8,68% e Sharpe 1,19; V6: 3,43% e 0,61.

### Costi in più (seconda e terza lettura) e barre

| | asta +0,02%: annuo oltre / Sharpe / mesi | asta +0,05%: annuo oltre / Sharpe / mesi | barre + C_posizioni: annuo oltre / Sharpe / t / giorni / mesi |
|---|---|---|---|
| V1 | 1,98 / 0,29 / 54,1 | -12,33 / -1,67 / 27,6 | 15,18 / 1,88 / 4,54 / 57,7 / 70,4 |
| V2 | -0,34 / -0,03 / 49,0 | -14,33 / -2,51 / 20,4 | 11,83 / 1,88 / 4,95 / 60,7 / 73,5 |
| V3 | -2,07 / -0,38 / 49,0 | -15,81 / -3,28 / 14,3 | 9,38 / 1,76 / 4,98 / 61,0 / 78,6 |
| V4 | -1,76 / -0,34 / 49,0 | -15,55 / -3,42 / 16,3 | 9,72 / 1,93 / 5,49 / 60,9 / 77,6 |
| V5 | -3,20 / -0,42 / 37,8 | -16,79 / -2,51 / 21,4 | 10,30 / 1,39 / 2,89 / 55,3 / 61,2 |
| V6 | -7,88 / -1,38 / 29,6 | -20,82 / -3,98 / 14,3 | 3,80 / 0,67 / 1,72 / 55,3 / 59,2 |
| 13 | -3,10 / -0,42 / 40,8 | -16,70 / -2,60 / 16,3 | 8,13 / 1,17 / 3,52 / 57,8 / 68,4 |

Con le barre V3 (giorni 61,0, mesi 78,6) e V4 passerebbero, ma V3 ha tutti gli anni positivi solo lì.

### Costi del gruppo 501-1500
La parte A con le barre al minuto è stata sostituita dalle aste (non ho un C_posizioni del gruppo nuovo).

**Quanto la barra è migliore dell'asta sulle posizioni** (punti base per lato, positivo = la barra abbellisce):

| gruppo | entrata (chiusura) | uscita (apertura) | media assoluta apertura | posizioni con asta |
|---|---|---|---|---|
| 501-1500 (V2) | -0,01 | 0,84 | 7,0 | 99,9% |
| 501-1500 (V4) | 0,00 | 0,69 | 6,5 | 99,9% |
| 100 più scambiati (13) | -0,06 | 0,61 | 8,4 | 99,99% |
| altri dei 500 (13) | 0,00 | 0,70 | 7,4 | 99,9% |

**Mezzo scarto domanda-offerta** (campione, media / mediana in punti base): 501-1500 chiusura 6,1 / 3,8, apertura (9:31-9:36) 36,4 / 25,2; altri dei 500
3,1 / 1,9 e 16,8 / 12,9; primi 100 1,9 / 1,4 e 8,0 / 5,0 (49 casi). Un ordine d'asta non paga lo scarto, ma il guadagno si azzera a 2 punti base.

### Capitale e azioni intere (asta, costo zero sopra l'asta)

| capitale | V2 annuo oltre / Sharpe / mesi / investito lungo | V5 annuo oltre / Sharpe / mesi / investito | 13 annuo oltre / Sharpe / mesi / investito |
|---|---|---|---|
| 10.000 $ | 8,31 / 1,72 / 74,5 / 57% | 6,87 / 1,10 / 61,2 / 78% | 4,32 / 0,85 / 63,3 / 50% |
| 25.000 $ | 9,05 / 1,63 / 72,4 / 78% | 6,78 / 1,01 / 59,2 / 90% | 5,79 / 0,95 / 69,4 / 75% |
| 50.000 $ | 9,47 / 1,61 / 73,5 / 88% | 6,79 / 0,98 / 57,1 / 95% | 6,01 / 0,94 / 66,3 / 86% |
| 100.000 $ | 9,73 / 1,61 / 72,4 / 94% | 6,91 / 0,98 / 57,1 / 97% | 6,57 / 0,99 / 66,3 / 93% |

Posti saltati perché il titolo costa più della sua parte: V2 36% / 12% / 3% / 1%; 13 38% / 10% / 3% / 1%; V5 12% / 3% / 1% / 1%.
Con +0,02% per lato V2 fa 2,7% / 1,0% / 0,2% / -0,1% oltre gli interessi. Tutte le letture in `risultati/capitale.csv`.

### Variante migliore e vicine
V4 per Sharpe, t, discesa e mesi. V1, V2, V3 hanno Sharpe 1,56-1,63: il numero di titoli conta poco. V5 e V6 (lato corto SPY) sono molto peggiori:
il guadagno viene in buona parte dal lato corto di azioni singole.

### Verifiche
- La 13 ricalcolata coincide con `prova_013/risultati/serie_1.csv` sui 2.036 giorni (differenza massima 1e-16).
- Segnale e idoneità ricalcolati con i dati troncati al 15/6/2017, 16/3/2020, 31/10/2022, 28/6/2024: identici (`risultati/verifiche_troncamento.json`).
- Barre dei 500 riscaricate contro il file di prima: notti diverse oltre 1 punto base nel 2% dei casi (arrotondamenti), una sola oltre l'1%.
- Gambe senza prezzo d'asta (usata la barra): 0,1-0,3% per versione; SPY nessuna.
- Controllo del «5 $» sul prezzo non aggiustato (non è una versione): V2 9,02% e Sharpe 1,51 contro 10,23% e 1,63.

### Anomalie e possibili errori nei dati
1. **Notti oltre ±40%**: 157 casi nelle posizioni (`risultati/notti_oltre_40.csv`). Pesano molto: senza di esse V1 da 12,8% a 7,65% (Sharpe 1,61 a
   1,08), V2 da 10,23% a 7,11% (1,63 a 1,21), V3 8,32% a 6,32%, V4 8,65% a 5,99% (1,72 a 1,29), V5 da 7,06% a 1,9% (0,98 a 0,32), V6 1,89% a 1,39%,
   13 7,18% a 6,54%. Guardati uno per uno solo con dati Alpaca (prezzo non aggiustato, volume, operazioni societarie), senza una fonte indipendente.
2. **Due errori riconosciuti**: CNX 29/11/2017 (scorporo registrato come raggruppamento: -89% contro -14%) e BHVN 4/10/2022 (due società sotto lo stesso
   simbolo: -95% falso). Toglierli cambia al più 0,13 punti l'anno e 0,02 di Sharpe; V4 resta con mesi 75,5. Errori simili sotto il 40% non sono cercati.
3. **Simboli riusati o rinominati**: sotto il simbolo di oggi ci sono società di allora diverse dal nome in elenco (PARA, SI, MB, EXE): per esempio la
   PARA del 2024 a 2,76 $ non è Paramount, che quindi sotto quel simbolo manca.
4. **Sopravvivenza**: fra gli idonei la quota di titoli oggi non più attivi è 14% nel 2016-2018 ma 0,4% nel 2023-2024: l'elenco di Alpaca perde le uscite
   recenti (trappole 23 e 47).
5. **Corti non prestabili**: oggi non sono «facili da prendere in prestito» il 12,5% dei corti di V2 e il 14,1% di V4 (5,7% nella 13). Alpaca non li
   farebbe vendere; il prestito al 3% è probabilmente ottimista.
6. Nell'universo restano alcuni non-azioni (unità di società veicolo, note, privilegiate): la ricerca per nome ne segnala 33, compresi falsi allarmi.
7. L'ordine all'asta di chiusura va mandato prima delle 16:00 (le quote della parte C usano la chiusura stessa): non simulato.

### Varianti non previste che proporrei (non eseguite)
Solo titoli prestabili nel lato corto; entrata o uscita non all'asta (per misurare il prezzo vero) sul demo, per sapere se il costo è sotto 2 punti base.

### Domande aperte
- Il costo vero di un ordine piccolo all'asta è sotto 1-2 punti base per lato? Da questo dipende tutto, e il passato non lo dice.
- La V4 va aperta nel periodo chiuso anche se la versione fissata era la V2?

### Letture delle regole scelte
Tutte in `AMBIGUITA.md` (punti 1-15), scritte prima dei risultati.
