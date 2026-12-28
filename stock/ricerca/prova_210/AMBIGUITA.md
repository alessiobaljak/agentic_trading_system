# Prova 210: ambiguità chiuse prima di ogni rendimento

Scritte il 28/12/2026 alle 14:15 UTC, dopo la lettura dei documenti SEC e prima di scaricare i prezzi del 2006-2015 e di calcolare qualunque rendimento.

## Calendario, entrata e uscita
1. «Ottava seduta prima della scadenza»: l'ottava seduta contando all'indietro, con la scadenza esclusa. Scadenza = la data scritta nel documento, anche quando l'ora è di primo mattino (Lockheed e Fortive alle 8:00, Ecolab alle 00:01), come in `prova_143/scambi.csv`.
2. «Prevista quel giorno»: una proroga o un cambio del tetto annunciati il giorno t si considerano noti alla chiusura di t. La convenienza si guarda una volta sola, alla chiusura del giorno di entrata, con il tetto noto quel giorno (Danaher 2015: scadenza spostata al 9 luglio e tetto alzato a 2,4000 il 25 giugno, entrata il 26 giugno).
3. «Primo modulo» = data di deposito del primo SC TO-I; V2 entra alla chiusura della seduta successiva.
4. Uscita: quinta seduta dopo la scadenza finale (scadenza esclusa), alla chiusura, come nella 143.
5. Fino alla scadenza compresa la posizione vale la chiusura della madre; dopo, rapporto finale per chiusura dell'azione ricevuta.

## Valori delle azioni ricevute
6. Classe B (Chipotle 2006, RGA 2008): classe A meno 5%, sia nella convenienza sia nel valore e nella vendita.
7. Dividendo straordinario della società ricevuta che spetta solo ai soci di prima della fusione e non è ancora staccato: si toglie dal prezzo dell'azione ricevuta finché non è staccato (Leidos 2016, 13,64 $, se il documento lo conferma). Smucker 2008 (5 $): staccato il 26/9/2008, prima dell'offerta: nessuna correzione.
8. Weyerhaeuser 2014: tetto e rapporto in azioni Tri Pointe = quelli in azioni della società staccata per 1,297 (tetto 1,7003 x 1,297 = 2,2053).

## Sconto, tetto e rapporto finale: valgono i documenti
9. La regola 4 chiede di leggerli nei documenti. Dove `prova_143/scambi.csv` dice altro, vale il documento: sconto di Lockheed 2016 e di Ecolab 2020 = 10% (non 7%), Fortive 8%; rapporto finale di CBS 2017 = 5,6796 (nel file della 143 c'è 5,7466, che è il tetto). La riga con 5,7466 si riporta accanto, senza peso.
10. Sconto scritto: Halliburton 7,5%, Procter & Gamble 2008 12% («$1.14»), McDonald's, MetLife, Weyerhaeuser 10%, gli altri 7%.

## Conto e spese
11. Ogni periodo parte con 10.000 $ già tutti nello SPY (senza costo iniziale, come il confronto). Primo periodo 3/7/2006 - 31/12/2015, secondo dal 4/1/2016 al 31/12/2024. SPY a quote frazionarie, dividendi reinvestiti (chiusura rettificata).
12. Azioni = il minore fra 99 e la parte intera di (quota per valore del conto alla chiusura) / prezzo della madre. La quota è sul valore del conto; le spese di acquisto si pagano vendendo SPY. I dividendi della madre (stacco dopo il giorno di entrata e fino alla scadenza) tornano nello SPY quel giorno.
13. «Due offerte insieme»: se entrando ce n'è già un'altra aperta (o due entrano lo stesso giorno), la nuova ha metà quota. Senza debito.
14. SPY 0,02% per lato, tassa SEC 20,60 $ per milione su tutte le vendite, 100 $ pagati il giorno di uscita.

## Condizioni
15. Guadagno per offerta oltre lo SPY = (guadagno netto della posizione, con tutte le spese comprese le due sullo SPY e i 100 $) / soldi impegnati, meno il rendimento dello SPY dalla chiusura di entrata a quella di uscita. t = media / (scarto tipo / radice di n), sulle offerte di V0.
16. Condizione 4: i due periodi = le due serie giornaliere messe in fila; due numeri come in `prova_190/prova.py`, Sharpe oltre i contanti, V dalle 4 versioni, N = 10.
17. Condizione 5: si tolgono le 2 offerte migliori (per guadagno oltre lo SPY) **di ciascun periodo** (lettura più severa); accanto, senza peso, togliendo le 2 migliori in tutto.
18. Condizione 6: per ogni offerta presa da V0, entrata in un giorno a caso dello stesso anno solare (2006: dal 3/7), stesso numero di sedute, senza toccare la finestra (dal primo modulo alla vendita) di nessuna offerta di quella madre, e con l'uscita entro il periodo. Si compra e si vende la madre: spese 0,02% per lato e tassa SEC, **senza i 100 $** (non c'è adesione; lettura più severa), dividendi compresi (serie rettificate). Il confronto è il rendimento annuo del conto; V0 deve stare sopra il 95° centile in tutti e due i periodi.
19. Prezzi 2016-2024: barre Alpaca grezze (senza le barre a volume zero) e dividendi Alpaca più `prova_143/dividendi_mancanti.csv`; 2006-2015: Yahoo (chiusure corrette per i frazionamenti, rimesse al valore di allora moltiplicando per i frazionamenti successivi fino al 31/12/2024).

## Aggiunte del 28/12/2026 alle 14:18 UTC, prima di ogni rendimento
20. **MetLife - RGA esclusa**: Yahoo ha RGA solo dal 12/9/2008, l'entrata di V0 sarebbe a fine agosto. **Weyerhaeuser - Tri Pointe esclusa**: Yahoo non ha più TPH. Motivo indipendente dal guadagno, come il punto 3 delle regole. Restano 6 offerte nel 2006-2015 (McDonald's, Halliburton, Procter & Gamble, Pfizer, Danaher, General Electric): il controllo «almeno 6» passa al limite.
21. Regola 5 (classe B): tocca solo McDonald's; «accanto il conto senza queste due» diventa senza McDonald's.
22. Controllo dei prezzi: 12 prezzi citati nei documenti (MCD, CMG, HAL, KBR, PG, SJM, PFE, ZTS, GE, SYF, DHR, NTCT) coincidono al centesimo con le chiusure Yahoo rimesse al valore di allora.
23. «Per ogni offerta si legge nei documenti» vale anche per le 13 del 2016-2024: la doppia lettura con due frasi è chiesta solo per il 2006-2015; in `eventi.csv` il 2016-2024 ha le frasi trovate (una o due).
24. (28/12/2026 14:20 UTC, prima dei rendimenti) Difetto dei dati: chiesta con `asof=2016-07-11`, la serie di Lockheed di Alpaca finisce il 15/8/2016. Con `asof=2017-06-30` è intera (377 sedute) e nelle 156 in comune è identica: si usa questa.
25. (stessa ora) Danaher 2015 e DuPont 2020 non superano la soglia del 3% alla chiusura dell'entrata di V0 (premio 2,7% e 2,3%): non si entra, come scritto; non si riprova nei giorni dopo.
