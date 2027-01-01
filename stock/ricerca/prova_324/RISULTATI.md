# Prova 324: risultati (solo 2016-2024)

## Riepilogo
**Non passa.** Versione fissata V1: 5.704% l'anno contro 14.41% dello SPY degli stessi giorni (discesa -17.8% contro -33.72%). **Esame intero: no** (t robusto 1.33; anni in perdita 2017, 2018, 2020, 2024).
Il segnale batte i titoli presi a caso, ma rende molto meno dello SPY: la gamba venduta è piccola (in media 15% del conto).

| condizione della lettura (V1) | numero | esito |
|---|---|---|
| 1. più dello SPY con discesa non peggiore | 5.704% contro 14.41%; -17.8% contro -33.72% | no |
| 2a. Sharpe sopra quello dello SPY, almeno 0,80 | 0.244 | no |
| 2b. differenza con lo SPY con sconto, almeno 0,80 | 0.05 | no |
| 3. rimescolato: il criterio passa al massimo 5 su 100 | 0 su 100 | sì |
| 4. nessun anno in perdita oltre i contanti | 4 anni | no |
| 4. t robusto da 3 | 1.33 | no |
| 4. probabilità con sconto da 0,80 | 0.848 | sì |

## La prova come è scritta
`REGOLE.md` (congelata). Letture scelte prima dei rendimenti: `AMBIGUITA.md`.

## Implementazione
`scarica.py` (SEC), `comune.py` (filtri sui prezzi), `eventi.py` (copertine, azioni, conteggi), `prezzi.py` (aste e minimi Alpaca), `conto.py` (conto, esame, rimescolato). Dati in `../dati/p324/` (23 MB). Nessun salvataggio in git fatto da me. Seme 324.

## Versioni provate
Tre: V1 (fissata), V2, V3. Registro `varianti.csv` (12 righe: due giri identici, vedi anomalie).

## Conteggi prima dei rendimenti
| anno | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|
| fascicoli trovati | 875 | 934 | 819 | 750 | 826 | 1404 | 1071 | 973 | 1090 |
| con EFFECT (società dei candidati con prezzi) | 357 | 492 | 434 | 401 | 556 | 841 | 624 | 698 | 811 |
| dopo i filtri di prezzo | 101 | 141 | 120 | 103 | 167 | 388 | 192 | 124 | 148 |
| quota con numero leggibile | 1.0 | 0.989 | 0.968 | 0.98 | 1.0 | 0.985 | 0.976 | 0.987 | 1.0 |
| eventi (V2) | 52 | 87 | 59 | 47 | 86 | 180 | 111 | 67 | 95 |
| eventi V1 e V3 | 29 | 55 | 27 | 20 | 48 | 74 | 63 | 47 | 62 |

Fascicoli con EFFECT: 5595 (5214 nel 2016-2024). Scartati: senza prezzi 844, meno di 126 sedute 471, meno di 20 sedute 20, sotto 3 $ 1701, scambi sotto 1 milione 694. Restano 1484 copertine.
Scarti sulla copertina: {'senza_selling_holders': 160, 'senza_not_receive': 359, 'azioni_non_leggibili': 11, 'non_azioni_ordinarie': 83, 'we_are_offering': 23, 'veicolo': 5}. Dopo «uno ogni 63 sedute»: da 843 a 784. Senza numero di azioni in circolazione: 67 (fuori da V1 e V3). Posizioni non apribili con 10.000 $ per le quote intere: 0.
Controllo a mano di 30 copertine: 3 rivendite non tipiche, 2 miste (limite 6): si è andati avanti.

## Risultati per versione
| versione | operazioni | annuo % | SPY annuo % | discesa % | SPY discesa % | Sharpe (252) | SPY Sharpe | spese totali $ (prestito, tasse, scarto) | corto medio |
|---|---|---|---|---|---|---|---|---|---|
| V1 | 400 | 5.704 | 14.41 | -17.8 | -33.72 | 0.712 | 0.844 | 540, 314, 359 | 15% |
| V2 | 738 | 4.429 | 14.41 | -25.45 | -33.72 | 0.447 | 0.844 | 878, 478, 578 | 28% |
| V3 | 388 | 6.398 | 14.41 | -33.97 | -33.72 | 0.447 | 0.844 | 1690, 495, 463 | 46% |

| versione | t robusto (giorni veri) | prob. con sconto (oltre i contanti) | prob. Sharpe sopra SPY (giorni veri) | prob. differenza con SPY, con sconto | anni in perdita (somma) | anni in perdita (composto) | esame |
|---|---|---|---|---|---|---|---|
| V1 | 1.33 (1.33) | 0.848 | 0.244 (0.244) | 0.05 | 2017, 2018, 2020, 2024 | 2017, 2018, 2020, 2024 | no |
| V2 | 0.75 (0.75) | 0.69 | 0.1 (0.1) | 0.046 | 2017, 2018, 2020, 2024 | 2017, 2018, 2020, 2024 | no |
| V3 | 1.09 (1.0) | 0.763 | 0.098 (0.119) | 0.127 | 2017, 2019, 2024 | 2017, 2019, 2020, 2021, 2024 | no |

