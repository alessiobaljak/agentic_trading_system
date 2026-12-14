# Prova 222 (PN) — l'illusione del prezzo basso: le monete che costano poco per unità, a settimana come F5

Regole di strategy-scout del 13 dicembre 2026 (giro delle 20:17), scritte prima di ogni calcolo; numero confermato e committate dalla sessione principale lo stesso giorno (bozza in `bozze/regole_prezzo_nominale_2026-12-13.md`).

Bozza dello scout del 13 dicembre 2026 (giro delle 20:17), **scritta prima di ogni calcolo**. La esegue strategy-researcher (in modalità verifica prima); giudizio di backtest-auditor se promettente.

## Il perché
* **Fonte verificata**: Birru e Wang, «Nominal price illusion», Journal of Financial Economics 119(3), 2016, pp. 578-598: gli investitori sopravvalutano la possibilità di crescita in percentuale delle azioni
  a prezzo nominale basso (rapporto chiamate/vendite più alto, sopravvalutano l'asimmetria) e i titoli a prezzo basso rendono meno (abstract su EconPapers e IDEAS, bozza Ivey letta solo nei riassunti).
  In crypto il prezzo per unità non vuol dire niente (dipende da quante monete sono state stampate), cioè l'illusione è ancora più forte; studi sulle crypto trovano monete a prezzo basso e varianza alta fra quelle che
  rendono meno (Wang, variance decomposition, JFQA 2024; Grobys e Junttila 2021 sulla domanda da lotteria): **nessuno ha provato il prezzo per unità da solo, fra le monete** (ricerca web del 13 dicembre).
* **Controllato nel registro** (`--cerca prezzo basso, prezzo nomin, Birru, penny`): 0 risultati. Le vicine: fiammate e lotteria (9, 75, 82), MAX (idea 26), illiquidità (194), volatilità propria (195): cancello 0 le misura.
* **Chi perde dall'altra parte**: il piccolo che compra «la moneta da un centesimo» pensando a +1.000%; chi vende allo scoperto o non la compra, guadagna lo sconto.
* **Il rischio detto prima**: il prezzo per unità può essere solo la dimensione o la lotteria con un altro nome; i contratti «1000X» di Binance sono già riscalati dalla borsa (si divide per il moltiplicatore per tornare al prezzo
  della moneta). Per questo le varianti B (dentro i gruppi di dimensione) e il cancello 0.
* **Stima onesta su 1.000 USDT**: se riesce come neutra +10 punti l'anno su metà del conto = +50 USDT; probabilità 0,04; **atteso circa 2 USDT l'anno**.

## Periodo
Sviluppo: dal lunedì 3 gennaio 2022 ai lunedì con settimana finita entro il 31 dicembre 2024 (come la 218, per avere i volumi e il pannello comuni; l'anno 2021 si aggiunge solo se il pannello della 214 lo dà senza dati
nuovi, e si dice). Dal 1° gennaio 2025: **periodo chiuso** (`research/VAULT.md`), lo apre la sessione principale una volta sola.

## Dati e motore
Pannello `sc.pannello()` e motore come le prove 214-218 (`te.pannello_settimane`, `te.conto`, `ot.sigma_30`; 100 monete di ogni lunedì; ordini a limite come la 56; costi 0,02% limite, 0,05% mercato, scarto
0,01% su BTC, ETH, SOL e 0,02% sulle altre; funding vero). Dato: chiusura giornaliera della domenica; **prezzo per unità** P = chiusura divisa per il moltiplicatore del nome del contratto (1000, 10000, 1000000 o «1M»
all'inizio del nome; altrimenti 1). Una moneta il cui P cambia più di 10 volte in un giorno (ridenominazione) salta quel lunedì. Meno di 40 monete con P → il lunedì si salta e si scrive.

## Il segnale (fisso)
Rango di ln(P) fra le monete del lunedì. Ipotesi decisa qui: **short il prezzo più basso, long il più alto**.

## Le 3 varianti (fisse)
* **A**: neutra a settimana come F5: **long il 20% con P più alto, short il 20% più basso**, banda 20/40, pesi inverso di σ30, esposizione 200% (m = 1).
* **B**: come A, ma i ranghi si fanno **dentro i terzi** per volume in dollari dei 30 giorni (grandi, medi, piccoli), 20% di ogni terzo per lato (tolta la dimensione).
* **C**: come A, ribilanciata ogni **4 settimane** (primo lunedì di ogni 4), per tagliare le spese.
Riferimento non giudicato: il verso opposto di A.

## Cancello 0
Quota di monete **sullo stesso lato** di F5 (a caso circa 25%; si ferma e si scrive se sopra 35%); correlazione per rango con il segnale di F5 (−S7), soglie −0,3 e +0,5; con ln(volume dollari a 30 giorni)
(sopra 0,6: «è la dimensione», si usa solo B), con il massimo giornaliero dei 7 giorni (MAX) e con il rendimento a 28 giorni (sopra 0,6: «è già provato», si ferma); monete per lato; giro medio.

## Cosa si misura e come si giudica
Per A, B, C e F5 sulle stesse settimane: composto l'anno, Sharpe a 52 settimane, discesa, ogni anno 2022-2024, spese e funding, giro, esame in vigore (`asticella.esame(...)["in_vigore"]`), miscela 75% F5 + 25% variante,
conto senza la settimana migliore, **controllo contro il caso**: 200 giri con ranghi mescolati dentro lo stesso lunedì (semi 222+i). **Promettente** (tutte): (1) Sharpe netto ≥ 0,80, t robusto ≥ 3, ogni anno positivo
(esame in vigore) per A o B; (2) miscela con F5 con Sharpe ≥ F5 + 0,10 e discesa non peggiore di 3 punti; (3) correlazione settimanale con F5 ≤ 0,3; (4) Sharpe sopra il 95° percentile dei 200 giri; (5) cancello 0 passato.

## Conto delle prove
Famiglia nuova (il prezzo per unità), 3 varianti: +3. Probabilità 0,04.

## Cosa si consegna
`research/programma7/duecentoventiduesima.py` (nome provvisorio), `RISULTATI_...md`, settimane di F5, A, B, C (colonna `netto`), varianti in `research/trials/`. A schermo al massimo 20 righe. Nessun dato dopo il 31 dicembre 2024.
