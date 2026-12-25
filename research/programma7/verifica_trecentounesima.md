# Verifica della prova 301 (CF, la febbre coreana fuori dalle vendite di F5)

Regole `TRECENTOUNESIMA.md`, commit `26bb80a` (25 dicembre 2026, 06:15 UTC). Verifica del 25 dicembre 2026: nessun rendimento calcolato né guardato, nessuna variante eseguita,
niente nel registro delle varianti. Si sono usati solo volumi, prezzi in won e in dollari dello stesso giorno (per riconoscere le monete) e i pesi di F5, tutto fino al 31 dicembre 2024.

## Esito
Le regole sono eseguibili con i dati che ci sono, **dopo aver chiuso il punto 1** (decide il cancello 0). Gli altri punti hanno una scelta proposta qui sotto.

## Cancello 0 (su CF-A, 208 lunedì dal 4 gennaio 2021 al 23 dicembre 2024)

| condizione | soglia | trovato |
|---|---|---|
| monete-settimana tolte | 60 | **63** (sopra) |
| settimane diverse | 40 | **47** (sopra) |
| 2021: settimane / monete-settimana | 8 | 19 / 26 |
| 2022 | 8 | 9 / 12 |
| 2023 | 8 | 12 / 17 |
| 2024 | 8 | **7 / 8** |

**Se gli 8 sono settimane, il cancello non passa (2024 ne ha 7) e l'esito è «inconcludente». Se sono monete-settimana, passa per zero di margine.**

Il passaggio dai dati di partenza (CF-A): 5.113 monete-settimana vendute da F5 (media 24,6 a settimana, minimo 5); 1.366 con un mercato in won aperto da 60 giorni; 1.349 con q e almeno 6 valori prima;
837 con q almeno al 10%; 89 con q almeno il doppio della mediana; **63 con tutte e due** (30 monete diverse). Settimane con 1 tolta 33, con 2 12, con 3 2. Peso tolto, sul lato venduto, nelle settimane in cui si toglie: medio 7,2%, mediano 4,8%, massimo 41,2%.

CF-B (solo per informazione): 3.992 vendute, 46 tolte in 34 settimane (2021-2024: 17, 5, 8, 4 settimane; 23, 6, 12, 5 monete-settimana); peso tolto medio 9,0%, mediano 5,7%, massimo 41,2%.

I conteggi **non cambiano** (identici, anno per anno) aggiungendo le monete rilanciate (punto 6), le rinominate (punto 7) o convertendo la somma in won con un cambio solo (punto 2).

## Punti da chiudere, con la scelta proposta

1. **«almeno 8 in ogni anno»: 8 di che cosa?** La frase finisce su «settimane diverse»; una regola precedente scrive invece l'unità principale («almeno 300 eventi in almeno 150 giorni diversi e almeno 30 eventi in ogni anno»).
   Le due letture danno esiti opposti. Proposta: **settimane** (la più severa, quella che avevo scelto prima di contare; non è però scritta altrove, e ora i numeri si sono visti). La decide la sessione principale.
   Da scrivere anche: se «inconcludente», il programma **si ferma prima dei rendimenti** (proposta) oppure calcola e riporta senza verdetto.
2. **Valore scambiato in won → dollari.** Giorno per giorno: valore in won del giorno diviso per (Bitcoin in won / Bitcoin in USDT di quel giorno), poi somma dei 7 giorni; USDT vale un dollaro. Su Binance `quote_volume` del pannello. Cambio presente in tutti i giorni.
3. **Mercati aperti da poco.** Data di apertura = prima candela del file; alla decisione del lunedì servono `lunedì − prima candela ≥ 60`. I file partono dal 17 ottobre 2020 (effetto dei blocchi di 200 giorni dello scaricatore): abbastanza per le 8 domeniche prima del 3 gennaio 2021.
   Controllato: per i file che partono dopo, il primo mese coincide con il primo mese dell'interfaccia di Upbit (nessun file troncato all'inizio); nessun giorno mancante dentro i file.
4. **Mediana delle 8 domeniche.** Le 8 domeniche di calendario prima di quella della decisione (quella esclusa), che la moneta fosse venduta o no; un q vale se i 7 giorni hanno tutti candele di Binance con volume positivo e il mercato in won era già aperto il primo dei 7; almeno 6 valori.
   I 60 giorni si chiedono solo alla decisione, non ai valori passati. «Almeno 2 volte» e «almeno il 10%» compresi gli uguali.
5. **Monete con il multiplo (1000PEPE e simili).** Il valore scambiato è denaro: il multiplo non entra in q. Serve solo per abbinare il nome (`annunci.perpetuo`, come nella 114). Nessun filtro sul prezzo né il minimo di 100 milioni di won al giorno della 114 (le regole non li prevedono).
   BTTUSDT ha un premio di prezzo di −99,9% per il cambio di unità della moneta, ma è la stessa moneta: resta. Il Bitcoin, escluso dalla 114 perché era il riferimento del premio, qui è una moneta come le altre.
