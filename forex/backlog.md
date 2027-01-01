# Difetti e cose da fare (forex)
* **Buchi del 2023** nei prezzi (circa il 13% dei minuti): cercare una seconda fonte gratuita per le ore mancanti.
* **Controllo settimanale di parità**: `scripts/parita_aree.py` e `.claude/hooks/prove_indipendenti.py` sono delle altre aree. Il primo non guarda ancora il forex: proposta da portare al custode quando ci sarà una prova finita.
* **Scarto degli ordini e margine degli interessi** sono stime prudenti: si misurano nel paper.
* **Il blocco delle prove indipendenti ferma lo scout anche quando non deve** (1° gennaio 2027: 4 comandi, fra cui la lettura della tabella delle spese). Proposta per il custode: permettere `forex/ricerca/differenze.csv` e `tassi.csv`, che non contengono risultati.
* **Libreria dei prezzi**: `pyarrow` non si installa da sola all'avvio della sessione. Proposta per il custode: aggiungerla a `requirements-ricerca.txt`.
* **Lo sconto per le 48 coppie è troppo duro quando le coppie hanno spese molto diverse** (segnalato dalla prova 15): la dispersione degli Sharpe comprende le perdite sicure delle coppie care. Da allineare a crypto e azioni, che tolgono dal conto della dispersione le serie con il t oltre 3 in valore assoluto. Nessun esito cambia: nessuna coppia ha tutti gli anni in guadagno né il t sopra 3. Si corregge in `ricerca/esame.py` a prove ferme.
