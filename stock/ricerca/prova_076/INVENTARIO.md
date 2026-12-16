# Prova 76, inventario delle serie giornaliere salvate (16 dicembre 2026)

Compito: elencare le serie giornaliere **nette di costi** delle varianti già salvate su file nelle prove 1-75, per il «direttore d'orchestra»
(`REGOLE.md`). Fatto senza calcolare rendimenti, medie o Sharpe: dei file sono stati letti solo i nomi delle colonne, il primo e l'ultimo giorno
con un valore e il numero di giorni. L'elenco una riga per serie è in `stock/ricerca/prova_076/universo.csv` (colonne: prova, file, colonna, tipo,
primo giorno, ultimo giorno, giorni con valore). Nessuna serie ha dati dal 1° gennaio 2025 (controllo: ultimo giorno più recente 2024-12-31).

## Il numero
**2.084 serie** (2.083 varianti + lo SPY tenuto) da **61 prove** più lo SPY (le prove 3-8, 10-23, 26-29, 31-38, 40-43, 45, 49-51, 53-69, 71, 73-75; la 39
sostituisce le originali di 4, 6, 18, 21, 31). Tipo: 1.786 «oltre i contanti», 264 «sul conto, fuori = 0», 34 «sul conto con interesse».
Quando partono (primo giorno con valore): 1993 → 1; 1996-2013 → 199 (paesi dal 1996, VIX dal 2008, Cboe, fondi bilanciati); **2016 → 1.633**; 2017 → 165; 2018 → 64; 2019 → 22.
Con almeno 36 mesi di storia: 613 serie al 31 dicembre 2018, 1.903 al 31 dicembre 2019, 2.073 al 31 dicembre 2021 (conteggio sui primi giorni, nessun rendimento guardato).
Le 7 griglie grandi pesano molto: prova 19 (462), 20 (556), 21 (252), 31 (117), 18 (111), 22 (108), 28 (102) = 1.708 serie su 2.084 (82%).

## Le tre convenzioni (dalle regole e dal codice di ogni prova, non da un confronto di risultati)
* **E, oltre i contanti**: lunghi e corti in pari, o coperti con lo SPY, o aperti e chiusi nello stesso giorno (di notte nulla in portafoglio): il rendimento è già
  quello oltre i contanti (gli interessi sul capitale fermo non sono contati). Si usa com'è.
* **C0, sul conto con fuori = 0**: lo SPY (o un fondo) comprato e tenuto, e le regole dentro/fuori delle prove fino alla 59: quando si è fuori il rendimento è 0,
  senza interessi. Oltre i contanti = serie meno i contanti di ogni giorno.
* **C1, sul conto con interesse**: le prove 60, 62, 65, 69, 71, 74, 75 (file «conto» o con la riga `interesse`): i contanti rendono il tasso dei buoni a 3 mesi.
  Oltre i contanti = serie meno i contanti di ogni giorno.
Da confermare dal revisore, non dal risultato: 017 (rendimento al netto: lo dice il nome del file ma non c'è colonna `netto`), 045 (SPY contro IEF a costo zero di
finanziamento), 061 e 073 (solo la gamba), 065 (contanti sui lunghi). Dove la convenzione è dubbia il tipo scritto qui è il più prudente (C0 o C1: si tolgono i contanti).

