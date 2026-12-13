# Prova 214 (FM) — il momento dei fattori: 24 regole semplici su tutte le monete, il segno di ciascuna deciso dal suo andamento recente

Regole di strategy-scout del 13 dicembre 2026 (mattina), scritte prima di ogni calcolo; numero confermato e committate dalla sessione principale lo stesso giorno (bozza in `bozze/regole_momento_dei_fattori_2026-12-13.md`).

Bozza dello scout del 13 dicembre 2026 (mattina), **scritta prima di ogni calcolo**. La esegue strategy-researcher (prima in modalità verifica); giudizio di
backtest-auditor se promettente. Numero provvisorio: lo conferma la sessione principale. Non è una variante di F5: **non usa il funding** (cancello 0 sotto).

## Il perché
* **Fonte**: Fieberg, Liedtke, Metko e Zaremba, «Cryptocurrency factor momentum», Quantitative Finance 2023 (34 anomalie su oltre 3.900 monete, 2014-2022: il fattore
  che ha reso nelle settimane scorse tende a rendere ancora; dicono che nasce dal momento dei prezzi e poi passa ai fattori); idea madre su azioni: Ehsani e Linnainmaa,
  «Factor Momentum and the Momentum Factor», Journal of Finance 2022 (NBER 25551); Gupta e Kelly, «Factor Momentum Everywhere», 2019. Numeri degli studi non verificati
  sui testi (solo riassunti di ricerca web del 13 dicembre).
