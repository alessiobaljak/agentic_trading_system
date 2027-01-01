# Prova 029: risultati (verifica 2000-2012)

## Riepilogo
**Confermata** secondo le tre condizioni scritte prima (versione A). Non è l'esame del 2016-2024 e non dice se la regola è credibile: tocca al revisore.

| Condizione (A) | Soglia | Numero | Vale |
|---|---|---|---|
| 1. guadagno netto dopo le spese | positivo | +33,2% in 13 anni (conto 10.000 $ -> 13.703 $), 2,5% l'anno | sì |
| 2. guadagno medio per evento prima delle spese | almeno 0,07%; sopra gli altri giorni con t da 1,65 | 0,174% contro 0,007%; t 2,53 | sì |
| 3. anni in perdita | al massimo 4 su 13 | 4 (2000, 2002, 2005, 2011): al limite esatto | sì |

Da guardare insieme: i cinque eventi migliori fanno il 92% del guadagno netto di A; la prima metà è appena sopra la soglia dello 0,07% (0,072%).

## La prova come è scritta
`REGOLE.md` con l'aggiunta in fondo (decide il controllo dell'orologio contro il cambio ufficiale europeo). Nove coppie contro il dollaro, vendita di dollari dalle 16:00 di New York del giorno prima alle 16:00 del giorno della decisione, 3 volte il conto.

## Implementazione (non salvata in git)
`calendario.py`, `controllo_calendario.py`, `tassi.py`, `orologio.py`, `orologio_causa.py`, `motore.py`, `controllo_a_mano.py`, `calcolo.py`, `stampa.py`. Numeri completi in `numeri.json`. Commit delle regole letto all'avvio: `ddd6a341` (testa del ramo). Nessun seme: non c'è niente di casuale nel calcolo (il seme 29 sceglie solo le tre date del controllo del calendario).

## Calendario
104 riunioni programmate, 8 l'anno; 101 con prezzi (le tre del 2000 prima del 30 maggio contano zero). Controllate contro i verbali tre date a caso (20 marzo 2001, 9 agosto 2005, 29 ottobre 2008) e il 28 giugno 2007: tutte giuste.

## Controllo a mano (senza copiare i prezzi)
Rifatte senza il motore, uguali al motore fino all'ultima cifra stampata (sei decimali in percento):

| Operazione | Lato | Notti | Prima delle spese | Interessi | Netto |
|---|---|---|---|---|---|
| GBPUSD 28-29 giugno 2006 (mercoledì, notte tripla) | comprata | 3 | +0,4730% | -0,0104% | +0,4140% |
| USDJPY 17-18 settembre 2007 (dollaro davanti) | venduta | 1 | -0,9044% | -0,0153% | -0,9615% |
| USDSEK 2-3 novembre 2010 (dollaro davanti) | venduta | 1 | +0,7463% | +0,0003% | +0,6312% |

## Versioni provate
A (decide) e B (accanto). Confronti senza decidere: altri giorni, spese triple, spese sei volte, sole 62 coppie-anno, nove coppie da sole. Registro: `varianti.csv` (compresa la riga della prima fermata).

## Risultati
| | A | B | A spese triple | A, 6 volte la misura | A sulle 62 coppie-anno |
|---|---|---|---|---|---|
| Operazioni | 709 | 457 | 709 | 709 | 484 |
| Guadagno in 13 anni (somma) | +33,2% | +44,1% | +26,3% | +5,5% | +35,5% |
| L'anno | 2,5% | 3,3% | 1,9% | 0,3% | 2,7% |
| Discesa più grande | -8,0% | -9,0% | -8,8% | -10,9% | -6,6% |
| Sharpe | 0,49 | 0,55 | 0,39 | 0,08 | 0,56 |
| t | 1,77 | 1,99 | 1,41 | 0,30 | 2,02 |
| Mesi in guadagno su 100 (tutti i mesi) | 33 | 33 | 32 | 29 | 26 |
| Evento prima / dopo le spese (per unità investita) | 0,174 / 0,117% | 0,200 / 0,147% | 0,174 / 0,090% | 0,174 / 0,007% | 0,238 / 0,177% |

«Spese triple»: tre volte la misura di differenza e scarto invece di due. «6 volte»: il triplo di quelle già raddoppiate.

Versione A: differenza fra i prezzi 11,98% del conto, scarto 1,89%, interessi pagati 0,65%, incassati 0,49% (prima delle spese +47,24%). B: 14,36%, 2,12%, pagati 0,07%, incassati 0,88% (prima +59,78%).