## Le serie usate, per file (una riga per file: n = serie dentro l'universo)
| Prova | Percorso (da `stock/ricerca/`) | n | Periodo (primo-ultimo giorno) | Tipo | Nota |
|---|---|---|---|---|---|
| 003 | `prova_003/risultati/rendimenti_variante_1.csv` | 1 | 2016-04-01 - 2024-12-31 | E |  |
| 003 | `prova_003/risultati/rendimenti_variante_2.csv` | 1 | 2016-04-01 - 2024-12-31 | E |  |
| 003 | `prova_003/risultati/rendimenti_variante_3.csv` | 1 | 2016-04-01 - 2024-12-31 | E |  |
| 004->039 | `prova_039/risultati/p4_misurato_variante1.csv` | 1 | 2016-01-19 - 2024-12-31 | E | costi misurati (prova 39) al posto della stima |
| 004->039 | `prova_039/risultati/p4_misurato_variante2.csv` | 1 | 2016-01-19 - 2024-12-31 | E | costi misurati (prova 39) al posto della stima |
| 004->039 | `prova_039/risultati/p4_misurato_variante3.csv` | 1 | 2016-01-19 - 2024-12-31 | E | costi misurati (prova 39) al posto della stima |
| 005 | `prova_005/risultati/rendimenti_variante_1.csv` | 1 | 2017-04-03 - 2024-12-31 | E |  |
| 005 | `prova_005/risultati/rendimenti_variante_2.csv` | 1 | 2017-03-31 - 2024-12-31 | E |  |
| 005 | `prova_005/risultati/rendimenti_variante_3.csv` | 1 | 2018-10-22 - 2024-12-31 | E |  |
| 006->039 | `prova_039/risultati/p6_misurato_W21.csv` | 1 | 2016-03-31 - 2024-12-31 | E | colonna mis = costi misurati (prova 39) |
| 006->039 | `prova_039/risultati/p6_misurato_W63.csv` | 1 | 2016-03-31 - 2024-12-31 | E | colonna mis = costi misurati (prova 39) |
| 006->039 | `prova_039/risultati/p6_misurato_W252.csv` | 1 | 2016-11-28 - 2024-12-31 | E | colonna mis = costi misurati (prova 39) |
| 007 | `prova_007/risultati/serie_v1_scritti.csv` | 1 | 2016-03-03 - 2024-12-31 | E | costi scritti nelle regole |
| 007 | `prova_007/risultati/serie_v2_scritti.csv` | 1 | 2016-07-25 - 2024-12-31 | E | costi scritti nelle regole |
| 007 | `prova_007/risultati/serie_v3_scritti.csv` | 1 | 2016-02-04 - 2024-12-31 | E | costi scritti nelle regole |
| 008 | `prova_008/risultati/rendimenti_1_ufficiale.csv` | 1 | 2016-01-05 - 2024-12-31 | E | uscita alla chiusura ufficiale |
| 008 | `prova_008/risultati/rendimenti_2_ufficiale.csv` | 1 | 2016-01-05 - 2024-12-31 | E | uscita alla chiusura ufficiale |
| 008 | `prova_008/risultati/rendimenti_3_ufficiale.csv` | 1 | 2017-01-05 - 2024-12-31 | E | uscita alla chiusura ufficiale |
| 010 | `prova_010/risultati/serie_yahoo_1.csv` | 1 | 2000-06-12 - 2024-12-30 | E | Yahoo dal 2000 |
| 010 | `prova_010/risultati/serie_yahoo_2.csv` | 1 | 2001-07-02 - 2024-12-30 | E | Yahoo dal 2000 |
| 010 | `prova_010/risultati/serie_yahoo_3.csv` | 1 | 2000-06-12 - 2024-12-30 | E | Yahoo dal 2000 |
| 011 | `prova_011/risultati/serie_variante_1.csv` | 1 | 1999-03-01 - 2024-12-31 | E | Yahoo dal 1999 |
| 011 | `prova_011/risultati/serie_variante_2.csv` | 1 | 1999-08-02 - 2024-12-31 | E | Yahoo dal 1999 |
| 011 | `prova_011/risultati/serie_variante_3.csv` | 1 | 2000-02-01 - 2024-12-31 | E | Yahoo dal 1999 |
| 012 | `prova_012/risultati/serie_1.csv` | 1 | 2016-10-31 - 2024-12-31 | E | colonna meta = metà costi (verdetto della 12) |
| 012 | `prova_012/risultati/serie_2.csv` | 1 | 2016-10-19 - 2024-12-31 | E | colonna meta = metà costi (verdetto della 12) |
| 012 | `prova_012/risultati/serie_3.csv` | 1 | 2016-11-01 - 2024-12-31 | E | colonna meta = metà costi (verdetto della 12) |
| 013 | `prova_013/risultati/serie_1.csv` | 1 | 2016-11-28 - 2024-12-31 | E | costi d'asta misurati; la variante 3 e' un controllo |
| 013 | `prova_013/risultati/serie_2.csv` | 1 | 2016-11-28 - 2024-12-31 | E | costi d'asta misurati; la variante 3 e' un controllo |
| 014 | `prova_014/risultati/serie_variante_1.csv` | 1 | 2016-02-01 - 2024-12-31 | E | la D e' diagnostica |
| 014 | `prova_014/risultati/serie_variante_2.csv` | 1 | 2016-02-01 - 2024-12-31 | E | la D e' diagnostica |
| 014 | `prova_014/risultati/serie_variante_3.csv` | 1 | 2016-02-01 - 2024-12-31 | E | la D e' diagnostica |
| 015 | `prova_015/risultati/rendimenti_variante_1.csv` | 1 | 2017-01-03 - 2024-12-31 | E | la 3 e' un controllo |
| 015 | `prova_015/risultati/rendimenti_variante_2.csv` | 1 | 2018-01-02 - 2024-12-31 | E | la 3 e' un controllo |
| 016 | `prova_016/risultati/serie_1.csv` | 1 | 2017-01-03 - 2024-12-31 | E |  |
| 016 | `prova_016/risultati/serie_2.csv` | 1 | 2017-01-03 - 2024-12-31 | E |  |
| 016 | `prova_016/risultati/serie_3.csv` | 1 | 2017-01-03 - 2024-12-31 | E |  |
| 017 | `prova_017/risultati/serie_v1_peso1_senza_leva.csv` | 1 | 2016-01-05 - 2024-12-31 | C0 | senza leva |
| 017 | `prova_017/risultati/serie_v2_peso1_senza_leva.csv` | 1 | 2016-01-05 - 2024-12-31 | C0 | senza leva |
| 017 | `prova_017/risultati/serie_v3_peso1_senza_leva.csv` | 1 | 2016-01-05 - 2024-12-31 | C0 | senza leva |
| 018->039 | `prova_039/risultati/p18_misurato/serie_nette.csv.gz` | 111 | 2016-04-06 - 2024-12-31 | E |  |
| 019 | `prova_019/risultati/serie_nette.csv.gz` | 462 | 2016-02-01 - 2024-12-31 | E | in giornata |
| 020 | `prova_020/risultati/serie_nette.csv.gz` | 556 | 2016-01-04 - 2024-12-31 | misto E/C0 (per colonna) |  |
| 021->039 | `prova_039/risultati/p21_misurato/serie_nette.csv.gz` | 252 | 2016-04-12 - 2024-12-31 | E |  |
| 022 | `prova_022/risultati/serie_nette.csv.gz` | 108 | 2016-04-06 - 2024-12-31 | misto E/C0 |  |
| 023 | `prova_023/risultati/serie_nette.csv.gz` | 3 | 2016-05-04 - 2024-12-31 | E |  |
| 026 | `prova_026/risultati/serie_nette.csv.gz` | 28 | 2016-04-06 - 2024-12-31 | misto E/C0 (per colonna) |  |
| 027 | `prova_027/risultati/serie_nette.csv.gz` | 36 | 2016-04-05 - 2024-12-31 | E | tutte con copertura SPY |
| 028 | `prova_028/risultati/serie_nette.csv.gz` | 102 | 1996-03-20 - 2024-12-31 | misto E/C0 (per colonna) | Yahoo dal 1996 |
| 029 | `prova_029/risultati/serie_nette.csv.gz` | 6 | 2018-06-04 - 2024-12-31 | E |  |
| 031->039 | `prova_039/risultati/p31_misurato/serie_nette.csv.gz` | 117 | 2016-04-06 - 2024-12-31 | E |  |
| 032 | `prova_032/risultati/serie_nette.csv.gz` | 16 | 2016-01-04 - 2024-12-31 | E |  |
| 033 | `prova_033/risultati/serie_nette.csv.gz` | 20 | 2017-01-03 - 2024-12-31 | E |  |
| 034 | `prova_034/risultati/serie_nette.csv.gz` | 18 | 2008-01-02 - 2024-12-31 | C0 | dal 2008 |
| 035 | `prova_035/risultati/serie_nette.csv.gz` | 20 | 2000-01-03 - 2024-12-31 | C0 | dal 2000 |
| 036 | `prova_036/risultati/serie_nette.csv.gz` | 2 | 2008-01-02 - 2024-12-31 | C0 | dal 2008 |
| 037 | `prova_037/risultati/serie_nette.csv.gz` | 3 | 2016-02-01 - 2024-12-31 | E | in giornata; la 4 usa un modello che conosce il futuro |
| 038 | `prova_038/risultati/serie_nette.csv.gz` | 6 | 2016-02-01 - 2024-12-31 | E | in giornata |
| 040 | `prova_040/risultati/serie_nette.csv.gz` | 4 | 2008-01-02 - 2024-12-31 | C0 | dal 2008 |
| 041 | `prova_041/risultati/serie_nette.csv.gz` | 5 | 2008-01-02 - 2024-12-31 | C0 | dal 2008 |
| 042 | `prova_042/risultati/serie_nette.csv.gz` | 4 | 2008-01-02 - 2024-12-31 | C0 | dal 2008 |
| 043 | `prova_043/risultati/serie_nette.csv.gz` | 8 | 2008-11-19 - 2024-12-31 | E | dal 2008-2010 |
| 045 | `prova_045/risultati/serie_nette.csv.gz` | 8 | 2003-01-03 - 2024-12-31 | E | dal 2003; SPY contro IEF |
| 049 | `prova_049/risultati/rendimenti_giornalieri.csv` | 8 | 2013-06-10 - 2024-12-31 | C0 | dal 2013 |
| 050 | `prova_050/risultati/serie_nette.csv.gz` | 11 | 2001-10-09 - 2024-12-31 | C0 | indici Cboe, inizi 2001-2007 |
| 051 | `prova_051/risultati/serie_nette.csv.gz` | 12 | 2018-10-17 - 2024-12-31 | E | dal 2018-10; i due contrari sono controlli |
| 053 | `prova_053/risultati/rendimenti_giornalieri.csv` | 8 | 2016-01-04 - 2024-12-31 | C0 |  |
| 054 | `prova_054/risultati/rendimenti_giornalieri.csv` | 7 | 2016-01-04 - 2024-12-31 | C0 | la 4 e' il controllo del segno opposto |
| 055 | `prova_055/risultati/rendimenti_giornalieri.csv` | 8 | 2017-04-04 - 2024-12-31 | C0 | da aprile 2017 |
| 056 | `prova_056/risultati/rendimenti_giornalieri.csv` | 8 | 2016-01-08 - 2024-12-31 | C0 |  |
| 057 | `prova_057/risultati/rendimenti_giornalieri.csv` | 4 | 2016-01-04 - 2024-12-31 | C0 | V8_54 = lettura accanto |
| 058 | `prova_058/risultati/rendimenti_giornalieri.csv` | 6 | 2016-01-04 - 2024-12-31 | C0 | SVXY e UVXY |
| 059 | `prova_059/risultati/rendimenti_giornalieri.csv` | 3 | 2016-04-01 - 2024-12-31 | E | la 4 e' il controllo del segno opposto; da aprile 2016 |
| 060 | `prova_060/risultati/rendimenti_giornalieri.csv` | 5 | 2016-01-12 - 2024-12-31 | C1 | leva fino a 2 |
| 061 | `prova_061/risultati/rendimenti_giornalieri.csv` | 5 | 2016-01-04 - 2024-12-31 | E | solo la gamba, non SPY + gamba |
| 062 | `prova_062/risultati/rendimenti_giornalieri.csv` | 4 | 2019-01-14 - 2024-12-31 | C1 | dal 2019 |
| 063 | `prova_063/risultati/serie_1.csv` | 1 | 2016-05-02 - 2024-12-31 | E | dal 2016-05 |
| 063 | `prova_063/risultati/serie_2.csv` | 1 | 2016-05-02 - 2024-12-31 | E | dal 2016-05 |
| 063 | `prova_063/risultati/serie_3.csv` | 1 | 2016-05-02 - 2024-12-31 | E | dal 2016-05 |
| 063 | `prova_063/risultati/serie_4.csv` | 1 | 2016-05-02 - 2024-12-31 | E | dal 2016-05 |
| 063 | `prova_063/risultati/serie_5.csv` | 1 | 2016-05-02 - 2024-12-31 | E | dal 2016-05 |
| 063 | `prova_063/risultati/serie_6.csv` | 1 | 2016-05-02 - 2024-12-31 | E | dal 2016-05 |
| 064 | `prova_064/risultati/rendimenti_giornalieri.csv` | 6 | 2016-04-11 - 2024-12-31 | E | dal 2016-04 |
| 065 | `prova_065/risultati/rendimenti_giornalieri.csv` | 5 | 2016-01-04 - 2024-12-31 | C1 | la V2 e' il controllo in dollari; contanti DTB3 sui lunghi |
| 066 | `prova_066/risultati/rendimenti_giornalieri.csv` | 5 | 2016-01-04 - 2024-12-31 | E | la V6 e' il controllo |
| 067 | `prova_067/risultati/rendimenti_giornalieri.csv` | 6 | 2016-01-25 - 2024-12-31 | E | dal 2016-01-25 |
| 068 | `prova_068/risultati/rendimenti_giornalieri_netti.csv` | 6 | 2016-01-05 - 2024-12-31 | E | in giornata; le C1-C6 sono controlli |
| 069 | `prova_069/risultati/rendimenti_giornalieri_conto.csv` | 5 | 2016-01-04 - 2024-12-31 | C1 | opzioni simulate con Black-Scholes, non prezzi veri; la V6 e' il controllo |
| 071 | `prova_071/risultati/rendimenti_giornalieri_conto.csv` | 5 | 2016-01-04 - 2024-12-30 | C1 | la V6 e PNC sono controlli |
| 073 | `prova_073/risultati/rendimenti_giornalieri.csv` | 5 | 2016-01-04 - 2024-12-30 | E | solo la gamba; la V6 e' il controllo |
| 074 | `prova_074/risultati/rendimenti_giornalieri_conto.csv` | 5 | 2008-02-01 - 2024-12-30 | C1 | dal 2008-02; la V6 e' il controllo |
| 075 | `prova_075/risultati/rendimenti_giornalieri_conto.csv` | 5 | 2016-01-04 - 2024-12-31 | C1 | la V6 e' il placebo |
| SPY | `dati/SPY.csv` | 1 | 1993-02-01 - 2024-12-31 | C0 | chiusura-chiusura Adj Close, senza costi |

