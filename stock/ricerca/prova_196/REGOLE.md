# Prova 196: un modello ad alberi che ordina i 1.500 titoli per il mese dopo, con tutte le informazioni insieme (4 versioni)
Regole scritte il 26/12/2026 (cercatore di idee, su idea della sessione), prima di ogni calcolo. Nessun rendimento guardato.

## Idea e fonti
Prezzi, conti, amministratori e vendite allo scoperto da soli non sono bastati; un modello ad alberi può usare gli incroci (per esempio: forte salita **e** conti cattivi).
* Gu, Kelly e Xiu, «Empirical Asset Pricing via Machine Learning», *RFS* 2020, https://doi.org/10.1093/rfs/hhaa009.
* Contro: Avramov, Cheng e Metzker, *Management Science* 2023, https://doi.org/10.1287/mnsc.2022.4449 (riassunto: senza i titoli minuscoli e in crisi il guadagno si riduce molto, le spese lo riducono ancora; la parte comprata dei modelli profondi resta positiva). Blitz, Hanauer, Hoogteijling e Howard, *Journal of Financial Data Science* 2023, https://www.robeco.com/en-uk/insights/2023/07/the-term-structure-of-machine-learning-alpha (dopo il 2004 il guadagno netto a un mese è vicino a zero; aiuta la regola «compra in alto, tieni finché non scende molto»).

**Chi paga**: chi guarda un'informazione alla volta. **Dubbio dichiarato e forte**: sui titoli scambiati e dopo il 2016 le nostre prove 22, 29, 46, 47, 51, 128 e 181 non hanno trovato nulla con gli ingredienti separati o coi soli prezzi.
**Ripetizioni**: la 29 combinava 37 segnali di solo prezzo, 500 titoli, neutrale per settore; la 181 usava il modello della notte a 5 giorni; le mensili della 187 usavano i testi. Mai provato: un modello a un mese, 1.500 titoli, con conti, amministratori e scoperto insieme, solo comprati.

