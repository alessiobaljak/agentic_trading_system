# Verifica della prova 207 (modalità verifica, 12 dicembre 2026)

Regole committate (06d5b5b, f4caa14). Dati: pannello di sviluppo; serie F5 (186) e tendenza 184 A esistono. Nessuna ambiguità cambia i numeri in modo decisivo; si procede al calcolo. Letture scelte (tutte fissate prima del calcolo):
1. «90 giorni validi»: tutte e 90 le chiusure fino alla domenica prima sono presenti (serve anche per il massimo a 90 giorni e per la chiusura di 28 giorni prima).
2. Media di Bitcoin: le ultime 100 chiusure comprendono la domenica stessa; R = chiusura della domenica > media.
3. Con R = 0 (o meno di 20 monete ammesse) tutto in contanti e la banda (entra 20%, esce sotto 40%) riparte da zero alla settimana dopo.
4. Ammessa = nell'universo di 100 del lunedì, 90 giorni validi, segnale finito, volatilità a 30 giorni finita e positiva (come pesi_banda); rango percentile come F5.
5. Pesi = inverso della volatilità, somma 100%, tetto 25% a moneta tagliato (il resto resta in contanti, come la 184).
6. Motore: `centosettantaquattresima.conta` (spese a limite con candele a 1 ora, funding vero, quantità ferme); la settimana va dal lunedì al lunedì.
7. Cancello 0 (2): correlazione di rango media per lunedì in mercato fra segnale MF e -S7 (F5), sulle monete ammesse da entrambi; quota = media per lunedì della parte di lista MF nel lato lungo o venduto di F5.
8. Cancello 0 (3): correlazione di Pearson delle serie nette settimanali; se sopra 0,85 la prova si ferma ma i numeri si riportano lo stesso.
9. Sharpe dopo F5 come la 180 (intercetta della regressione su F5 / deviazione dei residui, su 52 settimane); beta su Bitcoin = pendenza del netto sul movimento settimanale di Bitcoin.
10. Condizione 6: tolta la settimana migliore di MF sia dalla miscela sia da F5, Sharpe miscela > Sharpe F5.
11. Esame in vigore calcolato due volte: sulle due serie MF da sole e sulle due miscele (mazzo tagliato al periodo di sviluppo, come la 204).
