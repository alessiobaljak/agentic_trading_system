# Verifica prova 216 (13 dicembre 2026)
Ambiguità che cambiava i numeri: «405» contro 5×3×3×3 = 135. Chiusa dalla sessione principale (commit 5fa70fb): 135. Prima del via (riga 86, 2021-08-30) A e B usano F5: scritto nelle regole.
Letture minori scelte da me (non cambiano il senso):
1. Volatilità a 14 e 60 giorni: soglia dei giorni validi in proporzione a quella dei 30 giorni (2/3 della finestra: 10 e 40 invece di 20 su 30).
2. Secondo ingrediente: rango sulle monete dell'universo con funding, rendimento e volatilità tutti finiti; rango di nuovo sul segnale combinato dentro la banda come in F5. Rendimento 7/28 giorni = chiusura di domenica / chiusura di 7 o 28 giorni prima − 1.
3. Finestre del funding diverse da 7: somma cumulata come `funding_7`, arrotondata a 12 decimali, mancante se mancano giorni prima del 2020.
4. Sharpe di scelta: `te.conto` (costi a mercato), media/deviazione (ddof 1) delle 52 settimane di calendario prima; settimane senza posizioni valgono 0; a parità la prima nell'elenco (ordine: finestra, banda, volatilità, ingrediente).
5. B: media dei pesi con segno delle 10 migliori, poi lato lungo e lato corto riportati a somma 1 separatamente.
6. Quota «stesso lato di F5»: monete tenute dalla variante con lo stesso segno di F5, diviso le monete tenute dalla variante.
7. Condizione 3: «senza la settimana migliore» = tolta la settimana di massima differenza con F5 (come la 213), e il composto della variante senza essa deve superare quello di F5 senza essa.
8. La combinazione F5 dentro le 135 riproduce esattamente i pesi di F5 (controllato con uguaglianza esatta).
