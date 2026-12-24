# Revisione dei due conti finali della prova 176, versione V2 (24 dicembre 2026)

Area: azioni americane (sessione «trading stock»). Revisore: backtest-auditor. Completa `2026-12-24-prova-176-v2.md`: la checklist già chiusa lì non è rifatta. Codice non toccato, niente rete. Script in `/tmp/claude-0/s/783908924507/scratchpad/rev176f/` (`a2`-`a6`, cartella temporanea).
Oggetto: `completo_sviluppo.py` + `completo_conto.py` (2018-2024 con 873 società in più) e `conto_finale.py` + `conto_vero.py` (10.000 $, azioni intere, prezzo peggiore).

## Verdetto: PASS su tutti e due i conti. Nessun problema Bloccante
PASS vuol dire «tecnicamente credibile», non «da promuovere». L'errore più grande trovato vale meno di un punto in un anno solo.

| Riga | Loro | Rifatta da me |
|---|---|---|
| Elenco completo 2018-2024, oltre gli interessi | 33,7%, t 8,70 | 33,7%, t 8,70 |
| Lo stesso, prezzo peggiore oltre il 5% / barra oltre il 5% | 33,2% / 34,0% | 33,2% / 34,0% |
| Conto, leva 1, 0 / 0,01% per lato, 2018-2024 | 36,6 / 30,6% | uguale, ogni giorno (scarto 1e-16) |
| Conto, leva 1, 0 / 0,01% per lato, 2025-2026 | 25,9 / 20,4% | uguale, ogni giorno (scarto 1e-16) |
| Conto, leva 2, 0 / 0,01%, due periodi | 84,1 / 67,8% e 52,5 / 39,2% | uguale, ogni giorno (scarto 1e-16) |

Non rifatte: le righe a leva 1,5 e con 0,02% per lato (stesso codice delle altre).

