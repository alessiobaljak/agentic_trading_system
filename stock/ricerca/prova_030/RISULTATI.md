# Prova 30: lo scarto vero (13 dicembre 2026)

## Riepilogo
Misura, non strategia: nessun giudizio sulla credibilità. Quotazioni SIP di Alpaca, 114 giorni (uno ogni 20) × 5 finestre da 10 secondi × 500
azioni. Celle 2016-2024: 282.500 (il 4 gennaio 2016 senza universo, vuoto), valide 276.594, troncate 0. Il 2025-2026 (24 giorni, 60.000
celle, 58.261 valide) è stato scaricato dopo la tabella 2016-2024 e letto una volta, solo come conferma.
* Mezzo scarto medio (2016-2024) alla chiusura (finestra 15:59:50): 1,5 punti base (0,015%) sui primi 25, 1,75 su 26-100, 2,1 su 101-250, 2,4 su
  251-500. All'apertura (10:00): 2,8 / 4,0 / 5,7 / 6,9.
* Contro la stima delle prove: per una **entrata alla chiusura** il costo vero è **0,85 volte** la stima sui primi 100 (0,017% contro 0,02%) e
  **0,47 volte** sugli altri 400 (0,024% contro 0,05%). All'apertura (10:00) è il contrario: 1,9 volte sui primi 100 e 1,4 sugli altri.
* Il costo di dimensione è quasi zero per 1.000 e 10.000 $ (meno di 0,1 punti base alla chiusura); a 100.000 $ vale 0,2-1,0 punti base alla
  chiusura e fino a 9,7 all'apertura.
* **Regola di sostituzione applicata**: tutte le 4 fasce di rango, in tutte le 5 finestre, hanno almeno 200 celle valide in almeno 7 anni su 9
  → nessuna unione fra fasce: 180 righe su 180 vengono dalla misura. `risultati/costi_per_fascia.csv` è pronto.
* Prova 18 (conto di controllo, lineare): con costi veri su una entrata alla chiusura cambiano segno (da negativo a positivo) **19 varianti su
  111** (rapporto 0,51), 4 con il rapporto 0,85 (solo titoli grandi), 20 con 0,47; nessuna da positivo a negativo.

## La prova come è scritta
Regole: `stock/ricerca/prova_030/REGOLE.md` (commit 3e71c65, dalla riga 30 di `stock/REGISTRO.md`), citate e non riformulate:
«Quotazioni storiche denaro-lettera di Alpaca, `GET data.alpaca.markets/v2/stocks/quotes` (...) `feed=sip`», un giorno di borsa ogni 20 dal
4 gennaio 2016 al 31 dicembre 2024, cinque finestre da 10 secondi (10:00:00, 12:00:00, 15:30:00, 15:55:00, 15:59:50, ora di New York), le 500
azioni più scambiate nel mese prima (`universo_mensile(500)`), fasce per rango (1-25, 26-100, 101-250, 251-500) e per prezzo (sotto 20 $,
20-100 $, sopra 100 $). Scala di tempo: quotazioni in finestre di 10 secondi, un giorno su 20. Scelte mie: `VERIFICA.md` (15 punti).

## Implementazione
`griglia.py` (di prima), `scarica.py` (un riassunto per cella, un file per giorno in `stock/ricerca/dati/p30_*`, ripresa automatica, limite 190
richieste al minuto, 8 richieste insieme), `prova.py` (tabelle), `VERIFICA.md`. Non committato da me (non richiesto). Il commit dei dati non
serve: `dati/` è ignorato da git. Seme: nessun elemento casuale.

## Varianti provate
1 misura (nessuna variante). Registro delle varianti: non applicabile (nessuna variante; nessuna famiglia nuova, N invariato).

## Risultati (2016-2024, tutti gli anni insieme, pesati per celle valide; punti base = 0,01%)
Mezzo scarto medio per fascia di rango × finestra (mediana e 90° percentile in `tabella_fascia_finestra_anno.csv`, per anno):

