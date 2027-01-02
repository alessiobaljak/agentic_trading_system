# Prova 84: letture scelte e dove sta ogni spesa

Ora di Greenwich, 2 gennaio 2027. Le scelte prese mentre si cercava sono negli anni 2016-2020; il 2021-2024 non è stato letto.

## Letture del terreno
| Ora | Punto | Scelta |
|---|---|---|
| 15:46 | «Al più presto al minuto dopo quello del segnale» | L'ultimo minuto che si conosce comincia alle 18:59 e finisce alle 19:00. Si esegue all'**apertura del minuto delle 19:01**: un minuto intero di attesa. Se manca, il primo prezzo entro le 19:05; se manca anche quello, quella coppia non si tocca. |
| 15:46 | «Un numero per ogni giorno di calendario» prima che il segnale ci sia | Zero nei giorni in cui le medie non sono pronte: le offerte cominciano nel 2016, la ricetta compra dai primi di febbraio 2016. |
| 15:47 | Ore in cui la spesa va per 3 («per 5 minuti») | 5 minuti **prima e dopo** di ogni ora fissa della scheda, più le riunioni del file delle banche centrali. Alle 19:01 di New York non cade nessuna delle ore fisse. |
| 15:59 | Chi compra paga tutta la differenza, chi vende niente | Così nel conto delle ricette (`motore84.py`). Nel banco veloce della ricerca (`valute1.py`) metà e metà: il giro costa lo stesso perché si compra e si vende sempre alla stessa ora. |
| 16:05 | «Minimi veri» | Ordini a multipli di **1.000 unità** della prima valuta su un conto che parte da 10.000 $ (il più piccolo lotto comune fra gli intermediari: **non verificato** sul listino). Senza lotti il risultato cambia di circa un decimo di punto l'anno. |
| 16:05 | Leva «quando si apre» | Somma dei valori in dollari di tutte le posizioni divisa per il conto delle 19:00, al massimo 5,0 dopo gli arrotondamenti. Se le quote volute non ci stanno si riducono tutte insieme. In un giorno senza prezzi alle 19:00 (domenica 29 marzo 2020, l'ora che manca alla fonte) non si tocca niente e la leva può salire sopra 5: è successo una volta per ricetta al massimo, senza ordini. |
| 16:05 | Il «movimento» di un minuto quando mancano prezzi | Un prezzo vecchio più di un'ora non si usa: il salto del fine settimana e dei buchi lunghi **non entra** nel segnale (ma sta nel guadagno delle posizioni aperte). |
| 16:39 | Un salto che non si può fermare | Tetto di 1,5 volte il conto per ogni valuta contro il dollaro: un salto del 20% costa al più il 30%. Messo prima del congelamento guardando la quota massima (fino a 6-7 volte senza tetto), non il rendimento: lo abbassa. |
| 16:10 | Le offerte finiscono il 13 dicembre 2024 | Se nelle ultime 24 ore di mercato manca più di metà dei passi di 5 minuti con offerte, le quote volute sono zero: al ribilanciamento dopo si chiude tutto. Provato tagliando le offerte al 13 dicembre 2020: ultimi ordini il 15. La ricetta 3 non usa offerte e continua. |

## Dove sta ogni spesa (tutte accese, in tutte le ricette)
| Spesa | Dove |
|---|---|
| Differenza fra i due prezzi e commissione | `base.spesa` → `spese.differenza(coppia, 19:01, forti)`, pagata da chi compra (`motore84.conto`, voce `differenza`) |
| Scarto | `spese.scarto(coppia)` a **ogni** ordine, per 3 nelle ore forti (voce `scarto`) |
| Interessi della notte | `spese.notte(coppia, giorno, lato)` su ogni posizione aperta alle 17:00 di New York, mercoledì per tre (giovedì per USDCAD), a ogni giorno di scambio (voce `interessi`) |
| Spesa per 3 | `base.forti` (ore fisse) e `motore84.notizie` (riunioni) |
| Chiusura allargata 16:55-17:00 | dentro `spese.differenza`; nessun ordine in quei minuti |
| Guadagno in dollari | nella seconda valuta, al cambio del momento in cui si conta (`in_usd` in `motore84.conto`) |
| Valutazione di ogni giorno | ultimo prezzo prima delle 17:00 di New York |
| 25 dicembre e 1° gennaio | il loro risultato si somma al giorno di calendario dopo |
| Margine | leva massima 5 quando si apre |
| La differenza misurata dentro le offerte | solo segnale (voto di liquidità), mai spesa |

## Comandi fermati dal blocco
Uno: un comando che, oltre ai miei file, faceva l'elenco della cartella delle offerte (15:45). Non l'ho rifatto: quali anni ci fossero l'ho saputo chiamando `offerte.minuti`. Il resto del comando (leggere `spese.py`, `esame.py`, `coppie.py`) l'ho rilanciato da solo.

## Cose dette nell'incarico che non ho trovato
`forex/ricerca/motore*.py` non esiste: il motore l'ho scritto io (`motore84.py`).
