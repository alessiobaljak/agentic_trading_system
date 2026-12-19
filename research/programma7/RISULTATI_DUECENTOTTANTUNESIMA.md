# Risultati della prova 281 (F5 con il filtro di tendenza riguardato ogni giorno) — 19 dicembre 2026

## Riepilogo
Esito secondo l'esame scritto prima: **non promettente**, tutte e due le varianti. Passano il cancello 0 (spese in più 3,96 e 6,77 punti l'anno, soglia 8), ma
non battono F5 T1_s in nessun anno e il punto 5 dell'esame non passa (probabilità che non sia fortuna 0,40 e 0,35 contro soglia 0,80). Nei 5 punti contro F5 senza
filtro passa solo il primo (rendimento 2022-2024 e 2 anni su 3). Le uscite a metà settimana lasciano il conto sbilanciato su un lato (peso tolto in contanti): la discesa oraria
sale a circa -79% (F5 T1_s -37,8%, F5 senza filtro -43,0%) e gli stop passano da 2 a 14-15. Controlli di partenza tutti passati (differenze 0,0 con la 257 e la 278).
Calcolo sul periodo di sviluppo (fino al 29 dicembre 2024, ultimo giorno intero del motore); periodo chiuso non toccato. Credibilità non giudicata.

## La prova come è scritta (citata, non riformulata) e scala di tempo
Regole: `research/programma7/DUECENTOTTANTUNESIMA.md` con «Chiuso prima del calcolo» e `verifica_duecentottantunesima.md` (19 proposte accettate, commit addada2).
«**MF-u (solo uscita)**: se una moneta tenuta passa dalla parte sbagliata (comprata sotto la media dei 20 giorni, venduta sopra) il suo peso va a zero fino al lunedì dopo (il peso tolto resta in contanti, non si ridistribuisce); il lunedì si rifà tutto come la 278. **MF-r (uscita e rientro)**: come MF-u, e se la moneta torna dalla parte giusta rientra con il peso del lunedì (quantità del lunedì).» Cancello 0: 8 punti percentuali del capitale l'anno in più rispetto a F5 T1_s.
Scala di tempo: settimanale con candele a 1 ora, controllo ogni giorno alle 00:00 UTC (giorni 1-6 della settimana).

## Implementazione (file, commit)
`research/programma7/duecentottantunesima.py` (funzione nuova `simula_mf`, `maschere`, `prepara`); importa 257, 275, 278 senza modificarle. Eseguita con il commit di base `addada2`
(il file della prova non è ancora committato: lo fa la sessione principale). Seme 0. Tempo: 292 secondi. Log: `risultati_duecentottantunesima/log.txt`.