**Sulle 62 coppie-anno** le tre condizioni valgono tutte: netto +35,5%; 0,238% contro 0,008% con t 2,36; anni in perdita 3 (2003 con -0,08%, 2005, 2011); 2000, 2001, 2002 e 2004 senza operazioni, quindi gli anni con operazioni sono solo 9. 67 riunioni.

### Per anno
| Anno | A | B | A spese triple | Coppie (media) | A evento prima | A evento dopo | Altri giorni, prima |
|---|---|---|---|---|---|---|---|
| 2000 | -1,79% | 0,00 | -1,94% | 3,8 (5 riunioni) | -0,139% | -0,175% | +0,008% |
| 2001 | +1,77% | +1,28% | +1,45% | 5,0 | +0,206% | +0,155% | -0,016% |
| 2002 | -0,81% | -1,70% | -1,18% | 5,8 | +0,008% | -0,041% | +0,032% |
| 2003 | +0,75% | +2,07% | +0,36% | 5,9 | +0,118% | +0,070% | +0,076% |
| 2004 | +1,65% | +3,11% | +1,26% | 5,9 | +0,163% | +0,115% | +0,018% |
| 2005 | -3,17% | -5,91% | -3,59% | 6,4 | -0,132% | -0,186% | -0,027% |
| 2006 | +4,12% | +4,82% | +3,64% | 6,8 | +0,279% | +0,220% | +0,009% |
| 2007 | +3,05% | +6,42% | +2,54% | 7,0 | +0,221% | +0,164% | +0,027% |
| 2008 | +13,24% | +17,93% | +12,57% | 7,6 | +0,652% | +0,597% | -0,076% |
| 2009 | +13,11% | +15,50% | +12,19% | 9,0 | +0,602% | +0,533% | +0,026% |
| 2010 | +4,61% | +5,39% | +3,75% | 9,0 | +0,259% | +0,191% | +0,010% |
| 2011 | -4,49% | -6,89% | -5,28% | 9,0 | -0,114% | -0,182% | -0,001% |
| 2012 | +1,49% | +3,20% | +0,65% | 9,0 | +0,132% | +0,064% | +0,005% |

B nel 2000 non ha operazioni (nessuna valuta con tasso sopra quello americano) e con la lettura 15 conta fra i suoi anni in perdita (2000, 2002, 2005, 2011).

### Due metà
| | A 2000-2006 | A 2007-2012 | B 2000-2006 | B 2007-2012 |
|---|---|---|---|---|
| Evento prima / dopo | 0,072 / 0,023% | 0,292 / 0,228% | 0,070 / 0,029% | 0,352 / 0,284% |
| Guadagno (somma) | +2,5% | +30,7% | +3,7% | +40,4% |
| L'anno | 0,3% | 5,0% | 0,5% | 6,6% |

### Gli altri giorni (3.269)
Stesse ore, stesse coppie: A prima delle spese 0,007%, dopo -0,047%. Differenza con le riunioni: 0,167% prima (t 2,53), 0,164% dopo (t 2,50). B: 0,194% (t 2,67).

### Prima e dopo l'annuncio (prima delle spese, per unità)
A: 0,087% prima, 0,087% dopo. B: 0,100% e 0,100%.

### Cinque eventi che pesano di più (netto sul conto, A)
18 marzo 2009 +8,70%; 16 dicembre 2008 +7,97%; 29 ottobre 2008 +7,39%; 9 agosto 2011 +3,22%; 29 aprile 2009 +3,16%. Somma 30,43% su 33,20%: senza, restano +2,77% in 13 anni.
Cinque peggiori: 21 settembre 2011 -4,34%; 16 settembre 2008 -3,38%; 13 dicembre 2011 -3,19%; 28 gennaio 2004 -1,85%; 24 giugno 2009 -1,77%.
B: migliori 29 ottobre 2008, 18 marzo 2009, 16 dicembre 2008, 18 settembre 2007, 29 aprile 2009 (35,49% su 44,10%; senza, +8,61%).

### Perdita peggiore dentro un giorno
A -4,8%, B -5,5% (21 settembre 2011).

