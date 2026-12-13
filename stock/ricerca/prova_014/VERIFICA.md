# Prova 14: verifica delle regole (scritta PRIMA del calcolo dei rendimenti, 13 dicembre 2026)

`git log` non si può leggere (area «stock» ripartita da zero): `REGOLE.md` risulta committato perché `git status` non lo segna modificato.
Nessun rendimento è stato guardato prima di scrivere questo file. Dove la scelta può pesare ho preso la più prudente.

1. **Dati e scarico**: barre da 30 minuti Alpaca (`adjustment=all`, feed sip) con `_barre_molti`, per i 1.472 simboli dell'universo mensile (500 per mese,
   da febbraio 2016). Provato: Alpaca dà solo circa 480 barre a pagina e non permette di togliere le ore fuori seduta; scaricare tutte le barre di
   tutti i simboli (circa 60 milioni) avrebbe chiesto molte ore. Scarico quindi **solo le tre mezz'ore che servono** (slot 15:30, 10:00, 13:00), con una
   finestra di tempo per ogni giorno e slot: le barre sono le stesse che prenderei dallo scarico intero (stessi dati, stessi filtri), cambia solo quante
   se ne leggono. Per ogni simbolo il periodo va da 45 giorni prima del primo mese in universo alla fine del suo ultimo mese (contiguo, senza buchi).
   Le barre con volume zero non arrivano da Alpaca: «mancante». Salvo Open, Close, Volume in `dati/p14_AAAA-MM.csv.gz`. Non riduco a 300 azioni.
   Slot: 0 = 09:30, 1 = 10:00, 7 = 13:00, 12 = 15:30. Il segnale di uno slot usa solo lo stesso slot dei giorni prima: servono solo quegli slot.
2. **Calendario**: i giorni di borsa sono quelli dello SPY giornaliero Alpaca 2016-2024 (come prova 6/13). «20 giorni d−20 ... d−1» sono i 20 giorni
   di quel calendario prima di d. Mezze giornate (chiusura alle 13:00; Alpaca dà comunque barre fuori seduta dopo le 13:00, che non sono uno slot): riconosciute dai dati come i giorni in cui lo SPY nello slot 13:30 ha meno di un quarto del volume dello slot 13:00 (a 13:00 cade l'asta di chiusura anticipata); si scrive l'elenco. In quei giorni gli slot 13:00 e 15:30 sono mancanti per tutti: lo slot 15:30 non esiste, quel giorno la variante 1 e 3 non opera (rendimento 0,
   costo 0, il giorno resta nella serie). Il segnale su 20 giorni conta quel giorno come slot mancante.
3. **Rendimento dello slot** = Close/Open − 1 della barra; il segnale è la media dei rendimenti presenti dello slot s nei 20 giorni (almeno 15,
   altrimenti il titolo salta). «Meno la media di tutti i titoli» = media sui titoli con segnale quel giorno (non cambia l'ordine).
4. **Universo del giorno** d = i titoli dell'universo del mese di d (`universo_mensile(500)`). Servono almeno 100 titoli con segnale, altrimenti il
   giorno non opera. Parità: ordine alfabetico del simbolo, sia per i lunghi (segnale più alto) sia per i corti (più basso).
5. **Filtri di ingresso**: i 50 + 50 si scelgono sul segnale e *poi* un titolo entra solo se chiusura del giorno prima ≥ 5 $ (Close giornaliero
   aggiustato del giorno d−1, dallo stesso scarico) e volume della barra ≥ 1.000. Chi non entra lascia il suo peso a zero (non si sostituisce con il
   51°): lettura prudente, perché sostituire userebbe il volume della barra di oggi per scegliere. Il volume della barra del giorno è comunque
   una condizione decisa a posteriori, come scritto nelle regole: lo segnalo come punto debole nel rapporto.
6. **Peso**: 0,5/N per titolo (N = 50, oppure 25 nella variante 3). Il rendimento del giorno = somma(peso × rendimento lungo) − somma(peso × rendimento corto).
7. **Gruppo dei costi**: «100 più scambiate» = fra i titoli dell'universo del mese di d, i 100 con la mediana più alta (finestra 60 giorni, almeno 30
   presenti, fino a d−1) di Volume × PrezzoMedio dalle barre giornaliere di `giornalieri_universo(500)`. Gli altri, e chi non ha il dato, 0,05%.
8. **Costi**: per posizione, peso × (2 × c + 0,00206%) con c = 0,02% o 0,05% (entrata e uscita, un lato ciascuno; la tassa SEC su una sola vendita: all'uscita
   per i lunghi, all'entrata per i corti). Prestito sui corti: 3%/365 al giorno di borsa sul peso corto realmente entrato (cautela, non si tiene di notte).
   «Costi doppi» = c, SEC e prestito raddoppiati. «Senza costi» = niente di tutto questo.
9. **SPY tenuto**: rendimento giornaliero Close/Close dello SPY (Alpaca 1Day) sugli stessi giorni, senza costi, Sharpe senza togliere il tasso (come prova 1).
   Il confronto e la probabilità di battere lo SPY sono quelli di `prova_001/esame.py` (`passa_esame_e_confronto`, che chiede probabilità ≥ 0,80).
10. **Beta e alfa**: regressione con ritardi 20 (`prova_006.regressione`) sul rendimento giornaliero Close/Close dello SPY e, in più, sul rendimento dello SPY
    nello stesso slot (barra 30 minuti dello SPY). La variante passa solo se *entrambi* i beta sono fra −0,3 e +0,3 (come prova 13). L'alfa e il suo t sono quelli
    del Close/Close.
11. **«5 anni peggiori»**: leggo i 5 anni solari con il rendimento più basso (su 9) e scrivo anche i 5 giorni peggiori. «2020-2024 a parte»: le stesse misure sul sottoperiodo.
12. **Sharpe contando le famiglie** (accanto, non per il verdetto): non lo calcolo, perché per le azioni non c'è un elenco delle serie delle altre prove che io possa usare
    senza leggere i loro risultati (regola: non leggere altre prove). Domanda aperta per la sessione principale.
13. **Diagnostica 13:00**: segnale dello slot 15:30 (media dei 20 giorni) applicato allo slot 7 (13:00-13:30), stessa scelta, stessi filtri (volume della barra 13:00),
    stessi costi. Non entra nel verdetto.
14. **Periodo chiuso**: tutto passa da `vault.taglia`; le serie salvate da `vault.controlla_serie`. Seme 14 (non c'è casualità).
15. **Anomalie dei dati** (barre con rendimento oltre ±50% in 30 minuti, rapporti Open/Close non positivi): si contano e si scrivono, non si tolgono né si correggono.
