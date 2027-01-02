# Prova 382: risultati (solo 2021-2024)

## Riepilogo
**Non passa l'esame.** Valgono i punti 1, 2 e 4. Non vale il punto 3, in nessuna delle sue due parti. Il 2025-2026 non è stato aperto.

## La prova come è scritta
`TRECENTOTTANTADUESIMA.md` (salvata in git, ultimo salvataggio del repository al momento del calcolo: e7dcc0ca). Una versione (A): 80% base e 20% la serie salvata della 363 A, rifatte ogni lunedì. Basi F5, F5 con la tendenza, G1. Giudice `compagna` della 305, seme 382.

## Implementazione
`research/programma7/trecentottantaduesima.py` (non ancora committato). Numeri completi in `risultati_trecentottantaduesima/misure.json`, serie in `risultati_trecentottantaduesima/miscele_settimane.csv`.
Comando: `python3 -W ignore -m research.programma7.trecentottantaduesima`.

## Versioni provate
Una: A. Registro `research/trials/trecentottantaduesima.csv` (una riga per base e una per l'esame complessivo).

## Esame punto per punto
| Punto | Esito | Numero |
|---|---|---|
| 1. almeno due basi su tre, F5 compresa | vale | passano F5 e F5 con la tendenza; G1 no |
| 2. guadagno medio della compagna con F5 sotto -5% | vale | +4,08% a settimana, 21 settimane |
| 3a. guadagno di Sharpe accanto a F5 oltre il 99,9° percentile (2.000 rimescolamenti) | **non vale** | +0,254 contro 0,317; percentile 94,65; 107 casi su 2.000 uguali o migliori |
| 3b. punto 1 anche senza il 2021 | **non vale** | nessuna base passa dal 2022 |
| 4. discesa con la 363 ai prezzi peggiori | vale | miscela -25,8% contro F5 da sola -41,9% (letta a giorni) |

## Le tre basi (208 settimane)
Per ogni riga: Sharpe / discesa settimanale / composto (volte il capitale guadagnato; 28,2 = +2.820%) / anni negativi.

| | F5 | F5 con la tendenza | G1 |
|---|---|---|---|
| base | 2,040 / -40,5% / 28,21 / 0 | 2,186 / -33,7% / 90,56 / 0 | 1,794 / -43,8% / 16,10 / 0 |
| base con 20% Bitcoin | 2,200 / -26,1% / 19,39 / 0 | 2,321 / -21,8% / 51,82 / 0 | 1,927 / -28,4% / 12,00 / 0 |
| miscela 80/20 | 2,295 / -22,6% / 24,13 / 0 | 2,422 / -18,7% / 64,52 / 0 | 2,004 / -26,4% / 14,92 / 0 |
| miscela 70/30 (controllo) | 2,301 / -19,9% / 21,22 / 0 | 2,468 / -20,0% / 51,46 / 0 | 2,001 / -19,6% / 13,74 / 1 |
| guadagno di Sharpe / 95° del caso | 0,2545 / 0,2536 | 0,235 / 0,215 | 0,210 / 0,253 |
| correlazione settimanale | -0,12 | -0,14 | -0,04 |
| cinque criteri | tutti | tutti | manca quello contro il caso |

Guadagno della miscela sulla base, rendimento composto dell'anno (differenza):

| Anno | F5 | F5 con la tendenza | G1 |
|---|---|---|---|
| 2021 | +49,3 punti | +68,7 | +45,3 |
| 2022 | -39,8 | -73,9 | -37,2 |
| 2023 | +21,7 | +3,0 | +24,6 |
| 2024 | -19,3 | -51,1 | -22,2 |

## La compagna da sola (363 A, dai file salvati)
Composto +279%, Sharpe settimanale 0,84, discesa -78%.

| Anno | Netto composto | Somma dei giorni | Lordo | Spese | Funding pagato | Operazioni | Ore medie | Quota vinte |
|---|---|---|---|---|---|---|---|---|
| 2021 | +371% | +202% | +240% | 18,8% | 19,5% | 2.091 | 20,6 | 51% |
| 2022 | -70% | -100% | -91% | 14,3% | -4,7% | 1.590 | 21,7 | 47% |
| 2023 | +143% | +98% | +111% | 12,5% | 0,3% | 1.382 | 22,7 | 56% |
| 2024 | +14% | +33% | +56% | 16,2% | 7,1% | 1.795 | 22,0 | 51% |

Costo medio per lato fra 0,04% e 0,05%. Lordo, spese e funding sono somme dei giorni in quota del conto.

## I tre gruppi di settimane di F5
| Gruppo | Settimane | Media della compagna |
|---|---|---|
| F5 sotto -5% | 21 | +4,08% |
| F5 da -5% a sotto 0 | 57 | +1,83% |
| F5 da 0 in su | 130 | +0,33% |

Nel primo gruppo, anno per anno: 2021 +6,7% (6 settimane), 2022 -3,6% (5), 2023 +7,1% (3), 2024 +6,0% (7).

## Controlli scritti prima (informano)
"sì" = i cinque criteri restano veri.

| Serie della compagna | F5 | F5 con la tendenza | G1 |
|---|---|---|---|
| senza la settimana migliore (8 febbraio 2021, +30,2%) | no (0,169 contro 0,218) | no | no |
| senza la moneta che ha reso di più (ETC, 400 dei 2.861 USDT) | no (0,240 contro 0,244) | sì | no |
| senza entrambe | no | no | no |
| solo dal 2022 (156 settimane) | no (guadagno 0,121; discesa e base con Bitcoin no) | no | no |

## Discesa ai prezzi peggiori: come è stata letta
| Lettura | Miscela | F5 da sola |
|---|---|---|
| severa (vota): ogni posizione al suo minimo del giorno, sommate; F5 al peggiore fra chiusura di ieri e di oggi | -25,8% | -41,9% |
| come la severa, F5 alla chiusura di oggi | -25,8% | -41,9% |
| posizioni valutate al minimo della stessa ora | -25,5% | -41,9% |

Di F5 esiste solo il valore di fine giornata: la sua parte non è letta dentro il giorno. Il giorno peggiore della 363 da sola è -19,3% (severa) e -16,6% (stessa ora).
La ricostruzione torna con i file salvati: prezzi d'entrata (errore massimo 4e-16 su 5.698 uscite a tempo) e conto di fine giornata (scarto massimo 3e-15).

## Sensibilità alle versioni vicine
Non applicabile: una versione sola. La quota 70/30 è nella tabella sopra.

## Anomalie e possibili errori
1. Il criterio contro il caso di F5 con 200 rimescolamenti passa per 0,0009 (0,2545 contro 0,2536). Con 2.000 il 95° percentile è 0,2561: non passerebbe. Con F5 il punto 1 si regge quindi sull'estrazione.
2. La miscela fa meglio della base nel 2021 e nel 2023 e peggio nel 2022 e nel 2024, con tutte le basi. Senza il 2021 nessuna base passa.
3. Le regole dicono che il revisore del capitale aveva già visto l'esito dei cinque criteri di questa stessa combinazione (senza numeri): la prova non è vergine, come scritto nelle regole.
4. Un blocco ha fermato un mio comando che apriva anche il file di regole della 363. Non l'ho letto. Ho letto solo il suo programma.

## Versioni non previste che proporrei
Nessuna.

## Domande aperte
Nessuna che cambi l'esito.

## Non verificato
* La serie della 363 non è stata rifatta né riesaminata: si usa com'è (controllato solo che settimane, giorni e operazioni tornino fra loro).
* Conto da 10.000 USDT (regola 63 del metodo): non fatto, perché le regole dicono che la serie non si rifà.
* Discesa al minuto vera e propria: non riletta; la lettura severa sulle ore è almeno altrettanto severa per la parte della 363, ma non per F5.

## Letture delle regole scelte (scritte nel programma prima del calcolo)
1. Punto 4: la serie ai prezzi peggiori non è salvata; ricostruita da `operazioni_A.csv`, `giorni_A.csv` e dalle candele di un'ora. Vota la lettura severa; le altre danno lo stesso esito.
2. Punto 4: discesa sui giorni delle 208 settimane, picco sulle chiusure, miscela rifatta ogni lunedì; F5 da sola sulle chiusure giornaliere.
3. Punto 3: "oltre il 99,9° percentile" = guadagno maggiore del percentile, come il criterio della funzione; "anche senza il 2021" = funzione `compagna` sulle 156 settimane dal 3 gennaio 2022.
4. Controllo sulla moneta migliore: i "suoi giorni" sono quelli di calendario dall'entrata all'uscita; conto a inizio settimana dalla serie giornaliera.

## Fatti per la scheda
Nessuno.
