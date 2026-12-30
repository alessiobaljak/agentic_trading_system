# Prova 323 (PB): le strategie del paper tutte in un conto solo

Regole scritte il 30 dicembre 2026 da strategy-combiner, **prima di calcolare qualunque conto insieme**. Richiesta del proprietario: usare tutte insieme le strategie del paper per massimizzare i risultati. Da salvare e mettere nel registro prima del calcolo.

## Cosa si sapeva quando sono state scritte
* Le misure di ogni strategia **da sola** (`misure_323.py`, `misure_323.json`): dal 4 gennaio 2021 al 29 dicembre 2024, 208 settimane, al 300% con stop. Nessun conto insieme calcolato; nessun dato o risultato dal 2025 aperto.
* Le prove già fatte su strategie insieme negli stessi anni: 168 (2 versioni), 228 (3), 239 (1), 256 (2), 284 (4) = **12 versioni**; con queste tre sono **15**. Più versioni si provano, più la migliore può essere fortuna.
* La prova più vicina è la 168 B (posizioni unite di 4 strategie: quasi come G1 da sola). Qui cambia: ci sono le 5 strategie della famiglia F5 con la tendenza, e gli eventi.

## Le strategie e le serie
| Nome | File (`research/programma7/risultati_*`) |
|---|---|
| F5 | `duecentottantaduesima/giorni_F5_R_minuto` |
| F5 con la tendenza (F5T), tetto 30% (F5TC), tetto 50% (F5TB) | `duecentottantaduesima/giorni_F5T_A`, `_C`, `_B` |
| F5 tendenza solo sulle comprate (F5TL) | `trecentoduesima/giorni_SQ-C` (stop orario) |
| G1 | `duecentosettantacinquesima/base_G1_275` |
| G1 con la tendenza (G1T), a metà (G1TM) | `duecentosettantacinquesima/giorni_T1_s`, `_m` |
| G11 | `duecentosettantottesima/base_G11_278` |
| G1 neutra (G1N) | `duecentoventinovesima/giorni_strategie` per 1,5 con stop a fine giornata: **è una stima** |
| eventi | `programma6/risultati_trentaduesima/eventi_N3B.csv`, `ventiseiesima/eventi_E4.csv`, spalmati sui loro giorni: **è una stima, il rischio risulta più piccolo del vero** |

## I confronti (stessi giorni, stesse spese e funding)
1. **La migliore da sola**: F5TL (la più alta per guadagno annuo fra le undici sul 2021-2024). È un'asticella alta, scelta guardando i numeri: si dichiara.
2. **Tutte a parti uguali**: le undici serie a un undicesimo ciascuna, conti separati, ribilanciate ogni lunedì, ognuna con il suo stop. È un metro: con 1.000 USDT (91 a conto) non si potrebbe comprare tutta.
3. **La migliore da sola alla stessa discesa**: F5TL con la leva ridotta (mai oltre il 300%) finché la sua discesa è uguale a quella della versione. Se la versione scende più di F5TL, la leva non si può alzare: si scrive.

## Il conto insieme: cose comuni alle tre versioni
* **Un conto solo** da 1.000 USDT. Le posizioni si sommano moneta per moneta. Decisione ogni giorno alle 00:00: le strategie del lunedì tengono i pesi del lunedì per tutta la settimana (come `bot/portafoglio/miscela.py`), quelle di ogni giorno usano i pesi del giorno.
* **Due famiglie**: la media dei pesi delle 5 strategie F5 e la media delle 5 strategie G1 (G1, G1T, G1TM, G11, G1N), metà e metà.
* **Eventi** interi, come nel loro paper (5% del conto a operazione, al massimo 20 insieme, moneta venduta e Bitcoin comprato). Se occupano una quota L del conto (somma delle due gambe, al massimo 200%), le due famiglie si riducono a (300% − L) / 300%: **il totale non supera mai il 300%**, il limite del conto vero.
* **Uno stop solo** sul conto a −35% dal massimo, motore orario e ripartenza come nella prova 275. Gli stop delle singole strategie qui non esistono.
* **Tetto**: nessuna moneta sopra il 50% del conto (Bitcoin compreso); l'eccesso si ridistribuisce sullo stesso lato o resta in contanti (`f5.tetto_per_moneta`).
* **Ordini sotto il minimo** di Binance (`filtri_conto_vero.json`, campo `valore_minimo`) non si aprono. Passi di quantità non simulati: si scrive.
* Spese: ordini limite con le regole del motore (`spese_a_limite`), funding vero.

