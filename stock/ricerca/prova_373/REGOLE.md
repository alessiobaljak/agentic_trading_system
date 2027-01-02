# Prova 373: ricerca nei dati, tutti i dati del giorno insieme
Terreno scritto dalla sessione principale il 2 gennaio 2027, prima di ogni calcolo. Non c'è un'idea da verificare: la regola la trova chi cerca, guardando i dati. Parole del proprietario, 2 gennaio 2027: «l'obiettivo è trovare, non andare a indovinare ma a trovare»; «perché ti limiti, non ragionare come un umano ragiona come un'intelligenza che è in grado di fare calcoli e relazioni molto più complesse» (refusi corretti). Nessun risultato di altre prove in questo file.

## Dove si cerca
Tutti i dati giornalieri in casa, messi insieme. Tenute da un giorno a un anno. Azioni, fondi quotati, SPY. Tutti letti con `stock/ricerca/anni_di_ricerca.py`:
* azioni: `barre()`, `alti_bassi()`, `numero_scambi()`, `aste()` (circa 8.000 serie, comprese quelle uscite dalla borsa);
* società: `legame()`, `conti()` e `trimestre()` (numeri dei bilanci), `annunci()`, `depositi()`, `dirigenti()`, `azioni_in_circolazione()`;
* fondi e indici: `elenco_fondi()` e `fondo(...)` (paesi e settori dagli anni novanta, obbligazioni, oro, materie prime, valute, fondi con la leva dentro, VIX);
* tassi, Fed, indici del Cboe, posizioni sui futures: `elenco_serie()` e `serie(...)`, usati solo dall'ora in cui il numero era pubblico.

## Gli anni
* **Ricerca**: dal 2016 al 2020. I fondi, gli indici e le serie che hanno una storia più lunga si possono guardare dal loro inizio.
* **Giudizio**: 2021-2024. Chi cerca non lo legge mai, nemmeno per contare. Lo calcola un altro ricercatore, una volta sola, con `stock/ricerca/dati_di_giudizio.py` e le ricette già salvate.
* Il 2025-2026 è chiuso come sempre.

## Che cosa può variare
Tutto: quali dati e quante misure ricavarne, segnali messi insieme a mano o da un modello che impara, legami fra società e fra mercati, il momento della borsa, comprare o vendere allo scoperto o tutti e due, quanti titoli, ogni quanto si rifà, quote, copertura, leva, che cosa fanno i soldi fermi. Nessun tetto ai tentativi.

## Che cosa si cerca
La ricetta che fa crescere di più un conto da 10.000 $ dopo tutte le spese, con una discesa non peggiore di quella dello SPY degli stessi giorni. Deve poter chiudere **ogni anno** in guadagno, anche quelli in cui la borsa scende, e se si può ogni mese. Si punta in grande: almeno 10 punti l'anno sopra lo SPY se riesce.

## Spese, margine, minimi (sempre accesi, `stock/README.md`)
Scarto 0,02% per lato su SPY, QQQ, IWM e le 100 azioni più scambiate, 0,05% sulle altre, zero nelle aste; 0,0043 $ per azione per lato su chi usa le aste; tasse di vendita; prestito dei corti 3% l'anno; debito 6,75%; comprati più venduti al massimo il 200% del conto. Quote intere nelle aste e allo scoperto; frazioni solo per comprare con ordini validi per il giorno. Regola SEC 201 dopo un calo del 10%.
Un segnale noto alla chiusura si usa dall'apertura dopo.

## Che cosa si consegna
1. Il programma della ricerca e, in `varianti.csv`, una riga per ogni famiglia di tentativi con quante versioni ha: il conto dei tentativi è obbligatorio, non un difetto.
2. **Da una a tre ricette congelate**, in ordine, in `RICETTE.md` (ogni scelta scritta; per i modelli come e quando si riallenano, sempre solo col passato) e in `ricette.py`, con una funzione `conto(dati, da, a, ricetta)` che rende la serie giornaliera netta e le operazioni, e riceve il modulo dei dati: lo stesso programma deve andare da solo sugli anni di giudizio.
3. Quanto rendono negli anni di ricerca, anno per anno, accanto allo SPY degli stessi giorni, con gli anni in perdita e i mesi in guadagno su cento; quanto rendono su pezzi diversi da quello dove sono state trovate; quanto rende una ricerca uguale su segnali mescolati.
4. Il perché che si vede nei dati: chi paga. Se non si capisce si scrive «non si capisce».
Se non c'è niente che valga la pena, lo si scrive e non si congela niente.

## Esame (`REGOLE_COMUNI.md` sezione 4, `stock/VAULT.md`), calcolato da un altro ricercatore
1. Su tutto il 2016-2024: più dello SPY degli stessi giorni con una discesa non peggiore; le due probabilità di battere lo SPY almeno 0,80 (`prova_001/esame.py`, `n_versioni` = le ricette congelate); nessun anno in perdita oltre gli interessi sui contanti, t robusto da 3, probabilità da 0,80 (`giudizio.py`).
2. Sul 2021-2024 da solo: ogni anno in guadagno e probabilità che non sia fortuna da 0,95.
Ogni ricetta fa l'esame da sola; se ne passa più d'una va avanti quella con il t più alto sul 2021-2024.

## Il periodo chiuso: che cosa deve succedere per passare
Solo dopo esame e PASS del revisore, 2025-2026 una volta sola con lo stesso programma: netto positivo, più dello SPY degli stessi giorni con una discesa non peggiore.

## Ricette congelate
Le salva la sessione principale dopo la ricerca, prima del giudizio.

## Aggiunta del 2 gennaio 2027, 16:08 UTC: la base del proprietario (prima del giudizio)
Il proprietario: «ti ho detto di non perdere negli ultimi 6 anni meglio ancora se dal 2018 , per cui se dal 2021 ad oggi zero anni in rosso [...] questa è la base di partenza». Quindi nell'esame gli anni che bocciano sono quelli **dal 2021**; un anno in perdita fra il 2016 e il 2020 si scrive accanto e non boccia (a parità di tutto il resto è meglio chi non perde dal 2018). Il resto dell'esame non cambia. Lo applica `stock/ricerca/giudizio.py`.
