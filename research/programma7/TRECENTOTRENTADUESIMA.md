# Prova 332 — le sorelle e la marea negli anni mai visti, 2018-2020

Regole scritte dalla sessione principale il 30 dicembre 2026, dopo la revisione della 331 e **prima di scaricare o guardare un solo prezzo di questi anni**.

## Perché
Le due compagne (prove 330 e 329) sono nate e sono state misurate sul 2021-2024. La revisione della 331 dice che i numeri sono veri ma che il guadagno in più accanto alla base viene in gran parte da poche settimane del 2021. Prima di consumare il 2025-2026, che si apre una volta sola, si chiede alle **stesse regole, senza nessun ritocco**, se guadagnavano anche prima:
il 2018-2020 è dentro il periodo di sviluppo (`research/VAULT.md`), ma nessuna di queste due idee l'ha mai visto e chi le ha scritte non lo conosceva.

## Dati
* Allora i perpetui quasi non c'erano: si usa il mercato **a pronti** di Binance. Candele giornaliere mensili di `data.binance.vision`, tutte le coppie in Bitcoin `<X>BTC` (comprese quelle tolte dal listino) e `BTCUSDT`, da agosto 2017 a dicembre 2020. Le scarica la sessione principale.
* Prezzo in dollari di una moneta = prezzo in Bitcoin × `BTCUSDT` dello stesso istante (apertura con apertura, chiusura con chiusura; massimi e minimi non servono). Volume in dollari = volume in Bitcoin della coppia × chiusura di `BTCUSDT`.
* Fuori: monete stabili e valute, gettoni che valgono Bitcoin (WBTC, BTCB, RENBTC), gettoni a leva (nomi che finiscono in UP, DOWN, BULL, BEAR).

## Regole: quelle delle prove 330 e 329, alla lettera
* **Sorelle**, tre versioni (tenuta 3, 1 e 7 giorni): universo, esplosione, correlazioni, sorelle, posti, taglie come in `TRECENTOTRENTESIMA.md` e nel suo «Chiuso prima del calcolo». Le 100 più scambiate, o tutte quelle che hanno i requisiti se sono meno.
* **Marea**, due versioni: le 20 più salite (B) e tutte (C), come in `TRECENTOVENTINOVESIMA.md`. La versione A sceglie con il funding, che a pronti non esiste: non si calcola.
* **Bitcoin venduto** per lo stesso valore, come nelle regole di partenza (si poteva già con il margine; qui conta la differenza fra moneta e Bitcoin). Niente funding.
* Segnali dal 1° gennaio 2018 al 30 dicembre 2020; conto fisso da 1.000 USDT, senza minimi di Binance (servono a sapere se il motivo c'era, non a simulare un conto di allora).

## Costi
Gli stessi delle prove di partenza (0,05% più scarto), e accanto quelli veri del mercato a pronti di allora: 0,10% più 0,05% di scarto per lato, sulla moneta e sul Bitcoin. **Decide il conto con i costi di allora.**

## Che cosa si guarda (scritto prima)
Ogni compagna si giudica come **media in parti uguali delle sue versioni**, come nella 331.
1. Netto totale positivo sul 2018-2020.
2. Positivo in almeno due anni su tre.
3. **Sorelle**: rendono più di 5 monete a caso dello stesso universo, stessi giorni, stessa copertura, in almeno 95 estrazioni su 100 (300 estrazioni, seme 332), e più delle 5 meno correlate. **Marea**: per settimana aperta rende più della stessa posizione aperta ogni giovedì senza condizione.
4. Regge con un giorno di ritardo: netto totale ancora positivo.
5. Senza le 5 settimane migliori il netto totale resta positivo.
Si riportano anche t robusto, probabilità, discesa, casi per anno.

**Una compagna è «confermata»** con tutti e cinque i sì. Se una delle due è confermata, il risultato va al proprietario con la proposta di aprire il 2025-2026 per quella, con il criterio rafforzato come chiede la revisione della 331. Se nessuna è confermata, le due idee si chiudono e il 2025-2026 non si apre.

## Limiti dichiarati
A pronti nel 2018-2020 c'erano monete, volumi e scarti diversi; vendere Bitcoin costava un interesse che qui non c'è. Un «no» qui pesa, un «sì» non sostituisce il 2025-2026.

## Consegna
`trecentotrentaduesima.py`, `RISULTATI_TRECENTOTRENTADUESIMA.md`, `risultati_trecentotrentaduesima/`, cinque righe in `research/trials/trecentotrentaduesima.csv`.

## Chiuso prima del calcolo
Verifica di strategy-researcher del 30 dicembre 2026, senza nessun rendimento di questi anni; scelte adottate dalla sessione principale prima del calcolo. Dove precisano il testo sopra, valgono queste. Parità del codice già controllata: con il pannello 2021-2024 ridà le serie salvate delle due prove di partenza.

1. **Pannello**: apertura e chiusura × BTCUSDT, volume × chiusura di BTCUSDT, funding zero; massimo e minimo non esistono, quindi niente numeri «ai prezzi peggiori».
2. **Fuori**: TUSD, PAX, SUSD, DAI, PAXG, WBTC, BTCB e la coppia di renBTC (la coppia della moneta REN resta). Nessun gettone a leva presente. Restano 274 monete più il Bitcoin.
3. **Nomi cambiati** (BCC, BCHABC, BCH; VEN, VET; ERD, EGLD; LEND, AAVE): monete separate, senza cuciture. Uscita alla prima apertura dopo, o all'ultima chiusura.
4. **Buchi**: nessun giorno di fermo generale; 10 coppie con buchi, tenute e contate; il rendimento si calcola solo fra due giorni di fila.
5. **Calendario**: 156 lunedì dal 1° gennaio 2018; tutto chiuso all'apertura del 28 dicembre 2020.
6. **Netto** = somma dei guadagni su 1.000 USDT fissi; media settimanale delle versioni; i criteri 1, 2, 4 e 5 su quella.
7. **Costi di allora**: 0,15% per lato su monete e Bitcoin al posto di commissione e scarto. Nessun minimo.
8. **Caso, sorelle**: 300 estrazioni dalle sorelle possibili dello stesso momento, stesso numero e stesso tetto; il netto vero deve superarne almeno 285, **e** superare la media delle tre versioni con le meno correlate.
9. **Ritardo**: stesse scelte, un giorno dopo, per tutte.
10. **Marea contro il giovedì**: B e C aperte ogni giovedì, media delle due; netto medio per settimana aperta strettamente maggiore.
11. **Cancello** (2018 / 2019 / 2020): esplosioni 310 / 242 / 293; entrate delle sorelle A 920 / 990 / 1.065, B 1.147 / 1.135 / 1.300, C 615 / 650 / 710; settimane con la marea 12 / 12 / 13.
