# Risultati della prova 280 (il filtro di tendenza con cinque finestre fisse)

Periodo di sviluppo (4 gennaio 2021 - 29 dicembre 2024, 1.456 giorni); nessuna lettura del periodo chiuso. Calcolo del 19 dicembre 2026, 427 secondi. Numeri in rendimento composto (3,0 = +300%).

## Riepilogo
* Esito secondo l'esame scritto prima (5 punti): **nessuna delle 4 varianti passa tutti e 5**. Il punto 3 (somma dei giorni in perdita più piccola) fallisce in tutte e 4; il punto 5 passa per MV-g di G1 e per MV-m di F5 (probabilità 0,81 e 0,82) e fallisce per MV-m di G1 (0,78) e MV-g di F5 (0,67). Tutte e 4 «non promettente».
* Robustezza (il fine della prova): MV-m e MV-g di **G1** sono «più robuste» (vantaggio al 74% e al 98% di T1_s e non sotto la peggiore finestra singola). Quelle di **F5** no: 69% e 49% del vantaggio di T1_s (la peggiore finestra singola è superata, ma non il 70%).
* Cancello 0: MV-m e T1_s hanno lo stesso stato nel 96,9% (G1) e nel 97,0% (F5) delle monete-giorno: **sopra 0,95**, quindi MV-m è molto vicina a T1_s con un altro nome (phi 0,94).
* Le finestre singole non sono vicine fra loro: nel 2022-2024 il vantaggio sulla base va da -0,07 (10 giorni) a +6,6 (20 giorni) su G1 e da -0,58 (50 giorni) a +19,7 (20 giorni) su F5. I 20 giorni restano la finestra migliore, e il voto delle cinque dà un vantaggio più basso di T1_s ma sopra la media delle singole.
* Controlli passati: G1 e F5 senza filtro ridanno la 257 (differenza 0); la finestra 20 ridà T1_s della 275 (62,9685) e della 278 (91,5601) con differenza 0.

## La prova come è scritta (citata, non riformulata) e scala di tempo
Regole: `research/programma7/DUECENTOTTANTESIMA.md` (con «Chiuso prima del calcolo») e `research/programma7/verifica_duecentottantesima.md`, commit adbe51f. «Cinque finestre fisse della media: 10, 15, 20, 30, 50 giorni (T1 con quella finestra). Per ogni moneta e giorno, q = quota delle finestre calcolabili che dicono "su" (per il lato comprato) o "giù" (per il venduto)». MV-m: resta se almeno 3 su 5 d'accordo; MV-g: peso x q poi pesi rifatti. Varianti {MV-m, MV-g} x {G1, F5} = 4; esame a 5 punti contro la stessa strategia senza filtro; robustezza: vantaggio di MV almeno il 70% di quello di T1_s e non sotto la peggiore delle cinque finestre singole.
Scala di tempo: G1 giornaliera con candele a 1 ora; F5 settimanale (decisione il lunedì) con candele a 1 ora. Seme 0.

## Implementazione (file, commit)
`research/programma7/duecentottantesima.py` (importa il motore della 275 e della 257 e `tendenze278` della 278 per il controllo, senza modificarli). Commit di partenza del calcolo: vedi colonna «commit» di `research/trials/duecentottantesima.csv` (il file della prova non era ancora committato al momento del calcolo). Sviluppo: `vault.pannello_sviluppo` e `vault.ore_sviluppo` soltanto.

## Varianti provate
4 varianti: MV_m_G1, MV_g_G1, MV_m_F5, MV_g_F5. In più, solo da mostrare e non contate: 10 finestre singole (`mostra_G1_f10` ... `mostra_F5_f50`), 2 basi, 2 controlli contro la 257, 2 controlli di T1_s, 4 righe di sintesi (`esito_*`). Registro: `research/trials/duecentottantesima.csv` (24 righe, in sola aggiunta). Nessuna variante fallita.

## Risultati
Base senza filtro, 2022-2024 (stessa corsa continua): G1 +2,92, Sharpe 1,46, discesa oraria -45,9%, somma giorni in perdita -6,469, spese 0,096 punti l'anno, 1 stop. F5 +4,67, Sharpe 1,83, discesa -43,0%, perdite -6,385, spese 0,049, 2 stop.

| Variante | 2022-24 | per anno 2021 / 22 / 23 / 24 | Sharpe 22-24 | discesa oraria | perdite 22-24 | spese l'anno | stop | senza le 5 / 10 migliori settimane (2021-24) | punti 1-5 | esame (prob., t) |
|---|---|---|---|---|---|---|---|---|---|---|
| MV_m_G1 | +7,79 | 4,59 / 0,76 / 0,40 / 2,57 | 1,72 | -41,7% | -8,446 | 0,263 | 1 | 14,0 / 5,4 | 1 1 0 1 0 | 0,78 (3,61) |
| MV_g_G1 | +9,39 | 6,07 / 0,65 / 0,39 / 3,54 | 1,72 | -38,2% | -9,306 | 0,246 | 2 | 21,2 / 8,1 | 1 1 0 1 1 | 0,81 (3,61) |
| MV_m_F5 | +18,31 | 2,42 / 1,75 / 1,29 / 2,06 | 2,22 | -37,5% | -8,262 | 0,073 | 3 | 16,8 / 6,9 | 1 1 0 1 1 | 0,82 (3,73) |
| MV_g_F5 | +14,36 | 2,21 / 1,62 / 0,87 / 2,14 | 2,00 | -41,5% | -8,937 | 0,079 | 3 | 11,4 / 3,8 | 1 1 0 1 0 | 0,67 (3,40) |

