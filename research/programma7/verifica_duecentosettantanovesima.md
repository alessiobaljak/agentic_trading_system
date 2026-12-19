# Verifica della prova 279 (G11 e F5 decisi a un'altra ora): ambiguità e tempi

Modalità verifica del 19 dicembre 2026. Regole: `DUECENTOSETTANTANOVESIMA.md` (commit adf9fcf, committate). Si appoggia a `DUECENTOSETTANTASEIESIMA.md`
(con «Chiuso prima del calcolo», «Correzione dopo il controllo del motore» e `verifica_duecentosettantaseiesima.md`, che fa parte delle sue regole) e al motore
della 257. Nessuna variante calcolata. Registro e regole non toccati.

## Cosa ho misurato (solo sviluppo, script nella cartella temporanea, non nel repo)
* Caricamento del contesto della 276 (`contesto()`): 58 s in tutto (candele a 1 ora 49 s). Le 99 colonne senza candele a 1 ora sono le stesse della 276.
* Quota di peso nelle monete senza candele a 1 ora (la media 2021-2024, pesi prima del ×1,5): **G1 0,51%, G11 0,45%, F5 0,54%**; 16 monete ciascuna.
* Parità di un giorno a h=0: somma delle 24 ore dei regolamenti veri = funding del pannello, differenza 1,7e-18 (il segnale «ultimo giorno» di G11 a h=0 si ricostruisce
  esatto).
* F5: 208 settimane, ultimo lunedì 20080 (23 dicembre 2024); la settimana più tarda finisce al 30 dicembre all'ora h ≤ 23, cioè prima di `vault.ORA_FINE`: nessun dato
  del periodo chiuso entra (ma l'`assert` dell'ultima ora usata va tenuto, come nella 276).
* Base della 257: G11 ×31,3438 con **un solo stop** (giorni fermi 19735 e 19736, quindi lo stop è del 19734; l'ora non è salvata nei file); F5 ×29,2131 con **due stop**
  (giorno 18671 ora 3 e giorno 19734 ora 14, da `controlli.json`); G1 ×17,096.

## Ambiguità, con la chiusura che propongo
1. **Segnale di G11 all'ora h, come si costruisce.** Le regole dicono «media dei ranghi del funding dei 7 giorni e dell'ultimo giorno (le 24 ore prima)». Chiusura:
   con la matrice oraria dei regolamenti veri della 276 (`FH`, somme cumulate `Fc`), `F7 = round(Fc[s] − Fc[s−168], 12)` e `F1 = round(Fc[s] − Fc[s−24], 12)`, `s = d·24 + h`;
   segnale = media dei ranghi (`te.ranghi`) di `−F7` e `−F1` sull'universo del giorno `d`, `NaN` se manca uno dei due (come `segnale_fresco`); poi `pesi_banda` e ×1,5.
   Il giorno stimato dal pannello resta «pannello / 24 su ogni ora» (punto 4 della 276).
2. **Parità a h=0 (controllo prima del calcolo).** «Parità a h=0 con `segnale_fresco`» non dice la tolleranza. Chiusura: a ogni avvio, con le monete senza candele **dentro**
   (sigma dal pannello solo per quelle, come «H0 con il ripiego»), il segnale di G11 a h=0 deve ridare quello di `tredicesima.segnale_fresco` entro 1e-12 sulle celle senza
   giorni stimati e i pesi di G11 (`W11` della 257) entro 1e-9 sul 99,9% delle celle; si scrive il numero di celle diverse. Se non regge ci si ferma prima delle altre ore.
3. **Le monete senza candele a 1 ora, per G11 e per F5.** La regola dice «come la 276» e la 276 le toglie dall'universo a tutte le ore, H0 compreso. Chiusura: così anche per
   G11 e F5 (quote 0,45% e 0,54%); le basi dei confronti sono **«G11 H0 senza quelle monete» e «F5 H0 senza quelle monete»**; il controllo del motore si fa su «H0 con il
   ripiego» (monete dentro, rendimento del ripiego sul pannello); si scrivono tutte e due.
4. **Controllo del motore di G11: gli stop.** Nei file della 257 non c'è l'ora dello stop di G11 e il giorno si ricava solo dai giorni fermi. Chiusura: passa se il capitale
   finale di «G11 H0 con il ripiego» è entro il 2% di 31,3438 **e** c'è un solo stop il 19734 (giorni fermi 19735-19736, ripartenza lunedì 19737); l'ora dello stop si scrive
   ma non si confronta (non esiste un valore salvato). Se non passa ci si ferma e si scrivono le cause.
5. **Controllo del motore di F5: soglia e stop.** Le regole dicono 2% per tutte e due; la 257 usava 0,5% per F5 e dà l'ora degli stop. Chiusura: passa con il **2%** (come
   scritto) su 29,2131 e stop negli stessi giorni **e** nelle stesse ore (18671 ora 3, 19734 ora 14: i dati ci sono); si scrive anche se sta nello 0,5%. Differenze attese e da
   scrivere: funding vero (nelle settimane dello stop) invece del pro rata 1/168, e la correzione apertura su apertura (punto 6).
