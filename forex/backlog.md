# Difetti e cose da fare (forex)
* **Buchi del 2023** nei prezzi (circa il 13% dei minuti): cercare una seconda fonte gratuita per le ore mancanti.
* **Controllo settimanale di parità**: `scripts/parita_aree.py` e `.claude/hooks/prove_indipendenti.py` sono delle altre aree. Il primo non guarda ancora il forex: proposta da portare al custode quando ci sarà una prova finita.
* **Scarto degli ordini e margine degli interessi** sono stime prudenti: si misurano nel paper.
* **Il blocco delle prove indipendenti ferma lo scout anche quando non deve** (1° gennaio 2027: 4 comandi, fra cui la lettura della tabella delle spese). Proposta per il custode: permettere `forex/ricerca/differenze.csv` e `tassi.csv`, che non contengono risultati.
* **Libreria dei prezzi**: `pyarrow` non si installa da sola all'avvio della sessione. Proposta per il custode: aggiungerla a `requirements-ricerca.txt`.
* ~~Lo sconto per le 48 coppie era troppo duro quando le coppie hanno spese molto diverse~~: corretto in `ricerca/esame.py` il 1° gennaio 2027, come crypto e azioni. Nessun esito cambia: nessuna coppia ha tutti gli anni in guadagno né il t sopra 3. La prova 18 era già partita: la sua probabilità può venire dal conto di prima.
* **Il blocco delle prove indipendenti** (1° gennaio 2027, secondo caso): ferma lo scout anche quando filtra l'elenco dei doppioni con un altro comando dietro. Non blocca il lavoro.
* **Dalla revisione degli strumenti (1° gennaio 2027), non ancora fatto**: il 73% dei minuti mancanti del 2023 di euro-dollaro si ricostruisce da altre due coppie con un errore entro 0,6 punti base: riempire i buchi così per le coppie che decidono. Lira e fiorino (ottobre 2022 - settembre 2023): il tasso che si paga davvero era più alto di quello ufficiale.
* **Domande che si chiudono solo con il paper** (revisore, 1° gennaio 2027): margine sugli interessi e scarto veri dell'intermediario; garanzia minima, e quindi leva possibile su ogni coppia.
* I programmi di controllo delle prove 1-17 leggono `differenze.csv` nella forma vecchia, senza il mese: non copiarli.
