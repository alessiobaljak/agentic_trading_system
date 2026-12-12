# Prova 188: F5 al 300% divisa in sette parti (risultati)

## Riepilogo
* **Non promettente, ne' A ne' B.** Delle quattro condizioni scritte (zero liquidazioni; meno stop oppure discesa dentro la settimana piu' corta di
  3 punti; rendimento l'anno almeno il 95% del riferimento; probabilita' dell'esame non piu' bassa) passa solo «zero liquidazioni».
* A: +100,0% l'anno contro +129,1% del riferimento (77,5%); stop 2 contro 2; discesa dentro la settimana nel caso peggiore -54,8% contro -53,3% (3 decimi
  di punto peggio, non meglio); probabilita' dell'esame 0,34 contro 0,49 (t robusto 2,83 contro 3,27).
* B: +104,8% contro +128,3% (81,7%); stop 2 contro 2; caso peggiore -52,8% contro -53,6% (0,8 punti meglio, sotto i 3 richiesti); probabilita' 0,33 contro 0,49.
* Le parti sfalsate non tolgono gli stop (il primo e' lo stesso: 13 febbraio 2021) e costano un quarto del rendimento composto.
* Periodo: 207 settimane dal 4 gennaio 2021 alla mezzanotte del 23 dicembre 2024 (una in meno della 187, vedi `risultati_centottantottesima/VERIFICA.md`, lettura 5).
  Nessun dato dopo il 31 dicembre 2024.

## La prova come e' scritta (citata, non riformulata) e scala di tempo
Regole: `research/programma7/CENTOTTANTOTTESIMA.md` (commit ece444d, 12 dicembre 2026). Citazioni: «**A — sette parti**: il conto si divide in sette parti
uguali al primo giorno. La parte del lunedi' decide il lunedi' alle 00:00 UTC, quella del martedi' il martedi', e cosi' via [...] quantita' ferme per
sette giorni. Ogni parte usa come capitale il **suo** valore al momento della sua decisione (il 300% di quel valore) [...] la garanzia, la liquidazione e lo stop
si guardano sul conto intero, ora per ora. Ogni giorno paga le spese solo della parte che cambia.» «**B — sette parti con i minimi di Binance su 1.000 USDT**:
come A, ma su un conto che parte da 1.000 USDT, e ogni variazione di una parte sotto il minimo di Binance per quella moneta [...] non si fa». «**Condizione per dirla
promettente**: zero liquidazioni all'1% e al 2,5%; lo stop scatta meno volte del riferimento **oppure** la discesa peggiore dentro la settimana e' piu' corta di almeno
3 punti; il rendimento composto l'anno e' almeno il 95% di quello del riferimento; la probabilita' dell'esame non e' piu' bassa di quella del riferimento.»
Scala di tempo: giornaliera (una parte decide ogni giorno, quantita' ferme 7 giorni), ordini limite con candele a 1 ora, conto ora per ora, sviluppo fino al 31 dicembre 2024.

## Implementazione (file, commit)
`research/programma7/centottantottesima.py` (non committato: lo fa la sessione principale; commit di base 5f8f0a7), `research/programma7/risultati_centottantottesima/`.
Motore della 174 usato com'e' (`b.conta`, `b.SOGLIA_STOP`, `b.MARGINE`) per spese, lordo e funding di ogni parte; simulatore del conto nuovo nello stesso file.
Controlli fatti: (1) la parte del lunedi' e' identica a F5 della 187 (pesi e rendimenti); (2) il simulatore con una sola parte sulle 208 settimane della 187 da' lo stesso
rendimento composto della 187 (+25,8504, uguale alla decima cifra), stesse spese, stesso funding, stessa garanzia massima, 2 stop alle stesse ore; (3) la riga di conto
con i minimi e' identica a `ottantaseiesima.conto_vero` su 80 settimane (differenza 0).

## Varianti provate
4 righe in `research/trials/centottantottesima.csv`: riferimento_A (F5 intera), A, riferimento_B (F5 intera su 1.000 USDT con minimi), B. Varianti vere: 2 (A e B); nessuna fallita.

## Risultati
Settimane dal lunedi' al lunedi' (207), Sharpe su 52 settimane; costo = spese per unita' scambiata (esclusi gli stop); discesa fine settimana = sul valore del lunedi'.

| | R (F5 intera) | A (sette parti) | RB (F5 intera, 1.000 USDT) | B (sette parti, 1.000 USDT) |
|---|---|---|---|---|
| rendimento composto totale | +2.582% | +1.465% | +2.545% | +1.619% |
| l'anno composto | +129,1% | +100,0% | +128,3% | +104,8% |
| 2021 / 2022 / 2023 / 2024 | +374 / +57 / +51 / +139% | +206 / +46 / +30 / +170% | +361 / +59 / +51 / +139% | +224 / +57 / +25 / +171% |
| Sharpe (52 sett.), t | 1,99, 3,97 | 1,75, 3,48 | 1,98, 3,96 | 1,74, 3,47 |
| discesa fine settimana | -40,5% | -42,1% | -40,6% | -42,0% |
| discesa dentro, chiusure orarie | -43,0% | -44,5% | -43,1% | -44,9% |
| discesa dentro, caso peggiore | -53,3% | -54,8% | -53,6% | -52,8% |
| stop (data, ora) | 13 feb 2021 ora 3; 12 gen 2024 ora 14 | 13 feb 2021 ora 4; 9 mar 2024 ora 5 | 13 feb 2021 ora 3; 12 gen 2024 ora 14 | 13 feb 2021 ora 2; 9 mar 2024 ora 5 |
| liquidazioni 1% / 2,5% | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| garanzia massima (somma posizioni /5 / valore); ore oltre 100% | 135%; 9 | 112%; 3 | 135%; 9 | 103%; 1 |
| spese l'anno (punti) | 4,9 | 5,3 | 4,7 | 5,0 |
| funding l'anno (punti, negativo = incassato) | -30,4 | -30,0 | -30,4 | -29,1 |
| costo medio per unita' scambiata | 0,044% | 0,049% | 0,044% | 0,050% |
| variazioni saltate per i minimi | - | - | 969 su 13.027 (7,4%) | 29.357 su 92.124 (31,9%) |
| rischio di stop entro 52 settimane (156 partenze complete) | 34,0% (53) | 28,2% (44) | 31,4% (49) | 27,6% (43) |
| esame in vigore: probabilita', t robusto, settimane efficaci | 0,495, 3,27, 140 | 0,336, 2,83, 137 | 0,490, 3,26, 140 | 0,328, 2,86, 141 |
| esito dell'esame | non promettente (0,49 sotto 0,80) | non promettente (t sotto 3; 0,34) | non promettente (0,49) | non promettente (t sotto 3; 0,33) |
| ogni anno positivo | si | si | si | si |

Stop uno per uno (data, ora dal lunedi' della data, conto dopo lo stop come multiplo del conto iniziale, ripartenza): R 2021-02-13 ora 3 (nel conto: 1,04; riparte 15 feb 2021) e 2024-01-12 ora 14
(10,28; 15 gen 2024); A 2021-02-13 (1,10; 15 feb 2021) e 2024-03-09 (5,16; 11 mar 2024); RB 2021-02-13 (1,04) e 2024-01-12 (10,14); B 2021-02-13 (1,08) e 2024-03-09 (5,65). Tutti con il pavimento rispettato.
Contro il riferimento: differenza settimanale t robusto -1,55 (A) e -1,08 (B). Settimana peggiore: 8 febbraio 2021 in tutte (-27,4% R, -23,6% A, -27,6% RB, -24,6% B).
Composto senza la settimana migliore: R +1.995%, A +1.139%, RB +1.973%, B +1.236%. Rischio di stop entro 52 settimane: mediana del primo stop alla settimana 25 (R), 29,5 (A), 23 (RB), 32 (B).

## Variante migliore e sua sensibilita' alle varianti vicine
Nessuna variante e' promettente. Fra le due, B ha il caso peggiore piu' corto (0,8 punti sul riferimento, meno dei 3 richiesti) e A no. La differenza viene dal 2021 (+206% e +224% contro +374%) e dal 2023 (+30% e +25% contro +51%); nel 2024 le sette parti fanno di piu' (+170% contro +139%). Non ho verificato il perche' del 2021. Nessuna variante vicina e' stata provata (non previste).

## Anomalie e possibili errori di motore o dati
* Nessun errore di motore o di dati trovato. Il simulatore con una parte riproduce la 187 (rendimento, spese, funding, stop).
* La discesa dentro la settimana nel caso peggiore e' calcolata con una definizione diversa dalla 187 (lettura 8 della verifica): il riferimento da' -53,3% invece di -51,8% (187, 208 settimane); tutte le colonne usano la stessa definizione.
* Le liquidazioni sono contate in giorni e ore sul conto intero con le posizioni delle parti sommate senza compensare le monete (prudente); il valore del conto per le parti a meta' settimana e' a valore di mercato (lettura 6).
* In B le variazioni saltate sono il 32% (7% sul conto intero): con 143 USDT per parte (214 al 300%) divisi su 10-20 monete per lato quasi ogni variazione piccola salta. Il «peso saltato» del file dei risultati e' una somma
  di frazioni del capitale di ogni decisione, non una quota del conto.
* Filtri dei minimi del 6 novembre 2026 applicati a tutto il 2021-2024 (come nella 148): i minimi di allora erano diversi.

## Varianti non previste che proporrei (non eseguite)
Nessuna con un perche' forte: il risultato dice che il giorno scelto non e' il problema (gli stop vengono dal paniere intero, come nella 187).

## Domande aperte
1. Le letture 1-10 di `risultati_centottantottesima/VERIFICA.md` valgono? In particolare: conto fermato al 23 dicembre 2024 (una settimana in meno) e conto dei minimi della 148 adattato al capitale che si compone (la 174 non ne ha uno).
2. La condizione di promettente guarda il rendimento composto l'anno: A e B restano sotto anche con altre letture ragionevoli (sono al 77% e 82%, serve il 95%).

## Ogni lettura delle regole che ho dovuto scegliere
Vedi `research/programma7/risultati_centottantottesima/VERIFICA.md` (punti 1-10).
