# Risultati della prova 370: le monete col volume che si sveglia, contro il Bitcoin

## Riepilogo
**Nessuna versione passa l'esame.** La principale (A) è in guadagno sul 2021-2024 ma perde nel 2023 e ha il t robusto sotto 3. B e C non passano. Il 2025-2026 non è stato letto.

| versione | netto positivo | ogni anno positivo (anni negativi) | t robusto (da 3) | probabilità non fortuna (da 0,80) | esito |
|---|---|---|---|---|---|
| A | sì | no (2023) | 1,99 | 0,985 | non passa |
| B | sì | no (2022, 2023, 2024) | 0,90 | 0,817 | non passa |
| C | sì | no (2022, 2024) | 0,37 | 0,645 | non passa |

## La prova come è scritta
File `research/programma7/TRECENTOSETTANTESIMA.md`, con i nove punti chiusi prima del calcolo (commit 00ef414b). Nessun cambio alle regole.

## Implementazione
- `research/programma7/trecentosettantesima.py`: segnale, conto giorno per giorno (funding regolamento per regolamento, minimi e passi, copertura), esame, entrata alle 01:00, controllo a caso, registro.
- `research/programma7/trecentosettantesima_controlli.py`: anni 2018-2020 a pronti, conteggi in altre letture, A rifatta senza il motore.
- `research/programma7/risultati_trecentosettantesima/`: `risultati.json`, `controlli.json`, `settimane_`, `giorni_`, `operazioni_` per versione, `pronti_2018_2020_`.
- Dati letti con `research/src/lettori.py`, tagliati al 31 dicembre 2024. Commit di partenza 00ef414b; programmi non salvati in git. Seme 370.
- Prova contro lo sguardo nel futuro: il segnale rifatto con il pannello tagliato alla domenica è identico in tutti i lunedì.

## Versioni provate
Tre, quelle dichiarate. Registro `research/trials/trecentosettantesima.csv`: sei righe, perché il programma è girato due volte (la seconda ha solo aggiunto i contatori sullo scoperto e sulle aperture saltate; numeri identici).
- A: si tiene una settimana. - B: ogni gruppo 4 settimane. - C: come A senza il quinto di rendimento più alto.

## Risultati 2021-2024
| voce | A | B | C |
|---|---|---|---|
| conto composto | +245,6% | +38,6% | +4,4% |
| somma dei giorni | +162,9% | +44,4% | +11,2% |
| lordo (somma) | +170,0% | +46,4% | +19,8% |
| spese (somma) | +10,6% | +3,2% | +5,2% |
| funding pagato (somma; negativo = incassato) | -3,5% | -1,2% | +3,5% |
| lato comprato, netto | +207,7% | +75,8% | +9,0% |
| copertura in Bitcoin, netto | -44,8% | -31,4% | +2,1% |
| discesa più grande | -44,7% | -36,5% | -29,2% |
| discesa ai prezzi peggiori | -47,6% | -40,3% | -32,1% |
| Sharpe su 365 giorni | 0,86 | 0,45 | 0,15 |
| Sharpe su 52 settimane | 1,11 | 0,47 | 0,15 |
| senza i 5 giorni migliori | +34,3% | -5,4% | -22,6% |
| senza la settimana migliore | +175,0% | +24,7% | -5,9% |
| operazioni | 1332 | 978 | 561 |
| costo medio per ordine | 0,068% | 0,067% | 0,067% |
| conto con ordini alle 01:00 (composto) | +246,5% | +41,4% | +7,7% |

