# Prova 260 (FB): la folla dei conti di Binance fra le monete, a settimana come F5

Regole di strategy-scout, 18 dicembre 2026 (giro delle 20:17), **scritte prima di ogni calcolo**. La sessione principale numera, committa e aggiorna il registro.
La esegue strategy-researcher (prima in modalità verifica); giudizio di backtest-auditor.

## Il perché
* **Fonte**: Schmeling, Schrimpf e Todorov, «Crypto carry», BIS Working Paper 1087 (2023, rivisto 2025): il carry è grande perché i piccoli investitori che inseguono il rialzo
  chiedono leva e il capitale degli arbitraggisti è scarso. Koijen, Moskowitz, Pedersen e Vrugt, «Carry», JFE 2018. Il funding dice **quanto** paga la folla; il conto dei
  conti long contro short dice **quanti sono** (anche i piccoli): è lo stesso dato che le idee BF/BY del mattino volevano da Bybit (dati non arrivati), qui già gratuito su Binance.
* **Chi perde dall'altra parte**: i conti piccoli che comprano tutti insieme una moneta (rapporto conti long/short alto) sono la folla che F5 vende; se sono così tanti, la
  chiusura forzata e il funding che pagano vanno nel verso di F5. Ipotesi, si misura.
* **Non è già provata**: `--cerca "metrics"`, `toptrader`, `conti long`, `rapporto dei conti`: l'archivio `metrics` è stato usato solo per l'interesse aperto (prove 185, 218) e come
  bandiera dentro la 134. Mai il **rapporto dei conti** (colonna `count_long_short_ratio`) come segnale fra monete. Le prove 9 (acquisti aggressivi) e 242 (anticipare le mosse) sono altro.
* **Dubbio dichiarato**: nel file le colonne dei rapporti sono **vuote per lunghi periodi** (visto il 18 dicembre: BTC e DOGE a gennaio 2022 tutte vuote; DOGE a giugno 2022 piene,
  a dicembre 2022 solo `count_long_short_ratio`). La prova può fermarsi al cancello 0.
* **Stima onesta (1.000 USDT l'anno, 300%)**: se riesce, +8-12 punti l'anno; probabilità 0,08 (F5 e il suo funding già prendono la parte principale della folla). Atteso circa 8 USDT.

## Periodo
Sviluppo: dal primo lunedì con i dati (cancello 0) al 31 dicembre 2024. Dal 1° gennaio 2025 periodo chiuso (`research/VAULT.md`, `research/src/vault.py`), nemmeno guardarlo; lo apre
una sola volta la sessione principale se la prova passa esame e revisione.

## Dati
`https://data.binance.vision/data/futures/um/daily/metrics/<SIMBOLO>/<SIMBOLO>-metrics-AAAA-MM-GG.zip` (gratuiti, senza chiave, CHECKSUM controllato). Per ogni lunedì e per ogni
moneta dell'universo di F5 (`ps["U"]`, 100 monete) si scaricano **solo i 3 file di venerdì, sabato e domenica prima** (circa 48.000 file, 700 MB). Colonna `count_long_short_ratio`
(tutti i conti): c = media dei valori non vuoti dei 3 giorni, poi log(c). Servono almeno 100 valori su 864 di quei 3 giorni, altrimenti la moneta non ha il segnale quel lunedì.

## Cancello 0 (prima di ogni rendimento)
1. Per ogni lunedì: quante monete su 100 hanno il segnale. Il periodo parte dal primo lunedì con almeno 70 monete e non scende sotto 60 per più di 8 lunedì di fila.
   **Se il periodo vale meno di 2,5 anni** → si ferma al conteggio («pochi dati»), la prova conta come famiglia nuova, l'idea resta in avanti (il file si riempie ogni giorno).
2. **Quota di monete sullo stesso lato** (long di FB contro long di F5 e di G1; short contro short): a caso circa 25%; **se sopra 45% o se la correlazione per rango di c con il
   segnale di F5 (−funding a 7 giorni) è sopra 0,6 in valore assoluto, la variante A è F5 con un altro nome: si ferma e si scrive**. Rango molto negativo = contrario di F5: si dice.
Tutti i numeri del cancello sono descrittivi, nessun rendimento.

## Base e costruzione
Come F5 (motore della prova 174, `CENTOSETTANTAQUATTRESIMA.md`): 100 monete, entrata nel 20%, uscita sotto il 40%, inverso della volatilità a 30 giorni, quantità ferme dal lunedì al
lunedì, ordini limite come la 56, funding vero, costi 0,05% mercato / 0,02% limite, scarto 0,01% su BTC, ETH e SOL e 0,02% sulle altre. L'esame è a 200% (m = 1); si riporta anche il 300%.

## Le 2 varianti (fisse, nessuna ricerca)
* **A**: long il 20% con **c più basso** (folla in vendita), short il 20% con c più alto (folla in acquisto).
* **B**: stessa cosa sul **residuo** di rango di c dopo aver tolto il rango del funding a 7 giorni (regressione per rango fra le monete di quel lunedì): la parte della folla che il funding
  non spiega.
Il segno è fissato (contrario alla folla); il segno opposto non si prova e non si ribalta se esce negativo.

## Esame
`asticella.esame(nuove, candidate)["candidate"][nome]["in_vigore"]` sulle serie nette settimanali di A e B (Sharpe corretto da 0,80, ogni anno positivo, t da 3, t robusto, settimane
efficaci, V simmetrica). Più: correlazione con F5 e G1 sugli stessi lunedì; Sharpe dopo F5; il conto senza la settimana migliore; spese e funding l'anno. **Promettente solo se** passa
l'esame, la correlazione con F5 è sotto 0,5 e regge senza la settimana migliore. Gli anni senza dati (cancello 0) si dicono e non si riempiono.

## Conto delle prove
Famiglia nuova («conti long e short della folla»), 2 varianti.

## Consegna
`research/programma7/<nome>.py`, `RISULTATI_<nome>.md`, `research/trials/<nome>.csv`, a schermo al massimo 20 righe; nessun dato dopo il 31 dicembre 2024 letto né stampato.

## Nota della sessione principale (18 dicembre 2026)
Regole di strategy-scout (giro delle 20:17), committate dalla sessione principale prima di ogni calcolo (bozza: `bozze/regole_folla_dei_conti_binance_2026-12-18.md`). Solo il periodo di sviluppo (`research/VAULT.md`). F5 di confronto: dal suo motore sugli stessi giorni, o `programma6/risultati_controllo_parita/settimane_F5.csv.gz`; mai `programma6/risultati_ventiquattresima/settimane_F5.csv.gz` (voce P44). I file dei rapporti di metrics già scaricati per la prova 185 (`research/data/p7oi/`) si riusano se servono, senza leggere la cartella del periodo chiuso.
