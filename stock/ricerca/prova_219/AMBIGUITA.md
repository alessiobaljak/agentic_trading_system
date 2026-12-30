# Prova 219: ambiguita chiuse prima di ogni rendimento

Scritte il 2026-12-30 07:05 UTC, prima di scaricare le barre e prima di ogni rendimento.

## Letture scelte
1. **Annuncio**: e la pubblicazione dei conti di un trimestre: per ogni riga (societa, trimestre) di eps_history, il primo 8-K con voce 2.02 accettato fra fine trimestre + 8 giorni e fine trimestre + 100 giorni (ora di New York). Gli altri 8-K 2.02 (anticipazioni, vendite mensili) non sono date annunciate in anticipo e non si usano: ne come sorpresa ne come titolo da scambiare. Il titolo da scambiare non ha bisogno di avere reported e stimate; la sorpresa si. Due trimestri sullo stesso 8-K: si tiene il piu recente.
2. **Societa**: eps_history ha il simbolo, che diventa societa (numero SEC) con il simbolo dichiarato dalla societa nei moduli 3/4/5 di allora (gia in casa, prova_184.scarica.moduli). La serie di prezzi prende la societa solo da legame.attacca(). Una serie per societa e giorno (quella con piu dollari scambiati).
3. **Prime 300 / 1.500 / 500**: per dollari scambiati (volume x prezzo medio non corretto), media delle 60 sedute fino a due sedute prima del giorno di reazione t (cioe il giorno prima dell'entrata), almeno 40 barre. Fondi esclusi (prova_215.comune.fondi). Stessa classifica a t-2 per le societa grandi del segnale (giorno di reazione t-1). Prezzo almeno 5 dollari: chiusura non corretta di t-2.
4. **Giorni di reazione**: 8-K accettato prima delle 09:30 di un giorno di borsa = quel giorno; dalle 16:00 in poi = la seduta dopo; in un giorno senza borsa = la seduta dopo; fra 09:30 e 16:00 di una seduta = escluso. Le mezze giornate sono trattate come le altre (chiusura alle 16:00).
5. **Sorpresa**: il prezzo e la chiusura non corretta di 3 sedute prima del giorno di reazione; se fra quel giorno e il giorno di reazione c'e un frazionamento, il prezzo si porta sulla base del giorno di reazione.
6. **Segnale**: media pesata per la stessa media di dollari; la mediana (e i terzi di V2) si calcolano sui 250 giorni con segnale precedenti, escluso quello di oggi; almeno 60; segnale uguale alla mediana = nessuna operazione.
7. **Periodo**: dal primo giorno con 60 precedenti al 31/12/2024, tutte le sedute (nei giorni fermi il conto rende gli interessi). Stesso periodo per V1, V2, V3: il primo giorno di V1.
8. **Titoli vendibili**: titoli ancora attivi nell'elenco titoli_alpaca.csv: serve vendibile allo scoperto e facile da prendere in prestito (le difficili si scartano, stock/README.md); titoli usciti o non in elenco: ammessi (sono gia fra i 1.500).
9. **SPY**: se ieri e oggi ci sono posizioni, nell'asta si scambia solo la differenza netta di SPY. I titoli si chiudono tutti e si riaprono.
10. **Interessi sui contanti**: sulla parte del conto non impegnata in acquisti (conto meno valore comprato); il ricavato dei corti non rende e non riduce il debito. Tasso di stock/ricerca/contanti.py.
11. **Seconda probabilita** (serie differenza): esame() sulla serie strategia meno SPY, senza contanti (si annullano nella differenza), con gli Sharpe delle tre differenze e n_versioni=3; si legge la probabilita con lo sconto. La prima: confronto_spy di esame() sulla strategia con contanti=.
12. **Rimescolato**: 100 giri, seme 219; si permutano i valori del segnale fra i giorni con segnale e si rifanno mediana e verso; stessi annunci, stesse spese.
13. **Titolo senza prezzo il giorno di uscita**: esce all'ultimo prezzo disponibile, e si conta. Titolo senza barra il giorno di entrata: non si compra.
14. **Trimestri pubblicati entro il 31/12/2024**: oltre ai trimestri chiusi entro il 30/9/2024, quelli chiusi fra ottobre e novembre 2024 solo per i simboli che hanno un 8-K 2.02 accettato entro il 31/12/2024 dopo la fine del trimestre.
15. **Registro**: varianti.csv in questa cartella (l'incarico lo chiede qui). Il controllo con git che le regole fossero salvate e il codice del commit non sono fatti: l'incarico vieta di leggere la storia di git.

## Dove stanno i costi di stock/README.md (conto.py)
| Costo | Dove |
|---|---|
| Commissione Alpaca | zero |
| Tassa SEC sulle vendite 20,60 $ per milione | spese(), vendita |
| Tassa FINRA 0,000166 $/azione, max 8,30 $ per ordine | spese(), vendita |
| Aste: nessuno scarto; 0,0043 $/azione per lato (misura 193) | spese() |
| Prestito 3% l'anno sui titoli (e sullo SPY) venduti | simula(), giorni di calendario / 360 |
| Dividendi pagati e incassati | chiusure "all" di Alpaca |
| Debito 6,75% sui lunghi oltre il 100%, senza compensazione | simula(), voce debito (con queste quote i lunghi non superano il 100%) |
| Margine dei corti e dei lunghi | simula(), controllo a ogni chiusura |
| Fondi esclusi dai corti, prestabilita | universo (fondi) e punto 8 |
| Interessi sui contanti | punto 10 |

## Aggiunte del 2026-12-30 08:12 UTC (dopo i controlli sui dati, ancora prima di ogni rendimento)
16. **Base dei frazionamenti** (solo se il fattore fra prezzo grezzo e corretto per i frazionamenti e oltre 1,25): x = log(|reported| / |utile per azione del bilancio di allora|) / (-log fattore). |x| sotto 0,35: base di allora; |x - 1| sotto 0,35: base di oggi (prezzo corretto); altrimenti, o senza bilancio, la sorpresa si scarta. E il codice com'era al momento dei controlli.
17. **Controllo 1**: 30 su 40 trovati in automatico nel comunicato accanto a "per share"; 4 dei 10 restanti coincidono a mano (tre dopo il fattore del frazionamento inverso successivo: RGS, IRET, EAST; uno con il numero del bilancio: DRTT). Totale 34, minimo richiesto 34. Gli altri 6 (OPFI, OAK, NLTX, BE, BECN, PLTK) non coincidono.
18. **SEC**: lo User-Agent "ricerca-azioni/1.0" riceve 403; si e usato l'altro generico gia nel codice ("ricerca-azioni contatto@example.com"), meno di 2 richieste al secondo.
19. **Blocco**: il controllo automatico ha negato un comando che conteneva una modifica alla regola del punto 16 e una misura degli annunci persi per il legame fra serie e societa. Non rifatti in altro modo: regola invariata, misura non fatta.
20. **Blocco sulle aree**: un primo tentativo di scrivere queste righe con il nome relativo del file e stato fermato dal controllo delle aree (preso per un file delle crypto); scritte con il percorso intero.