6. **F5: rendimento della settimana (la correzione della 276).** `periodi_F5` della 257 prende l'ultima candela della settimana (`C[167]` = chiusura dell'ora 167 sull'apertura
   dell'ora 0) e il lordo dal pannello. La 279 dice «con la correzione apertura su apertura» solo per G11. Chiusura: anche per F5 il rendimento della settimana è l'apertura
   dell'ora `s + 168` sull'apertura dell'ora `s` (a h=0 è quello del pannello), con le chiusure orarie dentro il periodo per stop e discesa e `C[167]` all'apertura dell'ora
   `s + 168`; una moneta senza apertura vale 0 (a h=0 col ripiego il rendimento del pannello).
7. **F5: universo, segnale, volatilità all'ora h.** «Come la 276 all'ora d'inizio del lunedì» va precisato. Chiusura: universo = `ps["U"]` della settimana (si conosce al lunedì
   00:00, come l'`universo_del_giorno` della 276); segnale `−F7` con le 168 ore prima di `s = lunedì·24 + h`; volatilità = deviazione standard (ddof 1, almeno 20 validi, `sd > 0`)
   di 30 rendimenti a passi di 24 ore dalle chiusure alle ore `s−1−24k` (k = 0…30), con `CLs`; `pesi_banda` **una chiamata per ora h sulle 208 settimane** con memoria vuota
   all'inizio (le bande di entrata e uscita passano da una settimana alla successiva, come in `ventiquattresima.pesi_banda`); ×1,5.
8. **F5: funding con i regolamenti veri.** La 257 usa il funding settimanale del pannello a pro rata 1/168 per ora. Chiusura: i regolamenti veri della matrice oraria nelle 168
   ore del periodo sui pesi (somma a fine settimana); a uno stop all'ora `t` si paga la somma vera fino a `t`; lo stop si valuta senza funding (punto 11 della 276).
9. **F5: le spese.** `spese_a_limite` si chiama con il rendimento della settimana apertura-su-apertura (punto 6, matrice settimane × colonne, 0 se manca) e `ore_di`
   spostata di `−h` (punto 9 della 276); `lunedì` come giorno d'inizio. La riapertura dopo uno stop usa `apertura(k)` come nella 257 (`W5 × 1,5`, ordine limite a `s`).
