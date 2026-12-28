# Prova 206: punti non chiari e lettura scelta (scritto il 28/12/2026, prima di qualunque rendimento)

Guardati fin qui solo: regole, codice, classi e conteggi degli eventi, nomi, forma dei dati. Nessun prezzo confrontato, nessun rendimento.
Nessun punto cambia il senso della prova: non mi sono fermato.

## Eventi
1. **Righe senza classe** (400 nel 2016 e 2017, 600 nel 2019): stessa funzione `prova_078.eventi.classe` sul motivo intero, con la tavola dei tre indici riletta dalle pagine salvate. Le righe già classificate restano come in `eventi.csv`.
2. **Il 600 prima del 2020**: le 4 righe del dicembre 2019 si classificano (le regole lo dicono).
3. **«Scese di indice»** = classe `migrazione_basso`. **V3** = l'indice DI PARTENZA è 500 o 400 (anche se scende nel 600).
4. **Spesa per lato**: conta l'indice di partenza (lettera delle regole: «usciti da 500 e 400» 0,05%, «quelli del 600» 0,15%). Chi scende da 400 a 600 paga 0,05%; le spese doppie coprono il caso più caro.
5. **Giorno E** = prima seduta dello SPY uguale o successiva alla data della pagina; **E−1** = la seduta prima di quella.
6. **Stessa società due volte lo stesso giorno o già in portafoglio**: un solo acquisto; il secondo evento si salta, non allunga la tenuta. Vale dentro la singola versione.

## Identità del titolo
7. **Nome**: tutti i nomi Alpaca del simbolo (elenco di oggi `titoli_alpaca.csv` e `p64_elenco.csv`) devono contenere la prima parola del nome della riga (regola della 67). **Senza nessun nome Alpaca** il titolo vale solo se lo conferma `legame.py` (la 67 lo lasciava passare: qui più stretto).
8. **legame.py**: al giorno E si prende la società (numero SEC) della serie; i suoi nomi sono quelli scritti nei conti della SEC (`dati/conti`). Se nessuno contiene la prima parola del nome della riga: **non concordano, evento scartato e contato**. Se `legame.py` non conosce la serie o la società non ha conti: nessun disaccordo, vale il solo nome Alpaca (contato).
9. Nessuna ricerca del nuovo simbolo per le società che l'hanno cambiato: se il simbolo di allora non dà prezzi o nome giusto, l'evento si perde ed è contato.

