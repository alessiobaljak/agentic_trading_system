# Risultati prova 205: una quota di Bitcoin accanto a F5 (12 dicembre 2026)

## Riepilogo
Sviluppo 2021-01-04 .. 2024-12-23 (208 lunedi'). Con la condizione scritta prima, **entrambe le miscele (A fissa, B con la media dei 100 giorni) risultano promettenti** (tutte e 6 le condizioni). L'esame in vigore invece dice NON PROMETTENTE per tutte e due (probabilita' 0,66 e 0,69, soglia 0,80; t 3,67 e 3,62). Varianti provate: 2 (piu' F5 di riferimento); sensibilita' 10% e 35% solo descrittiva. Nessun dato dopo il 31 dicembre 2024.

## La prova come e' scritta e scala di tempo
Regole `research/programma7/DUECENTOCINQUESIMA.md` (commit 06d5b5b, f4caa14): Bitcoin lungo senza leva, A sempre, B solo se la chiusura della domenica e' sopra la media di 100 chiusure; miscela 0,8*F5 + 0,2*quota ribilanciata ogni lunedi'; costi 0,05%+0,01% a ogni apertura/chiusura; funding vero. Scala: settimanale (lunedi' - domenica), 208 settimane.

## Implementazione
`research/programma7/duecentocinquesima.py` (non committato; base commit di lavoro come nel registro). Verifica: `risultati_duecentocinquesima/VERIFICA.md`. Serie: `risultati_duecentocinquesima/settimane_A.csv.gz`, `settimane_B.csv.gz` (colonna `netto`, indice in giorni dall'epoca); `risultati.json`, `esame.json`.

## Varianti provate
3 righe in `research/trials/duecentocinquesima.csv`: F5_riferimento, A, B. (La sensibilita' 10/35% e il calcolo «riapre ogni lunedi'» sono descrittivi, in `risultati.json`, non varianti.)

## Risultati
| | settimane lunghe | composto 4 anni | composto l'anno | Sharpe 52 | discesa max | 2021 / 2022 / 2023 / 2024 |
|---|---|---|---|---|---|---|
| F5 | - | +982% | +81,4% | 2,10 | -26,7% | +217 / +37 / +33 / +88 |
| A (80/20 fissa) | 208 | +774% | +72,0% | 2,25 | -16,4% | +173 / +7 / +53 / +96 |
| B (80/20 con interruttore) | 118 | +709% | +68,6% | 2,29 | -16,4% | +168 / +19 / +38 / +84 |
| solo quota A | 208 | +65% | +13,4% | 0,51 | -77,4% | +6 / -66 / +136 / +97 |
| solo quota B | 118 | +39% | +8,6% | 0,41 | -56,3% | +3 / -34 / +40 / +46 |

Guadagno medio a settimana: con Bitcoin sopra +5% (52 sett.): F5 +0,89%, A +2,94%, B +2,02%; sotto -5% (40 sett.): F5 +2,90%, A +0,11%, B +1,11%. Correlazione F5 con la quota: A -0,16, B -0,24. Il funding di Bitcoin pesa molto nel 2021 (circa 30% pagato nell'anno sulla quota lunga). Costo di apertura/chiusura: 0,12% a giro; se si riaprisse ogni lunedi' il composto l'anno della miscela cala di circa 1 punto (A 69,9%, B 67,6%).
Sensibilita' (composto l'anno / Sharpe / discesa): A 10%: 77,1% / 2,23 / -19,6%; A 35%: 63,1% / 1,98 / -26,8%; B 10%: 75,2% / 2,22 / -19,6%; B 35%: 58,1% / 2,16 / -13,3%. Contro la miscela della 204 (A) sugli stessi lunedi': 205 A +0,063 punti di media a settimana, 205 B +0,018; Sharpe 204 A 2,24, composto l'anno 67,1%.
Condizioni (tutte vere per A e per B): 1 Sharpe +0,15 (A) e +0,19 (B) su F5; 2 discesa -16,4% contro -26,7%; 3 rialzo oltre 5% piu' alto; 4 composto l'anno 88% (A) e 84% (B) di F5; 5 ogni anno positivo; 6 senza la settimana migliore della quota (lunedi' giorno 19429) Sharpe ancora sopra F5.

## Variante migliore e sensibilita'
Per Sharpe B (2,29), per rendimento e' F5 da sola; A e B non si scelgono qui. Le quote vicine (10%, 35%) tengono lo Sharpe sopra F5 per A e B salvo A 35% (1,98, sotto F5). Il guadagno viene dalla discesa piu' bassa: lo Sharpe sale ma il composto scende (F5 81% contro 69-72%).

## Anomalie e possibili errori di motore o dati
Nessun errore trovato. Funding di BTCUSDT del 2021 molto alto (fino a 0,47% al giorno): dato vero del pannello, non toccato. La quota B ha curtosi 7 (poche settimane molto grandi).

## Varianti non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
Letture scelte (VERIFICA.md): posizione tenuta di continuo fra settimane lunghe consecutive (costo solo a apertura e chiusura); funding sul valore che deriva col prezzo; condizione 6 letta come «Sharpe strettamente maggiore di F5 sugli stessi lunedi' senza la settimana migliore della quota di quella variante» (non +0,10); condizione 2 come discesa non piu' profonda (uguale o meno); «composto l'anno» su 208 settimane; F5 colonna `netto` (200% di esposizione della serie, non il 300% del conto). La miscela e' una somma di serie, il riporto ai pesi non costa.
