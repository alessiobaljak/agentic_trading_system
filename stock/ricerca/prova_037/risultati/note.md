## Anomalie e possibili errori di motore o dati
* **Nessun errore trovato** nel motore, nei dati o nei caricatori. Controlli fatti: 10 test (`test_prova037_motore.py`) che confrontano piano, misura, segnale e storia della macchina del tempo con le funzioni delle skill importate come libreria (migliaia di casi inventati, tutti uguali); controllo indipendente (`controllo_indipendente.py`, rifatto a mano con pandas e cicli semplici): **400 operazioni a caso su 400 identiche** (prezzo pagato, minuto e prezzo d'uscita, esito; `risultati/controllo_indipendente.txt`); le 18 mezze giornate del 2016-2024 riconosciute dai dati (18 su 18, nessun falso); titoli senza dati nei file: 0.
* **Quasi tutte le operazioni si aprono nei primi minuti**: nella variante 1, 6.083 operazioni su 6.677 hanno la barra del segnale iniziata prima delle 10:00 (entrata fra le 09:50 e le 10:00); con la barra iniziata dopo le 13:00 sono solo 34. È la regola (primo segnale della giornata dopo le 09:45), non un errore. Il R lordo medio per ora d'entrata scende sotto zero dopo mezzogiorno (poche operazioni).
* **Tre operazioni al giorno quasi sempre**: nella variante 1, 2.187 giorni su 2.245 hanno 3 operazioni, 58 ne hanno 2. Il tetto di 3 è sempre il limite che scatta, non la mancanza di segnali (circa 58 titoli al giorno su 100 danno un segnale).
* **Rifiuti prima dell'ordine**: in variante 1 la misura rifiuta 24.725 segnali, quasi tutti («contanti» 24.589) perché con un conto di soli contanti le posizioni ancora aperte lasciano poco per la seconda e la terza (lettura 9 di `VERIFICA.md`); 131 per il rischio (un'azione costa più di 50 $ di rischio), 5 per la posizione. Il piano rifiutato per stop troppo stretto: 4. Blocchi del controllo del rischio: 2. Il valore medio di un'operazione è circa 1.700-1.950 $ su 5.000 $.
* **Perdita già realizzata di 150 $ prima di un'entrata: 0 volte** in tutte le varianti: la differenza fra la lettura delle regole e quella del codice (`VERIFICA.md` riga 8) non cambia nulla.
* **Prezzo pagato contro prezzo del piano**: la differenza media fra l'apertura del minuto dopo e la chiusura della barra del segnale è −0,16 punti base (mediana 0): piccola; uscite nello stesso minuto dell'entrata: 0,2% (una fra mille). La lettura 1 di `VERIFICA.md` sposta quindi poco.
* **La macchina del tempo** (variante 4) usa in media 41 sedute complete (60 giorni di calendario), di cui in media 14 toccano un lato; la quota «obiettivo prima» media dei trade presi è 45%; la macchina scarta il 44% dei segnali valutati (56.825) e rifiuta di giudicare 696 (meno di 20 sedute o nessuna seduta tocca un lato). Con 14 sedute utili il verdetto è molto rumoroso: la variante filtrata non è migliore della non filtrata.
* Limiti dichiarati: i 100 titoli più scambiati e non i circa 6.000 della skill; parte a 10.000 percorsi non rifatta; seconda lettura con i costi della prova 30 non fatta (nessun risultato di quella prova); prezzi aggiustati per frazionamenti e dividendi.

## Varianti non previste che proporrei (non eseguite)
1. **Piano sul prezzo pagato** (stop, obiettivo e azioni sull'apertura del minuto dopo e non sulla chiusura della barra): è la lettura letterale delle regole, differisce di −0,16 punti base in media.
2. **Storia a 60 sedute** invece di 60 giorni di calendario (la lettura letterale delle regole; circa 41 sedute nel codice): cambierebbe il numero di sedute che toccano un lato.
3. **Senza il limite dei contanti** (ogni operazione dimensionata sui 5.000 $ interi): isola quanto pesa la lettura 9.
4. **Obiettivo che vale solo se superato di un centesimo** (come la prova 19) e **costi doppi**, per vedere quanto regge il guadagno lordo (R lordo medio +0,026 nella variante 1, costo medio 0,07 R).
5. **Più titoli** (i 500 dell'universo, o i circa 6.000 dello scanner): richiede un nuovo scarico (circa 5 volte quello fatto qui).

## Domande aperte
1. La storia della macchina del tempo deve contare 60 giorni di calendario (come il codice, scelto) o 60 sedute (lettura letterale delle regole)? Cambia solo la variante 4.
2. Il piano (stop, obiettivo, azioni) va fatto sul prezzo del segnale (come la skill, scelto) o sul prezzo pagato (lettura letterale delle regole)? Differenza media −0,16 punti base.
3. Il conto è di soli contanti, quindi le operazioni aperte insieme sono limitate dai contanti rimasti (scelto, come `trader-risk`): va bene o le tre operazioni si dimensionano ognuna sui 5.000 $?
4. Si vuole una seconda lettura con i costi misurati della prova 30 (quando ci sarà un rapporto) e una con più di 100 titoli?

## Letture delle regole che ho dovuto scegliere (elenco completo in `VERIFICA.md`)
Prezzo del piano = chiusura della barra del segnale, prezzo pagato = apertura del minuto dopo (1); minuto senza scambi → primo minuto con scambi (2); intervallo d'apertura con le barre presenti (3);
60 giorni di calendario e almeno 20 sedute complete per la macchina del tempo (4); storia fino al 15:55 senza limite delle 15:30 (5); soglia 38,33% senza minimo di sedute (6); parte a 10.000 percorsi non rifatta (7);
perdita del giorno = rischio impegnato agli stop, come il codice (8); conto di soli contanti (9); tre operazioni = le prime tre ordinate, a pari barra per rango di scambi (10); mezze giornate riconosciute dai dati (11);
uscita alle 15:55 all'apertura del minuto (12); stop con salto all'apertura, obiettivo al tocco (13); 0,02% per lato anche allo stop, tasse come la prova 19 (14); serie dal 1° febbraio 2016 (15); prezzi aggiustati (16);
sconto N = 4 con V dei 4 Sharpe, N = 52 con i 48 Sharpe della famiglia della prova 19 (17); «promettente» = esame e confronto passati e probabilità N = 4 almeno 0,80 (18); quota vinti sul netto, R sul rischio del piano (19).
