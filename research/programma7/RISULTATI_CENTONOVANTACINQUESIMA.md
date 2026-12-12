# Risultati della prova 195: il ritardo di prezzo fra le monete, a settimana come F5

### Riepilogo
Cancello 0 superato per A e B. Le due varianti perdono: composto -53% (A) e -50% (B) in 182 settimane, Sharpe -0,65 e -0,68, discesa più grande -65% e -64%. Esame in vigore: NON PROMETTENTE (netto non positivo, tre anni su quattro negativi, t robusto -1,20 e -1,24). **Promettente: no.** Non si giudica la credibilità.

### La prova come è scritta (citata) e scala di tempo
Regole: `CENTONOVANTACINQUESIMA.md` (commit d374ad7). «Finestra: gli ultimi 180 giorni chiusi; la moneta entra con almeno 150 giorni validi. [...] **A, D1**: 1 − R²(ristretta)/R²(piena). Long il 20% con D1 più alto, short il 20% più basso. **B, D3**: Σ n·|t(bn)| / (|t(b0)| + Σ n·|t(bn)|). [...] Pesi e costruzione: come F5 [...] ordini limite come la 56, motore della 174, funding vero, costi confermati.»
Scala di tempo: settimanale (lunedì a lunedì), ordini limite con candele a 1 ora. Periodo: primo lunedì 2021-07-05, ultimo lunedì 2024-12-23 (settimana finita il 29 dicembre 2024); 182 settimane. Nessun dato dal 1° gennaio 2025 usato.

### Implementazione (file, commit)
`research/programma7/centonovantacinquesima.py` (funzioni di calcolo prese dalla 189; motore `terza.conto`, `cinquantaseiesima.spese_a_limite`). Commit del codice: non committato (richiesta del brief); commit del repository alla corsa: quello scritto in `risultati_centonovantacinquesima/risultati.json`. Verifica: `risultati_centonovantacinquesima/VERIFICA.md`. Seme 195.

### Varianti provate
2 (A = D1, B = D3), nessun'altra. Registro: `research/trials/centonovantacinquesima.csv`.

### Cancello 0 (descrittivo)
* Monete con segnale per lunedì: minimo 70, mediana 100, massimo 100 (A e B uguali); posizioni tutti i 182 lunedì; corti medi 27,6 monete.
* Correlazione per rango media con l'Amihud a 30 giorni (calcolato qui con la definizione della 194): A -0,026, B -0,001; con il logaritmo del volume mediano: A +0,061, B +0,038. Quindi non è la prova della poca liquidità.
* Quota di nomi in comune (qualunque lato, media dei lunedì): con F5 54% (A e B), con G1 57% (A) e 56% (B); sullo stesso lato 26-27%. Sotto il 60%: passa, ma vicino alla soglia (vedi Domande aperte).
* Distribuzione di D1: quantili 5-25-50-75-95 = 0,002 / 0,008 / 0,016 / 0,031 / 0,084; media 0,027. **La quota di monete con D1 sotto 0,02 è in media il 60% e in 150 lunedì su 182 la maggioranza sta sotto 0,02: per la regola scritta la misura è «solo rumore»; la prova si è fatta lo stesso.** D3 mediana 0,34, nessuna moneta sotto 0,02.

### Risultati
| | A (D1) | B (D3) |
|---|---|---|
| settimane | 182 | 182 |
| composto totale / annuo | -53,0% / -19,5% | -50,3% / -18,2% |
| discesa più grande (fine settimana) | -65,4% | -64,1% |
| Sharpe su 52 settimane | -0,65 | -0,68 |
| anni (composto) 2021 (da luglio) / 2022 / 2023 / 2024 | +18,4 / -27,0 / -27,1 / -25,3% | +31,3 / -24,7 / -26,3 / -31,8% |
| lordo, spese, funding l'anno (punti di conto) | -17,1 / 1,7 / -1,1 | -15,3 / 1,7 / -0,3 |
| costo medio per unità di giro | 0,050% | 0,046% |
| giro medio settimanale | 0,66 | 0,72 |
| ordini con il limite / senza candele a 1 ora | 10502 su 10775 / 92 | 10721 su 10986 / 85 |
| correlazione con F5 / con G1 (stesse settimane) | +0,17 / +0,09 | +0,13 / +0,02 |
| Sharpe dopo F5 | -0,95 | -0,91 |
| beta verso il Bitcoin / extra annuo | -0,12 | -0,11 |
| composto senza la settimana migliore (2021-07-05) | -58% | -54% |
| composto dal 2022 in poi (senza il 2021) | -60% | -62% |
| esame in vigore: t robusto, settimane efficaci | -1,20, 178 | -1,24, 174 |
| esito esame in vigore / regola di prima | NON PROMETTENTE / non promettente | NON PROMETTENTE / non promettente |
Il perdente è il lordo (il segnale va nel verso sbagliato dopo il 2021), non i costi (1,7 punti l'anno).
Condizioni di «promettente»: esame no, correlazione con F5 sotto 0,3 sì, regge senza la settimana migliore no. Famiglia: A e B stanno nello stesso gruppo per correlazione (una famiglia).

### Variante migliore e sensibilità alle varianti vicine
Nessuna è buona. Le due sono equivalenti (Sharpe -0,65 contro -0,68, stessa forma per anno): il risultato non dipende dalla misura scelta. Il segno opposto non si prova (regola).

### Anomalie e possibili errori di motore o dati
Nessun errore di motore o di dati visto. Nota: il 2021 positivo (+18% e +31% in sei mesi) e i tre anni seguenti negativi; il rendimento lordo negativo vale anche per il long e lo short insieme (non scomposti).

### Varianti non previste che proporrei (non eseguite)
Nessuna con un perché forte: le finestre diverse e il segno opposto sono escluse dalle regole.

### Domande aperte
1. «Sharpe regge dopo F5» non ha soglia scritta: usata 0,80 (non incide: -0,95 e -0,91).
2. La soglia di arresto del cancello è «sopra 60%» senza dire quale quota (qualunque lato o stesso lato): usata la media dei lunedì con qualunque lato (54-57%); con la mediana o il massimo il verdetto potrebbe cambiare.
3. La misura risulta «rumore» secondo la regola scritta (D1 sotto 0,02 per il 60% delle monete): se la sessione principale vuole un'altra lettura, il giudizio è comunque negativo sui numeri.
4. Letture scelte (VERIFICA.md): primo lunedì 2021-07-05 come la 189, mercato con l'universo della settimana di ogni giorno, errori standard classici per D3, ordine di D1 sul campione comune.
