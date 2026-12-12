# Prova 192 (IV) — l'inversione di una settimana condizionata al volume

Regole di strategy-scout del 12 dicembre 2026, scritte prima di ogni calcolo; numerate e committate dalla sessione principale lo stesso giorno.

Regole di strategy-scout, **scritte prima di ogni calcolo**. Idea 188 della coda. La esegue strategy-researcher (prima in verifica); giudizio di backtest-auditor. Non tocca il registro.

## Il perché
* **Studi**: Llorente, Michaely, Saar e Wang, «Dynamic Volume-Return Relation of Individual Stocks», Review of Financial Studies 15(4), 2002: i rendimenti accompagnati da **volume alto** continuano (chi li fa ha informazioni),
  quelli con **volume basso** tornano indietro (movimenti di liquidità). Cooper, «Filter Rules Based on Price and Volume in Individual Security Overreaction», Journal of Finance 1999 (numeri da riverificare sui testi).
* **Ragionamento**: un rialzo con pochi scambi è fatto da pochi compratori che spingono un mercato sottile: la liquidità poi si ripaga. Un rialzo con molti scambi viene da informazione, e continua. Chi perde: chi insegue il movimento
  sottile e chi vende troppo presto quello informato.
* **Non è già provata a questo modo**: `--cerca volume` e `inversione`: 24, 31, 34, 67, 85 chiudono l'inversione a 1 giorno; la 85 dice che l'inversione vive nel primo giorno. Questa è a 7 giorni, **solo dentro una metà dell'universo scelta dal
  volume**, con il giro di F5 (una volta a settimana): niente giro quotidiano che mangi il lordo. Da ricontrollare per `Llorente`, `Cooper`, `turnover`.
* **Stima onesta (1.000 USDT l'anno)**: se riesce +20 punti; probabilità 0,03; **atteso circa 6 USDT**. Rischio: l'inversione a una settimana nelle crypto è già nella famiglia bocciata.

## Periodo di sviluppo e periodo chiuso
Sviluppo: dal lunedì 4 gennaio 2021 ai lunedì con settimana finita entro il 31 dicembre 2024 (la finestra di volume richiede 35 giorni: le prime settimane si saltano). Dal 1° gennaio 2025 chiuso (`research/VAULT.md`): nessun uso. Per passare lì: netto positivo, Sharpe almeno la metà.

## Dati (nessuno nuovo)
`vault.pannello_sviluppo()`: `close` (rendimenti) e `quote_volume` (volume giornaliero in USDT, già usato da `seconda.universo`); universo `ps["U"]` da `te.pannello_settimane`; `ot.sigma_30`; `vq.pesi_banda` e il motore della 174/189.

## Il segnale (fissato), ogni lunedì 00:00 UTC con dati fino alla domenica prima
* r7 = rendimento composto dei 7 giorni prima; volume relativo v = somma del `quote_volume` dei 7 giorni diviso (7 × media giornaliera dei 28 giorni prima di quei 7). Universo: le 100 monete del lunedì con v finito.
* Si divide l'universo a metà per v (mediana dei 100 del lunedì): **metà a volume basso** e **metà a volume alto**.
* **A (inversione a volume basso)**: dentro la metà a volume basso, long il 20% con r7 più **basso**, short il 20% con r7 più alto (20% della metà, circa 10 monete per lato).
* **B (continuazione a volume alto)**: dentro la metà a volume alto, long il 20% con r7 più **alto**, short il 20% con r7 più basso.
* Entrata nel 20% e uscita sotto il 40% (come F5, dentro la metà); metà scelta di nuovo ogni lunedì. Pesi inverso della volatilità a 30 giorni, ogni lato 100%, esposizione 200%, quantità ferme dal lunedì al lunedì, ordini limite come la 56,
  funding vero, costi: 0,05% a mercato, 0,02% a limite, scarto 0,01% su BTC, ETH, SOL e 0,02% sulle altre.

## Le 2 varianti (fisse): A e B. Niente terzili, niente altre finestre di volume, niente segno opposto, niente combinazione A+B (sarebbe una prova nuova).

## Cancello 0 (descrittivo)
Monete per lato (almeno 8); quota di monete in comune fra le liste di A e di una inversione a 7 giorni senza condizione (stessa banda, intero universo) e con F5/G1; **se sopra 60% con F5, si ferma e si scrive**. Correlazione per rango fra r7 e v (descrittiva, solo il numero).

## Esame
`asticella.esame` su A e B (Sharpe corretto da 0,80 con le famiglie, ogni anno 2021-2024 positivo, t da 3, t robusto, settimane efficaci, V simmetrica senza le bocciate). In più: correlazione con F5 e G1, Sharpe dopo F5, beta verso Bitcoin,
spese e funding l'anno, senza la settimana migliore. **Promettente solo se** supera l'esame, la correlazione con F5 è sotto 0,3 e regge senza la settimana migliore.

## Conto delle prove
Famiglia: inversione/volume, probabilmente da unire a quella delle prove 24-85 (la sessione principale decide con `asticella.gruppi`): conto +2, N invariato se unita.

## Cosa si consegna
`research/programma7/centonovantaduesima.py`, `RISULTATI_CENTONOVANTADUESIMA.md`, `risultati_centonovantaduesima/` (settimane_A, settimane_B; colonna `netto`), varianti in `research/trials/`. A schermo al massimo 20 righe.

## Riga del registro proposta
`192: IV: l'inversione di una settimana condizionata al volume (idea 188; Llorente, Michaely, Saar e Wang, RFS 2002; Cooper, JF 1999): A inversione a 7 giorni nella metà a volume basso, B continuazione nella metà a volume alto; quinti, pesi di F5; sviluppo fino al 31 dicembre 2024, periodo chiuso dal 2025.`
