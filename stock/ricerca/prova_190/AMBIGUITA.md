# Prova 190: punti non chiari e scelta fatta (scritti il 26/12/2026, prima di calcolare qualunque rendimento)

Nessun punto cambia il senso della prova. Dove c'erano due letture si è presa la più prudente.

## Documenti
1. Ricerca: le due frasi esatte delle regole, «will not receive any of the proceeds» e «underwriter» (al singolare). La ricerca della SEC non
   riconosce i plurali: nel solo 2019 le due frasi danno 650 risultati, con «underwriters» al plurale 720. Si segue la lettera: i documenti che
   dicono solo «underwriters» non sono nell'elenco.
2. Un documento per deposito: il file di tipo 424B*. I risultati trovati solo in un allegato si scartano.
3. «Nelle prime pagine»: i primi 30.000 caratteri di testo, tolta la tabella della tassa di registrazione; titolo, tipo di titoli e prezzo si
   cercano prima nei primi 9.000 (la copertina).
4. Ora di accettazione: `depositi.parquet` della 184; per le società che lì mancano, l'elenco depositi di data.sec.gov. Ora universale, portata a New York.
5. «Prezzo di vendita fisso»: il prezzo al pubblico, oppure il prezzo a cui il sottoscrittore compra dai soci (blocco rivenduto poi al mercato).
   «From time to time» esclude solo se manca il prezzo.
6. I prospetti preliminari (senza prezzo) sono esclusi.
7. «La società emette anche»: si esclude anche l'emissione contemporanea con un altro prospetto e la vendita a termine. Il riacquisto di una
   parte delle azioni da parte della società non esclude (la società non emette).
8. «Azioni comuni»: escluse quote di società in accomandita, ricevute di deposito (anche estere), privilegiate, obbligazioni, fondi.
9. «Sottoscrittore»: serve un segno che ce n'è uno in questa vendita (impegno di acquisto, sconto di sottoscrizione in tabella, offerta);
   non basta «i soci possono essere considerati sottoscrittori».

## Società, universo, eventi
10. Simbolo: ultimo modulo 3/4/5 depositato prima del giorno di accettazione, non più vecchio di 540 giorni (come nella 184 e nella 70 bis). Chi
    ha cambiato simbolo dopo può restare senza prezzi: conta nella copertura.
11. Universo: chiusura grezza dell'ultima seduta prima del giorno di accettazione almeno 5 $; mediana di chiusura grezza per volume nelle 20
    sedute prima di quel giorno almeno 10 milioni; servono tutte le 20 sedute. Il giorno di accettazione non entra mai, anche se il documento esce dopo la chiusura.
12. «Un solo evento per società ogni 5 sedute»: la società è il numero SEC; un documento valido entro 4 sedute dall'ultimo contato non conta.
    Il raggruppamento si fa prima dei filtri dell'universo.
13. Copertura dell'85%: numeratore = eventi con simbolo e prezzi (nell'universo); denominatore = questi più gli eventi validi senza simbolo o
    senza le 20 sedute di prezzi. Chi è fuori universo per prezzo o scambi non entra nel conto.
14. Minimi di 60 eventi l'anno e 500 in tutto: contati sugli eventi nell'universo, anno del giorno di entrata.

## Prezzi e conto
15. Entrata: accettato in una seduta entro le 15:30 -> chiusura di quel giorno; nelle sedute corte (chiusura alle 13:00) il limite è 12:30;
    altrimenti chiusura della seduta dopo. Senza una barra quel giorno l'evento si salta.
16. Uscita: chiusura dopo H sedute di borsa (sedute dello SPY). Se quel giorno manca il prezzo, l'ultima chiusura disponibile; un titolo che esce
    dalla borsa si chiude all'ultimo prezzo. Le posizioni aperte il 31/12/2024 valgono la chiusura di quel giorno.
17. Prezzi per i rendimenti: barre corrette di Alpaca passate da `correggi()`; SPY di Alpaca; il calendario è quello dello SPY.
18. Conto: parte il 4/1/2016 tutto in SPY (con la spesa del primo acquisto; lo SPY di confronto non paga spese). Ogni posto vale il 5% del conto
    di quel momento, presi dallo SPY; nessun ribilanciamento. Prima le uscite, poi le entrate dello stesso giorno.
19. Titolo già in portafoglio: il segnale si salta (un titolo pesa il 5%).
20. «Più grande rispetto agli scambi»: azioni offerte (base, senza l'opzione) per prezzo di vendita, diviso la mediana degli scambi. Se il numero
    di azioni non si legge l'evento va in coda e non è nella V3.

## Esame e lettura
21. «Probabilità con lo sconto, due numeri»: (a) Sharpe della versione sopra quello dello SPY, **con** la soglia dello sconto per 4 versioni
    aggiunta allo Sharpe dello SPY (la lettura più dura usata dalla 70 bis; accanto si riporta quella senza sconto); (b) serie differenza
    (strategia meno SPY) con lo sconto per 4 versioni.
22. «In almeno 6 anni su 9»: rendimento composto dell'anno della strategia meno quello dello SPY.
23. «Con 0,15% batte ancora lo SPY»: rendimento annuo più alto e discesa non peggiore (criterio intero; si riporta anche il solo rendimento).
24. «Senza il 2020»: rendimento annuo in più sullo SPY calcolato togliendo i giorni del 2020, almeno la metà di quello con tutti i giorni;
    se quello intero non è positivo la condizione non passa.
25. Rimescolati: al posto di ogni titolo uno a caso fra le società (simboli che compaiono nei moduli 3/4/5) con barre in casa, che quel giorno
    stanno nell'universo e nello stesso quinto di scambi (quinti dell'universo di quel giorno). Le 4 versioni si rifanno ogni volta, e la lettura
    1-5 usa gli Sharpe di quel giro.
26. Controllo 1 («letti per intero»): per limiti di lettura si leggono la copertina e i passi su sottoscrizione, proventi e vendite della
    società, non tutte le pagine. I 50 si estraggono fra tutti i documenti dichiarati validi (anche quelli che poi restano fuori universo).

## Aggiunte dopo (sempre prima di qualunque rendimento: non ne è stato calcolato nessuno)
27. Il programma che riconosce i documenti è stato corretto guardando campioni di documenti e nessun prezzo di borsa (sottoscrittore nominato in
    tabella, società che vende insieme ai soci, riga del prezzo); poi è stato fermato e solo dopo si sono estratti i campioni del controllo 1.
28. Le corse in `diagnosi.py` (seconda frase al plurale, caso generoso) sono solo conteggi per vedere se la mancata copertura regge: non cambiano
    le scelte dei punti 1-26.

## Prova 190 bis (`REGOLE_BIS.md`): scelte scritte prima di calcolare qualunque rendimento
29. Simbolo riusato: la «chiusura grezza dell'ultima seduta prima dell'accettazione» è quella già usata per l'universo (ultima seduta prima del
    giorno di accettazione, punto 11). Limiti compresi (0,85 e 1,15 restano). Lo scarto si applica agli eventi già raggruppati e nell'universo.
30. Copertura dell'85%: vale la misura scritta nelle regole bis (85,2%, prima dello scarto). Gli eventi scartati per il punto 2 escono dal conto
    e non si contano fra quelli «senza prezzo»; se si contassero lì la quota scenderebbe sotto l'85%: si riporta il numero.
31. Errore del guadagno per operazione: errore standard della media con le operazioni dello stesso giorno di entrata raggruppate; t = media /
    errore. Il «t robusto almeno 2» della lettura è questo.
32. Capitale usato: media giornaliera delle posizioni aperte per 5%.
