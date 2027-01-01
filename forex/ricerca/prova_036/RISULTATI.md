# Prova 036: fermata per un difetto del dato dei volumi

1° gennaio 2027. Regole: commit fb2eff56.

## Riepilogo
**La prova non è stata calcolata.** Il volume scaricato da Yahoo, per cinque valute su sette (euro, sterlina, yen, dollaro australiano, dollaro canadese), dal 2017 è nella maggior parte dei giorni quello di un contratto quasi fermo. Il filtro di validità scritto nelle regole non toglie questi giorni. Così «pochi scambi» in una larga parte dei casi vuol dire «la fonte mostrava il contratto sbagliato», non «oggi si è scambiato poco»: la domanda della prova non si può porre con questo dato.

Nessuna versione, nessuna lettura in più, nessun esame: nessun rendimento della regola è stato calcolato. Le sole operazioni calcolate sono le tre del controllo a mano (sotto).

## La prova come è scritta
Nel gruppo delle valute con volume relativo sotto 1 si compra chi è andata peggio e si vende chi è andata meglio contro il dollaro, 3 volte il conto, dalle 3:10 di New York del giorno dopo al giorno successivo (versione A); B esce alle 15:50; C usa le 12:10. Dettaglio in `REGOLE.md`.

## Il difetto, misurato (rifatto con `dato.py`)
| Valuta | Giorni 2017-2024 con volume sotto il 5% di quello di un giorno attivo | Casi «con pochi scambi» nei gruppi 2016-2024 | di cui con volume relativo sotto 0,05 | di cui sotto 0,25 |
|---|---|---|---|---|
| Euro | 63% | 785 | 39% | 42% |
| Sterlina | 63% | 698 | 44% | 47% |
| Yen | 63% | 741 | 42% | 44% |
| Australiano | 63% | 748 | 41% | 43% |
| Canadese | 63% | 689 | 45% | 49% |
| Franco | 0% | 860 | 0% | 0% |
| Neozelandese | 0% | 847 | 0% | 0% |

