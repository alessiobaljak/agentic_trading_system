# Prova 259: i sei giorni delle vendite di fine mese. Risultati (30 dicembre 2026)

## Riepilogo
**La versione fissata (V1) non passa. Esame intero: no** (t robusto 1,60 contro 3; un solo anno in perdita, il 2021). Non batte lo SPY: 13,8% l'anno contro 14,6%, discesa peggiore (-41,8% contro -33,7%). Dal 1° febbraio 2017 al 31 dicembre 2024, 1.992 sedute, 10.000 $ che diventano 27.753 $ (SPY 29.414 $). Il 2025 e il 2026 non sono stati guardati.

Con i giorni efficaci mai sopra i giorni veri: V1 t 1,54, probabilità 0,936, probabilità di battere lo SPY 0,324. L'esito non cambia. Gli anni in perdita contati col guadagno composto oltre gli interessi sono gli stessi dell'esame per tutte e tre le versioni.

## La prova come è scritta
Regole intere in `REGOLE.md`, letture in `AMBIGUITA.md`. Citazione: «V1 (fissata): fuori dalla finestra 100% SPY. Nella finestra SPY venduto, 100% lunghi i vicini e 100% venduti allo scoperto i lontani.» «Fino al 27 maggio 2024: rendimenti delle sedute da τ-9 a τ-4 [...] Dal 28 maggio 2024 [...] da τ-8 a τ-3.» Scala giornaliera.

