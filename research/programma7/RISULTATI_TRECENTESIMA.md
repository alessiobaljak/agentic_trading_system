# Prova 300: il flusso degli ordini a pronti fra le monete, a settimana. Risultati

Calcolo del 24 dicembre 2026, solo periodo di sviluppo (4 gennaio 2021 - 29 dicembre 2024, 208 settimane).

### Riepilogo
**Verdetto secondo le regole: no, per tutta la prova, compagne comprese.** Nessuna delle due varianti è promettente.
* Motivo economico **non passato**: FP-A (flusso a pronti) rende in media +0,04% a settimana, il controllo col flusso del perpetuo +0,90%.
* Controllo sul residuo **non passato**: lordo medio -0,032% a settimana.
* A caso non passato da nessuna delle due; esame non passato da nessuna delle due.

### La prova come è scritta (citata) e scala di tempo
Scala: decisione il lunedì alle 00:00, tenuta una settimana; conto con candele a 1 ora per lo stop. Regole in `TRECENTESIMA.md` (3009ef2), chiusure in 1fa4ed6.

> ## 3. Segnale (noto alla chiusura della domenica)
> * f = ln(somma degli acquisti aggressivi in USDT dei 7 giorni) - ln(somma di volume meno acquisti aggressivi, stessi giorni); almeno 6 giorni con volume.
> * S = f / deviazione standard degli ultimi 30 valori settimanali di f, quello di oggi compreso (almeno 20). Nessuna media tolta, come nello studio.
> 
> ## 4. Esecuzione e costi
> Lunedì all'apertura (00:00 UTC), sui **perpetui**, pesi uguali dentro il lato, tenuta una settimana. Motore, stop di conto, costi e funding vero come nelle prove 296-297: 0,05% a mercato per lato,
> scarto 0,01% su BTC, ETH e SOL e 0,02% sulle altre. Sensibilità senza verdetto: scarto 0,10%.
> 
> ## 5. Varianti (2, nessuna scelta)
> * **FP-A**: comprato il quinto con S più alto, venduto il quinto più basso; 300% (150% per lato).
> * **FP-B**: solo il quinto più alto, comprato, **100%** del conto, senza vendite (è quella per i rialzi; da sola ci si aspetta che perda nel 2022: si giudica soprattutto come compagna).
> 
> ## 6. Controlli (scritti prima)
> * **Cancello 0** (prima dei rendimenti): almeno 60 monete con il segnale in almeno il 90% delle settimane dal luglio 2021; non è F5 (quota di monete in comune con F5 **sullo stesso lato** al massimo 0,40 e
>   correlazione per rango media con il segnale di F5 entro ±0,5); non è la prova 9 con un altro nome (correlazione per rango media con la quota degli acquisti aggressivi del perpetuo dei 7 giorni sotto 0,7);
>   non è il rendimento della settimana (correlazione per rango con il rendimento dei 7 giorni sotto 0,6). Se una fallisce: «inconcludente», si scrive quale.
> * **Il motivo economico** (decide): la stessa regola di FP-A calcolata col flusso del **perpetuo** (stesse monete, stessa formula) è il controllo, mai scambiato. FP-A deve avere rendimento medio settimanale
>   più alto del controllo. Se no, il «compratore a pronti» non aggiunge niente e il verdetto è no.
> * **Oltre il rendimento**: si rifà l'ordinamento sul residuo di S dopo la regressione fra monete, settimana per settimana, sul rendimento degli stessi 7 giorni (come il flusso «ortogonale» dello studio):
>   il lordo di FP-A deve restare positivo. Decide.
> * **A caso**: S mescolato fra le monete dentro ogni settimana, 500 volte (seme 300); il netto di FP-A e l'eccesso di FP-B sul paniere a pesi uguali delle stesse monete devono superare il 95° percentile (ognuno per la sua variante).
> 
> ## 7. Esame e lettura
> 1. **Da sola**: `asticella.esame(nuove, candidate)["candidate"][nome]["in_vigore"]`, ogni anno positivo, t robusto da 3, più i controlli che decidono del punto 6.
> 2. **Come compagna** (15 dicembre, criteri della prova 224 senza modifiche): 80% base e 20% variante, ribilanciato ogni lunedì, contro la base da sola e la base + 20% Bitcoin, base F5 e F5 con la tendenza;
>    rimescolamento delle settimane. I controlli del punto 6 devono passare comunque.
> 
> Si riportano: per anno e per lato, monete per lato, giro e spese, funding, correlazione con F5, F5 con la tendenza, K2 e Bitcoin, settimane con il Bitcoin oltre +5% e sotto -5%, senza le 5 settimane migliori, discesa.