## Filtri e prezzi
10. **Controllo 2 (copertura)**: al numeratore solo gli eventi con prezzi **della società giusta** (dopo nome e legame) e una barra a E; al denominatore tutti gli eventi classificati dell'anno. I filtri 1 $ e 1 milione non tolgono copertura (sono scelte dell'universo). Si riporta anche la copertura senza i controlli di identità.
11. **1 $ e 1 milione**: chiusura grezza della barra di E−1 (serve la barra) e mediana di chiusura grezza per volume sulle 20 sedute che finiscono a E−1, tutte e 20 presenti. Serve anche la barra a E.
12. **Titolo sparito**: la serie non ha più barre fino al 31/12/2024, oppure ha un vuoto di oltre 10 sedute (simbolo riusato dopo), oppure un'acquisizione in contanti o una cancellazione nelle azioni societarie di Alpaca. Si vende **la seduta dopo l'ultima barra**, all'ultimo prezzo (lo si sa solo il giorno dopo); i soldi vanno nello SPY alla chiusura di quella seduta.
13. **Cancellati per la riga «meno 30%»**: ogni sparito di cui non risulta un comprare (Alpaca: acquisizione in contanti o in azioni; SEC: 8-K voce 2.01 o 5.01 vicino all'ultima barra). Nel dubbio vale come cancellato (più prudente).
14. **Scorpori (controllo 3)**: elenco da Alpaca (azioni societarie, solo lettura) per i titoli tenuti. Se il prezzo corretto mostra un crollo finto si **aggiunge il valore della società staccata** (rapporto per prezzo del primo giorno, tenuta come parte della posizione fino alla vendita del titolo principale); se i suoi prezzi non ci sono, si **toglie l'evento**. Questa regola è scritta qui prima di guardare i cinque casi.

11 bis. **Barre a volume zero** (aggiunto dopo aver visto VAL e DBD, prima di ogni rendimento): Alpaca ripete l'ultimo prezzo con volume zero dopo l'uscita dalla borsa, poi a volte riprende con le azioni della società nuova. Una barra a volume zero non è una barra: il titolo sparisce alla sua ultima seduta con scambi.

## Conto
15. **Ribilancio**: avviene nei giorni in cui entra o esce qualcuno **e** nei giorni in cui un peso si scosta di oltre un quarto dal suo obiettivo (così nessun titolo supera il 5%). Si toccano gli entranti, gli uscenti e chi è fuori di oltre un quarto; il resto va nello SPY. Con più di 25 posizioni, nei giorni di ribilancio tutti tornano a 1/n. Niente debito: se lo SPY non basta, tutti tornano al peso obiettivo.
16. **Spese**: tassa SEC su ogni vendita (titoli e SPY). Le spese doppie raddoppiano solo la spesa dei titoli. L'IWM (riga accanto) paga come lo SPY.
17. **Tenuta**: vendita alla chiusura della seduta E+H. Le posizioni ancora aperte al 31/12/2024 restano valutate al prezzo di quel giorno.
18. **Giudizio**: il conto gira dal 2016, la serie giudicata va dalla prima seduta del 2017 al 31/12/2024.

## Lettura
19. **Condizione 4**: «batte ancora lo SPY» = come la condizione 1 (rendimento sopra e discesa non peggiore), come nella prova 190.
20. **Condizione 5**: rendimento annuo del conto meno quello dello SPY, tolti i giorni del 2020 e del 2021, maggiore di zero.
21. **Rimescolati**: la serie a caso si pesca fra i simboli con prezzi in casa che hanno moduli SEC di dirigenti (società, non fondi quotati), con prezzo grezzo di almeno 1 $, barra a E e controvalore mediano da metà al doppio di quello dell'evento; mai il titolo stesso né uno già in portafoglio. Stessa spesa dell'evento sostituito. Ogni giro passa per le stesse 4 versioni e le condizioni 1-5 della V0.
22. **«Rendimento simile»** (accanto): in più, rendimento corretto delle 252 sedute fino a E−1 entro 15 punti da quello dell'evento. Se l'evento non ha 252 sedute di storia o non ha candidati, in quel giro salta (contato). 200 giri anche qui.
23. **IWM al posto dello SPY**: sia la parte non investita sia il confronto.
24. **«Accanto» dei cancellati e delle spese doppie**: non sono versioni, non entrano nello sconto.

## Scelte fatte durante i controlli (nel codice `dati.py` prima di ogni rendimento; riportate in questo file a calcolo fatto)
25. **Simbolo cambiato durante la tenuta** (CLI diventa VRE, CPSI diventa TBRG): la serie continua con il simbolo nuovo, non è un titolo sparito.
26. **Scorporo non corretto** (LGND, OABI, 2/11/2022): aggiunto il valore di 4,90007 azioni OABI per azione (regola 14).
27. **Salti finti della correzione** (DOUG, MAC, FF): sono nell'elenco comune `rettifiche_sbagliate.csv`. Per FF (dividendo straordinario tolto alla data sbagliata) la correzione è spostata alla data dello stacco.
28. **Cancellati** (per la riga «meno 30%»): DF MDR MNK VAL TLRD BGG LCI IVC LYLT CONN DBD LL TUP BBBY BIG EBIX EGRX.
29. **Controllo 1**: i comunicati S&P rispondono 403 e il controllo automatico ha vietato di leggerli per altra strada. Fatto contro la pagina citata salvata in casa (testo grezzo), più il volume della seduta E−1 come verifica indipendente della data.