## Le tre versioni (e nessun'altra)
| Versione | Regola | Perché |
|---|---|---|
| **A, un conto solo** | le due famiglie metà e metà più gli eventi, come sopra | gli eventi sono l'unica cosa diversa (somiglianza con tutte le altre fra −0,05 e 0,02); le altre dieci si somigliano da 0,49 in su, e unendole si risparmiano spese |
| **B, solo dove sono d'accordo** | come A, ma nelle due famiglie resta una moneta solo se **tutte e due** la vogliono dalla stessa parte; poi ogni lato torna a 150%. Se un lato ha meno di 5 monete, resta come in A | due modi di decidere (ogni settimana e ogni giorno) che indicano la stessa moneta sono un segnale più forte; meno monete piccole, meno spese |
| **C, leva secondo l'agitazione** | come A, con le due famiglie moltiplicate per min(1, v\* / v30): v30 = oscillazione giornaliera di A negli ultimi 30 giorni, v\* = mediana di tutte le v30 dei giorni prima. Primi 90 giorni: fattore 1 | studio sulla leva ridotta quando il mercato è agitato (Moreira e Muir, 2017); le discese delle famiglie sono insieme, quindi si riducono solo tenendo meno |

Niente scelta della strategia in base al rendimento recente (prova 228: no) e niente quote secondo il rischio (prova 256: no, vengono quasi uguali).