> ## Chiuso prima del calcolo (sessione principale, 24 dicembre 2026, 09:00 UTC; verifica in `verifica_trecentesima.md`)
> Tutte le scelte della verifica sono accettate prima di vedere qualunque rendimento. Le due domande aperte:
> 1. **«Almeno 60 monete in almeno il 90% delle settimane»** conta le **settimane** con almeno 60 monete: l'universo cambia ogni lunedì, quindi il senso è avere abbastanza monete per fare i quinti. Così il cancello
>    passa (tutte le settimane dal luglio 2021). Da dichiarare: la lettura si è chiusa dopo aver visto i due conteggi (con l'altra, moneta per moneta, sarebbero 33 e la prova finirebbe «inconcludente»); nessun rendimento era visto.
> 2. **Spese a mercato** (0,05% per lato) per le due varianti e per il controllo, come scritto nelle regole; la base F5 resta con le sue spese.
> 
> Scritto prima perché conta nella lettura: il segnale somiglia poco a quello di F5 (+0,11 per rango, 32% delle monete sullo stesso lato) e poco al flusso del perpetuo (+0,27), quindi è davvero un dato diverso.
> Se il motivo economico o il controllo sul residuo non passano, il verdetto è no per tutta la prova, compagne comprese.

### Implementazione (file, commit)
* `research/programma7/trecentesima.py` (calcolo) e `trecentesima_cancello0.py` (scarico dei mesi a pronti fino al 2024, segnale, cancello 0). HEAD al momento del calcolo: 8ca0d76; `trecentesima.py` non è committato.
* Motore: `periodi_F5` della 257 e `simula` della 275, come nelle 296-297, non modificati; spese sostituite con quelle a mercato. Esame `asticella.esame`; compagne con la funzione della 295.
* Seme 300, 500 estrazioni. Tempo del calcolo: circa 5 minuti.
* Risultati in `risultati_trecentesima/`: `risultati.json`, `esame.json`, `cancello0.json`, `settimane_FP-*.csv.gz` (colonne `settimana`, `netto`: **queste sono le serie per il mazzo**), `giorni_FP-*.csv.gz`, `conto_senza_stop_FP-*.csv.gz`.

### Varianti provate
2 (FP-A e FP-B), registro `research/trials/trecentesima.csv`. Il registro ha 4 righe: le prime due, con esito «errore», sono del primo avvio, fermato dal controllo del motore prima di calcolare qualunque numero della prova (vedi Anomalie). Il controllo col perpetuo, il residuo, le estrazioni e la sensibilità non sono varianti.

### Risultati
| misura | FP-A (300%, comprato e venduto) | FP-B (100%, solo comprato) |
|---|---|---|
| settimane | 208 | 208 |
| rendimento composto 2021-2024 | -43,6% | +45,3% |
| rendimento medio settimanale | +0,06% | +0,94% |
| Sharpe (52 settimane) | 0,06 | 0,55 |
| Sharpe (365 giorni) | 0,06 | 0,53 |
| discesa più grande (chiusure orarie) | -84,5% | -83,2% |
| 2021, composto | -52,1% | +207,1% |
| 2022, composto | -21,2% | -74,1% |
| 2023, composto | -4,6% | +92,5% |
| 2024, composto | +56,6% | -5,0% |
| 2021, media per 52 (quella dell'esame) | -42,8% | +178,3% |
| 2022, media per 52 (quella dell'esame) | +2,0% | -102,1% |
| 2023, media per 52 (quella dell'esame) | -0,7% | +85,6% |
| 2024, media per 52 (quella dell'esame) | +54,8% | +33,8% |
| t robusto (serve 3) | 0,11 | 1,09 |
| probabilità che non sia fortuna (serve 0,80) | 0,002 | 0,017 |
| a caso: percentile del vero (serve sopra 95) | 68,4 | 57,2 |
| stop di conto scattati | 7 | 15 |
| giorni fermi | 40 | 73 |
| monete comprate / vendute in media | 17,9 / 17,9 | 17,9 / 0,0 |
| giro medio a settimana (volte il conto) | 4,02 | 1,28 |
| spese l'anno (motore, con stop) | +14,5% | +4,7% |
| spese l'anno (senza stop) | +14,6% | +4,7% |
| funding l'anno (senza stop; positivo = pagato) | -6,4% | +9,1% |
| scarto 0,10% (senza verdetto): composto / Sharpe | -71,2% / -0,23 | +4,5% / 0,45 |
| senza le 5 settimane migliori: composto / Sharpe | -77,2% / -0,42 | -68,0% / 0,06 |
| correlazione con F5 / F5 con tendenza | -0,05 / 0,16 | -0,19 / -0,14 |
| correlazione con K2 / Bitcoin | 0,17 / 0,06 | -0,24 / 0,79 |
| Bitcoin oltre +5% (52 settimane): media | -0,46% | +12,87% |
| Bitcoin sotto -5% (40 settimane): media | -0,74% | -13,80% |

Per lato e per anno, conto settimanale senza stop (somme dei rendimenti settimanali, non composte):

| anno | FP-A lato comprato | FP-A lato venduto | FP-A spese | FP-A netto | FP-B netto |
|---|---|---|---|---|---|
| 2021 | +234,8% | -343,5% | +15,1% | -115,0% | +154,8% |
| 2022 | -153,6% | +200,1% | +13,7% | +40,8% | -104,3% |
| 2023 | +134,4% | -123,4% | +14,3% | +4,9% | +87,7% |
| 2024 | +96,8% | -35,7% | +15,1% | +54,8% | +62,7% |

Date degli stop:
* FP-A: 2021-01-09, 2021-04-28, 2021-05-16, 2021-07-06, 2021-09-15, 2022-06-07, 2023-04-30
* FP-B: 2021-02-28, 2021-04-23, 2021-05-19, 2021-06-21, 2021-12-04, 2022-01-21, 2022-04-30, 2022-05-11, 2022-06-13, 2022-11-09, 2023-05-11, 2024-04-13, 2024-07-04, 2024-08-05, 2024-12-20

**Controllo col perpetuo (mai scambiato), sulle monete con tutti e due i flussi**: composto -46,4% contro +185,0%; Sharpe 0,04 contro 0,74; lordo medio a settimana senza stop +0,06% contro +1,01%.
Per anno (pronti / perpetuo): 2021: -52,1% / +67,7%; 2022: -25,1% / +23,4%; 2023: -4,6% / +56,9%; 2024: +56,6% / -12,2%.

**Residuo**: netto medio a settimana -0,23%; la pendenza di S sul rendimento dei 7 giorni è positiva nel 88,9% delle settimane.

**Compagne** (criteri della prova 224; i controlli del punto 6 non passano, quindi nessuna conta):

| variante e base | Sharpe miscela / base / base+Bitcoin | discesa miscela / base / base+Bitcoin | guadagno di Sharpe / soglia del caso | cinque criteri |
|---|---|---|---|---|
| FP-A su F5 | 2,00 / 2,04 / 2,20 | -26,9% / -40,5% / -26,1% | -0,04 / 0,01 | falliti: 1, 4, 5 |
| FP-A su F5 con la tendenza | 2,07 / 2,19 / 2,32 | -32,4% / -33,7% / -21,8% | -0,12 / 0,02 | falliti: 1, 4, 5 |
| FP-B su F5 | 2,25 / 2,04 / 2,20 | -24,9% / -40,5% / -26,1% | 0,21 / 0,14 | tutti passati |
| FP-B su F5 con la tendenza | 2,35 / 2,19 / 2,32 | -23,0% / -33,7% / -21,8% | 0,16 / 0,13 | falliti: 4 |

I numeri dei criteri: 1 Sharpe almeno +0,10, 2 discesa, 3 anni negativi, 4 meglio della base con 20% Bitcoin, 5 contro il rimescolamento delle settimane. FP-B accanto a F5 li passa tutti e cinque, ma non passa l'estrazione a caso fra monete (percentile 57,2) né i due controlli che decidono; il composto della miscela (+2250%) è più basso di quello di F5 da sola (+2821%).

### Variante migliore e sua sensibilità alle varianti vicine
FP-B per rendimento e Sharpe, ma è quasi il mercato: correlazione 0,79 con Bitcoin, discesa -83,2%, eccesso sul paniere delle stesse monete -0,05% a settimana. Senza le 5 settimane migliori è -68,0%. Con scarto 0,10% passa da +45,3% a +4,5%. Non ci sono varianti vicine dichiarate.

### Anomalie e possibili errori di motore o dati
1. **La base F5 salvata non si riproduce più al centesimo.** Il 24 dicembre alle 07:25 sono stati scaricati 272 file orari che mancavano (17 monete, mesi 2021-2024). Con i file di oggi il conto di F5 differisce fino a +5,0% in un giorno e -0,08% alla fine; escludendo quei file torna identico (differenza 2e-16, controllato a parte). Prima mancavano le candele di 77 monete-settimana (0,54% del peso), ora di nessuna. Non è un errore del motore. La prova usa i dati completi; le compagne usano la base F5 salvata, come scritto nella verifica. Il primo avvio si è fermato su questo controllo; ho cambiato la soglia del controllo (da identità a differenza finale sotto 0,2%) prima di vedere qualunque numero della prova.
2. La media per 52 di un anno e il composto possono avere segno diverso (FP-A 2022: +2,0% contro -21,2%). L'esito non cambia.
3. Cancello 0: la lettura delle 60 monete è stata chiusa dopo aver visto i due conteggi (dichiarato nelle regole). Flusso del perpetuo mancante in 53 monete-settimana.

### Varianti non previste che proporrei (non eseguite)
Nessuna. Il controllo col perpetuo non è una variante e non va adottato da qui: il verso era già stato visto (prova 9).

### Domande aperte
Nessuna.

### Letture delle regole che ho scelto
Le 18 scelte di `verifica_trecentesima.md`, accettate nel commit 1fa4ed6 prima del calcolo. In più, scelte scrivendo il programma: le spese a mercato alla riapertura dopo lo stop si contano sulla somma dei pesi per il costo di ogni moneta; «per lato» si riporta dal conto settimanale senza stop (il motore con stop non separa i lati); la correlazione con K2 usa la sua serie salvata tagliata alle stesse 208 settimane.
