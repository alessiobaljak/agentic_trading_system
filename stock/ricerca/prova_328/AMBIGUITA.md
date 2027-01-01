# Prova 328: letture delle regole, chiuse prima di ogni rendimento

Scritte il 1° gennaio 2027 alle 05:20 UTC, prima di ogni calcolo.

## Segnale e universo
1. Il segnale usa i dati fino alla penultima seduta di ottobre (la «seconda» delle due vie). Universo, prezzo almeno 5 $, media 60 giorni e rendimento da inizio anno sono tutti di quella seduta.
2. «Rendimento dall'inizio dell'anno»: chiusura corretta della penultima seduta di ottobre diviso l'ultima chiusura dell'anno prima (cercata nelle ultime 10 sedute). Chi non l'ha (quotato durante l'anno) è fuori. Nel 2016 i prezzi cominciano il 4 gennaio: la base è la prima seduta del 2016.
3. «Media 60 giorni»: somma del controvalore delle ultime 60 sedute diviso 60 (chi è quotato da meno pesa meno). Barre a volume zero tolte.
4. «Società americane senza fondi quotati e chiusi»: la classificazione di `prova_282/universo.py` (codice, non risultati): fuori fondi, ricevute ed estere (moduli 20-F e 40-F), warrant, unità, privilegiate, settori 6221, 6722, 6726. I nomi di Alpaca sono quelli di oggi.
5. Legame società: `legame_tutte.parquet`. Doppioni della stessa serie (stesso giorno, stesso controvalore e stesso prezzo): contano una volta. Due classi di azioni sono due titoli.
6. Prezzi: `barre_tutte.parquet`, corretti come in `rettifiche.correggi()` (applicata serie per serie col simbolo).
7. V2: il segnale è la chiusura del 30 settembre (ultima seduta), universo a quel giorno; si vende in asta di chiusura della prima seduta di ottobre e si ricompra in asta di chiusura della penultima.
8. V2, regola 201: la vendita si salta se nel giorno della vendita o in quello prima il minimo è sceso del 10% o più sulla chiusura precedente (barre grezze di Alpaca). La quota saltata resta vuota; IWM si compra per il valore davvero venduto.

## Entrata, uscita, quote
9. Prezzo di entrata e uscita: asta di chiusura di Alpaca (`/v2/stocks/auctions`). Se manca o dista oltre il 5% dalla chiusura della barra, vale la chiusura della barra, e si conta.
10. Titolo senza prezzo il giorno di entrata: non si compra, la quota resta in contanti; IWM si vende per il valore davvero comprato. Titolo che sparisce durante il mese: esce all'ultima chiusura.
11. IWM a quote intere (per difetto); titoli comprati anche a frazioni; venduti allo scoperto (V2) solo quote intere per difetto.
12. «Comprato e venduto dentro il 200%»: si apre al 200% e si tiene un mese solo: nessun riporto durante il mese (il limite di Alpaca vale all'apertura). Si riporta il massimo raggiunto.
13. V3: SPY al 100% riportato al peso a ogni fine mese e nel giorno di entrata; a fine ottobre si aggiungono 50% nei 40 titoli (1,25% l'uno) e 50% IWM venduto. Dividendi dentro il rendimento totale.
14. Contanti: interessi sul conto proprio non investito (conto meno valore comprato). Il ricavato dei venduti non rende.

## Dove sta ciascun costo di `stock/README.md` (file `conto.py`)
- Commissione Alpaca 0: niente da mettere.
- Tassa SEC 20,60 $ per milione e FINRA 0,000166 $ per azione (al massimo 8,30 $) sulle vendite: `tasse_vendita`.
- Scarto 0,05% per lato; 0,02% per IWM, SPY e le 100 azioni più scambiate (media 60 giorni): `costo`. Le regole lo chiedono anche in asta, quindi si somma (più prudente della tabella, che dice 0 nelle aste).
- Aste 0,0043 $ per azione per lato: `costo` (azioni sul prezzo grezzo).
- Prestito 3% l'anno sul valore vero, giorni di calendario su 365: `simula` (`prestito`). Accanto zero e 15%.
- Dividendi: incassati e pagati dentro le serie corrette (rendimento totale).
- Debito oltre il 100% al 6,75% su 360 giorni, il ricavato dei venduti non lo riduce: `simula` (accanto, compensato).
- Margine (titoli comprati 25%, fondi 30%; venduti 30% e 5 $ a quota, sotto 5 $ il 100% e 2,50 $): controllato ogni giorno in `simula`; se il conto scende sotto, ci si ferma e si segnala.
- Tetto 200% all'apertura: rispettato per costruzione (punto 12).
- Operazioni volontarie (100 $ l'adesione): nessuna adesione, la regola non aderisce mai.
- Regola 201: punto 8. Corti su fondi: solo IWM (copertura), facile da prestare.

## Lettura
15. «Passa al massimo 5 giri su 100»: 1.000 giri, 40 titoli a caso dell'universo delle stesse date (seme 328); il criterio deve passare in non più di 50.
16. Criterio: rendimento composto l'anno sopra lo SPY e discesa massima non peggiore, sulle sedute 2016-2024.
17. Le due probabilità: (a) Sharpe sopra quello dello SPY; (b) serie differenza con lo sconto per 3 versioni. Servono tutte e due almeno 0,80.
18. «La stessa regola a fine maggio»: segnale alla penultima seduta di maggio (rendimento da inizio anno), entrata all'ultima di maggio, uscita all'ultima di giugno. Solo informazione.

## Aggiunta alle 05:21 UTC, dopo il controllo dei dati e prima di ogni rendimento
19. Nelle scelte ci sono scorpori che Alpaca corregge male e che mancano in `rettifiche_sbagliate.csv`: CYH (2/5/2016), SITC (2/7/2018), SERV (1/10/2018) in V1; GB (14/3/2016) nella prova di maggio; CYH e SITC anche in V2. Sono falsi perdenti. Lo strumento comune non si tocca: il conto che decide segue le regole scritte (`correggi()` così com'è); accanto, solo come informazione, la V1 senza quei tre titoli, sostituiti dai successivi in classifica.

## Aggiunta alle 05:38 UTC, dopo il primo calcolo
20. Nel primo calcolo (tre righe in `varianti.csv`) la V3 risultava «criterio no» con una discesa uguale a quella dello SPY fino alla nona cifra (marzo 2020, quando la V3 è solo SPY): era un arrotondamento del calcolatore. «Non peggiore» vale con una tolleranza di un miliardesimo. Rifatto il calcolo (altre tre righe nel registro): cambia solo la scritta del criterio, nessun numero.