6. **Monete rilanciate (`..._prima_del_...`).** L'abbinamento della 114, sul pannello di oggi, le perde: i dati 2021-2024 di CVC e LIT stanno sotto quel nome. Proposta: abbinare con il nome di base. Su 4 vendute da F5: CVC ha il mercato e il prezzo coincide (premio mediano 1,3%); per LIT il mercato `KRW-LIT` di oggi non ha dati fino al 2024 (quindi niente); CTK e TLM non hanno mercato.
7. **Monete rinominate.** `KRW-A` porta la storia di EOS e `KRW-POL` quella di MATIC (prezzi coincidenti: premio mediano 0,1% e 0,2%), `KRW-G` quella di GAL solo per 20 giorni. L'abbinamento «come nella 114» le lascia fuori. Proposta: **restare alla 114** (letterale) e dichiararlo; non cambia i conteggi.
   Restano senza dati anche Fantom, Klaytn, Render (mercato nuovo dal dicembre 2024), AGIX, OCEAN, TOMO, REEF: si dichiara insieme ai mercati chiusi (chi è stato tolto da Upbit non si vede).
8. **Elenco dei mercati.** Cambia ogni giorno: si salva quello usato in `risultati_trecentounesima/mappa.json`, e si legge da lì. Lo scaricatore della 114 salva anche dati fino a ottobre 2026: il programma taglia al 31 dicembre 2024 con un controllo.
9. **Il peso tolto.** Si azzera il peso della moneta e gli altri venduti si moltiplicano tutti per lo stesso numero, in modo che il lato venduto conservi la stessa somma della base di quella settimana. La memoria della banda di F5 non cambia (la moneta torna il lunedì dopo se non ha più la febbre).
10. **CF-B e il tetto.** Ordine: base (tendenza e tetto) → si toglie → ridistribuzione in proporzione → tetto riapplicato (`d282.tetto`, l'eccesso va agli altri o resta in contanti). Sui dati la ridistribuzione non supera mai il tetto, quindi l'ordine non pesa.
11. **Lato venduto con poche monete.** Dopo il taglio restano almeno 4 monete; una sola settimana scende sotto 5. Proposta: si applica sempre, senza il minimo di 5 per lato della regola della tendenza (le regole non lo prevedono); se non ne restasse nessuna, il lato resta come la base (non succede mai).
12. **Motivo economico.** Una sola volta, sulle vendute di F5, e vale per le due varianti. Per ogni settimana con almeno una moneta con la febbre e almeno un'altra venduta: media delle prime meno media di tutte le altre vendute (anche senza mercato in won). Con **una sola** moneta con la febbre la differenza si calcola normalmente.
    Il numero è la media delle settimane valide (47), ognuna con peso 1. Rendimento: `ps["R"]`, prezzo dall'apertura del lunedì a quella del lunedì dopo. Blocchi di 4 settimane di calendario consecutive sulle 208 (circolari, le settimane non valide ignorate), 1.000 giri, seme 301, limite inferiore = 2,5° percentile.
13. **A caso.** Ogni settimana lo stesso numero di monete che toglie quella variante, estratte senza ripetizione fra le **vendute dalla sua base con un mercato in won aperto da 60 giorni** (anche se q non è calcolabile); stessa ridistribuzione, stesso tetto, motore orario intero con stop.
    Un generatore con seme 301 per variante; 500 giri; il composto della variante deve essere strettamente sopra il 95° percentile. Le vendute estraibili sono almeno 2 nelle settimane di taglio e sempre più di quelle da togliere.
14. **Le 10 monete-settimana che pesano di più.** Ordinate per valore assoluto di (peso tolto × rendimento di prezzo della settimana); «senza quelle» = la variante rifatta lasciando quelle 10 dentro. «Peso medio tolto» = quota del lato venduto, sulle settimane di taglio (si scrive anche su tutte le 208).
15. **Basi ed esame.** F5 e F5 con tendenza e tetto ricalcolate nello stesso programma con lo stop orario (come le prove 296-297), dopo i file orari aggiunti il 24 dicembre. «Più alto» e «non più basso» sul 2021-2024; «almeno 3 anni su 4» sul composto di ogni anno contro la base; discesa oraria; `asticella.esame` con le 2 varianti insieme; il punto 5 sono il motivo economico e l'estrazione a caso.

## Cosa è stato scritto e due cose da sapere
* Candele giornaliere in won lette con `cinquantaduesima.candele` (97 mercati, più quelli dei controlli sui rilanci e sulle rinominate): le mancanti si sono salvate in `research/data/upbit/giorni`. Per `KRW-BNB`, `KRW-IOTX` e `KRW-STRK` la funzione non ha ricevuto candele (file vuoto).
* **Errori miei durante la verifica.** (a) Un comando conteneva un elenco a mano di file in `research/data/upbit/giorni`, vietato dal brief: il controllo automatico lo ha bloccato; non l'ho ripetuto e ho usato solo le funzioni esistenti.
  (b) I primi script hanno scritto tre file di appoggio (`diag.json`, `mappa.json`, `q.npz`) nella radice del repository: li ho spostati nella cartella temporanea. Nessun commit.
* Non ho eseguito il controllo dei giorni mancanti dell'archivio di Binance: va fatto prima del calcolo.

## Tempo previsto per il calcolo
Circa 45-60 minuti del mio lavoro: scrittura e controllo del programma, poi circa 20-30 minuti per le 1.000 corse a caso (circa 4 secondi l'una, stimati dagli orari del registro della prova 297, con 3 processi). Se il cancello si chiude «inconcludente», pochi minuti.
