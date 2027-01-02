# Prova 065: contro la folla degli speculatori solo dopo una notizia fallita (metodo di Jason Shapiro)

Scritta il 2 gennaio 2027, prima di ogni calcolo di rendimento. Mercato: valute. Si giudica sul 2016-2024.

## Perché dovrebbe funzionare
Quando quasi tutti gli speculatori stanno dalla stessa parte, chi poteva comprare ha già comprato. Finché il prezzo va nella loro direzione restano. Il segnale è il giorno in cui arriva la notizia buona per loro, il prezzo parte dalla loro parte e a fine giornata è andato dall'altra: non c'è più nessuno che compri, e la folla deve uscire. Paga chi è affollato e chiude tardi.

Fonti: Jason Shapiro, gestore di contratti a termine, intervistato da Jack Schwager in «Unknown Market Wizards» (2020); intervista «Going Against the Crowd», Better System Trader n. 203 (https://bettersystemtrader.com/203-going-against-the-crowd-a-contrarian-approach-to-trading-profits-jason-shapiro/); «How to Trade the News (Really)», https://tradingwriters.com/how-to-trade-the-news-really/. Lette il 2 gennaio 2027. Regole descritte: affollamento dalle posizioni pubblicate il venerdì, ingresso dopo la notizia fallita, protezione sull'estremo di quel giorno, uscita quando le posizioni tornano neutrali, perdita di circa 0,75% del conto a protezione toccata. La fonte non dà un elenco di guadagni controllato e parte del giudizio è a occhio: le misure qui sotto (indice a tre anni, soglie, definizione di notizia fallita) sono scelte nostre, scritte prima.

**Parenti**: le prove forex 23 e 25 (affollamento degli speculatori, ogni settimana). Domanda diversa: lì si entra per il solo affollamento; qui l'affollamento non basta, si entra solo dopo la notizia fallita, con protezione e uscita propria. Chi calcola non apre le parenti.

## Dati
* Posizioni: CFTC, `https://publicreporting.cftc.gov/resource/6dca-aqww.json` (gratis, senza chiave), futures soli, colonne `noncomm_positions_long_all`, `noncomm_positions_short_all`, `open_interest_all`, dal 2012. Codici: EUR 099741, GBP 096742, JPY 097741, CHF 092741, AUD 232741, NZD 112741, CAD 090741, MXN 095741. Provato il 2 gennaio 2027.
* Prezzi a un minuto (`forex/ricerca/dati.py`), `forex/ricerca/banche_centrali.csv`, `forex/ricerca/tassi.csv`.

## Gruppo di coppie (deciso prima)
29 coppie, quelle per cui le posizioni esistono: le 8 col dollaro (EURUSD, GBPUSD, USDJPY, USDCHF, AUDUSD, NZDUSD, USDCAD, USDMXN) e i 21 incroci fra EUR, GBP, JPY, CHF, AUD, NZD, CAD. Si giudica il gruppo intero. Accanto, senza decidere: le 8 col dollaro, i 21 incroci, ogni coppia da sola (una sola passa solo contando tutte le 29 nella probabilità). Le altre 19 delle 48 non si provano: manca il dato delle posizioni.
Esposizione: nelle 8 col dollaro il dollaro è in tutte; si scrive il massimo netto raggiunto su ogni valuta.

## Affollamento
* Per ogni valuta e settimana: netto = (lunghi − corti) / posizioni aperte. Indice = 100 × (netto − minimo) / (massimo − minimo) sulle ultime 156 settimane compresa questa (almeno 104).
* La fotografia è del martedì, esce il venerdì alle 15:30 di New York: **si usa dai giorni di scambio a partire dal lunedì dopo**. Per data, non cercando il martedì.
* Rapporti in ritardo (dicembre 2018 - 8 marzo 2019, 31 gennaio - 21 marzo 2023): in quei periodi nessuna entrata nuova e nessuna uscita per posizioni; restano protezione e posizioni aperte.
* Coppie col dollaro: indice della coppia = indice della valuta se sta davanti (EURUSD), 100 − indice se sta dietro (USDJPY, USDCHF, USDCAD, USDMXN). Folla comprata (F = +1) se ≥ 90, venduta (F = −1) se ≤ 10.
* Incroci AAABBB: differenza = indice di AAA − indice di BBB. F = +1 se ≥ +80, F = −1 se ≤ −80.

## Notizia fallita (tutto in ora di New York, con la sua ora legale)
Finestre di notizia, ogni giorno di scambio: 8:30-9:00 e 10:00-10:30; in più i 30 minuti dopo l'annuncio di una riunione di banca centrale di una delle due valute (FED per il dollaro; BCE, BOE, BOJ, RBA, SNB; ora locale del file, convertita). Canada, Nuova Zelanda e Messico non hanno calendario: per loro valgono le due finestre fisse.
1. Movimento della finestra = ultimo prezzo prima della fine / ultimo prezzo prima dell'inizio − 1 (prezzo valido se vecchio al più 5 minuti).
2. **La notizia conferma la folla** se F × movimento supera l'80° percentile del valore assoluto dello stesso movimento, stessa coppia e stessa ora dell'orologio, sui 250 giorni precedenti (almeno 100).
3. **La notizia fallisce** se, nello stesso giorno di scambio, il prezzo delle 15:59 è dall'altra parte rispetto alla chiusura del giorno prima (17:00): F × (prezzo 15:59 / chiusura di ieri − 1) < 0. Annunci dopo le 15:00 di New York si ignorano.

## Entrata, protezione, uscita
* **Entrata**: alle 16:00 di New York dello stesso giorno, a mercato, contro la folla (lato = −F). Manca il prezzo entro 5 minuti: non si entra. Già aperta una posizione sulla coppia: niente.
* **Protezione**: il massimo del giorno (dalle 17:00 di ieri alle 15:59) per chi vende, il minimo per chi compra, fissata all'entrata e mai spostata. Per chi vende: livello = massimo di vendita × (1 + differenza all'entrata), guardato sul prezzo d'acquisto, eseguito al livello più lo scarto o all'apertura del minuto se saltato. Per chi compra: livello = minimo di vendita, guardato sul prezzo di vendita, meno lo scarto. Niente chiusure a limite o a stop di chi ha venduto finte: lo stop si considera sempre (è un ordine a stop, non a limite).
* **Uscita per posizioni**: il primo giorno in cui il rapporto pubblicato riporta l'indice della coppia a metà (col dollaro: F_entrata × (indice − 50) ≤ 0; incroci: F_entrata × differenza ≤ 0), a mercato alle 16:00 di New York.
* Nessun obiettivo, nessuna uscita a tempo. Al 31/12/2024 si valuta e si chiude.

