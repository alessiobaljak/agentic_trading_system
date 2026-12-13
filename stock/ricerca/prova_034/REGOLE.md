# Prova 34: la volatilità implicita come segnale sullo SPY (regole scritte prima del calcolo, 13 dicembre 2026)

## Perché
Idea da **video e da studio**. Video trovati il 13 dicembre 2026 (`stock/fonti/video_youtube.md`): «The VIX Term Structure: What Contango Quietly Pays and When
It Breaks» (`youtube.com/watch?v=s3tah_THQbU`), «Using the VVIX to Trade SPY» (`watch?v=HTdcYmznr44`): spiegano la struttura a termine ma senza regole misurate
(il risultato delle ricerche dice lo stesso); le regole qui sotto sono nostre e vengono dagli studi: Bollerslev, Tauchen e Zhou 2009, «Expected Stock Returns and
Variance Risk Premia», Review of Financial Studies 22(11) (la differenza fra varianza implicita e realizzata prevede i rendimenti dello SPY a 1-6 mesi); Bekaert e Hoerova
2014, «The VIX, the variance premium and stock market volatility», Journal of Econometrics 183; Simon e Campasano 2014, «The VIX Futures Basis: Evidence and Trading
Strategies», Journal of Derivatives 21(3) (da ricontrollare gli estremi). Per i picchi di paura: Connors e Alvarez (libri 2008-2009, regola del VIX sopra la sua media; da ricontrollare).
Ragione economica: chi compra assicurazione sul mercato (opzioni sullo SPY) paga un premio che sale quando la paura è alta; chi tiene lo SPY quando il premio è
alto è pagato per portare il rischio. **Cercato nel registro** («VIX», «volatilità implicita», «struttura a termine»): nessuna riga; la prova 28 ha provato la «volatilità gestita»
(peso in base alla volatilità realizzata), non quella implicita; dato mai usato nell'area.

## Dati
Yahoo (le stesse chiamate di `dati_comuni.giornalieri_yahoo`): `^VIX`, `^VIX3M`, `^VVIX` (risposta 200 il 13 dicembre 2026; ^VIX3M comincia nel 2007: **da controllare**
prima del calcolo la data d'inizio e i buchi, scritti in `risultati/controllo_dati.md`), SPY da `dati/SPY.csv` (1993-2024). Chiamate: 3, una per indice.
`^VVIX` si scarica ma **non entra** in nessuna variante (serve solo come controllo di dato); niente varianti con il VVIX in questa prova.

## Operatività (stessa convenzione delle prove 28 e 17)
Segnale con le chiusure del giorno t (VIX e SPY chiudono entrambi alle 16:00-16:15 ora di New York: si usa solo la chiusura dello SPY e quella dell'indice di t); ordine
sullo SPY alla **chiusura di t+1**. Posizione: +100% SPY (segnale acceso), 0 (fuori) oppure −100% (corto) secondo la variante; capitale fuori senza interesse (stima prudente,
dichiarata: il rendimento del denaro in cassa non è contato). Costi: 0,01% per lato (come la prova 28), tassa SEC sulle vendite, prestito 0,3% l'anno sullo SPY venduto.
Nessuna leva.

## Segnali
* **A struttura a termine**: S(t) = VIX(t) / VIX3M(t). Acceso se S < soglia, soglia ∈ {0,90; 0,95; 1,00}; spento: fuori oppure corto. 6 varianti.
* **B premio per la varianza**: PV(t) = VIX(t)² − (deviazione standard dei rendimenti giornalieri dello SPY su R giorni × √252 × 100)², R ∈ {10, 21}. Acceso se PV > 0
  oppure se PV > mediana dei 252 giorni precedenti (solo passato); spento: fuori oppure corto. 8 varianti.
* **C picco di paura**: acceso per T giorni se VIX(t) / media del VIX su 10 giorni (compresa t) − 1 ≥ X e lo SPY chiude sopra la media di 200 giorni; X ∈ {0,10; 0,15}, T ∈ {1, 5}.
  Nessuna sovrapposizione: un segnale nuovo durante la tenuta riavvia T. 4 varianti.
Totale **18 varianti** in 3 famiglie (`griglia.py`). Nessun'altra scelta.

## Periodo
Dal 2 gennaio 2008 al 31 dicembre 2024 (VIX3M esiste dal 2007; la 2008 è una crisi vera, gli anni sono 17). Il 2025-2026 non si guarda. Stesso periodo per tutte, anche se
il dato di una variante comincia prima.

## L'esame
Come la prova 18 e la 28: `prova_001/esame.py` (battere lo SPY con probabilità almeno 0,80) con lo sconto **N = 18** in 3 famiglie (dispersione V delle 18). Qui le varianti
«lungo o fuori» e «picco di paura» hanno beta verso lo SPY fra 0 e 1, quindi **non** si chiede il beta fra −0,3 e +0,3. Una variante è **candidata** solo se: passa con lo sconto;
**ogni anno** del 2008-2024 ha rendimento netto della strategia positivo (la regola più severa; la differenza dallo SPY si scrive accanto); t robusto almeno 3; il **drawdown massimo
è minore di quello dello SPY** sugli stessi anni. Accanto: giorni in cui la posizione è accesa, Sharpe senza costi, correlazione con lo SPY, e per A e B quante volte cambia posizione all'anno.
Candidate → backtest-auditor → periodo chiuso (`stock/VAULT.md`), una volta sola.

## Cosa si consegna
`griglia.py`, `scarica.py` (3 indici), `prova.py`, `RISULTATI.md` con tabella delle 18 varianti, candidate e distribuzione degli Sharpe.