* «Giorno attivo»: il 90° percentile del volume di quell'anno.
* Il 2016 è sano. Aprile, luglio e ottobre del 2017-2024 non hanno per l'euro un solo giorno da contratto attivo; negli altri mesi circa un giorno su due (gennaio uno su nove).
* Le percentuali delle ultime due colonne sono un minimo del problema: quando anche i 20 giorni di confronto sono quasi tutti di contratto fermo, il volume relativo torna vicino a 1 ed è rumore lo stesso, e queste colonne non lo contano.
* Perché il filtro non basta: «sotto 0,25 volte la mediana dei 250 volumi prima» funziona solo se la mediana è quella di un contratto attivo. Qui i giorni fermi sono la maggioranza, quindi anche la mediana è ferma e passa quasi tutto.
* Probabile causa (non verificata): per queste cinque valute esistono contratti con scadenza ogni mese, poco scambiati, e la serie «contratto più vicino» di Yahoo prende quelli.
* Perché il controllo scritto nelle regole non se n'è accorto: le date di prova sono tutte del 2016, l'anno sano. I conteggi dei casi scritti nelle regole (in media 4,98 valute valide al giorno, 110-163 giorni l'anno, 409 valute-giorno nel 2017) sono stati rifatti uguali: contano anche i giorni fermi.

## Controllo dei dati scritto nelle regole
Fatto, prima di ogni rendimento. Date non spostate: il 24 giugno 2016 il volume relativo è più alto del 23 in tutte le sette valute; 24 giugno e 9 novembre sono sopra 1 per tutte. Il 23 giugno è fra 0,97 e 1,35 per sei valute e 1,82 per la sterlina (giorno del voto britannico).

## Controllo a mano di tre operazioni (versione A, scelte con seme 36)
Rifatte con un programma separato (`controllo.py`) e confrontate con il motore. Il netto coincide esattamente in tutte e tre.

| Segnale | Coppia e lato | Entrata e uscita (ora di Greenwich) | Differenza pagata | Interessi | Notti | Ordini con spese per 3 |
|---|---|---|---|---|---|---|
| 5 dicembre 2016 | AUDUSD venduta | 6/12 8:10, 7/12 8:10 | 0,0227% | pagati 0,0052% | 1 | 0 |
| 1° luglio 2020 | AUDUSD venduta | 2/7 7:10, 3/7 7:10 | 0,0229% | pagati 0,0024% | 1 | 0 |
| 3 febbraio 2022 (segnale del 2) | USDCHF comprata | 3/2 8:10, 4/2 8:10 | 0,0257% | incassati 0,0003% | 1 | 0 |

Le ore corrispondono alle 3:10 di New York (anche a luglio). Nessuna notte tripla né protezione capitata nelle tre. La seconda ha fatto scoprire il difetto: quel giorno quattro valute del gruppo avevano un volume relativo quasi nullo.

## Implementazione
Nella cartella della prova, non salvata in git: `volumi.py` (scarico, volume relativo, controllo delle date), `motore.py` (segnale, operazioni, spese; provato solo sulle tre operazioni), `controllo.py`, `dato.py`. Volumi in `forex/ricerca/dati/p036/` (sotto 1 MB, scaricati il 1° gennaio 2027 alle 15:31 UTC, dal 2015 al 31 dicembre 2024).

## Versioni provate
Zero su tre. `varianti.csv` **non è stato creato** (vedi sotto).

## Risultati per versione, per anno, per coppia e sensibilità
Non calcolati. Esame: non eseguito (né «passa» né «no»).

## Anomalie
* Il difetto del volume qui sopra.
* Yahoo non dà il contratto scaduto di giugno 2020 dell'euro (una sola richiesta di prova: «nessun dato»).
* **Un comando è stato fermato dal blocco sulle prove indipendenti** (15:34 UTC circa). Doveva scrivere la nota della fermata in `AMBIGUITA.md`, creare `varianti.csv` con tre righe «non eseguita», togliere la cartella `__pycache__` e rilanciare `dato.py`, tutto nella mia cartella. Come da incarico non l'ho rifatto in un altro modo. Causa probabile: il testo nominava il file dei risultati senza il percorso intero. Conseguenze: manca `varianti.csv`; `AMBIGUITA.md` non ha la nota della fermata e nell'intestazione dice 15:32 invece di circa 15:31.
* Righe che mancano in `varianti.csv`, se la sessione principale le vuole: versioni A, B, C, «non eseguita (fermata per il difetto del volume)», regole fb2eff56.

## Versioni non previste che proporrei (non eseguite; ognuna è una prova con regole nuove)
1. **Lo stesso segnale con un volume giusto**: il volume giornaliero di tutte le scadenze sommate (bollettino della borsa di Chicago o un fornitore a pagamento). Non ho verificato se esiste gratis né il costo. È la strada che lascia intatta la domanda.
2. Solo i giorni in cui la serie mostra il contratto attivo: serve un filtro nuovo scritto prima; per cinque valute resta circa un terzo dei giorni, mai aprile, luglio e ottobre, e il gruppo cambia molto.
3. Solo franco e neozelandese: due valute sole, è un'altra domanda.

## Domande aperte
Chiudere la prova come «dato non disponibile», cercare un volume giusto (proposta 1), o riscrivere il filtro (proposta 2)? La mia proposta: cercare prima il volume giusto; non riscrivere il filtro su questo dato.

## Che cosa non è verificato
La causa del difetto; se franco e neozelandese siano giusti (non mostrano il difetto, ma non li ho confrontati con una seconda fonte); se il volume di Yahoo sia quello definitivo; il motore oltre le tre operazioni.

## Fatti per la scheda
* Volumi giornalieri dei contratti a termine da Yahoo (`6E=F`, `6B=F`, `6J=F`, `6A=F`, `6C=F`): dal 2017 in circa 63 giorni su 100 sono quelli di un contratto quasi fermo (aprile, luglio, ottobre per intero); `6S=F` e `6N=F` non mostrano il difetto e il 2016 è sano (1° gennaio 2027).

## Letture delle regole scelte
Sono i punti 1-14 di `AMBIGUITA.md`, chiusi prima di ogni rendimento; nessuna è arrivata a produrre un risultato.
