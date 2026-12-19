# Verifica della prova 276 (G1 deciso a un'altra ora): ambiguità e tempi

Modalità verifica del 19 dicembre 2026. Regole: `DUECENTOSETTANTASEIESIMA.md` (commit 9d99e14, committate). Motore da copiare:
`duecentocinquantasettesima.py` con i punti 1-15 di `DUECENTOCINQUANTASETTESIMA.md`. Nessuna variante è stata calcolata. Solo controlli dei dati di
sviluppo con script (nella cartella di lavoro temporanea, non nel repo). Non ho toccato regole, registro, motori.

## Cosa ho misurato sui dati (solo sviluppo, fino al 31 dicembre 2024)
* Il pannello di sviluppo ha 685 colonne, **392 con prezzi** nel periodo. Intervalli dei regolamenti: **194 colonne a 4 ore**, le altre a 8; **nessuna a 1 ora**
  nel periodo (compaiono solo salti di 2 e 6 ore nei passaggi, e due buchi lunghi: BNTUSDT e BTCSTUSDT). Nessuna delle 392 è senza archivio dei regolamenti.
* **Parità dei regolamenti veri con il pannello: zero differenze** (massimo 3e-17) su tutti i giorni e le colonne, tranne i giorni stimati, se i regolamenti si
  mettono in ore con `(ts_minuti − 1) // 60`, si tengono solo le colonne con il loro intervallo `[dal, al)` (ATTENZIONE: `simbolo_base(s, pan["rilanci"])`; senza
  il secondo argomento BNX e TLM danno 51 giorni sbagliati), si taglia al `onboardDate` delle `non_monete` e si azzerano i giorni a volume zero.
* **Giorni stimati dal pannello** (funding senza regolamenti veri): 1.000 giorni-moneta in 6 colonne (ICPUSDT 396, TLMUSDT_prima_del_2023-03-29 329,
  BNXUSDT_prima_del_2023-02-22 270, ANC 2, KEEP 2, JUP 1), quasi tutti 2021-2022. Sono l'unica differenza possibile fra pannello e regolamenti veri.
