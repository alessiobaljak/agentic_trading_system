# Verifica della prova 187 (12 dicembre 2026)

Esito: **nessuna ambiguità che cambia il verdetto**; si passa al calcolo. Regole committate (388b19e, 12 dicembre 04:03). Controllo dati
(`python3 -m research.programma6.buchi_archivio`): 3 monete con giorni mancanti, tutti dal 1° settembre 2026, cioè fuori dal periodo di sviluppo; il
periodo 2021-2024 non è toccato.

Eseguibile così: periodo = lunedì dal 4 gennaio 2021 con settimana finita entro il 31 dicembre 2024 (ultimo lunedì il 23 dicembre 2024) = **208
settimane** (provato con un controllo senza risultati). Dati solo con `vault.pannello_sviluppo` e `vault.ore_sviluppo`; motore della 174 importato
com'è (`conta`, `rapporti_orari`, `simula`, `metriche`). Sul periodo di sviluppo il tetto cambia i pesi del lunedì solo in 3 settimane (controllo dei pesi,
nessun rendimento calcolato).

## Letture scelte (nessuna cambia la condizione di «promettente» in modo ambiguo; sono scritte nel rapporto)
1. «Primo lunedì con data dopo il giorno dello stop» = sempre il lunedì della settimana dopo (lo stop avviene fra lunedì e domenica): nel motore è
   l'opzione `attesa="1"`. La regola della 174 (≥ stop + 3 giorni) è `attesa="lunedi"`. Riparte pagando l'apertura dal vuoto, come nella 174.
2. Il tetto si applica ai pesi già per 1,5 (il motore riceve i pesi finali con m = 1); il riferimento è `1,5 × W5` come la variante A della 174.
3. B: ridistribuzione in proporzione ai pesi sulle monete dello stesso lato non ancora al tetto, ripetuta (lo stesso risultato di «ridistribuire su tutte
   le altre e ritagliare di nuovo»).
4. Stima del rischio di stop: per ogni lunedì di partenza conto 1, fase nuova, prima settimana con apertura dal vuoto (`spese_a_limite` su [0, pesi]), poi le
   spese normali della serie; stessa regola di stop del motore; lo stop non dipende dalla regola di ripartenza (conta solo il primo). Numero principale: le
   sole partenze con 52 settimane complete nel periodo (157); accanto, tutte le 208 partenze con la finestra accorciata alla fine dei dati.
5. «Condizione di promettente»: liquidazioni = quelle della serie con lo stop (come nel criterio della 174), la serie senza stop si scrive accanto;
   «rendimento composto l'anno» = rendimento annuo composto sul periodo; «discesa più grande non più profonda» = caso peggiore dentro la settimana, della serie con lo stop; tutto
   con la ripartenza del proprietario, con la regola della 174 riportata accanto.
6. «Conto senza l'episodio che pesa di più»: due letture, tutte e due scritte: senza la settimana migliore di ogni serie (come la 186) e senza la settimana
   dove la differenza variante − riferimento è più grande in valore assoluto (tolta da tutte e due).
7. Esame: `asticella.esame` con il mazzo tagliato al 23 dicembre 2024 (come le prove 184-186), nomi «187 A», «187 B»; il riferimento in una chiamata a parte (solo informazione).
8. I pesi per moneta dentro la settimana (descrittivi) si calcolano con le spese normali del giro, non con quelle di apertura nelle settimane di ripartenza (differenza trascurabile, non toccano nessuna soglia di giudizio).
