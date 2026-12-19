# Verifica della prova 277 (G1 con la tendenza, deciso o eseguito a un'altra ora): ambiguità e tempi

Modalità verifica del 19 dicembre 2026. Regole: `DUECENTOSETTANTASETTESIMA.md` (commit adf9fcf, committate). Letti: le regole della 276 e della 275 con i loro
«Chiuso prima del calcolo» e le due verifiche, `duecentosettantaseiesima.py` (`contesto`, `periodi_ora`, `simula`, `valori_00`, `main`),
`duecentosettantacinquesima.py` (`tendenze`, `pesi_sm`), `parte_orario` di `audits/repro/prova275_2026-12-19.py`. Nessuna variante calcolata; non ho toccato
regole, registro, motori. Controlli sui dati di sviluppo solo con uno script nella cartella temporanea (non nel repo).

## Cosa regge senza interpretazioni
* La tendenza all'ora h con la formula scritta (chiusura dell'ora `s−1` meno la media delle chiusure `s−1−24i`, i = 0…19) è la stessa della 275 a h = 0.
* I modi s e m si innestano in modo naturale: `periodi_ora` della 276 produce `W0 = pesi_banda(...)` (la banda pura di G1 a quell'ora, senza memoria del filtro) e poi
  `W = W0·1,5`; `pesi_sm(W1, sig, tend, modo)` della 275 prende proprio `W1` e `sig` (a ogni ora quelli orari della 276) e dà pesi con lo stesso insieme di monete o
  un sottoinsieme: nz, C, funding e spese restano coerenti.
* Il periodo chiuso: nessun dato nuovo entra (stessi caricatori della 276, solo sviluppo).

## Cosa ho misurato sui dati (solo sviluppo, solo conteggi)
* Il contesto della 276 (293 colonne con candele a 1 ora, 99 senza, matrice dei regolamenti, parità) si carica in **52 secondi** (la stima della 276 era di 2 minuti).
* Universo senza le 99 colonne: 134.414 monete-giorno. **Tendenza T1 a h = 0 dalle ore contro quella del pannello (275): segno diverso in 3 monete-giorno su 134.414**
  (2 volte l'orario vale zero e il giornaliero no, per l'ora 23 mancante). Quindi la parità a h = 0 con la 275 regge, con 3 differenze da scrivere.
* Monete-giorno con almeno un prezzo mancante nelle 20 chiusure: circa 1.353-1.356 su 134.414 (1%, monete giovani) a ogni ora provata (1, 8, 12, 23): valgono «d'accordo».
  Usare `CL` o `CLs` (chiusure col filtro «il giorno del pannello ha la chiusura») dà gli stessi segni (0 differenze).
* 275: i due stop. `giorni_T1_s`: un solo stop, ultimo giorno attivo **19738**, poi 5 giorni fermi; `giorni_T1_m`: un solo stop, giorno **19739**, 4 giorni fermi. Finali:
  T1_s ×62,968, T1_m ×24,987. Le serie `giorni_T1_s/_m.csv.gz` esistono; i risultati della 276 (`giorni_H0…H23`, `T3`, `T6`) sono nel commit ed1bbda.
* Il 276 con la correzione 47ad736 passa il suo controllo con lo 0,004% (17,0966 contro 17,0960).

## Ambiguità, con la chiusura che propongo

**1. Quale controllo del motore, e quali stop.** «Entro il 2% e stop negli stessi giorni» per due serie. Chiusura: due controlli separati (T1_s contro ×62,968 e T1_m
contro ×24,987); il «giorno dello stop» della 275 si ricava come l'ultimo giorno prima della sola serie di giorni a rendimento zero (T1_s 19738, T1_m 19739 oggi, ma il
programma li ricava dai file), e quelli di 277 sono i `giorno` di `eventi` del motore; devono coincidere tutti. **Tutti e due i controlli devono passare**, se uno
solo non passa ci si ferma prima delle 48 ore (anche B, che non parte). Si registrano due righe «controllo, non variante» e la differenza con le cause.

**2. La tendenza delle 99 colonne senza candele nel controllo con il ripiego.** Nella 275 sono tendenze vere (dal pannello giornaliero); la 277 le dà dalle ore, che non
ci sono: tutte «d'accordo», il filtro non le toccherebbe e il controllo si sporca (peso 0,3-1,3%, con il 300% e con ×63 il 2% non è molto largo). Chiusura: **solo nel
controllo («H0 con il ripiego»)** la tendenza di quelle colonne è quella del pannello giornaliero (la funzione `tendenze` della 275, T1); nelle varianti quelle colonne non
ci sono (tolte dall'universo come la 276). Nel controllo si scrive anche il numero delle 3 monete-giorno con il segno diverso.

**3. Sigma e universo dentro `pesi_sm`.** Nella 275 `pesi_sm` usa `sig` giornaliera; nella 277 deve usare la `sig` oraria della 276 a quell'ora (a h = 0 con il ripiego
nel controllo: quella della 276, con `sig_g` per le 99). Chiusura: `pesi_sm(W0, sig, tend, modo)` con le due variabili locali di `periodi_ora`, prima di moltiplicare per
1,5; `nz` resta `flatnonzero(W0[k])` (le monete tolte da s hanno `w` 0, con `C` calcolata ma senza peso); spese e apertura dopo lo stop sul `W` filtrato.

