# Risultati prova 174: F5 con la leva più alta (200%, 300%, 400%)

## Riepilogo
* Esito secondo l'esame scritto prima (`asticella.esame`, in vigore dal 27 novembre): **nessuna delle due varianti è promettente**. A (300%): probabilità che non sia fortuna 0,67, t robusto 3,72; B (400%): 0,63 e 3,66; soglia 0,80. Anche F5 con lo stop, accanto, sta a 0,78 (t 4,01): sotto la soglia di poco.
* Criterio per il conto vero (punto 2): nessuna liquidazione (0 in tutte, margine 1% e 2,5%, con e senza stop) ma **stop 3 volte (A) e 6 volte (B) contro un massimo di 2**: non adatte. Peso per moneta oltre il 60%: A in 1 lunedì (66%), B in 3 lunedì (87%).
* Sul passato il composto con lo stop supera F5 con lo stop (F5 +2054%, A +6298%, B +14157%); il giudizio descrittivo "rende di più" richiede anche i criteri del punto 2, che non sono rispettati. Nessun PASS.
* Controllo di parità: il primo controllo non regge (51 settimane diverse dal 27 febbraio 2023); il secondo (paper.json, 71 valori mensili) regge con differenza 0,0000. Valido secondo le regole.
* Parte 2 (in avanti): leggibile; parità con paper.json entro 5e-7 (massimo 4,7e-7). Il conto per ora in avanti NON è eseguibile: le candele a 1 ora di 41 monete finiscono l'11 novembre.
* Avviso: oltre il 200% si cambiano i limiti fissi; decide solo il proprietario.

## La prova come è scritta (citata, non riformulata) e scala di tempo
Regole in `research/programma7/CENTOSETTANTAQUATTRESIMA.md`, committate in dffc0757 prima di ogni calcolo (nessuna modifica dopo). Citazione: «pesi ×1,5 (esposizione lorda 300%, garanzia 60%, A) e ×2 (400%, 80%, B) sulle stesse scelte di F5, ribilancio solo il lunedì, con lo stop del conto vero (−35% dal massimo, fuori fino al primo lunedì almeno 3 giorni dopo), liquidazione e garanzia usata misurate con le candele a 1 ora, esame in vigore dal 27 novembre + nessuna liquidazione + stop al massimo 2 volte in 5,75 anni». Scala di tempo: settimanale (300 settimane, lunedì dal 4 gennaio 2021 al 28 settembre 2026) con conto per ora (168 ore) dentro la settimana; seme 174.

## Implementazione (file, commit)
* `research/programma7/centosettantaquattresima.py` (parte 1: parità, conti, conto per ora, stop, esame), `centosettantaquattresima_avanti.py` (parte 2), `centosettantaquattresima_testo.py` (scrive PER_IL_PROPRIETARIO.md dai json). Struttura copiata da `novantaseiesima.py`.
* Commit di partenza 3dec772f (regole dffc0757). I file nuovi non sono ancora committati: li committa la sessione principale.
* Risultati in `research/programma7/risultati_centosettantaquattresima/`: `parita.json`, `esame.json`, `risultati.json`, `avanti.json`, `avanti_settimane.csv`, `avanti_bot_istantanee.csv`, `settimane_{F5,A,B}[_senza_stop].csv.gz`, `ore_{F5,A,B}_con_stop.csv.gz`, `PER_IL_PROPRIETARIO.md`.

## Varianti provate
2 varianti (A, B) più il riferimento F5 con lo stop e il controllo di parità: 7 righe in `research/trials/centosettantaquattresima.csv` (parita, F5_con_stop_riferimento, A, B, avanti_F5, avanti_A, avanti_B). Nessuna fallita o interrotta. Sensibilità descrittive dello stop (ripartenza al primo lunedì dopo, dopo 28 giorni, mai) e margine 2,5%: non sono varianti.

## Risultati (con stop; a limite, come il bot)
| | F5 (200%) | A (300%) | B (400%) |
|---|---|---|---|
| Settimane | 300 | 300 | 300 |
| Composto sul periodo | +2054% | +6298% | +14157% |
| Annuo composto | +70,6% | +106,1% | +137,0% |
| Discesa fine settimana | −26,7% | −40,5% | −44,3% |
| Discesa dentro, chiusure orarie / caso peggiore | −28,7% / −46,3% | −45,9% / −69,3% | −48,9% / −92,2% |
| Sharpe su 52 settimane (equity con stop) | 1,97 | 1,83 | 1,76 |
| t robusto / probabilità che non sia fortuna | 4,01 / 0,78 | 3,72 / 0,67 | 3,66 / 0,63 |
| Spese / funding incassato annui (punti) | 3,3 / 24,7 | 5,1 / 36,6 | 7,1 / 48,7 |
| Stop scattati | 0 | 3 (8 feb 2021, 8 gen 2024, 3 ago 2026) | 6 (4 gen 2021 sotto il pavimento, 8 feb 2021, 18 dic 2023, 18 mar 2024, 12 mag 2025, 3 ago 2026) |
| Liquidazioni 1% / 2,5% | 0 / 0 | 0 / 0 | 0 / 0 |
| Garanzia massima in settimana, ore oltre 100% | 83%, 0 | 135%, 9 (dal 8 feb 2021) | 161%, 562 (dal 4 gen 2021) |
| Senza stop: composto / annuo | +2054% / +70,6% | +8151% / +115,4% | +27700% / +166,1% |
| Settimana peggiore / giorno peggiore | −14,7% / −10,4% | −27,4% / −15,1% | −36,4% / −19,6% |
Ogni anno è positivo con lo stop in tutte e tre (A 2026: +7%, la più bassa). Anni, ore peggiori, controlli descrittivi: `risultati.json` e `PER_IL_PROPRIETARIO.md`. Ordini a limite per m (variazioni, eseguite, senza candele): 19051, 18681/18676/18676, 25. Monete-settimana senza candele nella parte 1: 0 su 15173. Spese per m rispetto a F5: A 1,52× (limite), B 2,06×. Coerenza lordo e funding: differenza massima 1,1e-16.
Parità (numeri di oggi accanto alle tabelle, F5 a mercato/limite): Sharpe 1,91/1,97 contro 1,88/1,94; annuo 56,0%/57,7% contro 55,4%/56,9%; discesa −26,9%/−26,7% (uguale); spese annue 4,93%/3,26% contro 4,93%/3,48%.
Sensibilità dello stop (composto): A 1 settimana fuori +5780% / 28 giorni +3823% / mai +3,8%; B +14157% / +6156% / −36%. Il risultato dipende molto dalla regola di ripartenza.

