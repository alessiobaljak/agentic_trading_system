# Prova 300 (flusso degli ordini a pronti): verifica prima del calcolo

Scritta il 24 dicembre 2026. Regole: `TRECENTESIMA.md` (commit 3009ef2). Nessun rendimento della strategia né rendimento dopo il segnale
è stato calcolato o guardato. Conteggi: `trecentesima_cancello0.py` (21 secondi), numeri in `risultati_trecentesima/cancello0.json`.

## Esito
Le regole diventano eseguibili con le scelte qui sotto. Due punti cambiano l'esito e vanno decisi da chi scrive le regole (1 e 2).

## Cancello 0
| controllo | soglia | misurato | esito |
|---|---|---|---|
| almeno 60 monete con il segnale in almeno il 90% delle settimane dal luglio 2021 (182 settimane) | | lettura A (monete che, una per una, hanno il segnale nel 90% delle settimane): **33**. Lettura B (settimane con almeno 60 monete): **100%** | A fallisce, B passa (domanda 1) |
| monete in comune con F5 sullo stesso lato | al massimo 0,40 | 0,316 delle monete di FP-A (massimo di una settimana 0,575); 0,229 delle monete di F5 | passa |
| correlazione per rango media con il segnale di F5 | entro ±0,5 | +0,11 | passa |
| con la quota degli acquisti del perpetuo dei 7 giorni | sotto 0,7 | +0,27 | passa |
| con il rendimento dei 7 giorni prima | sotto 0,6 | +0,20 (massimo di una settimana 0,64) | passa |

Informazione: correlazione per rango con la stessa formula sul perpetuo +0,27; stesse monete sullo stesso lato del controllo 0,31; pareggi di S: 0.

## Copertura
* Monete entrate nelle 100 fra 2021 e 2024: 259 colonne del pannello. Senza coppia a pronti: 8 (1000RATS, ETHW, KAS, LUNA2, MYRO, ORBS,
  TOKEN, ZETA). Con coppia ma solo dal 2025: 2 (BIGTIME, ONDO; il primo file è di aprile 2025).
* Monete con il segnale per settimana: minimo 27 (4 gennaio 2021), mediana 99; medie per anno 71,7 / 99,2 / 99,1 / 95,3; mai sotto 20;
  sotto 60 in 15 settimane (tutte prima di luglio 2021). Per lato almeno 5, in media 17,9.
* Nelle 100 di F5 in media 0,7 monete a settimana senza coppia e 0,75 con la coppia ma senza segnale.
* Nomi: chiusura a pronti contro chiusura del perpetuo (con il multiplo), mediana dei 7 giorni: nessuna moneta-settimana con il segnale
  oltre il 5% di scarto. Nomi e multipli sono quindi a posto.
* Flusso del perpetuo mancante dove c'è quello a pronti: 53 monete-settimana (37 il 4 aprile 2022, 16 di ICP fra ottobre 2022 e febbraio 2023).
* Le regole dicono 431 nomi su 564 con la coppia; `scarico_spot.json` ne ha 433. Non cambia niente nell'universo.
* Scarico: fatto con le funzioni di `programma6/scarico_spot.py` e `scarico_giorni.py`, **solo i mesi fino a dicembre 2024**, senza
  riscrivere `scarico_spot.json`.

## Punti ambigui e scelta proposta
1. **Il cancello delle 60 monete.** Proposta: lettura B (in almeno il 90% delle settimane dal luglio 2021 ci sono almeno 60 monete con il
   segnale). La lettura A non è raggiungibile con un universo di 100 che cambia. Detto onestamente: la scelta è fatta avendo visto i due numeri
   (conteggi, non rendimenti).
2. **Costi.** La regola scrive «0,05% a mercato per lato» e «come nelle prove 296-297», ma il motore di quelle prove usa gli ordini a limite
   (`cinquantaseiesima.spese_a_limite`). Proposta: **a mercato**, come è scritto il numero (più prudente). Si fa senza toccare il motore: dopo
   `periodi_F5` si sostituiscono le spese del periodo e quelle di riapertura con quelle a mercato. La base F5 delle compagne resta quella
   salvata (a limite).
3. **Taglio al 2024.** Nel programma si leggono solo i file con mese fino a 2024-12 e solo le righe fino al 31 dicembre 2024, con un
   `assert` sull'ultimo giorno caricato e `vault.controlla_serie` sulle serie. Prezzi e funding con `vault`.
