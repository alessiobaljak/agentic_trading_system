# Prova 78: le uscite dagli indici S&P MidCap 400 e SmallCap 600 (e dall'S&P 500) vendute allo scoperto fino al giorno prima dell'entrata in vigore (seguito della 67; regole scritte prima del calcolo, 16 dicembre 2026)

## Perché
La 67 ha trovato che le entrate nell'S&P 500 non rendono più (effetto sparito, in linea con Greenwood e Sammon, *Journal of Finance* 80(2) 2025) mentre le uscite vendute allo scoperto rendono +0,086% a evento: una traccia, non un vantaggio. Chi perde: chi tiene un titolo che i fondi indicizzati devono vendere alla chiusura del giorno prima dell'entrata in vigore. Negli indici piccoli la quota del titolo posseduta dai fondi indicizzati è più alta e il titolo è meno liquido, quindi la pressione dovrebbe pesare di più (Petajisto 2011, «The index premium and its hidden cost for index funds», *Journal of Empirical Finance* 18; Chen, Noronha e Singal 2004, *Journal of Finance* 59: le uscite hanno un effetto più transitorio e più grande delle entrate; estremi da ricontrollare). **Cercato nel registro** (67, 9, MidCap, SmallCap, Petajisto, Chen, uscite): solo la 67 (S&P 500) e la 9 (senza dato). **Famiglia: cambi di indice, contata con la 67.**
Stima nostra: 1-3 punti l'anno se regge (circa 70-100 uscite l'anno dai due indici piccoli, quota 5% per gamba, guadagno 1% netto per uscita pura), probabilità 0,10; guadagno atteso circa 0,2.

