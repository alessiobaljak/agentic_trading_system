# Prova 256: il rimbalzo di fine seduta su un paniere di fondi. Risultati (30 dicembre 2026)

## Riepilogo
**Non promettente: nessuna delle cinque condizioni è passata. Esame intero: no** (4 anni in perdita: 2017, 2018, 2023, 2024; t 0,75; probabilità 0,77). La V0 rende il **5,22% l'anno** con discesa **-53,9%**; lo SPY il 14,41% con -33,7%; l'originale (QQQ, leva 1,5)
il 18,11% con -19,0%. Con i giorni efficaci mai sopra i veri non cambia nulla per le versioni (sono già sotto i 2.264 giorni veri). Per le regole la prova è fallita; il periodo chiuso non si apre. Solo dati fino al 31/12/2024.

## La prova come è scritta
Testo intero in `REGOLE.md`, citato in breve: «IBS(t) < 0,10. Comprato all'apertura di t+1, venduto alla chiusura di t+2. Un fondo già tenuto non si ricompra»; «Due posti»; «valore del conto alla chiusura di t × leva / 2»; 13 fondi (SPY, QQQ, IWM, DIA, XLB, XLE,
XLF, XLI, XLK, XLP, XLU, XLV, XLY); V0 leva 1,5 (fissata), V1 leva 1, V2 leva 2; esame 4/1/2016 - 31/12/2024. Scala di tempo: barre giornaliere.

## Implementazione
`scarica.py` (Yahoo, con data di fine), `controllo.py` (dati e segnali, prima dei rendimenti), `prova.py` (conto, esame, rimescolato), `verifica.py` (controlli sul calcolo). Codice non salvato in git; la storia di git non è stata letta (vietato dal brief).
Dati in `stock/ricerca/dati/p256/` (9,7 MB). Verifica: le 1.041 operazioni della V0 rifatte dai file grezzi senza il simulatore (0 errori di segnale, scelta, uscita, rendimento, posti); valore finale = base + guadagni + interessi - debito; con i dati
troncati in tre date il conto fino al giorno prima è identico (nessuno sguardo avanti).

## Varianti provate
Tre versioni (V0, V1, V2), come scritto. In più, di confronto: originale a leva 1,5 e 1; di sola informazione: scarto 0,05%, anni 2000-2015; il segnale rimescolato. Nessun'altra. Registro `varianti.csv` (14 righe, compreso il primo tentativo sul 2000-2015 fermato da FRED).

## Risultati (2016-2024, 10.000 $, 2.264 giorni)
| | operazioni | l'anno | discesa | Sharpe oltre i contanti (252) | t robusto (giorni mai sopra i veri) | anni in perdita oltre gli interessi | spese a operazione | contro SPY, l'anno | contro originale 1,5, l'anno | valore finale |
|---|---|---|---|---|---|---|---|---|---|---|
| **V0** (1,5) | 1041 | 5,22% | -53,9% | 0,26 | 0,75 (0,75) | 2017, 2018, 2023, 2024 | 5,4 pb | -9,19 | -12,89 | 15.789 $ |
| V1 (1) | 1041 | 4,59% | -38,0% | 0,27 | 0,76 (0,76) | gli stessi | 5,4 pb | -9,82 | -13,52 | 14.968 $ |
| V2 (2) | 1041 | 5,38% | -66,3% | 0,26 | 0,74 (0,74) | gli stessi | 5,4 pb | -9,03 | -12,73 | 16.016 $ |
| Originale QQQ 1,5 | 207 | 18,11% | -19,0% | 0,97 | 3,52 (**2,92**) | nessuno | 4,6 pb | +3,70 | | 44.626 $ |
| Originale QQQ 1 | 207 | 12,82% | -12,5% | 0,97 | 3,53 (**2,92**) | nessuno | 4,6 pb | -1,59 | -5,29 | 29.565 $ |
| SPY | | 14,41% | -33,7% | 0,73 | | | | | -3,70 | |

