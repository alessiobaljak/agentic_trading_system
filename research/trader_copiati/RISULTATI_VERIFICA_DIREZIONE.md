# Risultati della prova 175: la copia dei trader di Hyperliquid, bravura o solo direzione?

### Riepilogo
Tutti e tre i gruppi sono **bocciati**. Contro A (metà Bitcoin, metà Ether) la parte che non è direzione è negativa in tutti e tre
(da -11% a -13%, t da -1,1 a -1,2). Contro B (media uguale delle monete copiate) è circa zero (da -2,4% a +1,8%, t da -0,16 a +0,16).
Il conto copiato si spiega con la scommessa sul ribasso.

### La prova come è scritta e scala di tempo
Regole: `research/trader_copiati/VERIFICA_DIREZIONE.md` (commit e1500132, 6 dicembre 2026, prima di ogni calcolo). Passa un gruppo se,
contro A e contro B, la somma della parte che non è direzione è positiva e il t robusto (Newey-West, 6 ritardi) è sopra 2. Scala: giri da 4 ore.

### Implementazione
`research/trader_copiati/verifica_direzione.py` (usa `giri`, `tratti`, `scarica_giorni` di `conto_hyperliquid.py`, non modificato).
Commit di partenza al lancio: eff678ff (il modulo non è ancora committato). Dati: `hyperliquid/` e prezzi orari di Binance con i caricatori del conto.

### Varianti provate
3 (i tre gruppi, nessuna altra variante): `migliori`, `uguale`, `balene`. Registro: `research/trials/verifica_direzione.csv`.

### Risultati (somme semplici dei rendimenti per giro; rendimento = composto)
| gruppo | giri | dal | copia | A | B | non-direzione vs A (somma, t) | non-direzione vs B (somma, t) | esito |
|---|---|---|---|---|---|---|---|---|
| migliori del mese | 230 | 2026-11-02 01:00 | +45,7% | +65,9% | +48,8% | -11,0%, t -1,12 | -2,4%, t -0,16 | bocciato |
| migliori, esposizione uguale | 205 | 2026-11-05 13:00 | +32,6% | +52,1% | +30,9% | -12,0%, t -1,21 | +1,8%, t +0,16 | bocciato |
| balene | 205 | 2026-11-05 13:00 | +82,9% | +113,2% | +82,4% | -13,4%, t -1,15 | +1,4%, t +0,10 | bocciato |

Per informazione: correlazione fra copia e A per giro 0,96 / 0,95 / 0,95; comprato meno venduto medio -1,56 / -1,27 / -1,83.
Giri in cui il mercato sale (101 / 88 / 88): la copia perde in somma -141,9% / -108,3% / -140,6% (A: -119,0% / -88,0% / -119,8%);
nei giri in cui scende guadagna +186,9% / +141,5% / +208,9% (A: +175,1% / +133,2% / +201,5%). Serie per giro in `risultati_verifica_direzione/`.

### Variante migliore e sensibilità
Non applicabile (nessuna variante da scegliere). Il segno della parte contro B cambia fra i gruppi ed è dentro il rumore.

### Anomalie e possibili errori di motore o dati
Nessuna rilevata. Il controllo dei dati (`buchi_archivio`) segnala 3 monete con giorni mancanti, non riempiti (già nel file del controllo). I numeri
della copia coincidono con `HYPERLIQUID_CONTO.md` (+45,69%, +32,57%, +82,85%).

### Varianti non previste che proporrei (non eseguite)
Nessuna.

### Letture delle regole che ho dovuto scegliere
1. «Somma» = somma semplice dei rendimenti netti per giro (copia meno confronto); il t è sulla media di quella serie (stesso t della somma).
2. Il rendimento del giro è quello netto del conto (prezzo meno spese meno funding), uguale per copia, A e B.
3. Newey-West con pesi di Bartlett, 6 ritardi, senza correzione per campioni piccoli.
4. B: k = monete nei pesi della copia con un perpetuo di Binance; se la copia è in cassa il confronto è vuoto. Tutte le serie sono tagliate all'ultimo giro con prezzi per tutti e tre.
5. «Giri in cui il mercato (A) sale»: ho letto «il mercato sale» (A/n > 0, con n la posizione netta), non «A guadagna»; calcolato dai file per giro (`giri_mercato_sale.json`).
6. Il rendimento dei confronti nella tabella è composto; il giudizio usa le somme.

### Testo per il proprietario
No: la copia non è bravura, è solo la scommessa sul ribasso. I trader copiati erano molto più «venduti» che «comprati» e il mercato è sceso. Se si vende
semplicemente Bitcoin ed Ether con la stessa esposizione, si guadagna di più (+66% contro +46%, +52% contro +33%, +113% contro +83%). Se si vende una
media delle stesse monete, si guadagna quasi uguale. Quando il mercato sale, la copia perde più della semplice vendita. Tutti e tre i gruppi sono bocciati,
niente paper; restano solo come informazione nel conto a tavolino.

### Riga 175 del registro (proposta)
175 | La copia dei trader di Hyperliquid, bravura o solo direzione | 3 gruppi, 3 varianti | BOCCIATA: contro A somma non-direzione -11% / -12% / -13% (t da -1,1 a -1,2), contro B da -2,4% a +1,8% (|t| ≤ 0,16): il guadagno è la direzione (venduto in un mese di ribasso) | niente paper | `research/trader_copiati/RISULTATI_VERIFICA_DIREZIONE.md`

### Domande aperte
Nessuna.
