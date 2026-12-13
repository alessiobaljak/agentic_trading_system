# Prova 44: verifica delle regole (ambiguità e come le chiudo), scritta PRIMA di calcolare qualsiasi rendimento (13 dicembre 2026)

Nessun rendimento era stato calcolato quando ho scritto questo file. Visto prima solo: l'elenco della prova 7 (942 quotazioni, `prova_007/risultati/quotazioni_prese.csv`),
quanti simboli hanno un CIK in `sec_company_tickers.json` (833 su 942; i 109 senza CIK sono tutti titoli «inactive» nell'elenco di Alpaca) e `www.sec.gov` rifiuta (403).
Il controllo dei commit delle regole (`git log` sul file) è bloccato da un controllo dell'ambiente per le azioni (storia di git non apribile): le regole sono nel file indicato dal brief (commit 96a0c2f), non verificato da me.

1. **Soglia «non misurabile» del 30%.** Letta così: tra le quotazioni dell'elenco che restano **senza dato** (nessun CIK, oppure nessun numero di azioni al giorno 21), la quota di quelle uscite
   dalla borsa (stato «inactive» nell'elenco di Alpaca) non deve superare il 30%. Se la supera, la prova scrive «non misurabile» e **non calcola né riporta rendimenti**. Si controlla
   PRIMA dei rendimenti. Lettura alternativa (quota sul totale delle 942) riportata solo come numero accanto.
2. **Nomi delle società uscite.** Le regole dicono «dal nome (come la prova 23)»: nel codice della prova 23 non c'è nessuna ricerca per nome. `data.sec.gov` non ha una ricerca per nome e `www.sec.gov`
   (cik-lookup-data, company_tickers) rifiuta (403). Chiuso: CIK solo da `company_tickers.json` (titoli attuali). I titoli senza CIK restano «mancanti» e si contano. Non uso altre fonti.
3. **Elenco di partenza.** Le 942 quotazioni della prova 7 (con i suoi filtri: NYSE/NASDAQ di oggi, nome senza Acquisition/Trust/Fund/..., chiusura ≥ 5 $ e ≥ 20 milioni scambiati il primo giorno,
   primo giorno fra feb 2016 e giu 2024). Sono già un sottoinsieme: scorporate piccole o con poco scambio il primo giorno non ci sono. Dichiarato. Entrano solo quelle con primo giorno ≤ 31 dicembre 2023 (900).
4. **10-12B.** Cerco i moduli con forma «10-12B» o «10-12B/A» nel `submissions` del CIK (anche nei file storici collegati), data di deposito < primo giorno e ≥ primo giorno − 540 giorni di calendario.
   Il «10-12G» (modulo per titoli non quotati subito) non è nelle regole: fuori. Questo perde alcuni scorpori vecchi; dichiarato.
5. **Azioni dichiarate.** `companyfacts` → `dei/EntityCommonStockSharesOutstanding`, il valore più recente **depositato (filed) entro la data del giorno 21 (o del giorno 1 per k = 1)**. Se non c'è
   nessun valore entro quella data: senza dato (prudente, niente sguardo avanti). Conto accanto quanti si recupererebbero con il primo valore depositato nei 100 giorni dopo (solo informazione).
6. **Valore** = chiusura non aggiustata (barra «raw» Alpaca) del giorno 21 × azioni, ≥ 150 milioni di dollari.
7. **Meno di 120 scorpori totali dopo i filtri → «non misurabile».** Letto come: scorpori con 10-12B e valore ≥ 150 milioni nel periodo di entrata 2016-2023.
8. **Entrate «solo il primo giorno di borsa del mese».** Letto: un titolo entra il primo giorno di borsa del primo mese che comincia dopo il giorno `k` (primo giorno di borsa del mese ≥ giorno k, strettamente dopo la chiusura del giorno k-1);
   per k = 1 il giorno 1 stesso non basta se non è il primo del mese: si aspetta il mese dopo. Uscita: primo giorno di borsa del mese in cui cade o si supera `k + H`. «Asta di chiusura»: si usa la chiusura.
   (Non servirà se la prova è non misurabile; scritto per chi riprende.)
9. **Sconto N = 8.** Letto: `conto.sharpe_corretto` con n_prove = 8 e V = dispersione degli 8 Sharpe delle varianti; accanto l'esame di `esame.py` (che usa N = 1). Non serve se non misurabile.
10. **Prezzi.** Non aggiustati solo per il filtro del valore, aggiustati per i rendimenti, mai mescolati. Periodo: niente dopo il 31 dicembre 2024 (`dati_comuni.barre_alpaca` taglia).
11. **Conti accanto** (senza copertura, quota di scorpori, rendimento per scorporo per anno, correlazione con la prova 7, sopra/sotto 500 milioni): si fanno solo se la prova è misurabile; quota di scorpori e conteggi per anno
    si riportano comunque (sono conteggi, non rendimenti).
12. **Varianti**: 8 (k × H × copertura). Tutte registrate in `varianti.csv` (anche se «non misurabile»).