| fascia | 10:00 | 12:00 | 15:30 | 15:55 | 15:59:50 | celle valide (15:59:50) |
|---|---|---|---|---|---|---|
| 1-25 | 2,75 | 1,90 | 1,55 | 1,44 | 1,53 | 2.799 |
| 26-100 | 4,02 | 2,43 | 1,87 | 1,75 | 1,75 | 8.383 |
| 101-250 | 5,66 | 3,21 | 2,33 | 2,13 | 2,08 | 16.766 |
| 251-500 | 6,91 | 3,80 | 2,73 | 2,47 | 2,43 | 27.895 |

Mediana alla chiusura: 1,16 / 1,32 / 1,58 / 1,76; 90° percentile: 2,84 / 3,28 / 3,82 / 4,46. All'apertura 90°: 5,9 / 9,0 / 11,7 / 14,4.
Per anno (media, 15:59:50): il 2020 e il 2021 sono i più larghi (1° gruppo 2,1; 251-500 3,4-3,75), il 2017-2018 i più stretti (1,2 e 1,7-1,8).
Per prezzo (15:59:50): sotto 20 $ 5,0 (3.771 celle), 20-100 $ 1,6, sopra 100 $ 2,35; all'apertura 5,3 / 3,9 / 8,2.

Costo di dimensione (punti base per lato, media di acquisto e vendita; quota non coperta × scarto intero), 15:59:50 | 10:00:

| fascia | 1.000 $ | 10.000 $ | 100.000 $ |
|---|---|---|---|
| 1-25 | 0,00 \| 0,00 | 0,00 \| 0,03 | 0,18 \| 2,10 |
| 26-100 | 0,00 \| 0,00 | 0,01 \| 0,06 | 0,32 \| 4,15 |
| 101-250 | 0,00 \| 0,00 | 0,01 \| 0,23 | 0,58 \| 6,95 |
| 251-500 | 0,00 \| 0,01 | 0,07 \| 0,77 | 1,03 \| 9,67 |

Rapporto vero / stima (`confronto_con_stima.csv`; solo mezzo scarto, con dimensione a 10.000 $ in parentesi):

| gruppo (stima) | 10:00 | 12:00 | 15:30 | 15:55 | 15:59:50 |
|---|---|---|---|---|---|
| 1-100 (0,02%) | 1,85 (1,88) | 1,15 (1,16) | 0,89 (0,90) | 0,84 (0,84) | 0,85 (0,85) |
| 101-500 (0,05%) | 1,29 (1,40) | 0,72 (0,77) | 0,52 (0,54) | 0,47 (0,49) | 0,46 (0,47) |

La tassa SEC (0,00206% sulle vendite, come le prove 18-29) sta in una colonna a parte; la commissione del broker è zero e non misurata.
Il costo per lato in `costi_per_fascia.csv` = mezzo scarto + costo di dimensione a 10.000 $ (scelta mia, VERIFICA punto 13).

Differenza con l'asta di chiusura (chiusura giornaliera non aggiustata / mezzo prezzo dell'ultima quotazione prima delle 16:00 − 1), in punti base:
media con segno +0,0 / +0,2 / +0,3 (da 101-250, 26-100, 1-25), valore assoluto medio 2,6 - 2,9 (mediana 1,5 - 1,7, 90° percentile 4,4 - 6,3):
chi entra all'asta paga in media questa differenza (in valore assoluto, non in segno) più il mezzo scarto. La differenza all'apertura non si
misura (limite dichiarato). Il file è `asta.csv`.

Celle e scarti (2016-2024, tutte le fasce): 282.500 celle, 276.594 valide, 0 troncate; senza quotazioni valide 5.906 (2,1%), con meno di 5
quotazioni valide 14.625. Quotazioni scartate: circa 40,5 milioni viste; lettera sotto denaro 23.356 (0,06%); denaro o lettera a zero 0;
condizioni non regolari 0 (le finestre non toccano apertura e chiusura); scarto oltre il 5%: 11.

