# Prova 216 (PF) — F5 con le sue «leve» (finestra del funding, banda, pesi) scelte ogni lunedì fra centinaia di combinazioni, col solo passato

Regole di strategy-scout del 13 dicembre 2026 (mattina), scritte prima di ogni calcolo; numero confermato e committate dalla sessione principale lo stesso giorno (bozza in `bozze/regole_f5_parametri_in_avanti_2026-12-13.md`).

Bozza dello scout del 13 dicembre 2026 (mattina), **scritta prima di ogni calcolo**. La esegue strategy-researcher (modalità verifica prima); giudizio di backtest-auditor se
promettente. **Variante strutturale di F5**: entrerebbe accanto a F5, mai al suo posto. Numero provvisorio.

## Il perché
* **Parola del proprietario (13 dicembre)**: «provare diverse centinaia di combinazioni di leve, non avere un approccio così statico». La 213 (A) lo fa con i **moltiplicatori del peso**
  su 6 ingredienti; qui si fa con le **definizioni stesse di F5** (segnale, banda, pesi), che oggi sono fisse dal 2021 (sette giorni, 20/40, inverso della volatilità a 30 giorni).
* **Fonte**: Bailey, Borwein, López de Prado e Zhu, «The Probability of Backtest Overfitting», 2014-2017 (si sceglie in avanti e si giudica fuori campione; la ricerca è parte della
  strategia); Harvey e Liu, «Backtesting», JPM 2015. Il difetto dichiarato: scegliere la migliore del passato in crypto non ha battuto il caso nella 182 (WF, indicatori) e nella 48
  (R1); qui la differenza è che le combinazioni sono tutte **ragionevoli versioni dello stesso vantaggio** (funding estremo), quindi il rumore dei parametri è più piccolo che nel
  caso degli indicatori. Il tipo di errore resta possibile: probabilità bassa, detto prima.
* **Non già provato** (`--cerca` finestra del funding, banda, combinaz, walk: nessuna F5 con parametri che si scelgono in avanti; 89 cambia l'esposizione, 178 la leva, 186 il segnale,
  212 e 213 i pesi con la forza del segnale). Chi perde dall'altra parte: invariato (folla con leva sulla moneta con funding estremo); cambia quanto dura il funding che conta
  (3 giorni nei periodi veloci, 21 in quelli lenti).
* **Stima onesta su 1.000 USDT**: se riesce, +8 punti l'anno su F5 (circa +80 USDT con F5 al 300%: da verificare coi pesi); probabilità 0,07; **atteso circa 5 USDT l'anno**.

## Periodo
Sviluppo dal lunedì 4 gennaio 2021, settimane finite entro il 31 dicembre 2024; le 52 settimane prima servono per scegliere. Dal 1° gennaio 2025: **periodo chiuso** (`research/VAULT.md`).

## Base: F5 com'è (riferimento, ricalcolato)
Motore della 174 come nella 186, 206, 212, 213: `pan = sc.pannello()`, `ps = te.pannello_settimane(...)`, `S7 = se.funding_7(pan, lun)`, `sig = ot.sigma_30(pan, lun)`,
`W5 = vq.pesi_banda(np.where(np.isfinite(sig), -S7, np.nan), ps["U"], sig)`: 100 monete, entrata nel 20%, uscita sotto il 40%, pesi inverso della volatilità, esposizione 200%, quantità
ferme dal lunedì al lunedì, ordini limite come la 56, funding vero, costi confermati (0,05% a mercato, 0,02% a limite, scarto 0,01% su BTC, ETH, SOL; 0,02% le altre).

## Le combinazioni (fisse, 135)
Il segnale ct di ogni moneta ogni lunedì, noto con i dati fino alla domenica; il resto del conto è quello di F5 con `vq.pesi_banda` o l'equivalente con i parametri qui sotto.
* **Finestra del funding** (somma del funding delle ultime w giornate piene): w ∈ {3, 7, 14, 21, 28}.
* **Banda** (entrata nel quantile estremo / uscita oltre): (10%, 30%), (20%, 40%) [F5], (25%, 50%).
* **Volatilità per i pesi**: σ a 14, 30 o 60 giorni (stessa definizione di `ot.sigma_30` con la finestra cambiata).
* **Un secondo ingrediente nel segnale**: nessuno [F5]; oppure il rango del funding combinato con il rango del rendimento a 7 giorni cambiato di segno (il segno è fissato: ct = rango(−S_w)·0,5 + rango(−rendimento 7 giorni)·0,5); oppure con il rango del rendimento 28 giorni
  cambiato di segno (50/50).
