# Prova 158: la fine del mese nelle obbligazioni che non sono titoli di Stato, sopra uno SPY intero, regole scritte prima, 23 dicembre 2026

## Perché
La 153 (nel paper) funziona perché i fondi che seguono un indice devono comprare a fine mese. Lo stesso obbligo vale per gli indici di obbligazioni societarie, comunali, dei mutui, legate all'inflazione e per i titoli
privilegiati. La lezione della 153 è che «una fonte sola è troppo piccola, servono più fonti simili». Studi: per le società, un articolo del *Journal of Financial and Quantitative Analysis* (2024) trova un ciclo dei
rendimenti attorno all'ultima seduta del mese (autori e titolo da ricontrollare prima del calcolo); per comunali e privilegiati non abbiamo trovato studi: lì è un'idea nostra.
**Cercato** (LQD, comunali, TIPS, privilegiati, fine mese): 88, 45, 2, 115, 153 solo su azioni e titoli di Stato; HYG solo come segnale (42). Famiglia «fine mese delle obbligazioni» (con 88 e 153).
Nessun rendimento guardato. **Limite**: la finestra è la stessa della 153 e di notte la leva massima è 2: non si sommano, si possono solo dividere. Stima nostra: 0,5-1 punto l'anno in più della 153 se regge,
probabilità 0,25; guadagno atteso circa 0,15.

## Dati
Yahoo, prezzi aggiustati: LQD, MUB, MBB, TIP, PFF (tutti prima del 2008), IEF, SPY; controllo con Alpaca 2016-2024 (trappola 48: dividendi, che questi fondi staccano il primo giorno del mese, fuori dalla finestra:
verificarlo). Scambiato mediano 2016-2024 (Alpaca, controllato): MUB, MBB, TIP e PFF oltre 100 milioni di dollari al giorno; LQD da controllare nello scarico. Contanti `ricerca/contanti.py`; tutto tagliato al
31/12/2024 prima di salvare.

## Regola e varianti (6)
SPY sempre al 100%. Alla chiusura di T−3 (T0 = ultima seduta del mese) si aggiunge il paniere a debito, alla chiusura di T0 si toglie.
| V | Nella finestra |
|---|---|
| V1 (**fissata ora**) | 100% del conto diviso in parti uguali fra LQD, MUB, MBB, TIP, PFF |
| V2 | 50% IEF più 50% il paniere di V1 |
| V3 | solo LQD, 100% |
| V4 | solo MUB, 100% |
| V5 | solo PFF, 100% |
| V6 | controllo: come V1 con la finestra spostata di 10 sedute dopo |

## Costi
0,02% per lato; tassa SEC; debito 6,75% su 360 sul saldo di regolamento (T+1, trappola 54), giorni di calendario.

## Periodo, esame, lettura, consegne
* Sviluppo 2016-2024; accanto 2008-2015 separato; niente dal 2025. Esame con `contanti=`; accanto il criterio del proprietario (discesa con tolleranza 1e-9) e il confronto con la V1 della 153 sugli stessi giorni.
* **La domanda vera**: il paniere è solo IEF con un altro nome? Si riporta il suo rendimento nella finestra meno beta × IEF (beta sulle 252 sedute precedenti, finestre escluse), per anno.
* **Caso**: tutti i calendari spostati possibili e 1.000 con finestre di 3 sedute prese a caso in ogni mese; quante volte la lettura intera passa lo stesso.
* **Lettura fissata ora**: interessante solo se V1 passa il criterio, la parte aggiunta è positiva anche nel 2008-2015, il rendimento al netto di IEF è positivo al netto di costi e debito, sta sopra il 95° percentile
  dei calendari a caso e V6 non guadagna. Allora si valuta solo come divisione della finestra della 153 (la 153 non si tocca).
* Consegne: `prova.py`, `varianti.csv`, `risultati/`, `RISULTATI.md`, `VERIFICA.md`, `AMBIGUITA.md` (chiuse prima del calcolo).
