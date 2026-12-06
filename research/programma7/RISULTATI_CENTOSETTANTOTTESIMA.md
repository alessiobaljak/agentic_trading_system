# Risultati della prova 178: G1 e F5 con l'esposizione che cambia fra 200%, 300% e 400%

Esecutore: strategy-researcher. Non giudica la credibilità (la valuta backtest-auditor) e non propone paper o demo.

## Riepilogo
- **Esito secondo l'esame scritto prima: non promettente, per tutte e quattro le serie** (G1 A, G1 B, F5 A, F5 B). Il motivo è uno solo: la probabilità che non sia fortuna sta sotto 0,80 (0,72; 0,69; 0,72; 0,63). Il t robusto (3,61; 3,45; 3,95; 3,63) e ogni anno positivo passano.
- Il criterio del proprietario (rende più del 200% fisso, stop non più del 300% fisso, nessuna liquidazione) passa per tutte e quattro; la discesa a fine settimana è peggiore del 300% fisso solo per G1 A (-46,3% contro -40,5%).
- Nessuna dinamica rende più del 300% fisso con lo stesso periodo (capitale da 1.000: G1 77.766 a 300% contro 62.674 A e 45.416 B; F5 90.897 contro 88.666 A e 53.594 B); il guadagno sta fra il 200% e il 300% fisso, come il livello medio di esposizione (A ~297%, B ~266%).
- Rimescolando a caso i livelli di A, A sta nella metà bassa (G1: 39,5% dei casuali sotto A) o a metà (F5: 53,5%): sotto il 75° percentile in tutti e due. Il segnale non aggiunge niente alla sola leva media. Tabella per terzile: G1 sale piano con il funding atteso (0,12%, 0,13%, 0,20% al giorno); F5 no (1,38%, 0,62%, 1,33% a settimana).
- Parità: i 12 confronti con le serie di riferimento coincidono (differenza massima 4,9e-16) e i capitali finali al centesimo coincidono con `capitale_finale.csv`.
- Anomalia da sapere: nel codice della 158 (e in `capitale_finale.py`) la ripartenza dopo lo stop di G1 usa l'indice del giorno e non la data: G1 riparte di venerdì e non di lunedì. Riprodotta come scritto (la parità lo richiede), vedi sotto.

## La prova come è scritta (citata, non riformulata) e scala di tempo
Regole in `research/programma7/CENTOSETTANTOTTESIMA.md`, committate in 5b3faefc prima di ogni calcolo. Citazioni essenziali: «Ogni giorno di decisione (G1: ogni mezzanotte; F5: ogni lunedì) il peso si moltiplica per m(D) ∈ {1; 1,5; 2}, noto a quel momento»; regola 1: «FA(D) = − Σ_j W[D,j] · S7[D,j] / Σ_j |W[D,j]|», rango sui 180 giorni (G1) o 26 settimane (F5) precedenti, almeno 90 giorni o 13 settimane, soglie 1/3 e 2/3 con banda 0,05; regola 2: freno a m = 1 se la discesa del conto è ≥ 15%, si resta finché torna ≤ 10%. Varianti: A (solo regola 1), B (regole 1 e 2), per G1 e F5; riferimenti 200% e 300% fissi (e 400% descrittivo). Scala di tempo: G1 giornaliera, F5 settimanale, entrambe con candele a 1 ora dentro il blocco; esame sulle 300 settimane dal 4 gennaio 2021 al 4 ottobre 2026; capitale finale fino al 29 novembre 2026 (ultima settimana intera, come in `AGGIUNTA_CAPITALE_FINALE.md`, 308 settimane).

