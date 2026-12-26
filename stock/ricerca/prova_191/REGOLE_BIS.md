# Prova 191 bis: la salita prima della decisione dell'agenzia dei farmaci, senza bisogno del nome del farmaco
Regole scritte il 26/12/2026 dalla sessione principale, dopo i controlli della 191 e **prima di ogni rendimento** (la 191 non ne ha calcolato nessuno).

## Perché una bis
Nella 191 società e data erano giuste 50 volte su 50; il programma sbagliava il **nome del farmaco** (13 su 50), che serviva solo a capire se una data nuova è un rinvio.
Il nome non serve per comprare né per vendere: si toglie dal metodo invece di cercare un estrattore migliore. Tutto il resto è come `REGOLE.md` e `AMBIGUITA.md` (idea, fonti, dati,
filtri, conto, spese, 4 versioni, V0 a 30 sedute con tutti i titoli, esame, rimescolati), salvo quanto scritto qui.

## Che cos'è una decisione (sostituisce il punto 5 di AMBIGUITA)
Società (CIK) + data annunciata. Regole meccaniche:
1. Date della stessa società lontane al massimo 5 giorni di calendario fra loro sono la stessa decisione; vale l'ultima annunciata.
2. **Rinvio**: la data nuova sostituisce la vecchia solo se (a) il documento che la annuncia è accettato prima della data vecchia, (b) la data nuova cade da 75 a 110 giorni dopo la vecchia
   (l'agenzia allunga di tre mesi), (c) lo stesso documento contiene una parola di rinvio («extend», «extended», «extension», «revised», «new PDUFA», «new target action») entro 400 caratteri dalla data nuova,
   (d) nessun documento successivo cita ancora la vecchia come futura.
3. Ogni altra data è una decisione diversa.
Il nome del farmaco non si usa in nessun punto. **Esito uscito prima**: si esce alla chiusura del giorno in cui un 8-K della società annuncia un'approvazione dell'agenzia o una lettera di rifiuto,
qualunque sia il farmaco (prudente: esce anche per il farmaco di un altro).

## Periodo
Sviluppo **2017-2024** (8 anni) invece di 2016-2024. Motivo: nel 2016 i prezzi in casa cominciano a gennaio, le decisioni nell'universo sono 26 e la copertura minima (40 in ogni anno) non può
essere raggiunta; la soglia non si tocca, si toglie l'anno che non ha i dati. Condizione 2: parte aggiunta positiva in almeno **6 anni su 8** (più dura di 6 su 9). Copertura: almeno 40 decisioni
nell'universo in ogni anno 2017-2024 e 85% con prezzo.

## Controlli prima dei rendimenti (se uno fallisce ci si ferma, e la famiglia si chiude: niente terzo tentativo)
1. 50 decisioni a caso con seme 1911, tolti i documenti visti mettendo a punto il programma (191 e bis) e le 50 già giudicate: almeno 47 giuste (società, data, e la data è davvero una data di decisione).
2. Tutti i rinvii uniti, fino a 25 a caso (stesso seme): almeno 90% davvero rinvii della stessa decisione. E 25 coppie a caso di date della stessa società tenute separate, distanti meno di 200 giorni:
   almeno 90% davvero decisioni diverse.
3. Conteggi per anno; nessuna entrata prima dell'accettazione; nessuna riga dal 2025.

## Esame e lettura
Come `REGOLE.md`, con 6 anni su 8 alla condizione 2. Accanto si riportano, senza che contino: la media del rendimento oltre XBI nelle 30, 60 e 10 sedute per operazione, prima delle spese, con la mediana e la quota vinta.

## Stima (non misura)
+3 punti l'anno, probabilità **0,10** (come la 191).
