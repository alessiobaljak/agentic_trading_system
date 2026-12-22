# Secondo conto demo: stato del giro

Giro del **2026-12-22** alle 15:32:39 di New York (27.3 minuti alla chiusura). Scritto da `python3 -m stock.demo2.esegui`.

| strategia | simbolo | peso | quote tenute | valore della parte | capitale iniziale |
|---|---|---|---|---|---|
| 20-vigilia | SPY | 1 | 27.3590 | 9,955.54 | 10,000.00 |
| 50-VIX9D | SPY | 1 | 27.3590 | 9,955.54 | 10,000.00 |
| 56-incertezza | SPY | 1 | 27.3590 | 9,955.54 | 10,000.00 |
| 88-IEF-fine-mese | IEF | 0 | 0.0000 | 10,000.00 | 10,000.00 |
| 96-volatilità | SPY | 0 | 0.0000 | 10,000.00 | 10,000.00 |

* **SPY**: voluta 82.0771, prima 41.0379, ordine buy 41.0392 (stato: **filled**), prezzo di riferimento 727.8250, eseguito 727.8800.
* **IEF**: voluta 0, prima 0, ordine nessuno (stato: **nessun ordine: posizione gia' giusta**), prezzo di riferimento 90.7450, eseguito -.
* Valore del conto: 99870.72 USD (ogni parte parte da 10,000 $ e tiene il suo simbolo a leva 2: fino a 2 volte il suo valore; il prestito e' virtuale, al 6.75% l'anno, gia' tolto dai contanti delle parti; il resto del conto non si usa).

Note:
* 20: dentro la finestra 2026-12-18 -> 2027-01-04 (la regola entrava il 2026-12-17, prima della partenza: entrata alla prima chiusura possibile)
* 50: segnale del 2026-12-21 = 1 (VIX9D 14.83, VIX 17.00)
* 56: peso 1 (decisione del 2026-12-18, DZ4 -0.55)
* 88: fuori; prossima finestra 2026-12-28 -> 2026-12-31
* 96: peso 0 (decisione del 2026-12-18: volatilità 0.0190, soglia 0.0103, stati (1, 1))
* prestito virtuale: conto degli interessi dal 2026-12-22
