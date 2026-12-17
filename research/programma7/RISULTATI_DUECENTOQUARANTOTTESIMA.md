# Risultati prova 248 (SW): stagionalità a ritardi periodici di ogni moneta

## Riepilogo
Il cancello 0 passa per A e per B. Nessuna delle due varianti è promettente: dal 28 giugno 2021 al 23 dicembre 2024 (183 lunedì) A ha Sharpe -0,59 e B -0,01, contro 1,73 di F5 sugli stessi lunedì. Entrambe stanno sotto il 95° percentile del caso e hanno 3 anni negativi su 4. Le stagionalità per moneta si chiudono.

## La prova come è scritta e scala di tempo
Regole `DUECENTOQUARANTOTTESIMA.md` (commit dfc094e), citate non riformulate. A = media di R_j ai ritardi 4, 8, ..., 24 (long l'alto, short il basso). B = media dei 17 ritardi fuori stagione (short l'alto, long il basso). Quinti con entrata al 20% e uscita oltre il 40%, pesi di F5, esposizione 200%, ordini a limite, funding vero. Scala di tempo: settimanale, da lunedì a lunedì.

## Implementazione
`research/programma7/duecentoquarantottesima.py` (non committato). Importa `centonovantaseiesima.contesto`, `centottantanovesima.pesi, pesi_g1, quota_comune`, `duecentocinquesima.quota`, `duecentoventiquattresima.riferimento_g1` senza cambiarli. Si lancia con `cancello` e poi `prova`. Dati solo con `vault.pannello_sviluppo` e `vault.ore_sviluppo`; F5 da `programma6/risultati_controllo_parita/settimane_F5.csv.gz` e G1 da `risultati_prima/settimane_G1.csv.gz`, tagliati subito al 23 dicembre 2024. Seme 248 (+i per i giri del caso).

## Cancello 0 (scritto prima del calcolo dei rendimenti, `risultati_duecentoquarantottesima/cancello.json`)
Primo lunedì 28 giugno 2021 (18806), 183 lunedì, universo 70-100 monete.
1. Monete con il segnale: minimo 70, mediana 100, per A e B. Nessun lunedì sotto 40.
2. Stesso lato di F5/G1: A 28%/29%, B 25%/26% (soglia di stop 40%). Rango con il funding a 7 giorni: A +0,003, B -0,043 (soglia 0,5). Non sono il contrario di F5.
3. Rango con il totale a 24 settimane: A +0,429, B +0,773 (soglia 0,8: B passa per poco). Con la somma di R1..R4: A +0,182, B +0,161. A pesa 6 ritardi su 24, B 17 su 24.
Nessuna variante si ferma.

## Varianti provate
2 (A e B), più i 400 giri del caso (200 per variante, semi 248+i). Registro: `research/trials/duecentoquarantottesima.csv` (2 righe).

## Risultati (183 settimane, 28 giugno 2021 - 23 dicembre 2024)
| | A | B | F5 stessi lunedì | F5 + 20% Bitcoin |
|---|---|---|---|---|
| Rendimento annuo composto | -21,5% | -7,4% | +51,3% | |
| Discesa più grande | -62,6% | -48,3% | -26,9% | |
| Sharpe 365 giorni (52 sett.) | -0,59 | -0,01 | 1,73 | 1,91 |
| Per anno 2021/22/23/24 | +9,1 / -29,6 / -22,9 / -27,9% | -37,2 / -1,4 / -6,0 / +30,9% | | |
| Spese l'anno (punti) | 0,059 | 0,030 | | |
| Funding l'anno | -0,009 | +0,018 | | |
| Lordo l'anno | -0,138 | +0,046 | | |
| Costo medio per unità di giro | 0,043% | 0,042% | | |

