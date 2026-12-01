# Misura 79 — risultati

Calcolato da `python -m stock.prove.m079` il 2026-12-01 10:49 UTC con le regole di `M079_iex_contro_tutte_le_borse.md` (committate prima). È una misura: nessun esame, nessuna decisione sul demo. Nessun prezzo: solo differenze, conteggi, punti base (pb), medie e t.

**Le scelte tecniche** (le regole non le dicono; scritte prima di vedere il risultato):

* **Le barre**: `/v2/stocks/bars`, `timeframe=1Min`, `feed=iex` e `feed=sip`, `adjustment=raw`, senza `asof`, come `avanti.apri` (che non passa `adjustment`: il valore predefinito di Alpaca è `raw`). Si scaricano dopo, non in tempo reale: il controllo contro il diario dice se il demo ha visto barre di IEX diverse.
* **I giorni**: quelli dei due diari prima di oggi (ora di New York), cioè i giorni di borsa finiti. Le sedute dal calendario di Alpaca; una seduta corta del diario della prima candela si salterebbe (la prima candela non opera nelle sedute corte, regola 0 di `avanti.apri`), e si conta.
* **Il valore del conto** passato a `avanti.piano` è quello del file del giorno (`stock/avanti/giorni/<giorno>.json`, `valore_conto`), 100'000 se manca: conta solo per la quantità (piano nullo se la quantità è zero).
* **Il controllo**: lato, stop e riferimento dal diario; dove il diario non ha stop o riferimento (ordini rifiutati da Alpaca), quelli del file del giorno, contati a parte. Uguale vuol dire: lo stesso lato (o nessun lato con tutti e due), lo stop entro mezzo centesimo, il riferimento entro 0,0001 dollari.
* **Il segnale che manca** con una fonte: candela nulla (manca la barra delle 9:30 o quella delle 9:44), candela piatta o piano nullo. Con quella fonte il titolo non si compra né si vende: guadagno 0 pb nella differenza.
* **Lo stop** si confronta solo dove le due fonti danno lo stesso lato (con lati opposti lo stop sta dall'altra parte della candela); la differenza in pb è |stop di IEX / stop di tutte le borse − 1|; «con il segno» è positiva quando lo stop di IEX è più vicino al prezzo. **Il riferimento** (la chiusura delle 9:44) si confronta dove ci sono tutte e due le candele, anche piatte.
* **La simulazione**: la barra delle 9:45 fa già parte del percorso (dopo l'ingresso alla sua apertura si guardano anche il suo massimo e il suo minimo); «si apre già oltre» comprende l'apertura uguale allo stop o all'obiettivo (stesso prezzo); se manca la barra delle 9:45 di tutte le borse il titolo di quel giorno non si simula (con nessuna delle due fonti) e si conta; se manca la barra delle 15:54 si esce alla chiusura dell'ultima barra prima delle 15:55, e si conta. Il guadagno in pb è segno × (uscita / ingresso − 1) × 10'000, con stop e obiettivo arrotondati al centesimo come negli ordini del demo.
* **La prova 45**: il segnale si calcola in tutti i giorni del suo diario, anche in quelli con la copertura sopra zero (in cui il demo non l'ha calcolato e non ha operato); i cambi nei giorni con la copertura sotto zero si segnano. Ieri è la seduta prima nel calendario di Alpaca (come `gamma.sedute`), confrontata con la colonna `copertura_del`; la barra del segnale è quella che comincia 31 minuti prima della chiusura della seduta (15:29, 12:29 nelle chiusure anticipate), la chiusura di ieri l'ultima barra di tutte le borse nei 15 minuti prima della fine della seduta di ieri, come `gamma.chiusura_di_ieri`.
* **La frase**: le regole non danno una soglia per «IEX cambia poco». Si scrive «IEX cambia poco» solo se non cambia nessuna decisione (direzione o segnale; per la prova 45 il segno o il segnale), altrimenti «IEX cambia la decisione in X casi su Y», con Y tutti i titoli-giorno (o i giorni) confrontati. Quanto conta lo dice la sessione principale.

## La prima candela

**La prima candela**: 14 giorni del diario (dal 2026-11-09 al 2026-11-30), 140 titoli-giorno. **IEX cambia la decisione in 3 casi su 140** (direzione 3, segnale 0).
* **Il controllo** (il piano di IEX rifatto contro il diario): uguali in tutto 139 su 140; diversi nel lato 0, nello stop 0, nel riferimento 1 (stop o riferimento presi dal file del giorno perché il diario non li ha: 2).
* **La direzione** (lato opposto) cambia in 3 su 140 titoli-giorno con un piano con tutte e due le fonti.
* **Il segnale** (c'è con una fonte, manca o è piatto con l'altra) cambia in 0 su 140: c'è solo con IEX 0, solo con tutte le borse 0; nessun segnale con tutte e due 0.
* **Lo stop** (stesso lato, 137 titoli-giorno): diverso al centesimo in 128; differenza media 4.54 pb, mediana 3.49 pb, massimo 47.46 pb (su 137); con il segno (positivo = stop di IEX più vicino al prezzo) media +4.54 pb.
* **Il riferimento** (la chiusura delle 9:44, 140 titoli-giorno con tutte e due le candele): diverso in 120; differenza media 2.64 pb, mediana 1.37 pb, massimo 16.72 pb (su 140).
* **Quanto vale** (percorso di tutte le borse dall'apertura della barra delle 9:45, senza costi): 140 titoli-giorno simulati (senza la barra delle 9:45: 0; uscite alla chiusura senza la barra delle 15:54: 0); operazioni con il piano di IEX 140, media -8.15 pb (uscite: chiusura 77, stop 62, obiettivo 1); con il piano di tutte le borse 140, media -13.00 pb (uscite: chiusura 76, stop 64); titoli-giorno con un guadagno diverso 62.
* **La differenza IEX meno tutte le borse per giorno** (somma delle operazioni del giorno): in tutto +678.49 pb in 14 giorni; **media per giorno +48.46 pb, t 2.57**, mediana +19.35 pb; giorni sopra zero 14, sotto zero 0.

**I giorni e i titoli dove la direzione cambia** (lato con IEX / con tutte le borse): 2026-11-10 MSFT (sell / buy); 2026-11-13 MSFT (buy / sell); 2026-11-17 AAPL (buy / sell).
**Dove cambia il segnale** (perché con IEX / con tutte le borse): nessuno.
**Il controllo, le differenze dal diario**: 2026-11-23 AMZN: riferimento (di 1.2 pb).
**La differenza per giorno** (pb): 2026-11-09 +1.8, 2026-11-10 +251.9, 2026-11-11 +9.0, 2026-11-12 +21.1, 2026-11-13 +140.9, 2026-11-16 +19.7, 2026-11-17 +11.9, 2026-11-18 +13.2, 2026-11-19 +43.5, 2026-11-20 +13.3, 2026-11-23 +25.4, 2026-11-24 +9.2, 2026-11-25 +98.7, 2026-11-30 +19.0.

## La prova 45

**La prova 45**: 4 giorni del diario (dal 2026-11-24 al 2026-11-30; con la copertura sotto zero, cioè giorni in cui il demo ha operato o avrebbe operato, 0). **IEX cambia poco** (segno 0, segnale 0).
* **Il segno** del rendimento del segnale cambia in 0 su 4 giorni con il segnale con tutte e due le fonti; manca la barra del segnale di IEX 0, quella di tutte le borse 0, la chiusura di ieri 0.
* **La differenza del rendimento** (IEX meno tutte le borse): media -0.05 pb (t -0.11), media della differenza assoluta 0.64 pb, massimo assoluto 1.18 pb, su 4 giorni.
* **Le chiusure anticipate**: 2026-11-27 (barra delle 12:29); ieri diverso dalla colonna `copertura_del`: mai.

**I giorni dove il segno o il segnale cambia** (IEX / tutte le borse): nessuno.
