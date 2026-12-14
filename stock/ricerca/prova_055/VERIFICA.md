# Prova 55: verifica delle regole (14 dicembre 2026, PRIMA di calcolare i rendimenti)

Letti: `REGOLE.md` (commit d18befc dato dal brief; il log di git per questa cartella è bloccato dal controllo dell'area, quindi non l'ho verificato io),
`dati_comuni.py`, `prova_001/esame.py`, `prova_018/conto.py`, `vault.py`, e la prova 53 come modello di conto e di esame. Prima di scrivere questo file ho
calcolato SOLO l'ampiezza (nessun rendimento di nessuna variante) e il controllo sul dato richiesto dalle regole.

## Controllo sul dato (nessun rendimento)
Quota di azioni sopra la media dei 200 giorni: **31/12/2018 = 0,243** (B200; B50 0,155; 489 azioni contate su 498 dell'universo con una barra quel giorno) e
**31/03/2020 = 0,152** (B50 0,070; 488 contate). Sono i due fondi del mercato (dicembre 2018 e marzo 2020): il dato ha senso. Giorni con B200 > 0,5: 72%.

## Fatti sul dato
* `giornalieri_universo(500)`: 1.472 simboli, 2.816.113 barre dal 04/01/2016 al 31/12/2024, nessun duplicato, nessun prezzo vuoto o non positivo. Prezzi aggiustati
  (Alpaca, tutti gli aggiustamenti). `universo_mensile(500)`: 107 mesi (febbraio 2016 - dicembre 2024), sempre 500 simboli.
* **Il dato comincia il 04/01/2016**: un'azione ha 252 barre di storia solo dal 30/12/2016. Quindi l'ampiezza esiste dal **30/12/2016** (non dal 2016 intero come
  dicono le regole nel «Periodo 2016-2024»: lettura obbligata, vedi 1).

## Letture scelte (tutte mie, dichiarate; nessuna cambia l'esito in modo ovvio)
1. **Periodo.** Le misure esistono dal 30/12/2016 (252 barre di storia). Inizio comune a tutte le 8 varianti: primo giorno in cui esistono B200, B50, NHL e A10 e
   anche B200 di 63 giorni prima (serve alla variante 5): così tutte le varianti si giudicano sugli stessi giorni e lo SPY sugli stessi giorni. Cade nel 2017
   (aprile): 2017 conta come anno solare per «ogni anno positivo» ma è parziale (dichiarato). Fine 31/12/2024.
2. **Storia di 252 giorni.** Un'azione entra nell'ampiezza di t solo se ha almeno 252 barre fino a t compreso (le barre dell'azione stessa, non i giorni di
   calendario). Vale per tutte le quote (anche B50 e A10). Le medie e i massimi/minimi si calcolano sulle ultime 200, 50, 252 barre dell'azione, t compreso.
3. **Universo del mese.** Il giorno t usa l'universo del mese di t (scelto con i dati del mese prima, `universo_mensile`), non quello di oggi. Il denominatore
   è il numero di azioni dell'universo del mese con almeno 252 barre e una barra in t.
4. **Definizioni.** B200 = quota con Close > media 200 (stretto); B50 idem. NHL = quota con Close ≥ massimo di 252 barre meno quota con Close ≤ minimo di 252 barre
   (t compreso). `Aday` = quota con Close > chiusura della barra precedente; A10 = media di 10 giorni di Aday (t compreso). S = Adj Close dello SPY ≥ 0,98 ×
   massimo di 252 giorni (Adj Close, per coerenza con i prezzi aggiustati delle azioni). «Sopra 0,5», «sopra 0» sono stretti: uguale cade nell'altro ramo.
5. **Variante 5.** B200(t−63) = il valore di 63 giorni di borsa prima. Se S è vero e B200(t) < B200(t−63) − 0,05 allora p = 0, altrimenti +1.
6. **Variante 6 (Zweig).** Segnale al giorno t se A10(t) > 0,615 e il minimo di A10 sugli 11 giorni t−10..t è < 0,40 («passata da sotto 0,40 a sopra 0,615 entro 10
   giorni»). p = +1 per 63 giorni a partire dal giorno t compreso (t, t+1, ..., t+62); un nuovo segnale rinnova. Eventi indipendenti = inizi di tenuta separati
   da almeno 63 giorni dal precedente inizio.
7. **Variante 7 (capitolazione).** Se B50(t) < 0,10 allora p = +1 per 5 giorni a partire da t compreso (t..t+4); rinnovo come sopra. Eventi indipendenti =
   inizi di tenuta separati da almeno 21 giorni (lettura mia: 5 giorni conterebbero come più eventi lo stesso crollo). Sotto 10 eventi: «non giudicabile», e
   l'esito è «non promettente» perché non passa l'esame scritto (lo dico nel rapporto).
8. **Tempi e costi.** Come scritto: dati alla chiusura di t, ordine all'asta di chiusura di t+1, posizione tenuta da t+1 a t+2, cioè p(t) guadagna il
   rendimento del giorno t+2. Costo 0,01% per lato sul valore scambiato = |peso nuovo − peso derivato|, peso derivato = w(1+R)/(1+wR) (R = rendimento SPY del
   giorno dell'ordine), tassa SEC 0,00206% sul valore venduto, prestito 0 (SPY). Rendimento SPY = Adj Close da `SPY.csv`, chiusura-chiusura; contante rende 0.
   La serie comincia il giorno del primo ordine.
9. **Esame.** `esame.esame` della prova 1 sulla serie giornaliera netta; sconto N = 8 con `conto.sharpe_corretto`; V = dispersione degli Sharpe delle 8
   varianti senza quelle con |t| > 3 (`v_simmetrica`; se ne restano meno di 2 uso tutte e lo scrivo): come le prove 49 e 53. Il numero senza sconto di
   `esame.py` accanto, non ufficiale. «Ogni anno solare positivo»: media annua dei rendimenti giornalieri > 0.
10. **Battere lo SPY.** Come scritto: probabilità ≥ 0,80 **oppure** guadagno per unità di rischio sopra lo SPY (Sharpe più alto) per le varianti fuori/corto;
    riporto le due cose separate. Con la regola dell'11 dicembre (probabilità ≥ 0,80 sempre) lo dico accanto.
11. **Accanto, senza giudicare.** Beta giornaliera, composto 2018/2020/2022, giorni in posizione, numero di cambi (giorni in cui p cambia), correlazione con le
    prove 36, 49 e 53 sui giorni in comune.
12. **Effetto sopravvivenza.** Lo misuro a parte (nel rapporto): quota delle azioni dell'universo di ogni mese senza barre o con meno di 252 barre, quota di
    quelle che poi cessano di essere negoziate, e simboli distinti con barre per anno nell'elenco di Alpaca.

Nessuna variante nuova proposta in questa fase.
