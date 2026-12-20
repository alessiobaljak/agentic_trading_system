# Risultati della prova 285: F5 con la tendenza sulle monete 101-150, 101-200 e 1-150

Periodo di sviluppo, fino al 29 dicembre 2024 (periodo chiuso non aperto). Numeri da `risultati_duecentottantacinquesima/tabella.json` e `esame.json`. Non è un giudizio di credibilità.

## Riepilogo
* **Esito secondo l'esame scritto prima: nessuna variante promettente.** A e B perdono soldi (e perdono anche contro F5 senza filtro dello stesso universo); C passa i punti 1 e 2 ma non l'esame (t robusto 2,75, probabilità che non sia fortuna 0,50) e non batte F5T delle prime 100.
* Nessuna delle tre è una compagna di F5T delle prime 100: A e B in nessuna miscela, C nemmeno (correlazione 0,85 con F5T 1-100).
* Il cancello zero sul motore passa: con le prime 100 senza tetto, F5 e F5T ridanno la 278 con differenza del capitale finale 0,0.
* Varianti provate: 3 (A, B, C), più 3 riferimenti F5 senza filtro, F5T 1-100 con tetto, 2 serie con scarto triplo, 2 righe di cancello zero, 3 righe di sintesi.

## La prova come è scritta e scala di tempo
Regole `research/programma7/DUECENTOTTANTACINQUESIMA.md` (commit 652e46b, sezione «Chiuso prima del calcolo») e `verifica_duecentottantacinquesima.md`: F5 al 300%, lunedì, stop orario del conto vero, filtro T1_s (le monete contro la tendenza a 20 giorni escono sempre, regola dei 5 per lato), tetto del 30% per moneta, universi per rango di volume ogni lunedì (`terza.pannello_settimane`): A = 101-150, B = 101-200, C = 1-150. A e B partono l'11 aprile 2022 (142 settimane), C dal 4 gennaio 2021 (208 settimane). Scala: settimanale con candele a 1 ora.

## Implementazione
`research/programma7/duecentottantacinquesima.py` (motore e misure importati dalle prove 257, 275, 278, 282, non toccati). Il commit scritto nei registri è 652e46b (il file non era ancora committato al lancio). Seme 0. Tempo 297 secondi.

## Varianti provate (3)
A (101-150), B (101-200), C (1-150), tutte F5T con tetto 30%. Registro: `research/trials/duecentottantacinquesima.csv` (14 righe).