**4. Definizione esatta della tendenza all'ora h.** Il testo dice «la media dei 20 prezzi alla stessa ora dei 20 giorni prima» ma la formula con `i` = 0 … 19 include il
prezzo stesso (come la 275: `C[i-1] − media(C[i-20..i-1])`). Chiusura: vale la formula (20 prezzi con `i` = 0 incluso), `tendenza = sign(P0 − media)`; **un solo prezzo mancante
fra i 20** (non ffill) o il segno 0 → «d'accordo» per entrambi i lati; si usano le chiusure `CLs` della 276 (le stesse della volatilità; stessi segni di `CL`, misurato).
Il conteggio dei casi «non calcolabile» per ora si scrive.

**5. Regola dei 5 e altri dettagli dei modi.** Si prendono come sono in `pesi_sm` della 275 (lato con meno di 5 d'accordo → quel giorno quel lato come G1; m: coefficiente 1/0,5
poi somma 1 per lato). Si scrive per ogni ora e filtro: monete tolte/dimezzate in media per lato e per giorno e i giorni-lato in cui la regola dei 5 ha spento il filtro (come la 275).
Nessuna scelta nuova.

**6. «H0» di ogni filtro e base per T3/T6.** «Il proprio H0» = A a h = 0 **senza il ripiego e senza le 99 monete** (come H0 della 276), non il controllo. T3/T6 di ogni filtro
= le parti H0, H8, H16 (H0, H4, … H20) di **quel filtro**, con `valori_00` della 276 e capitale 1/n, e confrontate con il suo H0. Nome delle serie: `T1_s_H<h>`, `T1_s_T3`, `T1_s_T6`
(idem T1_m). Chiusura: i file `giorni_<filtro>_H<h>.csv.gz` come scritto nelle regole.

**7. Confronto «contro G1 alla stessa ora (276)».** Serve la serie settimanale di G1 a h (e di T3/T6): non si rifà, si legge `risultati_duecentosettantaseiesima/giorni_H<h>.csv.gz`
(`capitale_fine_giorno`), con le settimane come in `metriche` della 276 (`E[7::7]/E[:-7:7] − 1`, 208 settimane dal 4 gennaio 2021). Chiusura: per ogni ora (e T3, T6) la media della differenza
settimanale e il suo t (settimane efficaci), con segno positivo = il filtro è meglio di G1. Non è un criterio, si scrive nella tabella accanto. G1 dell'ora h ha l'universo senza le 99 monete
(come il filtro): il confronto è alla pari.

