# Risultati della prova 366 — la quota del volume su Coinbase come compagna (idea 405)

## Riepilogo
**Non passa.** Con nessuna delle tre basi il giudice delle compagne dice «passa» (ne servivano due, F5 compresa). L'altra condizione è rispettata:
nelle 21 settimane con F5 sotto −5% la strategia guadagna in media +0,66% a settimana. Solo 2021-2024 (208 settimane). Il periodo chiuso non è stato guardato.

## La prova come è scritta
`TRECENTOSESSANTASEIESIMA.md`: serie settimanale salvata della versione A della 362; 80% base e 20% compagna, rifatte ogni lunedì; basi F5, F5 con la tendenza, G1;
giudice `compagna` di `trecentocinquesima.py` con seme 366. Passa se almeno due basi su tre (F5 compresa) dicono «passa» e se con F5 sotto −5% la strategia guadagna in media.

## Implementazione
`research/programma7/trecentosessantaseiesima.py` (commit del repository al momento del calcolo: `bb1bcab9`; programma non ancora salvato in git).
Comando: `python3 -W ignore -m research.programma7.trecentosessantaseiesima`. File in `risultati_trecentosessantaseiesima/`: `misure.json`, `settimane_A.csv` (miscela con F5),
`miscela_F5T.csv`, `miscela_G1.csv`, `minuti_7_giugno.csv`. Il conto di A è stato rifatto con lo stesso codice e ridà la serie salvata (scarto sotto un miliardesimo).

## Versioni provate
Una (A). Nel registro `research/trials/trecentosessantaseiesima.csv`: `A-F5`, `A-F5T`, `A-G1` e `A` (esame). Nessuna riga di errore.

## Risultati per base
Sharpe su 52 settimane, discesa sui valori settimanali, guadagno composto 2021-2024.

| Base | Sharpe base / base+20% Bitcoin / miscela 80-20 | Discesa (stesso ordine) | Composto (stesso ordine) |
|---|---|---|---|
| F5 | 2,040 / 2,200 / 2,155 | −40,5% / −26,1% / −30,4% | +2821% / +1939% / +1870% |
| F5 con la tendenza | 2,186 / 2,321 / 2,285 | −33,7% / −21,8% / −27,9% | +9056% / +5182% / +5004% |
| G1 | 1,794 / 1,927 / 1,929 | −43,8% / −28,4% / −33,9% | +1610% / +1200% / +1175% |

| Condizione | F5 | F5 con la tendenza | G1 |
|---|---|---|---|
| a. Sharpe almeno +0,10 sulla base | sì (+0,115) | **no** (+0,099) | sì (+0,135) |
| b. discesa non più grande della base | sì | sì | sì |
| c. non più anni negativi | sì (0 e 0) | sì (0 e 0) | sì (0 e 0) |
| d. meglio della base con il 20% di Bitcoin (Sharpe e discesa) | **no** (Sharpe e discesa peggiori) | **no** (Sharpe e discesa peggiori) | **no** (Sharpe +0,002, discesa peggiore) |
| e. guadagno di Sharpe sopra il 95° percentile del caso | **no** (0,115 contro 0,157; percentile 14) | **no** (0,099 contro 0,127; percentile 36) | **no** (0,135 contro 0,162; percentile 42) |
| Esito | no | no | no |

### Per anno (composto: miscela, e differenza dalla base in punti)
| Base | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|
| F5 | +304,2% (−111,6) | +53,6% (−3,6) | +51,0% (+0,2) | +110,2% (−28,8) |
| F5 con la tendenza | +206,3% (−54,3) | +118,2% (−22,2) | +158,2% (−33,6) | +195,8% (−66,2) |
| G1 | +248,3% (−85,4) | +49,5% (−1,7) | +14,7% (+7,9) | +113,4% (−30,6) |

### La compagna da sola (serie salvata)
Sharpe 1,36; composto +172%; discesa settimanale −10,9%; anni +27,2%, +32,6%, +40,7%, +14,9%. Operazioni 2209; spese 273 USDT; funding pagato 67 USDT (su 1.000 iniziali);
costo medio per lato 0,07%.

