# Prova 044: letture delle regole chiuse prima di ogni rendimento

Scritte il 2 gennaio 2027 fra le 08:16 e le 08:20 UTC, prima di scrivere il programma e prima di ogni rendimento. Regole: `forex/ricerca/prova_044/REGOLE.md`, salvate in git.

## Dal messaggio di incarico
1. Versione S: ogni scelta vale `min(1, 3/K)` volte il conto.
2. Rotazioni: avanti finché il calcolo intero sta entro 40 minuti, ma almeno 40.

## Candele e orari
3. Minuti di una candela dopo il taglio 16:55-18:00: la soglia è 15 minuti per ogni ora del posto che resta (l'ora 16-17 conta come un'ora intera): candela 17-21 almeno 45, candela 13-17 almeno 60, giorno almeno 345.
4. Candela settimanale (tendenza lunga del giorno): costruita dalle candele di un giorno valide della settimana (ne basta una); si chiude il venerdì alle 17:00. Una candela lunga è «già chiusa» se la sua fine prevista non è dopo la fine prevista della candela del segnale.
5. Posto senza candela valida: il segnale resta quello dell'ultima candela valida (vale sia per il conto vero, dove quel posto non decide niente, sia per le rotazioni).
6. «La candela dopo cui il mercato chiude»: ogni candela di venerdì il cui primo prezzo dopo la fine arriva nella settimana seguente. Anche una candela senza nessun prezzo dopo (fine dei dati) non decide.
7. Il prezzo è «in ritardo» se arriva più di 30 minuti dopo l'ora prevista (la fine della candela, o le 18:00 di New York se la candela finisce alle 17:00). In ritardo: se il segnale è uguale alla posizione si tiene, altrimenti si chiude.
8. Le feste dei giorni lavorativi contano come giorni lavorativi. Il 25 dicembre e il 1° gennaio si sommano al giorno di calendario seguente. Il conto parte lunedì 4 gennaio 2016 da posizione zero; in fondo al 2024 le posizioni aperte si chiudono all'ultimo prezzo di esecuzione pagando le spese di chiusura.
9. Per i cicli della scelta e della verifica, un giorno appartiene al 2016-2020 o al 2021-2024 secondo il giorno di scambio della candela che decide il passo. La posizione passa da un tempo all'altro senza chiudere.

## Indicatori
10. Medie esponenziali e di Wilder partono dal primo valore; nessun segnale finché non ci sono almeno n candele (n del periodo più lungo).
11. «Parità»: una differenza più piccola di un miliardesimo del prezzo vale zero (errori di macchina).
12. Nei segnali di ritorno «oltre il centro» è strettamente oltre; l'entrata opposta sostituisce lo stato. Denominatore zero: il segnale di quella candela è fermo, lo stato resta. Nelle medie (F13) una finestra che contiene un denominatore zero è ferma.
13. T9 (SAR): verso iniziale dalla seconda chiusura contro la prima; il SAR non supera i due minimi (massimi) precedenti.
14. T10: C è confrontata con la banda della candela prima.
15. Parabola «tiene fino a che C ripassa la media»: la compra esce quando C va sotto la media, la vendita quando va sopra.
16. R8: stocastico dell'indice di forza senza lisciatura.
17. Figure di candele, «dopo discesa»: con `f` la prima candela della figura, `C[f−1] < C[f−4]`. C10: tre chiusure in discesa prima della candela di indecisione (`C[t−1] < C[t−2] < C[t−3] < C[t−4]`). A4: «minimo» comprende la parità.
18. Filtri V1, V2, V5: la mediana e il quarto delle ultime 100 candele comprendono quella in corso.

## Miscele e conto
19. G e S con regole di durate diverse: la posizione di ogni regola cambia ai suoi istanti di esecuzione; la miscela vive sull'unione degli istanti, fa la media e paga le spese sulla variazione netta. Ogni pezzo va nel giorno di scambio della candela che finisce a quell'istante (la più corta). Per una regola sola è identico al conto della regola.
20. Un'apertura è ogni volta che la posizione diventa diversa da zero e diversa da prima (l'inversione conta una).
21. Anno in guadagno: somma dei giorni e conto composto tutti e due positivi (come `esame.py`), sia nella scelta sia in «regge».
22. Correlazione fra le scelte del gruppo: con il segno, sui giorni 2016-2020.
23. La lista della probabilità: per G, M e le scelte del gruppo le 23.826 regole più G; per S e le coppie da sole le 1.143.648 più S.
24. Quota per valuta: metà del risultato di ogni coppia a ciascuna delle sue due valute.
25. Interesse più alto di 20 punti: sulle posizioni comprate di USDTRY ed EURTRY, 20% l'anno in più per ogni notte.
26. Confronto con il caso: 470 settimane dal 4 gennaio 2016; si ruotano segnali, tendenze lunghe e filtri insieme; prezzi, spese e ritardi restano al loro posto. «95° valore» = il 95° centile dei valori delle rotazioni.

## Dove sta ogni spesa di `forex/README.md`
| Spesa | Dove nel calcolo |
|---|---|
| Differenza fra acquisto e vendita per coppia, mese, giorno e ora | `spese.differenza` in `base.py`, pagata sulla parte comprata |
| Commissione 0,007% a giro | dentro `spese.differenza`, mai per 3 |
| Notizie forti e riunioni delle banche centrali, per 3 | `base.py`: elenco degli istanti, passato come `forti` a `spese.differenza` e usato per lo scarto |
| Scarto a ogni ordine | `spese.scarto` in `base.py`, su ogni variazione di posizione |
| Interessi della notte, triplo, margine | `spese.notte` in `base.py`, sommati per ogni 17:00 attraversata, nei due versi |
| Allargamento 16:55-17:00 e niente acquisti 16:55-18:00 | non serve: quei minuti sono tolti |
| Lira turca | riga 25, accanto |
| Guadagno in dollari con il cambio del giorno prima | trascurato dentro il passo, come scritto nella sezione 5 delle regole |
| Differenza doppia | accanto, per G, M e S |
| Leva quando si apre | pesi fissi: al massimo 3 volte il conto per G, M e S |