Conferma 2025-2026 (letta una volta, nessuna scelta): mezzo scarto alla chiusura 1,38 / 1,89 / 2,27 / 2,72 (prima 1,53 / 1,75 / 2,08 / 2,43),
quindi simile o appena più largo; 10:00: 3,5 / 5,8 / 7,8 / 10,1 (più largo del 2016-2024, +28-46%); 15:55: 2,1 / 3,0 / 3,5 / 4,1 (più largo
del 2016-2024, forse per la regola sui lotti e le quotazioni vicino alla chiusura). Asta: valore assoluto medio 3,1 - 3,4 punti base. Dettagli in
`tabella_fascia_finestra_anno_chiuso.csv`, `asta_chiuso.csv`. Celle: 60.000, valide 58.261.

Prova 18, conto di controllo (non una nuova selezione): `prova18_cambi_di_segno.csv` ricalcola con una regola lineare (netto nuovo ≈ lordo −
costo_bp_giorno × rapporto, lordo = annuo composto + costo stimato) quali delle 111 varianti cambiano segno. Positive con la stima: 9. Con rapporto
0,47 / 0,51 / 0,85 / 1,00: cambiano segno 20 / 19 / 4 / 0, tutte da negativo a positivo. È solo un controllo approssimato (la parte SEC è
scalata insieme agli altri costi e il giro d'affari è quello medio): non sostituisce il ricalcolo; la sessione decide se rifare le bocciate.

## Variante migliore e sensibilità
Non applicabile (una sola misura). Sensibilità descrittiva: le celle con meno di 5 quotazioni valide sono il 5,3%, quasi tutte nelle fasce meno
scambiate e nelle finestre 10:00 e 12:00; lasciarle fuori non è stato provato.

## Anomalie e possibili errori
* Sotto i 20 $ lo scarto è molto più largo (5 punti base alla chiusura) del resto: la fascia per prezzo mescola prezzo e liquidità.
* Dal 2020 nei dati SIP di Alpaca le condizioni sono `R`; prima sono tutte `?`: il filtro non può distinguere. Zero quotazioni scartate per condizioni.
* Il piano rifiuta le richieste con fine negli ultimi 15 minuti («subscription does not permit querying recent SIP data»): non è un rifiuto di SIP
  sul passato; nessun ripiego su IEX. Ho tolto l'ultimo mese parziale dall'universo 2025-2026 (fine 30 novembre 2026).
* Le prime esecuzioni di `scarica.py` si sono fermate due volte per errori miei (codice, non dati); i file di giorni già finiti non sono stati toccati.
* Dimensioni delle quotazioni: tenute in lotti da 100 come dice la regola; dal novembre 2025 il lotto vero può essere diverso per le azioni care
  (regola SEC): il costo di dimensione 2025-2026 può essere sovrastimato. Non cambia il costo di dimensione 2016-2024.
* Alcune finestre senza quotazioni (mezze sedute, titoli poco scambiati) sono vuote e contate, come da regola.
* `git log` su questa cartella è bloccato dal controllo dell'area, quindi il commit 3e71c65 è preso da `stock/REGISTRO.md`.

## Varianti non previste che proporrei (non eseguite)
* Misurare anche l'apertura vera (asta di apertura) invece della finestra 10:00:00, se le prove future entrano all'apertura.
* Misurare 30 secondi dopo la chiusura per i costi di uscita a mercato dopo l'asta.
* Ripetere con giorni diversi (un giorno ogni 20 con partenza diversa) per vedere la variabilità del 2016-2024.

## Domande aperte
1. `VAULT.md` dice che il 2025+ si apre una sola volta e per una prova che ha passato esame e revisione; la regola di questa prova (committata)
   dice di scaricare e leggere il 2025-2026 una volta come conferma. Ho seguito la regola della prova e non ho scritto in `aperture.json`.
   Va bene, o la sessione principale vuole segnarla come apertura?
2. Il costo per lato nel file usa la dimensione a 10.000 $; se le prove future usano altri importi, va scelto con quale colonna.
3. Le prove già chiuse come «negative con i costi» (prova 18, ma anche 19-29 se hanno usato 0,02%/0,05%) vanno ricalcolate? La regola dice che
   decide la sessione. L'entrata alla chiusura si è dimostrata più economica della stima; l'entrata all'apertura più cara.
4. Le giornate: nel 2020-2021 lo scarto è circa il doppio di quello del 2017-2018; le prove future usano la media per anno (colonne per anno
   in `costi_per_fascia.csv`) o la media di tutti i 9 anni?
