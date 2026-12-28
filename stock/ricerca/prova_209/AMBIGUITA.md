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

## Aggiunta del 28/12/2026 alle 11:26 UTC: regole aggiunte dopo il controllo 1 (scritto prima della nuova ricerca, nessun rendimento)
18. **«Entro 300 caratteri»**: la finestra va da 300 caratteri prima a 300 dopo ogni occorrenza di «stock split», «forward split», «split of». Rapporto, parole di intenzione, formule da contratto e «reverse» si guardano tutti dentro la stessa finestra (non in tutto il documento). Basta una finestra buona.
19. **Parole di intenzione**: solo quelle elencate, intere (approved, declared, announced, intends, plans, proposal, proposed, request, seek), senza altre forme.
20. **Formula da contratto**: scarta la finestra solo se manca il rapporto. «reverse» scarta la finestra in ogni caso.
21. **Giorno del frazionamento**: se il primo documento buono è di quel giorno (o dopo), l'evento si scarta. La ricerca resta da 200 giorni prima, in ordine di data di deposito.
22. **Ricerca**: tre ricerche (una per frase) sui moduli 8-K, PRE 14A, DEF 14A, DEFA14A, unite; stessi 109 candidati di prima.
23. **Controllo rifatto, come si giudica «primo annuncio»** (stesso metro di prima): il documento deve parlare davvero di quel frazionamento (non una clausola, non uno vecchio) e non deve esistere prima, fra i documenti SEC di ogni tipo dei 200 giorni, uno della società che dice di volerlo fare, anche solo come «possibile» in una proposta ai soci. I 25 nuovi si pescano fra gli eventi operabili con il nuovo metodo, esclusi i 25 già letti. Per i 4 vecchi: giusto se la data trovata non è dopo il primo annuncio noto (SSNC 6/4/2016, MCHP 17/6/2021, DXCM 25/3/2022, GME 31/3/2022) ed è un annuncio vero.

## Aggiunta del 28/12/2026 alle 11:53 UTC: esito del controllo rifatto (prima di ogni rendimento)
24. **Giudizio sui 25 nuovi** (`lettura25bis_brani.txt`, documenti precedenti di ogni tipo in `controllo25bis_precedenti*.txt`):
    * **Non primo annuncio, 2**: APH (la proposta ai soci del 25/3/2024 contiene solo il testo sui compiti di un comitato: falso positivo della parola «proposed»); CTAS (il documento del 18/7/2024 richiama l'annuncio del 2/5/2024).
    * **Contati giusti ma discutibili**: CSX (consiglio il 3/6/2021, primo documento SEC il 7/6, che allega il comunicato: stesso annuncio, depositato due sedute dopo); HLF e CSGP (nessun documento SEC precedente; non si può escludere un comunicato fuori dalla SEC).
    * MKC (S-3), CSGP (8-K del 16/2/2021) e DECK (10-K): i «precedenti» trovati dalla ricerca sono clausole generiche, non annunci.
    * **Totale: 23 su 25** (22 contando CSX come sbagliato). **4 vecchi: 4 su 4** (SSNC, MCHP, DXCM, GME). **Controllo superato.**
25. **Conto**: motore della 206 con uscita scritta per ogni operazione. Rimescolati: i dodici mesi usano i prezzi corretti; «storia» = sedute dalla prima barra. La spesa dello SPY vale anche per MTUM.

## Nota del 28/12/2026 alle 11:57 UTC, a rendimenti visti
26. **Correzione di una riga «accanto»**: «senza i dieci titoli più grandi» al primo giro toglieva 10 operazioni (NVDA e TSLA contate due volte) invece di 10 titoli (punto 16). Corretta e rifatto tutto il conto: le 4 versioni e le 6 condizioni sono identiche, cambia solo quella riga. Per questo `varianti.csv` ha le 4 versioni ripetute due volte (oltre alle 4 «fermate»).