### Nove coppie da sole (1 volta il conto, A)
| Coppia | Dal | Guadagno (somma) | L'anno | Sharpe | Discesa | Anni in perdita | Contributo ad A |
|---|---|---|---|---|---|---|---|
| NZDUSD | 2005 | +20,4% | 1,6% | 0,58 | -4,5% | 2005, 2011 | +6,80% |
| USDCAD | 2001 | +18,5% | 1,4% | 0,69 | -2,8% | 2004, 2010, 2011 | +6,18% |
| AUDUSD | 2001 | +18,5% | 1,4% | 0,50 | -5,1% | 2001, 2002, 2005, 2011 | +6,17% |
| EURUSD | 2000 | +14,8% | 1,1% | 0,53 | -3,7% | 2000, 2003, 2005, 2011 | +4,94% |
| USDCHF | 2000 | +10,7% | 0,8% | 0,31 | -3,7% | 2000, 2002, 2003, 2005, 2007, 2012 | +3,58% |
| GBPUSD | 2000 | +10,6% | 0,8% | 0,44 | -4,1% | 2000, 2005, 2011 | +3,54% |
| USDNOK | 2008 | +8,1% | 0,6% | 0,35 | -3,9% | 2011 | +2,70% |
| USDSEK | 2008 | +4,0% | 0,3% | 0,17 | -4,9% | 2008, 2011, 2012 | +1,33% |
| USDJPY | 2000 | -6,1% | -0,5% | -0,24 | -8,8% | 9 anni | -2,05% |

L'anno e lo Sharpe sono calcolati su tutti i 13 anni, anche per le coppie che cominciano dopo. La valuta che pesa di più (dollaro neozelandese) fa circa un quinto del guadagno di A.

## Anomalie
* EURUSD 2003: mancano i prezzi dal 12 al 17 agosto; l'operazione dell'11 agosto esce dopo 145 ore invece di 24 (effetto sul conto -0,30%; il segno del 2003 non cambia).
* 2001 e 2000 hanno entrate mancanti per prezzi radi alle 16:00; l'australiano del 2000 è vuoto.
* La differenza usata è larga: da 0,015% (EURUSD) a 0,066% (USDNOK) per giro.
* Blocco delle prove indipendenti: ha fermato un comando che aggiungeva le letture 17-20 ad `AMBIGUITA.md` (insieme ad altri passi non bloccati). Le ho scritte con lo strumento di modifica del mio file. Nella prima parte aveva fermato altri tre comandi, descritti sotto.
* Nella prima parte: una ricerca e un elenco di file dentro le cartelle comuni (non ripetuti) e un comando che scriveva i miei tre file e chiedeva lo stato di git (ho scritto solo i miei file).

## Cosa non è verificato
* Nessun revisore; spese del 2000-2012 non misurate (sono il doppio di quelle del 2016-2024); scarto stimato.
* Entrata e uscita al primo prezzo del minuto: il prezzo è quello di vendita della fonte, non un prezzo eseguibile.
* L'ora degli annunci (14:15 o 12:30) è quella consueta, non letta comunicato per comunicato: tocca solo la divisione prima e dopo.
* Stato di git e test del progetto non controllati.

## Versioni non previste che proporrei (non eseguite)
Nessuna: la regola è fissata e qui si verifica.

## Domande aperte
Nessuna che blocchi. L'esito senza i cinque eventi migliori resta positivo ma piccolo: la sessione principale decide come pesarlo.

## Letture delle regole
`AMBIGUITA.md` (1-20). Le letture 17-20 sono scritte dopo il controllo a mano di tre operazioni e prima del calcolo intero. La 17 (riunioni senza prezzi contate zero) abbassa di poco la media: 0,174% invece di 0,179%.

## Fatti per la scheda
* HistData 2000-2002 apre la domenica alle 19:00 di New York e nel 2004-2005 ha prezzi sparsi di sabato: `scarica.controlla_ora` si ferma anche se l'ora è giusta.
* HistData: dollaro neozelandese dal 2005, corone svedese e norvegese dal 2008; australiano del 2000 quasi vuoto.
* HistData EURUSD non ha prezzi dal pomeriggio del 12 al 17 agosto 2003.

## Note dopo la revisione (sessione principale, 1° gennaio 2027)
Revisione: `forex/revisioni/2027-01-01-prove-028-029.md`, verdetto PASS. La versione A e le tre condizioni non cambiano.
* **Versione B**: qui divide la quota fra le sole valute che hanno il prezzo; nella prova 28 la divide fra tutte quelle ammesse. Con la regola della 28 la somma è +39,1%, non +44,1%, con gli stessi anni in perdita. La B non decide.
* Con le differenze vere di ogni operazione, misurate sugli archivi degli scambi, la A resta +33,2% con gli stessi quattro anni in perdita.
* `REGOLE.md` dice che nessuna prova del forex aveva guardato quegli anni: non è del tutto vero, due prove ne avevano usato i cambi giornalieri della Banca centrale europea, per altre domande. La regola non ne dipende.
* Chi un giorno la usasse deve rileggere il calendario della banca il giorno prima di ogni entrata: la riunione del 18 marzo 2020 fu annullata la domenica prima.
