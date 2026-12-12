# Prova 23: i riacquisti con i dati puliti, risultati (12 dicembre 2026)

## Riepilogo
**Non promettente.** Con i dati puliti il segnale dei riacquisti sparisce: la variante principale fa Sharpe 0,39 (la 22: 0,97), t robusto 1,23 (soglia 3), tre anni negativi (2018, 2023, 2024),
probabilità con sconto (N = 111) 0,03. Nessuna candidata, con nessuno dei conti (ufficiale, per famiglie, con N = 3). I due controlli vanno nella stessa direzione e sono peggiori (Sharpe 0,28 e −0,04).
Ricostruita con il codice della 22 e lo stesso pannello, la principale rifà esattamente i numeri della 22 (Sharpe 0,966, t 3,05): quello che pesa è il solo denominatore (b). Non giudico la credibilità.
Parte (a) **non eseguita: file bloccato** (403 per 5 tentativi). Prova secca prima del lancio vero, in una cartella di lavoro (`P23_PROVA_SECCA`): stessi numeri, `risultati.json` identico.

## La prova come è scritta e scala di tempo
`REGOLE.md` (commit 30478d1): segnale = riacquisti degli ultimi 4 trimestri / capitalizzazione, 10% per lato (50 azioni) in pari, tenuta 63 giorni; controlli tenuta 21 e lato corto = SPY.
Cambi dei dati: (a) società uscite (non eseguita), (b) capitalizzazione = azioni di copertina × chiusura **non aggiustata** al deposito, poi mossa dalla chiusura aggiustata **solo per frazionamenti**,
(c) solo dati pubblici (controllo). Scala di tempo: giorni di borsa, entrata e uscita alla chiusura, portafogli sovrapposti, guadagno dal giorno dopo. Dati fino al 31/12/2024 (periodo chiuso mai toccato;
`vault.controlla_serie` su pannello, prezzi non aggiustati e serie). Chiusure delle ambiguità: `VERIFICA.md`.

## Implementazione
`stock/ricerca/prova_023/prova.py` (nuovo, riusa senza modificarli `prova_022/segnali22.py`, `prova_022/prova.py` per `simula_variante`, `prova_018/{fabbrica,conto,prova}.py`, `prova_001/esame.py`),
`griglia.py` e `REGOLE.md` (regole), `VERIFICA.md`. Lancio: `python3 -m stock.ricerca.prova_023.prova`. Seme 18. Commit del registro: testa del repository al lancio + «regole 30478d1; codice non committato».

## Varianti provate
3 (tutte calcolate, 0 fallite), 1 famiglia. Registro: `stock/ricerca/prova_023/varianti.csv` (3 righe + 1 riga «DIAGNOSTICA» che **non è una variante** e non conta nel numero: la principale con la capitalizzazione della 22).
Conto ufficiale: N = 111, V dei 111 Sharpe (108 della 22 + 3), soglia dello Sharpe annuo di confronto 0,99; non ufficiale N = 3 (V dei 3), soglia 0,19.

## Risultati (2016-2024; giorni = giorni di borsa con portafoglio pieno)
| variante | giorni | netto l'anno (composto) | discesa più grande | Sharpe | Sharpe senza costi | t robusto | costo medio (punti base al giorno) | beta | prob. con sconto N=111 / per famiglie / N=3 | batte SPY (prob.) |
|---|---|---|---|---|---|---|---|---|---|---|
| principale: tenuta 63, in pari | 2138 (dal 5/7/2016) | 2,4% | −11,3% | 0,39 | 0,63 | 1,23 | 0,66 | +0,04 | 0,03 / 0,25 / 0,74 | 0,06 |
| controllo: tenuta 21, in pari | 2180 (dal 4/5/2016) | 1,7% | −10,6% | 0,28 | 0,53 | 0,89 | 0,71 | +0,05 | 0,01 / 0,15 / 0,61 | 0,03 |
| controllo: tenuta 63, corto = SPY | 2138 | −0,4% | −14,9% | −0,04 | 0,21 | −0,11 | 0,64 | +0,07 | 0,00 / 0,03 / 0,25 | 0,00 |

Rendimento di ogni anno (somma dei rendimenti giornalieri, principale): 2016 +19,9%, 2017 +1,0%, 2018 −1,6%, 2019 +5,5%, 2020 +0,1%, 2021 +7,3%, 2022 +3,5%, 2023 −1,1%, 2024 −2,4%.
Sharpe dello SPY sugli stessi giorni 0,87. Esposizione media 1,02 del capitale, scambio medio 1,2% del capitale al giorno. Giorni senza posizione dopo l'avvio: 0 (2201 giorni con almeno 50 titoli con segnale; prima del primo segnale non si opera).
Famiglie: in 111 serie (108 della 22 + 3) i gruppi sono 12; le 3 nuove stanno nel gruppo 0 (15 serie, Sharpe del gruppo 0,24), insieme a varianti delle azioni in circolazione della 22.
Candidata (principale): **no**, motivi: anni non positivi 2018, 2023, 2024; t robusto 1,23 sotto 3; probabilità con sconto 0,03 sotto 0,80; probabilità di battere lo SPY 0,06.
Chiudere l'ambiguità sulla V (111 o 3) **non cambia l'esito**: con N = 3 la principale ha 0,74 ma ha comunque tre anni negativi e t 1,23.