## Varianti provate (numero totale, elenco, percorso del registro)
2 varianti: `F5_MF-u`, `F5_MF-r`, tutte e due calcolate. Registro: `research/trials/duecentottantunesima.csv` (9 righe: 2 controlli, 1 riferimento T1_s, 2 cancello 0, 2 varianti, 2 righe di sintesi dell'esito; solo 2 sono varianti).

## Risultati (per variante: rendimento, discesa più grande, Sharpe, costo)
Cancello 0 (calcolato prima dei rendimenti, senza stop, capitale 1):
| | giri in più | a settimana | peso scambiato a metà settimana (l'anno) | spese in più (punti l'anno) | esito |
|---|---|---|---|---|---|
| MF-u | 4.583 (tutte uscite) | 22,0 | 91 | 3,96 (metà settimana 5,06, lunedì -1,09) | passa |
| MF-r | 7.002 (5.180 uscite, 1.822 rientri) | 33,7 | 141 | 6,77 (metà settimana 8,03, lunedì -1,26) | passa |
Le spese del lunedì calano perché le monete uscite non vanno più chiuse il lunedì (nessuna ridistribuzione, conto più piccolo).

Misure (rendimento composto; i «×» sono multipli del capitale, +24,41 = +2.441%):
| | 2021-2024 | 2022-2024 | per anno 2021/22/23/24 | Sharpe 2022-24 | discesa oraria 2021-24 | spese l'anno (punti, con stop) | stop |
|---|---|---|---|---|---|---|---|
| F5 senza filtro | +28,2 | +4,67 | 4,15 / 0,58 / 0,50 / 1,39 | 1,83 | -43,0% | 0,049 | 2 |
| F5 T1_s (la 278, ricalcolata) | +90,6 | +24,41 | 2,60 / 1,41 / 1,91 / 2,62 | 2,43 | -37,8% | 0,072 | 2 |
| MF-u | +42,5 | +7,39 | 4,18 / 0,18 / 1,37 / 1,99 | 1,29 | -79,0% | 0,110 | 14 |
| MF-r | +32,0 | +10,44 | 1,89 / 0,65 / 0,69 / 3,09 | 1,40 | -78,7% | 0,140 | 15 |
Senza le 5 settimane migliori (composto 208 settimane): F5 +10,1, T1_s +24,3, MF-u +6,9, MF-r +4,7.
Discesa oraria dentro l'anno 2022/23/24: T1_s -24,5/-25,3/-34,7%; MF-u -53,0/-52,1/-43,7%; MF-r -44,6/-62,5/-41,4%.

I cinque punti contro F5 senza filtro (1 rendimento 2022-24 e 2 anni su 3; 2 Sharpe non più basso; 3 somma dei giorni in perdita più piccola; 4 discesa non più profonda di 3 punti; 5 esame in vigore e nessun anno negativo):
MF-u 1-0-0-0-0, MF-r 1-0-0-0-0. Esame in vigore: MF-u t robusto 2,46, probabilità 0,40, 147 settimane efficaci; MF-r t 2,34, probabilità 0,35, 149 settimane efficaci (nessun anno negativo per entrambe).
Condizione contro F5 T1_s: MF-u e MF-r non battono T1_s in rendimento 2022-2024 (7,39 e 10,44 contro 24,41), non in discesa, in 0 anni su 3 (differenza settimanale media contro T1_s 2022-24: -0,37 e -0,19 punti a settimana, t -0,48 e -0,26). Esito: non promettente (entrambe).
Nota onesta: T1_s è stata guardata sul 2022-2024, quindi non è un riferimento neutro.

## Variante migliore e sua sensibilità alle varianti vicine
Nessuna variante promettente. Fra le due, per rendimento 2022-24 MF-r (+10,4) e per discesa e Sharpe sono uguali; nessuna scelta richiesta (le due si misurano). Nessuna variante vicina provata.

## Anomalie e possibili errori di motore o dati
* Nessun errore di motore o dati. Controlli (`controlli.json`): F5 base contro 257, F5 T1_s contro 278, e `simula_mf` senza uscite contro tutte e due: differenza finale 0,0 e differenza massima giornaliera della 278 riportata nel file; spese del lunedì identiche; funding dei sette giorni uguale al settimanale (2,9e-16); caso (b) un giorno fuori = 1 uscita e 1 rientro con il tratto escluso; caso (c) tutte fuori = nessun contributo dopo il giorno 0.
* Le conte della verifica (4.583 uscite per MF-u; 5.180 uscite e 1.822 rientri per MF-r) combaciano con le mie.
* Non è un errore, ma spiega il risultato: il peso tolto resta in contanti senza ridistribuzione e senza la regola dei 5, quindi a metà settimana i due lati si sbilanciano (la verifica dice che MF-u toglie in media oltre la metà del peso); con il 300% e lo stop al 65% gli stop salgono a 14-15 e il conto passa molte settimane fermo.
* Il motore a chiusure orarie non vede le candele alte e basse a metà settimana oltre alle chiusure (come tutto il motore).

## Varianti non previste che proporrei (non eseguite)
* Uscita a metà settimana con ridistribuzione del peso sulle monete d'accordo dello stesso lato (resta neutra): prova diversa dalla scritta.
* Uscita simmetrica (togliere anche una gamba dall'altro lato per tenere il netto vicino a zero).
Non eseguite.

## Domande aperte
1. Il motore tiene il peso tolto in contanti come da regole: se si vuole sapere se è il filtro o lo sbilanciamento a rovinare il risultato serve una variante con ridistribuzione (non scritta). La sessione principale vuole queste varianti?
2. «Settimane migliori tolte» (rapporto): ho tolto le 5 migliori settimane su 208; lettura mia.

## Letture delle regole che ho dovuto scegliere
* «Batte T1_s» (discesa): letto come discesa oraria 2021-2024 strettamente meno profonda (parità = non battuta) e per anno la discesa dentro l'anno strettamente meno profonda (verifica, ambiguità 13).
* Le spese del lunedì dopo una settimana con uscite sono calcolate sulle monete davvero tenute alla fine della settimana (le uscite non si «ricomprano» a costo nullo): lettura mia, coerente con «costi veri per ogni giro» e con la 278 quando non c'è nessuna uscita (differenza 0).
* Rientro/uscita pagati con l'ordine limite al tocco sulla candela dell'ora 0 del giorno, prezzo di confine = chiusura dell'ora 23 (proposta 2 e 7 della verifica).
* Funding intermedio: giornaliero con le sole monete in posizione nelle settimane con uscite, proporzionale come nel motore nelle altre.
* Punto 3 dei 5 punti e punto 4: come la 278 (perdite 2022-2024 e margine di 3 punti sulla discesa contro F5 senza filtro).
* Cancello 0 per le spese del lunedì: differenza rispetto a T1_s senza stop e a capitale 1, in punti del capitale l'anno su 1.456 giorni.
* Il conto dell'esame: l'esame è stato chiamato con le sole 2 serie nuove (le serie della 275 e 278 già nel mazzo).

File: `research/programma7/risultati_duecentottantunesima/` (controlli.json, cancello0.json, tabella.json, esame.json, giorni_F5_MF-u.csv.gz, giorni_F5_MF-r.csv.gz, log.txt).
