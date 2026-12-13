# Prova 218 (OA) — la leva che entra: la crescita dell'interesse aperto in monete fra le monete, a settimana

Regole di strategy-scout del 13 dicembre 2026 (giro delle 08:17), scritte prima di ogni calcolo; numero confermato e committate dalla sessione principale lo stesso giorno (bozza in `bozze/regole_interesse_aperto_crescita_2026-12-13.md`).

Bozza dello scout del 13 dicembre 2026 (giro delle 08:17), **scritta prima di ogni calcolo**. La esegue strategy-researcher (prima in modalità verifica); giudizio di
backtest-auditor se promettente. **Non usa il funding come segnale** (lo usa solo per pagare/incassare quello vero dei perpetui tenuti).

## Il perché
* **Dato che non è prezzo né funding**: l'interesse aperto (quanti contratti sono aperti) dei perpetui di Binance, file gratuiti `data.binance.vision/data/futures/um/daily/metrics/<SIMBOLO>/`
  (colonne `sum_open_interest` in monete e `sum_open_interest_value` in dollari, passo 5 minuti). **Verificato oggi**: per le monete vecchie (ADA, DOGE, SOL, BTC) i file partono dal
  **1° dicembre 2021** (BTC dal settembre 2020); per le monete nate dopo, dal loro primo mese (per esempio APT dal 19 ottobre 2022).
* **Cosa è già provato** (`--cerca`): prova 11 (P2, livello dell'interesse aperto da solo, ipotesi «troppa leva = scende»: Sharpe −0,94, cioè il verso opposto), 63 (dentro un modello),
  80 (cali di interesse aperto col Bitcoin in calo), 112 (cascate), 185 (funding incrociato con la folla; **ferma al cancello 0, vedi nota sotto**). **Mai**: la **crescita** dell'interesse
  aperto **in monete** (contratti nuovi, non dollari: i dollari salgono col prezzo) come segnale da solo fra le monete, in verso deciso prima.
* **Fonte**: Hong e Yogo, «What does futures market interest tell us about the macroeconomy and asset prices?», Journal of Financial Economics 2012: la crescita dell'interesse aperto
  prevede i rendimenti di materie prime, valute, obbligazioni e indici (nelle materie prime il segno è positivo: dove entrano contratti nuovi, il prezzo continua). Bessembinder e Seguin
  (1993) e Schmeling, Schrimpf e Todorov (BIS WP 1087, 2023-2025: la domanda di leva dei piccoli che rincorrono guida il carry). **Numeri non verificati sui testi** (citati a memoria
  dello scout, controllare prima dell'uso); la ricerca web del 13 dicembre non ha trovato uno studio sul taglio fra monete.
* **Chi perde dall'altra parte, e perché**: dove entrano contratti nuovi (non solo cambia il prezzo) c'è chi compra una storia con la leva; la leva che entra costringe a comprare di
  più quando sale (chiusure degli short) e a vendere quando scende; la crescita dura finché la folla non è piena. Il verso (**long dove cresce, short dove cala**) è deciso qui e non dal
  risultato, in linea con Hong e Yogo e con la 11 (verso opposto di P2).
* **Il rischio detto prima**: la crescita dell'interesse aperto può essere il momento del prezzo con un altro nome (le monete che salgono attirano leva): per questo il cancello 0 misura
  la correlazione con il rendimento a 28 giorni (momento: provato più volte e bocciato) e con F5.
* **Stima onesta su 1.000 USDT**: se riesce come neutra (A) +15 punti l'anno su metà del conto = +75 USDT, con la parte solo acquisto (B) per i rialzi; probabilità 0,04 (quasi tutti i
  fattori nuovi dopo F5 sono no); **atteso circa 4 USDT l'anno**.

## Nota per la sessione principale sulla prova 185
La regola della 185 dice: «se il periodo parte dopo il 1° gennaio 2022 la prova si ferma». I file partono dal **1° dicembre 2021**: il primo lunedì con 28 giorni di dato è il **3 gennaio 2022**,
cioè dopo il 1° gennaio: **la 185 si fermerebbe per la sua stessa regola** (3 anni meno 2 giorni). Qui il limite è scritto diversamente: sviluppo dal 3 gennaio 2022 (156 settimane), e si
dice. Se la 185 riparte, i file scaricati per lei (`research/programma7/risultati_centottantacinquesima/impronte_scarico.json`) servono qui senza un secondo scarico.

## Periodo
Sviluppo: dal lunedì **3 gennaio 2022** ai lunedì con settimana finita entro il 31 dicembre 2024 (156 settimane al massimo). Dal 1° gennaio 2025: **periodo chiuso** (`research/VAULT.md`);
lo apre una volta sola la sessione principale se la prova passa esame e revisione (rendimento netto positivo e Sharpe almeno la metà dello sviluppo, stesso codice).

## Dati e motore
Pannello `sc.pannello()` e motore come la prova 214 e la 174 (`te.pannello_settimane`, `te.conto`, `ot.sigma_30`; 100 monete di ogni lunedì; ordini a limite come la 56; costi 0,02% limite, 0,05% mercato,
scarto 0,01% su BTC, ETH, SOL e 0,02% sulle altre; funding vero). Dato nuovo: l'interesse aperto in monete per moneta e per giorno (media dei 288 valori di ogni giorno UTC; i giorni con meno di 200
valori valgono mancanti). **Corretto prima del calcolo (verifica del 13 dicembre, scelta della sessione principale)**: i file grezzi a 5 minuti non
ci sono più (il riassunto del programma 6 tiene solo l'ultimo valore del giorno, in dollari: `research.programma6.undicesima.pannello_metrics`,
colonna `oi_valore_fine`) e riscaricarli dall'archivio pubblico non è autorizzato in questa sessione; quindi **l'interesse aperto in monete di
un giorno = `oi_valore_fine` / chiusura del perpetuo di quel giorno** (le monete a fine giornata, non la media dei 288 valori); le medie di 7
giorni di g28 e g7 restano come scritte sotto, su questi valori di fine giornata. Il senso (contratti nuovi, non dollari) non cambia. Una moneta senza dati per una delle finestre non entra quel lunedì; **se in un lunedì le monete con il segnale sono meno di 40, il lunedì si salta e si scrive.**

