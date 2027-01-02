# Prova 372: ricerca nei dati, dai minuti ai giorni
Terreno scritto dalla sessione principale il 2 gennaio 2027, prima di ogni calcolo. Non c'è un'idea da verificare: la regola la trova chi cerca, guardando i dati. Parole del proprietario, 2 gennaio 2027: «l'obiettivo è trovare, non andare a indovinare ma a trovare»; «perché ti limiti, non ragionare come un umano ragiona come un'intelligenza che è in grado di fare calcoli e relazioni molto più complesse» (refusi corretti). Nessun risultato di altre prove in questo file.

## Dove si cerca
Dove si muovono i soldi dentro la seduta, nelle due aste, di notte e nei giorni subito dopo. Tenute da un minuto a dieci sedute. Azioni, SPY, QQQ, IWM.
Dati, tutti in casa e tutti letti con `stock/ricerca/anni_di_ricerca.py`:
* `minuti(giorno)`: barre da 1 minuto delle circa 100 azioni più scambiate del mese prima, più SPY, QQQ e IWM; `giorni_con_minuti()` dà i giorni;
* `aste()`: prezzi e quantità delle aste d'apertura e di chiusura delle 1.500 azioni più scambiate e dello SPY;
* `fine_seduta(giorno)`: i minuti fra le 15:13 e le 15:29 e fra le 15:40 e le 15:44 delle stesse 1.500;
* `barre()`, `alti_bassi()`, `numero_scambi()`: tutto il resto del giorno, per tutte le azioni, comprese quelle uscite dalla borsa;
* se servono: `annunci()` e `depositi()` con l'ora, `legame()`, `dirigenti()`, `fondo("VIX")` e gli altri fondi, `serie(...)`.

## Gli anni
* **Ricerca**: dal 2016 al 2020. I fondi e gli indici che hanno una storia più lunga si possono guardare dal loro inizio.
* **Giudizio**: 2021-2024. Chi cerca non lo legge mai, nemmeno per contare. Lo calcola un altro ricercatore, una volta sola, con `stock/ricerca/dati_di_giudizio.py` e le ricette già salvate.
* Il 2025-2026 è chiuso come sempre.

## Che cosa può variare
Tutto: quali azioni e quante, l'ora, il fatto che fa partire l'operazione, i segnali e quanti insieme, regole scritte a mano o modelli che imparano, relazioni fra titoli, comprare o vendere allo scoperto o tutti e due, ordini d'asta, a mercato o in attesa, uscite, quote, copertura, leva, che cosa fanno i soldi fermi. Nessun tetto ai tentativi.

## Che cosa si cerca
La ricetta che fa crescere di più un conto da 10.000 $ dopo tutte le spese, con una discesa non peggiore di quella dello SPY degli stessi giorni. Deve poter chiudere **ogni anno** in guadagno, anche quelli in cui la borsa scende, e se si può ogni mese. Si punta in grande: almeno 10 punti l'anno sopra lo SPY se riesce.

## Spese, margine, minimi (sempre accesi, `stock/README.md`)
Scarto 0,02% per lato su SPY, QQQ, IWM e le 100 azioni più scambiate, 0,05% sulle altre, zero nelle aste; 0,0043 $ per azione per lato su chi usa le aste; tasse di vendita; prestito dei corti 3% l'anno; debito 6,75%; comprati più venduti al massimo il 200% del conto, anche dentro la seduta (il 400% era solo per i conti sopra i 25.000 $). Quote intere nelle aste e allo scoperto; frazioni solo per comprare con ordini validi per il giorno. Regola SEC 201 dopo un calo del 10%.
Un ordine in attesa si conta eseguito solo se il prezzo passa oltre il limite. Un segnale preso da una barra si usa dalla barra dopo. Il livello dei prezzi di `minuti()` si usa solo dentro il giorno.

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
