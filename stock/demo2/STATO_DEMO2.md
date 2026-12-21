# Secondo conto demo: stato del giro

Giro del **2026-12-21** alle 15:33:06 di New York (26.9 minuti alla chiusura). Scritto da `python3 -m stock.demo2.esegui`.

| strategia | simbolo | peso | quote tenute | valore della parte | capitale iniziale |
|---|---|---|---|---|---|
| 20-vigilia | SPY | 1 | 13.6793 | 10,000.14 | 10,000.00 |
| 50-VIX9D | SPY | 1 | 13.6793 | 10,000.14 | 10,000.00 |
| 56-incertezza | SPY | 1 | 13.6793 | 10,000.14 | 10,000.00 |
| 88-IEF-fine-mese | IEF | 0 | 0.0000 | 10,000.00 | 10,000.00 |
| 96-volatilità | SPY | 0 | 0.0000 | 10,000.00 | 10,000.00 |

* **SPY**: voluta 41.0379, prima 0, ordine buy 41.0379 (stato: **filled**), prezzo di riferimento 731.0300, eseguito 731.0200.
* **IEF**: voluta 0, prima 0, ordine nessuno (stato: **nessun ordine: posizione gia' giusta**), prezzo di riferimento 90.7150, eseguito -.
* Valore del conto: 100000.00 USD (le parti usano al massimo 10,000 $ ciascuna più il loro guadagno; il resto resta in contanti).

Note:
* primo giro: 5 parti da 10,000 $ (conto 100,000.00; il resto non si usa)
* 20: dentro la finestra 2026-12-18 -> 2027-01-04 (la regola entrava il 2026-12-17, prima della partenza: entrata alla prima chiusura possibile)
* 50: segnale del 2026-12-18 = 1 (VIX9D 14.29, VIX 17.39)
* 56: peso 1 (decisione del 2026-12-18, DZ4 -0.55); prese oggi: 2026-12-18=1
* 88: fuori; prossima finestra 2026-12-28 -> 2026-12-31
* 96: peso 0 (decisione del 2026-12-18: volatilità 0.0190, soglia 0.0103, stati (1, 1))
