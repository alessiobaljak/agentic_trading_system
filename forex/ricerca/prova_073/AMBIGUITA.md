# Prova 073: letture scelte prima di ogni rendimento

Scritte il 2 gennaio 2027 alle 10:55 UTC, prima di scrivere il programma e prima di ogni calcolo. Nessuna cambia la domanda.
Programma degli autori letto (mai eseguito): `LimitOrders/CoastlineTrader.java`, `Runner.java`, `LocalLiquidity.java`, `LimitOrder.java`, `AlphaEngine.java`, `Tools.java`.

## Letture
1. **Toccato e passato.** «Toccato»: il prezzo di HistData arriva a L (acquisto: prezzo <= L; vendita: prezzo >= L), lo stesso prezzo che vedono i segnali e il punto (b). «Passato»: la condizione scritta con diff (acquisto: prezzo*(1+m) <= L*(1-diff); vendita: prezzo >= L*(1+diff)).
2. **Attesa su un ordine, salto oltre l'ordine opposto.** Se durante l'attesa un salto del prezzo passa l'ordine opposto (che è anche lui in attesa sul mercato), quello si esegue normalmente. Per ogni prezzo: prima si guarda se un ordine è passato (acquisto, e solo se no la vendita), poi il ritorno (b), poi se un ordine è toccato.
3. **Fascia 16:55-18:00.** Un acquisto passato dentro la fascia non è eseguito e resta «toccato»: l'operatore aspetta; dopo le 18:00 si esegue a L se il prezzo è ancora oltre, altrimenti vale (b).
4. **Ordine rifiutato dal tetto.** Si toglie quell'ordine; per lo stesso prezzo si prosegue con i passi 5 e 6 (se il contatore in uso ha avuto un evento, anche durante l'attesa, ordini rimessi). Quota dei rifiutati = rifiutati / (aperture e aggiunte eseguite + rifiutati).
5. **Tetto.** 104 unità per coppia sulla somma delle grandezze aperte degli otto operatori (uguale per l'unità 0,2% e per l'unità 4,8%: un solo calcolo per coppia serve gruppo e coppia da sola).
6. **Quantità.** Le grandezze sono tutte multiple di 0,025: si contano in numeri interi, così le soglie 15 e 30 non dipendono dagli arrotondamenti.
7. **Pezzi richiudibili.** Fissati dal livello dell'ordine (quando si mette e quando si sposta). Senza pezzi non si controlla l'obiettivo. L'obiettivo è confrontato col guadagno al prezzo di HistData, senza spese.
8. **Chiusura a mercato.** Chi compra riceve prezzo*(1-scarto); chi vende paga prezzo*(1+m)*(1+scarto).
9. **Notizie forti.** Minuti da 5 prima a 5 dopo le ore fisse di `forex/README.md` (8:30, 10:00, 14:00 di New York; 7:00 di Londra dal 2020, 9:30 prima, 12:00; 13:45 di Francoforte fino a giugno 2022, 14:15 da luglio) in ogni giorno feriale, e di tutte le riunioni di `banche_centrali.csv`, per tutte le coppie (lettura più larga).
10. **Dollari.** Pezzo di grandezza s = s unità di conto al momento dell'entrata. Al momento t vale s * q(t)/q(entrata), q = `dati.in_dollari` della seconda valuta nel giorno di scambio; valori mancanti portati avanti.
11. **Serie.** Conto alla fine di ogni giorno di `calendario()` (17:00 di New York); il numero del giorno è la variazione in frazione del conto di partenza (unità fissa); `esame` la compone. I movimenti della domenica sera vanno nel lunedì, quelli del 25 dicembre e 1° gennaio nel giorno dopo.
12. **Interessi.** Su ogni pezzo aperto alla fine del giorno, sul valore al prezzo e cambio di quel giorno, con `spese.notte`; i giorni senza prezzi contano lo stesso.
13. **15 gennaio 2015.** Calcolo a parte per le 24: contatori dal 2014, ordini dal 1° gennaio 2015, interessi a zero; notizie: solo le ore fisse (le riunioni del 2015 non ci sono).
14. **Quota per valuta.** Il risultato di ogni coppia va metà a ciascuna delle due valute (le quote sommano a 100).
15. **Esposizione netta, leva.** Netta per valuta: posizioni di fine giorno, ai valori d'ingresso. Leva: valore aperto d'ingresso di tutte le coppie minuto per minuto.
16. **Discesa dentro il giorno.** Conto valutato alla chiusura di ogni minuto.
17. **Dentro il minuto** si percorrono tutti i passi di al massimo 0,005% (nessun passo saltato).
18. **Prezzo a caso.** Le candele vengono da 12 prezzi di 5 secondi. Nel confronto sulle 20 serie, i prezzi di 5 secondi si danno uno per uno, senza passi intermedi.
19. **Lira.** Accanto, 20 punti l'anno in più sui pezzi comprati di USDTRY ed EURTRY.
20. **File delle operazioni.** Se oltre 10 MB in tutto, si salva la sola V1 riassunta per coppia, mese e soglia.

## Dove sta ogni spesa di `forex/README.md`
| Spesa | Nel calcolo |
|---|---|
| Differenza fra acquisto e vendita (tabella per ora, con l'allargamento 16:55-17:00) | `motore.cpp`: condizione di esecuzione degli ordini in attesa; chiusure a mercato di chi vende e valore dei suoi pezzi aperti. Da `spese.differenza` minuto per minuto (`calcolo.py`) |
| Commissione 0,007% a giro | 0,0035% sul valore a ogni ordine, `motore.cpp`; dentro `diff` solo per la condizione di esecuzione, tolta da `m` |
| Scarto | chiusure a mercato dell'obiettivo, `motore.cpp` (da `spese.scarto`); sugli ordini in attesa vale il passaggio di diff, più severo dello scarto |
| Notizie per 3 | `calcolo.py`, argomento `forti` di `spese.differenza`; lo scarto per 3 nelle stesse finestre |
| Interessi della notte con margine e notte tripla | `spese.notte` a ogni fine giorno (`calcolo.py`), margine contato anche a parte |
| Niente acquisti in attesa 16:55-18:00 | `motore.cpp` |
| Lira, 20 punti in più | accanto, sui pezzi comprati |
| Guadagno in dollari | cambio del giorno (lettura 10) |
