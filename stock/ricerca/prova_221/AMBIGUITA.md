# Prova 221: letture scelte prima di ogni rendimento

Scritto il 2026-12-30 11:15 UTC, prima di leggere un solo rendimento. Ogni voce: la lettura più ovvia.

## Depositi ed eventi
1. «Moduli 8-K»: forma 8-K, non le rettifiche 8-K/A (ripetono un annuncio già uscito). Allegati compresi. Un deposito (numero di accesso) conta una volta sola, con qualunque frase.
2. La ricerca della SEC si interroga per frase e anno (per mese se i risultati superano 10.000). Al massimo 1 richiesta al secondo (richiesta della sessione).
3. Società del deposito: i numeri SEC scritti nel risultato; si tiene il primo che ha una serie di prezzi ammessa quel giorno. Un deposito vale al massimo un evento.
4. Due serie per la stessa società (classi di azioni): quella con lo scambio mediano più alto nelle 20 sedute prima.
5. Ora: `acceptanceDateTime` di data.sec.gov; il fuso si controlla su un campione contro la pagina «Accepted» del deposito (che è in ora di New York).
6. Entrata: prima seduta la cui apertura (09:30 di New York) è almeno 2 minuti dopo l'arrivo (arrivo entro le 09:28: stessa seduta).
7. Uscita: chiusura della N-esima seduta contando quella d'entrata come prima.
8. «Già entrata nelle 20 sedute precedenti»: la stessa società con un'entrata accettata nelle 20 sedute prima di quella nuova (le scartate non contano). Stesso elenco di eventi per le tre versioni.
   Con N = 40 una società può quindi avere due posizioni aperte (la seconda dopo 21 sedute): valgono come due posizioni.
9. Anno di un evento: quello della seduta d'entrata. Entrate dal 4 gennaio 2016 al 31 dicembre 2024; le posizioni ancora aperte il 31/12/2024 sono valutate all'ultima chiusura.

## Universo
10. Barre: `ricerca/dati/p176d_barre.parquet` (già in casa, comprese le società uscite dalla borsa), 2016-2024, corrette per scorpori e dividendi (entrata, uscita, giornaliero) e grezze (soglia di 5 $),
    volumi zero buttati, poi `rettifiche.correggi()`. Fondi, warrant, unità, diritti, privilegiate, ricevute: fuori per nome (elenco di Alpaca, stesso filtro già nel codice della 214).
11. Legame società-serie: `legame.impronte()` + `legame.scegli()` sulle serie di quel pannello (funzione `lega` già scritta), poi `attacca()`. Le serie senza società non possono dare eventi.
12. «Prezzo di chiusura ≥ 5 $»: chiusura grezza della seduta prima dell'entrata. «Scambio mediano»: mediana dei dollari grezzi scambiati nelle 20 sedute prima dell'entrata, tutte e 20 presenti, almeno 10 milioni.
13. «100 più scambiate»: le prime 100 serie dell'universo per quello stesso scambio mediano, giorno per giorno.
14. Serve la barra d'apertura della seduta d'entrata; se manca, l'evento si scarta (si conta).

## Conto
15. Peso di ogni posizione min(5%, 1/posizioni aperte in quella seduta), riportato a quel valore a ogni apertura (compresi i giorni di aumento o calo del prezzo), con lo scarto pagato su ogni scambio.
    Alle uscite di chiusura si riduce nello stesso momento anche la copertura SPY.
16. SPY allo scoperto in quote intere (Alpaca non ammette frazioni): numero intero più vicino al valore dei comprati, al prezzo grezzo. Azioni comprate: frazioni ammesse.
17. Contanti: nessun interesse (né sul ricavato dei corti, come scrivono le regole, né sul resto: il conto Alpaca non ne paga di suo; le regole non lo elencano fra le entrate). Con la copertura e il 100%
    investito i contanti propri sono circa zero: si riporta la quota media, così si vede quanto pesa la scelta.
18. Titolo che sparisce dai dati prima dell'uscita: chiuso all'ultima chiusura disponibile. Sospeso con barre che poi tornano: tenuto, valutato all'ultimo prezzo, nessun ritocco del peso nei giorni senza barra.
19. Versione C: comprati come in A, la parte non investita in SPY comprato (frazioni ammesse), con lo scarto dello 0,02% su ogni suo scambio.
20. Giorni del confronto: tutte le sedute dal 4 gennaio 2016 al 31 dicembre 2024 (la prima, senza posizioni, vale zero). SPY: barre corrette di Alpaca (dividendi compresi), comprato e tenuto, senza costi.

