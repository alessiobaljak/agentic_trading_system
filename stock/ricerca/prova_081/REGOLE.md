# Prova 81: il carry delle valute con i fondi CurrencyShares, valute con tasso alto comprate e con tasso basso vendute (regole scritte prima del calcolo, 16 dicembre 2026)

## Perché
Chi tiene valute a tasso alto incassa la differenza di tasso e storicamente il cambio non la annulla (il premio compensa il rischio di crolli improvvisi). Chi perde: chi vende valute a tasso alto per «correggere» il cambio e chi finanzia in valute a tasso basso senza copertura. Fonti (da ricontrollare, non lette per intero): Lustig, Roussanov e Verdelhan 2011, «Common risk factors in currency markets», *Review of Financial Studies* 24(11); Menkhoff, Sarno, Schmeling e Schrimpf 2012, «Carry trades and global foreign exchange volatility», *Journal of Finance* 67(2) (il carry crolla quando la volatilità dei cambi sale: da cui la variante con filtro); Brunnermeier, Nagel e Pedersen 2008, «Carry trades and currency crashes», *NBER Macroeconomics Annual* 23; Koijen, Moskowitz, Pedersen e Vrugt 2018, «Carry», *Journal of Financial Economics* 127. I fattori pubblicati su dati vecchi spesso non reggono più (dopo il 2008 il carry delle valute ha reso poco): per questo si prova sui nostri dati.
**Cercato nel registro** (valute, carry, FXE, FXY, 61, 73, 28): la 61 e la 73 usano valute solo come **tendenza del prezzo** (nessun segnale di tasso); la 28 usa fondi per paese (azioni) e oro, non valute. Nessuna prova usa la differenza di tasso. **Famiglia nuova: «carry delle valute» (vicine: 61 e 73).**
Stima nostra: 2-4 punti l'anno oltre i contanti, probabilità 0,08; guadagno atteso circa 0,25. Posizioni tenute mesi (pochi cambi di classifica): il guadagno per operazione è grande rispetto ai costi. Ordine: seconda.

## Dati (verificati il 16 dicembre 2026, UNA richiesta ciascuno, nessun rendimento)
* Fondi (prime date Yahoo, risposta 200): FXA dollaro australiano (7/2006), FXB sterlina (7/2006), FXC dollaro canadese (7/2006), FXE euro (1/2006), FXF franco svizzero (7/2006), FXY yen (3/2007). Rendimenti aggiustati (l'interesse arriva con i dividendi). Primo mese comune **marzo 2007**.
* Tassi: FRED, tasso interbancario a 3 mesi, mensile: `IR3TIB01AUM156N`, `IR3TIB01GBM156N`, `IR3TIB01CAM156N`, `IR3TIB01EZM156N`, `IR3TIB01CHM156N`, `IR3TIB01JPM156N` (risposta 200; AUD, CAD, CHF, JPY arrivano a novembre 2026; GBP ed EUR a gennaio 2026: fuori dal periodo di sviluppo). Il valore del mese `m` si usa **solo dal secondo mese dopo** (il dato è pubblicato in ritardo); limite scritto: il dato di oggi può essere stato corretto. Contanti `DTB3`; VIX da `VIXCLS` (FRED) o Cboe.
* Limiti scritti: i fondi sono quotati a New York e il cambio è quello di chiusura americana; i tassi negativi di EUR, CHF e JPY riducono il valore del fondo (già nel prezzo); il periodo di sviluppo è corto (2007-2024) e contiene il crollo del carry del 2008.

## Segnale e tempi
Ultimo giorno di borsa del mese `t`: classifica delle 6 valute per tasso (valore noto, vedi sopra; pari merito: ordine alfabetico del simbolo). Ordine **all'apertura del primo giorno di borsa del mese dopo**; ribilancio mensile; si cambia solo ciò che la classifica cambia.

## Costi
Commissione 0,05% per lato e scarto 0,02% (0,01% su FXE); tassa SEC sulle vendite; prestito del corto 1% l'anno (accanto 0% e 3%). Si paga solo sulla parte che cambia.

## Varianti (6, tutte e sole queste)
1. **Base**: lunghe le 2 con il tasso più alto, vendute le 2 con il tasso più basso, 25% di capitale per gamba, il resto in contanti.
2. **Solo lunghe**: le 2 più alte contro contanti (tolta la parte che costa il prestito).
3. **Tre contro tre**: lunghe le 3 più alte, vendute le 3 più basse, 16,7% per gamba.
4. **Carry con filtro di rischio**: come la 1 ma tutto in contanti quando il VIX di chiusura è sopra la sua media a 252 giorni (Menkhoff e altri).
5. **Carry grande**: come la 1 solo se il tasso medio delle 2 alte supera quello delle 2 basse di almeno 2 punti, altrimenti contanti.
6. **Placebo**: come la 1 con 1.000 classifiche casuali (seme 7), 2 lunghe e 2 vendute ogni mese; la variante 1 si confronta con la distribuzione.
Perché 6: base (1), senza il lato corto (2), più larga (3), filtro dei crolli (4), solo quando il premio è grande (5), caso (6). Nessuna soglia decisa dopo.

## L'esame (oltre i contanti, contro il paniere delle 6 valute a pesi uguali)
`stock/ricerca/prova_001/esame.py` **con `contanti=contanti_giornalieri(indice)`**: Sharpe oltre i contanti, t robusto da 3, probabilità con sconto **N = 8** (6 + famiglie vicine 61 e 73; accanto, senza giudicare, N = 6 e N = tutte fino alla 79) almeno 0,80; **ogni anno solare positivo**; la variante 1 sopra il **90° percentile** dei 1.000 placebo e batte il paniere con probabilità almeno 0,80. Il giudizio principale è sul periodo comune **2009-2024** (nove anni di 2016-2024 sono pochi per un premio che crolla ogni tanto); 2007-2008 e la colonna 2016-2024 si mostrano accanto, senza giudicare (il revisore decide se contare anche il 2008).
Accanto, senza giudicare: 2018, 2020, 2021, 2022 per mese; discesa massima; cambi di classifica per anno; **guadagno lordo medio per cambio diviso per costo medio**; quota del rendimento che viene dall'interesse (dividendi) e quota dal cambio; risultato per valuta.
Il periodo chiuso (dal 1/1/2025) non si legge (`VAULT.md`).

## Cosa si consegna
`scarica.py` (Yahoo, FRED), `prova.py`, `RISULTATI.md` (max 25 righe, «cosa può sbagliare» in cima), `varianti.csv` (6 righe), `risultati/controllo_dati.md`, test: dato di tasso usato solo dal secondo mese dopo; ordine all'apertura del mese dopo; pari merito in ordine alfabetico; filtro VIX alla chiusura del giorno `t`; placebo con seme 7; costi solo sul cambiato.
