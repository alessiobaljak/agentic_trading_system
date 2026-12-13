# Risultati prova 211 (carry a pronti su Bitcoin ed Ether), sviluppo 2021-01-04 .. 2024-12-23, 208 settimane, commit 3316de9, seme 211

### Riepilogo
Condizione di «promettente» NON soddisfatta (A e B): la correlazione col Bitcoin è 0,29 (A) e 0,25 (B), fuori da ±0,2, e la miscela guadagna meno di F5 nelle settimane di rialzo oltre il 5%. Il carry da solo è netto positivo, t robusto 4,68 (A) e 3,00 (B).
### La prova come è scritta e scala di tempo
Regole `DUECENTOUNDICESIMA.md` (3316de9): A sempre, B solo con il funding a 8 ore (7 giorni prima) sopra 0,01%; costi a pronti 0,15% per lato; capitale 1,5 × nozionale; miscela 75% F5 / 25% carry ribilanciata ogni lunedì. Scala: settimanale.
### Implementazione
`research/programma7/duecentoundicesima.py` (non committato). Letture scelte: `risultati_duecentoundicesima/VERIFICA.md`.
### Varianti provate
2 (A, B); registro `research/trials/duecentoundicesima.csv` (con le 2 righe «errore» del primo tentativo senza prezzi a pronti).
### Risultati (composto l'anno sul capitale; per anno composto; discesa; Sharpe 52 settimane)
| | composto l'anno | 2021 | 2022 | 2023 | 2024 | Sharpe | discesa | rialzo >5% | ribasso >5% |
|---|---|---|---|---|---|---|---|---|---|
| F5 | +81,4% | +216,6% | +36,5% | +33,5% | +87,6% | 2,10 | -26,7% | +0,89% | +2,90% |
| carry A | +10,1% | +26,1% | +1,8% | +5,5% | +8,7% | 4,23 | -0,5% | +0,30% | +0,16% |
| carry B | +6,8% | +23,1% | 0,0% | +0,9% | +4,7% | 2,73 | -0,2% | +0,23% | +0,12% |
| miscela A | +61,5% | +155,8% | +27,3% | +26,5% | +65,3% | 2,19 | -19,4% | +0,74% | +2,22% |
| miscela B | +60,3% | +154,2% | +26,8% | +25,1% | +63,8% | 2,16 | -19,7% | +0,72% | +2,21% |

Funding incassato / spese l'anno (somme sul capitale, per anno): A funding 23,4% / 18,0% / 5,5% / 8,5% (2021-2024), base ~0, spese 0,0-0,1%; B funding 21,8% / 0,0% / 1,8% / 5,3%, spese 1,1% / 0 / 1,0% / 1,0%. B in posizione 63 settimane su 208, A 208.
Correlazione settimanale con Bitcoin: A 0,293, B 0,247. Esame in vigore: carry A PROMETTENTE (p 1,00, t 4,68); carry B no (2022 non positivo, t 3,00 sotto 3, p 0,95); miscela A no (p 0,62, t 3,55); miscela B no (p 0,60, t 3,49).
Condizioni scritte: (1) sì per A e B; (2) no; (3) no; (4) sì (Sharpe miscela 2,19 / 2,16 contro 2,10, discesa -19% contro -27%).
### Variante migliore e sensibilità
A è migliore di B su tutto; la miscela riduce il composto da 81% a 62% (l'annuo cala, Sharpe e discesa migliorano di poco). Nessuna variante vicina prevista.
### Anomalie
Senza anomalie di motore o dati. I prezzi a pronti sono stati scaricati dalla sessione principale dopo il primo blocco. Asimmetria e curtosi dei rendimenti del carry alte (3,7 e 19): pochi picchi di funding.
### Varianti non previste che proporrei (non eseguite)
Nessuna.
### Domande aperte
Il segnale «promettente» di A sull'esame è sul carry da solo, che è però correlato 0,29 col Bitcoin (guadagna quando il mercato sale, come voluto, ma contro la condizione scritta 2).
Letture scelte: vedi VERIFICA.md (funding scalato per prezzo, «sopra» stretto, quota B in contanti ferma, ribilancio senza costo).
