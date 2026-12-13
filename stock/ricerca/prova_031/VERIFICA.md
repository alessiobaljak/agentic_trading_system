# Prova 31: le letture delle regole, chiuse prima di ogni calcolo (13 dicembre 2026)

Regole: `REGOLE.md` e `griglia.py` (117 varianti = 111 + 6). Qui sotto ogni punto dove le regole lasciano una scelta, e come la chiudo.
Nessun rendimento è stato guardato. Nessuna scelta è stata fatta per ottenere un risultato.

1. **Più fatti con lo stesso giorno di deposito.** Uso il fatto `EntityCommonStockSharesOutstanding` con il giorno di deposito più recente
   strettamente prima di d; a parità di deposito, la data di riferimento più recente; a parità ancora, il valore più alto (con più classi
   di azioni il dato di copertina può contenerne più di uno: si prende il più grande, e si dichiara). Valori non positivi scartati.
2. **«Giorno di borsa prima di d».** È il giorno di borsa che precede d nel calendario del pannello. Il titolo deve avere il prezzo
   non aggiustato **quel giorno**, altrimenti è escluso («senza prezzo», contato). Il filtro dei 5 $ usa lo stesso prezzo.
3. **a(t) = Close con frazionamenti / Close non aggiustato**: a(f) e a(d) usano l'ultimo giorno con dato **strettamente prima** di f e di d
   (riempimento in avanti senza limite, come scritto nelle regole). Se prima di f non c'è nessun dato (f prima del 4 gennaio 2016, inizio dei
   file, o titolo non ancora quotato): società non ammessa quel mese, contata («senza a(f)»). **Conseguenza dichiarata**: nei primi mesi del 2016
   (fatti depositati prima del 4 gennaio) l'universo è più piccolo di 500; si contano i mesi sotto 400, la regola di arresto è «sotto 400 su
   più del 20% dei mesi» (il calcolo dei rendimenti comincia comunque solo dopo 63 giorni di storia).
4. **Titoli senza il fatto delle azioni** (GOOGL, META e altri con più classi: l'API dei fatti non ha il dato di copertina): non si
   possono mettere in classifica, restano fuori e si contano («senza fatto»). Nessun riempimento a mano. Si dichiara nel rapporto con le
   prime 20 alle tre date.
5. **Il giorno d** è il primo giorno di borsa del mese M nel calendario del pannello (2016-2024); l'universo vale per tutti i giorni del mese M.
   Il mese 2016-01 non ha nessun prezzo prima di d: universo vuoto (come la prova 18, che parte da febbraio 2016). Il controllo «prime 20 a
   2016-01» si fa quindi sul primo mese calcolabile, 2016-02, e si scrive.
6. **Parità nella classifica per valore**: ordine alfabetico del simbolo (nessun effetto reale con valori in dollari).
7. **I fondi**: il bacino dei 1.472 simboli viene dall'universo vecchio, che già esclude i fondi (stessa lista), quindi non c'è altro da escludere.
   Il prezzo minimo 5 $ è sul prezzo non aggiustato del giorno prima di d.
8. **Come cambia il pannello**: stesso `Pannello.da_dati()` della prova 18 (prezzi aggiustati per i rendimenti, gli stessi simboli e
   giorni); sostituisco solo `ammessi` (nuovo universo e almeno 63 chiusure prima di t, come prima) e `top100` (prime 100 per valore di
   borsa nel mese). Nessun altro cambiamento al motore, ai segnali, ai costi, ai pesi.
9. **Parte B**: stesso codice `prova_029` senza modifiche, con il pannello nuovo (le uniche cose che cambiano sono i dati in ingresso). I punteggi
   dei tre modelli si calcolano in tre processi, come nella 29. Le due varianti di cambi «ogni giorno» e «banda 10-20» sono le due della 29
   (ribilancio ogni giorno e banda 20%): corrispondono nell'ordine ridge, segni, alberi.
10. **Costi**: quelli della prova 18. Il file `prova_030/risultati/costi_per_fascia.csv` non esiste: nessuna seconda lettura.
11. **Esame**: come la prova 18: candidata se nessun motivo dell'esame della prova 1 (netto positivo, ogni anno positivo, t robusto almeno 3,
    probabilità semplice almeno 0,80), probabilità con lo sconto (N = 234, V = dispersione degli Sharpe delle 234, cioè i 117 nuovi
    più i 111 della prova 18 e i 6 della 29 letti dai loro file dei risultati) almeno 0,80, beta su SPY fra -0,3 e +0,3, Sharpe più alto dello SPY
    e probabilità di battere lo SPY almeno 0,80. In più il numero con N = 117 e V dei 117 nuovi, solo per informazione.
12. **Confronto con l'universo vecchio** (solo per capire): differenza di Sharpe netto nuovo - vecchio sulla variante corrispondente
    (stesso nome); mediana, quante migliorano, conto per famiglia.
13. **Confronto con RSP**: media a pesi uguali dei rendimenti giornalieri (prezzi aggiustati del pannello) dei titoli ammessi del nuovo
    universo e del vecchio, per anno, correlazione con RSP. RSP non è in casa: lo scarico con il caricatore ufficiale `barre_alpaca`
    (tagliato al 2024). Se non si scarica, lo scrivo e il confronto resta vuoto (non cambia le regole).
14. **Misura del limite del bacino**: per ogni mese, quante delle 500 del nuovo universo non sono fra le 500 per scambi del vecchio
    (cioè hanno rango di scambi sopra 500 o prezzo sotto 5 $ il mese prima).
15. **Senza CIK**: conto per anno dei simboli del bacino senza CIK e la loro quota degli scambi in dollari del bacino (volume x prezzo medio
    dei giorni del pannello).
16. **Registro delle varianti** `varianti.csv` in sola aggiunta, con la stessa forma di quello della 18 più le colonne del confronto.

17. **Il verso del fattore S (errore di scrittura nelle regole, trovato dal test su AAPL prima di ogni rendimento).** Le regole dicono
    S = a(f) / a(d) con a = Close con frazionamenti / Close non aggiustato. Con questa definizione a vale meno di 1 prima di un
    frazionamento (AAPL 4:1: a = 0,25 il 31 luglio 2020, 1 dopo): a(f)/a(d) = 0,25 darebbe le azioni divise per 4 invece che moltiplicate
    (valore di AAPL di settembre 2020: 138 miliardi invece di 2.200). Lo scopo scritto («solo i frazionamenti fra f e d») e l'unità
    del fatto richiedono **S = a(d) / a(f)**: uso questo. Non cambia nient'altro; la definizione di a resta quella scritta.

Esito delle letture: nessuna cambia in modo prevedibile l'esito della prova; le due che toccano l'universo (punti 3 e 4) sono dichiarate e
misurate nel rapporto. Si procede.