### Per anno (giorni veri; tra parentesi il valore dell'esame, media settimanale per 52)
**Versione A**
| anno | netto | lordo | spese | funding | comprate | Bitcoin | discesa | entrate / chiuse | giorni medi | vinte | vincita / perdita media (USDT) | peggiore (USDT) | uscite |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2021 | +197,2% (+119,1%) | +126,8% | +2,6% | +5,6% | +118,0% | +0,5% | -16,1% | 412 / 412 | 9,3 | 46,1% | 21,5 / -9,5 | -71 | lunedi 412 |
| 2022 | +21,7% (+23,9%) | +40,8% | +2,8% | -5,3% | +1,0% | +42,3% | -35,5% | 275 / 275 | 8,4 | 39,3% | 33,7 / -17,9 | -157 | lunedi 272, sparita 3 |
| 2023 | -13,1% (-11,5%) | -11,4% | +2,8% | -2,7% | +25,8% | -37,2% | -34,7% | 356 / 345 | 9,0 | 44,6% | 14,6 / -15,1 | -133 | lunedi 345 |
| 2024 | +9,9% (+13,0%) | +13,8% | +2,5% | -1,2% | +62,9% | -50,4% | -20,4% | 289 / 300 | 9,4 | 38,3% | 25,8 / -13,5 | -51 | lunedi 299, sparita 1 |

**Versione B**
| anno | netto | lordo | spese | funding | comprate | Bitcoin | discesa | entrate / chiuse | giorni medi | vinte | vincita / perdita media (USDT) | peggiore (USDT) | uscite |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2021 | +85,9% (+66,8%) | +73,4% | +0,8% | +5,8% | +77,3% | -10,5% | -14,1% | 273 / 260 | 38,2 | 51,9% | 9,4 / -3,9 | -28 | lunedi 259, sparita 1 |
| 2022 | -5,4% (-4,1%) | -5,3% | +0,8% | -4,2% | -29,1% | +27,2% | -19,3% | 214 / 221 | 33,8 | 34,4% | 9,4 / -5,1 | -30 | lunedi 218, sparita 3 |
| 2023 | -8,1% (-7,0%) | -8,3% | +0,8% | -2,2% | +20,5% | -27,4% | -27,3% | 275 / 245 | 34,1 | 28,6% | 5,9 / -4,0 | -32 | lunedi 245 |
| 2024 | -14,3% (-12,8%) | -13,4% | +0,7% | -0,6% | +7,2% | -20,7% | -22,2% | 216 / 252 | 35,8 | 30,2% | 7,4 / -3,7 | -19 | lunedi 250, sparita 2 |

**Versione C**
| anno | netto | lordo | spese | funding | comprate | Bitcoin | discesa | entrate / chiuse | giorni medi | vinte | vincita / perdita media (USDT) | peggiore (USDT) | uscite |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2021 | +14,0% (+16,4%) | +22,6% | +1,7% | +4,0% | +12,7% | +4,3% | -16,1% | 199 / 199 | 7,8 | 41,2% | 9,7 / -5,6 | -41 | lunedi 199 |
| 2022 | -5,5% (-5,2%) | -5,6% | +0,6% | -1,2% | -27,3% | +22,2% | -12,8% | 63 / 63 | 8,0 | 30,2% | 6,7 / -4,3 | -18 | lunedi 61, sparita 2 |
| 2023 | +21,1% (+19,9%) | +21,9% | +1,6% | +0,2% | +32,3% | -12,2% | -6,7% | 163 / 163 | 7,9 | 50,9% | 5,4 / -2,8 | -10 | lunedi 163 |
| 2024 | -19,9% (-20,5%) | -19,1% | +1,3% | +0,5% | -8,7% | -12,2% | -29,2% | 136 / 136 | 8,8 | 37,5% | 4,5 / -5,7 | -30 | lunedi 136 |

Giorni 1-3 gennaio 2021 e 30-31 dicembre 2024, fuori dall'esame: A +0,0%, B -0,0%, C +0,0%.

## Controlli scritti prima (informano)
### A caso (200 estrazioni, fra le ammesse senza Bitcoin, stesso numero di posizioni)
| versione | composto vero | mediana a caso | 95° percentile | estrazioni peggiori del vero (composto) | (Sharpe) |
|---|---|---|---|---|---|
| A | +245,6% | +89,2% | +170,6% | 99,5% | 98,0% |
| B | +38,6% | +22,0% | +50,6% | 83,0% | 82,5% |
| C | +4,4% | +43,5% | +101,7% | 2,0% | 2,0% |

Le estrazioni si rifanno ogni settimana da capo: scambiano più della strategia quando questa tiene la stessa moneta, quindi pagano un po' più di spese.

Lato comprato, copertura e cinque giorni migliori: nella tabella sopra.

