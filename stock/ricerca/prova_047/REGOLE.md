# Prova 47: miscela dei segnali scelti solo sul passato, tenuta in avanti (regole scritte prima del calcolo, 14 dicembre 2026)

## Perché
La prova 46 ha mostrato che nessun segnale da solo regge nel 2016-2024. Ma molti segnali deboli e poco legati fra loro, messi insieme,
possono avere uno Sharpe più alto di ciascuno (Green, Hand e Zhang 2017; Gu, Kelly e Xiu 2020; Chen e Zimmermann mostrano miscele
sopra 1 nel campione originale). La miscela si sceglie **solo con dati fino al 2015** e si tiene ferma nel 2016-2024: è un vero
avanti, non una scelta fatta guardando il risultato.

## Dato
Lo stesso della prova 46 (`openassetpricing` release 2026.10, portafogli `LS`, rendimenti mensili), versioni **V-A `ex_nyse_p20_me`**
e **V-B `deciles_vw`** (V-C non si usa). 2025 tagliato con `vault.taglia`. SPY mensile da Yahoo.

## Le miscele (5 per versione, 10 in tutto)
Periodo di scelta: **gennaio 1995 - dicembre 2015** (si usa solo questo per scegliere segnali, segni e pesi). Si usano solo segnali
con almeno 180 mesi validi nel periodo di scelta e il segno dello studio (rendimento medio positivo come pubblicato).
* M1: tutti i segnali ammessi, pesi uguali.
* M2: i 20 segnali con t robusto più alto nel periodo di scelta, pesi uguali.
* M3: i 50 segnali con t robusto più alto nel periodo di scelta, pesi uguali.
* M4: tutti i segnali ammessi, pesi inversi alla volatilità del periodo di scelta (fissi).
* M5: tutti i segnali ammessi, pesi uguali, ma ognuno acceso solo se il suo rendimento medio dei 36 mesi precedenti è positivo
  (decisione a fine mese t−1, nessuno sguardo nel futuro; aggiornata ogni mese anche nel 2016-2024).
Ogni miscela si riscala alla volatilità annua del 10% con la volatilità del **periodo di scelta** (fissa, non ricalcolata).
Un segnale che manca in un mese esce dalla media di quel mese (pesi rinormalizzati fra i presenti).

## Costi
0,30% al mese sul lungo meno corto di ogni segnale, come nella prova 46, applicato alla miscela in proporzione ai pesi prima della
riscalatura (cioè la miscela paga il costo dei segnali che contiene); accanto 0 e 0,60%. [La miscela incrocia ordini fra segnali e
in pratica costa meno: lo si misura solo in fase 2.]

## Esame (sul 2016-2024, 108 mesi), uguale alla prova 46
t robusto da 3 (6 ritardi mensili); probabilità che non sia fortuna almeno 0,80 con sconto N = 10 (le miscele) + 636 (la famiglia
della prova 46), dispersione dagli Sharpe delle 10 miscele e delle serie della prova 46 come lì; ogni anno solare positivo; batte lo
SPY con probabilità almeno 0,80. Accanto, senza giudicare: 2008-2015 (dentro il periodo di scelta, quindi non è una prova).
Chi passa: fase 2 (ricostruzione sui dati nostri con costi veri, regole a parte), backtest-auditor, periodo chiuso.

## Prodotti
`RISULTATI.md`, `varianti.csv` (10 righe), `pesi.csv` (segnali e pesi di ogni miscela, decisi sul 1995-2015), test `test_prova047_*.py`.
