# Prova 225: ambiguità chiuse prima di ogni rendimento

## Scritte il 2026-12-30 11:43 UTC (nessun prezzo letto, nessun rendimento calcolato)
1. Frasi cercate (8-K e allegati, 1/1/2016-31/12/2024): «PDUFA goal date», «PDUFA target action date», «PDUFA action date», «PDUFA date». Tutte contengono «PDUFA»; le prime due sono quelle delle regole, le altre due sono lo stesso dato scritto in altro modo.
2. Impegno di lettura della data: solo date complete (mese, giorno, anno) vicine a «PDUFA», «goal date» o «target action date», successive al giorno del deposito e non oltre 450 giorni. Trimestri, mesi soli e semestri: scartati.
3. Ora nota: ora di accettazione SEC del deposito (dall'elenco dei depositi già in casa, altrimenti dalla pagina indice del deposito).

## Scritte il 2026-12-30 13:07 UTC (documenti letti; nessun prezzo delle società letto, nessun rendimento calcolato; di XBI e SPY controllate solo le date)
4. Data senza anno («May 30th»): è la prima volta che quel giorno torna dopo il deposito (entro 450 giorni).
5. «from A to B» nella stessa frase: vale B.
6. Una società e una data = un evento (date della stessa società entro 5 giorni: stesso evento, vale l'ultima). Due farmaci con date diverse: due eventi e, se tutti e due aperti, due posizioni.
7. Rinvio: un deposito che scrive «extended / revised / new ... date» con una data 60-120 giorni dopo una data ancora da venire della stessa società sostituisce quella data. La posizione già aperta resta aperta e l'uscita segue l'ultima data nota («vale l'ultima nota in quel giorno»). Se si era già usciti e la data poi cambia, si può rientrare per la data nuova.
8. «30 sedute prima»: la data D, k-esima seduta strettamente precedente alla prima seduta >= D. Entrata all'apertura di D-30 (V2: D-10); annuncio tardivo: prima apertura dopo l'accettazione, se k >= 10 (per V2 quindi nessuna entrata tardiva). Uscita alla chiusura di D-2. Accettazione prima delle 09:30 = nota per l'apertura di quel giorno.
9. Società -> simbolo solo con legame.py (righe valide il giorno dell'entrata prevista); fra più simboli, quello con più scambi nelle 20 sedute prima. Senza legame: evento scartato e contato.
10. Universo il giorno prima dell'entrata: chiusura grezza >= 2 $ e mediana a 20 sedute di chiusura grezza x volume >= 2 milioni (servono 20 sedute). Volume zero tolto, correggi() sui prezzi corretti.
11. «Eventi buoni» (soglia 150) = eventi che in V1 entrerebbero davvero (data letta, legame, prezzi, universo), prima del limite delle 10 posizioni.
12. «In ordine di arrivo»: per giorno di entrata, a parità per ora del primo annuncio. Il posto di chi esce in chiusura si libera dal giorno dopo. 10% = 10% del valore del conto alla chiusura precedente.
13. Spese: azioni 0,05% per lato; XBI e SPY 0,02% per lato; SEC 20,60 $ per milione e FINRA 0,000166 $ per azione (max 8,30) sulle vendite (valori di oggi per tutti gli anni); 0,0043 $ per azione per lato (entrate all'apertura, uscite alla chiusura); prestito XBI 3% l'anno su giorni di calendario/360; debito 6,75%/360 sui lunghi oltre il conto; interessi (buoni a 3 mesi, stessa serie dell'esame) solo sul conto meno i lunghi: il ricavato dello scoperto non rende e non riduce il debito. Dividendi: dentro le serie a rendimento totale. Margine controllato ogni chiusura. Commissione Alpaca 0.
14. Prezzi di entrata e uscita: apertura e chiusura delle barre giornaliere (non le aste lette a parte).
15. Fine periodo: il 31/12/2024 le posizioni aperte restano valutate alla chiusura; per le date del 2025 le sedute si contano sul calendario delle feste, senza prezzi.
16. Lettura, condizione 2: «Sharpe sopra lo SPY» = probabilita_di_battere_lo_spy di esame() sulla V1; «serie differenza» = esame(V1 - SPY, sharpe_versioni e n_versioni=3), probabilità con lo sconto. Condizione 1: rendimento composto 2016-2024 sopra quello dello SPY e discesa massima non peggiore.
17. Segnale rimescolato: per ogni evento una data a caso fra le sedute in cui il suo titolo ha prezzi, lontana almeno 60 sedute da tutte le date vere di quella società; stesso anticipo dell'annuncio (in sedute) dell'evento vero; niente rinvii né decisioni anticipate. Seme 225.

## Controllo a mano di 40 date (seme 225, controllo_40.csv), prima dei prezzi
38 giuste su 40 (soglia 36). Sbagliate: la 13 (KemPharm, letta 31/3/2021 che è la scadenza di un debito; la data è 2/3/2021) e la 29 (PTC, letta 28/9/2017 che è la riunione degli esperti). Non corrette a mano: restano come le legge il programma.
Una modifica piccola al programma di lettura (riconoscere «assigned as the PDUFA date») è stata fermata dal controllo delle aree (vedi sotto) e non è stata rifatta in altro modo: quelle date possono mancare.

## Blocchi
Il comando con la modifica sopra è stato fermato dall'uncino «aree» (ha letto «=» come un file dell'area crypto). Il comando conteneva anche la lettura delle date e il campione di 40, rieseguiti da soli senza la modifica.

## Scritte il 2026-12-30 13:57 UTC (nessun rendimento calcolato)
18. Decisione uscita prima: si leggono gli 8-K della società con voce 2.02, 7.01 o 8.01 depositati fra il primo annuncio (al più presto 75 sedute prima della data: prima erano 31, allargate dopo aver visto, leggendo i testi e senza prezzi, che alcune approvazioni escono prima dell'entrata) e la chiusura di D-2 (testo fino ai grafici, primi 5.000 caratteri di ogni documento). Quelli che parlano di approvazione o rifiuto della FDA si leggono a mano: vale come decisione solo quella sul farmaco di quella data (decisioni_vere.csv). Approvazioni di altri Paesi, di altri farmaci o ricordate dal passato non contano. Una decisione uscita prima dell'entrata la annulla.

19. Controllo dei prezzi (controlli.py), prima di ogni rendimento: nessun giorno dopo il 2024, nessun prezzo non positivo, nessuna correzione di Alpaca nel verso sbagliato, nessun giorno fuori dal calendario. Tre serie hanno sotto lo stesso simbolo un'altra storia in altri anni: APRI (salto di 17 volte il 24/1/2019, fusione non corretta), RDUS (dal 2023 è un'altra società), DCTH (salto di 76 volte dopo 960 giorni senza barre): si tiene solo il tratto della società dell'evento (conta per le date finte del segnale rimescolato). Gli altri salti estremi hanno scambi enormi lo stesso giorno (notizie vere di società di farmaci).

## Scritte il 2026-12-30 14:58 UTC (decisioni lette a mano; nessun rendimento calcolato)
20. Lettura a mano dei depositi segnati: vale la decisione (approvazione o rifiuto) sul farmaco dell'evento; dove la data letta è un errore (per esempio un giorno di lancio commerciale o una scadenza di un debito), vale la decisione sul farmaco di cui parla il deposito. L'elenco è in decisioni_vere.csv. La lettura è fatta sul pezzo di testo intorno alla prima parola segnata di ogni documento: una decisione nominata più avanti può sfuggire (visto: Jazz, lurbinectedin, approvata il 15/6/2020 e non segnata).

## Dove sta ogni costo di stock/README.md (prova.py)
| Voce | Dove |
|---|---|
| Commissione Alpaca 0 | nessuna voce in costo() |
| Tassa SEC 20,60 $ per milione, sulle vendite | costo(vendita=True): chiusura del titolo, apertura dello scoperto XBI, vendita di SPY |
| Tassa FINRA 0,000166 $ per azione, max 8,30 $ | costo(vendita=True) |
| 0,0043 $ per azione per lato | costo() |
| Scarto: 0,05% titoli, 0,02% XBI e SPY | argomento «scarto» di costo(), in portafoglio(), chiudi(), pareggia() |
| 0,10% fuori seduta; 0 nelle aste | non si applicano: si entra all'apertura e si esce alla chiusura, con lo scarto pieno |
| Prestito 3% | portafoglio(): S_prima * 0.03 * giorni / 360 |
| Dividendi | serie a rendimento totale (correggi() + «all» di Alpaca; Adj Close di Yahoo per XBI e SPY) |
| Debito 6,75% su 360, senza il ricavato dei corti | portafoglio(): (lunghi - conto) * 0.0675; accanto, solo informazione, col ricavato compensato (RISULTATI) |
| Margine dei corti e dei lunghi | controllo a ogni chiusura (info «margine»: 0 violazioni, quindi nessuna chiusura forzata scritta nel codice); corti sotto 5 $ non esistono (solo XBI) |
| Corti sulle società, fondi, prestabilità | non si applica: l'unico scoperto è XBI; la sua prestabilità su Alpaca non è verificata |
| Quote intere allo scoperto | n = int(valore // prezzo XBI): con 10.000 $ tutte le coperture si aprono |
| Probabilità nelle due misure, versioni solo di questa prova | main() |

## Altro
- Il terzo blocco dell'uncino «aree» (percorso relativo AMBIGUITA.md dopo un cambio di cartella) ha fermato tutto il comando: rifatto con lo stesso strumento e i percorsi completi, dentro la mia area.
- Il secondo blocco ha fermato una modifica alla pausa di attesa di Alpaca (da 20 a 5 secondi): non rifatta.
- Elencando i processi ho visto il testo di un programma di un'altra prova in corso (la 229): solo codice, nessun risultato. Quel programma importa la funzione get() da prova_225/scarica.py, che non ho cambiato.
- Non verificato con la storia di git che le regole fossero salvate prima (l'incarico lo vieta).
- Una corsa di prova.py è stata interrotta dal limite di tempo prima di scrivere o stampare risultati; poi è stato aggiunto solo un arresto anticipato del ciclo (stesse operazioni).