### Anni 2018-2020 a pronti (informa; il lato venduto a pronti non si poteva fare)
Dal 2018-01-01 al 27 dicembre 2020, 0,15% per lato, senza funding.
| versione | 2018 | 2019 | 2020 | composto | discesa |
|---|---|---|---|---|---|
| A | +10,6% | -30,6% | +33,3% | +2,3% | -49,6% |
| B | -17,2% | -25,2% | +25,9% | -22,0% | -46,2% |
| C | +27,6% | -5,7% | +26,9% | +52,8% | -23,7% |

## Sensibilità alle versioni vicine
Solo il confronto fra le tre versioni: tenere 4 settimane (B) o togliere le monete già salite (C) dà molto meno di A. I valori vicini dei numeri scelti li prova il revisore.

## Anomalie e possibili errori
- **Casi contati diversi dalle regole.** A: settimane con almeno 5 monete 40 / 38 / 40 / 33 (scritte 39 / 37 / 33 / 32); monete-settimana 695 / 396 / 558 / 538 (scritte 691 / 382 / 541 / 516). I numeri scritti tornano esattamente contando i 70 giorni dopo aver preso le 100 e il Bitcoin fra le monete (39/37/33/32 e 691/382/541/516): la differenza viene dai punti 1 e 2 chiusi dopo.
- C, settimane con almeno 5 monete: 20 / 7 / 19 / 15. C resta in contanti in gran parte delle settimane.
- A rifatta senza il motore (niente passi e minimi, funding approssimato): somma +142,9% contro +144,5%, correlazione 0,9995, scarto settimanale massimo 0,9%.
- Peso di una moneta: il tetto del 10% vale agli ordini; dentro la settimana può salire con il prezzo. Il massimo in A è 43% del conto l'8 giugno 2022 (UNFIUSDT, operazione chiusa con +429 USDT su un conto partito da 1.000).
- Scoperto dopo gli ordini del lunedì (comprate meno Bitcoin venduto, sul conto), media / massimo: A +0,6% / 3,4%; B +1,5% / 6,1%; C +0,5% / 7,6%.
- Ordini sotto il minimo saltati (di cui aperture): A 58 (0); B 2389 (155); C 40 (0). In B le quote sono piccole: il conto di B è frenato dai minimi (155 aperture saltate, 978 operazioni fatte).
- Monete sparite: A 4, B 6, C 2. Giorni con funding stimato tenuti: A 1, B 1. Monete senza file: nessuna.
- Liquidazione non simulata; esposizione 100% agli ordini, senza leva.
- Nel repository risultano modificati `research/programma6/buchi_archivio.json`, `scarico_giorni.json`, `tipi_contratto.json` (ore 06:18-06:21 UTC, prima del primo calcolo di questa prova): non li ha scritti questo lavoro.

## Versioni non previste che proporrei
Nessuna.

## Domande aperte
Nessuna.

## Letture delle regole scelte nel programma
- Moneta sparita: chiusa alla chiusura dell'ultimo giorno con scambi. Moneta ferma il lunedì e non più scelta: esce alla prima apertura con scambi.
- Il conto di un'operazione prende la parte di Bitcoin (guadagno, spese, funding) in proporzione al valore.
- Funding che manca: tre regolamenti allo 0,05% a sfavore sul giorno.
- Conto con ordini alle 01:00: tutti gli ordini del lunedì (entrate, uscite, ritocchi, Bitcoin) al prezzo delle 01:00.
- Controllo a caso: seme (370, versione, numero dell'estrazione); in B si estrae gruppo per gruppo.
- 2018-2020: chiusura finale alla chiusura del 27 dicembre 2020; minimi e passi di oggi; il Bitcoin conta fra le 20 monete ammesse per partire.

## Non verificato
La discesa al minuto (serve solo per una versione che passa). Il conto severo (non è fra i controlli scritti). La copia indipendente rifà solo A. Nessuna revisione.

## Fatti per la scheda
- Su un conto da 1.000 USDT una quota sotto i 20 USDT non apre Ether, BCH, LTC, ETC e LINK, e un ritocco sotto il minimo della moneta (5, 20 o 50 USDT) non parte.
