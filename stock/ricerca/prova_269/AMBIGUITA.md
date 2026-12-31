# Prova 269: letture delle regole, chiuse prima di ogni rendimento

Ogni punto porta l'ora UTC. Nessun rendimento era stato calcolato quando sono stati scritti i punti 1-22.

## Dati e universo (31/12/2026, 01:25)
1. Stato delle regole: `git status` non le segna modificate né sconosciute, quindi sono salvate; la storia di git non è stata letta (vietata dall'incarico).
2. Universo: barre grezze di Alpaca (chiusura e volume) dai file in casa più `dati/p233/barre_mancanti.parquet` (solo dati) per i simboli senza file. Controvalore = somma di chiusura grezza per volume sui 3 mesi solari prima (mese della decisione compreso). Prezzo di almeno 5 $: ultima chiusura grezza del mese. Barre a volume zero tolte.
3. «Azioni ordinarie americane»: fuori fondi quotati, note quotate, privilegiate, diritti, unità, warrant e ricevute di deposito estere (nome con «American Depositary» o «ADR»). Le società estere quotate con azioni proprie restano (non c'è un campo nazionalità affidabile). Nomi da `dati/p233/nomi_titoli.csv` (tutte le borse, ARCA e BATS comprese).
4. Stessa società con due simboli (nome vecchio e nuovo): due serie con chiusura e volume grezzi uguali in almeno il 90% dei giorni in comune (almeno 20) sono la stessa; si tiene un simbolo solo. I giudizi dei due simboli si uniscono.
5. Due classi: stesso numero SEC (o stesso nome senza la parte «Class X»); si tiene la più scambiata nei 3 mesi.
6. Un titolo con un buco di più di 10 giorni di borsa è «sparito»: ultimo prezzo; una ripresa dello stesso simbolo dopo il buco non si attribuisce alla posizione.

## Giudizi (31/12/2026, 01:25)
7. Ordine delle fonti per simbolo: file `dati/p107_grades`, poi FMP `stable/grades`, poi `yfinance`. FMP gratuito ha un tetto di richieste al giorno: le richieste si spendono prima sui simboli per cui yfinance è vuoto o troncato; dove FMP risponde vale FMP, altrimenti yfinance. Le due fonti non si mescolano per lo stesso simbolo.
8. Nomi delle società di analisi: minuscole, senza punteggiatura né le parole finali generiche («securities», «capital markets», «research», ecc.), più una piccola tabella di doppioni noti fra le due fonti. La tabella è nel codice.
9. Giorno del giudizio = data scritta dalla fonte. Finestra di 12 mesi: dopo lo stesso giorno di un anno prima, fino al penultimo giorno di borsa del mese compreso. Giudizi dopo il 31/12/2024 buttati alla lettura.
10. Controllo di copertura: un titolo è coperto in un mese se ha almeno 3 righe di giudizio nella finestra; il numero dell'anno è la media dei mesi di decisione di quell'anno (2016: da marzo). Si riporta anche il mese peggiore.
11. «Uscita dalla borsa»: la serie di prezzi del titolo (con il nome nuovo, se rinominata) non arriva a dicembre 2024.

## Legami e segnale (31/12/2026, 01:25)
12. m = titoli dell'universo del mese di cui quella società di analisi ha scritto quel giorno. Legati: almeno 2 giorni diversi in comune nella finestra.
13. Controllo del sostituto: peso di tutti i mesi di decisione sommato insieme; quota = peso fra coppie con le stesse prime due cifre del SIC di oggi diviso peso delle coppie con SIC noto per tutti e due. Si riporta anche la quota contando i SIC ignoti come «diversi»: se le due stanno da parti opposte del 40% ci si ferma.
14. Rendimento del mese appena chiuso: chiusura corretta dell'ultimo giorno del mese diviso quella del mese prima. Un legato senza questo numero non conta fra i 3.
15. «Universo con giudizi» (confronto del punto 3): titoli dell'universo con almeno 1 giudizio nella finestra.
16. V3: atteso a caso n_i × n_j / N con n = società di analisi diverse che hanno scritto del titolo nella finestra e N = società diverse che hanno scritto di almeno un titolo dell'universo nella finestra.

## Conto ed esame (31/12/2026, 01:25)
17. Fino all'apertura del 1° aprile 2016 il conto sta nello SPY (serie dal 4 gennaio 2016); il passaggio avviene in asta.
18. «Si riporta al peso uguale»: a ogni mese tutte le posizioni tornano al peso scritto; le spese si pagano solo sulla quantità scambiata.
19. Serie differenza (punto 2): V meno SPY giorno per giorno, passata a `esame` senza `contanti` (i contanti si annullano nella differenza), con gli Sharpe delle tre serie differenza e `n_versioni=3`. La «probabilità dello Sharpe sopra lo SPY» è `probabilita_di_battere_lo_spy` di `esame` con `contanti`.
20. «Rende più»: rendimento composto annuo. «Discesa peggiore non superiore»: discesa massima del conto sul totale, non sull'eccesso sui contanti.
21. L'informazione «stessa regola sul rendimento proprio» usa i titoli che hanno il segnale di V1, ordinati per il loro rendimento del mese; non è una versione.
22. Costi di `stock/README.md`, dove stanno nel calcolo: tabella qui sotto (compilata con il codice).

## Aggiunte (31/12/2026, 01:40, ancora prima di ogni rendimento)
23. Molte ricevute estere nell'elenco di Alpaca non dicono «American Depositary» (per esempio BP, NVS). «Americane» = società che deposita il bilancio annuale 10-K: fuori chi deposita più 20-F o 40-F che 10-K (moduli fino al 31/12/2024 nella scheda EDGAR).
24. Fuori anche le società in accomandita («L.P.»: sono quote, non azioni ordinarie).
25. Numero SEC di un simbolo: il legame dai prezzi (`legame.py`), poi lo stesso simbolo in altri mesi, poi l'elenco di oggi della SEC; per 68 simboli senza numero, il nome cercato nell'elenco ufficiale dei nomi (`nomi_a_mano.py`). AMJ è una nota quotata e si esclude.
26. Un errore di Yahoo (401 o 429) non è «nessun giudizio»: si riprova. Vuoto vale solo con «non trovato» o elenco senza righe.

## Scritte nel codice prima dei numeri, trascritte qui dopo (31/12/2026, 03:15)
27. «Almeno 2 giorni diversi» = due date diverse in cui una società di analisi (anche non la stessa nelle due date) ha scritto di tutti e due i titoli; il peso somma 1/(m−1) per ogni coppia società-data. L'altra lettura (la stessa società in due date) **non è stata calcolata**: sarebbe stata scelta dopo aver visto il controllo.
28. Sei società con schede troppo lunghe (DB, BN, CM, RY, TD, HSBC) e GG escluse a mano come estere. NXPI risulta estera per tutto il periodo (più 20-F che 10-K); TEVA resta (deposita il 10-K).
29. Dove stanno i costi (punto 22): **in nessun calcolo**. La prova si è fermata al controllo del sostituto, prima del conto: commissione, tasse SEC e FINRA, 0,0043 $ per azione, scarto, prestito 3% e 0, debito 6,75%, margine, quote intere e dividendi non sono stati applicati a niente.

## Esito dei due controlli (31/12/2026, 03:13)
* Copertura: passa (il minimo di un mese è 361 su 500; soglia 350).
* Sostituto sui settori: **non passa**, 38,0% contro 40% con la lettura del punto 13 (38,1% con i soli 105 mesi di decisione). Sommando invece mese per mese con lo stesso peso darebbe 45,0% (mediana dei mesi 40,8%): lettura vista dopo il numero, **non adottata**.
