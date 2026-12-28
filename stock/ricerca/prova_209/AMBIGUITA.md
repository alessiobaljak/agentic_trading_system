# Prova 209: punti non chiari e lettura scelta

Scritto il 28/12/2026 alle 11:13 UTC, prima di qualunque rendimento. Guardati fin qui solo regole e codice di altre prove.
Nessun punto cambia la domanda della prova.

## Eventi e annuncio
1. **Rapporto del giorno**: (grezzo/aggiustato della barra prima) diviso (grezzo/aggiustato del giorno), entro 1,5% da uno dei fattori; il prezzo rimesso in scala è grezzo del giorno per fattore diviso grezzo di prima, e si muove meno del 20%. «Prima» = barra precedente con volume, al massimo 10 sedute prima.
2. **Società**: `legame.attacca()` al giorno prima del frazionamento. Se manca: elenco simbolo-numero SEC in casa (di oggi), accettato solo se il nome di chi deposita nel documento contiene la prima parola del nome Alpaca.
3. **Fondi quotati**: esclusi quelli con nome Alpaca da fondo (ETF, ETN, ProShares, Direxion, iShares, SPDR, Fund, Index) prima della ricerca.
4. **Rapporto nel testo**: «N-for-M», «N for M», «N-for-one» in cifre o parole, e «N:M». «stock split» senza badare a maiuscole, anche con trattino o a capo. Un «dividendo del 50%» senza rapporto non vale. Documenti letti in ordine di data di deposito (a parità, per numero di deposito).

## Universo, entrata, uscita
5. **Seduta di deposito**: l'ultima seduta uguale o precedente alla data di deposito (`file_date` della SEC). **Entrata**: la prima seduta dopo la data di deposito.
6. **Filtro**: chiusura grezza della seduta di deposito almeno 20 $; mediana di chiusura grezza per volume sulle 63 sedute che finiscono lì, tutte presenti, almeno 20 milioni. Serve anche la barra il giorno d'entrata.
7. **Versioni**: stessi eventi per tutte. Uscita V0/V1/V3 = chiusura della seduta entrata + H. V2 = chiusura del giorno del frazionamento; se l'entrata non è prima di quel giorno, in V2 l'operazione non c'è. V3 entra alla chiusura del giorno del frazionamento.
8. **Titolo sparito**: serie finita o vuoto di oltre 10 sedute: si vende la seduta dopo l'ultima barra all'ultimo prezzo (come la 206).
9. **Prezzi**: barre a volume zero buttate; corrette passate da `rettifiche.correggi()`; per i titoli tenuti si cercano anche i salti finti non in elenco (`rettifiche.sospetti`) e si neutralizzano allo stesso modo.

## Conto
10. Peso = il minore fra 10% e 1/n; ribilancio quando entra o esce qualcuno o quando un peso si scosta di oltre un quarto (stesso motore della 206). Una società già in portafoglio non si ricompra.
11. **Periodo giudicato**: dalla prima seduta in cui un ingresso è possibile (dopo 63 sedute di storia dal 4/1/2016) al 31/12/2024. Il 2016, parziale, conta come anno: «tre quarti» di 9 anni = 7.

## Condizioni
12. **1 e 4**: rendimento annuo sopra lo SPY e discesa peggiore non superiore (la 4 con 0,10% per lato sui titoli).
13. **3**: i due numeri come nella 190.
14. **5**: i 3 titoli migliori sono i 3 con la somma più alta, nella V0, del guadagno per operazione oltre lo SPY dopo le spese; si rifà il conto V0 senza tutti i loro eventi: rendimento annuo meno SPY maggiore di zero.
15. **6**: i candidati sono i simboli con prezzi in casa che hanno moduli SEC di dirigenti (società), operabili alla seduta di deposito (filtro 6) con la barra il giorno d'entrata. Rendimento dei 12 mesi = sulle ultime 252 sedute fino alla seduta di deposito, o su quelle che ci sono se almeno 126. Decimi calcolati fra tutti i candidati di quel giorno; controvalore fra metà e doppio; mai il titolo stesso né uno già in portafoglio. Se l'evento non ha 126 sedute o non ha candidati, in quel giro salta (contato). Si confronta il rendimento annuo della V0 con il 95° centile dei 200.
16. **Accanto**: MTUM al posto dello SPY vale sia per la parte non investita sia per il confronto; i «dieci titoli più grandi» sono i 10 della V0 con il controvalore mediano più alto alla seduta di deposito (non c'è la capitalizzazione in casa).

## Aggiunta del 28/12/2026 alle 11:25 UTC: controllo 1 (nessun rendimento calcolato)
17. **«Davvero il primo annuncio di quel frazionamento»**: letta nel senso ovvio, il primo annuncio pubblico della società, anche se sta in un documento che la ricerca per 8-K non guarda (la proposta di voto ai soci vale come annuncio, lo dicono le regole). Per questo, oltre a leggere i 25 documenti, si sono cercati i documenti SEC precedenti di ogni tipo (`controllo25.py`). Questa scelta è stata fatta **dopo** aver visto quali casi decide, ma prima di ogni rendimento.
    * Con questa lettura: **21 su 25** (SSNC, MCHP, DXCM, GME erano già stati annunciati). Sotto la soglia di 22: ci si ferma.
    * Il caso più discutibile è SSNC (la proposta di aprile parla di un frazionamento «possibile»): senza quello sarebbero 22.
    * Con la lettura larga (primo annuncio fra i soli 8-K) sarebbero 24 (manca solo GME); con «documento vero, non una clausola né un vecchio frazionamento» 25. La scelta fra le letture, se la sessione principale vuole cambiarla, si può ancora fare senza avere visto rendimenti.
