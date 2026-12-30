# Prova 236: il rimbalzo del Nasdaq (la 35) con la leva. Risultati (calcolo del 30 dicembre 2026, solo 2016-2024)

## Riepilogo
**La lettura non passa: la condizione 2 (due probabilità di battere lo SPY almeno 0,80) è fallita** (0.73 e 0.77). Le altre tre passano. Esame intero: passa.
Anni in perdita della A nel 2016-2024: nessuno, né col guadagno composto sopra lo zero né oltre gli interessi (e nessuno per la media usata dall'esame). Nel 2000-2015 invece ce ne sono. Il 2025-2026 non è stato calcolato.

| Condizione (A) | Numero | Esito |
|---|---|---|
| 1. Rende più dello SPY con discesa non peggiore | 21.7% contro 14.4%; discesa -26.0% contro -33.7% | passa |
| 2. Due probabilità almeno 0,80 | Sharpe sopra SPY 0.730; differenza con sconto 0.771 | **no** |
| 3. Segnale rimescolato, al massimo 5 su 100 | 1 su 100 (rendono più dello SPY 1, discesa non peggiore 37; annuo mediano 1.2%, massimo 16.6%) | passa |
| 4. Esame intero | 0 anni in perdita oltre gli interessi, t 3.30, probabilità 0.995 | passa |

## La prova come è scritta e scala di tempo
Da `REGOLE.md`: «QQQ: posizione della chiusura nella barra del giorno (prezzi grezzi) sotto 0,10 → comprato all'apertura del giorno dopo, venduto alla chiusura della seconda seduta dopo il segnale; nessuna nuova entrata mentre si è dentro.»
«A (fissata): quota 200% del conto. B: quota 150%.» Barre giornaliere. Conto di 10.000 $. Dichiarato nelle regole: la sessione principale aveva già visto una stima rapida e la 35 ha già visto il 2025-2026.

## Implementazione
`prova.py` (conto in dollari; segnale e calendario da `prova_035/prova.py`, non modificato). Letture e costi in `AMBIGUITA.md`, scritto prima dei rendimenti. Seme 236. Commit: non letto né scritto (vietato dall'incarico).
Lancio dalla radice: `PYTHONDONTWRITEBYTECODE=1 python3 -m stock.ricerca.prova_236.prova`. Unico dato scaricato: DTB3 1999-2005 da FRED in `dati/p236/` (28 KB, per il solo 2000-2015).
Controlli: parità 35 con la serie salvata 1.0e-16; motore del conto a quota 100% contro la stessa serie 3.2e-06 (limite 1e-5); dati tagliati a giugno 2020 non cambiano i rendimenti di prima (scarto 0e+00).

## Versioni provate
Due (A, B), più il controllo di parità; le letture accanto sono registrate a parte in `varianti.csv` e non sono versioni.

## Risultati
| Versione | Operazioni | Annuo composto | Discesa | 10.000 $ diventano | Sharpe oltre interessi | t | Prob. Sharpe sopra SPY | Prob. differenza con sconto | Esame |
|---|---|---|---|---|---|---|---|---|---|
| A (200%, fissata) | 207 | 21.7% | -26.0% | 58225 $ | 0.91 | 3.30 | 0.73 | 0.77 | esame intero: passa |
| B (150%) | 207 | 16.5% | -19.7% | 39411 $ | 0.89 | 3.20 | 0.70 | 0.50 | esame intero: passa |
| 35 a 100% (solo controllo di parità, costi della 35) | 207 | 11.0% | -13.2% | 25589 $ | 0.82 | - | - | - | - |
| SPY comprato e tenuto | - | 14.4% | -33.7% | 33525 $ | 0.73 | - | - | - | - |

Margine: minimo a chiusura 47.6% (A), nella seduta 44.7%; limite 30%, nessuna vendita forzata. Notti a debito: 207. Interessi pagati (A): 1489 $; dividendi incassati 111 $.
Peggiore operazione: A -19.1% (entrata 2020-03-13), B -14.3%. La 0,0043 $ per azione delle aste, non applicata, toglierebbe alla A circa 0.18 punti l'anno.

### Anno per anno (guadagno composto del conto)
| Anno | A | B | 35 a 100% | SPY | Interessi |
|---|---|---|---|---|---|
| 2016 | 3.9% | 3.3% | 0.4% | 12.0% | 0.3% |
| 2017 | 10.3% | 7.8% | 5.3% | 21.7% | 0.9% |
| 2018 | 16.0% | 12.3% | 8.5% | -4.6% | 1.9% |
| 2019 | 33.4% | 24.4% | 16.0% | 31.2% | 2.1% |
| 2020 | 25.8% | 20.3% | 14.3% | 18.3% | 0.4% |
| 2021 | 22.4% | 16.8% | 11.3% | 28.7% | 0.0% |
| 2022 | 33.1% | 25.8% | 17.9% | -18.2% | 2.0% |
| 2023 | 32.5% | 24.0% | 15.9% | 26.2% | 5.2% |
| 2024 | 20.9% | 15.7% | 10.6% | 24.9% | 5.1% |

## Variante migliore e sensibilità
La versione fissata è la A; la B ha discesa più piccola ma rende poco più dello SPY (16.5%) e ha probabilità più basse. La scelta resta la A (scritta prima).

| Lettura accanto | Vers. | Annuo | Discesa | t | Prob. Sharpe | Prob. differenza | Anni in perdita (esame / composto) | Esame |
|---|---|---|---|---|---|---|---|---|
| con interessi | A | 23.6% | -25.3% | 3.56 | 0.80 | 0.84 | 0 / 0 | passa |
| con interessi | B | 18.4% | -19.1% | 3.55 | 0.80 | 0.61 | 0 / 0 | passa |
| scarto 0,04 | A | 19.5% | -26.7% | 3.01 | 0.63 | 0.69 | 0 / 0 | passa |
| scarto 0,04 | B | 14.9% | -20.3% | 2.91 | 0.60 | 0.41 | 0 / 0 | no |
| scarto 0,05 | A | 18.4% | -27.0% | 2.86 | 0.57 | 0.64 | 0 / 0 | no |
| scarto 0,05 | B | 14.1% | -20.6% | 2.76 | 0.54 | 0.37 | 0 / 0 | no |
| entrata 0935 | A | 19.9% | -23.3% | 3.11 | 0.66 | 0.71 | 0 / 0 | passa |
| entrata 0935 | B | 15.2% | -17.7% | 3.01 | 0.63 | 0.42 | 0 / 0 | passa |

**Senza le 5 operazioni migliori**: A 12.9% l'anno (sotto lo SPY), discesa -28.8%, anni in perdita sopra zero: 2020, oltre gli interessi: 2020; B 10.1%. Tolte (A): 2020-02-28 17.8%, 2022-02-24 16.8%, 2020-03-23 14.8%, 2022-01-28 11.5%, 2018-12-26 10.9%.

**Crolli** (A):
* 2018-02: 4 notti a leva 2; mese del conto -6.2%, SPY -3.6%; operazioni: 2018-02-05 -1.0%, 2018-02-08 -5.7%, 2018-02-22 3.1%, 2018-02-28 -5.7%.
* 2020-03: 3 notti a leva 2; mese del conto 3.3%, SPY -12.5%; operazioni: 2020-02-28 17.8%, 2020-03-13 -19.1%, 2020-03-17 1.2%, 2020-03-23 14.8%.

**2000-2015, solo informazione** (stessi costi di oggi, 6,75% fisso):

| 2000-2015 | Annuo | Discesa | Anni in perdita sopra zero | Anni in perdita oltre interessi | Peggiore operazione |
|---|---|---|---|---|---|
| SPY | 4.0% | -55.2% | 2000, 2001, 2002, 2008 | 2000, 2001, 2002, 2008 | - |
| A | 7.5% | -49.9% | 2000, 2001, 2005, 2011, 2014 | 2000, 2001, 2005, 2006, 2011, 2014 | 2000-05-09 -19.9% |
| B | 6.7% | -37.8% | 2001, 2005, 2011, 2014 | 2000, 2001, 2005, 2006, 2011, 2014 | 2000-05-09 -14.9% |

## Anomalie e possibili errori
* Nessun errore trovato in motore o dati. Un'operazione con entrata il 31/12/2015 resta fuori dal conto del 2016 (il conto parte il 4/1/2016).
* Il controllo delle aree ha bloccato il primo comando che scriveva `AMBIGUITA.md` con percorso relativo (lo ha letto come file dell'area crypto): non è stato eseguito niente; rifatto con lo stesso strumento e il percorso assoluto, dentro `stock/`.
* Non verificato: che `REGOLE.md` sia salvato in git (l'incarico vieta di leggere la storia); che Alpaca accetti un acquisto frazionario al 200% all'apertura (potere d'acquisto, prezzo di esecuzione); i valori di 6,75%, tasse e margine (quelli del README, segnati «da ricontrollare»); l'esecuzione reale all'apertura e alla chiusura.

## Varianti non previste
Nessuna proposta: aggiungerne adesso, visto il risultato, sarebbe adattamento.

## Domande aperte
1. Le probabilità con gli interessi sui soldi fermi (accanto) superano 0,80 di poco (0.804 e 0.838): la regola scritta dice senza interessi, quindi non contano. Va bene così?