4. **Nomi, multipli, rilanci.** Cartella del nome del perpetuo, nome a pronti da `scarico_spot.json`. Le colonne `_prima_del_` e i contratti
   rilanciati passano da `seconda.simbolo_base`: stesso intervallo di giorni per perpetuo e pronti (la storia del flusso riparte al rilancio).
5. **Settimane senza coppia o senza dati a pronti.** La moneta non entra quel lunedì; non si rimpiazza (l'universo resta quello di F5 meno le mancanti).
6. **Finestra 30, minimo 20, 25 settimane.** f su tutta la storia a pronti (anche prima del 2020, solo passato). S con deviazione standard
   (divisore n-1) sugli ultimi 30 lunedì di calendario, oggi compreso, almeno 20 valori. In più «almeno 25 settimane di flusso» = almeno 25
   valori di f in tutta la storia fino a oggi. La lettura «25 negli ultimi 30» dà gli stessi conteggi (differenza media 0). Giorno con volume:
   volume maggiore di zero; f non definita se acquisti o vendite sono zero.
7. **Quinti e pareggi.** Come `terza.pesi_portafoglio`: k = parte intera di n/5, ordinamento stabile (a parità, ordine delle colonne), pesi
   uguali, meno di 20 monete = settimana senza posizioni (non succede mai).
8. **Prezzo del perpetuo che manca a metà settimana.** Come il motore: ultima chiusura oraria tenuta fino a domenica; al lunedì dopo si paga il
   giro. Senza candele nella settimana: rendimento del pannello all'ultima ora.
9. **Motore di FP-B.** Lo stesso di FP-A, con stop del 35% dal massimo (la regola della sezione 4 vale per tutte e due), 100% comprato: si
   passano al motore i pesi divisi per 1,5 (il motore li moltiplica per 1,5). Si scrive quanti stop scattano; nessuna variante senza stop.
10. **Il controllo col flusso del perpetuo.** Stessa formula sul volume del perpetuo, stesso motore, costi e stop. Il confronto si fa sulle
    monete che hanno tutti e due i flussi (FP-A ricalcolata su quelle solo per il confronto). Decide il rendimento settimanale netto medio sulle
    208 settimane: FP-A deve essere più alto. L'esame usa FP-A con il suo universo.
11. **Se il motivo economico o il residuo falliscono** il «no» vale per tutta la prova, anche per FP-B e per le compagne.
12. **Residuo.** Ogni settimana regressione fra monete (con costante) di S sul rendimento del perpetuo da chiusura di domenica a chiusura di
    domenica; quinti sul residuo; decide la media del lordo di solo prezzo (senza spese, funding e stop) sulle 208 settimane, che deve essere sopra zero.
13. **Le 500 estrazioni (seme 300).** S rimescolato fra le monete che ce l'hanno quella settimana (la stessa estrazione per FP-A e FP-B). Vero e
    caso con lo stesso conto veloce settimanale (`terza.conto`, spese a mercato, funding, senza stop), misura = netto medio settimanale.
    FP-B: eccesso sul paniere a pesi uguali delle stesse monete (100%, stessi costi). Il paniere non cambia col rimescolamento. Serve superare il 95° percentile.
14. **Prima settimana e 2021.** 4 gennaio 2021 - 23 dicembre 2024 (fine 29 dicembre), 208 settimane. Il 2021 non è parziale: ha tutte le sue
    settimane, con meno monete all'inizio (27). Entra nell'esame come gli altri anni.
15. **Esame.** `asticella.esame` con le due serie `300 FP-A` e `300 FP-B` insieme (netto del motore con stop); «ogni anno positivo» come in
    `in_vigore`; accanto gli anni composti.
16. **Compagne.** `compagna` della 295 (criteri della 224 senza modifiche), basi come nelle 298 e 299:
    `risultati_duecentocinquantasettesima/base_F5.csv.gz` e `risultati_duecentottantanovesima/confronto_T1s_F5.csv.gz`.
17. **Sensibilità.** Scarto 0,10% su tutte le monete (BTC, ETH e SOL comprese), senza verdetto.
18. **Misure da riportare.** K2 = `programma6/risultati_ventottesima/settimane_K2.csv.gz` tagliata al 2024 (solo correlazione; costi e leva
    diversi). Bitcoin = perpetuo da apertura di lunedì ad apertura di lunedì; soglie ±5% su quello.
