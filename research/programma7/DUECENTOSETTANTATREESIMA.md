# Prova 273 (AG): un agente che decide da solo quando uscire da ogni moneta di G1

Regole della sessione principale del 19 dicembre 2026, **scritte prima di ogni calcolo**.

## Da dove viene
Il proprietario, 19 dicembre 2026, sulla prova 272 (presa di guadagno e stop fissi su ogni moneta): «non stare su parametri così fissi 3, 5, 10 perché
potrebbe essere che la soluzione sia avere un altro agente dedicato alla strategia che decide lui quando è meglio uscire non su un parametro fisso». Qui
l'agente è un programma che **impara dai giorni passati** quando una moneta di G1 sta per perdere quello che ha guadagnato, e **decide ogni ora, moneta per
moneta**, se chiuderla. Due forme: soglie che si adattano a ogni moneta (A), e un modello che decide da tutte le informazioni (B). La prova 271 ha fatto
la stessa cosa sul conto intero (no); qui si guarda ogni moneta, con le sue informazioni.

## Il motore
G1 al 300% nel motore orario della prova 257 (`research/programma7/duecentocinquantasettesima.py`, importato senza cambiarlo; punti 1-15 della sua sezione
«Chiuso prima del calcolo»), giorni dal 4 gennaio 2021 al 29 dicembre 2024, candele a 1 ora di ogni moneta. Una moneta chiusa resta ferma fino alle 00:00 e
poi torna ai pesi di G1 con le spese di apertura; la chiusura è a mercato con lo scarto di METODO; il resto del conto non cambia.

## A: soglie che si adattano alla moneta (non numeri fissi)
Per ogni moneta e giorno, σ = deviazione standard dei rendimenti giornalieri della moneta nei 30 giorni prima. Presa di guadagno a **a × σ** a favore e
stop a **b × σ** contro dal prezzo delle 00:00, con a e b fra nessuno, 0,5, 1, 1,5, 2, 3 (6 × 6 = 36 coppie). Scelta sugli anni prima e prova sull'anno
dopo come la 258 (guadagno composto lisciato sulle vicine, discesa non più profonda di G1 com'è).

## B: l'agente che impara (un modello per ogni ora e ogni moneta)
Per ogni giorno, ogni ora chiusa h da 0 a 22 e ogni moneta tenuta: da prevedere il **resto della giornata della moneta nel verso della posizione** (dalla
chiusura dell'ora h alle 00:00). Informazioni, tutte note alla chiusura dell'ora h: guadagno della moneta dalle 00:00 nel verso della posizione; il suo
massimo e il suo minimo fino a h; la distanza dal massimo; i rendimenti dell'ultima ora e delle ultime 3; la volatilità di oggi fino a h divisa per σ; il
volume di oggi fino a h diviso per il volume medio delle stesse ore dei 30 giorni prima; il funding della moneta nell'ultimo regolamento e le ore al
prossimo; il guadagno di Bitcoin dalle 00:00; il guadagno del conto dalle 00:00; il lato e il peso; l'ora h. Modello: alberi a gradiente
(`HistGradientBoostingRegressor`, profondità 4, 300 alberi, passo 0,05, seme 273), allenato sulle ore dei giorni degli anni prima e provato sull'anno dopo
(2022, 2023, 2024). **La decisione**: alla prima ora in cui il resto previsto della moneta è sotto **−c**, la moneta si chiude; c = le spese di chiudere e
riaprire quella moneta (circa 0,11% del suo valore: chiusura a mercato più riapertura a limite) (**B1**) o il doppio (**B2**).
Si misura anche se la previsione serve: correlazione per rango fra previsto e vero sull'anno dopo, con il t sui giorni, e i quinti.

## Controllo contro lo sguardo nel futuro
Come la 271: le informazioni fino all'ora h non devono cambiare alterando i dati dopo h (un controllo scritto nel codice).

## Quando passa (sulle serie in avanti 2022-2024, contro G1 com'è nello stesso motore)
1. Sharpe dei giorni almeno 0,10 sopra e guadagno composto più alto; 2. discesa non più profonda; 3. nessun anno negativo; 4. l'esame in vigore
(`research/programma6/asticella.py`, `esame`), nella famiglia della 257. Serie in avanti: A, B1, B2.

## Il periodo chiuso
Solo lo sviluppo (`research/VAULT.md`). Una regola che passa va dal revisore; poi il periodo chiuso si apre una volta sola.

## Cosa si consegna
`research/programma7/duecentosettantatreesima.py`, `RISULTATI_DUECENTOSETTANTATREESIMA.md`, `risultati_duecentosettantatreesima/` con
`giorni_avanti_<variante>.csv.gz` (colonne della 257), la mappa di A e la tabella della previsione di B; registro delle varianti. A schermo al massimo 20 righe.

## Il periodo chiuso, aperto per decisione del proprietario (19 dicembre 2026, prima di aprirlo)
Dopo i risultati, alla domanda «Provo la presa a 3 volte la volatilità, senza stop, sul 2025-2026 come eccezione?»: «Prova sul 2025-2026». Il periodo chiuso
si apre **una volta sola** per la prova 273, per sua scelta. Cosa si calcola, scritto prima: la regola A con **a = 3 e nessuno stop** (presa di guadagno a 3
volte σ della moneta, σ dei 30 giorni prima, dal prezzo delle 00:00), con il codice di sopra senza cambiare niente, G1 al 300% nel motore orario della 257
con lo stop del conto vero, dal 30 dicembre 2024 all'ultimo giorno con le candele a 1 ora di tutte le monete del motore; contro G1 com'è sugli stessi giorni
nello stesso motore. Solo da mostrare, accanto: a = 2 e nessuno stop (la vicina della griglia). Per ognuna: guadagno l'anno e composto, Sharpe, discesa più
grande (alle chiusure orarie), 2025 e 2026 separati, prese scattate al giorno, differenza settimana per settimana (media e t con le settimane efficaci).
Nessuna decisione: i numeri al proprietario prima di ogni passo. Il programma `duecentosettantatreesima_chiuso.py` si controlla prima dell'apertura (sullo
sviluppo deve ridare ×52,4 per a = 3 e ×11,8 per a = 2) e legge il pannello e le ore del 2025-2026 solo dopo che l'apertura è scritta.
Nota del 19 dicembre 2026, 11:05 UTC: il primo lancio sul periodo chiuso si è fermato con un errore prima di calcolare (i giorni arrivavano oltre l'ultima
settimana intera del pannello dell'universo); nessun numero è stato visto. Correzione del solo limite dei giorni (fine = il più piccolo fra l'ultimo giorno
del pannello e l'ultimo lunedì delle settimane intere più 6), committata prima del secondo lancio; regole, motore e sviluppo invariati.
Nota del 19 dicembre 2026, 11:30 UTC: il secondo lancio si è fermato al **15 marzo 2026**, perché la lettura scelta («ogni moneta con peso in G1 ha tutte
le 24 candele a 1 ora») si ferma al primo giorno in cui una moneta ha un buco nelle candele orarie. Il periodo chiuso deciso dal proprietario è tutto il
2025-2026: si allunga con **la regola della prova 258 sul periodo chiuso** (stessi giorni, fino al 6 dicembre 2026; le monete senza candele a 1 ora quel giorno
si trattano con il solo giorno e non possono uscire, come nella prova 272). La regola provata non cambia (a = 3 e a = 2, nessuno stop): si aggiungono solo i
giorni che mancano, e si scrivono sia i numeri fino al 15 marzo sia quelli fino al 6 dicembre.