## Variante migliore e sensibilità
Migliore = la principale (Sharpe 0,39). Vicine: tenuta 21 (0,28) e corto SPY (−0,04): stesso segno solo per i primi due, grandezza molto più bassa della 22 (principale 0,97; corto SPY 0,45).

## Effetto di ogni cambio dei dati da solo (variante principale)
* **(a)**: non eseguita, effetto nullo. Quota di righe prezzo-giorno con CIK **prima = dopo = 93,1%** (1.300 simboli con dati SEC su 1.472; i 172 senza CIK = 6,9% delle righe, come nelle regole); quota di azioni-giorno ammesse con dati SEC prima = dopo = 95,4% (misura della 22). Simboli abbinati: 0 su 172.
* **(b)**: da solo (stesso pannello, stessi CIK): Sharpe 0,966 (t 3,05; +5,0% l'anno; discesa −6,0%; nessun anno negativo) → 0,388 (t 1,23; +2,4%; −11,3%; 3 anni negativi). Spiega tutto il cambiamento. I due segnali hanno correlazione di rango media giornaliera 0,93 sulle celle in comune
  ma la capitalizzazione nuova è lontana da quella vecchia: rapporto nuova/vecchia 5° percentile 0,23, mediana 1,06, 95° percentile 2,19; 208.392 celle su 1,1 milioni (circa 19%) hanno rapporto oltre 2 o sotto 0,5 (titoli con frazionamenti e dividendi: prezzo aggiustato dei dividendi e dei frazionamenti futuri moltiplicato per azioni non rettificate). Controllo a mano: AAPL, capitalizzazione nuova 557 miliardi il 1/3/2016 (100,53 dollari), 2.295 miliardi il 1/9/2020, valori giusti.
  Lettura (ipotesi, non provata qui): nella 22 i titoli con frazionamenti futuri avevano capitalizzazione troppo piccola e quindi segnale alto, e sono anche quelli che sono saliti.
* **(c)**: nessun cambio di numeri, solo controllo. Asserto su **tutte** le celle con segnale: **1.099.752 celle** controllate (e 1.915.414 celle di capitalizzazione): nessun deposito con data > t−1, prezzo della capitalizzazione di un giorno ≤ deposito. Passato senza errori.

## Anomalie e possibili errori di motore o dati
* Nessun errore di motore o di caricatore trovato; il motore della 18 e il codice della 22 ricostruiscono la 22 al decimale (Sharpe 0,9661, t 3,0509).
* Documenti delle azioni: 46.514 depositi; 15.315 (33%) con deposito prima del primo giorno del pannello (4/1/2016) e quindi senza prezzo per la capitalizzazione (non valgono: i depositi 2016 li sostituiscono); 348 senza chiusura quel giorno; nessuno con prezzo più vecchio di 10 giorni; 30.851 eventi usati. 47 depositi con più valori diversi lo stesso giorno (vale il più grande: classi di azioni, limite dichiarato). Celle con segnale perse rispetto alla 22: 15.025 (1,4%); nuove: 0.
* Il sito della SEC (`www.sec.gov`) dà 403 con la pagina «Undeclared Automated Tool» (non quella di frequenza), 5 tentativi fra le 14:04 e le 14:08 UTC; `data.sec.gov` non è stato necessario di nuovo (nessun CIK nuovo scaricato).
* Il nome del titolo usato dalle regole di (a) conterrebbe parole come «Common Stock» che la lista di parole da togliere non prevede: l'uguaglianza esatta avrebbe abbinato pochi simboli. Non verificato (file bloccato).

## Varianti non previste che proporrei (non eseguite)
1. Riprovare (a) quando www.sec.gov risponde, con i CIK delle società uscite (6,9% delle righe), solo se si vuole chiudere la parte mancante; con un effetto di (b) così grande è poco probabile che cambi il giudizio.
2. Capitalizzazione dal numero di azioni **ricostruito a ogni trimestre** (anche dalle ultime 8 copertine) e uso della capitalizzazione vera di fine mese di un'altra fonte: non provato, la fonte non è in casa.
3. Nessuna variante di tenuta o quota: sarebbe cercare dentro un risultato negativo.

## Domande aperte
1. L'effetto del denominatore è dovuto ai frazionamenti futuri (ipotesi): si vuole una prova di sola diagnostica che tolga dal segnale della 22 i titoli con un frazionamento dopo t? (non eseguita; servirebbe una regola scritta prima).
2. Il revisore dovrebbe guardare se la prova 22, con 108 varianti e il risultato dovuto a un denominatore con prezzi del futuro, vada marcata nel registro come difetto di dati e non come segnale debole.
3. Parte (a): si ritenta quando la SEC risponde, o si chiude con 6,9% delle righe senza CIK? (nessun'altra fonte è stata cercata, come da regole).

## Letture delle regole che ho dovuto scegliere (dettaglio in VERIFICA.md)
V dello sconto ufficiale = 111 Sharpe; famiglie su 108 serie della 22 + 3; prezzo al deposito = ultima chiusura del pannello ≤ deposito (max 10 giorni); controllo t−1 = giorno di calendario, su tutte le celle;
stesso giorno di deposito → valore più grande; diagnostica del vecchio denominatore registrata ma non contata; il campo commit è la testa del repository al lancio; l'anno 2016 conta per la parte in cui c'è la serie.