10. **F5: giorno dello stop e ripartenza.** La 257 usa `D = day0 + t // 24` (giorno di calendario contato dal lunedì, **non** dall'ora h) e riparte dal primo periodo con
    `lunedì ≥ lun_ok(D + 3)`; con h ≠ 0 `day0 + t//24` è il giorno «del periodo», non il giorno di calendario. Chiusura: come la 257, `D = day0 + t // 24` con `t` = ora
    dentro il periodo (ripartenza al lunedì stesso **ora h** dopo); si scrive che il «giorno» è relativo al periodo. Per G11 vale come la 276 (`day0`, giorno d'inizio del
    periodo, `lun_ok(day0 + 3)`).
11. **F5: la serie dei giorni e le settimane per l'esame.** Una settimana con h ≠ 0 è un periodo di 168 ore. Chiusura: la serie dei giorni ha 1.456 righe, una per blocco di 24
    ore dall'ora `s`, `capitale_fine_giorno` alla fine del blocco; le settimane sono i 208 periodi (rendimento = capitale dopo il periodo / capitale prima − 1), allineati
    per lunedì d'inizio con H0 (differenza settimana per settimana sulle stesse 208 righe).
12. **Il confronto «contro H0 della stessa strategia».** Chiusura: G11 H_h contro G11 H0, F5 H_h contro F5 H0 (le basi senza le monete senza candele, punto 3); mai G11 contro F5.
    Le ore vicine per h=1 sono solo h=2 e per h=23 solo h=22 (H0 non conta, come la 276 punto 17). Il t con le settimane efficaci come la 257 (positivo = meglio di H0).
13. **T3 e T6 di G11: capitale, stop e valore alle 00:00.** Come la 276 (punti 3 e 15 della sua verifica): parti H0, H8, H16 (T3) e H0, H4…H20 (T6), ognuna con capitale 1/n,
    il suo stop e la sua ripartenza, somma dei valori delle parti; la serie dei giorni è il valore alle 00:00. T3 e T6 usano le serie orarie delle parti G11 già calcolate
    (le parti H4, H12, H20 sono tre delle 24 ore, nessun calcolo in più). **F5 non ha T3 e T6** (le regole non li citano): confermo che non si fanno.
14. **L'esame con le 50 varianti.** `asticella.esame` conta le famiglie per correlazione, non le varianti. Chiusura: si passano le 50 serie settimanali (24 + T3 + T6 di G11
    e 24 di F5, H0 compresi) con i nomi «279 G11 H0»…«279 F5 H23»; l'N lo dice la funzione e si scrive (le due strategie sono correlate fra loro e con G1: probabile famiglia
    sola con le altre prove, da non decidere nel codice). «Nessun anno negativo» si valuta per ogni variante sul suo anno d'inizio. Il riferimento sulla famiglia nel registro è
    «l'ora del ribilancio» come scritto.
15. **Misure da scrivere.** Per ogni variante: composto, Sharpe dei giorni (365), discesa dalle chiusure orarie, composto per anno, spese annue e funding incassato come nella 276
    (punto 20), differenza contro H0 (media, t). Le curve delle 24 ore: due tabelle (G11 e F5), più la tabella dei controlli. T3 e T6: criteri della 276 (Sharpe più alto di H0,
    discesa non più profonda, composto almeno il 95% di H0).
16. **Registro delle varianti.** Come il punto 21 della 276: `research/trials/duecentosettantanovesima.csv`, una riga per variante con id `G11_H0`…`G11_H23`, `G11_T3`, `G11_T6`,
    `F5_H0`…`F5_H23`, seme 279; righe di controllo («controllo, non variante») per parità dei regolamenti, parità del segnale di G11, controllo del motore di G11 e di F5;
    una riga di errore per ogni variante fallita. Un solo file `risultati_duecentosettantanovesima/`, nomi `giorni_G11_H3.csv.gz`, `giorni_F5_H3.csv.gz`.

## Costi di errore da conoscere
* Il controllo di G11 dipende dal punto 6 della 276 (apertura su apertura): è già stato corretto lì; per F5 la stessa correzione va decisa (punto 6 qui) **prima** del calcolo,
  altrimenti rischia lo stesso 2-3% di differenza visto sulla 276 con la sola chiusura.
* Il «H0 con il ripiego» di F5 usa il rendimento del pannello nelle 16 monete senza candele (0,54% del peso).

## Tempo di calcolo (stimato da misure)
* Contesto della 276 una volta sola: ~1 minuto (misurato 58 s); contesto della 257 per i pesi di F5 e i rapporti orari: ~15 s in più.
* G11: ogni ora ~20-25 s (come la 276: volatilità e segnale ~3 s, `pesi_banda` 0,3 s, rendimenti per periodo ~5 s, `spese_a_limite` ~10 s, simulazione ~2 s) × 24 = **~9 minuti**;
  T3 e T6 senza calcolo nuovo.
* F5: 208 periodi invece di 1.456, 168 ore ciascuno: ogni ora ~8-10 s (le spese su ~10.000 ordini sono 1-2 s) × 24 = **~4 minuti**.
* Controlli (parità, G11 e F5 con il ripiego): ~1 minuto. Esame con 50 serie e correlazioni: 2-3 minuti. Scrittura di 50 serie e del registro: meno di 1 minuto.
* **Totale ~20 minuti** su un solo processo, memoria sotto i 3 GB.

## Domande aperte (per la sessione principale)
* Punto 6: la correzione apertura su apertura vale anche per F5 (proposta: sì)?
* Punto 5: per F5 il controllo passa al 2% come scritto, con le stesse ore di stop della 257 (proposta), o allo 0,5% della 257?
* Punto 10: il giorno dello stop di F5 resta relativo al periodo (come la 257)?
* Punto 13: T3 e T6 solo per G11 (proposta)?