### I tre gruppi di settimane (media settimanale)
| F5 nella settimana | Settimane | Strategia | F5 | Miscela | Settimane della strategia in guadagno |
|---|---|---|---|---|---|
| sotto −5% | 21 | +0,66% | −9,22% | −7,24% | 57% |
| da −5% a sotto 0 | 57 | +0,49% | −2,05% | −1,54% | 58% |
| da 0 in su | 130 | +0,51% | +5,34% | +4,38% | 53% |

## Controlli scritti prima (informano)
* **Miscela 70/30**: Sharpe 2,221 con F5 (discesa −25,0%), 2,346 con la tendenza (−24,9%), 2,009 con G1 (−28,4%).
* **Correlazione settimanale** della strategia con le basi: 0,08 (F5), 0,03 (tendenza), 0,01 (G1).
* **Senza UNFI** (18 operazioni, −6,9 USDT in quattro anni), **senza la settimana migliore** (18 novembre 2024, +11,4%) e senza entrambe:

| Base | senza UNFI: Sharpe | senza settimana migliore | senza entrambe | passa |
|---|---|---|---|---|
| F5 | 2,157 | 2,153 | 2,154 | mai |
| F5 con la tendenza | 2,285 | 2,281 | 2,281 | mai |
| G1 | 1,928 | 1,926 | 1,925 | mai |

* **7 giugno 2022 minuto per minuto** (minuti già in casa, niente scaricato). UNFI era venduta, peso 7,0% del conto di A a mezzanotte; da 3,415 è salita fino a 43,9 e ha chiuso a 18,78.
  La fetta di A da sola scende fino a **−80,3%** (23:18; −82,7% al prezzo peggiore del minuto) e chiude il giorno a −31,3%. La miscela, con la base ferma,
  scende fino a **−15,8%** (F5), −15,4% (tendenza), −15,8% (G1), e chiude a circa −6%. Nel conto giornaliero di A quel giorno è −31,1%
  (la piccola differenza è il regolamento del funding della mezzanotte dopo, che qui non conto). Alla chiusura dell'ora la discesa dentro il giorno non si vedeva.

## Sensibilità alle versioni vicine
Non eseguite versioni in più (le B e C della 362 non si provano, per le regole). La 70/30 e le serie di controllo sono qui sopra.

## Anomalie e possibili errori
* La condizione (a) con F5 con la tendenza manca per 0,001 di Sharpe; non cambia l'esito (falliscono anche d ed e, e F5).
* Il conto di A non simula la liquidazione. Il 7 giugno 2022 la sua fetta, se fosse un conto a parte, avrebbe perso oltre l'80% dentro il giorno: con garanzia isolata o in comune
  la liquidazione va verificata. La miscela al minuto presume che la garanzia sia in comune o che la fetta regga.
* Un mio primo comando che guardava direttamente la cartella della 362 è stato fermato dal blocco delle prove indipendenti: non ha mostrato niente. I file della 362 sono poi stati letti solo dal programma.

## Versioni non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
Nessuna.

## Letture delle regole che ho scelto (toccano solo i controlli che informano)
1. «Diviso in parti uguali sui suoi giorni»: dal giorno d'entrata a quello prima dell'uscita; il conto a inizio settimana è quello della domenica sera di A.
2. Settimana migliore: quella della serie di A, messa a zero (restano 208 settimane); ho riportato anche «senza entrambe».
3. Al minuto: le altre monete valgono la chiusura dell'ora in corso (con quella dell'ora già chiusa cambia meno di 0,1 punti), funding a ogni regolamento del giorno.
4. Seme 366: impostato sulla funzione della 305 dal programma, senza toccare il suo file.

## Fatti per la scheda
* Il 7 giugno 2022 UNFIUSDT è passata in un giorno da 3,415 a un massimo di 43,9 USDT (circa 13 volte) e ha chiuso a 18,78.
