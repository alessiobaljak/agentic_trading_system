# Prova 47: verifica delle regole prima del calcolo (14 dicembre 2026)

Scritta PRIMA di calcolare un solo rendimento del 2016-2024. Visto finora solo la struttura del dato (colonne, date, numero di segnali: V-A 212,
V-B 179, di cui 209 e 179 con almeno 180 mesi nel 1995-2015). `git log` sulla storia è bloccato dall'area: il commit delle regole (9209d07) è quello del brief.
Nessuna ambiguità rende la prova ineseguibile; sono scelte di realizzazione, non cambiano miscele, soglie o periodi.

| # | Ambiguità | Come la chiudo |
|---|---|---|
| 1 | «Segno dello studio (rendimento medio positivo come pubblicato)» | Ammesso solo se la media mensile **lorda** del portafoglio LS nel 1995-2015 è > 0. Nessun segnale viene girato |
| 2 | «Almeno 180 mesi validi» nel 1995-2015 (252 mesi) | Mesi con rendimento non vuoto fra 1995-01 e 2015-12 |
| 3 | «t robusto» per M2 e M3 | Sulla serie lorda 1995-2015 (il costo è uguale per tutti e non conta nella scelta): Sharpe·√(mesi efficaci/12), mesi efficaci = mesi × `rapporto_robusto` a 6 ritardi (stesso `p46_esame.misure`). Classifica decrescente, parità per nome |
| 4 | M4: «volatilità del periodo di scelta» | Deviazione standard (ddof 1) mensile lorda 1995-2015; peso = (1/vol)/somma, fisso |
| 5 | M5: «media dei 36 mesi precedenti positiva» | Media dei rendimenti lordi dei 36 mesi di calendario che finiscono il mese t−1 (si usa il dato anche precedente al 2016, è passato); servono almeno 24 mesi validi nella finestra, altrimenti spento. Pesi uguali fra gli accesi e presenti nel mese; se nessuno è acceso la miscela rende 0 e non paga costi |
| 6 | Riscalatura alla volatilità 10% annua | k = 0,10 / (dev. std. mensile della miscela **lorda** nel periodo di scelta × √12), fisso, scritto in pesi.csv. Per M1-M4 il periodo è 1995-01…2015-12; per M5 parte da 1998-01 (primo mese con 36 mesi di storia dentro il periodo di scelta, per non usare dati prima del 1995). La miscela lorda usa i pesi con le regole sopra (M5 con accensioni dinamiche) |
| 7 | Costo «sul lungo meno corto di ogni segnale, in proporzione ai pesi prima della riscalatura» | Rendimento netto del mese = k × (rendimento lordo della miscela − c × somma dei pesi dei segnali presenti e accesi), con c = 0,30% (accanto 0 e 0,60%). La somma dei pesi è 1 se c'è almeno un segnale, quindi il costo diventa k × c: la leva scala anche il costo. (Per M5 spegnere un segnale non riduce il costo per segnale: il costo è sul totale dei pesi 1.) |
| 8 | Segnale che manca in un mese | Esce dalla media del mese, pesi rinormalizzati fra i presenti (e acceso, per M5). M2/M3: i segnali scelti sul passato non vengono sostituiti |
| 9 | Segnali che finiscono prima del 2024 | Vedi 8: escono. Nessuna scelta nuova dopo il 2015 |
| 10 | «Un solo sconto N = 10 + 636» | N = 646. Dispersione V = deviazione standard degli Sharpe annui (×√12) dei segnali della prova 46 (da `prova_046/tabella.csv`, solo letto) con |t semplice| ≤ 3, t semplice = Sharpe·√(mesi/12), insieme alle miscele con lo stesso filtro. Accanto, non ufficiale: V di tutte le serie. S0 con `p46_esame.sr0`, probabilità con `p46_esame.prob` come in 46 |
| 11 | SPY | `prova_046.prova.spy_mensile` (Yahoo, già tagliato a fine 2024) negli stessi 108 mesi; condizione: Sharpe più alto e probabilità ≥ 0,80 |
| 12 | Esame | t robusto ≥ 3, p con sconto ≥ 0,80, ogni anno solare 2016-2024 positivo (somma dei mesi netti), batte lo SPY: tutte. Per le miscele a volatilità 10% la serie non è confrontata in rendimento ma in Sharpe, come in 46 |
| 13 | Accanto 2008-2015 | Sharpe netto sui mesi 2008-2015 (non una prova: dentro la scelta) |
| 14 | Le 10 miscele in `varianti.csv` | 5 per versione: V-A, V-B; nome `M1|V-A` ecc.; registro in sola aggiunta con i campi di 46 |
| 15 | Il requisito «pesi non cambiano cancellando i dati dal 2016» | `scelta.py` scrive `pesi.csv` con la sola funzione `scegli(dati)` che prima taglia a ≤ 2015-12-31; test: pesi uguali con dati interi e con dati cancellati dal 2016. `prova.py` legge `pesi.csv` e rifiuta di partire senza. Impronta (sha256) di pesi.csv scritta in `varianti.csv` |
| 16 | Seme | Nessuna casualità, seme 0 |
