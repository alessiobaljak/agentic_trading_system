# Prova 82: i settori che anticipano il mercato (petrolio, metalli, banche, immobili commerciali, trasporti, dettaglio) usati per decidere lo SPY ogni mese (regole scritte prima del calcolo, 16 dicembre 2026)

## Perché
Hong, Torous e Valkanov 2007, «Do industries lead stock markets?», *Journal of Financial Economics* 83(2), 367-396: sui dati americani molti settori (commercio al dettaglio, servizi, immobili commerciali, metalli, petrolio) anticipano il mercato intero fino a due mesi, per la lenta diffusione dell'informazione; lo stesso in otto grandi borse estere (da ricontrollare, non letto per intero; studio su dati 1946-2002: spesso non regge dopo la pubblicazione). Chi perde: chi guarda solo l'indice e reagisce in ritardo a ciò che i settori sensibili al ciclo hanno già detto. **Cercato nel registro** (settori, 10, 11, 28, 16, anticipano, Hong): la 11 e la 10 sono **classifiche fra settori** (comprare i migliori e vendere i peggiori), la 28 la tendenza del cesto paesi; nessuna usa i rendimenti dei settori come segnale sul **mercato intero**. **Famiglia nuova: «settori che guidano il mercato» (vicine: 11 e 28).**
Stima nostra: 2-4 punti l'anno oltre lo SPY a rischio minore (si sta fuori dopo i mesi cattivi dei settori guida), probabilità 0,07; guadagno atteso circa 0,15. Ordine: terza.

## Dati (verificati il 16 dicembre 2026, UNA richiesta ciascuno, nessun rendimento)
Yahoo («Mozilla/5.0», prime date mensili controllate, risposta 200): XLE energia (1/1999), KBE banche (12/2005), IYR immobili (7/2000), IYT trasporti (2/2004), XRT dettaglio (7/2006), XME metalli e miniere (7/2006); controllo: XLP beni di prima necessità, XLU servizi pubblici, XLV sanità (da riverificare nello scarico, una richiesta ciascuno). SPY da `dati/SPY.csv`; contanti `DTB3`. Primo mese comune **agosto 2006**; il periodo 2006-2015 serve per le finestre e per la colonna accanto. Fondi vivi nel 2024 (limite: sopravvissuti, effetto piccolo per grandi emittenti).

## Segnale e tempi
Ultimo giorno di borsa di ogni mese `t`; rendimento del settore `i` = chiusura aggiustata di `t` su quella di 21 giorni di borsa prima (grezzo, come nello studio). Segno `s_i` = +1 se > 0, −1 altrimenti. **Voto** `V` = media dei segni dei 6 settori. **Ordine all'apertura di `t+1`**; ribilancio mensile.

## Costi
Commissione 0,05% per lato e scarto 0,02% sullo SPY (0,01% accanto); tassa SEC sulle vendite; prestito del corto 1% l'anno (accanto 0% e 3%).

## Varianti (6, tutte e sole queste)
1. **Base dentro o fuori**: SPY × quota dei segni positivi (0 a 1, passi di 1/6); il resto in contanti.
2. **Lungo e corto**: quota SPY = `V` (da −1 a +1); il corto paga il prestito.
3. **Solo petrolio e metalli** (XLE e XME, i due che lo studio indica): quota = quota dei due segni positivi (0, 0,5, 1).
4. **Orizzonte 42 giorni** invece di 21 (anticipo «fino a due mesi»): come la 1.
5. **Controllo con settori che non guidano**: come la 1 con XLP, XLU e XLV (difensivi; la scelta è un'ipotesi scritta ora, non dello studio).
6. **Placebo**: come la 1 con il voto di **252 giorni di borsa prima**.
Perché 6: base (1), con il corto (2), solo i due più forti (3), orizzonte (4), settori che non guidano (5), placebo (6). Nessuna finestra decisa dopo.

## L'esame (2016-2024, oltre i contanti, contro lo SPY tenuto)
`stock/ricerca/prova_001/esame.py` **con `contanti=contanti_giornalieri(indice)`**: Sharpe oltre i contanti, t robusto da 3, probabilità con sconto **N = 8** (6 + famiglie vicine 11 e 28; accanto N = 6 e N = tutte fino alla 79) almeno 0,80; **ogni anno solare positivo** (regola comune; letture più larghe solo accanto); batte lo SPY, il placebo (6) e il controllo (5) con probabilità almeno 0,80.
Accanto, senza giudicare: 2018, 2020, 2021, 2022 per mese; quota di mesi fuori; cambi l'anno; guadagno per cambio rispetto allo SPY; colonna 2006-2015; ogni settore da solo (quanti dei 6 predicono con segno positivo); lettura «Sharpe sopra lo SPY con discesa massima più bassa di almeno 8 punti».
Il periodo chiuso (dal 1/1/2025) non si legge (`VAULT.md`).

## Cosa si consegna
`scarica.py`, `prova.py`, `RISULTATI.md` (max 25 righe, «cosa può sbagliare» in cima), `varianti.csv` (6 righe), `risultati/controllo_dati.md`, test: ordine all'apertura dopo `t`; segno sul rendimento di 21 giorni senza dati dopo `t`; il placebo usa il voto di 252 giorni prima; il corto paga il prestito; quota a passi di 1/6.
