# Prova 18: la fabbrica dei segnali fra azioni (regole scritte prima del calcolo, 12 dicembre 2026)

## Perché
Il proprietario, 12 dicembre 2026: «non sto cercando strategie da 7% annuo [...] le strategie ed idee provate devono essere centinaia,
migliaia se serve per trovare quella giusta». Invece di una prova a mano per idea, una griglia **fissata qui, prima di ogni calcolo**, di
segnali fra azioni (comprate le migliori, vendute le peggiori, in pari). Ogni cella della griglia è una variante registrata. Le protezioni
contro la fortuna: (1) la griglia intera è scritta qui e non si allarga dopo aver visto i risultati (un'aggiunta è una prova nuova);
(2) ogni famiglia è contata; (3) le vincitrici passano da backtest-auditor e poi dal periodo chiuso, una volta sola ciascuna.

## Dati
`dati_comuni.universo_mensile(500)` e `giornalieri_universo(500)` (Alpaca, aggiustati, 2016-2024, con le uscite dalla borsa), SPY da
`barre_alpaca("SPY","1Day",...)`. Periodo chiuso: `vault.py`. Un titolo entra nel calcolo del giorno t solo se è nell'universo del mese
di t e ha almeno 63 giorni di prezzi prima di t.

## Le famiglie e i segnali (tutti calcolati solo con dati fino alla chiusura del giorno t, compresa)
Notazione: r(t) = chiusura(t)/chiusura(t−1) − 1; n(t) = apertura(t)/chiusura(t−1) − 1 (notte); g(t) = chiusura(t)/apertura(t) − 1
(giorno); V = volume × prezzo medio (dollari). Le finestre K sono in giorni di borsa.
1. **Rimbalzo**: −(somma di r su K), K ∈ {1, 2, 3, 5, 10}.
2. **Tendenza**: somma di r da t−K a t−S (salta gli ultimi S), (K, S) ∈ {(21,0), (63,0), (126,21), (252,21)}.
3. **Notte e giorno**: media di n su K, −media di g su K, (media n − media g) su K, K ∈ {5, 21, 63, 252}.
4. **Volatilità bassa**: −deviazione standard di r su K, K ∈ {21, 63}.
5. **Lotteria**: −massimo di r su K, K ∈ {21, 63}.
6. **Asimmetria**: −asimmetria di r su K, K ∈ {63, 252}.
7. **Volume insolito**: V(t) / media di V su 63 giorni, con il segno di r(t) (positivo se r(t) > 0), K = 1; e la stessa cosa con la
   media di V su 5 giorni al numeratore.
8. **Salto della notte**: −n(t) (rimbalzo del salto d'apertura) e +n(t) (continuazione), solo il giorno t.
9. **Distanza dal massimo**: chiusura(t) / massimo delle chiusure su K, K ∈ {63, 252}.
10. **Stagione**: media di r nello stesso mese di calendario degli anni prima (almeno 2 anni), e media di r nello stesso giorno della
    settimana sulle ultime 52 settimane.
11. **Beta basso**: −beta di r verso lo SPY su 252 giorni.
12. **Combinazione semplice**: media dei punteggi in classifica (0-1) di rimbalzo K=5, tendenza (252,21) e volatilità bassa K=63.

Sono 43 segnali in 12 famiglie.

## Come si opera (uguale per tutti i segnali)
* Al giorno t, i titoli ammessi si mettono in classifica per segnale. **Quota**: comprati il 10% più alto, venduti allo scoperto il 10%
  più basso, pesi uguali, metà capitale per lato (lordo 100%, senza leva).
* **Tenuta H** ∈ {1, 5, 21} giorni di borsa, con portafogli sovrapposti (1/H del capitale si rinnova ogni giorno) — schema di Jegadeesh e
  Titman. Entrata all'asta di chiusura del giorno t (il segnale usa la chiusura di t: si dichiara che in realtà va usato il prezzo delle
  15:50; differenza ignorata in questa prova, scritta come limite), uscita all'asta di chiusura del giorno t+H.
* **Costi**: 0,02% per lato sulle 100 azioni più scambiate del mese, 0,05% sulle altre, sul valore cambiato; tassa SEC 0,00206% sulle
  vendite; prestito del lato venduto 3% l'anno. Titoli che escono dalla borsa durante la tenuta: ultima chiusura disponibile.
* Varianti: 43 segnali × 3 tenute = **129 varianti**, tutte registrate in `varianti.csv` (anche quelle che falliscono).

## L'esame (per ogni variante)
`ricerca/prova_001/esame.py` (dal 12 dicembre: battere lo SPY con probabilità almeno 0,80), più:
* **conto delle prove**: la probabilità che non sia fortuna si calcola anche con lo sconto per il numero di prove, contando N = 129
  varianti in 12 famiglie (metodo di `research/programma6/asticella.py`, con la dispersione V delle 129 varianti); una variante è
  «candidata» solo se passa **con** lo sconto, ogni anno positivo, t robusto almeno 3, beta fra −0,3 e +0,3, e batte lo SPY con
  probabilità 0,80;
* accanto, per capire: lo Sharpe senza costi, il costo medio al giorno, la correlazione con le altre candidate.

## Cosa si consegna
`RISULTATI.md` con: la tabella delle 129 varianti ordinate per Sharpe netto (Sharpe, rendimento, t robusto, anni negativi, beta, costo
al giorno), le candidate (se ce ne sono), la distribuzione degli Sharpe (per vedere quanto ci si aspetta dal caso), le prime 10.
Le candidate vanno a backtest-auditor; poi il periodo chiuso (regola di base di `stock/VAULT.md`), una volta sola ciascuna.

## Dopo questa prova
Se la griglia regge tecnicamente, la stessa fabbrica si usa per le prossime griglie (in giornata con i minuti, a eventi), ognuna scritta
prima in un file suo.