## Dati (tutti al loro giorno; niente dopo il 31/12/2024)
* Universo: i 1.500 di ogni giorno (tavole `p176_500_sviluppo` e `p176_sviluppo`, uscite comprese), prezzo almeno 5 $; simbolo e codice SEC come nella 184. Prezzi Alpaca con dividendi e frazionamenti, `rettifiche.correggi()`; dal 2016.
* **Prezzi** (fino alla chiusura di g−1): rendimenti a 5, 21, 63, 126 sedute e 252−21; oscillazione a 21 e 252; beta a 252; giorno migliore delle ultime 21; distanza dal massimo a 252; scambi mediani a 21; prezzo; notte e giorno a 252 (già nelle tavole).
* **Conti** (Financial Statement Data Sets della SEC, gli stessi file della 195; i testi di `estrai_voci.py` non hanno numeri): utili/valore di borsa, patrimonio/valore di borsa, utile lordo/attività, utile/patrimonio, (utile − cassa dall'attività)/attività, crescita delle attività e delle azioni in 12 mesi, utile del trimestre meno quello di un anno prima diviso le attività, giorni dall'ultimo bilancio. Valore di borsa = azioni medie diluite dell'ultimo trimestre × prezzo grezzo di g−1 (frazionamenti successivi al trimestre applicati).
* **Amministratori**: numero di persone diverse che hanno comprato e venduto in 90 giorni, per data di deposito (dati di `prova_128/dati`; se non bastano, gli «Insider Transactions Data Sets» trimestrali della SEC). I file `form345` in casa hanno solo data, società e simbolo.
* **Scoperto**: quota di volume venduto allo scoperto FINRA, media a 5 e 21 sedute (`dati/p184/finra`, da agosto 2018; prima vuoto).
* Copertura: almeno 70% delle righe con i conti, in ogni anno 2017-2024. Sotto, ci si ferma.

## Modello
Stessa libreria e stessi parametri del modello della 176, **senza tarature**, media di 5 semi. Bersaglio: posto in classifica (fra i titoli di quel giorno) del rendimento dalla chiusura di g alla chiusura di 21 sedute dopo. Esempi: un giorno ogni 5 sedute. Allenato su tutto il passato, rifatto ogni 1° gennaio; entrano solo esempi il cui bersaglio è finito prima dell'anno giudicato.
**Giudizio 2020-2024** (60 mesi); per il 2020 ci sono solo 2017-2019 (circa 36 mesi): è il limite principale.

## Versioni: 4
Decisione all'ultima seduta di ogni mese, ordine vicino alla chiusura, pesi uguali.
* **V0 fissata**: 50% SPY + 50% in 100 titoli: entrano dai primi per punteggio, restano finché stanno fra i primi 200.
* V1: come V0 con 50 titoli (uscita oltre il 100°).
* V2: 100% nei 100 titoli, senza SPY.
* V3: come V0, modello con i soli prezzi (dice se gli altri dati aggiungono qualcosa).

## Spese
Commissione 0, tassa SEC 0,00206% sulle vendite; per lato 0,02% sulle 100 più scambiate, 0,05% sulle altre, 0,01% sullo SPY. Accanto: 0,15% sui titoli. Niente debito né corti; titolo uscito dalla borsa venduto all'ultimo prezzo disponibile. Partenza 10.000 $, frazioni di quota.

## Controlli prima dei rendimenti (se uno fallisce ci si ferma)
1. 50 righe a caso: ogni dato rifatto a mano dalle fonti, con date tutte precedenti alla decisione.
2. Valore di borsa di 30 società note a fine 2019 entro il 10% da quello pubblicato nei bilanci.
3. Copertura per anno; nessuna riga dal 2025.

## Esame e lettura, scritti prima (2020-2024)
`esame(x, confronto=..., contanti=contanti_giornalieri(x.index), sharpe_versioni=[V0, V1, V2, V3], n_versioni=4)` (`ricerca/prova_001/esame.py`), contro lo SPY e contro la **base** (50% SPY + 50% tutto l'universo a pesi uguali). La **V0** passa solo se valgono tutte:
1. criterio del proprietario: più dello SPY degli stessi giorni con discesa peggiore non superiore;
2. sopra lo SPY in almeno 4 anni su 5, e il rendimento in più resta positivo anche senza il 2020;
3. probabilità di battere lo SPY con lo sconto almeno 0,80, **due numeri** (Sharpe sopra quello dello SPY; serie differenza);
4. almeno 2 punti l'anno sopra la base;
5. con 0,15% per lato batte ancora lo SPY.

**Segnale rimescolato** (200 giri, seme 196): i punteggi si scambiano a caso fra i titoli dello stesso giorno, stessa regola di entrata e uscita. La lettura 1-5 deve passare al massimo 10 volte e la V0 deve superare il 95° centile.
Si riportano: correlazione per rango del punteggio col rendimento del mese dopo per anno, peso dei dati nel modello, cambi di titoli al mese, quanta parte del guadagno viene dai 500 grandi. V1-V3 non sostituiscono la V0.

## Periodo chiuso
Una volta sola, dopo il PASS scritto di backtest-auditor, per la V0 senza cambiamenti. **Non è pulito**: il 2025-2026 di prezzi, conti, scoperto e segnali pubblicati è già stato letto da molte prove (22, 29, 46, 51, 176).

## Stima (non misura)
+3 punti l'anno sopra lo SPY se riesce; probabilità di passare **0,08**. Tempo di macchina: qualche ora, soprattutto per i conti.

## Precisazioni della sessione principale (26/12/2026, prima di ogni calcolo)
* **Può partire anche se il 2025-2026 non è pulito**: una promozione avrebbe comunque bisogno del revisore e poi del paper in avanti; il 2025-2026 sarebbe solo un controllo in più.
* I numeri dei bilanci sono già estratti in `ricerca/dati/conti/AAAAqN.parquet` da `ricerca/scarica_conti.py`: si usano quelli. Dove una voce manca, il dato resta vuoto (il modello lo sa trattare); la copertura del 70% si misura su utili, patrimonio e attività.
* Utile lordo: `GrossProfit`; se manca, ricavi meno costo del venduto; se manca anche quello, vuoto.
* **Amministratori**: si usano gli «Insider Transactions Data Sets» della SEC (https://www.sec.gov/files/structureddata/data/insider-transactions-data-sets/AAAAqN_form345.zip, risponde), uno alla volta e poi cancellato, dal 2016q3 al 2024q4: solo operazioni con codice P (acquisto) e S (vendita) su azioni, per data di deposito; il deposito vale dalla seduta dopo.
* Le tavole dei 1.500 cominciano il 1/4/2016 (500 grandi) e il 3/1/2017 (1.000 medi): gli esempi partono da lì. Dove servono 252 sedute di prezzi che Alpaca non ha, il dato resta vuoto.
* Titoli senza 21 sedute future nel periodo di allenamento perché usciti dalla borsa: il bersaglio usa l'ultimo prezzo disponibile (non si scartano).
* Parametri del modello: quelli di `prova_176/insieme.py` (200 giri, passo 0,03, 15 foglie, almeno 2.000 esempi per foglia, `early_stopping=False`), semi 1-5; se gli esempi di un anno sono meno di 200.000, `min_samples_leaf` resta 2.000: nessuna taratura.
* V0 a fine mese: si vende chi esce dai primi 200, si comprano i migliori non ancora in mano fino a 100 titoli; la metà in titoli e la metà in SPY si riportano a 50 e 50 una volta al mese, i titoli tenuti non si ripesano fra loro.
* Il giorno della decisione usa solo dati fino alla chiusura della seduta prima; il prezzo di esecuzione è la chiusura del giorno, lo stesso per i titoli e per lo SPY.