## Implementazione
`prepara.py` (calendario, universo, gruppi, controlli), `aste.py`, `motore.py`, `prova.py`, `verifica.py`. Commit non letto (vietato dall'incarico). Con spese, prestito e debito a zero il motore coincide con un conto rifatto a parte (30.820,05 $ in entrambi).

## Varianti provate
Tre versioni scritte (V1, V2, V3), quattro righe di sola informazione (prestito zero e debito compensato, per V1 e V2) e il controllo rimescolato. Registro: `varianti.csv`.

## Risultati
| | Annuo | Totale | Discesa massima | Sharpe | Sharpe oltre interessi | 10.000 $ diventano |
|---|---|---|---|---|---|---|
| SPY | 14,62% | +194% | -33,7% | 0,83 | 0,71 | 29.414 $ |
| V1 (fissata) | 13,78% | +178% | -41,8% | 0,63 | 0,55 | 27.753 $ |
| V2 | 13,21% | +167% | -30,8% | 0,75 | 0,63 | 26.659 $ |
| V3 | 15,61% | +215% | -29,6% | 0,88 | 0,76 | 31.467 $ |
| V1 prestito zero (informazione) | 14,72% | +196% | -41,9% | 0,67 | | 29.606 $ |
| V2 prestito zero (informazione) | 13,66% | +175% | -30,8% | 0,77 | | 27.506 $ |
| V1 debito compensato (informazione) | 13,80% | +178% | -41,8% | 0,64 | | 27.777 $ |
| V2 debito compensato (informazione) | 14,28% | +187% | -30,8% | 0,80 | | 28.729 $ |

### La lettura scritta prima (V1)
| Condizione | Numero | Esito |
|---|---|---|
| 1. Più dello SPY con discesa non peggiore | 13,78% contro 14,62%; -41,8% contro -33,7% | no |
| 2a. Probabilità di Sharpe sopra lo SPY, almeno 0,80 | 0,317 (0,324 coi giorni veri) | no |
| 2b. Differenza con lo SPY, sconto per 3 versioni, almeno 0,80 | 0,420 | no |
| 3. Esame intero: al massimo un anno in perdita | uno (2021) | sì |
| 3. t robusto almeno 3 | 1,60 (1,54) | no |
| 3. Probabilità almeno 0,80 (con lo sconto) | 0,897 | sì |
| 4. Rimescolato: al massimo 5 giri su 100 | 79 su 1.000 (7,9 su 100) | no |

| Riportate | t robusto (giorni veri) | Con sconto | P batte SPY | P differenza | Anni in perdita | Esame intero |
|---|---|---|---|---|---|---|
| V2 | 1,97 (1,78) | 0,933 | 0,402 | 0,275 | 2018, 2022 | no |
| V3 | 2,46 (2,14) | 0,968 | 0,561 | 0,528 | 2018, 2022 | no |

V3 passa da sola la condizione 1 (15,6% contro 14,6%, discesa -29,6%), ma non è la versione fissata e fallisce le altre.

### Anno per anno (guadagno composto del conto)
| | 2017 (da feb) | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|
| V1 | 6,6 | 15,1 | 17,9 | 18,6 | -9,9 | 22,8 | 29,8 | 12,6 |
| V2 | 15,3 | -5,7 | 27,3 | 14,6 | 12,6 | -2,1 | 23,2 | 23,7 |
| V3 | 19,8 | -3,3 | 27,8 | 34,5 | 18,8 | -16,8 | 23,9 | 28,9 |
| SPY | 19,6 | -4,6 | 31,2 | 18,3 | 28,7 | -18,2 | 26,2 | 24,9 |
| Interessi sui contanti | 0,9 | 1,9 | 2,1 | 0,4 | 0,1 | 2,0 | 5,2 | 5,1 |

### La gamba vicini meno lontani da sola (lorda)
* Nella finestra (570 sedute): +3,4 centesimi di punto al giorno, 8,6% l'anno, t 0,34.
* Fuori (1.422 sedute): +0,04 centesimi di punto al giorno, 0,1% l'anno, t 0,01.
* Somme per anno nella finestra: 2017 -4,1; 2018 +3,1; 2019 -3,6; 2020 -3,6; 2021 -23,2; 2022 +50,3; 2023 -1,5; 2024 +1,8 (punti). Senza il 2022 la gamba nella finestra è negativa.
* Lo SPY nella finestra ha reso in media -1,7 centesimi di punto al giorno, fuori +9,2.

### I giorni peggiori della V1
| Giorno | V1 | SPY | Dentro la finestra |
|---|---|---|---|
| 18/5/2020 | -11,9% | +3,1% | sì |
| 16/3/2020 | -10,9% | -10,9% | no |
| 23/6/2022 | -10,5% | +1,0% | sì |
| 24/3/2020 | -10,4% | +9,1% | sì |
| 12/3/2020 | -9,6% | -9,6% | no |
| 20/7/2022 | -9,1% | +0,6% | sì |
| 23/11/2020 | -8,3% | +0,6% | sì |

Aprile 2020: V1 +5,2%, SPY +12,7%. Novembre 2020: V1 -6,0%, SPY +10,9%. Gennaio 2021: V1 -1,1%, SPY -1,0% (la finestra cade prima del balzo dei titoli caduti di fine mese).

### Spese, quote intere, margine (V1)
* Spese di scambio e tasse 724 $, prestito 1.132 $, interessi sul debito 29 $ in otto anni.
* Corti non aperti: 13 su 2.850 nel percorso vero; 39 con il conto fermo a 10.000 $ (25 mesi, al massimo 3 in un mese). Esposizione corta media 94,5% per l'arrotondamento. V2: 74 nel percorso, 238 a conto fermo, esposizione 45,1% su 50%.
* Titoli scelti e non aperti perché senza barra: 21 (acquisiti fra il segnale e l'entrata).
* Aste: 11.324 esecuzioni all'asta, 8 alla chiusura giornaliera.
* Margine: nessuna chiusura forzata, minimo 1,33 volte il richiesto.

## Variante migliore e sensibilità
Per numeri la V3 (senza corti). Le vicine non la confermano come effetto del segnale: la gamba da sola ha t 0,34 e V1 e V2, che usano anche i lontani, restano sotto lo SPY. Nessuna passa l'esame.

## Anomalie e possibili errori di dati
**Bloccanti:** nessuno.

**Alti:**
1. «Tre serie di prezzi hanno uno scorporo non corretto: IAC 1/7/2020 (-67%, mentre la stessa società sotto PPLI fa +4%), TNL 1/6/2018 (-55%), UA 8/4/2016 (-49%). La nota in `rettifiche.py` "con IAC è corretta" non vale per le serie di `dati/p249`. Toccano 12 posti su 2.850 nei lontani; quei posti hanno contribuito in tutto -0,17 punti del conto in otto anni. Non corrette. La mia regola chiede di fermarmi su un probabile errore dei dati: ho proseguito con i dati ufficiali così come sono, è una scelta da conoscere.»
2. «Il prestito è al 3% per tutti i lontani, ma molti sono nomi spesso difficili da prestare (CVNA, UPST, GME, AMC) e sul passato non si sa quali si potevano vendere: V1 e V2 sono probabilmente ottimiste.»
3. «I lunghi a frazioni probabilmente non entrano nell'asta di chiusura su Alpaca (gli ordini a frazioni valgono solo per la giornata): non verificato. Con lunghi a mercato allo 0,02% per lato la V1 perderebbe circa 0,5 punti l'anno in più (conto a mano, non calcolato).»

**Medi:** il legame con la SEC lascia fuori alcune società americane poi acquisite (per esempio AET, CBS): quante in tutto non è stato contato. Le estere senza moduli degli amministratori sono fuori.

**Non verificato:** che le regole fossero salvate in git prima del calcolo; la prestabilità storica; le aste con ordini veri.

## Varianti non previste che proporrei (non eseguite)
Nessuna. La gamba nella finestra non si distingue da zero e cambiare gruppi o giorni ora sarebbe adattamento.

## Domande aperte
1. «Le tre serie con lo scorporo non corretto vanno aggiunte a `rettifiche.py`? È codice comune, lo decide la sessione principale.»

## Letture scelte
Tutte in `AMBIGUITA.md` (punti 1-27). Le principali: maggio 2024 con la regola nuova; quantità decise sulla chiusura del giorno prima; fondi e quote esclusi con un elenco a mano; rimescolato sulle chiusure giornaliere con le spese d'asta.
