# Prova 227: ambiguità chiuse prima di ogni rendimento
Scritte il 30/12/2026 alle 11:43 UTC (orologio della macchina). Nessun rendimento calcolato o guardato.

## Regole dell'indice (richiesto dalle regole di annotarle)
La pagina di S&P con la «S&P U.S. Indices Methodology» ha risposto 403 (un solo tentativo): quello che segue è **a memoria, non verificato**.
Variazioni del numero di azioni di almeno il 5% (emissioni, ricompre con offerta, ecc.) si applicano presto, di regola con annuncio settimanale; quelle sotto il 5% si accumulano e si applicano al ribilancio trimestrale,
dopo la chiusura del terzo venerdì di marzo, giugno, settembre, dicembre; nella settimana del ribilancio i numeri sono congelati. La regola di selezione (soglia 5% in valore assoluto) è quella scritta nelle regole.

## Letture scelte
1. Terzo venerdì festivo: la seduta prima (nel 2016-2024 non capita). «Sei sedute prima» = 6 sedute prima della scadenza; entrata 5 prima.
2. Azioni in circolazione: dei:EntityCommonStockSharesOutstanding di companyfacts (copia in casa dati/p22_sec, stessi dati, per 533 società; il resto scaricato ora). Solo 10-Q e 10-K, primo deposito per ogni data di copertina; noto se depositato entro il giorno del segnale.
3. «Ultimo» = la data di copertina più recente fra i depositi noti, depositata al massimo 135 giorni prima del segnale. «Circa un trimestre prima» = la data di copertina fra 50 e 135 giorni prima dell'ultima, la più vicina a 91.
4. Frazionamenti: rapporto fra le barre corrette solo per i frazionamenti e quelle grezze di Alpaca alle due date di copertina (prima del 4/1/2016 vale la prima barra; uno mancato cade nel filtro del 5%).
5. Fusioni e scorpori nel trimestre (fra la copertina di prima e il segnale): 8-K con la voce 2.01 (SEC: acquisizione o cessione conclusa; più largo di «fusioni o scorpori», include le grandi cessioni) più le operazioni societarie di Alpaca (scorpori e fusioni con azioni; prima del 2020 quasi vuote, per questo la voce 2.01).
6. Più classi: scartate le società con due simboli fra i membri dello stesso giorno. Chi dichiara le classi separate non ha il numero in companyfacts e resta fuori. Non verificabile il caso di una società con più classi che ne dichiara una sola senza etichetta.
7. Membri: lista di Wikipedia di oggi e tabella dei cambi, annullando i cambi con effetto dopo il segnale; cambi di nome scritti a mano (FLT, RE, SATS, CDAY, UA.C). Conteggio 503-505 in tutti i 36 segnali (controllo 495-510: passa).
8. Società di ogni serie: stock/ricerca/legame.py; per i nomi cambiati il legame della serie di oggi; per le comprate che il legame non ha, numero SEC scritto a mano (comune.py, A_MANO; il nome si controlla sui file SEC). FRC e SBNY non depositano alla SEC: fuori.
9. Prezzi: aste di chiusura di Alpaca (grezze) col simbolo di allora (asof); dividendi e frazionamenti nella posizione col rapporto fra barre «all» e grezze; i giorni di rettifiche_sbagliate.csv si leggono dall'asta di apertura (notte zero).
10. Candidati: membri con numero di azioni valido, senza fusioni, |variazione| <= 5% (compresa), con asta di chiusura il giorno d'entrata. Parità in ordine di simbolo. Se l'asta d'uscita manca vale l'ultima chiusura nota (si conta).
11. Quote: a ogni entrata conto/30 per titolo su ogni lato; lunghi a frazioni (come le regole, «azioni intere» solo sul corto; **non verificato** che Alpaca accetti frazioni con gli ordini «cls»: probabile di no); corti azioni intere arrotondate per difetto; quello che non si apre resta fermo. Pesi non ritoccati dentro la finestra.
12. «Sullo stesso SPY degli stessi giorni»: SPY comprato e tenuto (Yahoo, AdjClose) su tutti i giorni dal 4/1/2016 al 31/12/2024, come il conto.
13. V2: alla chiusura del terzo venerdì si chiude V1 e si apre il rovescio con il conto aggiornato (stessi nomi), chiuso alla chiusura della quinta seduta dopo.
14. Segnale rimescolato: le variazioni dei candidati del giorno permutate a caso fra loro (seme 227), 100 giri, stessa V1; «il criterio passa» = rende (guadagno composto) più dello SPY con discesa non peggiore.
15. «Serie differenza»: strategia meno SPY giorno per giorno, probabilità con lo sconto per 2 versioni (esame.py).

## Dove sta ogni costo di stock/README.md (prova.py, funzione conto)
| Costo | Come |
|---|---|
| Commissione Alpaca | 0 |
| Tassa SEC sulle vendite | 20,60 $ per milione su ogni vendita (chiusura dei lunghi, apertura dei corti), in tutto il periodo (il valore del 2026) |
| Tassa FINRA | 0,000166 $ per azione venduta, massimo 8,30 $ per ordine |
| Commissione di misura 193 (aste) | 0,0043 $ per azione per lato, acquisti e vendite |
| Scarto | 0 (aste di chiusura) |
| Prestito sul corto | 3% l'anno sul valore dei corti, giorni di calendario su 360 |
| Titoli difficili da prestare | **non c'è lo storico**: membri dell'S&P 500, si assumono tutti prestabili |
| Dividendi | dentro il rapporto «all»/grezzo: incassati dai lunghi, pagati dai corti |
| Debito oltre il 100% | 6,75% l'anno su 360, su lunghi meno conto quando positivo; il ricavato dei corti non lo riduce |
| Interesse dei contanti | contanti.py (buoni del Tesoro a 3 mesi) fuori dalle finestre; niente dentro (il conto è tutto nei lunghi) né sul ricavato dei corti |
| Margine | ogni chiusura: lunghi 25%, corti il più alto fra 5 $ a quota e 30% (sotto 5 $: fra 2,50 $ e 100%); sotto il minimo si chiude tutto quel giorno (si conta) |