## Dove sta ogni costo di `stock/README.md`
| Costo | Dove |
|---|---|
| Commissione Alpaca 0 | niente da togliere |
| Tassa SEC 20,60 $ per milione venduto | `prova.py`, `tasse()`, su ogni vendita (azioni e SPY, anche l'apertura dello scoperto), a tutto il periodo |
| Tassa FINRA 0,000166 $ per azione venduta, massimo 8,30 $ per ordine | `prova.py`, `tasse()`, azioni contate al prezzo grezzo |
| Scarto 0,02% (100 più scambiate e SPY) / 0,05% (altre) | `prova.py`, su ogni scambio |
| 0,10% fuori seduta, 0 nelle aste, 0,0043 $ per chi usa le aste | non si applicano: entrate e uscite in seduta, non contate in asta |
| Prestito SPY 3% l'anno | `prova.py`, sul valore dello scoperto, giorni di calendario / 360 |
| Dividendi | dentro le barre corrette: incassati sui comprati, pagati sullo SPY venduto |
| Debito oltre il 100% al 6,75% | non c'è debito: lunghi al massimo 100% |
| Margine dei corti (25% lunghi, 30% corti, mai sotto zero) | `prova.py`, controllato ogni giorno alla chiusura; si conta quante volte sarebbe scattato |
| Ricavato dei corti senza interessi | contanti a tasso zero (voce 17) |
| Fondi esclusi dai corti, segno di prestabilità | l'unico corto è SPY |
| Base 10.000 $ | conto di partenza; le quote intere contano solo per lo SPY venduto (voce 16) |

## Controlli dei dati
21. I «50 depositi a caso (seme 221)» si estraggono fra i depositi degli eventi ammessi (quelli che entrerebbero nel calcolo), e li legge il ricercatore nel documento che ha la frase.
22. «Almeno 150 eventi ammessi per anno»: per ciascuno dei 9 anni, dopo universo, società, doppioni delle 20 sedute.

## Lettura
23. Punto 3, segnale rimescolato: per ogni evento ammesso un titolo a caso (con ritorno, semi 0-99) fra le serie ammesse quel giorno **e legate a una società** (lo stesso insieme da cui può nascere un evento), stessa entrata, versione A.
    «Il criterio 1 passa» come scritto: rendimento composto più dello SPY con discesa non peggiore.
24. Punto 2, come scritto nelle regole: primo numero = `probabilita_di_battere_lo_spy` di `esame(...)["confronto_spy"]` sulla versione A (oltre i contanti, senza sconto: è quello che quella funzione rende); secondo numero = probabilità con lo sconto per 3 versioni della serie differenza (A meno SPY), con `sharpe_versioni` delle tre differenze.
25. Punto 4: `esame()` poi `giudizio()` sulla versione A.

## Aggiunte del 2026-12-30 11:24 UTC (ancora nessun rendimento)
26. «Eventi con e senza voce 2.02, separati»: per non aggiungere portafogli non scritti, si riporta per evento il rendimento medio del titolo dall'apertura d'entrata alla chiusura di uscita (N = 40) meno quello dello SPY negli stessi momenti, nei due gruppi (senza costi).
27. SPY (confronto, copertura e versione C): rendimento totale di Yahoo (`dati/SPY.csv`, README del 30 dicembre: ad Alpaca mancano tre dividendi). Quote intere e tasse al prezzo non corretto.

## 221 bis (regole in `REGOLE_BIS.md`), scritto il 2026-12-30 11:48 UTC, ancora nessun rendimento
28. Anni in perdita, oltre al conteggio dell'esame: per ogni anno, rendimento composto del conto meno rendimento composto degli interessi sui contanti; l'anno è in perdita se la differenza non è positiva.
29. Lo scambio mediano chiede 20 sedute di storia nel pannello, che parte dal 4 gennaio 2016: nessun evento nelle prime 20 sedute.
30. Prima del primo calcolo, in `prova.py`: etichetta «221 bis», uscite in `risultati_bis/`, niente chiamata a git (colonna `commit` vuota), minimo di eventi di `REGOLE_BIS.md`, conteggio della voce 28. Il conto è provato su prezzi inventati (`test_prova221.py`).
