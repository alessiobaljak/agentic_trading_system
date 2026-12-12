# Verifica della prova 204 (modalità verifica, 12 dicembre 2026)

Regole committate (569576f). Serie esistono, 208 settimane identiche (lunedì 4 gennaio 2021 - 23 dicembre 2024) per F5 (186, `settimane_riferimento`, colonna `netto`) e tendenza A (184, `netto`). Nessuna ambiguità cambia i numeri decisivi. Letture scelte:
1. F5 = colonna `netto` (ordini limite, come il resto della 186), non `netto_mercato`.
2. «Pari esposizione»: la miscela somma le due serie nette con i pesi fissi (80/20, 65/35) senza ritoccarne l'esposizione (F5 200%, tendenza al massimo 100%); ribilanciamento senza costo, detto come limite.
3. Settimana di Bitcoin: lunedì d, movimento = chiusura giornaliera BTCUSDT del giorno d+6 (domenica) diviso la chiusura del giorno d-1 (domenica prima), meno 1; rialzo > +5%, ribasso < -5%.
4. Guadagno medio = media dei rendimenti netti settimanali nelle settimane del gruppo.
5. Rendimento composto l'anno = (1+composto)^(1/4)-1 su 208 settimane; «ogni anno» = composto per anno solare; Sharpe su 52 settimane.
6. Esame: `asticella.esame` con le serie «204 F5», «204 A», «204 B» sul mazzo tagliato al periodo di sviluppo, come la 186; per F5 le misure annuo e per_anno composti.
