# Prova 49: verifica delle regole (14 dicembre 2026, PRIMA di calcolare i rendimenti)

Ho letto `REGOLE.md` (commit 5727c66 dato dal brief; il log di git per questa cartella è bloccato dal controllo dell'area, quindi non l'ho
verificato io), `stock/ricerca/dati_comuni.py`, `prova_001/esame.py`, `prova_018/conto.py`, `vault.py`. Dati scaricati con `scarica.py`
(solo righe fino al 31/12/2024, il 2025-2026 non è nemmeno scaricato). Prima di scrivere questo file ho guardato solo le settimane dei
rapporti, mai prezzi o rendimenti.

Fatti sul dato: S&P 500 consolidato 760 settimane dal 15/06/2010 al 31/12/2024, nessun duplicato, nessun valore vuoto, nessun open interest
a zero, nessun buco sopra 8 giorni. 7 date non sono martedì (lunedì: 24/12/2012, 31/12/2012, 03/07/2017, 24/12/2018, 31/12/2018,
21/12/2020, 03/07/2023: settimane con festa il martedì o in coda). Titoli di Stato: le 5 scadenze hanno le stesse date dello S&P dal 2010
(la prima, l'ultra bond, dal 02/03/2010).

Nessuna ambiguità cambia l'esito in modo ovvio, ma alcune scelte pesano. Non mi fermo; le chiudo così (tutte mie letture, dichiarate):

1. **Data di pubblicazione.** Pubblicazione = venerdì della stessa settimana di calendario della data del rapporto (per le 7 date di lunedì
   e per i martedì normali è la stessa regola: venerdì della settimana). Se quel venerdì è festa federale americana (calendario federale di
   pandas), la pubblicazione passa al lunedì dopo. Non ho le date vere di pubblicazione: i ritardi per le chiusure del governo (ottobre 2013,
   dicembre 2018-gennaio 2019) non si possono sapere dal dato; dichiarato, un possibile piccolo sguardo avanti in quelle settimane.
2. **Giorno dell'ordine.** Per ogni lunedì di calendario M: primo giorno di borsa ≥ M. L'ordine all'asta di chiusura di quel giorno usa
   l'ultimo rapporto con **pubblicazione strettamente prima** di M (una pubblicazione di lunedì alle 15:30 non vale per il lunedì stesso: prudente).
   Il peso nuovo guadagna dal giorno di borsa dopo l'ordine; il rendimento del giorno dell'ordine usa il peso vecchio. Il peso resta fino all'ordine successivo.
3. **Punteggio z.** Gli ultimi 156 rapporti già pubblicati (la riga più recente compresa, deviazione con ddof 1). Servono tutti i 156: con
   partenza 15/06/2010 il primo punteggio c'è nel 2013 (a metà), quindi **prima non c'è nessun peso (p = 0)**, e la finestra dei rendimenti
   comincia il primo giorno dell'ordine con z disponibile, uguale per tutte le varianti. Questo contraddice il «175 mesi» scritto nelle regole (che
   contava dal 2010): il controllo del calendario si fa sui mesi dalla partenza dei pesi, non su 175; la regola della finestra a 156 settimane
   prevale. 2010-2012 sono anni senza giudizio (p tutto zero), come dicono le regole; il 2013 conta come anno (mezzo anno).
   Variante 7: finestra di 156 rapporti uguale per la somma delle scadenze; per le date in cui una scadenza manca la somma non si calcola (non
   succede dal 2010: stesse date).
4. **Posizione netta.** (lunghe − corte)/open interest; operatori: fondi con leva (`lev_money`), gestori di patrimoni (`asset_mgr`),
   intermediari (`dealer`). Spread non contati (le regole dicono solo lunghe e corte). Variante 7: somma delle lunghe meno somma delle corte sulle
   5 scadenze, diviso la somma degli open interest.
5. **Rendimenti.** Chiusura-chiusura di SPY con `Adj Close` (dividendi compresi) da `SPY.csv`; l'ordine all'asta riempie al prezzo di
   chiusura, costo 1,5 punti base sul valore scambiato. La parte non investita rende 0 (nessun interesse sul contante: dichiarato, non
   favorisce la prova). Prestito del corto 0 (regola). Nessun interesse né rimborso sul corto.
6. **Valore scambiato.** Ogni lunedì scambio |peso nuovo − peso derivato|, dove il peso derivato è quello vecchio portato avanti dal rendimento
   della settimana: w(1+R)/(1+wR). Costo = 1,5 punti base × valore scambiato; tassa SEC 0,00206% (costante di prova 18) sul valore **venduto**
   (peso che scende; compreso il corto che aumenta). Commissione broker 0.
7. **Esame.** Serie giornaliera netta (`esame.esame` della prova 1, 252 giorni, ritardi 20) per Sharpe, t robusto, anni positivi, probabilità
   di battere lo SPY sugli stessi giorni. Probabilità «che non sia fortuna» con sconto N = 8: `conto.sharpe_corretto` con i giorni efficaci
   del t robusto, N = 8 e V = dispersione degli Sharpe delle 8 varianti senza quelle con |t| sopra 3 (`v_simmetrica`, ciascuna variante un gruppo; se ne restano
   meno di 2 uso tutte e 8 e lo scrivo). L'esame di `esame.py` (N = 1) lo riporto accanto come numero non ufficiale.
   «Ogni anno solare positivo»: media annua dei rendimenti giornalieri > 0, anni con p tutto zero non giudicati e detti.
8. **Battere lo SPY.** Probabilità di battere lo SPY ≥ 0,80 (come `esame.py`: soglia = Sharpe dello SPY sugli stessi giorni). Per le varianti con
   corto (tutte tranne la 2) vale, in alternativa, «Sharpe più alto di quello dello SPY»: lo leggo come la sola condizione `sharpe_piu_alto`.
   La variante 2 (solo comprato) deve avere la probabilità ≥ 0,80.
9. **Mensili.** Rendimento del mese composto dai giorni, fine mese = ultimo giorno di borsa di SPY nel mese; conto dei mesi dalla partenza dei pesi.
   Sharpe mensile riportato accanto (12 mesi l'anno), l'esame resta sui giorni.
10. **Accanto, senza giudicare.** Beta giornaliera sullo SPY (regressione), rendimento medio annuo delle settimane in cui lo SPY scende (dal
    giorno dell'ordine al successivo), numero di cambi di segno del peso (da positivo a negativo o viceversa, zero ignorato), correlazione
    giornaliera fra le varianti.
11. **Correzioni del dato.** Il valore è quello scaricato il 14/12/2026; confronto con la versione di allora impossibile (dichiarato).
12. **Test.** `test_prova049_calendario.py`: venerdì → lunedì, festa del lunedì → martedì, venerdì festa → pubblicazione il lunedì dopo.
13. **Registro varianti.** `varianti.csv` in questa cartella (8 righe, più eventuali righe di errore, solo aggiunta), colonne come le prove 1-30 più
    beta, giorni in zero, cambi.