## Risultati per anno
| anno | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|
| V1 % | 2.33 | -1.07 | 1.26 | 5.0 | -0.57 | 5.54 | 33.42 | 20.8 | -9.58 |
| V2 % | 1.11 | -3.69 | -3.45 | 3.88 | -10.72 | 3.73 | 54.24 | 17.47 | -9.93 |
| V3 % | 11.04 | -7.25 | 7.59 | 0.5 | 0.07 | -0.62 | 51.21 | 29.43 | -19.46 |
| V1 oltre contanti | 2.02 | -2.0 | -0.68 | 2.92 | -0.93 | 5.49 | 31.39 | 15.64 | -14.68 |
| V2 oltre contanti | 0.79 | -4.62 | -5.4 | 1.8 | -11.08 | 3.68 | 52.21 | 12.32 | -15.03 |
| V3 oltre contanti | 10.73 | -8.19 | 5.65 | -1.58 | -0.29 | -0.67 | 49.18 | 24.27 | -24.55 |
| SPY % | 12.0 | 21.71 | -4.57 | 31.22 | 18.33 | 28.73 | -18.18 | 26.18 | 24.89 |
| V1 operazioni | 28 | 54 | 25 | 19 | 44 | 72 | 61 | 42 | 55 |
| V2 operazioni | 51 | 86 | 54 | 46 | 80 | 164 | 108 | 61 | 88 |
| V3 operazioni | 28 | 54 | 25 | 19 | 44 | 66 | 56 | 42 | 54 |

## Sensibilità alle versioni vicine
Senza soglia (V2) rende meno e scende di più; con 63 sedute (V3) rende di più ma scende quanto lo SPY. Nessuna passa.
| informazione (non sono versioni) | operazioni | annuo % | discesa % | criterio |
|---|---|---|---|---|
| prestito 0 | 400 | 6.23 | -17.58 | no |
| prestito 15% | 400 | 3.73 | -18.69 | no |
| solo facili oggi | 190 | 1.044 | -8.89 | no |
| barre invece delle aste | 400 | 5.771 | -17.85 | no |
| V2 prestito 0 | 738 | 5.366 | -24.44 | no |
| V2 prestito 15% | 738 | 0.768 | -34.4 | no |
| V2 solo facili oggi | 349 | -1.688 | -25.1 | no |
| V3 prestito 0 | 388 | 7.932 | -33.0 | no |
| V3 prestito 15% | 388 | 0.542 | -44.19 | no |
| V3 solo facili oggi | 190 | 0.584 | -28.12 | no |

Con i soli titoli oggi facili da prestare la V1 scende a 1.044% l'anno (scelta fatta col segno di oggi, quindi distorta): l'esito non cambia, ma gran parte del guadagno viene da titoli che nella realtà forse non si potevano vendere.

## Anomalie e possibili errori
1. **Alto (per la lettura del risultato):** la V1 con i soli facili rende 1.044% contro 5.704%.
2. Medio: 46 eventi su 784 hanno azioni offerte oltre il 100% di quelle in circolazione e 123 oltre il 50% (numero in circolazione vecchio dopo fusioni, o letture sbagliate). Incide su chi entra in V1 e V3.
3. Medio: la lettura del numero di azioni sbaglia a volte riga (1 caso su 30: Ondas). Nel campione restano linee di capitale (Lincoln Park, YA II), che non sono collocamenti privati.
4. Basso: 15 entrate senza asta (apertura della barra); 260 prezzi d'asta di giornate qualsiasi a oltre il 10% dalla barra, sostituiti con la barra; 12 eventi senza minimi (regola 201 sulle chiusure).
5. Errore mio corretto: il primo giro si è fermato nel rimescolato (una posizione ridotta a zero quote dal ribilanciamento dava un valore indefinito). Corretto `conto.py` e rifatto tutto: i numeri veri sono identici.
6. Gli interessi sui contanti sono una parte grande del guadagno (V1: 2216 $ su 6460 $).
7. Titoli a caso: prezzi dalle barre (la V1 con le barre fa 5.771%, quasi uguale). Rendimento mediano dei 100 giri 0,73% l'anno.
8. La ricerca della SEC copre solo chi ha scritto la frase; le società senza prezzi nei file (844 fascicoli) non sono provate.

## Versioni non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
Nessuna.

## Non verificato
La finestra del numero dello studio (3,2%); quali titoli fossero davvero prestabili allora; tutte le copertine fuori dal campione di 30; nessuna revisione indipendente.

## Letture delle regole scelte da me
Tutte in `AMBIGUITA.md` (20 voci più i costi).
