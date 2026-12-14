# Prova 53: verifica delle regole (14 dicembre 2026, PRIMA di calcolare i rendimenti)

Ho letto `REGOLE.md` (commit 879d1dc dato dal brief; il log di git per questa cartella è bloccato dal controllo dell'area, quindi non l'ho
verificato io), `dati_comuni.py`, `prova_001/esame.py`, `prova_018/conto.py`, `vault.py` e, come modello di calendario e di conto, la prova 49.
Dati scaricati con `scarica.py` (FRED, senza chiave; righe fino al 31/12/2024, il 2025-2026 non è scaricato). Prima di scrivere questo file ho
guardato solo date e conti di righe, mai prezzi o rendimenti.

Fatti sul dato: WALCL, WTREGEN e WRESBAL 834 settimane, dal 07/01/2009 al 25/12/2024, tutte mercoledì, passo sempre 7 giorni (nessun buco), nessun
valore vuoto. RRPONTSYD: giornaliero, primo valore 04/12/2009 (0,18 miliardi), tanti giorni vuoti (festivi e prima del 2013 la serie è rada), ultimo
31/12/2024; 2.830 valori, il massimo 2.554 miliardi (quindi miliardi, da moltiplicare per 1.000).

Nessuna ambiguità cambia l'esito in modo ovvio. Le scelte che pesano, tutte mie letture dichiarate:

1. **Giorno di pubblicazione (punto chiave).** Il mercoledì t è la data a cui il dato SI RIFERISCE, non il giorno in cui è noto. Pubblicazione = il
   **giovedì dopo t, alle 16:30**; se quel giovedì è festa federale americana (calendario federale di pandas), il primo giorno feriale dopo che non
   sia festa (non so la data vera: dichiarato). Il segnale non si usa mai dal mercoledì né nel giovedì di pubblicazione (16:30 è dopo l'asta di
   chiusura delle 16:00): l'ordine è all'asta di chiusura del **primo giorno di borsa strettamente dopo il giorno di pubblicazione**, cioè il
   venerdì, o il lunedì se il venerdì è chiuso (Venerdì Santo) o se la pubblicazione è slittata al venerdì (settimana del Ringraziamento).
   Il peso nuovo guadagna dal giorno di borsa dopo l'ordine; il rendimento del giorno dell'ordine usa il peso vecchio. Il giorno di borsa è
   quello delle date di `SPY.csv`.