**8. I criteri A, ripresi dalla 276.** Vale lo stesso codice di `main` della 276, per ognuno dei due filtri: punto 1 (composto più alto di H0 e più alto in almeno 3 anni su 4, anni del giorno
d'inizio), punto 2 (media della differenza settimanale positiva e t ≥ 3), punto 3 (almeno una fra `h−1` e `h+1`, ma H0 non conta: H1 → solo H2, H23 → solo H22, con media positiva e t ≥ 2),
punto 4 (esito dell'esame «PROMETTENTE» di quella variante e tutti gli anni positivi). T3/T6: Sharpe più alto dell'H0 del filtro, discesa oraria non più profonda, composto almeno il 95%
dell'H0, esame e anni. Chiusura: si scrive che l'esame si fa con **tutte le 52 serie come candidate** (nomi «277 T1_s H0» … «277 T1_m T6»; `_numero_prova` dà 277), `asticella.esame(nuove, candidate)`, parte `in_vigore`;
si scrive quante famiglie dà `asticella` (nella 276: 245) e che la riga del conto prove («52 varianti, una famiglia») la scrive la sessione principale. Le serie 276 non entrano fra le «nuove» (sono già nel mazzo
come prova 276 o non vi sono; il programma non le aggiunge).

**9. Parte B, che cosa sono «i pesi della prova 275».** Chiusura: i pesi dei tre (G1, T1_s, T1_m) quelli di `parte_orario` della revisione: `W1` della 275 (G1 con il pannello e la volatilità giornaliera), `pesi_sm(W1, SIG, T1, "s")` e `"m"`,
×1,5, con **tutte le monete** (anche le 99 senza candele a 1 ora: nel metodo della revisione hanno il rendimento del giorno, apertura su apertura delle 00:00, anche a h ≠ 0). B non è A: non toglie le 99 monete.
Chiusura: il codice di `parte_orario` va copiato nel file della 277 (lo script di `audits/repro` esegue il calcolo all'importazione e non si può importare); il contesto della 275 (`duecentosettantacinquesima.contesto`) serve in più
di quello della 276 (un altro minuto circa e la memoria di due contesti: sotto i 4 GB).

**10. Parte B, il funding.** `te.conto` della revisione usa `F` giornaliero del pannello (00:00-24:00 del giorno `d`), anche quando l'entrata è alle 01:00 o alle 04:00: per h > 0 il periodo
`[h, h+24)` paga regolamenti diversi. Il testo di 277 non dice quale funding. Chiusura: per h = 0 il funding è quello del pannello (che coincide con la somma vera, parità 3e-17); per h > 0 si
usano i regolamenti veri ora per ora (`FH` della 276) nelle ore `[d·24+h, d·24+h+24)`, sui pesi del periodo, come nella A. Il controllo: B a h = 0 deve ridare i numeri della revisione
(`audits/repro/prova275_2026-12-19_esito_orario.json`: G1 ×14,764, T1_s ×36,157, T1_m ×19,833, cioè composto +13,764, +35,157, +18,833, senza stop) entro lo 0,1%; per h = 1 e 4 si scrive anche la
differenza contro i numeri della revisione (funding del pannello) come spiegazione. Alternativa (se si vuole riprodurre il metodo alla lettera): il funding del pannello ovunque, scritto accanto.

**11. Parte B, il resto del metodo.** Rendimento apertura su apertura da `h` a `h` del giorno dopo (`o.reindex(GIORNI·24+h)` e `(GIORNI+1)·24+h`, una moneta senza una delle due aperture vale il
rendimento del pannello del giorno), spese tutte a mercato (`te.conto`, costo delle monete della 276 `costo_moneta`), nessuno stop, nessuna ripartenza. Chiusura: tutte e tre le strategie a tutte le 9 ore (0…8). Le
**colonne** di `ritardo_<strategia>_<h>.csv.gz`: `giorno`, `rendimento` (il `netto` di `conto`), `capitale_fine_giorno` (prodotto cumulato). Le **misure da mostrare**: composto senza stop, Sharpe 365,
media al giorno in punti, Sharpe del 2022-2024, differenza contro l'ora 0 della stessa strategia e, per T1_s e T1_m, contro G1 alla stessa ora (media in punti e t con settimane efficaci). `strategia` nel nome del file:
`G1`, `T1_s`, `T1_m`. Nessun criterio, e nessuna riga nel conto delle prove: nel registro 27 righe «parte B, non variante» (id `B_<strategia>_<h>`).

**12. Periodo chiuso.** B usa il contesto della 275 (pannello di sviluppo `vault.pannello_sviluppo`): controllare che il motore della 275 non carichi `pannello()` intero. Chiusura: nessun uso di
`pannello()` né `ore_di`, solo `ore_sviluppo`; `controlla_serie` su ogni serie prima di salvare, anche quelle di B (l'ultimo giorno è il 29 dicembre e le aperture usate arrivano al 30 dicembre 2024 ore 8).

**13. Rischio del controllo (da sapere, non è un'ambiguità).** La 276 ha passato il controllo con lo 0,004% perché il motore era lo stesso della 257. Qui il controllo contro ×63 e ×25 passa dal
motore della 276 e da una tendenza dalle ore (3 segni diversi su 134.414 nell'universo senza le 99): se alla pari non passa per un salto di stop (un solo stop fa la differenza di 3 punti in più), la regola dice di fermarsi. Chiusura
proposta: se fallisce, ci si ferma e si scrive il perché (come nel 276), senza allargare la soglia.

**14. Registro e sola aggiunta.** Una riga per variante (52 id `T1_s_H0` … `T1_m_T6`, seme 277) con `prove.registra`; righe di controllo (parità regolamenti, controllo T1_s, controllo T1_m) «controllo, non variante»; righe di
errore per ogni variante fallita; le 27 righe di B come sopra; nessuna riga cancellata.

## Tempo di calcolo (stimato da misure)
* Contesto 276: 52 s (misurato); contesto 275 per B: 1-2 minuti circa; matrice dei regolamenti inclusa.
* Una ora per filtro: circa 25 secondi (stima della 276, più la tendenza oraria e `pesi_sm`: pochi secondi in più): 48 ore + 2 controlli ≈ **22-26 minuti**; T3 e T6 riusano le parti (nessun calcolo nuovo).
* Esame con 52 serie: 2-4 minuti (nella 276: con 26). B: 27 serie di `te.conto` e candele: circa 2 minuti.
* **Totale: circa 30-35 minuti** su un processo solo; memoria sotto i 4 GB (due contesti). Si può spezzare in due processi (A, B) senza cambiare i risultati.

## Domande aperte (per la sessione principale)
* Punto 2: nel controllo, la tendenza delle 99 colonne senza ore dal pannello giornaliero (proposta), oppure tutte «d'accordo»?
* Punto 10: B con i regolamenti veri a h > 0 (proposta) o con il funding del pannello come nella revisione?
* Punto 1/13: se il controllo di un solo filtro non passa, ci si ferma anche su B e sull'altro filtro (proposta)?
