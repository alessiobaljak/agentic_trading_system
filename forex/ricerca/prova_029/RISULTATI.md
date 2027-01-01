# Prova 029: risultati

## Riepilogo
**Fermata prima di ogni rendimento** (1° gennaio 2027, 14:35 di Greenwich). Nessun esito: né «confermata» né «non confermata».

## La prova come è scritta
`REGOLE.md`: la regola sulle nove coppie contro il dollaro nel giorno della decisione americana, 2000-2012, tre condizioni sulla versione A.

## Implementazione (non salvata in git)
`calendario.py` -> `calendario.csv`; `controllo_calendario.py`; `tassi.py` -> `../dati/p029/tassi_2000_2012.csv`; `orologio.py` -> `orologio.csv`, `orologio_riunioni.csv`; `orologio_causa.py` -> `orologio_causa.csv`. Il motore delle operazioni non è ancora scritto.

## Calendario
104 riunioni programmate, 8 l'anno. Controllate contro i verbali: 20 marzo 2001, 9 agosto 2005, 29 ottobre 2008 (a caso) e 28 giugno 2007 (il collegamento al comunicato sulla pagina storica porta un'altra data; i verbali confermano 27-28 giugno). Tutte confermate.

## Il controllo che non passa
Coppie con prezzi per anno: 6 dal 2000 al 2004, 7 dal 2005 al 2007, 9 dal 2008 (l'australiano del 2000 ha solo 66 minuti).

Alla lettera restano 62 coppie-anno su 96: nessuna coppia nel 2000, 2001, 2002 e 2004, una nel 2005, 4 nel 2003.

Perché `controlla_ora` si ferma:
* 2000-2002: la fonte apre la domenica alle 19:00 di New York invece che alle 17:00 (chiude il venerdì alle 16:30): prezzi che mancano, non ora spostata;
* 2004-2005: prezzi sparsi di sabato e di domenica mattina (che `dati.pulisci` toglie).

Segni che l'orologio è giusto: chiusura del venerdì uguale d'estate e d'inverno in quasi tutti gli anni (nel 2007 d'estate 16:59, d'inverno 16:30); nessuno spostamento sistematico di un'ora agli annunci; scarto mediano anno per anno fra -0,5 e +7 minuti.

La seconda soglia (candela più ampia fra -2 e +10 minuti in almeno metà delle riunioni, fissata da me prima) nel 2000-2003 è spesso mancata per candele ampie sparse a ore diverse: da sola toglie 4, 3, 4 e 2 coppie su 6. Riunioni con la mediana vicino a un'ora prima: 29 gennaio e 18 marzo 2003 (le altre dello stesso anno no).

## Proposta (scritta vedendo solo orari, nessun rendimento)
1. Orologio di una coppia e anno: chiusura del venerdì non oltre le 17:00 e apertura della domenica non prima delle 17:00, senza uno spostamento di un'ora fra estate e inverno; prezzi sparsi isolati a mercato chiuso e apertura in ritardo non contano.
2. Annunci: si giudicano per anno su tutte le coppie insieme (scarto mediano fra -2 e +10 minuti), non per coppia.

Con questa lettura entrano tutti i 13 anni. La lettera lascia 8 anni con prezzi, di cui uno con una coppia sola: la terza condizione («al massimo 4 anni in perdita su 13») non avrebbe più senso.

## Versioni provate
Zero. `varianti.csv` ha la riga della fermata.

## Risultati per versione e per anno, versioni vicine
Non calcolati.

## Anomalie
* `forex/ricerca/dati/mancanti.txt` non esiste (risposta di un primo comando di lettura); `storia2.log` contiene solo «fatto».
* Tre comandi sono stati fermati dal blocco delle prove indipendenti: una ricerca e un elenco di file lanciati dentro le cartelle comuni, e un comando unico che scriveva questi tre file e chiedeva lo stato di git di `forex/` e la dimensione dei dati. I primi due non sono stati ripetuti. Dell'ultimo ho scritto solo i miei tre file; stato di git e dimensione non controllati. La presenza dei file di prezzo l'ha controllata `orologio.py` nome per nome, solo sulle nove coppie.
* Durante il lavoro la scheda del mercato è stata aggiornata (nota sullo yen e sui prezzi al consumo).

## Versioni non previste che proporrei
Nessuna.

## Domande aperte
Quale lettura del controllo dell'orologio vale: alla lettera o la proposta?

## Fatti per la scheda
* HistData 2000-2002 apre la domenica alle 19:00 di New York; fino al 2006 chiude il venerdì verso le 16:30 (dal 2008 alle 17:00, nel 2007 solo d'estate).
* HistData 2004-2005 ha prezzi sparsi di sabato e domenica mattina: `scarica.controlla_ora` si ferma anche se l'ora è giusta.
* HistData: dollaro neozelandese dal 2005, corone svedese e norvegese dal 2008; australiano del 2000 quasi vuoto.

## Letture delle regole
`AMBIGUITA.md`.
