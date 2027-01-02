# Per chi calcola una prova: errori da non rifare e la macchina

Si legge dopo `METODO_PROVE.md` (metodo, scelte fisse, dati, spese), con le stesse regole: solo fatti, nessun esito, controllata il 1° gennaio 2027.

## 1. Errori di programma già trovati: controlla che...
**Tempi**
1. ...un segnale del giorno d non si applichi alle ore dello stesso giorno d: si sposta di un giorno intero prima di unirlo alle ore.
2. ...chi decide sulla chiusura delle 00:00 non dipenda dal comprare in quell'istante: accanto, il conto con l'entrata alle 01:00.
3. ...l'uscita «prima» di un evento a ora nota parta davvero prima, non alla chiusura della candela che finisce con l'evento.
4. ...la data di fine delle regole sia anche nel codice: una settimana in più cambia i numeri.
5. ...i pesi di un lunedì, rifatti con il pannello tagliato alla domenica, siano identici a quelli del conto intero. È la prova contro lo sguardo nel futuro.
6. ...le date siano parametri, senza `assert` su 208 settimane né elenchi di monete fissi: se la prova passa, lo stesso programma gira sul 2025-2026 aggiungendo solo `lettori.apri(numero)` e le date nuove. Prima rifà il 2021-2024 e controlla che le operazioni siano le stesse.

**Dati**
7. ...la fine di un contratto si legga dai volumi: il prezzo di riferimento si muove ancora per settimane dopo l'ultimo scambio.
8. ...un file mancante non diventi «sotto soglia»: «non calcolabile» si conta a parte e si nomina la moneta.
9. ...«tutti e N i giorni presenti» non tolga una moneta per un mese intero per colpa di un buco: si usa `lettori.giornaliere()` e si conta chi resta fuori.
10. ...i file dell'interesse aperto siano messi in ordine di `create_time` prima di prendere la prima o l'ultima riga.
11. ...gli eventi persi perché mancano le candele finiscano in un contatore stampato a schermo, mai in silenzio.
12. ...una serie salvata prima di una correzione non sia usata come ingrediente: si ricalcola o si confronta.

**Conti**
13. ...`nan_to_num` o una somma con un prezzo mancante non cancelli la perdita delle altre posizioni: il buco si riempie con l'ultima chiusura, moneta per moneta.
14. ...un indicatore che manca non valga come segnale: `prezzo > media` con la media mancante dà «falso», non «vendi».
15. ...la settimana sia il prodotto dei giorni, non la somma.
16. ...l'anno abbia 365 giorni o 52 settimane, mai 252 sedute.
17. ...le somme mobili siano arrotondate a 12 decimali prima di fare una classifica con molte parità: il residuo di calcolo ne decide l'ordine.
18. ...per ogni giorno si sappiano quante monete ci sono per lato e quanto pesa la più grande.
19. ...il funding caricato sia davvero sottratto, con il segno giusto per i due lati, e lo scarto paghi a ogni ordine, non una volta per operazione.
20. ...dopo ogni ordine la quantità torni sulla griglia del passo e sotto un miliardesimo valga zero, altrimenti restano posizioni fantasma.
21. ...si dica quanto pesano gli ordini saltati per i minimi e quanto il conto resta sbilanciato fra comprato e venduto.
22. ...una vendita allo scoperto che perde più del 100% non passi inosservata: o si simula la liquidazione o si scrive.
23. ...il margine conti anche le perdite già chiuse, e che ogni ritocco paghi le sue spese.

**Controlli**
24. ...i giorni peggiori si scelgano con i minimi dentro il giorno, non con le chiusure.
25. ...con candele da 1 ora l'ordine fra due livelli toccati nella stessa candela non si indovini: vale il caso peggiore, o si legge il minuto.
26. ...un evento si confronti con monete a caso alla stessa ora, con volume e volatilità simili, non solo con Bitcoin.
27. ...i confronti fra due serie usino le stesse settimane.
28. ...non decida una sola settimana: si guarda il conto senza la migliore.