## Cosa regge
1. **(a) L'elenco usa solo il mese prima.** Rifatto con codice mio per tutti gli 85 mesi: 0 differenze, anche nella divisione grandi/medi. Gli scambi mensili delle società nuove si rifanno uguali dalle barre. Nel 2025-2026 le 1.833 righe aggiunte usano tutte gli scambi del mese precedente (`a4`, `a6`).
2. **(b) Nessuno sguardo nel futuro.** Per 5 date (15/5/2018, 12/3/2020, 24/2/2021, 9/3/2023, 5/8/2024) ho rifatto dai dati grezzi i 25 dati d'ingresso e il punteggio, cancellando chiusura, asta di chiusura e volume di quel giorno: 7.181 righe su 7.181 uguali, 754 di società nuove, scarto zero su punteggio, notte e prezzo delle 15:45 (`a3`). Controprova: mettendo di proposito la chiusura di oggi in un solo dato, i punteggi cambiano, quindi il controllo vede l'errore. **Limite**: per il 2025-2026 con l'elenco completo ho letto il codice e rifatto le notti dalle aste (24.086 posizioni su 24.150), non il punteggio dai dati grezzi.
3. **Ordine dei filtri giusto**: prezzo per azione, soglia del −7% e divieto dei corti usano solo dati delle 15:45 e vengono prima della scelta dei 25. Chi non ha prezzo il giorno dopo resta in mano a rendimento zero, non viene scartato.
4. **(d) Notti grandi credibili.** Fra le più grandi delle società nuove, asta e barra concordano: RETA 28/2/2023 +181%, CCXI 3/8/2022 +108%, VXRT 2/2/2021 −53%, BBBY 2/11/2021 +53%. Sola eccezione PDCE. Nel 2025-2026 nessuna asta di chiusura in mano dista oltre il 3% dalla barra, e le 4 notti che cambiano oltre il 3% per il fattore sono dividendi o frazionamenti veri (la barra concorda).
5. **Le aste non ci regalano niente**: con le sole barre il 2018-2024 farebbe 36,6%, più del 33,7% con le aste.
6. **(f) Il prezzo peggiore fa quello che dice per i due lati**: il lato preso dalla mediana coincide con quello vero in tutte le posizioni (0 diverse); 43 casi a leva 1 (27 comprati, 16 venduti) e 5 nel 2025-2026. Abbassando la soglia, sempre a nostro sfavore: 3% → 32,8%, 2% → 32,1%, 1% → 30,2% (t 7,9).
7. **(e) Interessi, prestito, scarto, azioni intere e composizione giusti.** Un conto che cresce davvero, con la parte ricalcolata ogni sera, dà di più, non di meno: 37,7% e 27,6% a leva 1 (`a5`).
8. **(g) SPY sugli stessi giorni**: 1.761 su 1.761 e 482 su 483 (manca solo l'ultimo, senza notte dopo); dividendi compresi; anni uguali a quelli scritti; la strategia con 0,01% di scarto lo supera 7 anni su 9.
9. **Fuori dal 2020-2021** l'elenco completo fa 19,4% (t 5,4); tolto il mercato, su tutti gli anni, 32,4% (t 8,5).

## Problemi
**Bloccanti: nessuno. Alti nuovi: nessuno.**

**Alto 1 della revisione precedente: resta aperto e si allarga.** La definizione di «vincente» scritta prima ora manca in tutti e due i periodi. Con l'elenco completo i giorni buoni del 2018-2024 sono 1.048 su 1.761 (59,5%), ne servivano 1.057; nel 2025-2026 sono il 54,9% contro il 55,3% chiesto. I rendimenti non cambiano, ma la parola «vincente» non si può usare. La sessione lo ha già scritto per il 2018-2024.
**Alto 2 della revisione precedente (esecuzione alle aste mai provata): resta aperto.** Questi conti non lo toccano: 0,01% per lato toglie circa 6 punti l'anno a leva 1.

**Medio 1. A leva 2 il criterio della discesa non regge più.** 2025-2026: −18,5% contro −18,8% dello SPY senza scarto, ma **−19,7% con 0,01% per lato**, il caso che la sessione chiama normale; nel conto che cresce davvero −19,4% e −20,2%. La riga 23 di `RISULTATI_V2.md` («passato nei due periodi, anche a leva 2») va corretta. A leva 1 passa con largo spazio (−7,6%, −9,7% nel conto che cresce).
**Basso 2. Una perdita vera contata zero.** Luckin Coffee (LK), comprata il 6/4/2020 a 4,39 $, sospesa e riaperta il 20/5 a 2,52 $: −43%, cioè circa −0,85 punti nel 2020 (0,1 punti l'anno). `fillna(0)` in `Q.rend` e `conto`. Le altre 21 posizioni senza prezzo dopo sembrano quasi tutte acquisizioni. Correzione: usare il primo prezzo alla riapertura.
**Basso 3. PDCE corretta a metà.** Il prezzo peggiore corregge il rendimento, ma la grandezza della posizione usa ancora l'asta sbagliata a 18 $ (`conto_vero.py:16`, `v = q * f.ch`): 468 $ invece di 247 $, circa +0,4 punti nel 2020. È l'unica posizione oltre 1,5 volte la sua parte.
**Basso 4. Barre di un'altra società sotto 5 titoli nuovi** (CTRA~1513, ACH~63, TCF~5404, LOGC~3403, CADE~1010): aste e prezzi delle 15:45 giusti, barre giornaliere di un'altra azienda (CTRA: asta 2,95 $, barra 19,98 $). Sporcano i dati d'ingresso di 160 posizioni su 88.050. Senza quei titoli 33,5% invece di 33,7%.
**Basso 5. Corti sulle società nuove**: 6.253 posizioni di cui non si sa se il prestito c'era. Senza nessuna di loro 32,6% (t 8,5).
**Basso 6. Giorni con asta mancante** (12/8/2019, 20/8/2026 e pochi altri): 28 e 8 posizioni spariscono dal conto. Con il prezzo delle 15:45 al loro posto cambia meno di 0,1 punti. Stessa società presente due volte (APVO, TCF): 17 righe in mano, trascurabile.
**Basso 7. Interessi del 2025-2026 fermi al 4,23%** di fine 2024: già segnalato (circa 0,2 punti a leva 1).
**Nota, non un problema**: a leva 2 il conto composto arriverebbe a 400.000-800.000 $, con ordini da 16.000-32.000 $ che le aste più sottili non reggono. Le percentuali valgono per un conto che resta vicino a 10.000 $.

## Domande aperte
1. Il broker arrotonda al centesimo le tasse di vendita su ogni ordine o sul totale del giorno? Non verificato. Se fosse su ogni ordine, con parti da 200 $ sarebbero 1-2 centesimi per 50 vendite a notte: 1,3-2,5 punti l'anno (stima mia), dentro il caso con 0,01% per lato.
2. Restano le domande 1, 2 e 4 della revisione precedente. La 3 (elenco completo) è chiusa: il risultato non dipende dalle società mancanti (32,8 → 33,7% e 28,0 → 27,4%).

## Per la memoria del revisore (non aggiornata: l'incarico permetteva solo questo file)
Trappole nuove: posizione sospesa contata a rendimento zero; prezzo corretto nel rendimento ma non nella grandezza della posizione; barre giornaliere di un'altra società quando il simbolo è riusato (confrontare asta e barra non aggiustata titolo per titolo).
