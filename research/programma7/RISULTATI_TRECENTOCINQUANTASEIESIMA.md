# Prova 356 — risultati (calcolata il 1° gennaio 2027, solo 2021-2024)

## Riepilogo
**Non passa.** Nessuna delle tre basi soddisfa i criteri (ne servivano due, F5 compresa). La miscela 80/20 alza lo Sharpe di meno di 0,10, resta sotto la base con il 20% di Bitcoin e non supera il 95° percentile del caso. La seconda condizione (strategia in guadagno in media nel primo gruppo di settimane) è soddisfatta, di poco.

## La prova come è scritta
80% base e 20% la serie settimanale della 349 A com'è salvata, quote rifatte ogni lunedì; basi F5, F5 con la tendenza (F5T), G1; giudice `compagna` di `trecentocinquesima.py` con seme 356; tre gruppi di settimane secondo F5. 208 settimane, 2021-01-04 / 2024-12-29.

## Implementazione
`research/programma7/trecentocinquantaseiesima.py`; misure complete in `research/programma7/risultati_trecentocinquantaseiesima/misure.json`. Regole al salvataggio `88a3a1e2`; il codice non è ancora salvato in git. `tests/test_vault.py`: 4 superati.

## Versioni provate
Una sola (A), su tre basi: tre righe nel registro `research/trials/trecentocinquantaseiesima.csv`, precedute da due righe `errore` (due lanci fermati sui nomi delle colonne di `operazioni_A.csv`, prima di ogni miscela).

## Risultati per versione e per anno

| Base | | Sharpe | Discesa | Composto | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|
| F5 | base | 2,040 | -40,5% | +2821% | +415,7% | +57,2% | +50,8% | +139,0% |
| F5 | con 20% Bitcoin | 2,200 | -26,1% | +1939% | +315,1% | +20,1% | +70,1% | +140,5% |
| F5 | miscela 80/20 | 2,110 | -33,4% | +1736% | +291,7% | +55,7% | +48,1% | +103,3% |
| F5 | miscela 70/30 | 2,133 | -29,7% | +1331% | +238,3% | +54,6% | +46,4% | +86,8% |
| F5T | base | 2,186 | -33,7% | +9056% | +260,6% | +140,4% | +191,8% | +261,9% |
| F5T | con 20% Bitcoin | 2,321 | -21,8% | +5182% | +215,2% | +70,9% | +190,9% | +237,2% |
| F5T | miscela 80/20 | 2,245 | -29,5% | +4652% | +197,7% | +120,8% | +152,8% | +185,9% |
| F5T | miscela 70/30 | 2,269 | -27,4% | +3244% | +167,6% | +110,9% | +134,5% | +152,7% |
| G1 | base | 1,794 | -43,8% | +1610% | +333,7% | +51,1% | +6,9% | +144,0% |
| G1 | con 20% Bitcoin | 1,927 | -28,3% | +1200% | +252,6% | +17,0% | +30,1% | +142,1% |
| G1 | miscela 80/20 | 1,888 | -36,9% | +1091% | +238,8% | +51,5% | +12,6% | +106,2% |
| G1 | miscela 70/30 | 1,928 | -33,2% | +878% | +197,2% | +51,2% | +15,2% | +88,9% |

### Criteri

| Criterio | F5 | F5T | G1 |
|---|---|---|---|
| Sharpe +0,10 sulla base | no (+0,070) | no (+0,058) | no (+0,093) |
| discesa non più grande | sì | sì | sì |
| anni negativi non di più | sì (0 e 0) | sì (0 e 0) | sì (0 e 0) |
| meglio della base con 20% Bitcoin | no (2,110 contro 2,200; discesa 33,4% contro 26,1%) | no (2,245 contro 2,321; 29,5% contro 21,8%) | no (1,888 contro 1,927; 36,9% contro 28,3%) |
| oltre il 95° percentile del caso | no (0,070 contro 0,111; percentile 39,0) | no (0,058 contro 0,091; 39,0) | no (0,093 contro 0,111; 75,5) |
| `passa` | no | no | no |

### Tre gruppi di settimane (media a settimana)

| Gruppo (F5) | Settimane | Strategia | F5 / miscela | F5T / miscela | G1 / miscela |
|---|---|---|---|---|---|
| sotto -5% | 21 | +0,04% | -9,22% / -7,37% | -6,31% / -5,04% | -5,92% / -4,73% |
| da -5% a 0 | 57 | +0,74% | -2,05% / -1,49% | -1,15% / -0,77% | -2,36% / -1,74% |
| da 0 in su | 130 | +0,23% | +5,34% / +4,32% | +5,56% / +4,49% | +4,49% / +3,64% |

## Controlli scritti prima (informano)
* Correlazione settimanale: F5 0,019; F5T 0,015; G1 -0,049.
* Guadagno della miscela anno per anno (punti percentuali, miscela meno base): F5 -124,0 / -1,5 / -2,7 / -35,7; F5T -62,9 / -19,6 / -39,0 / -76,0; G1 -94,9 / +0,3 / +5,7 / -37,8.
* Senza le cinque monete più ricche (STORJ, MATIC, MASK, FET, FTM): miscela F5 Sharpe 1,998 (base 2,040; -0,042), F5T 2,158 (-0,028), G1 1,765 (-0,029); discese 34,8%, 30,3%, 38,4%; nessuna passa. La somma dei contributi delle cinque è 0,862, quella di tutte le monete 0,679: il resto, insieme, è in perdita.

## Sensibilità alle versioni vicine
Solo la miscela 70/30, prevista dalle regole (tabella sopra): Sharpe un poco più alto, sempre sotto la base con il 20% di Bitcoin.

## Anomalie e possibili errori
* Due lanci falliti (righe `errore` nel registro): il programma cercava nomi di colonna sbagliati.
* La somma dei contributi per moneta ricostruiti (0,679) non coincide con la somma delle settimane della strategia (0,729): è l'approssimazione del contributo spalmato sui giorni. Riguarda solo il controllo delle cinque monete.
* All'inizio un mio comando che avrebbe mostrato a schermo le prime righe dei file della 349 è stato fermato dal blocco delle prove indipendenti; non ha mostrato niente. Le serie sono state lette solo dal programma, come scrivono le regole.

## Versioni non previste che proporrei
Nessuna.

## Domande aperte
Nessuna.

## Letture delle regole scelte
* «Contributo» di una moneta (le regole non dicono come ripartirlo nelle settimane): netto di ogni operazione diviso in parti uguali sui giorni da apertura (compresa) a chiusura (esclusa), diviso per il conto all'inizio di quella settimana; le cinque più ricche sono quelle con la somma più alta di questi contributi.
* «Primo gruppo»: F5 sotto -5% (stretto); gli stessi tre gruppi, definiti su F5, per tutte le basi.

## Che cosa non è verificato
La serie della 349 A è presa com'è: non è stata rifatta né controllata. Nessuna revisione indipendente. Nessun test automatico dedicato al programma di questa prova.

## Fatti per la scheda
Nessuno.