## Risultati
Rendimento = composto sulla finestra (A e B dall'11 aprile 2022; C dal 2021). Sharpe sui giorni, 365 giorni. Discesa con le chiusure orarie.

| | giorni/settimane | rendimento | Sharpe | discesa | anni (2021, 2022, 2023, 2024) | stop | spese l'anno (punti) |
|---|---|---|---|---|---|---|---|
| A F5T | 142 sett. | -9,1% | 0,25 | -75% | n.a., -11,2%, -17,6%, +24,1% | 6 | 11,2 |
| A F5 stesso universo | 142 sett. | +14,2% | 0,37 | -69% | n.a., -0,7%, -16,8%, +38,2% | 4 | 10,0 |
| B F5T | 142 sett. | -20,1% | 0,14 | -71% | n.a., -11,2%, -32,0%, +32,3% | 4 | 11,8 |
| B F5 stesso universo | 142 sett. | +6,1% | 0,31 | -69% | n.a., -0,7%, -24,7%, +41,9% | 3 | 9,0 |
| C F5T | 208 sett. | +2.087% | 1,70 | -51% | +197%, +63%, +71%, +164% | 4 | 8,1 |
| C F5 stesso universo | 208 sett. | +1.817% | 1,94 | -38% | +412%, +37%, +32%, +107% | 2 | 5,2 |
| Rif. F5T prime 100 con tetto | 208 sett. | +8.401% | n.d. | n.d. | +221%, +152%, +221%, +227% | 2 | 7,2 |

C sul 2022-2024: F5T +636%, Sharpe 1,64, discesa -51%; F5 stesso universo +275%, Sharpe 1,48. Riferimenti 2022-2024 delle prime 100: F5T con tetto +2.550% (Sharpe 2,43, discesa -34%), F5T della 278 senza tetto +2.439% (Sharpe 2,28 su settimane), F5 della 278 +467%.

**Criteri della prova (sezione «Quando passa»)**

| criterio | A | B | C |
|---|---|---|---|
| 1 composto 2022-2024 sopra F5 stesso universo e 2 anni su 3 | no (-9% contro +14%) | no (-20% contro +6%) | sì (+636% contro +275%) |
| 2 ogni anno positivo (A e B: 2022 da aprile, 2023, 2024) | no (2022 e 2023 negativi) | no | sì |
| 3 esame in vigore (probabilità che non sia fortuna da 0,80, t robusto da 3) | no: probabilità 0,02, t 0,46 | no: 0,01, t 0,23 | no: 0,50, t 2,75, 154 settimane efficaci |
| 4 scarto triplo, ogni anno positivo (solo A e B) | no (2022 -11,5%, 2023 -18,1%) | no | non si applica |
| 5 quota nelle 5 settimane migliori sotto 60% | non misurabile: la somma del logaritmo della differenza contro F5 è negativa (-0,23), la quota esce -193% | non misurabile (somma -0,28) | no: 756% (somma del logaritmo della differenza +0,13, molto piccola; le 5 settimane contano più del totale); quota della serie sola 37% |
| Passa come strategia a sé | no | no | no |

Differenza contro F5 senza filtro dello stesso universo (media settimanale, t con settimane efficaci): A -0,1 punti, t -0,30; B -0,2 punti, t -0,77; C +0,2 punti, t 0,48 (2022-2024: +0,6 punti, t 1,25).

**Prova di stress (scarto triplo, solo A e B).** A: composto -11,0%, Sharpe 0,23, discesa -75%, anni -11,5%, -18,1%, +22,9%, spese 11,9 punti l'anno. B: composto -21,7%, Sharpe 0,12, discesa -72%, anni -11,5%, -32,4%, +31,0%, spese 12,5 punti. Lo scarto triplo cambia poco: il problema non sono le spese.

**Cancello contro F5T prime 100 e F5.** Quota di posizioni in comune sullo stesso lato con F5T prime 100: A 0,0, B 0,0 (per costruzione), C 0,735. Correlazione dei rendimenti settimanali con F5T prime 100 (con tetto): A 0,02, B 0,07, C 0,85; con F5T della 278 senza tetto: 0,02, 0,07, 0,85; con F5: 0,02, 0,12, 0,59; con G1: 0,10, 0,18, 0,56. C ha correlazione sopra 0,8 con F5T: non è una compagna. Differenza di C contro F5T 1-100 con tetto: -0,7 punti a settimana, t -1,98 (composto 2021-2024 +2.087% contro +8.401%).

**Miscele a quote fisse con F5T 1-100 con tetto, ribilanciate ogni lunedì senza costo in più, 2022-2024 (A e B da aprile 2022; Sharpe su 52 settimane, discesa sulle settimane).** Riferimenti sulla stessa finestra: F5T sola Sharpe 2,21 (A e B) o 2,24 (C), discesa -29,8%; F5T + 20% Bitcoin Sharpe 2,33 (A e B) o 2,34 (C), discesa -23,8%.

| miscela | A: Sharpe, discesa | B: Sharpe, discesa | C: Sharpe, discesa |
|---|---|---|---|
| 80/20 | 2,19, -27,6% | 2,15, -27,6% | 2,19, -27,0% |
| 70/30 | 2,09, -30,3% | 2,04, -30,3% | 2,15, -28,3% |
| 50/50 | 1,64, -36,6% | 1,61, -36,6% | 2,03, -32,0% |

In nessuna miscela Sharpe e discesa battono F5T da sola e F5T + 20% Bitcoin insieme (la 80/20 con A, B e C ha la discesa più bassa di F5T sola, ma lo Sharpe più basso, e peggiora l'anno 2023 di F5T sola: A 1,57 contro 2,23, B 1,46, C 1,89).

## Variante migliore e sensibilità
La migliore per ogni misura è C, ma solo contro F5 stesso universo e senza battere F5T 1-100. Fra le tre il risultato è coerente: più la lista è fuori dalle prime 100, peggio va (A e B negativi, C media fra buone e cattive). Il filtro non migliora le monete piccole: in A F5T perde più di F5 (-9% contro +14%) e in B (-20% contro +6%), al contrario del vantaggio visto nelle prime 100. A e B hanno 3-6 stop in 142 settimane, e la settimana peggiore ha il peso di una moneta all'83% (PEOPLE in A) o 58% (DENT in B) dopo la deriva dei prezzi, anche con il tetto del 30% il lunedì.

## Anomalie e possibili errori di motore o dati
* Nessun errore di motore trovato; cancello zero passato.
* Nell'esame di A e B il conto per anno passato a `asticella.esame` conteneva anche il 2021 a 0,0 (anno non attivo): la dicitura «anni non positivi 2021, 2022, 2023» include quindi il 2021 a torto. Il verdetto non cambia (t 0,46 e 0,23, probabilità 0,02 e 0,01: nessun criterio sfiorato).
* Criterio 5 per A e B: la quota non è misurabile perché la differenza totale contro F5 è negativa; la riga dice «sotto 60%» vero nel file, ma va letta come «non applicabile» (A e B falliscono comunque i criteri 1-4).
* Giorni-moneta riempiti dal pannello (nessuna candela oraria): A 756 su 17.794 (4,2%), B 1.981 su 25.074 (7,9%), C 1.122 su 69.321 (1,6%); nessuno oltre il 10%. Per i riferimenti F5 senza filtro: 854/19.586 (A), 2.338/29.162 (B), 1.486/93.912 (C).
* Lato con meno di 5 monete (filtro spento) nelle settimane attive: A 75 settimane i lunghi e 53 i corti su 142; B 64 e 50; C 44 e 55 su 208. Settimane con meno di 20 monete dopo l'inizio: 0. Settimane ferme prima dell'universo: 66 (A e B).
* Minimi degli ordini non applicati: peso minimo per moneta a 1.000 USDT: A 25,7, B 12,4, C 7,3 USDT; posizioni sotto 5 USDT: 0 in tutte (2.542, 3.582 e 9.903 posizioni).
* Il tetto del 30% tiene in contanti in media lo 0,0-2,3% dei corti (A 2,3%, B 1,9%, C 0%).
* Stop orario, non al minuto, come scritto nelle regole.

## Varianti non previste che proporrei (non eseguite)
Nessuna proposta nuova sull'universo 101-200. Se si vuole capire perché il filtro non aiuta fuori dalle prime 100, si potrebbe misurare quanti punti perde il lato lungo e quello corto di F5T nelle 101-200 contro F5 (scomposizione), ma è solo una misura, non una variante.

## Domande aperte
1. Le serie giornaliere di A e B hanno lo zero prima dell'11 aprile 2022 (universo assente): `ast.periodo` le taglia già dalla prima settimana operata; se la sessione principale le mette nel mazzo, va ricordato che A e B hanno 142 settimane e non 208.
2. Il criterio 5 per A e B va dichiarato «non applicabile» o «non passa»? Non cambia l'esito.
3. L'anno 2021 a 0,0 nell'esame di A e B: lo si lascia (il verdetto è lo stesso) o va rifatto l'esame con il solo 2022-2024? Non l'ho ripetuto per non aggiungere righe doppie al registro.

## Nomi dei file
Cartella `research/programma7/risultati_duecentottantacinquesima/`: `giorni_A_F5T.csv.gz`, `giorni_B_F5T.csv.gz`, `giorni_C_F5T.csv.gz` (le tre F5T, colonne giorno, rendimento, capitale_fine_giorno, 1.456 giorni); `giorni_A_F5.csv.gz`, `giorni_B_F5.csv.gz`, `giorni_C_F5.csv.gz` (riferimenti senza filtro); `giorni_P100_F5T_tetto.csv.gz` (F5T prime 100 con tetto); `giorni_A_F5T_stress.csv.gz`, `giorni_B_F5T_stress.csv.gz`; `tabella.json`, `esame.json`, `controlli.json`, `log.txt`.

## Letture delle regole che ho dovuto scegliere
* Le 9 scelte della sezione «Chiuso prima del calcolo» sono applicate come scritte.
* «Anni positivi» per A e B: 2022 (da aprile), 2023, 2024; il 2021 non entra nel criterio.
* Tetto: applicato anche ai riferimenti F5 senza filtro (punto 3); il cancello zero senza tetto.
* Miscele: ribilanciate sulle settimane (rendimenti settimanali), sulla finestra 2022-2024 (A e B da aprile 2022; C dal 3 gennaio 2022); Sharpe su 52 settimane, discesa sulle settimane. «Batte» = Sharpe più alto, discesa non più profonda, nessun anno peggiore di F5T sola.
* Quota nelle 5 settimane migliori: le 5 migliori per differenza contro F5 stesso universo, quota = somma dei logaritmi di quelle 5 sul totale (come nella 282).
* Costo dello stress: 0,05% + 3 volte lo scarto della moneta, anche per le spese di chiusura dello stop.
* Il confronto con G1 usa `base_G1.csv.gz` della 257 (non previsto dalle regole, solo accanto).
