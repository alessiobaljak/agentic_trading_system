# Prova 001: letture chiuse prima di ogni rendimento (1° gennaio 2027, ora di Greenwich)

Scritte alle 10:43, dopo aver contato i casi e i prezzi presenti, senza aver calcolato alcun rendimento.

## Letture
1. **Segno e cambio**: guadagno in dollari = (prezzo di vendita effettivo - prezzo di acquisto effettivo) diviso il cambio di mercato all'uscita.
2. **Comprare**: chi compra paga `prezzo x (1 + differenza all'ora dell'acquisto) x (1 + scarto)`; chi vende riceve `prezzo x (1 - scarto)`. È la lettura delle regole
   della prova. `README.md` dice «metà all'entrata e metà all'uscita»: qui si paga la differenza intera all'ora dell'acquisto (per A e C è l'ora più cara: più prudente).
3. **Feste del 25 dicembre**: sono giorni di scadenza in Giappone ma non sono in `dati.calendario()`. Si scambia se c'è il prezzo (regole) e il risultato si somma al primo giorno di calendario dopo.
4. **Gennaio 2025 solo come calendario**: il 5 gennaio 2025 (domenica) porta al 30 dicembre 2024, già ultimo giorno lavorativo: conta una volta. Nessun prezzo del 2025.
5. **B**: se A non entra, B non fa niente quel giorno. La vendita delle 9:55 usa il primo prezzo fra 9:55 e 10:00 (lo stesso che chiude la compera); se non c'è, non si vende.
   La quota della vendita è 5 volte il conto dopo la compera (giorno = (1 + 5 x primo) x (1 + 5 x secondo) - 1).
6. **Entrata mancante**: primo minuto da ora prevista a ora prevista + 5 minuti compresi. Uscita: primo minuto dall'ora prevista in poi; se passa le 17:00 di New York si pagano gli interessi di `spese.notte`.
7. **Quando un minuto manca** non si riempie (README, buchi del 2023).
8. **Notizie forti (spese per 3)**: non c'è un calendario comune. Alle ore della prova (8:00, 9:00, 9:55, 11:00 di Tokyo) non escono dati giapponesi (8:30 e 8:50) né americani
   (21:30 e oltre); l'annuncio della banca del Giappone non ha ora fissa ed esce di norma dopo le 11:05 (non verificato giorno per giorno). L'unico caso vicino è l'indice ufficiale dei
   direttori agli acquisti della Cina, l'ultimo giorno del mese alle 10:00 di Tokyo (in alcuni anni 10:30): per prudenza, **ogni ultimo giorno di calendario del mese** che cade in un giorno
   di scadenza, l'ordine delle 9:55 (scarto e differenza del giro) conta per 3, in tutti gli anni.
9. **Quota**: valore = 5 volte il conto a ogni entrata. Nessuno stop. Il peggior movimento dentro la durata si riporta accanto.
10. **15 gennaio 2015**: fuori periodo e senza dati scaricati: non calcolato.
11. **Confronto con gli altri giorni** (solo per capire): giorni lavorativi giapponesi non di scadenza, stesse ore, stesse regole.
12. **Esame**: Sharpe delle tre versioni A, B, C; si giudica A. Conto con differenza doppia: accanto, non è una versione.

## Dove sta ciascuna spesa (`prova.py`, funzione `giro`)
| Spesa del README | Dove |
|---|---|
| Differenza fra acquisto e vendita, per anno, giorno e ora di New York | `spese.differenza` sul prezzo di acquisto |
| Ricarico dell'intermediario 0,01% per giro | già dentro `spese.differenza` |
| Scarto 0,002% per ordine | `spese.scarto` su ogni acquisto e vendita |
| Notizie: per 3 | lettura 8, colonna `notizia` |
| Interessi della notte, margine compreso | `spese.notte`, solo se si passa le 17:00 di New York (atteso: mai) |
| Notte tripla del mercoledì | dentro `spese.notte` |
| Lira turca, Singapore, ordini in attesa | non riguardano questa prova |
| Guadagno in dollari | lettura 1 |

## Controllo dei dati (prima dei rendimenti, `dati_controllo.py`)
645 giorni di scadenza (72 l'anno; 71 nel 2019, 2020, 2021). Senza prezzo entro 5 minuti: alle 8:00 il 25 dicembre 2017 e 20 giorni del 2023 (buchi noti); alle 9:00, 9:55, 11:00 solo il 25 dicembre 2017.
L'orologio torna: l'ampiezza del minuto (non il verso) ha il picco alle 9:54-9:55 di Tokyo in tutti gli anni, d'estate e d'inverno.
