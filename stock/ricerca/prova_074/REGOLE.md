# Prova 74: valore contro crescita (durata dei flussi) secondo la direzione dei tassi reali, coppia a bassa rotazione (regole scritte prima del calcolo, 16 dicembre 2026)

## Perché
Le società «di crescita» hanno i flussi di cassa lontani nel tempo (durata lunga): quando il tasso reale a 10 anni sale il loro valore scende di più; le società «di valore» (energia, finanza, materiali, industriali) hanno flussi vicini e, se l'inflazione sale, ricavi che seguono i prezzi. **Chi perde**: chi tiene azioni di durata lunga mentre i tassi reali salgono, e chi tiene quelle di durata corta mentre scendono; il prezzo si aggiusta in mesi perché i gestori ribilanciano per stile, non per durata. Fonti (da ricontrollare, non lette per intero): Lettau e Wachter 2007, «Why is long-horizon equity less risky? A duration-based explanation of the value premium», *Journal of Finance* 62; Weber 2018, «Cash flow duration and the term structure of equity returns», *Journal of Financial Economics* 128; Gormsen e Lazarus 2023, «Duration-driven returns», *Journal of Finance* 78. **Il segnale di tempo (direzione dei tassi reali) è un'idea nostra**, non uno studio: probabilità bassa dichiarata.
**Cercato nel registro** (valore, crescita, tassi reali, durata, IWD, IWF, settori, 11, 65): la 11 è la tendenza dei prezzi fra settori, la 65 fondi di fattore (bassa contro alta volatilità, tendenza dei fattori); **nessuna prova usa i tassi reali (FRED DFII10) né coppia valore-crescita decisa da un dato macro**. Dato mai usato nella ricerca. Famiglia nuova **«durata delle azioni e tassi reali»**; N = 6 + 2 (famiglie vicine 11 e 65, una ciascuna) = **8**, da confermare con `asticella`.
**Guadagna quando la borsa scende?** In parte: nel 2022 i tassi reali salgono da −1,0% a +1,6% (crescita contro valore: il segnale è già lungo valore dall'inizio se i 63 giorni precedenti salivano); nel 2020 i tassi reali scendono (lungo crescita: il periodo dove il valore perde); nel 2021 i tassi reali sono piatti e il segnale oscilla (rischio di molti cambi: per questo la soglia sotto). Il 2018 è il rischio vero (tassi su, crescita avanti). Valutato dalla prova, non prima.
Stima nostra: 3-5 punti l'anno oltre i contanti, probabilità 0,12; guadagno atteso circa 0,5 (non è una misura).

## Dato (verificato il 16 dicembre 2026, una richiesta per serie, nessun rendimento calcolato)
Yahoo («Mozilla/5.0»), giornaliero, 3 gennaio 2007 - 30 dicembre 2024, risposta 200, 4.529 righe, prezzi aggiustati: IWD (Russell 1000 Valore), IWF (Russell 1000 Crescita), XLE (energia), XLF (finanza), XLB (materiali), XLI (industriali), XLK (tecnologia), XLY (consumi discrezionali), XLV (salute), XLU (servizi di pubblica utilità). FRED (curl, 2006-2024, risposta 200): `DFII10` (tasso reale a 10 anni, 4.956 righe), `DGS10` (nominale a 10 anni, 4.956), `T10YIE` (inflazione attesa, 4.956), `DFF`, `DTB3`. SPY da `dati/SPY.csv`. Nessun dato dal 2025. I valori FRED di un giorno escono la sera o il giorno dopo: **la decisione usa il valore del giorno di borsa prima** (come `contanti.py`). Simboli riusati: tutti fondi con la stessa serie dal 2007, nessuno riusato.

## Segnale (ultimo giorno di borsa di ogni mese `t`; ordine all'apertura di `t+1`)
`d(L)` = variazione del tasso reale `DFII10` (valore del giorno prima) su `L` giorni di borsa, in punti percentuali. Segno `g = +1` se `d > +0,10`, `g = −1` se `d < −0,10`, altrimenti **resta la posizione del mese prima** (isteresi: pochi cambi, tenuta lunga).
`g = +1` (tassi reali in salita): **lungo il lato di durata corta, corto quello di durata lunga**; `g = −1`: il contrario. Lato di durata corta = IWD (varianti 1, 2, 4, 5, 6) oppure XLE, XLF, XLB, XLI a pesi uguali (variante 3); lato di durata lunga = IWF oppure XLK, XLY, XLV, XLU a pesi uguali (composizione fissata ora).
Dimensione: lungo il 70% del capitale; il corto vale `β × 70%` con `β` = coefficiente dei rendimenti giornalieri del lato lungo sul lato corto negli ultimi 252 giorni fino a `t`, limitato a [0,5; 1,5] (neutro al mercato), ricalcolato ogni lunedì (cambia solo il lato corto se la differenza supera 0,05). Lordo massimo 0,70 × 2,5 = 1,75 (dentro il margine 2,0). Il resto in contanti a DTB3.

## Costi
Commissione 0,05% per lato; scarto 0,02% per lato (fondi molto scambiati); prestito titoli sul corto 0,3% l'anno, nessun interesse sul ricavato, dividendi pagati; SEC 20,60 $ per milione venduto. Accanto, senza giudicare: scarto 0,05%.

## Varianti (6, tutte e sole queste)
1. **Base**: IWD contro IWF, `L` = 63 giorni, soglia 0,10, isteresi, ±.
2. **Media di tre orizzonti**: `g` = media dei segni a 21, 63 e 126 giorni (quota della coppia = media, da −1 a +1), come la 1.
3. **Settori**: durata corta (XLE, XLF, XLB, XLI) contro durata lunga (XLK, XLY, XLV, XLU), `L` = 63, come la 1.
4. **Solo tassi in salita**: come la 1 ma la coppia solo con `g = +1` (nei tassi in discesa contanti): dove nasce il guadagno.
5. **Tasso nominale al posto del reale**: come la 1 con `DGS10`: separa i tassi reali dalla direzione dei tassi qualsiasi.
6. **Controllo «tenere lo stesso titolo»**: IWD contro IWF sempre nello stesso senso (lungo valore, corto crescita), stessa dimensione: il premio del valore senza segnale (se la 1 non lo batte, il segnale non serve).
Perché 6: base (1), orizzonti (2), universo (3), lato (4), reale contro nominale (5), controllo (6). Nessuna soglia decisa dopo.

## L'esame (2016-2024, oltre i contanti)
`stock/ricerca/prova_001/esame.py` **con `contanti=contanti_giornalieri(indice)`**: la coppia da sola (un'altra strategia, **non** SPY + coppia) contro lo SPY e contro i contanti: Sharpe oltre i contanti almeno 0,80 di probabilità con sconto **N = 8** (accanto, senza giudicare, N = 6 e N = 75), t robusto da 3, ogni anno solare positivo (conto oltre i contanti) **oppure** negativo solo se la coppia perde meno del controllo 6 in quell'anno, batte il controllo 6 con probabilità almeno 0,80. Una coppia non è lo SPY: il confronto con lo SPY serve a dire se vale la pena nel conto; si scrive anche la miscela 80% SPY + 20% coppia (accanto, senza giudicare).
Accanto, senza giudicare: **2018, 2020, 2021, 2022** (mese per mese nel 2022), numero di cambi di lato l'anno e tenuta media, guadagno medio per cambio, correlazione con lo SPY e con il rendimento di IEF, risultato con scarto 0,05%, colonna 2008-2015.
Il periodo chiuso (dal 1/1/2025) non si legge (`VAULT.md`).

## Cosa si consegna
`scarica.py` (Yahoo 10 fondi, FRED 5 serie), `prova.py`, `RISULTATI.md` (al massimo 25 righe), `varianti.csv` (6 righe), `risultati/cambi.csv` (data, lato, valore del tasso), test: il valore FRED è quello del giorno prima; ordine all'apertura del giorno dopo; isteresi (nessun cambio fra −0,10 e +0,10); il corto è `β × 70%` con `β` limitato; il controllo 6 non usa il segnale; il corto paga prestito titoli e dividendi.

## Nota della sessione principale (16 dicembre 2026, prima del calcolo)
Decide l'esame comune (`prova_001/esame.py` con `contanti=`), compresa la regola «ogni anno positivo» di REGOLE_COMUNI.md. Ogni lettura
più larga scritta sopra sugli anni negativi (per esempio «ammessi se si perde meno dello SPY o del controllo») si calcola e si scrive
accanto, ma non decide l'esito finché il proprietario non la approva.