* **Candele a 1 ora**: **99 delle 392 colonne non ne hanno nessuna** (`ore_sviluppo` vuoto). Pesano poco: 0,3% del peso di G1 nel 2021-2023 e **1,3% nel 2024**
  (17 colonne nell'universo almeno un giorno: AEVO, BOND, BTT, ETHW, FRONT, FTT, KEEP, KEY, LOOM, MDT, MYRO, NFP, NTRN, PERP, RAD...). Dove la moneta ha la candela
  giornaliera: manca l'ora 23 in 14 casi su 260.583 e l'apertura dell'ora 0 in 291; la chiusura dell'ora 23 coincide con quella giornaliera (2 differenze).
* Base: `base_G1.csv.gz` finale **17,096**, un solo stop: giorno 19738 (16 gennaio 2024, cinque giorni fermi dopo). L'ora dello stop non è nel file.
* Tempi misurati: pannello e `sigma_30` e `pesi_banda` meno di 2 s in tutto; caricare le ore delle 257 monete usate da G1 31 s (tutte le 293 con ore circa 110 s);
  `spese_a_limite` di una variante 9,4 s (79.693 ordini).

## Ambiguità, con la chiusura che propongo
1. **Funding orario dai regolamenti.** Le regole dicono «regolamenti veri» ma non come si mettono in ore per colonna. Chiusura: matrice ore × colonne costruita con le
   quattro regole della parità qui sopra (`(ts−1)//60`; `[dal, al)` con `pan["rilanci"]`; taglio `non_monete`; giorni a volume zero a 0), in un solo punto del codice, con un
   **controllo di parità a ogni avvio**: somma dei 24 valori del giorno = `pan["funding"]` entro 1e-12 sui giorni non stimati; se no, ci si ferma.
2. **Giorni stimati** (1.000 giorni-moneta). Chiusura: per un giorno con `funding_stimato` vero, il valore del pannello diviso 24 su ognuna delle sue 24 ore di tenuta
   (segnale e pagamento), così a H0 coincide col pannello esattamente. Si scrive nei risultati quante ore stimate entrano nei pesi e nei pagamenti.
3. **Monete a 4 e 1 ora, senza archivio.** Chiusura: nessun trattamento speciale, perché i regolamenti veri portano già le ore giuste (194 colonne a 4 ore, nessuna a 1
   ora, nessuna senza archivio nello sviluppo). Si scrive solo il conteggio, e un controllo che fermi il calcolo se compare una colonna attiva senza regolamenti.
4. **Periodo chiuso sui regolamenti.** `_regolamenti` restituisce tutto fino al 2026. Chiusura: la matrice oraria ha **solo T×24 righe** (T = giorni di
   `vault.pannello_sviluppo`), i regolamenti con ora di tenuta ≥ `vault.ORA_FINE` si scartano prima di sommare, e un `assert` verifica che l'ultima ora usata
   (giorno 20086 + 24 ore + 23 = giorno 20087 ore 23) sia sotto `ORA_FINE`; `controlla_serie` su ogni serie dei giorni prima di salvarla; nessun uso di
   `pannello()` né di `ore_di` (solo `ore_sviluppo`). Un regolamento con il tempo esatto 1 gennaio 2025 00:00 ha ora di tenuta `ORA_FINE − 1` e sta dentro il taglio
   ma non viene mai usato (l'ultima ora usata è il 30 dicembre).
5. **Volatilità a passi di 24 ore.** Le regole dicono «chiusura dell'ora prima dell'inizio» ma non cosa fare con le ore mancanti. Chiusura: chiusure alle ore
   `s−1−24k`, k = 0…30 (`s = d·24+h`), 31 chiusure, 30 rendimenti, almeno 20 validi, deviazione standard con ddof 1, e `sd > 0` come `sigma_30`; una chiusura mancante dà
   rendimento mancante (**senza riempire**). Un'ora vale solo se il giorno del pannello di quella colonna ha la chiusura finita (così il contratto nuovo di BNX e TLM non
   usa le ore del contratto vecchio).
6. **99 colonne senza candele a 1 ora** (peso 0,3-1,3%). Con la regola «senza candele vale 0» e la volatilità dalle ore, o escono dalla scelta (e H0 si allontana da
   `base_G1`) o entrano con rendimento 0. Chiusura proposta: la volatilità di queste colonne si calcola dalle chiusure giornaliere del pannello (a 00:00 UTC, per ogni
   h: sono dati più vecchi, non guardano avanti); a H0 il rendimento è il ripiego della 257 sul pannello; a h ≠ 0 il rendimento è 0 e si conta (peso e giorni per anno
   nei risultati). Alternativa da scegliere esplicitamente: escluderle da tutte le ore, H0 compreso.
7. **Rendimento del periodo senza uscita.** La 257 usa il lordo del pannello (apertura → apertura del giorno dopo), che a h ≠ 0 non esiste. Chiusura: per tutte le h il
   rendimento di una moneta nel periodo è `C[23]` (chiusura dell'ultima ora / apertura dell'ora d'inizio, le stesse chiusure usate per lo stop e per il valore
   orario); a H0 differisce dal pannello solo per il salto fra chiusura e apertura seguente (da scrivere). Il ripiego a H0 per le monete senza candele resta come
   scritto. Una moneta con l'apertura dell'ora d'inizio mancante vale 0 per l'intero periodo (come il codice della 257).
8. **Rendimenti per lo spostamento dei pesi e le spese.** `spese_a_limite` usa il rendimento giornaliero del pannello per il peso che si sposta col prezzo. Chiusura:
   lo stesso rendimento del punto 7 (per periodo e moneta, 0 se manca), in una matrice giorni × colonne.
9. **Spese con l'ora d'inizio.** `spese_a_limite` fissa `ora = giorno·24`. Chiusura senza toccare il file ufficiale: passargli, come `ore_di`, una funzione che
   restituisce la tabella con l'indice spostato di `−h` (così `ora` cade su `d·24+h`; costo e controlli `ora+1` restano gli stessi). Vale anche per `apertura(k)` dopo
   lo stop. Il costo a mercato per le ore senza candela resta quello della 257.
10. **Pesi.** `pesi_banda` ha memoria (monete già dentro con banda di uscita, azzeramento se meno di `MIN_MONETE`). Chiusura: una chiamata per ora `h`, con i giorni da
    `se.INIZIO` e la memoria vuota come per G1; ×1,5; universo `universo_del_giorno(giorni, ...)` del giorno d'inizio.
11. **Funding dentro il periodo con lo stop (punto 3 e 15 della 257).** Il motore della 257 usa il pro rata `(j+1)/24` del funding giornaliero dello stop; con i
    regolamenti veri esistono le ore vere. Chiusura: lo stop si valuta **senza funding** (punto 2 della 257, perché gli stop restino quelli di `base_G1`); a fine periodo
    si paga la somma dei regolamenti veri del periodo sui pesi; se scatta lo stop all'ora j si paga la somma dei regolamenti veri fino all'ora j, **non** il pro rata.
    Differenza con `base_G1` solo nel giorno dello stop; si scrive.
12. **Il controllo H0 contro `base_G1`.** Chiusura operativa: capitale finale di H0 entro il 2% di **17,0960** e **un solo stop il 19738** (la regola chiede «gli stessi
    giorni»; in `base_G1` il giorno dello stop si ricava come l'ultimo giorno prima della sola serie di giorni a rendimento zero, e l'ora non c'è). Se il controllo non passa
    il programma si ferma senza calcolare le altre ore (come la 257), registra la riga del controllo e restituisce la differenza e le sue cause (sigma da ore, ore mancanti,
    salto chiusura-apertura, stimati, funding dello stop).
13. **Ripartenza dopo lo stop a h ≠ 0.** Chiusura: ripartenza «giusta» della 257 (punto 13): il giorno dello stop `D` è il giorno d'inizio del periodo, si riparte dal primo
    periodo il cui giorno d'inizio è un lunedì ≥ `D + 3`, all'ora h; massimo e soglia −35% come nella 257; chiusura dello stop a mercato e riapertura a limite sul valore intero.
14. **Cosa è la serie di H1…H23.** Chiusura: la serie dei giorni è per periodo (giorno d'inizio, 1.456 righe, `capitale_fine_giorno` = capitale alla fine del periodo, cioè
    all'ora h del giorno dopo), come scritto; discesa più grande dalla sequenza oraria `Xh` della 257 (valore senza funding dentro il periodo, con funding a fine periodo:
    convenzione della 257, uguale per tutte le ore e per H0).
15. **T3 e T6: come si costruiscono.** Le regole dicono «la somma» ma una serie per periodo di ore diverse non si può sommare per giorno. Chiusura: ogni parte (H0, H8, H16 e
    H0, H4, … H20) è il motore di quella ora con **capitale 1/3 (o 1/6) e il suo stop e la sua ripartenza**; il valore del conto a ogni ora è la somma dei valori delle parti:
    parte prima del primo periodo = 1/n; dentro un periodo = capitale d'inizio × (1 + rendimento a chiusura oraria − spese d'apertura − **funding vero cumulato fino a quell'ora**);
    fuori mercato o dopo lo stop = capitale. La serie dei giorni è il valore alle **00:00 UTC** (riga = giorno `d`, valore alle 00:00 del giorno `d+1`, 1.456 righe, ultimo
    giorno 29 dicembre 2024), `rendimento` = rapporto fra valori consecutivi. La discesa più grande (chiusure orarie) dalla somma oraria dei valori con la convenzione del punto 14.
    Spese annue, funding incassato e stop = media o somma delle parti (da scrivere come tali).
16. **Settimane.** Chiusura: 208 gruppi di 7 giorni a partire dal lunedì 4 gennaio 2021 (il giorno d'inizio è un lunedì: verificato, 18631); rendimento di settimana = prodotto
    dei 7 rendimenti − 1, come `wk` della 257; per T3 e T6 i giorni sono quelli di calendario.
17. **t con settimane efficaci e confronto con H0.** Chiusura: la formula della 257 (`diff.mean() / (diff.std(ddof=1) / sqrt(n · rapporto_robusto(diff, ast.RITARDI)))`), con il
    segno (positivo = meglio di H0). Punto 2: t ≥ 3 con media positiva. Punto 3: per «fa meglio con t almeno 2» si intende media della differenza positiva e t ≥ 2; vicine di H1 =
    H2 soltanto e di H23 = H22 soltanto (H0 non conta, niente giro intorno); per H2…H22 `h−1` e `h+1`.
18. **L'esame in vigore e «26 varianti nel conto».** `asticella.esame` conta le famiglie per correlazione (N = famiglie del mazzo), non le varianti: le 24 ore quasi identiche
    cadranno quasi certamente in una famiglia sola. Chiusura: passare a `esame` le 26 serie settimanali (H0 compreso, T3, T6) con i nomi «276 H0», «276 H1»… (`_numero_prova`
    ricava il numero dal nome), come la 257; l'N lo dice la funzione e si scrive; la riga «famiglia nuova» del conto prove si scrive nel rapporto, non la decide il codice. Gli anni
    di H_h sono quelli del giorno d'inizio.
19. **«Rendimento composto almeno il 95% di H0» per T3 e T6.** Chiusura: rendimento composto = `capitale finale − 1` (definizione della 257), confronto `T ≥ 0,95 · H0`.
20. **Misure da scrivere.** «Spese annue» = spese totali / giorni × 365 in punti di capitale del periodo (come `costo_annuo_punti` della 257); «funding incassato all'anno» =
    −(somma del funding vero pagato sui pesi) con la stessa unità; «differenza contro H0 (media e t)» sulle settimane. La curva delle 24 ore: rendimento composto di H0…H23 in una tabella.
21. **Registro delle varianti.** Chiusura: una riga per variante in `research/trials/duecentosettantaseiesima.csv` con `prove.registra` (id H0…H23, T3, T6, seme 276), le righe di
    controllo (parità dei regolamenti, controllo H0, ore mancanti) come «controllo, non variante», e una riga di errore per ogni variante fallita; nessuna riga cancellata.

## Tempo di calcolo (stimato da misure)
* Caricare le ore di tutte le colonne usate per la volatilità e i prezzi (293 colonne con ore): circa 2 minuti, una volta sola; matrice dei regolamenti 35.000 ore × 392 colonne
  (138 MB) circa 6 secondi; memoria totale sotto i 2 GB.
* Per ogni ora h: volatilità e funding a 7 giorni (vettoriali) ~2 s, `pesi_banda` 0,3 s, rendimenti e C per periodo ~5 s, `spese_a_limite` ~10 s, simulazione 1.456 periodi × 24 ore ~2 s:
  **circa 20-25 secondi**, ×24 ore = **8-10 minuti**; T3 e T6 riusano le serie orarie delle parti (nessun calcolo nuovo oltre la somma); esame con correlazioni ~1-2 minuti.
* Totale: **circa 15-20 minuti** su un solo processo; se si salvano le serie orarie delle parti in memoria, nessun problema di spazio.

## Domande aperte (per la sessione principale)
* Punto 6: monete senza nessuna candela a 1 ora (0,3-1,3% del peso): volatilità dal pannello e rendimento 0 a h ≠ 0 (proposta), oppure escluderle da tutte le ore?
* Punto 7: rendimento del periodo da chiusura oraria uniforme (proposta, H0 si allontana dal pannello di una frazione) oppure pannello a H0 e chiusura oraria altrove?
* Punto 15: valore alle 00:00 UTC di T3 e T6 con funding vero cumulato (proposta): va bene?
