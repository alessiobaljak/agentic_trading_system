# Prova 185: letture scelte, scritte il 25/12/2026 prima di qualunque rendimento

## Dati
1. Universo di un pagamento: i 500 titoli di `universo_mensile(500)` del mese del giorno g di pagamento. Numeratore e denominatore usano gli stessi titoli.
2. Dividendi: Alpaca `cash_dividend` con `special` e `foreign` falsi, `ex_date` e `payable_date` fino al 31/12/2024. Senza `payable_date` il pagamento non entra (si riporta quanti sono). Doppioni (simbolo, ex_date, importo) tolti.
3. Un pagamento con importo oltre il 10% del prezzo non aggiustato si toglie (simbolo riusato o dividendo straordinario non marcato, trappola 65); si contano.
4. CIK: prima i moduli 3/4/5 di allora (`prova_159/cik.py`), poi l'elenco di oggi. Azioni: solo `dei:EntityCommonStockSharesOutstanding` da 10-K e 10-Q (prima presentazione), con `filed` < g. Nessun altro campo al posto di quello mancante.
5. Azioni con data di riferimento più vecchia di 400 giorni = sconosciute. Un valore oltre 20 volte sopra o sotto la mediana dei 5 precedenti depositati (dopo i frazionamenti) si scarta come errore di unità; sotto 100.000 azioni si scarta sempre (società veicolo prima di una fusione). Il «sotto 100.000» è aggiunto dopo aver visto il valore totale dell'universo (AJG un milione di volte troppo grande, VTRS con 100 azioni), prima di qualunque rendimento; nello stesso momento il riferimento è diventato la mediana dei 5 (col solo precedente un primo valore sbagliato cancellava tutti i successivi).
6. Frazionamenti: le azioni depositate si riportano alla data d'uso (ex_date per il numeratore, g-2 per il denominatore) con i frazionamenti e i dividendi in azioni di Alpaca successivi alla data di riferimento.
7. «Quota di titoli-pagamento con azioni note»: pagamenti (con payable_date, di titoli dell'universo) con azioni note diviso il totale, per anno 2020-2024; soglia 85% in ogni anno.
8. Le 50 date: pagamenti estratti a caso (seme 185) fra quelli dell'universo; si cercano i comunicati (metodo e programma della 159) e si continua a estrarre finché 50 hanno una data letta. «Uguali» = stessa data o primo giorno di borsa dopo. Soglia 95% sui 50. I non uguali si guardano a mano e si corregge solo un errore di lettura del programma, scrivendo la frase.

## Segnale e conto
9. Giorni di borsa = giorni dello SPY. Il giorno g di un pagamento è il primo giorno di borsa da `payable_date`. 80° percentile con interpolazione lineare su D(g-63..g-1), giorni a D=0 compresi; «supera» = strettamente maggiore.
10. Prezzo per il valore delle società: chiusura non aggiustata (barre Alpaca «raw») di g-2; senza barra quel giorno il titolo esce da numeratore e denominatore.
11. «Ultime 3 sedute del mese»: escluse dopo il calcolo di D e della soglia (D di quei giorni resta nella finestra).
12. Conto a quote: si ordina solo quando cambia l'esposizione voluta (chiusura di g-1); in mezzo i pesi derivano. Contanti liberi: DTB3 (`contanti.py`); debito 6,75%/360 sui giorni di calendario sulla parte sopra il 100%. Prezzo = asta di chiusura per il rapporto «all»/«raw» della barra dello stesso giorno; dove asta e barra distano oltre il 5% si usa il prezzo peggiore e si conta (trappola 72).
13. Tassa SEC 20,60 $ per milione sulle vendite in tutto il periodo.
14. Confronto «esposizione costante»: la media del peso in SPY della versione, ribilanciato ogni giorno, senza spese, con gli stessi interessi. SPY tenuto: senza spese.

## Lettura
15. «Differenza» nelle condizioni 2 e 4 e in QQQ/IWM: versione meno lo stesso fondo comprato e tenuto. Si riporta accanto la differenza contro l'esposizione costante.
16. «1 punto l'anno»: differenza dei rendimenti composti annui. Anni: 2020 (dal 1/7), 2021-2024, rendimento composto dell'anno della versione meno quello dello SPY.
17. Condizione 4: media giornaliera della differenza, tolti i 5 giorni con la differenza più alta, ancora positiva.
18. «Probabilità con lo sconto di battere lo SPY a esposizione costante»: devono stare sopra 0,80 tutte e due (come nella 184): (a) l'esame con lo sconto per 4 versioni sulla serie differenza; (b) la probabilità che lo Sharpe oltre i contanti della versione superi quello del confronto.
19. Criterio 1: discesa peggiore della versione non più profonda di quella dello SPY, sugli stessi giorni.
20. Rimescolati (seme 185): la serie «D sopra soglia» si sposta in cerchio dentro ogni anno di k sedute (k fra 5 e n-5), poi si applica l'esclusione di fine mese. «Vale» se al massimo 1 su 20 passa le condizioni 1, 2 e 4 e la differenza composta vera supera il 95° percentile dei 20.
21. «Primo del mese» = prima seduta del mese; «metà del mese» = prima seduta dal giorno 15 in poi.
