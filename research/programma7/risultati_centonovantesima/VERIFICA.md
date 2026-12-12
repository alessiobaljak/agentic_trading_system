# Verifica prova 190 (12 dicembre 2026)
Regole committate (0b19e49). Dati presenti; cancello 0 eseguibile senza interpretare. Letture scelte (nessuna cambia l'esito del cancello):
1. Giorni t-90..t-8 inclusi, t = lunedi'; ultima settimana (t-7..t-1) saltata. Mercato m con l'universo del giorno (come la 189).
2. Deviazione standard dei residui della finestra con ddof=1 sui giorni validi (non cambia le liste in modo rilevante).
3. Momento grezzo di confronto: stessa somma sui rendimenti grezzi diviso la loro deviazione standard (stessa costruzione, quinti 20/40, pesi di F5); controllo anche non diviso.
4. B confrontata con grezzo a 30 giorni (la regola dice solo 90 giorni per A: lettura mia).
Nessuna ambiguita' che cambi i numeri: passato al calcolo del cancello 0. Esito: vedi RISULTATI_CENTONOVANTESIMA.md.
