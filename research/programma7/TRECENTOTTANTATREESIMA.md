# Prova 383 — ricerca nei dati: dalle ore ai giorni (idea 423)

Terreno scritto dalla sessione principale il 2 gennaio 2027, prima di ogni calcolo. Non c'è un'idea da verificare: la regola la trova chi cerca, guardando i dati («l'obiettivo è trovare, non andare a indovinare ma a trovare», il proprietario, 2 gennaio 2027). Nessun risultato di altre prove in questo file.

## Dove si cerca
Dove si muovono i soldi dentro la giornata e nei giorni subito dopo: candele a 1 ora di tutte le monete, funding, premio del perpetuo, volumi, e i minuti dove ci sono. Tenute da un'ora a tre giorni.

## Gli anni
* **Ricerca**: 2021-2022, più il 2020 dei perpetui da quando ci sono e il 2018-2020 a pronti dove bastano apertura, chiusura e volume. I dati si leggono solo con `research/src/anni_di_ricerca.py`, che si ferma al 31 dicembre 2022.
* **Giudizio**: 2023-2024. Chi cerca non lo legge mai. Lo calcola un altro ricercatore, una volta sola, con le ricette già salvate.
* Il 2025-2026 è chiuso come sempre.

## Che cosa può variare
Tutto: le monete (una, poche, tutte), l'ora, il fatto che fa partire l'operazione, i segnali e quanti insieme, comprare o vendere o tutti e due, ordini a mercato o in attesa, uscite, durata fino a tre giorni, quote, quante posizioni, copertura, leva. Nessun tetto ai tentativi.

## Che cosa si cerca
La ricetta che fa crescere di più il conto dopo tutte le spese, con una discesa fino al 35% (è lo stop dei conti) e una leva fino a 3 volte il conto. Deve poter chiudere ogni anno in guadagno.

## Spese, minimi, conto
Come da metodo (`METODO_PROVE.md`, parti 2 e 5): conto da 1.000 USDT, accanto 10.000; spese, funding, margine e minimi veri sempre accesi.

## Che cosa si consegna
1. Il programma della ricerca e, nel registro delle varianti, una riga per ogni famiglia di tentativi con quante versioni ha.
2. **Da una a tre ricette congelate**, in ordine, con un programma che va da solo su qualunque anno: ogni scelta scritta, e per i modelli come e quando si riallenano, sempre solo col passato.
3. Quanto rendono negli anni di ricerca, pezzo per pezzo, e quanto rende una ricerca uguale su segnali mescolati.
4. Il perché che si vede nei dati: chi paga. Se non si capisce si scrive «non si capisce».
Se non c'è niente che valga la pena, lo si scrive e non si congela niente.

## Esame (`REGOLE_COMUNI.md` sezione 4, `ASTICELLA.md` sezione 8)
L'esame in vigore su tutto il 2021-2024. In più, sul 2023-2024 da solo: i due anni in guadagno e probabilità che non sia fortuna da 0,95. Ogni ricetta fa l'esame da sola; se ne passa più d'una va avanti quella con il t più alto.

## Il periodo chiuso: che cosa deve succedere per passare
Punto 12 del metodo.

## Ricette congelate
Scritte dalla sessione principale il 2 gennaio 2027 alle 15:30 UTC, dopo la ricerca e **prima di leggere il 2023-2024**. Il programma è `trecentottantatreesima.py`, salvato insieme a questo testo: il giudizio lo usa così com'è. Ogni numero delle ricette è in `RICETTE` e `_CONTO`; la descrizione intera è nella parte 3 di `RISULTATI_TRECENTOTTANTATREESIMA.md`.

Comune a tutte e tre: le 150 monete più scambiate nei 30 giorni chiusi prima; decisione all'apertura dell'ora con le candele già chiuse; ordini a mercato; metà valore comprato e metà venduto, corretto per quanto ogni lato segue il mercato; peso inverso al ballo della moneta, mai oltre il 12% del lato; leva ridotta quando il ballo orario mediano supera l'1,5%; vantaggio a chi è già dentro; ritocchi solo oltre 2 punti del conto; una venduta che sale del 30% si ricompra e resta ferma 24 ore.
* **A**: alberi di decisione a 8 e a 24 ore (pesi 1,5 e 0,5), due copie ciascuno, riallenati il 1° gennaio, aprile, luglio e ottobre su tutto il passato già noto; decisione ogni ora; 12 monete per lato; leva 3.
* **B**: gli stessi modelli; decisione ogni 4 ore; 15 monete per lato; leva 2,5.
* **C**: formula di sei segnali, senza modelli; decisione ogni 4 ore; 20 monete per lato; leva 3.

**Prima del giudizio**: le settimane fino a dicembre 2022 devono essere uguali a `ricerca_settimane_*.csv`. Dove il 2023-2024 cambia i dati di prima (monete che tornano, universo) la differenza si spiega prima di andare avanti; se non si spiega ci si ferma.

**Chi va avanti** (cambiato adesso, prima di leggere il 2023-2024): ogni ricetta che passa il suo esame va avanti da sola, con la sua revisione e il suo 2025-2026 una volta sola. Il motivo: il t di una ricetta scende anche per i mesi molto buoni, e sceglierne una sola con il t manderebbe indietro quella che fa crescere di più il conto.

**Controlli che informano e non bloccano**, sul 2023-2024 e sui due anni separati: prezzi veri due minuti dopo l'ora con uno scatto intero di scarto; scarto 0,10%; un'ora dopo; mai oltre lo 0,5% del volume del giorno; senza i cinque giorni migliori; solo le 50 monete più scambiate; conto da 10.000. Le cifre composte sono solo aritmetica: accanto si scrive sempre la somma dei giorni e la riga con il tetto dello 0,5%.

## Dati completi (scritto il 2 gennaio 2027 alle 16:35 UTC, prima di conoscerne l'effetto)
Il premio del perpetuo e il volume a pronti in casa erano stati scaricati solo per le monete passate almeno una volta fra le 100 più scambiate di tutta la storia. Nell'universo delle 150 ne passano 343: 88 non hanno nessun premio, 93 nessun volume a pronti. Il dato che manca può quindi dire ai modelli «questa moneta non diventerà mai grande», che nel momento della scelta non si sa. È un errore nei dati, non nella ricetta. Trovato dalla sessione principale dopo il giudizio, con un conteggio senza rendimenti (3,1%, 2,9%, 1,7% e 7,4% dei giorni-moneta nei quattro anni).

* Il premio e i pronti mancanti sono stati scaricati (dove la coppia a pronti esiste). Ricette e programma restano identici: cambia solo il dato letto.
* **Il voto che conta è quello con i dati completi**, su tutto il 2021-2024 e sul 2023-2024 da solo, per A e per B, con le stesse soglie. Se con i dati completi una ricetta non passa, si ferma, anche se con i dati di casa passava. C resta fuori.
* Il 2025-2026, se si apre, si calcola con i dati completi.

(L'ora giusta del paragrafo qui sopra è 16:28 UTC, quella del salvataggio; il calcolo con i dati completi è finito alle 17:40.)

## L'apertura del 2025-2026 (scritto il 2 gennaio 2027, prima di aprirlo)
Con i dati completi A e B passano l'esame e la revisione (`audits/reports/2027-01-02-PROVA_383.md`: PASS per tutte e due). Ogni ricetta va avanti da sola: si aprono A e B insieme, **una volta sola**, con il programma congelato (`3a4e3a8d`) e senza toccare un numero. Le serie di riferimento del 2021-2024 sono i file `completi_*` in `risultati_trecentottantatreesima/`.

**I dati**
* Premio del perpetuo e volume a pronti si leggono con `lettori.premio_completo` e `lettori.pronti_completi`: tutti i contratti dell'archivio, senza nessun elenco scelto guardando la storia. Le due funzioni si fermano se in casa manca un file che nell'archivio c'è.
* Candele a 1 ora e funding di tutti i contratti del pannello, fino al 31 dicembre 2026.
* **I contratti che non sono monete** (azioni, fondi, indici, metalli, valute) non entrano nelle 150: li toglie il pannello, dal giorno in cui il contratto lo diventa, come nel 2021-2024. Prima di guardare un rendimento si scrive l'elenco dei contratti entrati nelle 150 dal 2025 e si controlla che siano tutti monete.

**Prima di leggere il 2025**: le 208 settimane del 2021-2024 devono tornare uguali alle serie di riferimento (entro un milionesimo). Dove non tornano si spiega quale dato è cambiato; se non si spiega ci si ferma.

**Il conto**: nuovo, 1.000 USDT il 1° gennaio 2025, fino al 31 dicembre 2026. I modelli si riallenano ogni trimestre come sempre, su tutto il passato già noto.

**Che cosa deve succedere per passare**, per ogni ricetta da sola (punto 12 del metodo): conto composto positivo; Sharpe settimanale almeno la metà di quello del 2021-2024 (A 5,05, quindi da 2,53; B 4,73, quindi da 2,36); discesa a fine ora non oltre 1,5 volte quella del 2021-2024 (A 61%, B 57%). Si scrive accanto se il 2025 e il 2026 sono tutti e due in guadagno.
Il guadagno è sceso ogni anno (lo Sharpe del solo 2024 è 2,84 per A e 1,81 per B), quindi il secondo punto è il più difficile. Resta com'è. Se manca solo quello, decide il proprietario.

**Calcolato accanto, nella stessa apertura** (informa, non cambia l'esito):
1. entrando 1 e 2 minuti dopo, con i minuti veri di tutte le monete usate. Il numero da mostrare al proprietario è quello di 1 minuto dopo;
2. posizioni × 0,75 e × 0,5;
3. scarto 0,10%; mai oltre lo 0,5% del volume di un giorno; conto da 10.000;
4. senza i cinque giorni migliori; solo le 50 monete più scambiate; comprate e vendute separate; mese per mese.

Chi calcola è un ricercatore che non ha scritto la ricetta. I risultati vanno in file `vault_*`.
