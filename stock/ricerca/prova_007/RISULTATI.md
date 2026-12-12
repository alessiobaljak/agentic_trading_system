# Prova 7: risultati (12 dicembre 2026)

## Riepilogo
**Non passa.** Nessuna delle 3 varianti (costi scritti nelle regole) supera l'esame; con la lettura leggera dei costi (solo controllo) nemmeno.
Il lato corto sulle quotazioni nuove, coperto con SPY, perde con i costi pieni nelle varianti 1 e 2 e rende +6,1% l'anno nella 3 (t robusto 0,84,
6 anni non positivi su 9). Beta vicino a zero in tutte (copertura riuscita). Non giudico la credibilità.

## La prova come è scritta e scala di tempo
Regole: `stock/ricerca/prova_007/REGOLE.md` (corto la nuova quotata, lungo SPY dello stesso valore, 1/20 + 1/20 per posizione, al massimo 20;
costi 0,10% per lato nei primi 30 giorni poi 0,05%, SPY 0,02%, tassa SEC, prestito 10% l'anno). Tre varianti: (1) entrata alla chiusura del
giorno 21, uscita alla chiusura del giorno 250; (2) giorno 120 → giorno 130; (3) apertura del giorno 2 → chiusura del giorno 21.
Scala di tempo: giornaliera (barre giornaliere di Alpaca, fino al 31 dicembre 2024). Scelte e ambiguità: `VERIFICA.md` (scritto prima del calcolo).

## Implementazione
`stock/ricerca/prova_007/prova.py` (commit di partenza 02ab67d, file non ancora committati dalla sessione principale), esame di
`stock/ricerca/prova_001/esame.py`. Dati: elenco titoli, barre mensili e giornaliere dal caricatore comune; barre giornaliere dei 2.344 candidati in
`stock/ricerca/dati/prova007_giornalieri_candidati.csv.gz`; barre non aggiustate del primo giorno in `dati/alpaca_*_raw.csv.gz`.
Titoli candidati (NYSE/Nasdaq, nome senza le parole escluse, primo mese di barra feb 2016-giu 2024): 2.347; dopo chiusura non aggiustata ≥ 5 $ e
valore del primo giorno ≥ 20 milioni: **942 quotazioni** (per anno 2016: 80, 2017: 107, 2018: 122, 2019: 101, 2020: 148, 2021: 250, 2022: 42,
2023: 50, 2024: 42). Elenco in `risultati/quotazioni_prese.csv`.

## Varianti provate
3 varianti × 2 letture dei costi = 6 esecuzioni valide (la lettura «leggera» solo come controllo della VERIFICA 1, non per il verdetto).
Registro: `stock/ricerca/prova_007/varianti.csv` (13 righe: le prime 6 sono la prima esecuzione, interrotta da un errore mio di programma
(`cal.get_loc` su una tabella), corretto e rieseguita; sono rimaste, mai cancellate). Serie giornaliere in `risultati/serie_v*_*.csv`, tutti i numeri
in `risultati/risultati.json`.

## Risultati (costi scritti nelle regole; periodo dal primo giorno di entrata al 31/12/2024)
| Variante | Posizioni | Giorni | Rend. annuo | Sharpe | Discesa max | t robusto | Prob. non fortuna | Beta | Alfa annuo (t) | Costo medio/anno | Anni non positivi |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 (21→250) | 185 | 2223 | −9,6% | −0,37 | −73,1% | −1,07 | 0,12 | −0,05 | −8,7% (−1,00) | 9,6% | 2016, 17, 18, 20, 23, 24 |
| 2 (120→130) | 922 | 2124 | −1,1% | −0,09 | −39,3% | −0,30 | 0,38 | −0,02 | −0,7% (−0,20) | 3,0% | 2016, 18, 22, 23 |
| 3 (2→21) | 858 | 2242 | +6,1% | 0,36 | −62,5% | 0,84 | 0,80 | +0,01 | +6,0% (0,80) | 4,9% | 2016-2020, 2024 |

Giorni in guadagno 50% / 46% / 46%. Costo per posizione (sul capitale): 0,46% / 0,03% / 0,05%. SPY tenuto negli stessi giorni: Sharpe 0,88 / 0,85 / 0,90;
probabilità di battere lo SPY 0,00 / 0,00 / 0,11 (nessuna lo batte). Ultimi 5 anni (2020-2024): rend. −12,6% / −1,5% / +23,0%, Sharpe
−0,39 / −0,12 / 1,14, t robusto −0,88 / −0,29 / 1,97. Anni peggiori: v1 2020 (−52,6%), 2023, 2024, 2018, 2017; v2 2022 (−32,5%), 2016, 2018, 2023, 2019;
v3 2018 (−18,4%), 2016, 2020, 2017, 2019 (la v3 vince solo 2021-2023: +36%, +72%, +26%). Posizioni aperte in media 18,7 / 4,3 / 7,7.
Con 10 famiglie (non ufficiale, VERIFICA 12): probabilità 0,00 / 0,03 / 0,23.
Controllo con costi leggeri (non per il verdetto): rend. −2,9% / +0,8% / +9,3%, Sharpe −0,11 / 0,07 / 0,55, t robusto −0,32 / 0,23 / 1,28: l'esito non cambia.
Motivi di bocciatura (costi scritti): v1 netto negativo, anni non positivi, t e probabilità sotto soglia; v2 netto negativo, 4 anni non positivi, t sotto 3;
v3 6 anni non positivi, t 0,84 sotto 3, Sharpe sotto lo SPY.

## Variante migliore e sua sensibilità
La 3 (entrata all'apertura del giorno 2, uscita al 21), ma non passa. Sensibilità: con costi leggeri +9,3%, t 1,28, ancora cinque anni negativi; la v1 e la v2
(più tardi nella vita del titolo) non mostrano il vantaggio del corto: l'effetto, se c'è, è nelle prime 4 settimane e solo negli anni 2021-2023.

## Anomalie e possibili errori di motore o dati
* **Cambi di simbolo e rinominazioni** non si distinguono: per esempio AABA (Altaba, ex Yahoo) compare come «quotazione nuova» il 19 giugno 2017.
  Quanti altri non lo so (non verificati uno per uno).
* **Salti oltre il 40% in un giorno: 1.002** nelle serie dei 942 titoli (normale per quotate nuove e piccole; guardati, non tolti).
  Aperture a zero: 0.
* **Barre «raw» e «all»**: il filtro del prezzo usa la barra non aggiustata del primo giorno; il resto usa le aggiustate.
* **Elenco di oggi**: borsa, nome, `vendibile_scoperto` e `facile_prestito` sono di oggi, non del passato; fra i 942 titoli presi il 65,6% è oggi vendibile
  allo scoperto e facile da prendere in prestito (833 attivi, 109 non più attivi). Solo informativo (la prova non passa).
* **Limite di 20 posizioni**: nella v1 (229 giorni di tenuta) è la regola che decide: 185 posizioni accettate su 942.
* Nessun errore di motore o di caricatore trovato.

## Varianti non previste che proporrei (non eseguite)
* Tenere solo le quotazioni «facili» (prestito oggi facile, o prestito costoso diverso per le prime 4 settimane): il prestito reale delle nuove quotate è
  spesso ben oltre il 10%; ipotesi del 10% da misurare con il demo.
* Escludere i cambi di simbolo e gli spin-off con un elenco a mano.
* La v3 solo negli anni di mercato rialzista per le quotazioni: sarebbe una scelta sul passato, da non fare senza un perché scritto prima.

## Domande aperte
* Le regole hanno due serie di costi (calcolo esatto: 0,10%/0,05%, prestito 10%; sezione dei costi: 0,02%/0,05% con metà alle aste, prestito 3%): ho usato la
  prima (VERIFICA 1) e guardato l'altra come controllo; confermare quale vale.
* Il paragrafo «universo S&P 500, 60 giorni di storia» del modello è stato ignorato (VERIFICA 2): va tolto dalle regole?
* Il confronto con lo SPY: tenuto in tutti i giorni (scelta prudente) o solo nei giorni con posizione?
