# Prova 004 del forex: la differenza dei tassi fra quindici valute, con il freno sulla paura

Scritte il 1° gennaio 2027 da strategy-scout-forex, prima di ogni calcolo. Nessun rendimento guardato. Idea già in coda nell'incarico.

## Perché dovrebbe funzionare
Chi compra le valute con il tasso alto e vende quelle con il tasso basso incassa la differenza ogni notte. In cambio assicura gli altri contro i crolli: nelle ore di paura
le valute ad alto tasso cadono insieme. Chi paga: chi vuole stare al riparo (e chi si indebita nella valuta cara per necessità). Il premio è un compenso per un rischio,
e il rischio si vede nell'agitazione dei cambi: quando è alta si esce.

Fonti:
* Koijen, Moskowitz, Pedersen, Vrugt, «Carry», Journal of Financial Economics 127, 2018.
* Menkhoff, Sarno, Schmeling, Schrimpf, «Carry Trades and Global Foreign Exchange Volatility», Journal of Finance 67, 2012 (l'agitazione dei cambi spiega le perdite).

Parenti (solo il nome): azioni 81 (la stessa differenza dei tassi con fondi quotati su poche valute); crypto 53 e 186 (stesso studio su un altro mercato). Domanda diversa: coppie vere con le emergenti, interessi dell'intermediario al minuto delle 17:00, freno misurato sui cambi stessi.

## Dati (controllati il 1° gennaio 2027)
Prezzi a un minuto 2016-2024 e `ricerca/tassi.csv` (tassi ufficiali, noti il giorno prima), già presenti. Nessun dato nuovo.

## Gruppo (deciso prima): quindici valute
USD, EUR, GBP, JPY, CHF, AUD, NZD, CAD, NOK, SEK, MXN, ZAR, PLN, HUF, CZK.
Fuori: lira turca (il tasso ufficiale non è quello che si paga davvero, margine 4%); corona danese e dollaro di Hong Kong (cambio fisso); dollaro di Singapore (tasso stimato).
Ogni valuta si scambia contro il dollaro (`XXXUSD` o `USDXXX`, lato corretto); il dollaro, se scelto, è l'altra metà e non si scambia.

## Regole (versione A, FISSATA)
* **Composizione**: il primo giorno di `calendario()` di ogni mese, con il tasso noto quel giorno (`spese.tassi()`): comprate le 4 valute col tasso più alto, vendute le 4 col più basso. Parità: ordine alfabetico.
* **Quote**: ogni lato 1,5 volte il conto, diviso in parti uguali (0,375 per valuta). Somma lorda **3 volte** il conto (massimo, contando anche il caso del dollaro fra le scelte).
* **Freno**: ogni lunedì (primo giorno della settimana) si calcola l'agitazione = media, sulle 14 valute non dollaro, del valore assoluto della variazione giornaliera della chiusura delle 17:00 di New York contro il dollaro; poi la media degli ultimi 20 giorni finiti al venerdì. Se supera il 75° percentile degli stessi valori dei 250 giorni precedenti: tutto chiuso quella settimana; altrimenti aperto. Finché ci sono meno di 60 valori di storia, il freno è spento.
* **Ora**: ordini il giorno di composizione o il lunedì alle **10:00 di New York** (apertura del primo minuto, entro 5 minuti). Se manca il prezzo di una coppia in entrata, si prova lo stesso minuto del giorno dopo; se manca in uscita, primo prezzo dopo.
* Fra un ordine e l'altro non si ribilancia: le quantità restano ferme. La posizione si valuta ogni giorno alla chiusura delle 17:00 di New York.
* **Spese**: `spese.differenza` e `spese.scarto` su ogni ordine (solo sulla quantità che cambia); `spese.notte(coppia, giorni, lato)` per ogni notte tenuta, con il margine in tutti e due i versi. Riunioni di banca centrale entro 5 minuti: per 3.

## Altre versioni (in tutto tre)
* **B**: solo le dieci valute principali (USD, EUR, GBP, JPY, CHF, AUD, NZD, CAD, NOK, SEK), 3 comprate e 3 vendute (0,5 per valuta), stesso freno.
* **C**: A senza il freno.

Si giudica A. B e C informano.

## Il conto a mente
* Operazioni: 12 composizioni l'anno più le accensioni e spegnimenti del freno: fra 100 e 200 ordini l'anno.
* Interessi: differenza fra i due gruppi, a memoria circa 5-6 punti l'anno in media nel 2016-2024 (non calcolata), per 1,5 = circa 8-9% del conto; margini dell'intermediario circa 3,5% l'anno a 3 volte il conto; differenza fra i prezzi meno dell'1%. Resta circa il **4-5% l'anno** più il movimento dei cambi.
* Lo studio (cambi, lungo periodo) trova un rapporto fra guadagno e oscillazione fra 0,6 e 0,8 **lordo** (cifra a memoria, non riletta). Per t da 3 su nove anni ne serve circa 1.
* Probabilità di passare: circa 4 su 100. Se riesce: 5-10% l'anno.
* **Come può chiudere in guadagno ogni anno**: gli interessi entrano ogni notte e il freno deve togliere le settimane dei crolli; un anno calmo con cambi contro può bastare a chiuderlo in perdita.

## Esame (2016-2024)
Con `ricerca/esame.py`, contando le tre versioni: guadagno netto positivo dopo tutte le spese; nessun anno in perdita; t robusto da 3; probabilità da 0,80 sulla serie di A.
Accanto, senza decidere: interessi e cambi separati; esposizione e guadagno per valuta; settimane col freno acceso; 7 ottobre 2016, 3 gennaio 2019, marzo 2020, 5 agosto 2024 (il 15 gennaio 2015 è fuori dai dati); differenza fra i prezzi doppia; margini dell'intermediario doppi.

## 2025-2026 (solo se passa e il revisore dà PASS)
Stesso codice: guadagno netto positivo, Sharpe almeno metà di quello del 2016-2024, discesa massima non oltre 1,5 volte.

## Cosa la farebbe fallire
Anni di tassi quasi uguali (i margini mangiano la differenza); un crollo più veloce del freno settimanale; il freno che toglie la risalita; tutto il guadagno da una o due emergenti.

## Chiuso prima del calcolo (sessione principale, 1° gennaio 2027)
* Alle 10:00 di New York escono spesso dati americani (il primo giorno lavorativo del mese, l'indice delle imprese). Scelta prudente: **ogni ordine dei giorni di composizione mensile paga differenza e scarto per 3**; quelli dei lunedì normali la tariffa piena semplice.
* Il freno usa solo i 250 valori giornalieri precedenti della stessa media a 20 giorni; il primo giorno della settimana si conosce il valore fino al venerdì.
* Cambio di composizione in una settimana di freno: si aggiorna la lista e si resta chiusi fino alla riapertura del lunedì.
