# Prova 356: letture delle regole, chiuse prima di ogni rendimento

## Scritte il 1 gennaio 2027 alle 22:30 (UTC), nessun rendimento calcolato

Segnale e casi
1. Testo: si tolgono i marcatori da tutto l'inizio del file (400.000 caratteri), intestazione della SEC compresa, spazi ridotti a uno, minuscole (come negli script del conteggio). I 25.000, 8.000 e 6.000 caratteri si contano da li'.
2. "Giorno del deposito" = la data di deposito dell'indice della SEC (di solito quella di accettazione; dopo le 17:30 e' il giorno di borsa dopo: si entra piu' tardi, mai prima).
3. "Seduta prima del deposito": ultima barra strettamente prima di quella data, non piu' vecchia di 7 giorni. Societa' con piu' serie: quella che scambia piu' dollari.
4. Settore: conta quello dell'intestazione del deposito. Per non scaricare tutto, prima si tolgono le societa' che `sec_sic.csv` segna gia' in 6000-6999 o 4900-4999 (come nel conteggio). Deposito senza settore nell'intestazione: resta, ed e' segnato.
5. "Programma" = condizione 1, `common stock` o `common shares` nei primi 8.000, niente `liquidation preference` nei primi 6.000. "Nuovo" = la stessa societa' (numero SEC) non ha un altro programma nei 365 giorni di calendario prima (data strettamente precedente). Due depositi lo stesso giorno: un caso solo.
6. Titoli di prova (CBX, IGZ, ZBZX, IBO fino al 2018) tolti; barre a volume zero tolte.
7. Le barre partono dal 4 gennaio 2016: i primi casi possibili sono dopo 20 sedute.

Entrata, uscita, quote
8. Entrata: chiusura della seconda seduta dopo il giorno del deposito (la chiusura giornaliera di Alpaca al posto dell'asta). Senza barra quel giorno: caso saltato.
9. Regola SEC 201: saltato se la chiusura del giorno di entrata, o quella della seduta prima, e' scesa del 10% o piu' sulla chiusura precedente. Lo stesso vale per aumentare il venduto al riporto mensile.
10. Quota: azioni intere = parte intera di (peso per conto / prezzo non corretto). Zero azioni: saltato. L'IWM e' uguale al valore venduto davvero; si tiene in quote intere sul totale (arrotondato per difetto). Lo SPY della C in quote intere.
11. Riporto: alla chiusura della prima seduta di ogni mese: ogni vendita al peso, ogni gamba IWM uguale alla sua vendita, SPY al 100%.
12. Tetto: 19 posizioni; un caso nuovo si apre solo se comprato piu' venduto, col caso nuovo, resta entro il 200% del conto. Posti liberi: prima le uscite, poi il riporto, poi le entrate, per dollari scambiati.
13. Uscita: chiusura dopo 126 sedute (A, C) o 63 (B). Serie finita prima: si chiude alla sua ultima chiusura (anche l'IWM). Posizioni aperte a fine 2024: valutate al 31/12/2024.
14. Margine: controllo ogni chiusura (scheda); se il conto e' sotto il minimo si chiudono le vendite (con il loro IWM) dalla piu' grande finche' torna sopra.

Spese: dove sta ciascuna (tutte in `motore.py`)
15. 0,05% per lato sul titolo; 0,02% su IWM e SPY; 0,0043 dollari per azione per lato (aste, scheda); tassa SEC 20,60 per milione venduto e FINRA 0,000166 per azione venduta (massimo 8,30), con i valori di oggi su tutti gli anni.
16. Prestito 3% l'anno sul valore della posizione venduta, per giorni di calendario su 360.
17. Dividendi: nei prezzi corretti (`o_a`, `c_a` dopo `correggi()`, chiusura corretta di IWM e SPY): chi e' venduto li paga.
18. Debito: 6,75% l'anno su 360 sui comprati oltre il 100% del conto; il ricavato delle vendite non lo riduce (accanto, per informazione, la C con il debito compensato).
19. Interessi sui contanti (`contanti.py`): solo sui soldi propri liberi (conto meno comprati, se positivo). Il ricavato delle vendite non rende niente.
20. Commissione Alpaca 0; nessuna operazione volontaria; tasse non contate (come nelle altre prove).

Esame e confronti
21. "Rende piu' dello SPY con discesa non peggiore": rendimento annuo composto e discesa piu' grande, contanti compresi, sugli stessi giorni dal 4 gennaio 2016 al 31 dicembre 2024.
22. Segnale rimescolato: 100 giri; per ogni caso un'altra societa' a caso fra quelle che alla seduta prima hanno prezzo e scambi richiesti e settore ammesso e noto (intestazioni lette, `sec_sic.csv`, altrimenti scheda della societa' sul sito della SEC; senza settore = fuori, cosi' escono i fondi). Seme 356.
23. "Farmaci" = settori 2833-2836 e 8731.

## Aggiunta il 2 gennaio 2027 alle 06:50 (UTC), dopo la lettura dei 20 casi, nessun rendimento calcolato
24. Controllo a mano: "programma nuovo di azioni ordinarie" = il deposito apre davvero un programma. Non contano: un'offerta con sottoscrittori che cita soltanto un programma, e un accordo vecchio rimesso in un prospetto nuovo (il file delle regole, nei 10 casi del conteggio, non conta fra i buoni INN, "un accordo del 2017 rimesso in un prospetto nuovo"). L'altra lettura possibile (nuovo = la definizione meccanica dei 365 giorni) e' scritta in `RISULTATI.md` con il suo numero.
