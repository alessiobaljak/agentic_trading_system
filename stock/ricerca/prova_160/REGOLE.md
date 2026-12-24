# Prova 160: vendere opzioni sullo SPY che scadono in giornata (regole scritte prima del calcolo, 24/12/2026)

**Perché dovrebbe rendere**: chi compra protezione o biglietti della lotteria per la giornata paga in media più del movimento che poi avviene (premio per
il rischio di oscillazione; Vilkov 2023, Almeida, Freire e Hizmeri 2024 lo trovano piccolo e incerto nelle opzioni a zero giorni). Guadagno atteso
lordo: 5-15% del premio incassato. **Mai provata qui**: la 50 usava indici, la 69 opzioni a settimane su fondi a leva.

**Dati**: `stock/ricerca/scarica_opzioni.py`, barre al minuto vere (Alpaca, dal 1/2/2024), SPY al minuto non aggiustato. Sviluppo: 1/2/2024-31/12/2024.
**Limite dichiarato**: undici mesi di sviluppo, senza un crollo lungo (c'è solo il 5 agosto 2024).

**Struttura**: PS = put venduta e put comprata più sotto; CS = call venduta e call comprata più sopra; IC = tutte e due.
* Movimento atteso M = prezzo della call più prezzo della put allo strike intero più vicino allo SPY, al minuto d'entrata.
* Strike venduto a distanza k×M dallo SPY, arrotondato all'intero più lontano; strike comprato 5 $ più in là.
* Ore d'entrata: 9:45, 10:30, 12:00, 14:00 (New York). k: 0,7, 1,0, 1,3. Stop: nessuno, quando il valore della struttura arriva a 2 volte o 3 volte il
  premio incassato. Presa di profitto: nessuna, metà premio. Uscita comunque alle 15:50.
* Griglia: 3 strutture × 4 ore × 3 distanze × 3 stop × 2 prese = 216 versioni, tutte registrate.

**Prezzi**: entrata al prezzo medio della barra del minuto d'entrata; uno strike senza barre negli ultimi 5 minuti fa saltare la giornata. Stop e presa si
controllano sulla chiusura di ogni minuto (ultimo prezzo valido entro 5 minuti; se manca, valore intrinseco più 0,01) e si esce al prezzo medio del minuto
dopo. **Spese**: 0,01 $ contro di noi per ogni opzione a ogni esecuzione, più 0,04 $ di tasse per contratto; seconda lettura con 0,02 $.
**Capitale**: 10.000 $; contratti = intero tale che la perdita massima sia al più il 10% del capitale iniziale (minimo 1); interessi sul conto intero.
Rendimento del giorno = guadagno / 10.000 (capitale non reinvestito, per leggere bene i giorni).

**Versione fissata prima (V0)**: IC, 10:30, k = 1,0, stop a 2 volte, presa a metà premio.
**Versione scelta (V1)**: fra le 216, quella con più giorni in guadagno fra quelle con guadagno medio netto positivo e t almeno 1; a parità, t più alto; si
scrive anche la mediana della griglia e quante versioni sono positive (se meno di metà, la famiglia si chiama debole).
**Periodo chiuso**: si apre una volta per V0 e V1 se almeno una delle due è positiva al netto nello sviluppo. Lettura: definizione di «vincente» in
`stock/PROGRAMMA_OGNI_GIORNO.md`. Nel chiuso si riporta anche la mediana della griglia (informazione).
**Controllo di lunga durata**: le stesse V0 e V1 rifatte sul 2016-2024 con prezzi di opzioni calcolati (Black e Scholes, oscillazione dal VIX9D moltiplicata per il
rapporto misurato nel 2024) e SPY vero al minuto: serve a vedere 2018, 2020 e 2022, non decide.
