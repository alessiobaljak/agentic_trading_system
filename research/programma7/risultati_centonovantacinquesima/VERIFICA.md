# Verifica della prova 195 (12 dicembre 2026)
Regole committate (d374ad7). Nessuna ambiguità cambia i numeri in modo materiale; letture scelte (si passa al calcolo):
1. Primo lunedì: 2021-07-05 (stessa costante della 189, «primo lunedì con 180 giorni di storia dal 4 gennaio 2021»); ultimo: settimana finita entro il 31 dicembre 2024.
2. Mercato m(t): media semplice dei rendimenti chiusura-chiusura delle monete dell'universo della settimana di quel giorno (come la 189), moneta stessa inclusa; m(t-n) con lo stesso criterio.
3. Finestra: righe L-180..L-1; giorno valido se rendimento della moneta e m(t..t-4) esistono; si usano gli stessi giorni per le due regressioni; minimo 150.
4. D1 = 1 - R2r/R2p sullo stesso campione (NaN se R2p <= 0). D3: t = coefficiente / errore standard classico (varianza dei residui con n-6 gradi di libertà); se il denominatore è 0, NaN.
5. Moneta con segnale solo se nell'universo del lunedì e con sigma a 30 giorni (come F5, via pesi_banda).
6. Cancello 0: Amihud a 30 giorni calcolato qui (definizione della 194, senza leggere i suoi risultati) e logaritmo del volume mediano; la regola di arresto numerica è solo la quota in comune sopra 60% con F5 o G1 (qualunque lato, media dei lunedì, come la 194). Il rango con la liquidità si riporta senza soglia di arresto.
7. Nessuna regola di ripartenza (la 189 non ne ha). Condizione «promettente»: esame in vigore PROMETTENTE, |corr F5| < 0,3 oppure Sharpe dopo F5 >= 0,8 (soglia del file della 180 ripresa dalla 194), composto senza la settimana migliore > 0.
Ambiguità aperta (non cambia i numeri della prova): «Sharpe regge dopo F5» non ha soglia scritta; uso 0,80 e riporto il numero.
