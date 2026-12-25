# Prova 186: indicizzati contro normali secondo la rivalutazione nota. Esito: **L'EFFETTO NON C'È**
1/2/2016 - 31/12/2024, 0,01% per lato, prestito 0,5%. Misura senza promozione possibile. Letture: `AMBIGUITA.md`.

## Dati
* La prova si era fermata (STIP senza asta) prima di ogni rendimento. Con il cambio scritto in `REGOLE.md`, per **STIP la chiusura della barra è usata in 702 giorni su 2.264** (31 giorni di decisione su 107); solo condizione 4.
* Altri fondi: al massimo 3 giorni senza asta, nessun prezzo lontano oltre il 5%. Alpaca contro Yahoo, scarto massimo annuo: VTIP 0,02, VGSH 0,08 punti.
* Segnale: 50 mesi ricchi, 31 poveri, 26 niente.

## Versioni (la coppia da sola; confronto: sempre lunga VTIP e corta VGSH, +0,88% l'anno)
| V | annuo | t robusto | anni positivi | senza 2021-22 | probabilità* | discesa | spese 0,02 / 0,05% | prestito 3% |
|---|---|---|---|---|---|---|---|---|
| **V0** | -0,56% | -0,83 | 3 su 9 | -1,05% | 0,01 e 0,02 | -8,4% | -0,72 / -1,21% | -2,47% |
| V1 solo mesi ricchi | +0,17% | 0,31 | 4 | -0,19% | 0,03 e 0,16 | -7,1% | +0,08 / -0,18% | -1,02% |
| V2 soglia 0 | -0,53% | -0,68 | 3 | -1,16% | 0,01 e 0,03 | -9,4% | -0,69 / -1,19% | -3,03% |

\* di battere la coppia sempre lunga: differenza con lo sconto per 3 versioni, e Sharpe più alto. Soglia 0,80 per tutte e due.
* V3 (sopra uno SPY intero, solo informazione): 11,8% contro 15,1% dello SPY, discesa -35,7% contro -33,7%, sotto lo SPY in tutti i 9 anni; debito 2,6% l'anno.

## Lettura voce per voce (V0)
1. Almeno 1 punto l'anno con t almeno 2: **no** (-0,56%; t -0,83).
2. 7 anni su 9 e positiva senza 2021-22: **no** (3 anni; -1,05%).
3. Batte la coppia sempre lunga con probabilità 0,80: **no** (0,01 e 0,02).
4. Stesso segno su STIP/SHY e TIP/IEF: **no** per la nostra lettura. Ricchi meno poveri al mese: VTIP/VGSH -0,05%, STIP/SHY -0,05%, TIP/IEF -0,08% (concordi fra loro, ma **contrari** all'idea).

## Anni della V0
2016 -1,1; 2017 -1,1; 2018 +0,6; 2019 -0,4; 2020 -4,3; 2021 +3,2; 2022 -0,9; 2023 -0,9; 2024 +0,1 (%).

## 20 rimescolati
Nessuno passa le condizioni 1-3. Il vero (-0,56%) sta sotto la mediana (-0,06%): 16 rimescolati su 20 fanno meglio; 95° percentile +0,77%. **Non vale** (il vero non supera il 95°).

## Cosa può sbagliare
* La rivalutazione pubblica sembra già nel prezzo; il segno contrario è piccolo, non significativo: non va rovesciato a posteriori.
* 9 anni, 107 decisioni; il 2020 pesa molto.
* Il prezzo di STIP è in parte l'ultimo scambio, non un'asta (solo conferma).

File: `risultati/varianti.csv` (anche le 4 righe «non calcolata» di prima), `esito.json`, `segnali.csv`, `serie.csv.gz`, `controlli.json`; test `test_prova186.py` (2 passati). Periodo chiuso non aperto.
