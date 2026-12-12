# Prova 205 (BX, numero provvisorio) — una quota di Bitcoin accanto a F5, fissa o con l'interruttore della tendenza

Regole di strategy-scout del 12 dicembre 2026 (sera, richiesta del proprietario: strategie per quando il mercato sale), scritte prima di ogni calcolo; numerate e committate dalla sessione principale lo stesso giorno.

Regole di strategy-scout, 12 dicembre 2026 (richiesta del proprietario: strategie che guadagnano quando il mercato sale, da affiancare a F5), **scritte prima di ogni calcolo**.
Non toccano il registro. La esegue strategy-researcher (prima in modalità verifica); giudizio di backtest-auditor. Formato come la 204 (`DUECENTOQUATTRESIMA.md`).

## Il perché
* **Fatto misurato oggi dalla sessione principale** (`research/programma6/risultati_controllo_parita/settimane_F5.csv.gz`, 2020-2024): F5 fa +2,75% a settimana quando Bitcoin scende di più del 5%
  (73% positive) e +0,51% quando sale di più del 5% (51% positive); correlazione settimanale con Bitcoin −0,18; nel 2020 (Bitcoin +349%) F5 −1%.
* **Ragionamento**: Bitcoin tenuto è la cosa più semplice che guadagna quando il mercato sale, e F5 guadagna quando scende: le due serie hanno correlazione negativa, quindi la miscela
  può avere Sharpe più alto di F5 da sola. Il prezzo da pagare sono i ribassi di Bitcoin (a memoria, anno solare: 2021 circa +60%, 2022 circa −64%, 2023 circa +155%, 2024 circa +120%; da riverificare sui dati): il 2022
  è l'anno che decide, perché F5 lo ha guadagnato. Il proprietario chiede proprio «quanto costa nei ribassi».
* **Perché è anche il paragone di tutte le altre idee di rialzo** (205-207 e la 204): una strategia di rialzo che non batte «Bitcoin tenuto» accanto a F5 non serve.
* **Non è già provata** (`--cerca`): `Bitcoin`, `solo in acquisto`, `media mobile`, `200 giorni`, `regime`, `S1`, `O1`: S1 (prova 44, offerta di stablecoin → Bitcoin) e O1 (47, premio delle opzioni) sono interruttori
  su Bitcoin **da soli**, bocciati da soli; nessuna prova ha mai misurato Bitcoin **in miscela con F5**. La 184 A contiene Bitcoin dentro 20 monete di tendenza (prova 204 in corso): questa è la versione più semplice.