## Dato (verificato il 16 dicembre 2026, UNA richiesta per pagina, nessun rendimento)
* `https://en.wikipedia.org/w/index.php?title=List_of_S%26P_400_companies&action=raw`: risposta **200**, 334 KB; `id="changes"` con data di entrata in vigore, titolo aggiunto, titolo tolto, motivo e riferimento; 2016-2024: 37, 23, 29, 25, 34, 52, 45, 60, 41 righe.
* `https://en.wikipedia.org/w/index.php?title=List_of_S%26P_600_companies&action=raw`: risposta **200**, 298 KB; **la tabella parte a dicembre 2019** (2019: 4 righe; 2020-2024: 51, 58, 45, 94, 77). Per il 600 la prova copre quindi 2020-2024 (dichiarato).
* **Date d'annuncio** `A`: nelle righe 2017-2024 (400) e 2020-2024 (600) una quota (conteggio con espressione regolare, da rifare nello scarico) ha `date=` nel riferimento o la data di 8 cifre nell'indirizzo `…/announcements/AAAAMMGG-…`; altre righe riusano un riferimento con nome (`<ref name=…/>`) definito in un'altra riga: si risolve. Il 2016 del 400 non ha riferimenti con data letti dalla regola: se la quota di righe con `A` è sotto il 50% in un anno, **l'anno è escluso** e detto. Elenco S&P 500: già salvato dalla 67 (`prova_067/risultati/eventi.csv`, stessa regola).
* Prezzi: Alpaca `dati/` (titoli usciti presenti; i mancanti con `barre_alpaca`); ETF dei tre indici in `dati/`: IJH e MDY (400), IJR (600), SPY; contanti `DTB3`, prestito `DFF`.
* **Limite scritto**: la disponibilità a vendere allo scoperto nel passato non è nota (l'elenco `titoli_alpaca.csv` ha solo la situazione di oggi); il prestito è un costo ipotizzato.

## Eventi e classi (regola meccanica, scritta ora)
Riga con entrata in vigore `E` fra il 4/1/2016 e il 31/12/2024 e `A` presa dal riferimento; `E − A` fra 1 e 15 giorni di borsa, altrimenti **esclusa e contata**. Il motivo della riga decide la classe (mai il fatto che il titolo continui a negoziare):
* **Esclusa** se il motivo contiene `acquir`, `merg`, `spin`, `bankrupt`, `delist`, `reorgan`, `privat` (fusioni e simili: il titolo sparisce da solo).
* **Migrazione verso l'alto**: il titolo tolto compare come aggiunto in una riga del 500 (o del 400) con `E` uguale ±1 giorno: non si vende allo scoperto (sale per compratori nuovi).
* **Migrazione verso il basso**: il titolo tolto da 500 o 400 compare come aggiunto nel 400 o nel 600 con `E` uguale ±1 giorno.
* **Uscita pura**: tolto da 400 o 600 e non aggiunto altrove, motivo con `no longer representative`, `Market capitalization` o `moved`.
Un titolo vale se il simbolo ha prezzo continuo (nessun vuoto oltre 10 giorni di borsa) nei 120 giorni prima di `A` e il nome Alpaca contiene la prima parola del nome della riga (regola della 67 contro i simboli riusati: `KNOWN_PITFALLS.md` 17-22); chiusura ≥ 5 $ non aggiustata e volume medio a 20 giorni ≥ 100.000 azioni prima di `A`. Gli scartati sono elencati con il motivo.
Tempi come la 67: l'annuncio è dopo la chiusura di `A`; ordine all'apertura del primo giorno di borsa dopo `A`; riacquisto del corto (e vendita del lungo) alla chiusura del giorno di borsa prima di `E`; variante 2: all'apertura del quinto giorno di borsa dopo `E`.

## Posizioni, costi, copertura
5% del capitale per gamba, al massimo 20 gambe insieme (oltre, si saltano gli eventi più recenti); il resto in contanti a `DTB3`. Corto coperto con l'ETF **dell'indice da cui il titolo esce** (IJR per il 600, IJH per il 400, SPY per il 500) lungo per beta a 252 giorni **fino a `A`**, tagliata fra 0,3 e 2,0. Costi: 0,05% per lato; scarto 0,02% (0,01% sugli ETF); tassa SEC sulle vendite. **Prestito del corto: 3% l'anno (500 e 400) e 5% (600)**; accanto, senza giudicare, 1% e 10%; accanto anche scarto 0,10% sui titoli.

## Varianti (6, tutte e sole queste)
1. **Uscite pure** da 400 e 600, corto coperto con l'ETF dell'indice, riacquisto alla chiusura di `E − 1`.
2. Come la 1 con riacquisto all'apertura del quinto giorno di borsa dopo `E` (se la pressione continua o inverte).
3. **Migrazioni verso il basso** (500→400, 400→600), corto coperto con l'ETF dell'indice di arrivo, riacquisto alla chiusura di `E − 1`.
4. **Tutte** le classi vendibili (1 + 3 + le uscite del 500 della 67), corto coperto con SPY per beta, riacquisto alla chiusura di `E − 1`.
5. Come la 1 con ordine un giorno più tardi (apertura del secondo giorno dopo `A`): misura la fretta.
6. **Controllo senza informazione**: come la 1 con le stesse società ma ordine e riacquisto spostati **60 giorni di borsa prima** (stessi giorni di tenuta, nessun annuncio): se anche questo guadagna, il risultato è deriva dei titoli piccoli, non l'indice.
Perché 6: base (1), inversione (2), migrazioni (3), tutte (4), fretta (5), controllo (6). Nessuna finestra decisa dopo il calcolo.

## L'esame (2016-2024; il 600 dal 2020)
`stock/ricerca/prova_001/esame.py` **con `contanti=contanti_giornalieri(indice)`**: Sharpe oltre i contanti, t robusto da 3, probabilità almeno 0,80 con sconto **N = 15** (6 varianti + le 6 della 67, stessa famiglia + le famiglie vicine 9, 20 e 32, una ciascuna); accanto, senza giudicare, N = 6 e N = tutte le varianti registrate fino alla 76. Ogni anno solare positivo (conto oltre i contanti; gli anni senza eventi validi si dicono, non contano come positivi). **Due confronti, tutti e due con probabilità almeno 0,80** (lezione 19 di `KNOWN_PITFALLS.md`): la variante 6 (controllo senza informazione) e **la sola copertura tenuta lunga sugli stessi giorni** (corto coperto: battere il titolo da solo è quasi automatico). Accanto, senza giudicare: 2018, 2020, 2021 (rialzo di titoli piccoli), 2022; eventi per anno e per indice; esclusi per motivo; rendimento lordo medio per evento diviso per costo medio; rendimento per classe (pura, migrazione); con prestito 1% e 10%; giorni da `A` a `E`.
Il periodo chiuso (dal 1/1/2025) non si legge (`VAULT.md`).

## Cosa si consegna
`scarica.py` (le due pagine salvate in `dati/` con l'ora; prezzi mancanti), `eventi.py` (lettura delle tabelle e classi, con test sui casi noti), `prova.py`, `RISULTATI.md` (max 25 righe, «cosa può sbagliare» in cima), `varianti.csv` (6 righe), `risultati/controllo_dati.md`, test (ordine all'apertura dopo `A`; riacquisto alla chiusura prima di `E`; beta senza giorni dopo `A`; eventi senza data esclusi; classi per motivo e per migrazione; prestito; massimo 20 gambe; simboli riusati; controllo spostato di 60 giorni senza dati dopo `A`).
