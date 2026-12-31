# Prova 313: comprare quello che i fondi a regole devono comprare a inizio mese, vendere quello che devono vendere

Regole scritte dallo scout delle azioni il 31 dicembre, prima di ogni rendimento.

## Perché dovrebbe funzionare
Molti gestori scelgono le azioni con regole note (valore, redditività, tendenza e simili). Ogni mese, quando i dati si aggiornano, un titolo entra o esce dalle liste da
comprare o da vendere. Chi segue le regole deve scambiarlo nei giorni dopo, e spinge il prezzo. Chi paga: chi segue le regole e compra tardi.

Fonte: Anders Merrild Posselt e Mads Markvart Kjær, "Anomaly-Driven Demand", SSRN 6342599: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=6342599 . Il segnale dello studio è il
cambio mensile del numero di liste in acquisto meno quello delle liste in vendita in cui sta un titolo; l'effetto starebbe nei primi giorni del mese. Lo studio non è stato letto
per intero: la costruzione qui sotto è nostra, con meno liste (10 contro circa 200).

Quanto può rendere: poco, secondo lo stesso studio (pochi punti l'anno per lato), e qui con meno liste. Probabilità di battere lo SPY: molto bassa, circa 3 su 100. Si scrive
perché ogni idea si prova sui dati.

## Parenti (solo nomi) e domanda diversa
29, 31, 46, 47. Domanda diversa: non quale lista rende, ma se il **passaggio** di un titolo dentro o fuori dalle liste sposta il prezzo nei giorni subito dopo.

## Dati e disponibilità (gratuiti, già in casa)
`dati/barre_tutte.parquet` e `dati/legame_tutte.parquet`; bilanci in `dati/conti/` (usati solo dopo il giorno di deposito); numero di azioni da `dati/azioni_frontespizio.parquet`
e, dove manca, da `dati/conti/`; prezzi corretti con `rettifiche.correggi()`. SPY da Yahoo.

## Universo (noto all'ultima chiusura del mese)
Le 1.000 serie con società nel legame e la più alta mediana dei dollari scambiati nelle ultime 63 sedute, prezzo grezzo di almeno 5 $, senza fondi; una sola serie per società (la più scambiata).

## Le 10 liste
In ognuna, il quinto migliore dell'universo è "in acquisto" (+1) e il quinto peggiore "in vendita" (-1). Fra parentesi il verso buono.
1. Patrimonio su valore di borsa (alto). 2. Utile degli ultimi 12 mesi su valore di borsa (alto). 3. Utile lordo su attività (alto). 4. Crescita delle attività in un anno (bassa).
5. Utile meno cassa dalla gestione, su attività (basso). 6. Cambio del numero di azioni in un anno (basso). 7. Rendimento degli ultimi 12 mesi senza l'ultimo (alto).
8. Rendimento dell'ultimo mese (basso). 9. Il più alto rendimento di un giorno nelle ultime 21 sedute (basso). 10. Distanza dal massimo di 52 settimane (piccola).
Le liste che vogliono un anno di prezzi entrano quando lo hanno (dal 2017); un titolo senza il dato di una lista vale 0 in quella lista.

## Segnale e ora in cui è noto
NETTO = somma delle liste del titolo alla chiusura dell'ultima seduta del mese. SEGNALE = NETTO di questo mese meno NETTO del mese prima. Noto la sera dell'ultima seduta.
A parità di segnale vince il titolo con più dollari scambiati. Nel mese in cui entra una lista nuova, il suo apporto è escluso dal cambio.

## Entrata, uscita, quote
* Entrata: asta di apertura della prima seduta del mese. Uscita della fissata: asta di chiusura della quinta seduta. Fuori da quei giorni tutto in contanti con gli interessi.
* Comprati i 25 titoli col segnale più alto, venduti allo scoperto i 25 col più basso; ogni lato vale il 100% del conto (200% in tutto, il massimo permesso di notte), 4% per titolo.
* Azioni intere; nella gamba venduta un titolo che costa più della quota si salta e si prende il successivo. Si riporta quanto è venduta davvero la gamba.
* Prima entrata: marzo 2016.

## Spese
Aste senza scarto, con 0,0043 $ per azione per lato; tasse SEC e FINRA; prestito 3% annuo sui giorni di calendario tenuti; debito sui comprati oltre il 100% al 6,75%;
dividendi incassati e pagati (prezzi corretti). Controllo dei margini come in `stock/README.md`. Accanto, come informazione: scarto 0,05% per lato, prestito zero e cinque volte più caro, senza i titoli oggi non facili da prestare.

## Versioni (tre, fissata la prima)
1. **V1, fissata**: 5 sedute. 2. V2: 10 sedute. 3. V3: tutto il mese (uscita alla chiusura dell'ultima seduta).

## Lettura (scritta prima)
1. Criterio del proprietario: la V1 rende più dello SPY degli stessi giorni (dividendi compresi) con una discesa peggiore non superiore.
2. Le due probabilità di battere lo SPY almeno 0,80, contando solo le 3 versioni di questa prova (`stock/ricerca/prova_001/esame.py` con `contanti=`, `sharpe_versioni=`, `n_versioni=3`).
3. Segnale rimescolato: 100 giri con il segnale mescolato fra i titoli dello stesso mese; il criterio del punto 1 passa al massimo in 5 giri.
4. Esame intero, obbligatorio (`stock/ricerca/giudizio.py`): nessun anno del 2016-2024 in perdita, contando il guadagno oltre gli interessi sui contanti; t robusto almeno 3; probabilità almeno 0,80.

## Come può chiudere in guadagno un anno di borsa in forte calo
La V1 compra e vende la stessa somma: la direzione della borsa conta poco.

## Il secondo periodo (solo se passa tutto e il revisore dà PASS)
Stesso codice, aperto una volta sola. Passa se la V1 rende più dello SPY degli stessi giorni con una discesa non superiore.

## Cosa la farebbe fallire
Effetto troppo piccolo per le spese; un anno in perdita; il guadagno che viene dalle liste e non dal loro cambio (si riporta, come informazione, la stessa prova con NETTO al posto del SEGNALE).
