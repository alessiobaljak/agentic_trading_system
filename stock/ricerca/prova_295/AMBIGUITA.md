# Prova 295: ambiguità chiuse prima di ogni rendimento

Scritte il 31 dicembre 2026 alle 12:30 (ora universale), prima di scaricare i testi e prima di ogni rendimento. Lettura più ovvia.

1. **Frase cercata.** Si cercano sia "raise substantial doubt about" sia "raises substantial doubt about" (singolare: stessa frase, stesso giudizio). Solo 10-K e 10-KT originali, non le correzioni (10-K/A). "going concern" si controlla nel testo del documento.
2. **Giudizio del revisore (regola di codice, `testi.py`).** La frase sta in un paragrafo scritto con le parole del revisore («have been prepared assuming that ... going concern», poi il rinvio alla nota), non negata e non nelle note («which contemplates», «we have concluded», «management»).
3. **Chiusura da 3 $ e scambi.** Chiusura grezza della seduta prima del giorno di deposito; mediana degli scambi delle 60 sedute prima del deposito (almeno 20).
4. **«Primo».** Fra i 10-K originali della società nell'indice della SEC, i due depositati prima: ne deve esistere almeno uno e in nessuno dei due c'è il giudizio. Se uno dei due non contiene la frase (non compare nella ricerca) non ha il giudizio.
5. **Entrata e uscita.** Entrata: chiusura della seconda seduta con data dopo quella di deposito. Uscita: chiusura della 252esima seduta dopo l'entrata. Se la serie non ha barre quel giorno ma continua, vale l'ultima chiusura. Se il giorno d'entrata non ha barre, la posizione non si apre.
6. **Prezzo d'asta.** Entrata e uscita con il prezzo ufficiale dell'asta di chiusura di Alpaca; dove manca, la chiusura della barra del giorno.
7. **Quote V1.** Ogni titolo min(5%, 1/n) del conto, n = posizioni aperte. Fino a 20 posizioni si apre il 5% e non si ritocca; sopra 20 (e nel giorno in cui si torna a 20 o meno) tutti i corti si riportano a min(5%, 1/n) nei giorni con un'entrata o un'uscita.
8. **IWM.** Portato al valore dei corti nei giorni con un'entrata o un'uscita e alla prima seduta di ogni mese.
9. **V2.** SPY al 100% (riportato al 100% negli stessi giorni), corti min(2,5%, 0,5/n), IWM pari ai corti.
10. **V3.** «Da lotteria»: chiusura sotto la mediana e variabilità (deviazione dei rendimenti di 60 sedute, almeno 20) sopra la mediana degli eventi di V1 entrati nei 365 giorni prima; servono almeno 10 eventi prima, se no si scarta.
11. **Periodo.** Il conto va dal 4 gennaio 2016 al 31 dicembre 2024; in contanti fino alla prima entrata. Le posizioni aperte a fine 2024 si valutano alla chiusura.
12. **Universo.** Serie con una società della SEC quel giorno (`attacca_serie`), senza fondi (nome, elenco dei fondi) e senza SIC 6770 e 6221; niente quote unite, diritti, warrant, privilegiate. Di una società con più serie vale la più scambiata.
13. **Segnale rimescolato.** Per ogni evento un titolo dell'universo dello stesso giorno (giorno prima del deposito) con chiusura e mediana degli scambi nello stesso quinto. Solo V1, 200 giri, passa al massimo 10.
14. **Contanti.** Interessi (buoni a 3 mesi) sul conto proprio non investito in lunghi, max(0, conto meno lunghi); il ricavato dei corti non rende e non riduce il debito.
15. **Margine.** Sotto il minimo si chiude tutto alla chiusura del giorno (come nella prova 272); quelle posizioni non si riaprono.
16. **Cambio di simbolo.** Se la serie finisce e la stessa società ne ha un'altra che comincia entro 10 sedute con chiusura grezza entro il 20%, la posizione continua lì.
17. **Due probabilità.** (a) Sharpe della strategia sopra quello dello SPY; (b) serie differenza (strategia meno SPY) con lo sconto per le 3 versioni. Giorni efficaci mai sopra i giorni veri.
18. **Prestito difficile.** Sul passato non c'è il segno di prestabilità: non si scarta nessuno; si riporta quanti sono prestabili oggi su Alpaca.

19. **Società veicolo** (aggiunto alle 14 ora universale, dopo la lettura dei testi e prima di ogni rendimento). Il codice SIC della ricerca è quello di oggi: chi allora era una società veicolo e poi si è fusa passa il filtro. Si esclude anche il giudizio che dipende dalla fusione da completare (frasi nel codice, `VEICOLO` in `testi.py`).

20. **Due scelte dopo il controllo dei casi scartati** (14:15 ora universale, nessun rendimento calcolato). La negazione vale solo se è accanto alla frase («does not raise»): prima scartava per errore un giudizio. La formula «has stated that substantial doubt exists» non è la frase delle regole e non conta; il conteggio con lei dentro è nel rapporto e non cambia l'esito.

## Dove sta ogni costo di `stock/README.md` (in `conto.py`)
* Commissione Alpaca 0: nessuna voce. Aste 0,0043 $ per azione per lato, tassa SEC e tassa FINRA sulle vendite: funzione `spese()`. Scarto nelle aste 0.
* Prestito 3% sul valore dei corti, ogni giorno di calendario (a parte 0% e 15%). Dividendi: dentro i prezzi corretti (chi è venduto li paga).
* Debito 6,75% su 360 giorni sui lunghi oltre il conto. Margine dei corti e dei lunghi con chiusura forzata. Quote intere allo scoperto. Interessi sui contanti: punto 14.
* Adesione a operazioni volontarie (100 $): non applicabile (nessuna adesione).