## Quote e leva
* Distanza = |entrata − protezione| / entrata, mai sotto 0,25%. Valore della posizione = 0,0075 × conto / distanza, al massimo 1 volta il conto per coppia.
* Somma delle posizioni aperte al massimo 5 volte il conto: l'entrata che la supererebbe si salta (se più segnali lo stesso giorno, in ordine alfabetico).

## Spese
`spese.differenza` all'ora d'entrata (una per giro), `spese.scarto` per ogni ordine, `forti` sulle protezioni toccate nelle ore con spesa per 3 (elenco del README), `spese.notte` per ogni notte. Commissione già dentro. Nessuna emergente tranne USDMXN (margine 2%).

## Versioni (tre, la prima è fissata)
* **A (fissata)**: come sopra.
* **B**: senza sapere la notizia: la folla fallisce se il massimo del giorno (per F = +1; il minimo per F = −1) supera quello dei 20 giorni prima e le 15:59 sono dall'altra parte della chiusura di ieri. Il resto uguale.
* **C**: come A con soglie 80 e 20 (incroci ±60).

## Conteggio dei casi (2 gennaio 2027, senza rendimenti)
Sulle 8 col dollaro, sole finestre 8:30 e 10:00: 167 giorni di notizia fallita in 9 anni (circa 19 l'anno), da 6 (2022) a 30 (2024) per anno. Programma: `forex/ricerca/dati/p065/tmp/conta.py`. Con incroci e banche centrali ci si aspettano 30-50 entrate l'anno.

## Conto a mente
Se la fonte ha ragione (vince poco spesso, circa 3 volte quello che rischia): con 35 vinte su 100 il guadagno medio è 0,4 volte il rischio, cioè 0,3% del conto a operazione. Per 30-50 operazioni: **9-15% l'anno**; dimezzato per prudenza 4-7%. Spese: posizione media circa 0,9 volte il conto, differenza circa 0,02%: 0,02% del conto a giro, cioè meno di 1% l'anno; interessi e margine, con posizioni di settimane, altro 0,3-1%.
**Come può chiudere in guadagno ogni anno**: perdite piccole e fisse, vincite più grandi, segnali sparsi su molte coppie in momenti diversi. Il rischio vero è l'anno con pochi segnali (2022).
Probabilità di passare l'esame, stima nostra: 0,10.

## Esame
Guadagno netto positivo, nessun anno 2016-2024 in perdita, t robusto da 3, probabilità che non sia fortuna da 0,80 sulla sola serie, contando le 3 versioni (`esame.py`). Serie giornaliera con le posizioni valutate alle 17:00.
Accanto: mesi in guadagno su 100, operazioni e guadagno medio prima e dopo le spese, quante escono per protezione, spese doppie, e i giorni 15 gennaio 2015 (solo se c'è una posizione e con la nota che `tassi.csv` parte dal 28 dicembre 2015), 7 ottobre 2016, 3 gennaio 2019, 5 agosto 2024, con la perdita peggiore dentro il giorno.

## 2025-2026 (solo se passa e col PASS del revisore)
Stessa versione, stesso codice: guadagno netto positivo, Sharpe almeno la metà di quello 2016-2024, discesa non oltre 1,5 volte, almeno 25 operazioni.

## Cosa la fa fallire
Un anno in perdita; meno di 150 operazioni in 9 anni (troppo poche per dire qualcosa: si scrive «non decidibile» e non passa); guadagno che viene da una sola valuta per oltre il 60% (si scrive in cima).