2. **Uscita.** Ogni posizione è tenuta fino all'asta di chiusura del venerdì della settimana dopo (venerdì nominale = mercoledì t + 9 giorni), o,
   se quel venerdì non è di borsa, l'ultimo giorno di borsa prima (come dice la regola, alla lettera). Di solito l'uscita coincide con l'ordine
   nuovo (stesso giorno: un solo scambio, dal peso derivato al peso nuovo). Se l'ordine nuovo viene dopo l'uscita (Venerdì Santo, Ringraziamento)
   la posizione resta a zero per quel tratto e si paga uscita e rientro; li conto e li dichiaro (poche settimane l'anno). Ultima posizione
   (decisione del 26/12/2024): tenuta fino al 31/12/2024 senza uscita.
3. **Liquidità netta.** `L = WALCL − WTREGEN − 1000 × RRPONTSYD`, tutto in milioni. Il RRP del mercoledì t, se vuoto: l'ultimo valore non vuoto
   precedente (qualsiasi distanza); se non esiste nessun valore precedente (prima del 04/12/2009) vale 0 (dichiarato, irrilevante: serve solo per le
   finestre che finiscono ben prima del 2016, e le prime finestre di 156 settimane valide cadono comunque nel 2012-2013).
4. **Finestre.** «t−13 settimane» = 13 osservazioni settimanali prima (verificato: nessun buco). `D > 0` stretto; `D = 0` va nel ramo «altrimenti».
   `zD13`: gli ultimi 156 valori di D13 che finiscono in t, t compreso (media e deviazione con ddof 1; servono tutti i 156, altrimenti NaN).
   Come nella prova 49. Con partenza dati nel 2009 il primo z c'è nel 2012: nessun peso mancante dal 2016. `zT4` allo stesso modo sul TGA (WTREGEN)
   a 4 settimane. Variante 8: `p = 0` se `zT4 > 1` stretto, altrimenti 1.
5. **Conto dei rendimenti.** SPY `Adj Close` (dividendi compresi) da `SPY.csv`, chiusura-chiusura; la parte non investita rende 0 (nessun interesse
   sul contante); prestito del corto 0 (regola); nessun interesse né rimborso sul corto. Costo: 1,5 punti base per il valore scambiato, valore
   scambiato = |peso nuovo − peso derivato|, peso derivato = w(1+R)/(1+wR) (come la prova 49); tassa SEC 0,00206% sul valore venduto (peso che
   scende, compreso il corto che aumenta). Mai leva sopra 1: i pesi sono già in [−1, +1].
6. **Periodo.** Si negozia e si giudica dal 04/01/2016 (primo ordine con giorno ≥ 04/01/2016: la pubblicazione del 31/12/2015 dà l'ordine del
   04/01/2016) al 31/12/2024. La serie giornaliera comincia nel giorno del primo ordine.
7. **Esame.** `esame.esame` della prova 1 (N = 1, 252 giorni, ritardi 20) sulla serie giornaliera netta, SPY sugli stessi giorni. Probabilità
   «che non sia fortuna» con sconto N = 8 come nella prova 49: `conto.sharpe_corretto` con i giorni efficaci del t robusto, N = 8 e V =
   dispersione degli Sharpe delle 8 varianti senza quelle con |t| sopra 3 (`v_simmetrica`; se ne restano meno di 2 uso tutte le 8 e lo scrivo). Il
   numero di `esame.py` (N = 1) lo riporto accanto, non ufficiale. «Ogni anno solare positivo»: media annua dei rendimenti giornalieri > 0 (accanto
   anche il composto); 2016 e 2024 contano come anni interi (nessun peso mancante).
8. **Battere lo SPY.** Come scritto: probabilità di battere lo SPY ≥ 0,80 **oppure**, per le varianti con corto o fuori dal mercato (tutte le 8
   hanno almeno qualche tratto fuori o corto: lo controllo e lo scrivo), Sharpe più alto di quello dello SPY. Riporto separate le due cose, così
   si vede quale delle due ha deciso.
9. **Accanto, senza giudicare.** Beta giornaliera (regressione sullo SPY), composto netto di 2018, 2020, 2022 uno a uno, rendimento annuo composto
   senza i giorni del 2020 e 2022, numero di cambi (volte che il peso cambia da un ordine al successivo), correlazione giornaliera con le prove 36
   (`serie_nette.csv.gz`), 40 (idem) e 49 (`rendimenti_giornalieri.csv`) sui giorni in comune.
10. **Registro.** `risultati/varianti.csv` (come chiede il brief), in sola aggiunta; ogni variante, anche fallita, una riga: commit, seme (nessun
    caso casuale: «nessuno»), parametri, impronta, scala di tempo (settimane: 52 decisioni l'anno, conto sui giorni di borsa), misure, esito.
11. **Test.** `test_prova053_calendario.py`: ritardo giovedì → venerdì (il segnale del mercoledì non vale prima del venerdì), giovedì festa → lunedì,
    venerdì chiuso → uscita il giovedì, conversione del RRP da miliardi a milioni, z senza sguardo avanti.
12. **Limite del dato** (dichiarato nelle regole): FRED serve il valore di oggi, non la prima pubblicazione; non verificabile con ALFRED.
13. **Lezione dell'allineamento mensile** non pertinente (conto giornaliero, settimane già sui giorni di borsa dello SPY).

Nessuna variante nuova proposta in questa fase.
