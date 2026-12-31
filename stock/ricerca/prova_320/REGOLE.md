# Prova 320: vendere allo scoperto le azioni di chi è appena entrato in procedura fallimentare

Regole scritte il 31 dicembre 2026 da strategy-scout-azioni, prima di ogni calcolo. Nessun rendimento guardato.

## Perché dovrebbe funzionare
In una procedura fallimentare americana (Chapter 11) i soci sono gli ultimi: di solito le vecchie azioni vengono cancellate. Eppure restano quotate per giorni o mesi e le comprano quasi solo i piccoli risparmiatori, come un biglietto della lotteria. Chi sa non può venderle facilmente.
Fonte: Coelho, John e Taffler, «Gambling on the stock market: the case of bankrupt companies» (CEFAGE, 2011; ideas.repec.org/p/cfe/wpcefa/2011_03.html): titoli rimasti su NYSE, AMEX e Nasdaq, perdita anomala di almeno 28 punti nei dodici mesi, proprietà al 90% di piccoli investitori. Letto il riassunto.
Chi perde: chi compra il biglietto.

## Parenti nel registro (solo nomi)
azioni 207 e 248 (comprate dopo l'uscita dalla procedura), 79 (avvisi di cancellazione dal listino), 295 (dubbio sulla continuità aziendale). Domanda diversa: dalla domanda di fallimento fino a quando il titolo resta sul listino.

## Dati (controllati il 31 dicembre 2026, solo per contare)
* Comunicati 8-K con la voce 1.03 (fallimento) dall'archivio `submissions` della SEC; la ricerca nel testo «chapter 11» «voluntary petitions» trova 144-665 documenti l'anno, di cui con la voce 1.03 fra 26 e 47 nei primi 100 (2016, 2018, 2020, 2022, 2024): il conto intero si fa con `submissions`. Si tolgono i comunicati finti della SEC del 2018-2019 (vedi `stock/README.md`).
* Prezzi e società: `barre_tutte.parquet`, `legame_tutte.parquet`, `attacca_serie()`, `correggi()`; IWM da Alpaca con i dividendi.
* Alpaca non scambia i titoli passati fuori listino: contano solo le barre di borsa. Si controlla che il simbolo non cambi in quello fuori listino (finale Q): quelle barre non valgono.
Primo passo del calcolo: contare gli eventi che passano l'universo. Se sono meno di 100 in nove anni, si dice in cima.

## Segnale
Primo 8-K con voce 1.03 di quella società in 24 mesi, che parla di una domanda presentata dalla società o da una controllata principale; si scarta se il testo parla di conferma o uscita del piano («confirmed», «emerged», «effective date»). Noto all'`acceptanceDateTime`.

## Universo
NYSE, Nasdaq, NYSE American; alla vigilia dell'entrata prezzo non corretto almeno 3 $ (sotto, il margine di chi vende costa troppo) e scambi mediani di 20 sedute almeno 1 milione di dollari al giorno.

## Entrata, uscita, quote, spese
* Entrata: asta di chiusura della terza seduta dopo il deposito (passata la fretta e la regola sul calo del 10%); se quel giorno la regola SEC 201 è ancora attiva si rimanda, al massimo cinque sedute, poi si salta.
* Uscita: la prima fra 63 sedute, ultima chiusura di borsa del titolo, o una chiusura sopra il doppio del prezzo di vendita (si ricompra all'apertura dopo, con lo scarto 0,10%). Se il titolo è sospeso senza altre chiusure, si ricompra all'ultima chiusura di borsa e, accanto come informazione, a una volta e mezzo quella.
* Quote: 3% a titolo, al massimo 20; solo quote intere; margine dei corti controllato ogni giorno.
* Copertura: IWM comprato per il valore venduto, a pari il venerdì.
* Spese di `stock/README.md` tutte; prestito 3% l'anno nel conto che decide, accanto (informazione) zero, 15%, 50% e senza i titoli oggi non facili. Questi titoli nella realtà sono spesso difficili da prestare: il revisore deve saperlo, e se con 50% o senza i difficili l'esito cambia si scrive in cima.
Conto 10.000 $: 300 $ a posizione, si dice quante non si aprono.

## Versioni (tre, fissata la V1)
* **V1 (fissata)**: come sopra.
* V2: senza copertura IWM.
* V3: tenuta fino a 21 sedute.

## Conto a mente
Forse 20-30 occasioni l'anno × 3% × circa 15 punti di calo in pochi mesi = 9-13 punti, meno costi, più interessi: sotto la borsa media se non in anni di molti fallimenti. **In fondo alla fila**, scritta perché il perché è forte; utile semmai accanto ad altre.
Anno di borsa in forte calo: è venduta allo scoperto e coperta, i fallimenti aumentano proprio allora.

## Lettura scritta prima
1. Criterio del proprietario: la V1 rende più dello SPY degli stessi giorni (2016-2024) con discesa peggiore non superiore.
2. Due probabilità di battere lo SPY almeno 0,80 (Sharpe sopra lo SPY; serie differenza con lo sconto): `stock/ricerca/prova_001/esame.py` con `contanti=`, `sharpe_versioni=`, `n_versioni=3`.
3. Esame intero con `stock/ricerca/giudizio.py`: nessun anno del 2016-2024 in perdita oltre gli interessi, t robusto almeno 3, probabilità almeno 0,80.
4. Segnale rimescolato: 200 giri, stesse date e titoli a caso fra quelli con prezzo e scambi nella stessa fascia; il criterio 1 passa al massimo in 5 giri su 100.

## Secondo periodo
Solo dopo tutto passato e il PASS del revisore: stesso codice dal 1° gennaio 2025; passa se rende più dello SPY con discesa peggiore non superiore.

## Cosa la fa fallire
Fiammate dei piccoli investitori che raddoppiano il titolo; troppo pochi casi; prestito impossibile; prezzi finti dopo il passaggio fuori listino.