Il periodo di ogni file è il più largo fra le sue colonne; le colonne con avvio più tardo (per esempio per 63 giorni di riscaldamento) partono dopo:
il primo giorno vero di ogni serie è in `universo.csv`. Nelle griglie 19, 20, 21, 22, 28 e 31 le serie con segno «contro» o «con» sono entrambe dentro:
sono varianti dichiarate, non controlli (nessuno ha guardato quale segno guadagna).

## Cosa è escluso, e perché
* **Controlli e placebo** (non strategie): 013 variante 3 (metà costi della 6), 014 D (diagnostica), 015 variante 3 (finestra ritardata), 037 variante 4 (trader con
  macchina del tempo: conosce il futuro), 051 colonne 13 e 14 (segno contrario), 054 variante 4 e 059 variante 4 (segno opposto), 057 colonna V8_54 (lettura accanto),
  065 V2 (controllo in dollari), 066 V6, 069 V6 e K1s...K6v, 071 V6 e PNC, 073 V6, 074 V6, 075 V6 (controlli «tenere lo stesso titolo»/placebo), 068 C1-C6, 064 paniere_V1-6,
  066 spy_esp_V1-6, 067 confronto_V1-6 (esposizioni e confronti), la colonna SPY dei file delle prove 49-65 (lo SPY entra una volta sola, da `dati/SPY.csv`).
