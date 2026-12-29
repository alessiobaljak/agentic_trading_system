# Prova 302 (SQ): il filtro della tendenza di F5 separato sul lato venduto e su quello comprato

Regole della sessione principale del 26 dicembre 2026, **scritte prima di ogni calcolo**. Idea 286 (strategy-scout, 20 dicembre; bozza `bozze/regole_guardia_lato_venduto_2026-12-20.md`), aggiornata alla strategia che gira sul secondo conto demo.

**Da dichiarare**
* Il filtro della tendenza sui due lati insieme è già stato scelto e provato (prove 275, 278, 282) sugli stessi anni: qui si scompone una cosa di cui si conosce già il risultato intero. Nessuna variante è quindi una scoperta indipendente.
* Dal 21 al 25 dicembre 2026 F5 con la tendenza ha perso su tutti e due i lati (comprate −2,3%, vendute +1,9%; `research/miglioramenti/misure_f5/f5tb_natale.py`). Il fatto spinge a fare la prova adesso, non indica un verso, ed è fuori dal periodo.
* Il dubbio del proprietario («quando il mercato sale questa strategia perde», 25 dicembre) si guarda nelle tabelle del punto 6, che sono solo descrittive e non decidono.

## 1. Il perché
* **Lato venduto**: F5 vende le monete con il funding alto. Se una di queste sta salendo forte, chi è venduto subisce una salita senza limite: il filtro la toglie. Qui il filtro ha un motivo chiaro.
* **Lato comprato**: F5 compra le monete con il funding basso o negativo, cioè quelle che la folla sta vendendo: spesso sono già scese. Chiedere che salgano può togliere proprio gli acquisti buoni. Qui il motivo è dubbio.
* **Serve a** scegliere meglio fra F5 e F5 con la tendenza per i soldi veri: una regola con metà filtro ha meno modi di sbagliare e cambia meno monete.
* **Stima**: probabilità 0,2 che un lato solo basti; valore circa 25 USDT l'anno su 1.000 (spese e giornate brutte in meno); **atteso circa 5**.

## 2. Dati, periodo, motore
Solo sviluppo: dal 4 gennaio 2021 al 29 dicembre 2024 (`research/src/vault.py`). Motore orario, 300%, stop di conto, ordini, spese e funding delle prove 296-297, senza cambiarli. Riferimenti ricalcolati nello stesso programma con gli stessi dati: **F5**
e **F5TB** (F5 con la tendenza T1_s sui due lati e il tetto del 50% per moneta).

## 3. Varianti (3, fissate)
Il filtro è quello di F5TB (`filtro_tendenza`, modo «s»), con la sua regola quando in un lato restano meno di 5 monete, applicato a un lato solo; il tetto del 50% per moneta si applica dopo, a tutte.
* **SQ-V**: filtro solo sul lato venduto. * **SQ-C**: filtro solo sul lato comprato.
* **SQ-F**: solo sul lato venduto e solo quando la salita è forte: esce la moneta il cui rendimento dei 20 giorni, diviso per la volatilità dei 30 giorni riportata a 20 giorni, è almeno **+1**. La soglia è scelta qui e non si tocca.

## 4. Controlli (scritti prima)
* **Parità**: il filtro applicato ai due lati deve ridare F5TB, e senza filtro F5 con il solo tetto: stessi pesi ogni lunedì, scarto massimo 1e-12.
* **Cancello 0** (prima dei rendimenti): ogni variante deve cambiare i pesi rispetto a F5TB in almeno 100 lunedì, e SQ-F deve togliere almeno 60 monete-settimana in almeno 40 settimane diverse; una variante che non passa si ferma.
* **La scomposizione**: per ogni settimana, il guadagno di SQ-V su F5 più quello di SQ-C su F5 si confronta con quello di F5TB su F5; si riporta la parte che non torna (interazione).

