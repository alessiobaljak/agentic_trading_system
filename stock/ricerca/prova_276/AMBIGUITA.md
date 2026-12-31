# Prova 276: letture scelte prima di ogni rendimento

Scritte il 31 dicembre 2026 alle 03:25 UTC, prima di scaricare i segmenti e prima di leggere qualunque prezzo per la prova.
Il controllo del salvataggio delle regole nella storia di git non è stato fatto: l'incarico vieta di leggere la storia.
Le regole citano solo numeri di studi pubblicati (non risultati di altre prove, non il 2025-2026 di prove di casa).

## Dati
1. Archivi SEC: i 40 archivi trimestrali «notes» dal 2015q1 al 2024q4 (il mensile di dicembre 2024 citato nelle regole è confluito nel trimestrale). Una richiesta ogni 2 secondi (incarico, più stretto delle regole).
2. Bilancio annuale = modulo `10-K` (non le correzioni `10-K/A`, non `10-KT`). Data del dato = giorno di deposito (`filed`): vale se `filed` <= ultimo giorno del mese e `filed` > quel giorno meno 18 mesi. Conta l'ultimo 10-K depositato di ogni società.
3. Ricavi per segmento: righe di `num.tsv` con voce il cui nome comincia con `Revenue` o `SalesRevenue`, in USD, 4 trimestri (`qtrs` = 4), `ddate` uguale al `period` del deposito, senza `coreg`, con dimensione solo `BusinessSegments=Nome;`. Se per lo stesso segmento ci sono più voci, si prende la più grande (il ricavo totale non è mai minore di una sua parte).
4. Si scartano i nomi con le parole elimination(s), intersegment, corporate, other(s), reconciling, reconciliation. Si scartano anche i totali che non sono segmenti: nomi fatti solo di parole come operating, reportable, segment(s), total, consolidated, all, unallocated, continuing, discontinued, operations, business, company. Valori non positivi scartati.
5. «Segmento unico» = nel suo ultimo 10-K restano zero o un segmento. La sua industria viene dal codice SIC del deposito (`sub.tsv`), non dal nome del segmento.
6. «Ricavi dei segmenti» = somma dei segmenti rimasti. Assegnata almeno al 70%. «Due industrie, ognuna almeno il 10%» = quota sul totale dei ricavi dei segmenti (assegnati e no). I pesi del segnale sono le quote sulle sole parti assegnate, rifatte a somma 1.
7. Le 48 industrie: tabella `Siccodes48` di Kenneth French. Un SIC che non sta in nessun intervallo non ha industria (la società non entra fra le paragonate e non può essere ammessa).
8. Azioni ordinarie americane = serie di `serie_complete.py` legata a una società che ha depositato un 10-K valido. Fondi esclusi: SIC 6221, 6722, 6726 (i fondi quotati non depositano 10-K, salvo i fondi su materie prime). Società veicolo e società immobiliari quotate restano. Quote doppie: per ogni società e mese la serie con il controvalore mediano più alto.
9. Controvalore mediano: mediana sui giorni presenti fra gli ultimi 63 di borsa, almeno 40 giorni e una barra l'ultimo giorno del mese. La classifica delle 1.500 si fa dopo aver tolto fondi, doppie, chi non ha un 10-K valido e chi chiude sotto 5 $.
10. Paragonate a segmento unico: tutte quelle con 10-K valido e prezzo almeno 5 $ (anche fuori dalle 1.500, le regole non lo limitano). Rendimento del mese = chiusura corretta di fine mese su quella del mese prima, dopo `correggi()`. Un'industria ha un rendimento se ha almeno 1 società; se manca per un segmento, i pesi si rifanno sugli altri; se manca quella del SIC principale, la società non è ammessa.
11. «Senza la società stessa»: le ammesse hanno più segmenti, quindi non sono mai fra le paragonate.