* **Doppioni**: 004, 006, 018, 021, 031 originali (con la stima dei costi) sostituite dalle stesse varianti con i costi misurati della prova 39 (`prova_039/risultati/p4_misurato_*`,
  `p6_misurato_W*` colonna `mis`, `p18_misurato`, `p21_misurato`, `p31_misurato/serie_nette.csv.gz`); `p31_misurato/serie_nette_A` (altro universo, 112 serie); 007 «leggeri»;
  008 «1559» (uscita alle 15:59); 010 Alpaca (confronto della Yahoo); 017 peso2 con leva; 012 «lordo» e «pieni» (si usa `meta`, il verdetto della 12); 013 «lordo» e «tasse»;
  045 `serie_ricostruzione_lungo`; 061 e 073 colonne «insieme» (SPY + gamba: già coperte dallo SPY e dalla gamba) e «lorda»; 065 colonne «lordo» e «gamba_lunga»;
  039 `p*_stima_*`, `p*_sens_apertura_*` (letture accanto).
* **Dal 2025 in poi** (non si usano mai): `prova_040/risultati/chiuso_giornaliero.csv`, `prova_060/risultati/chiuso_V1.csv` e `chiuso_V5.csv`, `prova_061/risultati/chiuso_V1.csv` e `chiuso_V2.csv`.
* **Non giornaliere**: `prova_047/serie_mensili.csv` (10 miscele mensili, 108 mesi), `prova_075/risultati/mesi.csv`.
* **Non sono serie di rendimento**: segnali, ordini, eventi, posizioni, pesi, regimi (per esempio `prova_038/risultati/segnali.csv.gz`, `prova_049..057/pesi_per_ordine.csv`).

## Le prove SENZA serie giornaliere salvate
* 001 e 002 (la notte su SPY e QQQ, il giro del mese): solo `risultati.json` con le misure, nessuna serie giornaliera. Si rifanno in pochi secondi dai dati, ma non sono salvate: fuori finché non si salvano.
* 009, 044, 070: non misurabili (dato mancante); 024, 025: regole scritte, mai eseguite; 048, 052, 072: in attesa di una fonte.
* 030: misura dei costi (nessuna strategia). 039: rifacimento con i costi misurati (le sue serie sono usate al posto delle originali 4, 6, 18, 21, 31).
* 046: setaccio di 603 serie dei segnali pubblicati, salvata solo la tabella delle misure (`prova_046/tabella.csv`), non le serie; 047: miscele solo mensili (vedi sopra).
Serie con meno di 3 anni al 31 dicembre 2018 (per esempio partite nel 2018-19: 051, 055, 062, 029): entrano solo quando hanno 36 mesi.