## Controlli, prima dei rendimenti
1. **Parità**: ogni strategia rifatta da sola con le posizioni e il motore deve ridare la sua serie salvata: rendimento composto entro l'1% (per G1N e eventi, stime, si riporta lo scarto). Se una vera non torna, ci si ferma.
2. Gli eventi vanno rifatti **giorno per giorno sui prezzi** (codice delle prove 32 e 26, con l'uscita al 30%). Se non tornano con i loro file, escono da tutte le versioni e si dice. Le versioni si riportano anche senza eventi (tabella di servizio, non una versione).
3. Nessuna serie oltre il 29 dicembre 2024 (`vault.controlla_serie`). Funzioni di `research/src/vault.py` per i prezzi.

## Criteri (tutti, sul 2021-2024)
1. Guadagno annuo **più alto** di F5TL con discesa non peggiore, **oppure** almeno uguale con discesa più piccola di almeno 5 punti.
2. Batte le parti uguali: Sharpe più alto e guadagno annuo non più basso. Se no, si propone la cosa semplice.
3. Ogni anno positivo. Il vantaggio su F5TL resta anche togliendo le 4 settimane consecutive in cui è più grande.
4. Regge con **un'ora di ritardo** e con **spese doppie** (spese doppie anche ai confronti). Il ritardo di un giorno si riporta soltanto.
5. Batte il caso, 200 ripetizioni, seme 0, sullo Sharpe almeno al 95° percentile: **A** eventi con le date rimescolate; **B** stesso numero di monete per lato scelte a caso fra quelle di A; **C** la serie del fattore rimescolata a blocchi di 4 settimane.
6. L'esame in vigore (`asticella.esame`: ogni anno positivo, t robusto da 3, probabilità da 0,80).

Passa chi ha tutti i sì; se più d'una, l'ordine è A, C, B. Se nessuna passa lo si scrive e si propone la cosa più semplice fra quelle viste, senza ritocchi. Se passa: backtest-auditor, poi l'apertura.

## Criterio per il 2025-2026 (scritto ora; una versione sola, una volta sola)
Stesso codice, dal 30 dicembre 2024 al 27 dicembre 2026. Passa se: guadagno netto positivo; Sharpe almeno la metà di quello 2021-2024; discesa non oltre 1,5 volte; Sharpe non più basso di quello delle parti uguali **e** di quello di F5TL negli stessi giorni.
Le singole strategie quel periodo l'hanno già visto: questa apertura conferma meno di quella di una strategia nuova. La conferma vera è il conto «insieme» nel paper, accanto alle altre.

## Con 1.000 USDT
Misurato sul 2021-2024, unione delle dieci a parti uguali senza tetto: in media **65 monete**, il 5,7% delle posizioni sotto il minimo (0,8% del valore). Moneta più grande 60% del conto (qui il tetto è 50%). La prova riporta per ogni versione: monete al giorno, ordini sotto il minimo, valore non comprato, ordini al giorno.

## Il giorno in cui crolla tutto
* Ogni versione ha comprate e vendute per 150% ciascuna: se scendono tutte uguale, l'effetto si annulla quasi. Il rischio è la **differenza**: ogni 10 punti di differenza contro di noi valgono circa il 15% del conto; lo stop a −35% arriva a circa 23 punti. Un salto di prezzo può passare oltre lo stop.
* Le dieci strategie stanno quasi sempre dalla stessa parte: unirle non protegge (si annulla solo l'1,2% delle posizioni).
* Già visto: il 30 gennaio 2021 tutte le dieci fra −7% e −13% lo stesso giorno; il 13 febbraio 2021 la famiglia F5 −16% e la famiglia G1 fra −1% e +1%.
* La prova riporta: i 10 giorni peggiori di ogni versione, il netto massimo, il valore totale massimo dopo la deriva dentro la giornata, e l'effetto di un colpo istantaneo (comprate −30%, vendute −10% e al contrario) sul giorno peggiore come esposizione.

## Cosa mi aspetto, detto prima
Difficile che qualcuna batta F5TL da sola sul guadagno: F5TL è la più alta e le altre si somigliano. Più possibile una discesa più piccola; non so se di 5 punti. «Nessuna batte le parti uguali» è un esito utile.

## Consegna del calcolo
`research/insieme/prova_323.py`, `RISULTATI_323.md`, serie giornaliere in `research/insieme/risultati_323/`, `research/trials/trecentoventitreesima.csv`.

## Chiuso prima del calcolo (30 dicembre 2026, prima di vedere qualunque rendimento insieme)
* **Parità**: ogni strategia si rifà con il motore con cui è nata (F5 e varianti settimanali con il suo motore settimanale). Il metro dell'1% vale sul capitale finale. Se con lo stop orario non torna, si usa lo stop al minuto della prova 282 con i minuti già in memoria.
* **Eventi**: «tornano» se almeno il 99% degli eventi finiti entro il 29 dicembre 2024 ha il rendimento rifatto entro 0,1 punti da quello del file e la somma torna entro l'1%. Stesso elenco di eventi (moneta e giorno) dei file, al massimo 20 insieme in ordine di entrata; quelli aperti a fine periodo si chiudono il 29 dicembre.
* **Nelle parti uguali e nel controllo del caso** G1 neutra ed eventi sono le serie rifatte sui prezzi, non le stime.
* **Eventi nel conto**: ogni operazione pesa −5% sulla moneta e +5% sul Bitcoin, sommati alle posizioni delle famiglie (spese e funding del motore); L = 10% per operazione aperta. L'uscita al +30% dentro la giornata è una correzione oraria. Il tetto del 50% si applica alla somma.
* **Ordini sotto il minimo**: la posizione il cui valore (peso × 1.000 USDT) è sotto `valore_minimo` è zero.
* **Discesa** dei criteri: a fine giornata (le parti uguali hanno solo quella); quella oraria si riporta.
* **«Regge»** (criterio 4): con un'ora di ritardo (posizioni dall'01:00 alle 01:00) e, separatamente, con spese doppie, restano veri i criteri 1 e 2 e gli anni positivi.
* **Criterio 3**: si tolgono da tutte e due le serie le 4 settimane di fila con la somma più grande di (logaritmo versione − logaritmo F5TL); il criterio 1 deve restare vero.
* **Caso**: A, ogni evento tiene moneta e durata ma prende un giorno di entrata a caso fra quelli in cui la moneta ha prezzi per tutta la durata. B, ogni giorno e per lato si scelgono a caso tante monete quante ne tiene B fra quelle di A, e **si fanno pagare le stesse spese di B giorno per giorno** (così il caso non perde solo perché cambia di più). C, blocchi di 28 giorni del fattore rimescolati. Percentile = quota delle 200 con Sharpe più basso.
* **C**: v30 = scarto tipo dei 30 rendimenti di A prima del giorno; v* = mediana delle v30 dei giorni prima (giorni fermi compresi).
* **Colpo istantaneo**: comprate −30% e vendute −10%, poi comprate −10% e vendute −30%.
* **Aggiunto dopo la parità, ancora prima di ogni rendimento insieme** (30 dicembre 2026):
  * F5 con il tetto al 30% con le candele orarie di oggi finisce il 7,9% sotto la sua serie salvata; **senza i file orari arrivati dopo il 24 dicembre è identica** (scarto 0,000000001%). La differenza è nei dati (candele completate, backlog P60, come nella prova 302), non nelle posizioni: la parità si considera passata e il conto si calcola con le candele di oggi, le più complete. Le serie dei confronti restano quelle salvate.
  * In questa macchina mancavano le candele orarie di 59 eventi su monete nuove: si sono rimesse con il caricatore della prova 32 (110 file mensili di Binance, fino a dicembre 2024), gli stessi dati di allora. Un evento che non si rifà conta come «non tornato».
  * Quattro eventi non tornavano (LIT, CVX, SLP, MAVIA) perché il pannello giornaliero di questa macchina non ha quei giorni (né prezzi né funding): per le monete degli eventi, e solo per i giorni che mancano, prezzi dalle candele a 1 ora e funding dai file. La soglia del 99% non cambia.