## Cancello e controllo dei nomi
12. Cancello controllato in ogni mese da marzo 2016 a novembre 2024 (l'ultimo segnale usato). «Almeno 100 società a più industrie ammesse» = le società dell'universo. Se un mese non passa all'inizio, il primo ingresso è alla prima data da cui passano tutti i mesi seguenti; se fallisce un mese in mezzo, la prova si ferma.
13. I 50 nomi: estratti a caso (seme 276) fra le coppie (società, nome del segmento) **assegnate** delle società ammesse; controllati a mano. Più di 5 sbagliati = stop.
14. Dizionario: scritto una volta sola, vedendo solo i nomi dei segmenti (con quante volte compaiono) e le descrizioni dei SIC; nessun prezzo e nessuna copertura contata prima di congelarlo. Il nome si spezza nelle sue parole; vale una parola o una frase intera; due industrie diverse o nessuna = non assegnato.

## Conto
15. Entrata e uscita all'apertura del primo giorno di borsa del mese; il portafoglio si riporta ai pesi nuovi (si scambia solo la differenza). Primo segnale: ultimo giorno del primo mese che passa il cancello. Ultimo segnale: novembre 2024; uscita finale alla chiusura del 31/12/2024.
16. Titolo che sparisce nel mese: esce all'ultima chiusura che ha, i soldi restano fermi fino al mese dopo.
17. Quinto = ammesse divise per 5 (arrotondato al più vicino), le col segnale più alto; a parità, ordine del simbolo.
18. V3: corti in quote intere (arrotondando in giù sul prezzo grezzo); se vale zero quote il corto non si apre e il peso non si ridistribuisce (contati). «Difficili escluse»: sul passato non c'è il segno del giorno; si escludono dal lato venduto le serie ancora quotate che oggi Alpaca segna non facili da prestare (piccolo sguardo avanti, dichiarato).
19. Criterio 1: guadagno composto della V1 sopra quello dello SPY negli stessi giorni, e discesa massima non peggiore.
20. «Due probabilità»: (a) `probabilita_di_battere_lo_spy` di `esame.py` (serie oltre i contanti); (b) la probabilità con lo sconto della serie differenza V1 meno SPY, con le differenze delle tre versioni. Accanto, gli stessi numeri con giorni efficaci mai sopra i giorni veri.
21. Rimescolato: 100 giri (seme 276), ogni mese i segnali scambiati a caso fra le ammesse, V1 rifatta con le stesse spese.

## Nota delle 03:43 UTC (dopo il cancello)
Cancello non passato: il programma del conto (`conto.py`) non è stato scritto e nessun rendimento è stato calcolato. La tabella sotto dice dove i costi **sarebbero** stati messi: oggi non sono in nessun calcolo.

## Dove andava ogni costo di `stock/README.md` (file `conto.py`, non scritto)
| Costo | Dove |
|---|---|
| Commissione 0 | nessuna voce |
| Tassa SEC 20,60 $ per milione venduto | funzione `spese`, sulle vendite |
| Tassa FINRA 0,000166 $ per azione, massimo 8,30 $ a ordine | funzione `spese`, sulle vendite |
| 0,0043 $ per azione per lato (aste, misura 193) | funzione `spese` |
| Scarto 0,02% (100 più scambiate e SPY), 0,05% altre | funzione `spese`, anche se l'entrata è all'apertura (le regole lo chiedono) |
| Prestito 3% sui corti (accanto a 0%, solo informazione) | ciclo dei giorni, giorni di calendario su 360 |
| Dividendi | dentro i prezzi corretti (`all`) di Alpaca e `Adj Close` di SPY; chi è venduto li paga |
| Debito 6,75% su 360 giorni | ciclo dei giorni: sui lunghi oltre il valore del conto, senza compensare col ricavato dei corti |
| Margine e chiusure forzate | ciclo dei giorni, alla chiusura: 25% lunghi, 30% SPY, corti il più alto fra 30% e 5 $ a quota (sotto 5 $: 100% o 2,50 $) |
| Adesione a operazioni volontarie 100 $ | non si aderisce a nessuna operazione: nessuna voce |
| Scarto fuori seduta | non si scambia fuori seduta |
