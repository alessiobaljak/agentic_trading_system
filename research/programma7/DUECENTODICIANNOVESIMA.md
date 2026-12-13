# Prova 219 (MT) — Bitcoin ed Ether in acquisto solo quando i mercati tradizionali e la liquidità del dollaro dicono «rialzo»

Regole di strategy-scout del 13 dicembre 2026 (giro delle 08:17), scritte prima di ogni calcolo; numero confermato e committate dalla sessione principale lo stesso giorno (bozza in `bozze/regole_interruttore_mercati_tradizionali_2026-12-13.md`).

Bozza dello scout del 13 dicembre 2026 (giro delle 08:17), **scritta prima di ogni calcolo**. La esegue strategy-researcher (prima in modalità verifica); giudizio di
backtest-auditor se promettente. Per i rialzi (priorità del proprietario del 12 dicembre): guadagna solo se sale, per un motivo che non è il prezzo del Bitcoin.

## Il perché
* **Dato mai usato** (`--cerca` su Nasdaq, FRED, dollaro, rendimenti, liquidità: 0 prove; vicine ma diverse: 96 e 98 sulle ore dei comunicati Fed e inflazione, 125 indice di paura e avidità,
  155 paura delle opzioni, 99 flussi ETF): serie pubbliche della Federal Reserve di St. Louis, gratis, **senza chiave** (verificato oggi con `https://fred.stlouisfed.org/graph/fredgraph.csv?id=<SERIE>`):
  `NASDAQ100` (giornaliera), `DTWEXBGS` (indice largo del dollaro, giornaliera ma pubblicata con ritardo settimanale), `WALCL` (bilancio della Fed, mercoledì), `WTREGEN` (conto del Tesoro presso la Fed,
  mercoledì), `RRPONTSYD` (riacquisti inversi, giornaliera; unità da controllare: miliardi contro milioni).
* **Perché potrebbe valere**: i soldi che le banche centrali lasciano nel sistema (bilancio della Fed − conto del Tesoro − riacquisti inversi, la «liquidità netta») e il dollaro debole sono la cosa
  che chi gestisce portafogli grandi guarda per decidere quanto rischio prendere; il Bitcoin e l'Ether sono il rischio più marginale e con meno ancoraggi, quindi le prime posizioni a salire e scendere.
  Fonte: video «What "Net Liquidity" Is, and Why Markets Watch It» (YouTube, https://www.youtube.com/watch?v=6SCJoCPnDRI; autore e data non letti dalla ricerca; **spiega la definizione, non dà regole**);
  gli altri video trovati (13 dicembre) sono commenti senza prova; Michael Howell (CrossBorder Capital, «Capital Wars», 2020) sostiene un ritardo di 10-13 settimane fra liquidità globale e Bitcoin: da
  verificare, non letto. **Contro**: Liu e Tsyvinski (Review of Financial Studies 2021) trovano le crypto poco legate ai fattori macro dei mercati tradizionali; i regimi indipendenti sono pochi
  (2022 ribasso, 2023 recupero, 2024 rialzo), quindi il t da 3 è difficile.
* **Cosa si chiede**: non «prevedere», ma se un interruttore sulle informazioni esterne evita i ribassi del Bitcoin meglio dell'interruttore sul prezzo del Bitcoin stesso (la 205 B: media a 100 giorni).
* **Chi perde dall'altra parte**: chi compra rischio a liquidità in calo (la liquidità netta scende prima che i prezzi crypto scendano: i perpetui sono gestiti con leva e i margini si stringono con il dollaro forte).
* **Stima onesta su 1.000 USDT**: se riesce, evita quasi tutta una discesa come quella del 2022 (−65% del Bitcoin) e prende buona parte del 2023-2024: Sharpe 1,2 contro 0,9 della tenuta, +40-60 punti
  l'anno sul 100% in gioco → su 1.000 USDT con il 20% di quota accanto a F5 circa +20-40 USDT l'anno; probabilità 0,03; **atteso circa 1 USDT l'anno**. È la meno probabile delle tre ma è la sola che usa informazioni
  completamente fuori dalle crypto.

## Periodo
Sviluppo: dal 1° gennaio 2021 al 31 dicembre 2024 (le serie esistono da prima: le medie e le differenze di 13 settimane usano dati precedenti). Dal 1° gennaio 2025: **periodo chiuso**
(`research/VAULT.md`); lo apre una volta sola la sessione principale se la prova passa esame e revisione (netto positivo e Sharpe almeno la metà dello sviluppo, stesso codice).

## Dati e tempi (nessuno sguardo nel futuro)
Candele a 1 giorno dei perpetui di Bitcoin ed Ether (`sc.pannello()` o `ore_di`), apertura 00:00 UTC. Una serie FRED è usabile **dal giorno UTC dopo** la data dell'osservazione più il ritardo di pubblicazione:
`NASDAQ100` 1 giorno (chiusura di Wall Street alle 21:00 UTC al massimo, pubblicata la sera); `DTWEXBGS` 8 giorni (pubblicata il lunedì con i dati fino al venerdì prima); `WALCL` e `WTREGEN` 2 giorni
(comunicato del giovedì per il mercoledì); `RRPONTSYD` 1 giorno, preso il mercoledì della settimana di `WALCL`. Il file FRED va salvato **fuori da git** in `research/data/fred/` con data di scarico: i valori
possono essere rivisti e vale la serie come era scaricata (si scrive il rischio: la Fed non rivede di solito le serie di bilancio).
**Chiuso prima del calcolo (verifica del 13 dicembre)**: le serie si leggono con `research.programma7.dati_fred.serie(nome)` (taglia al 31
dicembre 2024, toglie i valori mancanti «.»); unità in `dati_fred.UNITA`: `WALCL` e `WTREGEN` in milioni, `RRPONTSYD` in miliardi (× 1.000
per sommarli); se il mercoledì di `RRPONTSYD` manca (festivo) vale l'ultimo valore prima; le letture minori del ricercatore in
`risultati_duecentodiciannovesima/VERIFICA.md`.

## Il segnale e le 3 varianti (fisse)
Ogni giorno D, con la sola informazione già usabile all'apertura 00:00 UTC di D:
* **A**: Nasdaq 100 chiuso sopra la sua media semplice delle ultime 100 chiusure → in acquisto.
* **B**: indice del dollaro sotto la sua media semplice delle ultime 100 osservazioni (cioè dollaro in calo) → in acquisto.
* **C**: liquidità netta = WALCL − WTREGEN − RRPONTSYD (stesse unità) di oggi, maggiore di quella di 13 settimane prima → in acquisto.
Posizione: in acquisto = **100% del conto diviso 50% Bitcoin e 50% Ether** (perpetui), fuori = niente (**nessuna vendita**). Ordini a mercato 0,05%, scarto 0,01% sulle due, funding vero. Una decisione al giorno.
Nessun'altra soglia o media da cercare (100 giorni, 13 settimane sono fissi); tutte nel conto.

## Riferimenti sugli stessi giorni (riportati, non scelti dopo)
R0 tenuta sempre 50/50; R1 l'interruttore sul prezzo (Bitcoin ed Ether sopra la media a 100 giorni dei loro stessi prezzi, come 205 B); R2 un voto a maggioranza fra A, B e C (riportato, **non** una quarta
variante da giudicare); la prova 205 e 207 per il confronto con le stesse settimane.

