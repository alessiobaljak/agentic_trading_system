# Prova 76, rapporto completo (16 dicembre 2026)

## Riepilogo
Esito secondo l'esame scritto prima: **non promettente**. Nessuna delle 5 varianti giudicate passa. La migliore è **V2 (le 10 serie con lo Sharpe più alto, pesate con l'inverso della volatilità)**: Sharpe oltre i contanti 0,92 (SPY 0,77), +1,4% l'anno oltre i contanti (SPY +14,3%), t robusto 2,40, probabilità con sconto N=6 0,74 (soglia 0,80), anni non positivi 2021 e 2022.
Batte V6 (probabilità 1,00) e passa la lettura «batte lo SPY» solo per la seconda via (Sharpe sopra e discesa 5% contro 34%; la probabilità di battere lo SPY è 0,63). Il controllo V6 (tutte le serie a pesi uguali) perde il 2,2% l'anno oltre i contanti: scegliere aggiunge molto rispetto a non scegliere, ma da un livello negativo.
Da dove viene il guadagno di V2: due sole prove, la 66 (società comprate per contanti) e la 67 (cambi dell'S&P 500), +5,4 punti ciascuna in sei anni (somma dei rendimenti giornalieri, prima del costo di passaggio); le griglie grandi (19, 20) pesano 28% e perdono.

## La prova come è scritta (citata, non riformulata) e scala di tempo
`stock/ricerca/prova_076/REGOLE.md` (commit 102068d) con `INVENTARIO.md`, `universo.csv` e la nota sullo sconto: «La scelta fra le 2.084 serie è fatta ogni mese SOLO con i dati passati [...] lo sconto ufficiale usa **N = 6** [...]; N = 2.084 e N = famiglie del registro si scrivono accanto, senza decidere».
Scala di tempo: giorni di borsa; decisione all'ultimo giorno di borsa del mese con i dati fino a quel giorno; pesi dal primo giorno di borsa del mese dopo; finestra 36 mesi; giudizio 2 gennaio 2019 - 31 dicembre 2024 (72 decisioni, 1.510 giorni); conto su 252 giorni.

## Implementazione (file, commit)
`prova.py`, `test_prova076_regole.py` (23 controlli, tutti passati), `VERIFICA.md` (scritta prima di ogni rendimento), risultati in `risultati/`. Commit di partenza 102068d; il codice non è committato (non committo, come da brief).
Controllo contro lo sguardo avanti (obbligatorio): passato **prima** di riportare qualunque numero. Dati futuri sostituiti con numeri casuali, zeri e valori spostati di 30 giorni su 12 date: pesi identici (differenza 0) per V1-V6 e V1b; con la copia che guarda fino a t+1 il controllo fallisce su almeno 11 date su 12 (il controllo sa vedere lo sguardo avanti).

## Varianti provate (numero totale, elenco, registro)
**48 righe** in `risultati/varianti.csv` (solo aggiunta): 6 varianti del direttore (V1-V6) + V1b; 40 letture accanto (costo 0% e 0,20% per V1-V6; finestra 24 e 60 mesi per V1-V6 e V1b; solo 700 giorni per V1-V6 e V1b; universo ridotto per V1-V6 e V1b); 1 lettura aggiunta dopo il primo calcolo (V5 con la leva letta sul conto: vedi sotto). Nessuna fallita, nessuna interrotta. La lettura estesa 2003-2024 è in `varianti.json` (nessun esame).

## Risultati (giudizio 2019-2024, oltre i contanti salvo dove scritto «conto»)
| Variante | Sharpe | Annuo oltre | Annuo conto | Discesa | t robusto | p N=6 | batte SPY | batte V6 | Anni non positivi |
|---|---|---|---|---|---|---|---|---|---|
| V1 rischio uguale sulle positive | -0,43 | -0,4% | 2,0% | -4% | -1,09 | 0,01 | no (0,00) | 1,00 | 2020-2023 |
| **V2 le 10 migliori** | **0,92** | **1,4%** | 3,9% | -5% | 2,40 | 0,74 | sì (0,63; discesa) | 1,00 | 2021, 2022 |
| V3 minima varianza | -8,16 | -0,8% | 1,7% | -4% | -23,6 | 0,00 | no | 0,00 | tutti |
| V4 per regime | -0,96 | -0,9% | 1,5% | -6% | -2,39 | 0,00 | no | 1,00 | 2020-2024 |
| V5 V1 alla volatilità 10% | -2,11 | -4,2% | -1,9% | -23% | -5,17 | 0,00 | no | 0,72 | tutti |
| V6 controllo | -2,34 | -2,2% | 0,2% | -13% | -6,04 | 0,00 | no | n.a. | tutti |
| V1b (accanto) | 0,62 | 2,6% | 5,2% | -7% | 1,79 | 0,50 | no (0,33) | 1,00 | 2022 |
| SPY | 0,77 | 14,3% | | -34% | | | | | 2022 |
Costo medio di passaggio (rotazione mensile media Σ|Δw| × 0,10%): V1 0,22, V2 0,29, V3 0,09, V4 0,68, V5 0,45, V6 0,03, V1b 0,24 di peso al mese. Sharpe annuo con la dispersione degli Sharpe delle 2.083 serie: sr0 (soglia dello Sharpe annuo) = 1,66 per N=2.084 e 0,62 per N=6; V simmetrica su 1.825 serie su 2.083 con almeno 252 giorni.
Probabilità accanto per V2: N=6 con la dispersione delle sole 6 varianti 0,22; N=2.084 0,05; N=72 (famiglie, conto grezzo) 0,29.
**Per anno (composto oltre i contanti, %)** 2019 / 2020 / 2021 / 2022 / 2023 / 2024: V2 2,4 / 0,6 / -0,6 / -2,9 / 3,7 / 5,6; V1b 3,6 / 5,1 / 5,2 / -2,9 / 1,1 / 4,0; V1 0,1 / -0,5 / -0,6 / -1,2 / -0,9 / 0,4; V6 -2,1 / -1,4 / -1,4 / -2,1 / -3,6 / -2,6; SPY 28,5 / 17,9 / 28,7 / -19,8 / 20,0 / 18,8. Tutte le varianti per anno (Sharpe, composto sul conto e oltre, discesa): `per_anno.csv`.
**Marzo 2020** (oltre i contanti): V2 -1,0%, V1 -0,4%, V4 -0,4%, V5 -0,9%, V6 -0,4%, V1b -0,1%, SPY -12,5%. **2022** (oltre i contanti): V2 -2,9%, V1b -2,9%, V1 -1,2%, V6 -2,1%, SPY -19,8%; sul conto V2 -0,9% contro SPY -18,2%.
**Numero medio di serie in portafoglio**: V1 619, V2 10, V3 1.354, V4 681, V5 619, V6 1.910, V1b 619. **Quota nei 7 gruppi grandi** (1.708 serie): V1 83%, V2 28%, V3 86%, V4 80%, V6 83%, V1b 15%. **Peso medio per tipo** (E / C0 / C1): V2 97% / 2% / 0,4%; V6 85% / 13% / 2%; V1b 54% / 32% / 13%.
**Prove che pesano di più** (peso medio): V2: 67 (38%), 66 (29%), 19 (21%), 20 (7%); V1: 19 (40%), 20 (30%); V3: 19 (65%), 20 (19%), 33 (12%); V4: 19, 20; V6: 20 (27%), 19 (23%), 21 (11%). **Da dove viene il guadagno** (somma dei rendimenti giornalieri, punti in sei anni, prima del costo di passaggio): V2 67 +5,4, 66 +5,4, 20 -0,8, 19 +0,8, 34 -0,8 (totale +10,8); V1b 69 +2,4, SPY +2,2, 40 +1,9, 60 +1,8, 36 +1,8 (totale +18,0); V1 totale -0,9. Tutte le tabelle: `contributi_per_prova_V*.csv`.
Correlazione giornaliera con lo SPY / con V6: V1 0,60 / 0,77; V2 0,38 / 0,37; V3 0,05 / 0,16; V4 0,54 / 0,64; V5 0,60 / 0,78; V1b 0,92 / 0,71.

## Variante migliore e sua sensibilità alle varianti vicine
V2 (Sharpe 0,92). Vicine (accanto, senza giudicare): costo 0%: Sharpe 1,14, t 3,03, p N=6 0,87, anni non positivi 2 (2021, 2022); costo 0,20%: 0,68, t 1,77; finestra 24 mesi: 0,26; finestra 60 mesi: 0,94 (+5,4% l'anno, discesa -13%, un anno negativo); solo 700 giorni: 0,92 (uguale); universo ridotto (376 serie): 0,46. V2 dipende da due prove (66, 67) e da cinque scelte mensili dentro un numero di serie dieci: cambia molto con finestra e costo; tiene 2019, 2023, 2024 e perde nei due anni in cui le due prove perdono.
V1b (accanto) con finestra 60 mesi: Sharpe 0,87, +5,0% l'anno, t 2,50, un anno negativo (2022), p N=6 0,72: non decide (lettura accanto, scelta fra 40 letture).
**Lettura estesa 2003-2024** (accanto, nessun esame; con 98-250 serie nei primi anni): Sharpe oltre i contanti V1 0,45, V2 0,47, V4 0,34, V6 -0,07, V1b 0,56, V3 -0,97, V5 -0,03, SPY 0,59; t robusto V1b 3,18, V2 2,54, V1 2,50. Nessuna variante sopra lo SPY.

## Anomalie e possibili errori di motore o dati
* **Contraddizione nelle regole (chiusa prima del calcolo, `VERIFICA.md` punto 3bis)**: la sola regola dei 700 giorni ammette 1.048 serie al 31 dicembre 2018, le regole scrivono «circa 613» e «una serie che parte dopo t − 36 mesi non entra». Ho richiesto anche che il primo valore cada entro il primo mese della finestra (586 ammesse; 1.856, 2.020 e 2.023 nelle date successive: vicino ai conteggi delle regole). La lettura con i soli 700 giorni è accanto (`*_solo700`): risultati quasi uguali (V2 0,92).
* **Leva di V5**: letta alla lettera («la parte oltre 1 paga DFF+1%»), tolta dai rendimenti già oltre i contanti, sovra-addebita i contanti (circa 2-5 punti l'anno): V5 fa -4,2% l'anno. La lettura sul conto (la parte oltre 1 costa DFF+1% meno i contanti) è stata aggiunta dopo il primo calcolo, senza cambiare i risultati registrati: V5 Sharpe -0,92, -1,9% l'anno, t -2,32, tutti gli anni 2019-2024 non positivi. Non cambia l'esito. Per la sessione principale: la regola andava scritta sul conto.
* **Convenzione dei contanti**: 264 serie C0 e 34 C1 perdono `-c` ogni giorno in cui sono fuori mercato (valore 0 sul conto); V6 (tutte a pesi uguali) perde il 2,2% l'anno anche per questo e per le griglie con segno contro. Non è un errore, ma spiega perché «scegliere» parte da un livello negativo.
* **Serie E con capitale non uguale**: un peso 1 su una serie E (per esempio 66 e 67, che tengono posizioni solo certi giorni) non impegna lo stesso capitale di un peso 1 su una C0; V2 al 100% su due prove di eventi non è un portafoglio eseguibile (nessuna misura di margine, come scritto nei limiti).
* **Data delle serie «da apertura ad apertura»**: se una serie è datata `d` ma la sua giornata chiude all'apertura di `d+1`, nella finestra di decisione di `t` entra la mezza giornata dopo la chiusura di `t` (al massimo un giorno su 756). Non verificabile senza leggere il codice di ogni prova; non cambia i pesi in modo misurabile ma lo scrivo.
* **Differenza di arrotondamento trovata dal controllo**: il primo test falliva con 4e-16 perché le somme su una vista non contigua danno risultati diversi nell'ultima cifra; il pannello ora si copia contiguo prima di ogni calcolo (non cambia nessun peso oltre 1e-15). Nessun errore di dati o di motore: 2.083 serie ritrovate nei loro file con giorni, primo e ultimo giorno uguali all'elenco; nessun dato dal 2025; VIX e SPY con gli stessi giorni.
* In 31 decisioni su 264 (lettura estesa, di cui alcune nel periodo giudicato) V4 ha usato i pesi di V1 perché il regime in corso aveva meno di 100 giorni nella finestra (nota in `universo_per_data.csv`); V3 non ha mai usato il ripiego dei pesi uguali.

## Varianti non previste che proporrei (non eseguite)
* Una prova a parte con **capitale e margine veri** per V2 con le sole prove 66 e 67 (le uniche con un contributo netto positivo), perché la serie E non è un portafoglio eseguibile.
* Rifare il direttore con le sole serie con t sopra 2 sul 2016-2018 «fuori campione» è uno sguardo al futuro per le serie: non lo propongo. Proporrei invece di **scrivere prima** la regola della leva sul conto, se si ripete V5.

## Domande aperte
1. La nota dello sconto dice N = 6 ma non quale dispersione degli Sharpe: ho usato quella scritta nel punto (f) (2.083 serie, V = 1.825 con t ≤ 3), come per le altre N; con la dispersione delle sole 6 varianti (come la prova 75) V2 fa 0,22 al posto di 0,74. Nessuna delle due porta V2 a 0,80.
2. «Numero di famiglie del registro»: ho usato 72, il numero di valori distinti della colonna Famiglia di `stock/REGISTRO.md` per le prove 1-75 (non fatto con `asticella`). Lettura accanto; non decide.
3. «Ammissione»: vedi la contraddizione sopra; la sessione principale conferma quale lettura vale se si ripete.
4. File dei risultati: il brief chiedeva `risultati/varianti.csv`, le regole `varianti.csv`: l'unico registro è in `risultati/`.
