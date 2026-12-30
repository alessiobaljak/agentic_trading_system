# Prova 233: comprare quello che comprano i piccoli investitori (dagli scambi uno a uno)

Scritte il 30 dicembre 2026, prima di ogni calcolo di rendimento. Nessun risultato di questa idea è stato guardato.

## Perché dovrebbe funzionare
Boehmer, Jones, Zhang, Zhang, «Tracking Retail Investor Activity», Journal of Finance 76 (2021), 2249-2305
(https://ideas.repec.org/a/bla/jfinan/v76y2021i5p2249-2305.html). Gli ordini dei piccoli sono eseguiti fuori borsa con un piccolo
miglioramento di prezzo sotto il centesimo, quindi si riconoscono. Nel lavoro, le azioni che i piccoli hanno comprato di più in una
settimana rendono circa 0,10% in più delle più vendute la settimana dopo: comprano contro il movimento e forniscono liquidità a chi ha
fretta. Il campione del lavoro è 2010-2015: il 2016-2024 è tutto successivo. **Avvertenza**: studi successivi discutono quanto il
metodo riconosca davvero i piccoli e se l'effetto tiene (non letti: non verificato).

Parenti (solo il nome): prove 51 (vendite allo scoperto FINRA), 116 (mercati oscuri e SPY). Domanda nuova: il verso degli ordini
piccoli di ogni azione, dagli scambi uno a uno, dato mai usato.

## Dati
* Scambi di Alpaca (`/v2/stocks/{simbolo}/trades`, feed «sip», dal 2016), gratis. Controllo del 30 dicembre 2026
  (`stock/ricerca/prova_232/prova_scambi.py`): per titoli medi 1-3 pagine da 10.000 al giorno, con codice «D» (fuori borsa) e prezzi
  sotto il centesimo presenti sia nel 2016 sia nel 2024.
* **Peso**: 200 titoli per circa 2.260 giorni sono circa 450.000 giorni-titolo, 500.000-900.000 richieste: **alcuni giorni di
  scarico** con il limite condiviso di Alpaca. Si scarica a pezzi, riprendibile, si tengono solo le somme del giorno (volume e numero
  di acquisti e vendite). Se lo scarico non si completa non si danno rendimenti parziali.
* Universo e prezzi: barre giornaliere Alpaca, `simboli_noti()`, `correggi()`, volume zero buttato, solo società (`attacca()`);
  SPY totale da Yahoo; contanti da `stock/ricerca/contanti.py`. Niente dopo il 31 dicembre 2024.

## Universo
Ogni primo giorno di borsa del trimestre: le azioni dal posto 501 al 700 per mediana di (prezzo per volume) nei 63 giorni precedenti,
prezzo grezzo almeno 5 $.

## Segnale (noto la sera dell'ultimo giorno della settimana)
Scambi in seduta 9:30-16:00 con codice «D». Frazione di centesimo del prezzo: fra 0,6 e 1 (esclusi gli estremi) = acquisto di un
piccolo; fra 0 e 0,4 (esclusi) = vendita; il resto si scarta. Squilibrio della settimana = (volume comprato meno venduto) diviso
(comprato più venduto). Servono almeno 100 scambi riconosciuti nella settimana.

## Conto, entrata e uscita
10.000 $. SPY sempre al 100%, più 40% comprato nelle 20 azioni con lo squilibrio più alto e 40% venduto allo scoperto nelle 20 più
basse (200 $ a titolo). Entrata all'asta di chiusura del **primo giorno** della settimana dopo il segnale, uscita alla stessa asta una
settimana dopo; si scambia solo la differenza netta. Quote intere arrotondate in giù sui 10.000 $; le posizioni non aperte si contano.

## Spese (`stock/README.md`)
Scarto 0 nelle aste; 0,0043 $ per azione per lato; tassa SEC 20,60 $ per milione venduto; FINRA 0,000166 $ per azione; prestito 3%
l'anno; dividendi pagati sul corto; debito 6,75% sui lunghi oltre il 100%, ricavato dei corti non compensato; margini e chiusura
forzata. Accanto, come informazione: scarto 0,05% per lato e le 20+20 senza SPY.

## Versioni (tre, fissata la V1)
* **V1 (fissata)**: squilibrio per volume, tenuta una settimana.
* V2: squilibrio per numero di scambi, tenuta una settimana.
* V3: squilibrio per volume, tenuta quattro settimane (un quarto del capitale nuovo ogni settimana; qui le quote intere si
  contano sul titolo sommato e le posizioni non aperte si riportano).

## Lettura, scritta prima (tutte, sulla V1)
1. Criterio del proprietario: più dello SPY degli stessi giorni con discesa peggiore non superiore.
2. Le due probabilità di battere lo SPY almeno 0,80 (`confronto_spy`; serie differenza con `n_versioni=3`).
3. 100 giri con lo squilibrio mescolato fra le azioni di ogni settimana: il criterio 1 passa al massimo in 5 su 100.
4. Esame intero (`stock/ricerca/giudizio.py`, `contanti=`, le tre versioni): al massimo un anno in perdita oltre gli interessi, t
   robusto da 3, probabilità da 0,80.

Prima dei rendimenti si riporta solo, come controllo del dato: quota degli scambi riconosciuti per anno.

## Il 2025-2026
Solo dopo passaggio e revisione, stesso codice, V1: più dello SPY con discesa non superiore, netto positivo, Sharpe almeno la metà.

## Cosa la fa fallire
Effetto piccolo (circa 5% l'anno lordo sui due lati nel lavoro) mangiato da prestito e spese; riconoscimento sbagliato dei piccoli,
soprattutto dopo il 2020; prezzi sotto il centesimo cambiati dalle prassi dei grossisti; lato corto non apribile con quote intere.