* **Cosa c'è di nuovo, non già provato** (`--cerca` su fattori, momento dei fattori, Ehsani, Arnott, Fieberg, walk, ensemble: 0 prove): la 48 (R1, Gupta-Kelly) accendeva e spegneva
  **3 strategie** (F5, M7, K2) con 4 settimane e ha perso (corretto 0,19); qui i «fattori» sono **24 regole semplici fra monete** (un solo segnale ciascuna, nessun
  funding) e si usa il **segno**, non solo acceso/spento: un fattore che sta perdendo da 8 settimane si gira. Più fattori diversi = molta più diversificazione che con 3.
  Le prove M (14, 23, 84, 17) scelgono le **monete** con un modello su ~70 ingredienti; qui il modello non c'è: si sceglie solo il **segno** di 24 regole fisse, col passato.
  La 182 (WF) sceglieva indicatori di una moneta alla volta (−10% l'anno): qui è un taglio fra monete, ogni lunedì.
* **Uso dei dati di ogni moneta** (richiesta del proprietario del 13 dicembre): 24 ingredienti × 100 monete × ogni settimana, combinati con una procedura che impara in avanti
  a finestra col solo passato. Chi perde dall'altra parte: i fattori fra monete dipendono da pochi grandi flussi (rincorsa al rialzo, panico, monete poco liquide) che durano
  qualche settimana; seguirne il segno prende quei flussi senza dover capire quale.
* **Il rischio detto prima**: se il guadagno del momento dei fattori è solo il momento del prezzo (Fieberg e altri), si riduce a rincorrere le vincenti (prova 3, 10, 184, 207:
  già in corso); per questo il controllo con i segni a caso e la correlazione con la 184 e la 207 (si riporta).
* **Stima onesta su 1.000 USDT**: se riesce, +15 punti l'anno sulla quota data (neutra, correlata poco con F5), cioè circa +150 USDT sul conto con la miscela; probabilità 0,06;
  **atteso circa 9 USDT l'anno**. A mercato fermo (neutra per costruzione) la parte neutra non dipende dal Bitcoin; la variante C (solo acquisto) è quella per i rialzi.

## Periodo
Sviluppo: dal lunedì 4 gennaio 2021 ai lunedì con settimana finita entro il 31 dicembre 2024; le settimane prima servono solo per imparare (almeno 30 monete nell'universo
di ogni lunedì usato; altrimenti il lunedì è saltato e si scrive). Dal 1° gennaio 2025: **periodo chiuso** (`research/VAULT.md`), nessun uso; si apre una volta sola per la prova
che ha passato esame e revisione (rendimento netto positivo e Sharpe almeno la metà dello sviluppo, stesso codice).

**Periodo giudicato, chiuso prima del calcolo (verifica di strategy-researcher, 13 dicembre; scelta della sessione principale)**: con
l'universo del motore (lo stesso di F5) il primo lunedì con almeno 30 monete è il 18 gennaio 2021, e prima non ci sono settimane da cui
imparare. Quindi: ogni variante calcola i segni appena ha le sue settimane valide (8 per A e C, 26 per B), ma **tutte le varianti, F5
ricalcolata e la miscela si giudicano sulle stesse settimane**: dal primo lunedì in cui B ha 26 settimane valide prima (circa luglio 2021)
all'ultima settimana finita entro il 31 dicembre 2024. Il 2021 conta come anno parziale in «ogni anno positivo»; l'esame si fa su quelle
settimane. L'universo non cambia (resta quello di F5). Le letture minori sono in `risultati_duecentoquattordicesima/VERIFICA.md`.

## Dati e motore
Pannello giornaliero `sc.pannello()` (100 monete; chiusure, massimi, minimi, volumi, acquisti a mercato); `te.pannello_settimane`, `te.conto` per costi e funding vero dei
perpetui realmente tenuti (anche se il funding non è un segnale), `ot.sigma_30`. Nessun dato nuovo da scaricare. Costi: 0,05% a mercato, 0,02% a limite (come la 56),
scarto 0,01% su BTC, ETH, SOL e 0,02% sulle altre.

## I 24 fattori (fissi, noti il lunedì con i dati fino alla domenica; **nessuno con il funding o l'interesse aperto**)
1 rendimento 1 giorno; 2 rendimento 7 giorni; 3 rendimento 28 giorni; 4 rendimento 90 giorni; 5 rendimento 28 giorni meno quello degli ultimi 7 (momento senza l'ultima
settimana); 6 chiusura sul massimo dei 90 giorni; 7 chiusura sul minimo dei 90 giorni; 8 chiusura sulla media dei 50 giorni; 9 volatilità 30 giorni; 10 volatilità 90 giorni;
11 asimmetria dei rendimenti giornalieri a 90 giorni; 12 escursione media (massimo−minimo)/chiusura a 7 giorni; 13 stessa a 30 giorni; 14 logaritmo del volume medio in dollari a
30 giorni; 15 volume 7 giorni su volume 30 giorni; 16 quota acquisti a mercato a 7 giorni; 17 quota a 30 giorni; 18 beta a Bitcoin a 90 giorni; 19 volatilità propria (residuo
dal beta) a 90 giorni; 20 correlazione con Bitcoin a 90 giorni; 21 discesa massima a 30 giorni; 22 quota di giorni positivi su 28; 23 illiquidità (media 30 giorni di
|rendimento|/volume in dollari); 24 logaritmo dei giorni dalla prima candela (tetto 1.095). Un valore mancante: la moneta non entra in quel fattore quel lunedì.
**Portafoglio di un fattore** ogni lunedì: long il 20% più alto, short il 20% più basso del segnale (a parità l'ordine dei simboli), pesi inverso di σ30, ogni lato somma 1.
**Rendimento di un fattore** della settimana k = lungo − corto, prezzo meno funding, senza costi (come `te.conto`, 1 dollaro per lato); si conosce dal lunedì k+1.

## Come si impara (la sola «ricerca»)
Ogni lunedì k, per ogni fattore f: il suo rendimento medio sulle L settimane finite prima di k. Il **segno** s_f = +1 se la media è > 0, −1 se < 0 (0 = fuori). Portafoglio dei
fattori: peso delle monete = media sui fattori in gioco di s_f × peso del fattore; poi si riporta il lordo a 2 (ogni lato circa 1) con un fattore di scala al massimo 3 (se il
compenso fra fattori riduce molto il lordo); quantità ferme dal lunedì al lunedì; costi pagati sul portafoglio finale.

## Le 3 varianti (fisse, nessuna scelta dal risultato)
* **A**: L = 8 settimane, tutti i 24 fattori col segno.
* **B**: L = 26 settimane, tutti i 24 fattori col segno.
* **C (per i rialzi, solo acquisto)**: i pesi positivi di A (la parte lunga), riportati a somma 1 (esposizione 100%, nessuna vendita).

## Cancello 0 (descrittivo, prima di ogni giudizio, senza guardare i rendimenti)
Contro F5 e G1: quota di monete **sullo stesso lato** di F5 (a caso circa 25%: si ferma e si scrive se sopra 35%); correlazione per rango fra il peso finale e il segnale di F5
(−S7), soglie −0,3 e +0,5 (fuori dalle soglie: «F5 con un altro nome» o «il contrario di F5», si ferma); numero medio di monete per lato; giro medio a settimana (contro F5);
quanti dei 24 fattori cambiano segno a settimana in media (se meno di 1 su 24 per settimana, è un portafoglio fisso: si scrive).

## Cosa si misura e come si giudica
Per A, B, C e F5 ricalcolata, sulle stesse settimane: composto l'anno, Sharpe a 52 settimane, discesa più grande, ogni anno 2021-2024, spese e funding l'anno, giro medio, esame in
vigore (`asticella.esame(nuove, candidate)["candidate"][nome]["in_vigore"]`, t robusto e settimane efficaci), **miscela 75% F5 + 25% variante** (A e B neutra; C), conto senza la
settimana migliore. Riferimenti riportati, non giudicati: i 24 fattori sempre col segno + e sempre col segno − (nessuna scelta), correlazione con 184 e 207.
**Controllo contro il caso**: 200 giri con semi 214+i dove ogni lunedì il segno di ogni fattore è estratto a caso (+1 o −1), costi inclusi; percentile dello Sharpe di A, B, C.
**Condizione per dire promettente** (tutte, scritta prima): per A e B (1) Sharpe da sola ≥ 0,80 netto con t robusto ≥ 3 e ogni anno positivo (esame in vigore); (2) la miscela 75/25
con F5 ha Sharpe ≥ quello di F5 + 0,10 e discesa non più profonda di 3 punti; (3) correlazione settimanale con F5 ≤ 0,3; (4) Sharpe sopra il 95° percentile dei 200 giri; (5) il
cancello 0 passato. Per C: (1), (2), (4), (5) e inoltre **a mercato fermo**: la parte nuova meno il rendimento settimanale di Bitcoin (a pari esposizione) ha media positiva con t
robusto ≥ 2, e il termine costante della regressione sul Bitcoin è positivo con t ≥ 2.

## Conto delle prove
Famiglia nuova (momento dei fattori), 3 varianti: conto +3, N sale (la sessione principale conferma). La scelta del segno è dentro la procedura.

## Cosa si consegna
`research/programma7/duecentoquattordicesima.py` (nome provvisorio), `RISULTATI_...md`, `risultati_.../` (settimane di F5, A, B, C con l'indice dei giorni come le altre prove dalla
184; colonna `netto`; i segni dei fattori per settimana senza date), varianti in `research/trials/`. A schermo al massimo 20 righe. Nessun dato dopo il 31 dicembre 2024 letto né stampato.

## Riga del registro proposta
`214: FM: il momento dei fattori (Fieberg-Liedtke-Metko-Zaremba, Quantitative Finance 2023; Ehsani-Linnainmaa, JF 2022): 24 regole semplici fra monete senza funding, il segno di ciascuna
dal suo andamento di 8 o 26 settimane, A 8, B 26, C solo la parte lunga di A; controllo con segni a caso; sviluppo fino al 31 dicembre 2024, periodo chiuso dal 2025.`
