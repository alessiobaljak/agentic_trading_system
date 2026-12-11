# Risultati della prova 186 (F5 ordinata per funding diviso volatilità)

## Riepilogo
Non promettente. Né A né B battono il riferimento (F5 ricalcolata) in composto, e nessuna supera l'esame in vigore (t robusto 2,79 e 2,92 sotto 3; probabilità che non sia fortuna 0,11 e 0,21 sotto 0,80). Solo periodo di sviluppo: dal 4 gennaio 2021 al lunedì 23 dicembre 2024 (208 settimane). Il periodo chiuso non è stato aperto.

## La prova come è scritta e scala di tempo
Regole `research/programma7/CENTOTTANTASEIESIMA.md` (commit 7b9ce77). Segnale A = −S7/(sig + 0,001·mediana di sig dell'universo del lunedì); B = media dei ranghi di −S7 e di −S7/sig; banda 20%/40%, pesi inverso della volatilità, esposizione 200% (m = 1), quantità ferme dal lunedì al lunedì, ordini limite, funding vero. Scala di tempo: settimanale (lunedì a lunedì), spese a limite con le candele a 1 ora.

## Implementazione
`research/programma7/centottantaseiesima.py` (usa `centosettantaquattresima.conta` e `centottantatreesima.nw_t` così come sono; dati solo da `research/src/vault.py`: `pannello_sviluppo`, `ore_sviluppo`, `controlla_serie` prima di ogni salvataggio). Eseguito col commit di partenza 7b9ce77; il codice non è ancora committato. Seme 186 (nessun elemento casuale). Esame: `asticella.esame` con il mazzo di prove tagliato ai lunedì fino al 25 dicembre 2024 (319 serie).

## Varianti provate
3 righe in `research/trials/centottantaseiesima.csv`: riferimento, A, B (nessuna fallita). Le varianti previste sono 2 (A e B).

## Risultati (sviluppo, 208 settimane, spese a limite)
| | composto | annuo | discesa | Sharpe 52 sett. | spese/anno | funding incassato/anno | costo per unità di giro |
|---|---|---|---|---|---|---|---|
| riferimento | +982% | 81,7% | −26,7% | 2,10 | 3,14% | 20,4% | 0,04% |
| A | +432% | 52,1% | −21,3% | 1,42 | 2,63% | 18,3% | 0,04% |
| B | +528% | 58,5% | −25,3% | 1,59 | 3,01% | 19,7% | 0,04% |

Per anno (composto) 2021 / 2022 / 2023 / 2024: riferimento +217% / +37% / +33% / +88%; A +212% / +5% / +12% / +45%; B +168% / +15% / +18% / +72%. Ogni anno positivo per tutte.
Spese per anno 2021-2024: riferimento 2,9/3,3/2,8/3,5%; A 3,1/2,6/2,1/2,8%; B 2,9/2,8/2,6/3,7%. Funding incassato per anno: riferimento 27,5/23,5/16,6/14,0%; A 23,8/23,6/15,3/10,4%; B 26,1/23,7/16,4/12,7%.
Contro il riferimento, stessi lunedì: quota delle monete del riferimento scelte anche dalla variante (con lo stesso lato): A 0,70, B 0,83. Differenza settimana per settimana (t robusto): A −1,21, B −1,65. Senza la settimana migliore di ciascuno: riferimento +812%, A +358%, B +418% (restano sotto il riferimento).
Esame in vigore: A t 2,79, settimane efficaci 200, probabilità 0,11; B t 2,92, settimane efficaci 176, probabilità 0,21.
G1 sugli stessi lunedì (serie 57 del mazzo): composto +636%, Sharpe 1,84; correlazione con A 0,47, con B 0,69. Il riferimento F5 sta sopra G1 in questo periodo.
Ordini a limite del riferimento 12.637 su 12.960, senza candele 125 (A 102, B 111).

## Variante migliore e sensibilità
La migliore è B (più vicina al riferimento, quota in comune 0,83), ma non batte F5 né passa l'esame. A, che si sposta di più (0,70 in comune), rende meno: cambiare l'ordinamento verso il rischio peggiora in modo regolare, non c'è un tratto in cui migliora. Ordinare per funding diviso volatilità non aggiunge nulla a F5 nel periodo di sviluppo; il rendimento perso è soprattutto 2022-2024.

## Anomalie e possibili errori
- Nessun errore di motore o di dati visto. Non ho fatto il controllo di parità del riferimento con le serie F5 già registrate (contengono anche il periodo chiuso, non le ho aperte).
- Il mazzo dell'esame contiene alcune prove «senza serie» (solo Sharpe, `soli`) il cui numero è stato calcolato su tutto il periodo, compreso il chiuso: non si può tagliare. Influenza solo la dispersione V dell'esame, non le serie di A e B. Da far notare al revisore.
- Il t robusto di A e B è appena sotto 3; la probabilità è bassa perché lo Sharpe è minore del riferimento.

## Varianti non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
1. B: la media dei ranghi e poi `pesi_banda` ordina di nuovo (rango del rango): è giusto? (Letta così.)
2. «Regge senza la settimana migliore»: letto in modo severo (composto della variante senza la sua migliore settimana sopra quello del riferimento senza la sua). In modo lasco (solo positivo) reggono tutte e due, ma non cambia l'esito perché non battono il riferimento.
3. Il numero «soli» dell'esame (vedi anomalie) tocca il periodo chiuso in modo indiretto: va bene?

## Letture delle regole che ho dovuto scegliere
1. Universo del lunedì per mediana di sig e per i ranghi = monete dell'universo con segnale e sig finiti e sig > 0 (lo stesso insieme di `pesi_banda`).
2. Rango = rango percentuale con la media sui pari merito, come `pesi_banda`.
3. B usa −S7/sig senza il termine 0,001 (come scritto).
4. Periodo: lunedì dal 4 gennaio 2021 al 23 dicembre 2024; il lunedì 30 dicembre 2024 esce perché la settimana finisce nel 2025.
5. Riferimento a m = 1 (200%), come scritto nelle regole, non al 300% oggi in uso.
6. Esame con serie nette a limite; anno positivo sul composto per anno; mazzo tagliato ai lunedì fino al 25 dicembre 2024.
7. «Quota in comune» = media per settimana di |monete e lato in comune| / |monete del riferimento|.
8. «Costo medio» = spese totali / giro totale.
9. Composto del riferimento ricalcolato ma non confrontato con la tabella ufficiale (vedi anomalie).

## Riga 186 proposta
`186: CV: F5 per carry per unità di rischio (funding a 7 giorni diviso volatilità a 30): NON PROMETTENTE. A (segnale diviso) +432% in 208 settimane contro +982% di F5, t 2,79, probabilità 0,11; B (media dei ranghi) +528%, t 2,92, probabilità 0,21; sviluppo fino al 23 dicembre 2024, periodo chiuso non aperto; 2 varianti, famiglia di F5.`
