# Prova 365: ambiguità chiuse prima di ogni rendimento

Scritte il 2 gennaio 2027 alle 08:23 UTC, prima di leggere qualsiasi rendimento. Regole: `REGOLE.md` e `MATTONI.md` (non toccate).
Nessuna scelta cambia la domanda.

## Calendario, dati, tempo
1. Calendario: le sedute di `SPY.csv` dal 4/1/1999 al 31/12/2024. Il rendimento del giorno t (apertura t+1, apertura t+2) porta la data t; gli anni del giudizio sono quelli di t.
   L'ultimo t è la terz'ultima seduta del 2024. La ricerca riceve i dati tagliati al 31/12/2015, quindi il suo ultimo t è la terz'ultima seduta del 2015.
2. Se manca l'apertura a t+1 o t+2 vale la prima apertura disponibile dopo; se la serie è finita, l'ultima chiusura.
3. «Le ultime 10 sedute fuori» del 2011 e del 2015: si tolgono le ultime 10 date t del periodo. La scelta per legame (0,5) usa gli stessi giorni della fitness.
4. Contanti: rendimento di `contanti.py` meno 0,14%/252 al giorno, sulla parte non comprata (anche se un poco negativo a tassi zero).

## Formule
5. Finestre: estrazione uniforme nel logaritmo fra il minimo dell'operazione (2; 3 per la pendenza; 10 per asimmetria, legame e beta) e 252; ritardi fra 1 e 63.
6. «Fonti con prezzo» di `rel(M)`: tutte le otto fonti di mercato, VIX compreso. Il campo `rel` è uno dei campi di `io`; M è estratta a caso fra le otto.
7. `meno(L1,L2)`: due campi diversi fra lO lH lL lC della stessa fonte (azioni: per `io` solo lO e lC). Conta 3 nodi, profondità 2; nello scambio dei rami è trattata come un blocco.
8. Un titolo senza barra è vuoto anche nelle foglie di mercato. `rango_titoli` va da 0 a 1 (pari merito in media; 0,5 con un titolo solo). Dispersioni con il divisore n-1.
   `media_esp` è la media che scorre (peso 2/(w+1)) da quando la serie comincia, vuota se la finestra ha meno dell'80% di valori. `var`, `ritardo`, `diff`: differenza o valore a w o k sedute, senza regola dell'80%.
9. «Profondità libere»: la radice è sempre un'operazione; sotto, ogni nodo non al fondo è foglia con probabilità 0,3. Albero oltre 20 nodi o 6 di profondità: si rifà.
10. Lo scambio di rami produce un figlio solo (il primo genitore col ramo del secondo). «Ramo» può essere anche la radice. Nel cambio di un nodo: un'operazione diventa un'altra con gli stessi tipi di argomenti
    oppure (metà delle volte, se ne ha uno) cambia finestra, ritardo o soglia.
11. Le isole hanno ognuna il suo generatore; le valutazioni delle 4 isole sono spartite su 3 processi (limite di adesso). Il risultato è lo stesso di 4 processi separati.
    L'ultima generazione non genera figli che non sarebbero mai valutati.
12. `p`: media e dispersione su 252 sedute con almeno 200 valori, valore di oggi presente; se la dispersione è zero o sotto un milionesimo della media (rumore di arrotondamento), `p` = 0.
13. «Titoli presenti» nella fitness: con la barra a t. La «non validità» (30%) si conta sui titoli-giorni presenti del 1999-2011. Nella fitness la spesa è lo scarto di prezzo per lato (le tasse di vendita solo nel portafoglio).
14. Stabilità: si moltiplicano tutte le finestre e i ritardi scritti nella formula, entro il minimo dell'operazione e 252 o 63. La finestra fissa di 252 della soglia `sopra` e di `p` non si tocca.
15. Le formule di tutte le isole e generazioni si contano una volta sola per testo.

## Portafoglio
16. Soglia di 50 $: non si apre una posizione nuova sotto 50 $ del conto di quel momento (le posizioni già aperte seguono il bersaglio). Vale per i fondi (la regola è scritta lì); per le azioni di C no.
17. `E` usa la quota dei fondi presenti con s>0; il tetto del 15% taglia l'eccesso senza ridistribuirlo; poi la media dei pesi degli ultimi 5 giorni. σ60 con almeno 48 valori.
18. Versione C: bersaglio di ogni giorno = metà dei pesi di A, più 25% del conto nelle 30 azioni (media a 5 giorni), più SPY venduto per il valore delle azioni a quote intere (prezzo grezzo, per difetto).
    I contanti rendono su 1 meno i comprati: il ricavato della vendita non rende. Gli interessi e il prestito (3%, su 360 giorni di calendario) si contano sui giorni fra le due aperture.