### Le cinque condizioni (V0)
1. Più dello SPY con discesa non peggiore: **no** (5,22% contro 14,41%; -53,9% contro -33,7%).
2. Più dell'originale a leva 1,5 e Sharpe più alto: **no** (5,22% contro 18,11%; 0,26 contro 0,97).
3. Le due probabilità di battere lo SPY almeno 0,80: **no** (Sharpe sopra quello dello SPY 0,087; serie differenza con lo sconto per 3 versioni 0,028, Sharpe della differenza -0,50).
4. Segnale rimescolato, al massimo 5 giri su 100: **no** (8 su 100 rendono quanto la V0 o di più; mediana -1,14% l'anno, da -12,78% a +10,61%).
5. Esame intero: **no** (t 0,75 sotto 3; probabilità con lo sconto 0,77 sotto 0,80; 4 anni in perdita, al massimo 1). Con 65 ritardi: t 0,74.

Anni col guadagno composto del conto oltre gli interessi (punti: conto meno contanti): 2016 +1,4; 2017 **-7,9**; 2018 **-24,0**; 2019 +8,3; 2020 +14,9; 2021 +23,9; 2022 +51,2; 2023 **-7,7**; 2024 **-14,2**. Quattro anni, gli stessi della somma dei giorni e del composto
dei rendimenti oltre i contanti: anche la condizione «al massimo un anno» **non passa**.

### Riportati senza decidere (V0 / SPY / originale 1,5)
* Operazioni 1.041 (segnali visti 3.065); giorni con 0, 1, 2 posti occupati: 995, 456, 813 (originale: 1.850 fuori, 414 dentro).
* Rendimento l'anno senza i 5 giorni migliori: 0,53% / 10,14% / 12,93%.
* Marzo 2020: -18,3% (discesa nel mese -27,4%) / -12,5% (-28,3%) / +3,3% (-17,7%).
* Guadagno lordo medio a operazione 12,7 punti base contro 5,4 di spese (originale 52,8 contro 4,6). In nove anni: spese 4.885 $, debito 531 $, interessi sui contanti 1.251 $. Chiusure forzate 0, operazioni saltate per quote intere 0.
* Scarto 0,05% per lato: V0 -0,16% l'anno, discesa -62,0%; originale 1,5 15,66%, -19,9%.
* 2000-2015 (fuori dall'esame; contanti a zero fino al 2005): V0 6,37% / -55,7% / Sharpe 0,35; V1 5,37% / -40,4%; V2 6,73% / -67,8%; originale 1,5 6,40% / -38,5% / 0,35; SPY 3,99% / -55,2% / 0,26.
* Segnali per fondo e per anno: `segnali_per_anno.csv` (da 11 a 43 l'anno per fondo; totale da 258 nel 2019 a 420 nel 2022).

## Variante migliore e sensibilità
La fissata è V0 e decide solo lei. Le tre versioni danno lo stesso quadro (Sharpe 0,26-0,27, stessi anni in perdita): la leva alza la discesa (da -38% a -66%) quasi senza alzare il rendimento.

## Anomalie e possibili errori di motore o dati
* **Yahoo corregge i prezzi anche per frazionamenti successivi alla data di fine**: XLB, XLE, XLK, XLU, XLY arrivano dimezzati (2:1 di dicembre 2025). Qui il rapporto è rimesso a mano dalle conoscenze del ricercatore, **non verificato su una fonte**. Tocca le
  quote intere di chi usa la chiusura Yahoo di questi fondi come prezzo vero, anche in altri calcoli o nel paper storico.
* XLF: Yahoo tratta lo scorporo di XLRE (19/9/2016) come un frazionamento 1,231; usato così.
* FRED non raggiungibile dalla macchina (solo per i contanti 2000-2005, informazione).
* Controlli dei dati passati (`controllo_dati.json`).

## Cosa non è verificato
Il rapporto 2 dei cinque fondi; che apertura e chiusura di Yahoo siano i prezzi d'asta a cui si eseguirebbe; che le regole fossero salvate in git prima del calcolo; il periodo chiuso non è stato toccato.

## Varianti non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
* L'originale ricalcolato qui (con asta 0,0043 $, contanti e le spese di queste regole) ha t 3,52 con i giorni efficaci dell'esame ma 2,92 con i giorni efficaci mai sopra i giorni veri, sotto 3. Si vuole ricontrollare il suo giudizio con i giorni limitati?
* Il rapporto 2:1 di XLB, XLE, XLK, XLU, XLY va confermato su una fonte scritta?

## Letture delle regole che ho dovuto scegliere
Sono le 17 voci di `AMBIGUITA.md` (con l'ora). Le principali: asta 0,0043 $ contata perché la scrive il README; originale a un posto solo per l'intero conto × leva; quote contate sull'apertura vera di t+1; interessi sui contanti rimasti dopo gli acquisti; «anni col
composto» = conto composto meno contanti composti.