## 2. La macchina
1. **Due minuti per comando**, dieci se si chiede un tempo più lungo. Un calcolo lungo va in background, fino a due ore se lo si chiede.
   Il background **si ferma quando l'agente consegna**: prima si aspetta la fine. Un programma lungo salva dopo ogni versione e riparte da dove era.
2. 4 processori, 15 GB di memoria, divisi con altre sessioni: al massimo 3 processi insieme.
3. **Spazio**: 12 GB liberi oggi. Si guarda con `df -h /` prima di scaricare; al massimo 4 GB a prova, un file compresso alla volta, cancellato appena ridotto.
4. Chi calcola scarica solo se l'incarico lo dice, in `research/data/pNNN/` (fuori da git) e solo con un programma, con l'impronta di ogni file in `risultati_<nome>/` e niente dal 2025 in poi.
5. Mai una ricerca larga di testo su `research/`: attraversa `research/data` (17 GB) e non finisce.
6. Il `main` di un programma altrui di solito scrive o scarica: si importano le sue funzioni.
   `buchi_archivio` lanciato, anche con `--help`, scarica e scrive: si usa la sua funzione `giorni_mancanti(simbolo, dal)`.
7. **Registro delle versioni**: `registra(...)` di `research/src/prove.py`, file `research/trials/<id_prova>.csv`.
   Una riga per ogni versione, anche interrotta, solo in aggiunta. Il nome ha solo lettere, cifre, `-` e `_`.
8. `asticella.esame` con `base=({}, [])` non legge le serie di altri; ma con **una serie sola** si ferma con un errore poco chiaro.
   Si passano insieme tutte le versioni: il voto di ognuna non cambia. Con una versione sola si passa la stessa serie con due nomi.
9. `asticella` tiene solo le settimane dal 4 gennaio 2021 e toglie gli zeri iniziali: una serie del 2018-2020 lì dentro si svuota. Per quegli anni si passa in `base`: `esame(None, nomi, base=(serie, []))`; è un controllo, non un voto.
10. Si stampano al massimo 20 righe; il resto va su file. Prima di consegnare: `python3 -m pytest tests/test_vault.py tests/test_prove_indipendenti.py -q`.
11. **Cartella temporanea solo tua** (`mktemp -d` dentro quella della sessione): nella radice comune restano i programmi di altre prove, e un nome corto come `c.py` può esserci già. Non si legge e non si lancia niente che non hai scritto tu.
12. **I nomi sono quelli del file delle regole**, in minuscolo e per intero («trecentocinquantanovesima», non «trecentocinquantanove»): con un nome diverso il blocco ferma anche i tuoi file. **Il file delle settimane ha un nome solo**: `risultati_[nome]/settimane_A.csv` (e `_B`, `_C`), colonne `settimana,netto`, il giorno d'inizio come numero di giorni dal 1970. Anche in `operazioni_…` e `giorni_…` la prima colonna è il giorno come numero (per le operazioni quello d'uscita): il controllo del periodo chiuso la legge. I file sopra mezzo megabyte si salvano compressi (`.csv.gz`). Le serie di controllo hanno un altro nome. Nel programma il nome della cartella si scrive per intero, non con una variabile: così il blocco riconosce che è la tua.
13. **Una moneta venduta può salire di dieci volte in un giorno** (UNFI il 7 giugno 2022, anche sul prezzo delle liquidazioni): nelle prove con un lato venduto si riporta il conto ai prezzi peggiori del giorno.
14. Le quantità si arrotondano a 9 decimali prima di portarle in giù al passo: un residuo negativo minuscolo diventa altrimenti un passo intero venduto.
15. Chi calcola chiude il rapporto con «Fatti per la scheda»: al massimo tre righe, senza esiti. Le aggiunge la sessione principale.