19. Regola SEC 201 sullo SPY: la vendita in più si salta se il minimo del giorno prima è sceso del 10% o l'apertura è già sotto del 10%.
20. Azioni: `correggi()` applicata serie per serie (il nome della serie in `barre_tutte` non è il simbolo). Nella ricerca delle azioni le ultime 10 sedute del tratto di crescita (primo 75%) sono saltate come quelle della fine.
    La matrice comincia il 4/1/2016 anche per le fonti di mercato.

## Caso
21. «Scarto uniforme fra 252 e lunghezza - 252»: nei tratti con meno di 505 righe (impara 2016-2017, applicato 2024) l'intervallo non esiste; lì il margine è un quarto della lunghezza.
    Sorteggi dal generatore del giro in quest'ordine: fondi 1999-2015, fondi 2016-2024, tre tratti che imparano, tre applicati. I tratti applicati di C si spostano ognuno per conto suo.
22. I giri di C sono i primi 10 di A (stessa parte fondi).

## Sconto
23. `n_versioni` = formule diverse del giro vero (fondi, vicine della stabilità, azioni) + 3; `sharpe_versioni` = tutte le formule dei fondi e le vicine, ognuna da sola sul 2016-2024; chi non investe mai vale 0.
24. La serie «strategia meno SPY» passa a `esame` senza `contanti=` (gli interessi si annullano nella differenza).

## Dati e tempi (08:49 UTC, sempre prima di ogni rendimento)
25. Controlli sui dati (`controlli_dati.txt`): nessun fondo oltre il 2% di giorni mancanti, nessuno tolto; azioni 300 per mese in tutti i 105 mesi, 639 serie diverse: la versione C si calcola.
26. Tempi misurati su 2.000 formule a caso (`tempi.py`, 3 processi): fondi 6,7 ms a formula, azioni 24-34 ms. Stima: fondi 21 giri x 78.000 formule = 3,05 ore; azioni 11 giri x 27.000 = 2,5 ore;
    secondo passaggio 0,2; totale circa 5,7-6,0 ore, non oltre 6: restano 25 generazioni per i fondi e 8 per le azioni. Una prova in piccolo di tutta la catena suggerisce che può arrivare a 6-7 ore
    (formule cresciute più grosse, altri lavori accesi): non si cambia niente dopo la partenza.
27. Prima dei rendimenti: tutta la catena è stata provata in piccolo con rendimenti a caso al posto di quelli veri (`dati/p365/tmp/fumo.py`). Alcune operazioni sono state poi riscritte per andare più veloci
    e ricontrollate contro la versione lenta (`controlli_motore.py`: 128 confronti, 708 formule senza sguardo avanti, 0 falliti).

## Dove sta ogni costo di `stock/README.md`
| Voce | Dove |
|---|---|
| Commissione 0 | nessuna voce |
| Tassa SEC 20,60 $ per milione venduto | portafoglio, su ogni vendita (anche quella allo scoperto) |
| Tassa FINRA 0,000166 $ per azione venduta + 0,000003 $ per azione scambiata | portafoglio, con il prezzo grezzo; il massimo di 8,30 $ per ordine non scatta mai con 10.000 $ |
| Scarto 0,02% / 0,05% / 0,10% | portafoglio e fitness, per fondo (regole) e per azione (posto fra le 100) |
| Fuori seduta, aste | non usati: ordini a mercato all'apertura |
| Prestito allo scoperto 3% | versione C, sul valore dello SPY venduto; accanto 0% e 15% |
| Dividendi | prezzi corretti (comprato li incassa, venduto li paga) |
| Adesioni a operazioni volontarie 100 $ | nessuna adesione |
| Debito 6,75% su 360 | versione B (e C se mai sopra il 100%) |
| Margine e tetto del 200% | controllati: si riporta l'esposizione massima |
| Quote frazionarie | ordini «day» all'apertura; lo scoperto a quote intere |
| Barre a volume zero, rettifiche | azioni: tolte le barre a dollari zero, `correggi()` |
