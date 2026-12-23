# Prova 153: letture delle regole, scritte PRIMA di calcolare i rendimenti delle varianti (23 dicembre 2026)

Visti prima di scrivere: date, prezzi e volumi dei fondi, il controllo fra le due fonti e la ricostruzione della 88 (già nota). Nessun
rendimento delle varianti della 153.

## Il conto
1. **Tre voci**: SPY, titoli di Stato, contanti (negativi = debito). Quote cambiate solo alla chiusura di T−3 e di T0 (T−5 per la V5);
   in mezzo si muovono con i prezzi. Fuori finestra: SPY = valore del conto, contanti zero (quindi il rendimento del conto è quello dello SPY).
2. **Ai cambi** i pesi si calcolano sul valore del conto **dopo** i costi (V1: SPY 100% + IEF 100% = 200% esatto; V3: 67% + 33%, contanti zero).
3. **Contanti non contati due volte**: il conto non ha mai contanti a credito, quindi la serie non contiene interessi attivi. Il tasso dei
   buoni del Tesoro si toglie una volta sola, dentro l'esame (`contanti=`), alla strategia e allo SPY.
4. **Debito**: 6,75% / 360 per ogni giorno di calendario fra una chiusura e la successiva (finesettimana e feste compresi), sul debito
   della sera prima (interesse sull'interesse compreso). Si usano le date di scambio, non di regolamento. Il tasso è fisso anche nel
   2003-2015, come scritto nelle regole (prudente negli anni a tassi zero).
5. **Leva di notte «mai oltre 2»**: è il peso d'ingresso. Le regole dicono di riportare le quote ai pesi solo in due momenti, quindi se i
   prezzi scendono la leva può superare un poco 2 e non si taglia. Si contano le notti sopra 2 e il massimo; **accanto** la V1 con il
   taglio a 2 a ogni chiusura.
6. **Costi**: per lato 0,02% SPY, IEF, TLT; 0,05% TYD (accanto 0,10%); tassa SEC 0,00206% su ogni vendita, SPY compreso, in tutti gli
   anni. Nessuna commissione FINRA (non scritta, trascurabile). Nessun costo per l'acquisto iniziale dello SPY (lo SPY di confronto non ne ha).

## Calendario e varianti
7. Si importa il calendario della 88 (`prova_088.prova.finestre`): «V3» di là = T−3..T0 (V1-V4 di qui), «V1» di là = T−5..T0 (V5 di qui).
   Il calendario è quello delle righe di IEF. Ultima riga del mese = T0.
8. **V6**: finestre T−3..T0 spostate **in avanti** di 10 giorni di borsa (come il placebo della 88). Solo finestre complete.
9. **V3, V4** non esistono prima di TYD (16/4/2009): la loro serie comincia da lì, lo SPY di confronto sugli stessi giorni.

## Lettura
10. **«Passa il criterio»**: rendimento annuo composto **sul conto** (senza togliere i contanti) maggiore di quello dello SPY negli stessi
    giorni E discesa peggiore (sul valore del conto, chiusure) non peggiore di quella dello SPY, senza nessuna tolleranza. 2016-2024.
11. **«Parte aggiunta»** = rendimento giornaliero del conto meno quello dello SPY negli stessi giorni (titoli, debito, costi e il piccolo
    effetto del peso dello SPY che si muove dentro la finestra). **Positiva** = somma dei giorni del 2003-2015 (dal 1/1/2003) maggiore di zero.
    Accanto: differenza fra i due rendimenti composti e la scomposizione. Se i due segni fossero diversi lo si dice in cima.
12. **«V6 non guadagna»** = parte aggiunta della V6, **al netto** di debito e costi (la stessa misura della V1), somma del 2016-2024 non
    positiva. Accanto: 2003-2015 e la parte aggiunta senza il debito. La lettura «al netto» è quella della frase sulla V1 nella stessa riga;
    detto prima: con il debito al 6,75% questo controllo è facile da superare, il dato «senza debito» va guardato.
13. Il giudizio sull'esame vale per la V1 (versione fissata); le altre si riportano. V6 è un controllo e non si giudica.
14. **Esame**: `prova_001/esame.py` con `contanti=contanti_giornalieri(...)`, SPY come confronto. «Tetto ai giorni veri» = giorni efficaci
    mai più dei giorni (t robusto e le due probabilità ricalcolate così, accanto).

## Misure accanto (non decidono)
15. **Tasso di pareggio**: il tasso fisso del debito a cui il rendimento composto sul conto della V1 eguaglia quello dello SPY.
16. **Marzo 2020** = discesa peggiore fra il 1/1 e il 30/4/2020 (massimo preso dentro la finestra); **2022** = discesa peggiore dentro il 2022.
17. **Esecuzione alle 15:40**: le regole la chiedono «se ci sono i minuti già scaricati». Per IEF, TLT e TYD non c'erano. Poiché la trappola
    45 chiede di misurarla sempre, ho scaricato le barre da 5 minuti di Alpaca 2016-2024 (solo sviluppo): prezzo = chiusura della barra delle
    15:35 (o l'ultima fra 45 e 25 minuti dalla chiusura), usata come rapporto sulla chiusura grezza di Alpaca dello stesso giorno e applicata
    al prezzo di Yahoo. Vale per ogni ordine (SPY e titoli). Se manca la barra si usa la chiusura e si conta. V3 e V4 senza: TYD scambia troppo poco.
18. **Test sulla differenza** (mio, fuori dalle regole): t robusto della serie «conto meno SPY». È la domanda «l'aggiunta serve?», che il
    confronto dell'esame (due Sharpe con soglia) non misura bene quando le due serie si muovono quasi insieme.

## Ambiguità che avrebbero richiesto di fermarsi
Nessuna: tutte fissate qui sopra prima del calcolo.