## Cosa si misura e come si giudica
Per A, B, C, R0 e R1: composto l'anno e per anno 2021-2024, Sharpe, discesa più grande, giorni in acquisto (quota), giri l'anno e spese, esame in vigore (`asticella.esame(nuove, candidate)["candidate"][nome]["in_vigore"]`,
t robusto e settimane efficaci) **sulla serie in eccesso a mercato fermo**: giorno per giorno rendimento della variante meno la quota di giorni in acquisto per il rendimento di R0 (la parte che non viene dal mercato
che sale). Miscela 80% F5 + 20% variante (come la 205). Correlazione giornaliera delle posizioni con R1 (sopra 0,8 = «è la stessa regola del prezzo»). **Controllo contro il caso**: 500 interruttori con la stessa
quota di giorni in acquisto, a blocchi di 20 giorni mescolati; percentile dello Sharpe.
**Condizione per dire promettente** (tutte, scritta prima): (1) la serie in eccesso a mercato fermo ha media positiva con t robusto ≥ 2 e termine costante della regressione sul rendimento di R0 positivo con t ≥ 2;
(2) Sharpe della variante ≥ quello di R0 + 0,20 **e** ≥ quello di R1; (3) ogni anno 2021-2024 con rendimento in eccesso non negativo; (4) la miscela 80/20 con F5 ha Sharpe ≥ F5 + 0,10 e discesa non più
profonda di 3 punti; (5) Sharpe sopra il 95° percentile dei 500 interruttori a caso; (6) correlazione delle posizioni con R1 ≤ 0,8. L'esame in vigore intero vale solo se la variante è «da sola» (A, B, C
ogni anno positivo, t robusto ≥ 3): si riporta, non si pretende (come per 204, 205 e 207).

## Conto delle prove
Famiglia nuova (dati macro, solo acquisto), 3 varianti: conto +3, N sale (la sessione principale conferma). Probabilità 0,03.

## Cosa si consegna
`research/programma7/duecentodiciannovesima.py` (nome provvisorio), `RISULTATI_...md`, `risultati_.../` (giorni con posizione di A, B, C, R0, R1, R2; colonna `netto`; indice dei giorni come le altre prove dalla
184), le serie FRED scaricate in `research/data/fred/` (fuori da git), varianti in `research/trials/`. A schermo al massimo 20 righe. Nessun dato dopo il 31 dicembre 2024 letto né stampato.

## Riga del registro proposta
`219: MT: Bitcoin ed Ether in acquisto solo con i mercati tradizionali in rialzo (A Nasdaq 100 sopra la media a 100 giorni, B dollaro sotto la media a 100 giorni, C liquidità netta della Fed in crescita sulle 13 settimane; dati FRED, video sulla liquidità netta); riferimenti: tenuta sempre e interruttore sul prezzo; condizione a mercato fermo; sviluppo fino al 31 dicembre 2024, periodo chiuso dal 2025.`
