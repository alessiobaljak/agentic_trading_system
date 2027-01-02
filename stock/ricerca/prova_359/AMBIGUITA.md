# Prova 359: ambiguità chiuse prima di ogni rendimento

Chiuse il 2 gennaio 2027 fra le 03:04 e le 03:12 (ora universale), prima del primo rendimento (registro delle versioni: 03:13). Quando sono state scritte c'erano solo i conteggi dei casi; le aggiunte ai punti 9 e 20 sono venute dal controllo dei prezzi, senza rendimenti.

## Calendario e prezzi
1. **Periodo del conto**: tutte le sedute dal 4 gennaio 2016 al 31 dicembre 2024 (date di `SPY.csv`); fra una finestra e l'altra contanti. Lo SPY «degli stessi giorni» è lo SPY su tutte quelle sedute, senza spese.
2. **E meno 14 giorni**: ultima seduta non oltre quella data di calendario. Se in mezzo c'è una festa le sedute sono nove: vale la data. Uscita della seconda gamba: quinta seduta dopo E.
3. **Prezzo dell'asta**: le regole dicono di usare `barre_tutte`, quindi vale la chiusura della barra giornaliera (corretta con `correggi()` per il rendimento, grezza per contare le quote). Le aste di chiusura di Alpaca si scaricano solo per controllare.
4. **Dividendi**: sono dentro i prezzi corretti («all») di nomi, IWM e SPY: chi è comprato li incassa, chi è venduto li paga.

## Quote
5. `n` = numero dei nomi della finestra (dopo il tetto di 25), anche se poi uno si salta.
6. **Quote intere decise il giorno prima** (`stock/README.md`): quota di ogni nome x conto della seduta prima / chiusura grezza della seduta prima, per difetto. Se i prezzi salgono e si passa il 100%, si paga il debito; si riporta il massimo investito.
7. **IWM**: quote intere = somma (quote x chiusura del giorno prima) dei nomi davvero aperti / chiusura grezza di IWM del giorno prima.
8. **Nome senza barra il giorno d'ingresso** (comprato, uscito di borsa o sospeso): quella gamba non si apre (si sa alla chiusura). Senza barra in uscita: ultima chiusura, spese pagate lo stesso.
9. **Regola SEC 201**: `barre_tutte` non ha il minimo del giorno, quindi si prende dalle barre giornaliere grezze di Alpaca. Si salta la vendita allo scoperto del nome se in E oppure in E meno una seduta il minimo è stato almeno il 10% sotto la chiusura precedente. In E la restrizione scatta durante la seduta e si vede subito: non è uno sguardo in avanti (l'ordine non passerebbe). Vale solo per le vendite allo scoperto; la stessa regola si applica a IWM venduto. Il minimo si confronta col prezzo corretto (così un frazionamento non sembra un crollo); se Alpaca non ha il minimo si usa la sola chiusura.
   Due nomi (DBGI, EMPD a dicembre e settembre 2021) hanno un buco in `barre_tutte` mentre Alpaca li ha scambiati: vale il punto 8 (non si aprono), senza riempire il file di casa.

## Soldi, spese e dove stanno nel codice (`calcolo.py`, funzione `gira`)
10. Commissioni 0. Tassa SEC 20,60 $ per milione venduto; tassa FINRA 0,000166 $ per azione venduta (massimo 8,30 $) più 0,000003 $ per azione per lato; asta 0,0043 $ per azione per lato: tutte in `spesa()`.
11. Scarto per lato: 0,05% sui nomi, 0,02% su IWM e SPY: in `spesa()`.
12. Prestito 3% l'anno sul valore della chiusura prima di ogni titolo venduto (nomi e IWM), per giorni di calendario su 360.
13. Debito 6,75% l'anno su 360 sulla parte dei comprati oltre il conto; il ricavato dei corti non lo riduce.
14. Interessi sui contanti (buoni del Tesoro, `contanti.py`) solo su conto meno valore dei comprati, se positivo; il ricavato dei corti non rende.
15. Margine dei corti e dei comprati (25%, fondi 30%, corti sotto o sopra 5 $) controllato ogni chiusura; sotto il minimo si chiude tutto a quella chiusura.
16. Adesioni a operazioni volontarie: nessuna (non si aderisce a niente).

## Versioni e accanto
17. **C**: SPY in quote intere comprato la prima seduta; nella prima gamba si vende SPY per il valore dei nomi comprati e si ricompra all'uscita. Il resto per arrotondamento è in contanti.
18. «Ogni versione senza la copertura»: A e B senza IWM (C non ha coperture). Informazione.
19. **Senza i nomi non vendibili** (regole) e **senza i nomi non facili da prestare** (incarico): elenco di oggi `titoli_alpaca.csv`; chi non c'è conta come no. Quota ricalcolata sui nomi rimasti. Informazione.
20. **Segnale rimescolato**: si tolgono fondi (dal nome) e titoli di prova della borsa; i quinti sono quelli della mediana degli scambi fra tutte le serie ammesse a quella classifica; una serie che parte nella prima settimana del 2016 conta come quotata da oltre 365 giorni (i dati cominciano lì: altrimenti nel 2016 non ci sarebbe nessuno); niente ripetizioni nella finestra e niente nomi veri della finestra; la serie deve avere una barra negli ultimi 5 giorni di calendario fino alla classifica (viva). Stesse spese e stessa regola 201.
21. **Due probabilità**: (a) Sharpe oltre i contanti sopra quello dello SPY; (b) serie differenza strategia meno SPY, con lo sconto per le tre versioni (gli Sharpe delle tre differenze). Giorni efficaci riportati anche col tetto dei giorni veri.
22. **Più dello SPY con discesa non peggiore**: rendimento composto l'anno del conto (interessi compresi) e discesa più grande delle chiusure.
23. **Conteggio**: rifatto con `conta.py`, elenco identico (458 casi, 342 posizioni, 25 finestre, 22 con almeno 5). Il legame serie-società di `legame_tutte` usa anche moduli depositati dopo: serve solo a dare un nome alla serie, non a scegliere. Resta il limite già scritto nelle regole.