5 × 3 × 3 × 3 = **135 combinazioni** (la bozza diceva 135: errore di conto, corretto prima del calcolo dalla verifica del 13 dicembre); quella con (7, 20/40, σ30, nessuno) è F5. Tutte con esposizione 200% e quantità ferme una settimana.

**Prima del primo lunedì con almeno 52 settimane finite di posizioni di F5** (circa fine agosto 2021) A e B usano F5, come nella 213
(chiuso prima del calcolo, 13 dicembre). Le altre letture minori in `risultati_duecentosedicesima/VERIFICA.md`.

## Le 2 varianti (fisse)
* **A — la migliore del passato**: ogni lunedì k si sceglie la combinazione con lo **Sharpe più alto sulle 52 settimane finite prima di k** (rendimenti netti dei costi **della combinazione
  da sola** ricalcolati con `te.conto`; a parità la prima nell'elenco) e si usano i suoi pesi per la settimana k. Il costo vero del cambio di combinazione si paga (i pesi cambiano).
* **B — la media delle migliori**: ogni lunedì i pesi sono la **media dei pesi** delle 10 combinazioni con lo Sharpe più alto sulle 52 settimane prima (meno rumore della scelta);
  ogni lato riportato a somma 1.
Nessuna scelta dal risultato.

## Cancello 0
Contro F5: media sulle settimane di ½·Σ|peso variante − peso F5| (sotto il 5% del capitale: quasi F5, si ferma e si scrive); quante combinazioni diverse A sceglie in 4 anni e quante volte
cambia (se sempre la stessa: F5 con un altro nome, si ferma); quota di monete sullo stesso lato di F5 (a caso circa 25%, qui attesa alta: si riporta, il confronto è con F5 stessa);
giro medio contro F5. Si riporta anche lo Sharpe di ognuna delle 135 combinazioni **da sola** sullo sviluppo (distribuzione, non una scelta): se F5 è fra le prime 5% si scrive (la
scelta fissa del 2021 era già buona).

## Cosa si misura e come si giudica
Per F5 ricalcolata, A e B: composto l'anno, Sharpe a 52 settimane, discesa, ogni anno 2021-2024, spese e funding l'anno, giro medio, differenza settimana per settimana con F5
(media e t robusto), esame in vigore (`asticella.esame`) con F5 da sola accanto, conto senza la settimana migliore.
**Controllo contro il caso**: 200 giri (semi 216+i) in cui ogni lunedì la combinazione è estratta a caso fra le 135 (A) o 10 a caso (B); percentile dello Sharpe.
**Condizione per dire promettente** (tutte, scritta prima): (1) Sharpe di almeno 0,10 sopra quello di F5; (2) discesa più grande non più profonda di 3 punti rispetto a F5; (3) differenza con
F5 positiva in almeno 3 anni su 4 e anche senza la settimana migliore; (4) Sharpe sopra il 95° percentile dei 200 giri; (5) cancello 0 passato.

## Conto delle prove
Famiglia di F5, 2 varianti: conto +2, N invariato (la sessione principale conferma). La ricerca fra le 135 è dentro la procedura, non conta come prove separate.

## Cosa si consegna
`research/programma7/duecentosedicesima.py` (provvisorio), risultati, trials; indice dei giorni, colonna `netto`; a schermo 20 righe; nessun dato dopo il 31 dicembre 2024.

## Riga del registro proposta
`216: PF: F5 con finestra del funding, banda, volatilità e secondo ingrediente scelti ogni lunedì fra 135 combinazioni con le 52 settimane prima (idea del proprietario del 13 dicembre;
Bailey e altri 2014): A la migliore, B la media delle 10 migliori; sviluppo fino al 31 dicembre 2024, periodo chiuso dal 2025.`
