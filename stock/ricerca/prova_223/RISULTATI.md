# Prova 223: l'oro di notte

## Riepilogo
**Non passa.** La versione fissata (A) cade sui punti 1, 2 e 4; passa solo il punto 3. **Esame intero: no** (A in perdita oltre i contanti nel 2021 e 2022, al massimo 1; t robusto 2,37 sotto 3; probabilità 0,78 sotto 0,80). Il 2025-2026 non si apre.

## La prova come è scritta (citata) e scala di tempo
Scala: aste giornaliere di chiusura e apertura; per C barre al minuto. Periodo 2016-2024.

## Operazioni
Calendario fisso, nessun segnale da stimare. Compro GLD all'asta di chiusura («cls») e vendo all'asta d'apertura del giorno dopo («opg»). Conto 10.000 $.
Spese (`stock/README.md`): aste senza scarto, 0,0043 $ per azione per lato, tassa SEC e FINRA sulle vendite; debito 6,75% su 360 oltre il 100%, per ogni notte di calendario;
commissione di GLD già dentro il prezzo; contanti di giorno senza interessi (l'esame li sottrae comunque: scelta prudente).

## Versioni (3, fissata la A)
* **A (fissata)**: notte, quota 1,0.
* B: notte, quota 2,0 (quella che può arrivare al rendimento dello SPY).
* C: A più il giorno venduto allo scoperto a quota 1,0: entrata alla barra delle 09:31, ricopertura alle 15:50, 0,02% per lato; prestito 0 in giornata.

## Lettura (scritta prima)
1. Criterio del proprietario: annuo composto più dello SPY degli stessi giorni (2016-2024) con discesa massima non peggiore.
2. Probabilità di battere lo SPY almeno 0,80, tutti e due i numeri (`README.md`, `prova_001/esame.py`; serie differenza con lo sconto per le 3 versioni).
3. Segnale rimescolato: 100 giri (semi 0-99) in cui ogni giorno si tiene a caso la notte o la seduta (stesse spese); il criterio 1 passa al massimo in 5 e la media
   della notte vera deve stare sopra il 95% dei giri (controlla che il guadagno non sia solo l'oro che è salito).
4. Esame intero con `giudizio.py`, `contanti=`, `sharpe_versioni=` delle 3 versioni, `n_versioni=3`: al massimo un anno in perdita, t robusto ≥ 3, probabilità ≥ 0,80.

**2025-2026** (solo dopo PASS del revisore): stesso codice, versione A; rende più dello SPY con discesa non peggiore.
**La fa fallire**: uno dei quattro punti. Fuori dal voto: GLD comprato e tenuto sugli stessi giorni.


## Implementazione
`dati.py` (scarico e controlli), `prova.py` (calcolo). Serie, rimescolati e numeri completi in `risultati/`; dati in `stock/ricerca/dati/p223/`. Salvataggio in git non letto né fatto (vietato dall'incarico); l'impronta del codice è in `varianti.csv`. Semi: 0-99.

## Varianti provate
3 (A, B, C), più 200 giri di controllo (100 per A, 100 per B), che non sono versioni. Registro `varianti.csv`: le prime tre righe «non calcolata» sono della prima fermata sui controlli dei dati.

## Risultati
| versione | annuo | discesa più grande | Sharpe sopra i contanti | finale da 10.000 $ | operazioni d'ordine |
|---|---|---|---|---|---|
| A | 8,7% | -17,0% | 0,67 | 21226 $ | 4526 |
| B | 9,3% | -40,3% | 0,43 | 22156 $ | 4526 |
| C | -2,5% | -41,9% | -0,25 | 7982 $ | 9052 |
| SPY | 14,6% | -33,7% | 0,74 | 34001 $ | - |

| punto | A | B | C |
|---|---|---|---|
| 1. annuo sopra lo SPY e discesa non peggiore | no | no | no |
| 2. probabilità di battere lo SPY, due numeri (soglia 0,80) | no: 0,390 e 0,044 | no: 0,135 e 0,106 | no: 0,000 e 0,001 |
| 3. rimescolato: giri che passano il punto 1 (max 5); giri sotto (min 95) | sì: 0; 100 | sì: 0; 97 | non definito |
| 4. esame intero: t robusto; probabilità | no: 2,37; 0,78 | no: 1,54; 0,53 | no: -0,89; 0,02 |

Rimescolato di A: media per giorno di A 3,54 punti base contro 1,25 di media dei giri (massimo 3,20).

Rendimento per anno:

| anno | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|
| A | 16,2% | 1,3% | 2,0% | 10,3% | 28,8% | -0,6% | -7,8% | 8,2% | 25,4% |
| B | 24,1% | -4,7% | -3,3% | 13,0% | 51,9% | -8,9% | -21,5% | 8,7% | 45,3% |
| C | 15,2% | -15,1% | -0,9% | -4,6% | 15,2% | -7,6% | -22,1% | -5,8% | 10,6% |
| SPY | 13,6% | 21,7% | -4,6% | 31,2% | 18,3% | 28,7% | -18,2% | 26,2% | 24,9% |
| GLD tenuto | 6,5% | 12,8% | -1,9% | 17,8% | 24,8% | -4,1% | -0,8% | 12,7% | 26,6% |

Serie differenza (meno SPY): Sharpe -0,31 (A), -0,15 (B), -0,75 (C).

**Costi.** Notte: circa 0,8 punti base a operazione (circa 2 punti l'anno). Ricalcolo separato dai prezzi d'asta, senza spese: notte 11,0% l'anno, seduta -1,0%. B paga 8874 $ di interessi sul debito in 9 anni. C: il giorno venduto rende in media -4,15 punti base al giorno.
**Margine** (conto diviso margine richiesto, minimo): A 4,00, B 1,92, C 3,04; nessuna chiusura forzata.
**Fuori dal voto.** GLD comprato e tenuto: 10,0% l'anno, discesa -22,0%. Solo il giorno venduto: -10,2% l'anno, discesa -63,4%.
**Versione C e conti piccoli** (solo riportato): la regola americana sui conti sotto i 25.000 $ che comprano e vendono in giornata potrebbe impedirla con 10.000 $. Non verificato se è ancora in vigore.

## Variante migliore e sensibilità
A ha lo Sharpe più alto. B (quota doppia) aggiunge 0,52 punti l'anno e più che raddoppia la discesa; nessuna delle tre raggiunge lo SPY.

## Anomalie e possibili errori dei dati
- 12/8/2016: apertura di Yahoo lontana dell'1,1% dall'asta di Alpaca (vale Alpaca, «Aggiunta sui dati»).
- 16/3/2020: in C vendita alle 09:45 (sospensione degli scambi).
- 2 aste di chiusura mancanti: usata la barra giornaliera.

## Varianti non previste che proporrei (non eseguite)
Nessuna.

## Non verificato
Costi e margini che `stock/README.md` segna «da ricontrollare»; esecuzione vera degli ordini d'asta; regole salvate in git; nessuna revisione indipendente.

## Domande aperte
Nessuna.

## Letture scelte
Tutte in `AMBIGUITA.md` (12 letture, costi, controlli, ripresa). Le principali: verdetto su A; strategia senza interessi sui contanti; punto 3 calcolato per A e B, non definito per C.