## 5. Esame
Ogni variante si confronta con **F5TB** (la sostituirebbe) e con **F5**. Passa se: (1) contro F5TB ha un composto più alto oppure almeno il 90% del suo con meno giri del conto; (2) Sharpe non più basso di oltre 0,05 di quello di F5TB e più alto di quello di F5; (3) discesa oraria
non più profonda di F5TB di oltre 3 punti; (4) batte F5 in almeno 3 anni su 4 e nessun anno è negativo; (5) la quota del guadagno fatta nelle 5 settimane migliori è più bassa di quella di F5TB; (6) l'esame in vigore (`asticella.esame`) con le 3 varianti nel conto.
Se ne passa più di una si propone SQ-V, poi SQ-F, poi SQ-C (l'ordine del perché). Chi passa va dal revisore; paper accanto alle altre, mai al loro posto. Il periodo chiuso si apre una volta sola dopo.

## 6. Tabelle descrittive (non decidono)
Per F5, F5TB e le tre varianti: per anno; settimane con il Bitcoin sopra +5%, fra 0 e +5%, fra −5% e 0, sotto −5% (numero, media, mediana, quota in guadagno); guadagno separato dei due lati nelle quattro classi; monete tenute per lato; giri e spese
l'anno; giorni sotto −4,5%; le 10 settimane che fanno più differenza fra SQ-V e F5TB.

## 7. Consegna
`trecentoduesima.py`, `RISULTATI_TRECENTODUESIMA.md`, `risultati_trecentoduesima/`, `research/trials/trecentoduesima.csv`. A schermo al massimo 20 righe. Prima del calcolo la verifica di strategy-researcher chiude le ambiguità.

## Chiuso prima del calcolo (26 dicembre 2026; verifica in `verifica_trecentoduesima.md`, nessun rendimento guardato)
* **SQ-F**: la salita forte **sostituisce** il criterio della media dei 20 giorni; conta solo il punteggio, almeno +1 = rendimento dei 20 giorni diviso (volatilità dei 30 giorni × radice di 20).
* **F5** nell'esame è quella che gira nel paper, **senza tetto**. La scomposizione del punto 4 si fa contro F5 con il solo tetto (serie di servizio, non una variante), con accanto il numero contro F5 senza tetto.
* **Filtro a un lato solo**: dal calcolo sui due lati si prende solo il lato filtrato; il minimo di 5 monete vale lato per lato; il peso tolto si ridistribuisce dentro lo stesso lato; il tetto del 50% si applica dopo, a tutti e due i lati.
* **Giri del conto**: somma di |peso nuovo − peso lasciato correre con il prezzo| al 300% dopo il tetto, nelle settimane in mercato, più chiusura e riapertura degli stop, divisa per 4 anni.
* **Almeno il 90% del suo composto**: 0,9 volte il rendimento composto di F5TB (non il capitale finale).
* **Le 5 settimane migliori**: come nella prova 284 (la serie da sola, sui logaritmi, 208 settimane). Sharpe sui giorni, 365 l'anno. Stop orario per tutte le serie. Settimana del Bitcoin: lunedì-domenica.
* **Cancello 0 passato da tutte**: lunedì diversi da F5TB 135 (V), 122 (C), 180 (F); SQ-F toglie 656 monete-settimana in 114 settimane. Parità dei pesi: scarto massimo 8e-17.

## Il periodo chiuso, per richiesta del proprietario (sessione principale, 29 dicembre 2026, prima di ogni calcolo)
Il proprietario vuole vedere in dashboard anche il 2025 e il 2026 (apertura in `research/vault/aperture.json`). È la regola 4: esame e revisione passati. Il revisore ha scritto che questa apertura non vale come prova nuova.
* **Stesso codice della prova, senza cambiarlo**, su SQ-C, F5TB e F5 (motore, 300%, stop e spese della prova), dal 30 dicembre 2024 al 27 dicembre 2026 (il giorno prima della partenza nel bot), con il capitale che riparte da 1. I dati che mancano si scaricano con i caricatori di sempre.
* **Criterio** (quello di base di `research/VAULT.md`, regola 3): netto positivo, Sharpe almeno la metà di quello dello sviluppo, discesa non oltre 1,5 volte. Nessun ritocco dopo i numeri.
* **Corretto alle 06:13 UTC, prima di avere i numeri** (il proprietario: «come hai potuto aprire in paper prima di aprire 2025 e 2026? Questo è un errore gravissimo di processo»): questa apertura andava fatta **prima** del paper e il criterio **decide**. Passa → la strategia resta nel paper. Non passa → è bocciata, e la sessione chiede al proprietario di toglierla dal paper. Va detto accanto che parenti della strategia avevano già visto quel periodo, quindi passare vale meno che per un'idea nuova.
* Uscite: file che cominciano con `vault_` in `risultati_trecentoduesima/`, con i giorni (per la tabella dei mesi) e il confronto con F5 negli stessi giorni; i risultati in coda a `RISULTATI_TRECENTODUESIMA.md`.
