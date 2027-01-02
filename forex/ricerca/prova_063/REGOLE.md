# Prova 63: le valute che «piacciono» a guardare il grafico rendono meno (valore di prospettiva), al mese

Scritte il 2 gennaio 2027, prima di ogni calcolo. Nessun rendimento di questa idea è stato guardato.

## Perché dovrebbe funzionare
Una parte di chi scambia giudica una valuta dalla forma dei suoi movimenti passati come la teoria del prospetto (Kahneman e Tversky): le perdite pesano più dei guadagni e gli eventi rari sono sopravvalutati. Compra le valute con una storia che «piace» e le rende care; chi arriva dopo guadagna stando dall'altra parte. Paga chi sceglie guardando il grafico (secondo lo studio, soprattutto le banche che scambiano in proprio e fra loro).

Fonte: Qi Xu, Roman Kozhan, Mark P. Taylor, «Prospect Theory and Currency Returns: Empirical Evidence», Journal of Financial and Quantitative Analysis, versione del 15 luglio 2026, https://jfqa.org/wp-content/uploads/2026/08/25793-FX_Prospect_Theory.pdf . Quindici valute sviluppate contro dollaro, 1985 - febbraio 2018: le più basse meno le più alte rendono circa 5% l'anno, rapporto guadagno/oscillazione 0,59. Quasi tutto il 2016-2024 è fuori dal campione dello studio.

Parente nel registro: forex 27. La domanda qui è diversa: il segnale è la forma intera della distribuzione dei movimenti di cinque anni, pesata come la vede chi teme le perdite.

## Dati
* Segnale: cambi giornalieri della Banca centrale europea, `eurofxref-hist.zip` (gratis, senza registrazione, risponde: controllato il 2 gennaio 2027), un prezzo alle 14:15 di Francoforte contro euro. **Si taglia al 31/12/2024 appena letto.** Serve dal dicembre 2010.
* Esecuzione e valutazione: prezzi a un minuto di HistData già nell'area (`forex/ricerca/dati.py`), 2016-2024.
* Spese: `forex/ricerca/spese.py` (`differenza`, `scarto`, `notte`).
* Dati in `forex/ricerca/dati/p063/`.

## Il segnale
Per ogni valuta diversa dal dollaro, all'ultimo giorno di ogni mese (ultimo cambio della Banca centrale europea del mese):
1. cambio in dollari per un'unità di valuta = (dollari per euro) / (valuta per euro); per l'euro è il cambio dollari per euro;
2. i 60 movimenti mensili semplici fino a quel giorno compreso (fine mese su fine mese), senza interessi;
3. si ordinano dal più negativo al più positivo: m negativi, n non negativi, K = 60;
4. valore v(x) = x^0,88 se x ≥ 0, altrimenti −2,25·(−x)^0,88;
5. pesi: w+(p) = p^0,61 / (p^0,61 + (1−p)^0,61)^(1/0,61); w−(p) = p^0,69 / (p^0,69 + (1−p)^0,69)^(1/0,69);
6. il movimento negativo di posto r contando dal peggiore (r = 1..m) pesa w−(r/K) − w−((r−1)/K); il movimento non negativo di posto s contando dal migliore (s = 1..n) pesa w+(s/K) − w+((s−1)/K);
7. il valore di prospettiva tk è la somma di peso × v(movimento).

**Controllo prima del calcolo**: su 60 movimenti tutti uguali a +1% il tk deve valere 0,01^0,88 × w+(1); su una serie simmetrica deve essere negativo.

