# Prova 305. Comprare alla ripresa dopo una pausa al ribasso (pause obbligatorie di borsa)

Scritta il 31 dicembre 2026, prima di ogni calcolo. Nessun rendimento guardato. Conto di partenza 10.000 $.

## Perché dovrebbe funzionare
Quando un titolo si muove troppo in fretta la borsa è obbligata a fermarlo per 5 minuti e poi riapre con un'asta. Dentro un crollo veloce finiscono ordini di chi è costretto a vendere (ordini di uscita automatica, margini, panico):
chi compra alla ripresa fornisce liquidità quando è scarsa e si fa pagare. Perde dall'altra parte chi vende senza poter aspettare. Gli eventi sono molti di più nei giorni di crollo: è una strategia che ha occasioni proprio quando la borsa scende.

Fonti (nessun guadagno dichiarato vale come prova):
* uffici studi della SEC, «Limit Up-Limit Down Pilot Plan and Associated Events» (https://www.sec.gov/files/dera-luld-white-paper.pdf): dopo molte pause sui titoli grandi il prezzo torna presto dentro le bande; sui titoli piccoli meno della metà delle pause lunghe. Misura il ritorno nelle bande, non un guadagno;
* video «The ONLY Halt Trading Strategy You Need», YouTube, https://www.youtube.com/watch?v=FchWSzr4MV8 (visto solo titolo e descrizione: regole e autore non verificati).

Rischio contrario, scritto prima: se la pausa nasce da una notizia vera il prezzo continua a scendere.

## Dato e disponibilità
* Barre al minuto di Alpaca dal 2016 (gratuite, anche società uscite dalla borsa: `stock/README.md`).
* Elenco ufficiale delle pause della borsa di New York, gratuito e senza registrazione: `https://www.nyse.com/api/trade-halts/historical/download?haltDateFrom=AAAA-01-01&haltDateTo=AAAA-12-31` (provato il 31 dicembre 2026: risposta regolare; vuoto per 2016, 2017 e 2018; righe per anno, contando tutte le cause e tutti i titoli: circa 1.200 nel 2019, 14.900 nel 2020, 5.600 nel 2021, 6.900 nel 2022, 9.400 nel 2023, 11.200 nel 2024). Colonne: data, ora, simbolo, borsa, causa, ora di ripresa.
* Il conteggio delle sole pause di prezzo, per anno e per borsa, **non è stato fatto** (un blocco ha fermato il comando): lo fa il ricercatore prima di tutto.
* Dato mai usato: l'elenco delle pause.

## Il segnale, uguale per tutti gli anni (ricostruito dalle barre)
Poiché l'elenco ufficiale non copre il 2016-2018, il segnale si ricostruisce dalle barre al minuto in tutti gli anni:
1. **pausa** = almeno 5 e al massimo 20 minuti consecutivi senza barre durante la seduta;
2. **al ribasso** = la chiusura dell'ultima barra prima del buco è almeno l'8% sotto il massimo delle 5 barre (5 minuti di orologio) che finiscono con quella;
3. ultima barra prima del buco fra le 09:45 e le 15:30 di New York; solo la prima pausa al ribasso del giorno per quel titolo.
Il segnale è noto alla ripresa. Per non scaricare tutto si leggono le barre al minuto solo dei titoli-giorno in cui (massimo − minimo) / massimo della barra giornaliera è almeno 8%: ogni evento che soddisfa il punto 2 ha per forza questa escursione, quindi il filtro non usa il futuro. Il ricercatore conta prima i titoli-giorno e lo spazio (stima: circa 200.000 titoli-giorno, 8.000 richieste).

**Controllo prima di ogni rendimento**, sul 2019-2020 contro l'elenco ufficiale (causa «LULD pause»): fra gli eventi ricostruiti almeno l'80% è nell'elenco, e fra le pause ufficiali che rispettano i punti 2 e 3 e l'universo se ne ritrova almeno l'80%. Se non passa, la prova si ferma: non si cambiano le soglie guardando i rendimenti.

## Universo
Azioni ordinarie (fuori fondi quotati, diritti, unità, buoni, privilegiate, con un elenco proprio), serie di `stock/ricerca/serie_complete.py` con `correggi()` di `rettifiche.py`. Il giorno prima: prezzo grezzo almeno 3 $ e mediana a 20 sedute degli scambi in dollari almeno 2 milioni.

## Entrata, uscita, quote
* Entrata: chiusura della **seconda** barra al minuto dopo la ripresa (l'asta di riapertura non si dà per presa), più lo scarto.
* Quota: 10% del valore del conto per evento, al massimo 10 posizioni aperte insieme, in ordine d'ora (a parità d'ora, ordine alfabetico). Niente debito. Il resto in contanti con gli interessi (`stock/ricerca/contanti.py`). Ordine non oltre l'1% degli scambi in dollari della barra di entrata moltiplicati per 10; altrimenti quota ridotta.
* **V1 (fissata)**: uscita all'asta di chiusura dello stesso giorno.
* **V2**: uscita alla chiusura della barra di 30 minuti dopo l'entrata.
* **V3**: uscita all'asta d'apertura del giorno dopo.
Con 10.000 $ ogni posizione è di circa 1.000 $: si comprano quote intere o frazioni, di norma nessuna posizione resta impossibile (contare quante hanno prezzo sopra 1.000 $).

## Spese
Commissioni 0; tasse di vendita SEC e FINRA di `stock/README.md`. Scarto e slittamento **0,30% per lato** sulle barre al minuto (più dei valori del README, perché sono momenti agitati); nelle aste 0,05%. Accanto, solo come informazione: 0,10% e 1% per lato.

Regola del giornaliero: fino al 4 giugno 2026 un conto a margine sotto 25.000 $ non poteva chiudere più di 3 operazioni in giornata in 5 sedute; da allora la regola è stata sostituita (avviso FINRA 26-10, pagina di Alpaca). La prova non la applica al passato e lo dice.

## Lettura, scritta prima
Passa se la V1:
1. rende più dello SPY degli stessi giorni (dividendi compresi) con discesa peggiore non superiore;
2. ha le due probabilità di battere lo SPY almeno 0,80 (`stock/README.md`; `esame()` di `stock/ricerca/prova_001/esame.py` con `contanti=`, `sharpe_versioni=` delle tre versioni, `n_versioni=3`);
3. segnale rimescolato, 100 giri: per ogni evento, stesso giorno e stesso minuto di entrata, un titolo a caso fra quelli dell'universo scaricati quel giorno e senza pausa; il criterio del punto 1 passa al massimo in 5 giri su 100;
4. **esame intero** (`stock/ricerca/giudizio.py`): nessun anno del 2016-2024 in perdita contato oltre gli interessi sui contanti, t robusto da 3, probabilità da 0,80.
Segnale a un soffio dalla soglia (8%, 5 minuti): si usa la soglia com'è, con i numeri non arrotondati.

## Secondo periodo
Si apre solo se passa lettura, esame e revisione. Per passare: stesso codice, rendimento sopra lo SPY degli stessi giorni con discesa non superiore.

## Cosa la fa fallire
Il controllo della ricostruzione non passa; il guadagno sta tutto in un anno o in pochi eventi; il guadagno sparisce con lo scarto scritto; il rimescolato passa quanto il segnale.

## Parentele
Cercate le parole «sospes», «pausa», «circuit», «interruzion», «fermat», «rimbalzo»: nessuna prova sulle pause di borsa. Parenti di meccanismo (rimbalzi dopo un calo): prove 151 e 152 (crolli d'apertura). Qui la domanda è un'altra: l'evento è il blocco obbligatorio dentro la seduta.

## Stima onesta
Se riesce può rendere decine di punti l'anno (molti eventi, quota 10%). Probabilità di passare tutto: circa 10%, soprattutto per scarti larghi e notizie vere dietro le pause.

## Nota della sessione (31 dicembre 2026, prima di ogni calcolo; vale al posto dei punti che cambia)
* **Il segnale viene dall'elenco ufficiale, non si ricostruisce.** L'archivio pubblico di Nasdaq (`https://www.nasdaqtrader.com/rss.aspx?feed=tradehalts&haltdate=MMGGAAAA`, senza registrazione, una richiesta per giorno di borsa) copre anche il
  2016-2018 e porta simbolo, borsa, causa, ora della pausa e ora di ripresa (provato: 27/6/2016, 20/1/2016, 15/3/2017, 5/2/2018, 12/3/2020). Pausa = causa `LUDP`. La ricostruzione dalle barre e il suo controllo non servono più.
* **Ritmo**: una richiesta ogni 6 secondi, nome di programma generico. Se il sito rifiuta (403 o una pagina invece dell'elenco) si aspetta e si riprova più tardi al massimo tre volte per giorno; non si usano altri nomi, indirizzi o trucchi per passare.
* **Controllo prima di ogni rendimento**: elenchi scaricati per almeno il 98% delle sedute del 2016-2024, e almeno il 95% delle pause di Nasdaq del 2019-2024 presenti anche nell'elenco della borsa di New York (stesso simbolo e giorno). Se uno dei due
  non passa, ci si ferma e la prova è non misurabile.
* **Al ribasso**: resta il punto 2 (chiusura dell'ultima barra prima della pausa almeno l'8% sotto il massimo dei 5 minuti che finiscono lì), misurato sulle barre al minuto dei soli titoli-giorno con una pausa. Resta il punto 3 (orario e prima
  pausa del giorno). Se nel 2016-2024 gli eventi sono meno di 300, o meno di 15 in un anno, la prova è non misurabile.
* **Entrata**: chiusura della seconda barra al minuto dopo l'ora ufficiale di ripresa; se in 15 minuti non ci sono due barre, l'evento si salta e si conta.
* **Segnale rimescolato**: per ogni seduta con eventi si scaricano le barre di 20 titoli dell'universo senza pause (seme 305) e i 100 giri pescano fra quelli.
* **Quote**: titoli con le frazioni solo se l'ordine è a mercato in seduta; accanto, quante posizioni non si aprirebbero a quote intere.

## Seconda nota della sessione (31 dicembre 2026, 17:15 UTC, prima di ogni rendimento; cambia solo da dove vengono le pause)
* **Cosa è una pausa**: la stessa cosa in tutte e due le fonti, cioè la pausa di volatilità di un singolo titolo, qualunque sia la sua borsa. Nell'archivio di Nasdaq ha causa `LUDP` per i titoli del Nasdaq e `M` per quelli delle altre borse: valgono
  tutte e due. Nell'elenco della borsa di New York ha causa «LULD pause». In `SCELTA_PAUSE.txt` va scritto `LUDP+M`.
* **Fonte per anno**: 2019-2024 l'elenco della borsa di New York (tutte le borse, già scaricato intero); 2016-2018 l'archivio di Nasdaq, dove quello di New York è vuoto. L'archivio di Nasdaq rifiuta spesso le richieste: chiedergli 754 sedute invece di
  2.264 è anche il modo più rispettoso.
* **Controllo prima di ogni rendimento** (al posto di quello della prima nota): (a) elenchi di Nasdaq per almeno il 98% delle sedute 2016-2018; (b) su 30 sedute del 2019-2024 prese a caso (seme 305), scaricate da Nasdaq per prime, almeno il 95% delle
  pause di Nasdaq è anche nell'elenco di New York e almeno il 95% di quelle di New York è in quello di Nasdaq (stesso simbolo, giorno e ora entro 2 minuti). Se uno dei due non passa la prova è non misurabile, senza un terzo tentativo.
* **Ritmo**: come lo ha trovato lo scarico (una richiesta ogni 30-60 secondi dopo un rifiuto); al massimo quattro tentativi per seduta in ore diverse.

## Terza nota della sessione (31 dicembre 2026, 19:00 UTC, prima di ogni rendimento)
* **Scarico da Nasdaq fermato**: dalle 18:06 UTC il sito rifiuta ogni richiesta, anche una al minuto. Non si insiste e non si cercano altre strade per passare. Restano le sedute già prese.
* **La prova si legge in due passi, con le stesse regole.** Primo passo: dal 23 agosto 2019 (primo giorno in cui l'elenco della borsa di New York segna le pause di volatilità) al 31 dicembre 2024, dati già completi. Se anche solo un anno intero fra 2020, 2021,
  2022, 2023 e 2024 è in perdita per la V1, contato come nell'esame, la prova **non passa**: qualunque numero del 2016-2019 non può rimediare, perché l'esame vuole ogni anno in guadagno. Le altre condizioni si riportano, ma sul primo passo da sole non bocciano e
  non promuovono. Il 2019 è un pezzo d'anno: si riporta e non decide.
* **Secondo passo, solo se il primo non boccia**: si cercano le pause del 2016-2018 e di gennaio-agosto 2019, con lo stesso codice e senza cambiare niente, e si giudica il 2016-2024 intero. Se restano introvabili la prova è non misurabile e nel paper non va niente.
* **Controllo prima di ogni rendimento** (al posto di quello della seconda nota): sulle sedute di Nasdaq già scaricate dal 23/8/2019 in poi, almeno 15, i due versi al 95% (stesso simbolo, giorno e ora entro 2 minuti). Se sono meno di 15 o un verso non passa, ci si ferma e si scrive.
* **Prezzi e società**: `ricerca/dati/barre_tutte.parquet` e `ricerca/dati/legame_tutte.parquet` al posto dei file vecchi (`stock/README.md`): gli eventi e i titoli a caso si ricontano con questi, prima dei rendimenti.
* **L'evento TLSA del 30/7/2020**: si guarda il fattore di correzione; se è uno sbaglio dei dati si corregge e si scrive, con l'effetto sulla sola V3.
