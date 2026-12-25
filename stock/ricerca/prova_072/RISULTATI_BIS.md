# Prova 72 bis: risultati (25/12/2026, solo sviluppo 4/1/2016 - 31/12/2024)

**Esito: non passa.** La V0 fallisce tutte e quattro le condizioni. Nessuna delle 4 versioni passa. Il periodo chiuso non è stato letto.

**Copertura (superata di poco)**: 225 società con 10-12B, 176 «nate», 108 con simbolo e giorno 1 validi (61,4%, soglia 60%); 101 scorpori veri nel 2016-2023 (soglia 100); 74 comprati nella V0 dopo i filtri.

| Versione | Comprati | Guadagno l'anno (SPY 14,6%) | Discesa (SPY -33,7%) | Anni sopra lo SPY | t della differenza | Probabilità con sconto 4 (12) |
|---|---|---|---|---|---|---|
| **V0** (252 sedute) | 74 | 14,0% | -37,2% | 4 su 9 | -0,01 | 0,40 (0,34) |
| V1 (126 sedute) | 74 | 15,2% | -34,9% | 5 su 9 | 0,36 | 0,54 (0,48) |
| V2 (decisione al giorno 63) | 74 | 13,2% | -37,1% | 3 su 9 | -0,22 | 0,32 (0,27) |
| V3 (metà peso) | 74 | 14,4% | -35,6% | 4 su 9 | 0,01 | 0,40 (0,35) |

V0 con spese 0,15% per lato: 13,9% l'anno, discesa -37,2%.

## Lettura della V0, voce per voce
1. Criterio del proprietario (più dello SPY senza discesa peggiore): **no** (14,0 contro 14,6; -37,2 contro -33,7).
2. Almeno 6 anni su 9 e positiva senza il meglio: **no** (4 su 9; senza l'anno migliore -1,2 punti l'anno, senza i 3 scorpori migliori -1,3, senza tutti e due -2,6).
3. t almeno 2: **no** (-0,01).
4. Probabilità di battere lo SPY con sconto almeno 0,80: **no** (0,40).

**Anni, V0 meno SPY (punti)**: 2016 +8,9; 2017 -1,8; 2018 -5,5; 2019 -9,1; 2020 +2,7; 2021 +1,9; 2022 -3,8; 2023 +11,3; 2024 -6,3.
**Esame intero del conto** (oltre i contanti, accanto): anni negativi 2018 e 2022, t 1,97, probabilità di battere lo SPY senza sconto 0,39; lo 0,96 «con sconto» dell'esame è contro i contanti, non contro lo SPY.

## Rimescolati (20 giri, titoli a caso della stessa misura)
Passano le quattro condizioni **0 volte su 20** (la condizione 1 passa 1 volta, le altre mai). Differenza annua contro lo SPY: peggiore -5,1, mediana -1,9, migliore +1,5 punti; la V0 vera (-0,02) sta sopra 16 giri su 20. Gli scorpori vanno meglio della mediana dei titoli a caso di pari misura, ma dentro il campo del caso, e non battono lo SPY.

## Da riportare comunque
- Scorpori veri 101 (2016: 18, 2017: 10, 2018: 15, 2019: 12, 2020: 7, 2021: 12, 2022: 13, 2023: 14). Comprati per anno d'entrata: 14, 9, 12, 5, 3, 13, 6, 11, 1 (2024). Elenco in `risultati_bis/scorpori.csv`.
- Aperti in media 8,2 (massimo 18): il peso è stato sempre 5%.
- Per scorporo, meno lo SPY degli stessi giorni: medio **-0,2%**, mediano **-4,1%** (V1: +2,6% e -1,6%).
- I 3 migliori (ASIX +166, PNTG +100, SLVM +87 punti) sommano +353 punti; tutti i 74 insieme -11. Senza i 3, la media è circa -5%.
- Usciti dalla borsa durante la tenuta: 1.
- Scartati su 225: 57 senza modulo con simbolo, 30 con barre dal primo giorno dei dati, 12 senza barre, 11 con giorno 1 lontano dal 10-12B, 6 per il 25-NSE, 1 per modulo tardivo; 7 validi hanno un S-1 prima.

## Cosa può sbagliare
- **Il controllo sul 25-NSE butta scorpori veri**: Otis, Carrier, Fortive e Yum China sono fra i 6 scartati, quasi certamente per un 25-NSE di altri titoli (obbligazioni). La regola è stata applicata com'è scritta.
- Barre chieste senza `asof`: chi ha cambiato simbolo può risultare «senza barre».
- Fra i 101 ci sono società che non sono scorpori (passaggi in borsa di piccole banche e simili); quasi tutte cadono al filtro dei 2 milioni.
- La copertura passa per 1 società sulla soglia dei 100 e per circa 3 sul 60%: con altre letture poteva dire «non misurabile».
- Ordini al primo scambio della barra, non all'asta ufficiale.
- Un primo lancio si è fermato ai rimescolati (un decimo senza candidati): punto 23 di `AMBIGUITA_BIS.md`; le righe delle 4 versioni sono due volte in `varianti.csv`, identiche.

Variante che proporrei, **non eseguita**: controllo del 25-NSE solo per le azioni ordinarie, e simboli chiesti con `asof`.
