# Prova 213: ambiguità chiuse PRIMA di ogni rendimento

Scritto il 2026-12-29 07:00 UTC. Fin qui solo controlli dei dati (buchi, salti, copertura, elenco dei titoli): nessun rendimento di strategia calcolato.

## Controlli dei dati
* Yahoo, 29 fondi e SPY fino al 31/12/2024: nessun giorno mancante rispetto allo SPY, nessun prezzo vuoto; pochi giorni a volume zero nei primi anni di alcuni fondi (tenuti, sono chiusure di Yahoo); i salti oltre il 20% sono giornate di mercato note (2008, 2020).
* Azioni: barre giornaliere Alpaca 2016-2024 già in locale (ricerca/dati/p176d_barre.parquet, costruite dal codice delle prove 134 e 140, comprese le società uscite, fondi quotati già esclusi). Di altre prove si usano solo dati e codice.

## Letture scelte
1. Rendimento del mese: chiusura rettificata dell'ultima seduta del mese sull'ultima del mese prima. Per le azioni il gennaio 2016 parte dalla prima apertura del 2016 (i dati cominciano lì): così a gennaio 2019 ci sono tre anni, come dicono le regole.
2. «Anni prima»: solo anni di calendario precedenti a quello in corso; V1 gli ultimi 10 disponibili (almeno 5), V2 tutti (almeno 3). A pari segnale, ordine alfabetico.
3. «Media dell'universo» in un mese passato: media semplice. V1: tutti i fondi della lista con un rendimento quel mese, anche non ancora ammessi. V2: le 500 di quel mese (lista fatta con gli scambi dei mesi disponibili prima, al massimo 12; gennaio 2016 con i suoi).
4. Azioni «ordinarie americane»: fuori i certificati di deposito (nome con Depositary, ADR, ADS, Registry Shares) e le società con forma estera nel nome (plc, N.V., S.A., AG, SE, Ltd, Limited, Ordinary Shares) che non hanno una società in legame.py. Restano le altre società estere quotate direttamente (per esempio canadesi «Inc»).
5. «Società da legame.py»: identifica la società della serie (numero SEC, riportato avanti e indietro nella stessa serie; senza numero vale la serie). La storia dello stesso mese segue la società; in lista c'è una sola serie per società, la più scambiata.
6. Lista V2 di fine mese: somma degli scambi in dollari non rettificati dei 12 mesi fino a quello appena chiuso; prezzo non rettificato almeno 5 $ e scambio nell'ultima seduta.
7. Titolo che sparisce nel mese: il valore resta fermo all'ultima chiusura fino a fine mese; se la stessa società ricompare entro 21 sedute (ripresa dopo sospensione), si prende il rendimento non rettificato fino alla prima chiusura di ripresa. Accanto, per informazione: -30% su ogni titolo sparito.
8. Spese per lato: V1 0,05%, 0,02% se il fondo, per scambi in dollari dei 12 mesi prima, sta fra i primi 100 contando anche le azioni; V2 0,02% fra le 100 più scambiate, 0,05% le altre, SPY 0,02%. Tassa SEC 20,60 $ per milione venduto in tutti gli anni (tariffa di oggi, prudente), FINRA 0,000166 $ per azione venduta, e 0,0043 $ per azione per lato nelle aste (stock/README.md).
9. Pesi: ogni mese si torna ai pesi scritti (V1 cinque da 20%; V2 70% SPY e 50 azioni da 0,6%); si paga solo la differenza con i pesi arrivati a fine mese. La prima entrata paga le spese.
10. Condizione 2: oltre i contanti, probabilità che lo Sharpe di V1 superi quello dello SPY più la soglia di fortuna delle 2 versioni (lo stesso calcolo del codice delle prove recenti). Condizione 3: esame() sulla serie V1 meno SPY, probabilità con lo sconto, versioni = le due differenze.
11. Rimescolato: in ogni giro una sola permutazione dei 12 mesi senza punti fissi, applicata a V1 e (per gli Sharpe delle 2 versioni) a V2; la condizione 4 guarda V1: la condizione 1 passa al massimo 50 volte su 1.000. Seme 213.
12. Controllo «altri 11 mesi»: media degli scarti dalla media dell'universo in tutti gli altri 11 mesi, negli stessi anni prima (al massimo 10); stesse ammissioni di V1.
13. Giorni giudicati: 2016-2024. V1 compra alla chiusura del 31/12/2015; V2 è 100% SPY (Alpaca) dalla chiusura del 4/1/2016.

## Correzione dopo la prima corsa (2026-12-29 07:06 UTC)
La lista delle azioni conteneva UWTI e DWTI (titoli a leva sul petrolio, non azioni), passati dal filtro delle barre. Ora si tolgono con la lista FUORI già scritta nel codice del caricatore (prova_140/comune.py). È l'unico cambio; nessuna lettura modificata. La prima corsa resta registrata in varianti.csv (le sue tre righe). Effetto sui numeri: in RISULTATI.md.
