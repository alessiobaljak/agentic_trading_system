# Verifica della prova 211 (12 dicembre 2026)
Nessuna ambiguita' cambia i numeri in modo da fermare la prova. Letture scelte (tutte registrate anche nel rapporto):
1. Funding: come nella 205, per ogni giorno di tenuta il tasso del giorno per il prezzo del perpetuo di quel giorno diviso il prezzo di apertura del lunedi' (quantita' fissa nella settimana). Differenza dalla 97 (somma semplice): piccola, sotto 0,1 punti l'anno.
2. «Media del funding a 8 ore dei 7 giorni prima»: somma giornaliera del pannello diviso 3, media dei 7 giorni lunedi'-7 .. lunedi'-1 (tutti chiusi prima dell'entrata), media di Bitcoin ed Ether; «sopra» = strettamente maggiore di 0,0001.
3. Costi: a pronti 0,0015 per lato; perpetuo `costi_moneta` (0,05% + scarto 0,01% su BTC e ETH); mezzo nozionale per moneta; si paga all'entrata e all'uscita (le due gambe); il riequilibrio settimanale dei pesi 50/50 non costa (come la 97). Spese per capitale = per nozionale / 1,5.
4. Nelle settimane in contanti di B il carry vale 0 e nella miscela la quota 25% resta ferma a 0 (non va a F5).
5. Miscela = 0,75 F5 + 0,25 carry(per capitale), serie F5 = `risultati_centottantaseiesima/settimane_riferimento.csv.gz` tagliata a lunedi' <= 31 dic 2024 - 6; stesse settimane per il carry. Ribilancio senza costo come la 205.
6. Settimane di rialzo/ribasso di Bitcoin: come la 205 (chiusura del giorno lunedi'+6 su chiusura del giorno lunedi'-1).
7. Prova a pronti: prezzi a pronti BTC/ETH presi da `data/spot_1d` solo con il caricatore della 97 (`tabella_pronti`), solo i giorni del pannello di sviluppo.
8. Esame in vigore: come la 205 (`ast.mazzo`, `ast.esame`), nomi «211 A», «211 B», e anche le miscele.

## Blocco trovato al calcolo (12 dicembre 2026)
I file `research/data/spot_1d/BTCUSDT.csv.gz` e `ETHUSDT.csv.gz` NON esistono in questo ambiente (`Path.exists()` falso), anche se
`risultati_trentacinquesima/stato_scarico.json` li segna «ok». Il caricatore della 97 li salta in silenzio e dà prezzi tutti mancanti.
Scaricare e' vietato dal brief: calcolo fermato. Il programma `duecentoundicesima.py` e' pronto; basta rimettere i due file (o dire di scaricarli).
Le due varianti sono registrate come «errore» in `research/trials/duecentoundicesima.csv` (la A al primo tentativo con parametri provvisori e la B).
