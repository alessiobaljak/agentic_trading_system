# Verifica della prova 206 (12 dicembre 2026)

Regole committate (06d5b5b, f4caa14). Nessuna ambiguità che cambi i numeri. Letture scelte, scritte prima del calcolo:
1. Il regime R del lunedì k usa la chiusura giornaliera di Bitcoin della domenica (giorno lunedì-1, dal pannello di sviluppo) e la media delle 100 chiusure fino a quella compresa; con meno di 100 chiusure (solo 2020, fuori dallo sviluppo) R = 0.
2. «Pesi del lato venduto»: i pesi negativi di F5 (`pesi_banda`) del lunedì; A li moltiplica per 0,5, B li azzera; i pesi positivi non cambiano (il lato lungo resta come in F5, non si rinormalizza).
3. Il conto è quello della 174 (`conta`): nessuno stop sul conto, quindi «nessuna regola di stop nuova» è soddisfatto; il costo del cambio di scala si paga perché le spese a limite si calcolano sui cambi di quantità fra lunedì.
4. «Settimane con Bitcoin sopra +5% / sotto -5%»: rendimento lunedì-lunedì di BTCUSDT (colonna di `ps["R"]`), stesse settimane del periodo di sviluppo.
5. Anni: anno del lunedì di inizio, 2021-2024; «3 anni su 4» = differenza annua composta (A o B meno F5) positiva in almeno 3 anni.
6. Condizione (1): Sharpe su 52 settimane di `te.numeri_settimana`; (5) composto «l'anno» = rendimento composto annuo medio (annuo_composto) non sotto il 90% di quello di F5; (6) differenza settimanale con F5 senza la settimana in cui la differenza è massima, composto della differenza positivo (somma della differenza senza il massimo); letta come composto di variante senza la settimana migliore della variante meno quello di F5 senza la sua, come nella 186, ed anche come differenza senza la settimana di massima differenza: si riportano entrambe, e la condizione (6) richiede la prima (come 186) e la seconda.
7. Esame in vigore: `ast.esame` con il mazzo tagliato al periodo di sviluppo, come la 186; F5 da sola con una chiamata a parte.
