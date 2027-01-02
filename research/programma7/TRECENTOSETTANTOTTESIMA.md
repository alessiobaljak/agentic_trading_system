# Prova 378 — il rischio di restare senza liquidità: comprare le monete che soffrono quando il mercato si prosciuga, vendere le altre (idea 421)

Regole scritte da strategy-scout il 2 gennaio 2027 (giro delle 08:20), prima di ogni calcolo di rendimento. Lo scout non ha visto risultati di altre prove.

## Fonte e perché
«Is liquidity risk priced in cryptocurrency markets?», 2022 (autori e rivista non verificati: pagine dell'editore non raggiungibili;
https://www.researchgate.net/publication/361851235_Is_liquidity_risk_priced_in_cryptocurrency_markets): su 1.982 monete, 2015-2020, le monete più sensibili alla liquidità del mercato rendono di più delle meno sensibili, con la misura di Amihud.
Idea di base: Pastor e Stambaugh 2003; Acharya e Pedersen 2005. Chi paga: chi vuole monete che si vendono bene proprio quando gli altri non trovano compratori, e per averle accetta di rendere meno.
Il periodo 2021-2024 è tutto fuori dal campione dello studio. Letto solo il riassunto: misura, finestra e quote sono scelte mie, fisse.

## Parenti (solo nomi) e domanda diversa
Prove 194, 195, 246. Domanda nuova: non quanto è illiquida la moneta, ma **quanto il suo prezzo segue la liquidità di tutto il mercato**.

## Dati e disponibilità
In casa: `research.src.lettori.giornaliere()` (chiusure, volume in USDT, funding). Niente da scaricare.

## Universo
Come da metodo (100 monete, decisione del lunedì).

## Segnale
1. Ogni giorno d: illiquidità del mercato I(d) = logaritmo della mediana, fra le monete dell'universo di quel giorno, di |rendimento| / volume in USDT (solo giorni con volume sopra zero e rendimento diverso da zero).
2. Sorpresa di liquidità L(d) = −(I(d) − media di I nei 30 giorni prima).
3. Mercato m(d) = media semplice dei rendimenti delle monete dell'universo.
4. Per ogni moneta, sugli ultimi 90 giorni chiusi (tutti richiesti): regressione r = a + b·L + c·m. b è la sensibilità alla liquidità.
Il lunedì: si compra il quinto con b più alto, si vende il quinto con b più basso.

## Ordini: entrata, uscita, tipo di ordine, spese
A mercato il lunedì alle 00:00; si scambia la differenza. Spese e funding come da metodo.

## Quote, posti, copertura
50% comprato, 50% venduto, pesi uguali nel lato, nessuna leva.

## Versioni (al massimo tre, fisse; una è la principale)
* **A (principale)**: b su 90 giorni con il mercato nella regressione, rifatto ogni lunedì.
* **B**: come A, ogni gruppo tenuto 4 settimane (quattro gruppi sovrapposti).
* **C**: come A, ma senza m nella regressione.

## Casi contati (solo conteggi, 2021-2024)
208 lunedì. Monete con almeno 92 giorni di vita nell'universo (minimo / mediana): 2021 60 / 91; 2022 92 / 96; 2023 83 / 94; 2024 85 / 89. Almeno 12 per lato.

## Esame
Come da metodo.

## Controlli scritti prima (informano, non bloccano)
Controllo a caso (punto 47); ritardo (46); conto severo (60); senza i cinque giorni migliori; i due lati separati; quanto la classifica di b somiglia a quella del volume e a quella della volatilità.

## Il periodo chiuso: che cosa deve succedere per passare
Punto 12 del metodo.

## Che cosa la farebbe fallire
b stimato su 90 giorni è rumore; il premio si paga proprio nei crolli (2022), e l'esame chiede ogni anno positivo.

## Adottata dalla sessione principale (2 gennaio 2027, prima di ogni calcolo)
Regole com'erano, nessun cambio.

## Chiuso prima del calcolo (sessione principale, 2 gennaio 2027, dopo la verifica di strategy-researcher; nessun rendimento calcolato)
1. **Universo di I(d)**: quello del giorno d (le 100 per mediana del volume dei 30 giorni d−30..d−1, con le esclusioni del metodo); sotto le 100 quelle che ci sono.
2. **Universo di m(d)**: lo stesso insieme giornaliero di I(d) (qui non vale il punto 18 alla lettera).
3. **Rendimento**: chiusura su chiusura, semplice, senza funding, con candela e volume sopra zero in d−1 e d. I rendimenti nulli si escludono solo da I(d). Nessun taglio dei valori estremi.
4. **Media e regressione**: media di I su d−30..d−1, tutti e 30, logaritmo naturale; regressione ordinaria con intercetta sui 90 giorni dal lunedì−90 alla domenica; tutti i 90 rendimenti (91 chiusure).
5. **Chi entra**: universo del lunedì, poi solo le monete con b calcolabile; un quinto di queste per lato, per difetto, almeno 5. I casi contati si rifanno.
6. **Somiglianza**: correlazione dei ranghi fra b (con il segno) e volume mediano di 30 giorni, e fra b e volatilità (metodo, punto 19), media sui 208 lunedì, per A e per C.
7. **B**: gruppi sovrapposti come al punto 64 del metodo. **C**: I e L identiche ad A, regressione r = a + b·L.
8. **Controllo a caso**: 200 estrazioni, seme 378, fra le monete con b calcolabile, per ogni versione. 2018-2020: si fanno, informano, da 20 monete con b calcolabile.
9. Accanto, lo stesso conto con **10.000 USDT** (metodo, punto 63). Minuti: scarico autorizzato solo per i dieci giorni peggiori di una versione che passa.