## Implementazione (file, commit)
- `research/programma7/centosettantottesima.py` (dati e funzioni delle prove 158 e 174 riusati, non modificati: `centosettantaquattresima.contesto` e `rapporti_orari`, `prima.universo_del_giorno`, `cinquantaseiesima.costo_limite`). Commit alla corsa: 5b3faefc più file nuovi non ancora committati (li committa la sessione principale).
- Il conto si fa **in avanti**, un giorno (G1) o una settimana (F5) alla volta, con spese a limite e a mercato ricalcolate sul portafoglio derivato di ogni blocco (stessa formula di `cinquantunesima.variazioni` e `terza.conto`); lo stop, la ripartenza, la liquidazione per ora e la garanzia sono la copia di `simula` della 158 e della 174. Seme 178 (rimescolamenti).
- Risultati in `research/programma7/risultati_centosettantottesima/` (`risultati.json`, `esame.json`, `parita.json`, `settimane_*`, `blocchi_*`, `PER_IL_PROPRIETARIO.md`).

## Varianti provate (numero totale, elenco, percorso del registro)
4 varianti vere: G1 A, G1 B, F5 A, F5 B. Più 6 serie di riferimento (200%, 300%, 400% per G1 e per F5; il 400% è descrittivo; i riferimenti non contano come prove). Registro: `research/trials/centosettantottesima.csv`: 16 righe: 6 parità (2 della prima corsa **non ok** per l'errore descritto sotto, tenute; 4 ok), 6 riferimenti, 4 varianti. Nessuna variante non prevista eseguita.

## Risultati
Tabella dal 4 gennaio 2021 al 29 novembre 2026, con stop, 1.000 USDT di partenza, spese a limite (in `PER_IL_PROPRIETARIO.md` nel testo semplice):

| Serie | Guadagno annuo | Capitale finale da 1.000 | Discesa fine settimana | Stop | Tempo a 200/300/400% | Spese annue (punti) |
|---|---:|---:|---:|---:|---|---:|
| G1 200% fisso | +67% | 20.405,32 | -28,8% | 0 | 100/0/0 | 6,4 |
| G1 300% fisso | +109% | 77.766,31 | -40,5% | 1 | 0/100/0 | 9,7 |
| G1 400% fisso | +160% | 282.152,71 | -44,8% | 2 | 0/0/100 | 13,2 |
| G1 A | +102% | 62.673,92 | -46,3% | 1 | 37/29/34 | 10,9 |
| G1 B | +91% | 45.415,54 | -34,3% | 0 | 57/20/23 | 9,5 |
| F5 200% fisso | +75% | 27.304,64 | -26,7% | 0 | 100/0/0 | 3,2 |
| F5 300% fisso | +115% | 90.897,10 | -40,5% | 3 | 0/100/0 | 5,0 |
| F5 400% fisso | +151% | 226.359,00 | -44,3% | 6 | 0/0/100 | 7,0 |
| F5 A | +114% | 88.666,06 | -34,1% | 1 | 36/29/35 | 5,5 |
| F5 B | +96% | 53.594,18 | -33,0% | 0 | 56/19/26 | 4,9 |

Sulle 300 settimane dell'esame (composto con stop, volte il capitale meno 1): G1 200% +17,5; 300% +66,6; 400% +234,7; A +51,4; B +37,0. F5 200% +20,5; 300% +63,0; 400% +141,6; A +60,2; B +36,0. Sharpe settimanale da equity (300 settimane): G1 1,97 / 1,96 / 1,97 / A 1,87 / B 1,82; F5 1,97 / 1,83 / 1,76 / A 1,87 / B 1,76 (i riferimenti a 200% e A/B hanno lo Sharpe di prima: la dinamica non alza la qualità, la abbassa un poco).
Esame in vigore (`asticella.esame`, 205 famiglie, t robusto, settimane efficaci): G1 A p 0,72 t 3,61; G1 B p 0,69 t 3,45; F5 A p 0,72 t 3,95; F5 B p 0,63 t 3,63; tutte NON PROMETTENTE. Riferimenti fissi (chiamata a parte): G1 200/300/400 p 0,77; F5 200 p 0,78, 300 p 0,67, 400 p 0,63; anche il 200% fisso sta sotto 0,80. Regola fino al 27 novembre (non ufficiale): p 0,37-0,48, non promettente; controllo con 13 ritardi: non passerebbe nessuna.
Criteri (300 settimane; uguale fino al 29 novembre): G1 A: composto 51,4 > 200% (17,5) sì, stop 1 ≤ 300% (1) sì, liquidazioni 0 sì, discesa peggiore del 300%; G1 B: sì, sì, sì, discesa -34,3% non peggiore; F5 A: stop 1 ≤ 3 sì, discesa -34,1% non peggiore; F5 B: stop 0 ≤ 3 sì, discesa -33,0% non peggiore. Liquidazioni con margine 1% e caso peggiore dell'ora: zero in tutte le serie con stop. Garanzia usata massima: G1 A e B 95%, F5 A e B 107% (oltre il 100%; F5 200% fisso 83%). Caso peggiore dentro la settimana: G1 A -58,9%, B -45,4%; F5 A -57,6%, B -49,4%.
Per anno (con stop, fino al 29 novembre): G1 A 2021 +261%, 2022 +60%, 2023 +8%, 2024 +160%, 2025 +177%, 2026 +40%; G1 B +251, +35, +1, +162, +177, +31; F5 A +336, +62, +41, +129, +111, +85; F5 B +336, +51, +35, +94, +88, +66. Il 2023 di G1 B è +1,2%: quasi zero.
Livello: A cambia m in 1.360 giorni su 2.156 (G1) e 196 settimane su 308 (F5), B in 919 e 137. Nei mesi dei grandi stop il livello medio di A è 200% (febbraio 2021), 276% / 260% (gennaio 2024), 300% / 320% (agosto 2026): il segnale non riduce l'esposizione prima degli stop; B resta a 200% in quei mesi (freno). Correlazione settimanale con il 200% fisso: A 0,96, B 0,95 (G1 e F5). A mercato contro a limite (composto 300 settimane): differenza -11,8 (G1 A), -12,3 (G1 B), -8,5 (F5 A), +0,13 (F5 B). Dal primo blocco con r disponibile (4 aprile 2021 G1, 5 aprile F5) il composto va da +12,1 (G1 200%) a +127 (400%), A +36,1, B +25,9; F5 +13,6, 400% +131,9, A +40,4, B +24,0.
Peso per moneta oltre il 60% a lunedì (300 settimane): G1 200% 0, 300% 5, 400% 25 giorni; A e B 0 (nei giorni a m = 2 i pesi non sono mai concentrati); F5 300% 1, 400% 3.

## Variante migliore e sua sensibilità alle varianti vicine
Per guadagno la migliore è F5 A (+114% l'anno, 88.666,06 da 1.000, un solo stop, discesa -34,1%) e per qualità l'unico confronto utile è con il 200% fisso: Sharpe uguale o più basso, probabilità 0,72 contro 0,78. Le varianti vicine (B, i fissi) mostrano che il freno (B) taglia la discesa e gli stop ; il freno (B) rende il 30-50% in meno di A in capitale finale; i fissi a 300% e 400% rendono di più ma con più stop. Non esiste una variante con lo Sharpe più alto del 200% fisso. Nessuna variante nuova provata dopo i numeri.

## Anomalie e possibili errori di motore o dati
1. **Ripartenza dopo lo stop di G1 di venerdì, non di lunedì** (`novantaseiesima.py` riga `fuori_fino = lun_ok(k + 3)` con `k` indice del giorno e non data; `capitale_finale.py` uguale). Prova: gli stop di G1 in `risultati_capitale_finale/stop_eventi.json` ripartono il 2024-01-19, 2024-01-12 e 2026-08-14, tutti venerdì; F5 riparte di lunedì. Le regole dicono «primo lunedì con data ≥ giorno dello stop + 3». Riprodotto com'è per la parità (G1 fissi 1,0e-16 contro capitale_finale); non corretto. Colpisce solo i 3 stop di G1 (A: 1, B: 0 nelle varianti, 300%: 1, 400%: 2). Propongo una correzione separata e un ricalcolo di G1 con la regola scritta, deciso dalla sessione principale.
2. **Prima settimana di F5**: nella 174 la serie parte dal mezzo di una serie più lunga, quindi la settimana del 4 gennaio 2021 paga solo la differenza dal portafoglio derivato della settimana prima (non l'apertura intera come G1). La prima corsa di parità (senza storia) differiva di 0,0022 (200%), 0,0061 (300%), 0,0143 (400%) sulla sola prima settimana ed è stata fermata dal controllo; ho aggiunto lo stato iniziale della storia (portafoglio derivato fino al 28 dicembre 2020 con m uguale a quello fisso, m = 1 per A e B): parità 4,9e-16. Le due righe «parita NON ok» restano nel registro.
3. Garanzia oltre il 100% per F5 A e B (107%) e per F5 400% (161%): solo descrittivo.
4. Il funding degli ultimi giorni è in parte stimato dal pannello (vale come nella aggiunta): non misurato qui.

## Varianti non previste che proporrei (non eseguite)
- Ricalcolo di G1 con la ripartenza dopo lo stop di lunedì (correzione dell'anomalia 1), per tutte le serie di G1 della 158, 174-aggiunta e 178.
- Un segnale con la discesa del conto (regola 2) da sola a 300%: B toglie i giorni a 400% ma toglie anche guadagno; solo se la sessione principale lo vuole come prova nuova con regole scritte.

## Domande aperte
1. Il criterio del proprietario (200% fisso, stop del 300% fisso) è superato da tutte e quattro, ma nessuna rende più del 300% fisso: si legge come richiesto («rende più del 200% fisso senza più stop del 300% fisso») e non come «meglio del 300% fisso». Va bene?
2. G1 riparte di venerdì dopo lo stop (anomalia 1): si accetta come è, o si corregge e si rifanno le serie di G1?
3. Letture delle regole che ho dovuto scegliere (elenco sotto): confermare.

### Letture delle regole che ho dovuto scegliere
- Storia per il rango: solo i blocchi dal 4 gennaio 2021 (nessun dato prima); i blocchi con FA non definito (nessun peso) non contano nei 90 giorni o 13 settimane.
- Finestra: i 180 giorni (26 settimane) di righe precedenti; la banda si aggiorna ogni blocco, anche mentre il conto è fuori dopo uno stop (non dipende dal conto); alla ripartenza m è lo stato della banda di quel giorno e la regola 2 riparte da zero.
- Regola 2: discesa dal massimo delle chiusure all'inizio dei blocchi della fase (non il massimo orario dello stop); si accende a ≥ 15%, si spegne a ≤ 10%, nel mezzo resta com'è; massimo azzerato alla ripartenza.
- Salto da 2 a 1 se r < 0,28 (due livelli).
- Esame sulle 300 settimane, capitale e tabella semplice sulle 308 (fino al 29 novembre); anno di ogni settimana = anno del suo lunedì (anche per G1, non il giorno come nella 158).
- «Stop scattati» = tutti gli stop del conto (e si scrive a parte quanti hanno superato il pavimento): F5 400% 1 (nelle 300 settimane); gli altri 0.
- A mercato: stessa decisione e stessi stop calcolati sull'equity a mercato (serie separata, non la stessa traiettoria della versione a limite).
- Rimescolamenti: blocchi di livello costante di A nelle 300 settimane (G1 202 blocchi, F5 118), ordine rimescolato, spese e stop ricalcolati, 200 prove, seme 178.
- Terzili: tagli sui valori FA delle 300 settimane (descrittivo, non un segnale in avanti); rendimento netto della base a 200% senza stop; t semplice.