* **Stima onesta (1.000 USDT, conto F5 al 300%)**: se riesce, circa +7 punti l'anno sul conto (quota 20% di un Bitcoin che negli anni di sviluppo ha fatto circa +30% l'anno composto, con funding da pagare) e una
  discesa che F5 compensa solo in parte; **probabilità 0,30 che la miscela superi la condizione di promettente** (la correlazione negativa aiuta; il 2022 e la volatilità di Bitcoin, circa 60% l'anno, pesano).
  **Atteso circa 21 USDT.** Non sostituisce F5: si somma. Probabilità che B batta A: 0,40.

## Periodo di sviluppo e periodo chiuso (regola dell'11 dicembre)
* **Sviluppo: i lunedì dal 4 gennaio 2021 a quelli con settimana finita entro il 31 dicembre 2024** (le serie di F5 e della 184 partono lì). Dal 1° gennaio 2025: **periodo chiuso** (`research/VAULT.md`,
  `research/src/vault.py`): nessun uso, nemmeno guardare. Lo apre una sola volta la sessione principale se la miscela passa condizione e revisione; per passare lì: rendimento netto positivo e Sharpe almeno la metà
  di quello dello sviluppo, stesso codice, nessuna ritaratura.

## Dati (nessuno nuovo)
* **F5**: `research/programma7/risultati_centottantaseiesima/settimane_riferimento.csv.gz` (colonna `netto`, 200% di esposizione come nella serie), tagliata al 2024; se manca, `settimane_F5.csv.gz` di `risultati_controllo_parita`.
* **Bitcoin**: candele a 1 giorno e funding veri di BTCUSDT dal pannello `research.programma6.seconda.pannello()` (tagliato al 31 dicembre 2024).

## La quota di Bitcoin (le 2 varianti, fisse)
Posizione lunga sul perpetuo BTCUSDT, **senza leva** (valore pari alla quota), dal lunedì 00:00 UTC (ordine all'apertura del lunedì) al lunedì dopo; funding vero pagato o incassato; costi: ordini a mercato 0,05% più
scarto 0,01% (BTC) a ogni apertura o chiusura; nessun interesse sui contanti.
* **A — quota fissa**: sempre lunga. Nessun ordine durante le settimane (la quota deriva; il riporto ai pesi di conto è lo spostamento fra le due parti, vedi limite).
* **B — con l'interruttore**: lunga solo se la chiusura di Bitcoin della domenica (ultimo giorno prima del lunedì) è **sopra la media semplice delle ultime 100 chiusure giornaliere** (compresa quella della domenica);
  altrimenti in contanti per la settimana. Un solo parametro (100 giorni), fissato qui; non si prova nessun'altra media.
Ether non è nella prova (si dice come limite: tenuto fuori per non gonfiare le varianti).

## La miscela (la cosa che si giudica)
Pesi fissi **80% F5, 20% quota di Bitcoin**, ribilanciati ogni lunedì (serie settimanale = 0,8·F5 + 0,2·quota; ognuna con le sue spese già dentro). **Limite scritto**: il riporto ai pesi fra le due parti
non costa nella serie (come nella 204); in A porta ordini piccoli su Bitcoin che qui non si contano. In più, **solo descrittivo e non per il giudizio**: gli stessi due calcoli con quota 10% e 35% (tabella della
sensibilità); e la differenza con la miscela 80/20 della 204 (A) sugli stessi lunedì.

## Cosa si misura e come si giudica
Contro F5 da sola sulle stesse settimane: rendimento composto l'anno; Sharpe su 52 settimane; discesa più grande; ogni anno 2021-2024 (in particolare il 2022: quanto costa il ribasso); guadagno medio nelle
settimane con Bitcoin sopra +5% e sotto −5% (stessa misura del perché); correlazione di F5 con la quota; esame in vigore (`asticella.esame`, sezione 7 di `research/programma6/ASTICELLA.md`) sulla serie della
miscela, con la probabilità di F5 da sola accanto.
**Condizione per dire la miscela promettente** (tutte, scritta prima): (1) Sharpe della miscela almeno 0,10 sopra quello di F5 da sola; (2) discesa più grande non più profonda di quella di F5 da sola;
(3) guadagno medio nelle settimane con Bitcoin sopra +5% più alto di quello di F5 da sola; (4) rendimento composto l'anno almeno l'80% di quello di F5 da sola; (5) ogni anno 2021-2024 positivo per la miscela;
(6) senza la settimana migliore della quota la miscela resta sopra F5 per Sharpe.
Se le due varianti passano, la scelta fra A e B non è del ricercatore: si riportano tutte e due.

## Conto delle prove
Miscela di serie già nel conto più una quota di Bitcoin tenuta (non è una famiglia di segnali): 2 varianti; la sessione principale conferma se contare una famiglia nuova («Bitcoin tenuto»).

## Cosa si consegna
`research/programma7/duecentocinquesima.py`, `RISULTATI_DUECENTOCINQUESIMA.md` (tabella F5, miscela A, miscela B; tabella per movimento di Bitcoin; sensibilità 10/35%),
`risultati_duecentocinquesima/settimane_A.csv.gz` e `_B` (colonna `netto`, indice in giorni), varianti in `research/trials/`. A schermo al massimo 20 righe. Nessun dato dopo il 31 dicembre 2024 letto né stampato.

## Riga del registro proposta
`205: BX: una quota di Bitcoin tenuto accanto a F5 (richiesta del proprietario del 12 dicembre): A 20% sempre, B 20% solo con Bitcoin sopra la media dei 100 giorni; miscela 80/20 ribilanciata ogni lunedì; sviluppo fino al 31 dicembre 2024, periodo chiuso dal 2025.`
