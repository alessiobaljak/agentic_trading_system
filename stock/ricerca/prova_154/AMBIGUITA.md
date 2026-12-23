# Prova 154: letture delle regole, fissate il 23 dicembre 2026 PRIMA di calcolare qualunque rendimento

1. **SPLG oggi si chiama SPYM** (stesso fondo, cambio di simbolo del 2025): Yahoo non dà più prezzi né frazionamenti sotto SPLG e Alpaca non ha il simbolo. Prezzi, frazionamento (4 a 1 del 16/10/2017) e prestabilità si leggono da SPYM; le quote dal file «splg». Non è un sostituto.
2. **XLF, 19/9/2016**: yfinance segna un «frazionamento» 1,231 che è lo scorporo degli immobiliari (XLRE): il valore per quota scende del 18% e le quote NON cambiano. Non si applica alle quote (applicarlo creerebbe un riscatto falso del 19%). Tutti gli altri frazionamenti si applicano.
3. Quote o valore per quota uguali a zero o vuoti = giorno mancante: vale l'ultimo valore precedente. Le quote si mettono sul calendario di borsa di SPY (le righe in giorni di borsa chiusa si scartano).
4. «Almeno 252 giorni di storia»: almeno 252 giorni di borsa con quote valide prima di `P(m)`, `P(m)` escluso.
5. `P(m)` = giorno di borsa prima di `T0`; `P(m−1)` = lo stesso del mese precedente. Patrimonio = valore per quota × quote (grezzi, stesso giorno) a `P(m)`.
6. Valore scambiato = chiusura × volume di Yahoo (tutti e due rettificati per i frazionamenti), mediana dei 63 giorni di borsa fino a `T0` compreso; servono tutti i 63 giorni di prezzo. Il volume di `T0` all'ora dell'ordine non è ancora definitivo: effetto sulla sola soglia dei 5 milioni.
7. `n` = 20% degli ammessi arrotondato all'intero più vicino, minimo 5. Se gli ammessi sono meno di `2n` quel mese non si apre la coppia (resta la base).
8. Parità di `F` (frequente: fondi senza creazioni né riscatti): in tutti e due i lati entra prima il simbolo che viene prima in ordine alfabetico.
9. Corti non prestabili: si scelgono gli `n` fra tutti gli ammessi, poi i non prestabili escono e il 50% (100% in V3) si divide fra i rimasti. Se non resta nessuno, quel mese il lato corto è vuoto. Prestabilità = `easy_to_borrow` di Alpaca letto il 23/12/2026.
10. Ogni `T0` il conto torna ai pesi fissati (base compresa); dentro il mese le quote restano ferme e i pesi scivolano. Costi solo sulla parte scambiata. Posizioni dal primo giorno di borsa del 2016 (ordine alla chiusura dell'ultimo del 2015). Il primo giorno della serie paga i costi d'ingresso; l'ultimo non paga l'uscita.
11. Debito: 6,75%/360 per giorno di calendario su `max(0, lunghi − conto)` della sera prima, in tutte le varianti (anche V1 quando i pesi scivolano oltre il 100%). Il ricavato dei corti non riduce e non rende. Prestito: 3%/360 per giorno di calendario sul valore dei corti della sera prima.
12. Tasse sulle vendite (anche vendite allo scoperto): SEC 0,00206% e FINRA 0,000166 $ diviso il prezzo di chiusura Yahoo, costanti su tutta la storia.
13. «Leva di notte mai oltre 2 volte» vale al momento degli ordini (pesi fissati ≤ 2); lo scivolamento dentro il mese si misura e si scrive (massimo esposto / conto). Margine di mantenimento controllato ogni giorno (lunghi 25%, corti come in README): si contano le violazioni.
14. V5: `T0` = ultimo giorno di borsa della settimana, `P` = il giorno di borsa prima, `F = quote(P) / quote(5 giorni di borsa prima di P) − 1`. Filtri come nel mensile, ricalcolati ogni settimana.
15. V6: a `T0` del mese m si usa `F` del mese m−12 (`quote(P(m−12)) / quote(P(m−13)) − 1`); i filtri di ammissione sono quelli di oggi; chi non ha quel flusso è escluso.
16. «V3 ha rendimento sopra i contanti positivo» = rendimento annuo composto di V3, 2017-2024, maggiore di quello dei contanti (buoni del Tesoro a 3 mesi) negli stessi giorni. «V1 rende più di V6» = rendimento annuo composto sul conto, 2017-2024.
17. Criterio del proprietario: rendimento annuo composto sul conto (non al netto dei contanti) maggiore dello SPY tenuto E discesa peggiore non più profonda. SPY tenuto = chiusure rettificate Yahoo, senza costi.
18. «t robusto con il tetto ai giorni veri»: giorni efficaci = il minore fra quelli dell'esame e i giorni della serie; t e probabilità di battere lo SPY riportati anche così (accanto).
19. Sorteggi (seme 154): ogni mese due gruppi disgiunti a caso di `n` fra gli ammessi, corti filtrati per prestabilità come V1; si riporta il posto di V1 (e di V3) fra i 1.000. Non sono varianti.
20. 2007-2015 (accanto): prezzi Yahoo scaricati dal 2006 (le regole dicono «dal 2014», che basta al periodo giudicato); posizioni dal primo giorno del 2007, stessi filtri e stessa prestabilità di oggi.
21. «0,02% accanto» = SSO e fondi a 0,02% per lato, senza giudicare (non sono varianti).