## Il segnale (fisso)
Per ogni moneta e ogni lunedì L, con i dati fino alla domenica (completa):
* g28 = ln(media dell'interesse aperto in monete dei 7 giorni fino alla domenica) − ln(la stessa media 28 giorni prima);
* g7 = ln(media dei 7 giorni fino alla domenica) − ln(media dei 7 giorni prima).
Si usa solo il **rango** fra le monete del lunedì (così i cambi di dimensione del contratto, come i contratti «1000» o gli aggiustamenti, contano poco).

## Le 3 varianti (fisse)
* **A**: neutra a settimana come F5: **long il 20% con g28 più alto, short il 20% più basso**, banda 20/40 (si esce sotto il 40%), pesi inverso di σ30, esposizione 200% (m = 1), quantità ferme dal lunedì al lunedì.
* **B (per i rialzi, solo acquisto)**: solo il lato long di A (20% con g28 più alto, banda 20/40), esposizione 100%, nessuna vendita.
* **C**: come A con g7 al posto di g28 (reazione più rapida).
Nessuna soglia da cercare; tutte nel conto.

## Cancello 0 (descrittivo, prima di ogni giudizio, senza guardare i rendimenti)
Contro F5 e G1: quota di monete **sullo stesso lato** di F5 (a caso circa 25%; si ferma e si scrive se sopra 35%); correlazione per rango fra g28 e il segnale di F5 (−S7), soglie −0,3 e +0,5
(fuori: «F5 con un altro nome» o «il contrario di F5»; la prova 193 era −0,4: si scrive); correlazione per rango fra g28 e il rendimento a 28 giorni (sopra 0,6: «è il momento del prezzo»,
si ferma); monete per lato; giro medio a settimana contro F5.

## Cosa si misura e come si giudica
Per A, B, C e F5 ricalcolata, sulle stesse settimane: composto l'anno, Sharpe a 52 settimane, discesa più grande, ogni anno 2022-2024, spese e funding l'anno, giro medio, esame in vigore
(`asticella.esame(nuove, candidate)["candidate"][nome]["in_vigore"]`, t robusto e settimane efficaci), **miscela 75% F5 + 25% variante**, conto senza la settimana migliore. **Controllo contro il caso**: 200
giri con semi 218+i in cui il rango di g28 è mescolato fra le monete dello stesso lunedì; percentile dello Sharpe. Riferimento non giudicato: il verso opposto di A.
**Condizione per dire promettente** (tutte, scritta prima): per A e C (1) Sharpe da sola ≥ 0,80 netto, t robusto ≥ 3, ogni anno positivo (esame in vigore); (2) la miscela 75/25 con F5 ha Sharpe ≥ quello
di F5 + 0,10 e discesa non più profonda di 3 punti; (3) correlazione settimanale con F5 ≤ 0,3; (4) Sharpe sopra il 95° percentile dei 200 giri; (5) cancello 0 passato. Per B: (1), (2), (4), (5) e
**a mercato fermo**: B meno il rendimento settimanale del Bitcoin a pari esposizione ha media positiva con t robusto ≥ 2 e termine costante della regressione sul Bitcoin positivo con t ≥ 2.

## Conto delle prove
Famiglia nuova (la crescita della leva, non il funding), 3 varianti: conto +3, N sale (la sessione principale conferma). Probabilità 0,04.

## Cosa si consegna
`research/programma7/duecentodiciottesima.py` (nome provvisorio), `RISULTATI_...md`, `risultati_.../` (settimane di F5, A, B, C; colonna `netto`), il conto dei lunedì usabili con le monete per lunedì,
varianti in `research/trials/`. A schermo al massimo 20 righe. Nessun dato dopo il 31 dicembre 2024 letto né stampato.

## Riga del registro proposta
`218: OA: la crescita dell'interesse aperto in monete fra le monete (Hong e Yogo, JFE 2012; prove 11, 63, 80, 112, 185 vicine): A neutra 20/20 con la crescita a 28 giorni, B solo acquisto, C crescita a 7 giorni; sviluppo dal 3 gennaio 2022 al 31 dicembre 2024, periodo chiuso dal 2025; cancello 0 contro F5 e contro il momento.`