Base senza le 5 / 10 migliori settimane (2021-24): G1 5,79 / 2,19; F5 10,13 / 4,63. Lati-giorno in cui la regola dei 5 ha spento il filtro (comprati / venduti): MV_m_G1 389 / 379, MV_g_G1 166 / 173, MV_m_F5 50 / 59 (settimane), MV_g_F5 23 / 29. Nessun anno negativo in nessuna delle 4. Dettagli in `risultati_duecentottantesima/tabella_varianti.json` (compreso l'esame intero e la differenza settimana per settimana contro la base) e `esame.json`.
Cancello 0 (`cancello0.json`): G1 stesso stato 0,9693, phi 0,939, monete tolte 48,0% (MV-m) contro 47,9% (T1_s); F5 stesso stato 0,9701, phi 0,940, tolte 48,0% contro 48,1%. Per MV-g la media di q meno lo stato di T1_s: vedi il file.
Serie dei giorni: `risultati_duecentottantesima/giorni_<G1|F5>_MV_<m|g>.csv.gz`.

## Variante migliore e sua sensibilità alle varianti vicine
Nessuna variante passa i 5 punti, quindi non c'è una «migliore» secondo l'esame. Per rendimento 2022-2024: G1 MV_g (+9,39), F5 MV_m (+18,31). T1_s accanto, senza peso: G1 +9,54, Sharpe 1,91, discesa -36,2%, 1 stop; F5 +24,41, Sharpe 2,43, discesa -37,8%, 2 stop.
Le cinque finestre singole (solo da mostrare), 2022-2024 / Sharpe / discesa / stop:
* G1: 10 giorni +2,85 / 1,19 / -60,5% / 2; 15 +7,26 / 1,75 / -38,6% / 1; **20 +9,54 / 1,91 / -36,2% / 1**; 30 +4,50 / 1,31 / -55,0% / 3; 50 +3,26 / 1,22 / -59,8% / 3. Vantaggio sulla base (punti): -0,07, +4,34, +6,62, +1,58, +0,34.
* F5: 10 +7,29 / 1,66 / -53,3% / 3; 15 +16,14 / 2,15 / -39,2% / 2; **20 +24,41 / 2,43 / -37,8% / 2**; 30 +14,01 / 2,11 / -37,5% / 1; 50 +4,09 / 1,34 / -53,1% / 4. Vantaggio: +2,62, +11,47, +19,74, +9,35, -0,58.
Robustezza (`robustezza.json`): G1 MV-m 4,87 punti = 74% di T1_s, sopra la peggiore (-0,07): robusta; G1 MV-g 6,47 = 98%: robusta; F5 MV-m 13,64 = 69%: non robusta (per un punto); F5 MV-g 9,70 = 49%: non robusta. Le due versioni di F5 stanno sopra la peggiore singola (-0,58) ma sotto il 70%.

## Anomalie e possibili errori di motore o dati
Nessun errore di motore o dati trovato. Tutti i controlli sono passati con differenza zero. Da notare, non è un errore: le spese di MV sono 2-3 volte quelle della base (G1 0,246-0,263 contro 0,096; F5 0,073-0,079 contro 0,049) perché il filtro cambia i pesi più spesso; il punto 3 (giorni in perdita) peggiora in tutte e 4 come per T1_s, che nella 275 (G1) e nella 278 (F5) ha lo stesso punto 3 falso (letto nelle loro tabelle).

## Varianti non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
1. Il punto 3 fallisce per tutte e anche per T1_s della 275 e della 278: è il segno che «somma dei giorni in perdita più piccola» è un punto che il filtro non può passare perché toglie monete e quindi rende i giorni più concentrati? La sessione principale lo valuta; non l'ho toccato.
2. La robustezza di F5 sta a 69% contro la soglia del 70%: la soglia è un taglio netto, come scritto; non l'ho arrotondata.

## Letture delle regole che ho dovuto scegliere
* Le 15 proposte della verifica sono state applicate come scritte (soglia q > 0,5 per MV-m, segno 0 non conta, regola dei 5 con le monete che restano per MV-m e con q > 0 per MV-g, F5 sulle 260 righe con misure sulle 208 settimane).
* «Settimane migliori tolte»: il composto delle settimane lunedì-lunedì (208) senza le 5 e le 10 migliori, su 2021-2024 (nel codice della 275 non c'è; N = 5 e 10 come da verifica punto 12).
* Cancello 0: l'insieme è le monete-giorno con peso diverso da zero senza filtro, i due lati insieme (la verifica diceva «per lato»: ho riportato il valore dei due lati uniti per strategia, non lato per lato).
* Vantaggio di robustezza: rendimento composto 2022-2024 meno la base, differenza in punti di rendimento composto (non in percentuale relativa).
