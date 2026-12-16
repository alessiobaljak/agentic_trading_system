# Prova 230 (GT): il gestore di tutte le strategie provate, ogni settimana quelle giuste per il mercato

Regole della sessione principale del 16 dicembre 2026, **scritte prima di ogni calcolo della prova**.

## Da dove viene
Il proprietario (16 dicembre 2026): «non devi solo provare una combinazione di queste che sono in paper, ma di tutte, hai mai pensato di usare
più strategie insieme combinandole per capire quando è meglio usare cosa trovando così un modello vincente... una strategia vincente può
essere anche la combinazione di molte scelte nel momento giusto».
Già provato: ogni strategia da sola accanto a F5 con una quota fissa (prova 224), il momento di 24 regole semplici (prova 214), la scelta fra
le quattro in corso secondo chi ha reso di più (prova 228, no). **Mai provato**: un gestore che ogni settimana sceglie, fra **tutte** le
strategie provate, quelle che di solito guadagnano nel mercato di quella settimana.

## La biblioteca (fissata prima)
Tutte le serie settimanali di `research.programma6.asticella.serie_nuove()` (295 il 16 dicembre) con almeno 150 settimane fra il 4 gennaio
2021 e il 31 dicembre 2024, **tranne** quelle di `asticella.BOCCIATE_DAL_REVISORE`. Una strategia si può scegliere in una settimana solo se ha
il valore di quella settimana e almeno 26 settimane prima. Valori come nelle loro prove (netti, con i loro costi).
Detto onestamente: queste serie sono state costruite guardando il 2021-2024; il gestore eredita questo vantaggio, per questo conta la
conferma sul periodo chiuso e poi in avanti.

## Le misure del mercato (ogni lunedì, con i dati fino alla domenica prima, `pannello_sviluppo`)
Rendimento del Bitcoin a 4 e a 13 settimane; volatilità del Bitcoin a 4 e a 13 settimane (rendimenti giornalieri, ×√365); altcoin a pesi
uguali (universo di G1) meno Bitcoin a 4 settimane; funding medio dell'universo (media dei 7 giorni); dispersione del funding (scarto tipo
fra le monete); velocità del funding (1 − correlazione dei ranghi fra la media dei 7 giorni e quella di 7 giorni prima); ampiezza (quota
delle monete dell'universo sopra la loro media dei 50 giorni).

## Le varianti (fissate prima)
Per tutte: il 2021 è il riscaldamento (si tiene F5); **la prova vera va dal primo lunedì del 2022 all'ultima settimana finita entro il 31
dicembre 2024**. Quando si scelgono 5 strategie, si salta una candidata con correlazione sopra 0,8 (sulle 52 settimane prima) con una già
scelta, per non prendere cinque copie della stessa idea; se ne restano meno di 5, il resto va a F5.
* **A, il mercato simile**: misure standardizzate con media e scarto delle sole settimane passate; le 52 settimane passate più vicine a
  quella di oggi (distanza euclidea); per ciascuna strategia il rendimento medio in quelle settimane; le 5 migliori con media positiva,
  a pesi uguali.
* **B, gli alberi che imparano**: al primo lunedì di ogni trimestre si stima su tutte le coppie (strategia, settimana) passate
  `sklearn.ensemble.HistGradientBoostingRegressor` (profondità 3, 300 alberi, passo 0,05, `random_state=230`); obiettivo: il rendimento della
  strategia nella settimana dopo meno la mediana di tutte le strategie di quella settimana; ingressi: le misure del mercato più, per la
  strategia, il rendimento a 4, 13 e 26 settimane, la volatilità a 26, la correlazione a 26 con il Bitcoin e con F5. Ogni lunedì le 5 con
  la previsione più alta, a pesi uguali.
* **C, gli esperti (Hedge)**: pesi su tutte le strategie disponibili, all'inizio uguali; ogni lunedì ciascun peso si moltiplica per
  exp(10 × rendimento della settimana finita) e si rinormalizza; nessuna strategia oltre il 20% (l'eccesso si ridivide fra le altre); una
  strategia che entra nella biblioteca dopo l'inizio parte con il peso medio.

## Le spese del cambio
Ogni lunedì si toglie **0,14% × somma dei |peso nuovo − peso vecchio|** (cambiare tutto da una strategia a un'altra costa 0,28%, come nella
prova 228). Sensibilità, non per scegliere: spese doppie.

## I confronti (sulle stesse settimane del 2022-2024)
F5 da sola; le quattro in corso (G1, G11, G1 neutra, F5) a quote fisse; tutte le strategie a pesi uguali; **la scelta a caso** di 5 strategie
ogni lunedì con lo stesso filtro della correlazione (200 giri, seme 230, stesse spese); **la scelta perfetta** delle 5 migliori della
settimana (solo come tetto).

## Quando una variante passa (tutte, sul 2022-2024)
1. l'esame di `research/programma6/asticella.esame` (probabilità da 0,80, ogni anno positivo, t robusto da 3; le tre varianti sono una
   famiglia nuova);
2. Sharpe (52 settimane) almeno **0,10 sopra** F5 da sola e sopra le quattro a quote fisse;
3. discesa più grande non più profonda di quella di F5 da sola;
4. anni negativi non più di quelli di F5 da sola;
5. Sharpe sopra il **95° percentile** della scelta a caso.

## Il periodo chiuso (2025-2026)
Non si apre in questa prova se nessuna variante passa. Se una passa e backtest-auditor dà PASS, la sessione principale apre il periodo chiuso
una volta sola (`vault.segna_apertura(230, ...)`) e si esegue **lo stesso codice senza cambiamenti**, con la sola biblioteca che ha dati in
quegli anni (le serie delle prove prima della 184; non quelle delle aperture di altre prove). Lì regge se: rendimento composto almeno pari a
quello di F5 da sola e delle quattro a quote fisse, discesa più grande non oltre 1,5 volte quella del 2022-2024. Prima di ogni decisione i
risultati vanno al proprietario.

## Cosa si scrive comunque (descrittivo)
Le strategie scelte più spesso (prime 20, con la quota di settimane), quante strategie diverse usa ogni variante, il ricambio e le spese in
punti l'anno, i risultati per anno, quanto della distanza fra le quattro a quote fisse e la scelta perfetta si recupera; per A e B,
in quali mercati (Bitcoin in salita, in discesa, fermo; funding alto, basso) il gestore va meglio o peggio di F5.

## Cosa si consegna
`research/programma7/duecentotrentesima.py`, `RISULTATI_DUECENTOTRENTESIMA.md`, `risultati_duecentotrentesima/` con `settimane_A.csv.gz`,
`settimane_B.csv.gz`, `settimane_C.csv.gz` (indice in giorni dall'epoca, colonna `netto`, solo fino al 2024) e la tabella dei confronti.
A schermo al massimo 20 righe. Nessun dato dopo il 31 dicembre 2024 letto né stampato (righe finali delle serie comprese).

## Conto delle prove
Tre varianti (A, B, C), una famiglia nuova: «il gestore di tutte le strategie».