Esame in vigore: A e B «NON PROMETTENTE». t robusto A -0,92, B -0,01; settimane efficaci 126 e 225; probabilità 0,00 per tutte e due; ogni anno positivo: no.
Contro il caso (200 giri): 95° percentile A 0,86, B 0,55; Sharpe vero -0,59 e -0,01, quindi sotto. Il vero sta sopra il 26% dei giri per A e il 73,5% per B.
Contro F5: correlazione A +0,04 (G1 0,00), B -0,14 (G1 -0,12); Sharpe dopo F5 A -0,65 (t dell'alfa -1,22), B +0,23 (t 0,43); beta verso Bitcoin A -0,14, B +0,13.
Senza la settimana migliore: A -61%, B -37%. Senza il 2021: A -61%, B +21%.
Nelle 10 settimane peggiori di F5 (somma -70,8%): A -31,9% (4 positive su 10), B +24,6% (7 su 10).
Il Sharpe corretto in vigore non è calcolabile in senso utile: la probabilità è 0,00.

## Variante migliore e sensibilità
Nessuna passa. B è la meno peggio ma ha Sharpe -0,01 e il 2021 a -37%. Non si provano ritardi diversi.

## Regola delle compagne (calcolata perché la correlazione con F5 è bassa; da mostrare, non decide)
Serie a esposizione 200% come sono, senza riscalare al 300% (vedi lettura 3). F5 sola: Sharpe 1,73, composto 327%, discesa -26,9%.
| Miscela | Sharpe | Composto | Discesa | Conta? |
|---|---|---|---|---|
| F5 80% + A 20% | 1,47 | 183% | -24,2% | no |
| F5 90% + A 10% | 1,63 | 248% | -25,5% | no |
| F5 80% + B 20% | 1,70 | 224% | -22,2% | no |
| F5 90% + B 10% | 1,75 | 274% | -24,4% | no |
Nessuna batte né F5 sola né F5 + 20% Bitcoin (Sharpe 1,91). Migliorano solo la discesa.

## Anomalie e possibili errori di motore o dati
Nessun errore del motore trovato. `research/programma6/buchi_archivio.json` risulta modificato nell'albero di lavoro: non l'ho scritto io; probabilmente lo riscrive un caricatore o un'altra istanza (non verificato). Il file di regole dice in sezione 9 `quarantasettesima_sw.py`, `risultati_quarantasettesima_sw/`: il brief indica `duecentoquarantottesima`, e ho usato questo.

## Varianti non previste che proporrei (non eseguite)
Nessuna. Il disegno originale con ritardi 6, 13, 26 settimane o finestre di 12 mesi è escluso dalle regole.

## Domande aperte
Nessuna che cambi i numeri.

## Chiuso prima del calcolo (letture scelte)
1. Verso: vale la nota della sezione 3, quindi A punteggio = A (long l'alto), B punteggio = -B (short l'alto), anche se la frase della sezione 4 dice il contrario per A.
2. Segnale nell'universo e minimo 40: il segnale conta solo per le monete dentro `ps["U"]`; un lunedì con meno di 40 monete con segnale salta (nessun caso).
3. Compagne: miscela sulle serie così come sono (esposizione 200%), senza riscalare F5 al 300%: l'ordinamento per Sharpe non cambia, la discesa assoluta sì. Seconda base = `riferimento_g1` applicato a F5 (80% F5 + 20% Bitcoin ribilanciato, 0,05% sullo spostamento).
4. Rango con F5 calcolato fra il segnale grezzo e il funding a 7 giorni grezzo; riportato anche l'allineamento punteggio contro -funding (stesso valore assoluto). «Quanto vale A dentro il totale» riportato come 6 ritardi su 24.
5. Caso: il segnale di ogni lunedì rimescolato fra le monete con segnale dentro l'universo, per ogni variante, stesso motore e costi a limite.
6. Primo lunedì 18806 verificato: 175 giorni dopo il 4 gennaio 2021, serve storia da 169 giorni prima.
7. Il paragrafo «promettente» richiede anche l'esame in vigore; il t robusto sotto 2 qui vale «no» in ogni caso.
