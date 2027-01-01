# Prova 364 — i dollari digitali che entrano nei portafogli di Binance, e Bitcoin ed Ether (idea 222)

Scritta il 1° gennaio 2027 (strategy-scout), prima di ogni calcolo. Si scrive solo quello che cambia rispetto a `METODO_PROVE.md`.

**Da controllare prima del calcolo (sessione principale)**: la stessa idea ha già un file di regole nel registro, la prova 227, scritta quando il dato andava chiesto a Etherscan con una chiave. Chi scrive non l'ha aperta. Se la 227 è stata calcolata, questa è un doppione e si toglie; se non è mai stata calcolata, questa ne prende il posto.

## Fonte e perché
I dollari digitali portati in una borsa sono potere d'acquisto non ancora speso: chi li porta di solito compra dopo. Chi paga: chi vende Bitcoin ed Ether prima che quell'acquisto arrivi. Idea diffusa fra chi guarda la catena. Un solo testo trovato vicino: «Return and Volatility Forecasting Using On-Chain Flows in Cryptocurrency Markets», arXiv 2411.06327, 2024 (https://arxiv.org/pdf/2411.06327): entrate nette di Tether e rendimenti, ma su orizzonte di ore. Sul settimanale non c'è studio; fra gli operatori ci sono anche pareri contrari.

## Parenti (solo nomi) e domanda diversa
Prova 227 (stessa idea, vedi sopra); prova 44 (offerta totale delle stabili) e prova 130 (emissioni di Tether). Qui contano i soldi **arrivati in Binance**, non quelli creati.

## Dati e disponibilità
* `lettori.saldi_ethereum()`, colonne USDT e USDC, dal 1° luglio 2019, nessun giorno vuoto in queste due. La riga del giorno d è letta alle 00:00 di d.
* Prezzi e funding di BTCUSDT ed ETHUSDT: `lettori.giornaliere()`.
* Difetti da riportare nel risultato: l'elenco dei portafogli di Binance è quello di oggi, nel 2021 nessuno lo aveva; alcuni salti di Tether sono cambi di rete; nel 2022 Binance convertì gli USDC dei clienti nella sua moneta, e il saldo ne risente.

## Universo
Solo BTCUSDT ed ETHUSDT.

## Segnale
* Per ogni moneta stabile, variazione di un giorno del saldo. Le variazioni oltre 1 miliardo in un giorno, in più o in meno, valgono zero (cambi di rete: 16 giorni per USDT e 2 per USDC nel 2021-2024).
* Flusso = somma delle due variazioni.
* Decisione il lunedì alle 00:00 con le righe fino alla domenica.

## Ordini: entrata, uscita, tipo di ordine, spese
Lunedì all'apertura, a mercato. Si esce il lunedì in cui il segnale è spento. Spese e funding come da metodo.

## Quote, posti, copertura
Segnale acceso: 50% Bitcoin e 50% Ether. Spento: contanti. Nessuna copertura, niente vendite.

## Versioni (fisse)
* **A (principale)**: acceso se la somma dei flussi degli ultimi 7 giorni è sopra zero.
* **B**: lo stesso su 28 giorni.
* **C**: acceso se il flusso di 7 giorni, diviso il saldo totale di 7 giorni prima, sta nel terzo più alto dei 52 valori settimanali precedenti (senza sovrapposizioni, escluso quello corrente).

## Casi contati (solo conteggi, 2021-2024)
| versione | settimane dentro | ingressi |
|---|---|---|
| A | 20, 24, 31, 31 | 13, 17, 10, 15 |
| B | 12, 20, 34, 39 | 7, 4, 5, 5 |
| C | 16, 17, 19, 17 | 12, 13, 8, 10 |
Un ingresso vale due operazioni (Bitcoin ed Ether): **pochi casi** negli anni sotto 15 ingressi.

## Esame
Come da metodo. 2019-2020: si possono fare a pronti (candele giornaliere di BTCUSDT ed ETHUSDT da `data-api.binance.vision`, dal primo lunedì in cui la versione ha i dati) con le spese della parte 5 del metodo; informano, non bloccano.

## Controlli scritti prima (informano, non bloccano)
* Riferimento: 50% Bitcoin e 50% Ether tenuti sempre; «fa meglio» come al punto 58.
* Il segnale spostato a caso nel tempo (200 estrazioni, seme 364).
* A senza azzerare i salti oltre 1 miliardo.

## Il periodo chiuso: che cosa deve succedere per passare
Come da metodo (punto 12).

## Che cosa la farebbe fallire
Il segnale acceso nelle settimane di discesa (soldi arrivati per coprire margini, non per comprare); non fare meglio del riferimento; il guadagno che dipende dai salti azzerati.

## Adottata dalla sessione principale (1° gennaio 2027, prima di ogni calcolo)
Regole com'erano, nessun cambio.
La 227 non è mai stata calcolata: questa prende il suo posto.

## Chiuso prima del calcolo (sessione principale, 1° gennaio 2027, dopo la verifica di strategy-researcher; nessun rendimento calcolato)
1. **Ultimo lunedì**: il 30 dicembre 2024 si chiude e non si apre (metodo, punto 21). Casi corretti nel 2024: A 30 settimane e 14 ingressi, B 38 settimane.
2. **Terzo più alto (C)**: acceso se il valore è strettamente sopra il quantile 2/3 (interpolazione lineare) dei 52 valori dei lunedì precedenti, tutti presenti.
3. **Somme**: 7 e 28 righe che finiscono con quella della domenica; salto = strettamente oltre 1 miliardo per ogni moneta e giorno; somma esattamente zero = spento; divisore di C = USDT più USDC, saldo grezzo, alla riga di 7 giorni prima di quella domenica.
4. **1-3 gennaio 2021**: si apre secondo la decisione di lunedì 28 dicembre 2020; è fuori dall'esame.
5. **Riferimento**: 50% Bitcoin e 50% Ether riportati ogni lunedì, stessi giorni, spese, funding e minimi.
6. **Segnale spostato a caso**: rotazione circolare della serie acceso/spento dei lunedì dal 4 gennaio 2021, scarto a caso fra 1 e N−1 settimane, per ogni versione; 200 estrazioni, seme 364.
7. **2019-2020**: con `lettori.pronti_2018_2020()`, senza scaricare; fine alla chiusura del 27 dicembre 2020, spese 0,15% per lato. Informano.
8. Se una versione passa, i dieci giorni peggiori al minuto: si possono scaricare solo i minuti che mancano.
