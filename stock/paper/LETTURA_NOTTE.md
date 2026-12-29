# La notte fra azioni con il modello: come si legge in avanti (scritto il 24/12/2026, prima della prima notte)
**Linea principale: 176-notte** (prova 176, versione V2: 25 titoli comprati e 25 venduti allo scoperto fra i 1.500 più scambiati, asta di chiusura → asta d'apertura, soli corti facili da prendere in prestito, leva 1). Prima decisione: chiusura del **24 dicembre 2026** (seduta corta, decisione alle 12:45), prima uscita il 28 dicembre.
Il 2025-2026 è stato letto 25 volte da questa famiglia: non può più confermare niente. Contano solo le notti da oggi in poi.
**Niente ritocchi**: modello, numero di titoli e regole restano questi. Il modello si riaddestra una volta l'anno, a inizio gennaio, con le stesse impostazioni (`prova_176.insieme anni 2027`).

| Quando | Cosa si guarda | Va avanti se | Si ferma e se ne parla se |
|---|---|---|---|
| ogni lunedì | rendimento, notte dello SPY, titoli uguali fra calcolo e ricerca | calcolo e ricerca danno gli stessi titoli (almeno 45 su 50) | meno di 45 su 50: è un errore, si cerca subito |
| dopo 60 notti (circa fine marzo 2027) | guadagno totale oltre gli interessi; discesa | sopra zero, discesa entro −11% | sotto −5%, o discesa oltre −11% (la peggiore del 2025-2026) |
| dopo 120 notti (circa fine giugno 2027) | guadagno annuo, t, giorni e mesi in guadagno | più dello SPY con discesa non superiore; giorni almeno 52 su 100, mesi almeno 4 su 6 | sotto zero |

Atteso onesto (revisore): 15-20% l'anno a leva 1 prima dello scarto, 10-15% con 0,01% di scarto per lato. In 60 notti il caso può dare da −10% a +18% anche se la strategia è buona: un mese storto non vuol dire niente.
**Quello che il paper non può dire**: se gli ordini d'asta si eseguono davvero al prezzo ufficiale. Il conto demo di Alpaca, secondo la sua documentazione, esegue contro il prezzo del momento e non simula l'asta.

## Le spese vere (aggiunto il 26/12/2026, prima della prima notte)
Il solo piano di Alpaca che usa le aste chiede 30.000 $ di deposito e 0,0040 $ per azione (https://alpaca.markets/elite). La misura 193 dice che così l'attesa scende: 19,3% l'anno nel 2018-2024 e 12,4% nel 2025-2026 (SPY 13,5% e 11,9%), 5,4% contro 9,9% senza il 2020 e il 2021. Dalla prima notte il paper scrive quindi anche la linea `176-notte-spese`: 0,01% di scarto e 0,0043 $ per azione per lato.
**Le soglie qui sopra restano com'erano; una proposta con soldi veri guarda però solo `176-notte-spese`**, che deve rendere più dello SPY degli stessi giorni.

## Tolte il 29/12/2026 dal proprietario: le linee 197 e 208
«Si rimuovile»: erano entrate nel paper come misure senza seguire la regola di pietra (`../VAULT.md`). Dal 29/12 il programma non le calcola più; le loro due notti (24 → 28 e 28 → 29 dicembre) restano in `notte_t5.csv` e
`notte_gratis.csv`. Le tre sezioni qui sotto che ne parlano sono storia e non valgono più; resta la foto dei titoli non prestabili, che serve alla `176-notte`.

## Due linee di sola misura: 10 titoli per lato (scritto il 26/12/2026, prima della prima notte)
La prova 197 (`ricerca/prova_197/RISULTATI.md`) dice che con 10 titoli per lato invece di 25 il guadagno dopo le spese vere quasi raddoppia (37,7% e 23,7% l'anno contro 19,1% e 12,5%). La versione fissata però sta **sul filo** della sua lettura (0,8007 contro 0,80, meno contando tutte le versioni viste) e i due periodi erano già visti: servono notti nuove. Dalla chiusura del 24 dicembre il paper calcola quindi anche:
* `197-dieci`: i primi 10 e gli ultimi 10 dello stesso punteggio della 176;
* `197-dieci-netta`: lo stesso, togliendo la commissione dal punteggio prima di scegliere.
Contano le righe con `-spese` (0,01% di scarto e 0,0043 $ per azione per lato). **Non sono strategie promosse**: niente ordini, niente pagina, nessun posto nel demo.
**Lettura, fissata adesso.** Dopo 60 notti si guarda e basta. Dopo 120 notti (circa fine giugno 2027) una linea si propone al revisore se, sulle righe con le spese: rende più dello SPY degli stessi giorni con discesa non superiore **e** più di `176-notte-spese`. Se lo fanno tutte e due si propone `197-dieci-netta` solo se batte anche `197-dieci`, altrimenti `197-dieci`. Se nessuna lo fa, le due linee si chiudono. Nessun ritocco nel frattempo.
**I venduti**: dal 28/12 il paper usa l'elenco dei non prestabili salvato il pomeriggio stesso (`non_prestabili_sera.csv`), non quello del giorno dopo; accanto alla lettura si riporta quante volte un titolo dei primi 10 era vietato.

## La linea senza commissioni (scritto il 28/12/2026 alle 08:20 UTC, prima della prima notte)
La documentazione di Alpaca dice che sul conto senza commissioni gli ordini a mercato mandati prima delle 9:28 si eseguono al prezzo ufficiale d'apertura (`ricerca/prova_198/RISULTATI.md`). Il paper calcola quindi anche `197-dieci-gratis`: gli stessi 10 comprati e 10 venduti di `197-dieci`, entrata alle 15:58 alla lettera o al denaro **veri** di quel momento, uscita al prezzo ufficiale d'apertura, nessuna commissione, tassa e prestito al 3%. Prezzi di ogni titolo in `notte_gratis.csv`.
**Lettura**: è la linea da guardare per un conto da 10.000 $. Dopo 60 notti si guarda e basta; dopo 120 notti si propone al revisore se rende più dello SPY degli stessi giorni con discesa non superiore. Nessun ritocco nel frattempo.

## La linea dei soli comprati (scritto il 28/12/2026 alle 11:15 UTC, prima della prima notte)
La misura 208 dice che i 10 titoli comprati da soli, su metà del conto, rendono sul passato 44,7% e 16,8% l'anno (SPY 13,6% e 11,9%). Il paper calcola quindi anche `208-soli-comprati`: gli stessi 10 comprati di `197-dieci-gratis` agli stessi prezzi veri, senza vendite allo scoperto, senza contare l'interesse sull'altra metà del conto.
**Lettura**: serve a sapere quanto si perde se i titoli da vendere non si trovano. Dopo 60 notti si guarda e basta; dopo 120 si propone al revisore al posto di `197-dieci-gratis` solo se rende più dello SPY degli stessi giorni con discesa non superiore **e** se più di 2 dei 10 venduti, in media, risultano non prestabili nella foto del pomeriggio. Nessun ritocco nel frattempo.

## Misura di contorno sulle notti 11-23 dicembre 2026 (scritta prima del calcolo, 25/12/2026)
La 13, sorella semplice della 176, ha perso in tutte e quattro le notti di paper dal 21 al 24 dicembre (−3,4%), e dal 6 dicembre le borse scambiano anche di notte. Per sapere se anche la 176 soffre, si calcolano con il codice del paper, senza ritocchi, le notti dopo l'ultimo giorno usato nella ricerca e prima dell'inizio del paper (chiusure dall'11 al 23 dicembre).
**Non contano** nelle soglie delle 60 e 120 notti e non cambiano niente nella strategia, qualunque sia l'esito: sono 9 notti, troppo poche per decidere. Si scrivono qui e basta.
**Esito (25/12/2026)**: la 176 fa **+1,91%** in 9 notti (+1,73% con 0,01% di scarto per lato), 4 notti buone su 9, notte peggiore −1,02%, migliore +1,57%; la somma delle notti dello SPY +3,11%. La 175 sui grandi +3,63%, la 176 sui medi +0,20%. Nelle tre notti in cui la 13 perdeva di più (21, 22 e 23 dicembre, uscite del 22, 23 e 24) la 176 fa +1,44%, −0,59% e −0,17%. Nessun segno che si sia rotta; 9 notti non provano nemmeno il contrario.