## Gruppo, entrata e uscita
* **Gruppo deciso prima (versione A, la fissata)**: EUR, GBP, JPY, CHF, AUD, NZD, CAD, SEK, NOK, ciascuna contro dollaro (EURUSD, GBPUSD, USDJPY, USDCHF, AUDUSD, NZDUSD, USDCAD, USDSEK, USDNOK).
* Si **comprano le 2 valute con tk più basso e si vendono le 2 con tk più alto**, ognuna contro dollaro (attenzione al verso delle coppie con il dollaro davanti). A parità vale l'ordine alfabetico.
* Ogni posizione vale 1 volta il conto: **leva totale 4** all'apertura. A ogni ribilanciamento le quote tornano a 1 volta il conto.
* **Ora**: il segnale è noto la sera dell'ultimo giorno del mese (dalle 16:00 di Francoforte); si scambia il primo giorno di calendario degli scambi del mese dopo, alle **10:30 di New York** (ora legale di New York), fuori dalle finestre con la spesa per 3. Entrata, uscita e ritocco delle quote alla stessa ora.
* Nessuna protezione e nessun obiettivo.
* **Prezzo mancante**: si usa il primo prezzo dalle 10:30; se manca per tutto il giorno, si rimanda di un giorno quella sola coppia. Se in un giorno manca il prezzo di sera, la posizione si valuta all'ultimo noto.

## Spese
* Differenza fra acquisto e vendita alle 10:30 di New York sul solo valore scambiato (chi resta com'era non paga niente); una volta per giro, quando si compra. Scarto su ogni ordine.
* Interessi di ogni notte con `spese.notte`, nei due versi, margine compreso.

## Versioni (al massimo tre)
* **A (fissata)**: nove valute, 2 comprate e 2 vendute, leva 4.
* **B**: sedici valute (le nove più SGD, ZAR, MXN, PLN, HUF, CZK, TRY), 3 comprate e 3 vendute, ciascuna 2/3 del conto (leva 4). Per la lira si riporta anche il conto con 20 punti di interesse in più per chi la vende.
* **C**: le 28 coppie principali e incroci, ciascuna comprata se tk(prima valuta) < tk(seconda), venduta al contrario, quota 4/28 del conto (tk del dollaro = 0, cioè la valuta di riferimento).
Accanto, senza decidere: ognuna delle 48 coppie da sola (posizione 1 volta il conto, stesso segno di C), con le probabilità contate su tutte le coppie provate. Esposizione netta per valuta scritta nei risultati.

## Il conto a mente
Scambi: 4 posizioni, cambiano poco di mese in mese (stima 1-2 sostituzioni al mese). Studio: circa 5% l'anno per 1 comprata più 1 venduta; qui sono 2 per 2, quindi circa 10% lordo. Margine sugli interessi: 0,75% × 4 = 3% l'anno. Differenza (1-3 punti base a giro fra queste valute) e scarto: circa 0,1-0,3% l'anno. **Netto circa 6-7% l'anno se lo studio ha ragione**, con oscillazione stimata attorno al 17%: rapporto circa 0,4, t su nove anni circa 1,2. **Passare l'esame è improbabile (stima nostra: 4 su 100)**: l'idea vale perché il segnale è nuovo, usa solo prezzi e il 2018-2024 è davvero fuori campione.
Come può chiudere in guadagno ogni anno: solo se l'errore di chi guarda il grafico è più regolare delle oscillazioni del dollaro, che la regola in parte annulla perché compra e vende contro dollaro in parti uguali.

## L'esame
Sul 2016-2024, versione A: guadagno netto positivo dopo tutte le spese; nessun anno in perdita; t robusto almeno 3; probabilità che non sia fortuna almeno 0,80 contando solo A, B e C. Lo fa `forex/ricerca/esame.py`.
Accanto: mesi in guadagno su 100; perdita peggiore dentro il giorno; 15 gennaio 2015 (segnale del dicembre 2014, come prova di tenuta, senza interessi), 7 ottobre 2016, 3 gennaio 2019, 5 agosto 2024; differenza doppia; quota del guadagno da una sola valuta.

## Il 2025-2026 (solo se passa e col sì del revisore)
Stessa versione A e stesso codice: guadagno netto positivo, rapporto guadagno/oscillazione almeno la metà di quello del 2016-2024, discesa non oltre 1,5 volte.

## Cosa la farebbe fallire
Segno rovesciato (le valute «belle» continuano a salire); guadagno che viene solo dagli interessi o da una sola valuta; guadagno solo prima di marzo 2018 (dentro il campione dello studio); margine sugli interessi che mangia il vantaggio.