## Variante migliore e sua sensibilità
Per composto B (400%), ma nessuna supera l'esame né i criteri del punto 2, quindi non c'è una "migliore" in senso di promozione. Sensibilità alla variante vicina: da A a B il composto con stop più che raddoppia, ma gli stop passano da 3 a 6 e la discesa dentro la settimana nel caso peggiore da −69% a −92%.

## Anomalie e possibili errori di motore o dati
1. Candele a 1 ora: per 41 monete in portafoglio nelle settimane del 9, 16 e 23 novembre `es.ore_di` finisce all'11 novembre 00:00 (22-26 monete per settimana). Perciò la parte 2 non ha il conto per ora; e le spese a limite delle settimane del 16 e 23 novembre e della settimana in corso ripiegano a mercato per quelle monete (quanto pesa, non misurato). Non corretto, segnalato.
2. Primo controllo di parità non regge: lordo, funding, giro e monete cambiano in 51-56 settimane a partire dal 27 febbraio 2023 rispetto alle tabelle di ottobre (anteriori alle correzioni del pannello del 27 novembre, come previsto dalle regole). Il secondo controllo regge esattamente.
3. Caso peggiore dell'ora, 10 ottobre 2025 ore 21 UTC: −47%/−70%/−92% in un'ora; è un limite alto (minimi e massimi di tutte le monete sommati nella stessa ora), non una perdita avvenuta (chiusure: −5,4%/−8,3%/−11,4% il 12 febbraio 2021 ore 19).
4. Il caso peggiore a 400% supera il 90% senza dare liquidazione con margine 1%: la garanzia oltre il 100% (562 ore) non è considerata liquidazione dalla regola scritta.
5. Il paper del bot: l'ultima istantanea nel repository è del 5 dicembre 03:50 UTC (equity 11.940,93), non quella delle 19:55 citata dalle regole; i file `ops/results/*stato*` arrivano a 0811.

## Varianti non previste che proporrei (non eseguite)
* Ripartenza dopo lo stop diversa (la sensibilità sopra mostra che pesa molto), oppure stop solo sulla chiusura del lunedì.
* Garanzia oltre il 100% trattata come uscita forzata (oggi non entra nel criterio).
* Peso massimo per moneta tagliato al 60% con m = 2.

## Domande aperte
* Lettura 3 (secondo controllo valido): il primo controllo è fallito; il secondo regge, ma la serie dei file di ottobre non è più quella del pannello. Va aggiornata la tabella di riferimento (`controllo_parita.py`)?
* Candele a 1 ora che finiscono l'11 novembre per 41 monete: la sessione principale deve aggiornare l'archivio a 1 ora se si vuole il conto per ora in avanti.
* Le regole dicono per la prima settimana del paper «apertura dal vuoto» ma chiedono anche la parità con paper.json (che usa la deriva dalle settimane prima). Ho tenuto la serie con la deriva (parità 4,7e-7) come principale e scritto accanto le spese dell'apertura dal vuoto (200%: 0,040% a limite contro 0,029%): non cambia i numeri visibili.

## Letture delle regole che ho dovuto scegliere
1. Parità: valido solo col secondo controllo (le regole lo prevedevano); i lunedì confrontati sono 299 (dal 4 gen 2021 al 21 set 2026).
2. Sharpe e t «sui 300 settimane dell'equity composta»: la serie è la stessa dei rendimenti sommati (settimana per settimana), quindi non c'è un numero «sommato» diverso.
3. Ripartenza «dopo 28 giorni» = primo lunedì con data ≥ giorno dello stop + 28.
4. «Discesa a fine giorno» = chiusura dell'ora 23 di ogni giorno con l'inizio della settimana davanti; «perdita in una sola ora (caso peggiore)» = minimo orario del caso peggiore rispetto alla chiusura dell'ora prima; «punto più basso» su chiusure e caso peggiore, dalla serie ora per ora con l'inizio di ogni settimana (valore del capitale prima delle spese).
5. Garanzia usata: ore con valore del conto ≤ 0 contate come sopra il 100%; garanzia calcolata solo fino all'ora dello stop.
6. Settimana in corso: pesi del 30 novembre ricostruiti come in `aggiorna.py` (controllo: netto senza costi 0,019768 uguale a paper.json).
7. Il numero di monete-settimana «senza candele» per anno: in `risultati.json`, 0 in tutti gli anni.
