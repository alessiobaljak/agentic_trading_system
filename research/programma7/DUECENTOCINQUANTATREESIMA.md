# Prova 253 — CG: F5 e G1 con l'esposizione secondo la correlazione media fra le monete

Bozza di strategy-scout del 17 dicembre 2026 (libreria del proprietario, parte generale: LIB-0994, 0051, 0055), **scritta prima di ogni calcolo**: nessun rendimento di F5 o di G1 messo accanto
alla correlazione, nessun grafico. La esegue strategy-researcher (prima in verifica); giudizio di backtest-auditor se promettente. **Variante di F5 e di G1: entra accanto, mai al suo posto.**

## 1. Il perché
* **Il problema vero di F5 al 300% è il rischio che viene «da tutto il paniere»** (prova 187, `MIGLIORARE_F5.md` voce 3; testo della prova 237): le monete lunghe e le corte si muovono insieme
  nei giorni di panico e di rialzo violento, e lì scattano gli stop. La misura più diretta di «si muovono tutte insieme» è la **correlazione media fra le monete**, che nessuna prova ha usato
  (`--cerca` del 17 dicembre: correlazion, dispersione, pairwise: nessuna prova la usa come regolatore; la 237 usa la matrice solo per i pesi dentro il paniere e **peggiora**, −0,27 punti a settimana).
* **Non è la volatilità**: le prove 42 (F6), 92 (clima), 155 (DVOL) e 173 (volatilità a bersaglio) hanno già provato a **tenere meno quando il mercato è agitato** e hanno tolto rendimento
  («G1 rende di più proprio nei giorni agitati», prova 173; F6: Sharpe 1,71 contro 1,93). La correlazione fra le monete è un'altra cosa: può essere alta in un mercato calmo (tutte in lenta salita)
  o bassa in un mercato agitato (ognuna per conto suo). Per questo **le due direzioni sono tutte e due scritte prima** (A e B), e la prova 173 fa pensare che il freno «a correlazione alta» da solo
  possa fallire come gli altri: non si sa quale vale, è per questo che si prova.
* **Fonti**: Pollet e Wilson, «Average correlation and stock market returns», Journal of Financial Economics 2010 (la correlazione media fra titoli prevede il rendimento e il rischio del
  mercato); Driessen, Maenhout e Vilkov, «The price of correlation risk», Journal of Finance 2009; Brunnermeier, Nagel e Pedersen, «Carry trades and currency crashes», NBER Macroeconomics Annual 2008
  (LIB-0055: il carry crolla quando salgono le correlazioni e la liquidità sparisce; F5 **è** un carry, il funding); Menkhoff, Sarno, Schmeling e Schrimpf, «Carry trades and global foreign exchange
  volatility», Journal of Finance 2012 (LIB-0051). LIB-0994 («How to improve commodity momentum using intra-market correlation») è il titolo che ha dato l'idea: **il riassunto non è stato letto**, la regola
  qui sotto è nostra, non la sua.
* **Chi perde dall'altra parte**: quando le monete salgono tutte insieme, la folla con la leva sulle monete con funding alto (il lato corto di F5) è liquidata o richiamata: è il momento dei tre stop. Se
  la correlazione media lo avverte prima, un'esposizione ridotta evita la perdita; se invece F5 guadagna di più quando la correlazione è alta (la folla paga di più), B la porta sopra.
* **Stima onesta su 1.000 USDT**: probabilità **0,08** (quattro prove vicine hanno fallito dal lato del freno); se passa: +5 punti l'anno su F5 (+50 USDT). **Atteso circa 4 USDT l'anno.**

## 2. Dati (nessun dato nuovo)
`vault.pannello_sviluppo()` (mai oltre il **31 dicembre 2024**): `close`, `funding`, universo di F5/G1. Il segnale delle due strategie e il motore **non cambiano**: cambia solo un moltiplicatore.

## 3. Il moltiplicatore (fisso)
* **Misura `ρ̄`**: ogni lunedì k per F5 (ogni giorno t per G1), sui rendimenti logaritmici giornalieri dei **30 giorni pieni prima** (k−30 … k−1); le monete dell'universo di quel giorno con almeno 25
  rendimenti validi; `ρ̄` = media delle correlazioni di Pearson fra tutte le coppie (a coppie con almeno 25 giorni in comune; meno di 20 monete valide → quel giorno `m = 1`, si conta).
* **Mediana di riferimento**: la mediana dei valori di `ρ̄` delle **52 settimane (F5) / 365 giorni (G1) precedenti** (solo valori già noti); meno di 26 settimane / 180 giorni → `m = 1`.
* **A (freno quando sono tutte correlate)**: `m = 0,5` se `ρ̄` > mediana, altrimenti `m = 1`.
  **B (freno quando sono scollegate)**: `m = 0,5` se `ρ̄` < mediana, altrimenti `m = 1`.
* **Applicazione**: tutti i pesi della settimana (F5) o del giorno (G1), lunghi e corti insieme, × `m`; le quantità restano ferme fino alla prossima decisione; la **variazione di esposizione** si paga
  come ogni altra variazione (ordine limite come la 56). Il resto è la strategia com'è: stessi lunedì (F5) o stessi giorni (G1), stesse monete, banda, pesi, 200% (ogni lato 100%), funding vero e costi
  confermati (0,05% a mercato, 0,02% a limite, scarto 0,01% su BTC, ETH e SOL e 0,02% sulle altre).
* **Le prove sono 4**: F5-A, F5-B, G1-A, G1-B. Conto delle prove **+4** (stessa famiglia di F5 e di G1). Nessuna soglia diversa da 0,5, 30 giorni, mediana a 52 settimane / 365 giorni.

## 4. Periodo
F5: dal lunedì 4 gennaio 2021 all'ultimo lunedì la cui settimana finisce entro il 31 dicembre 2024 (208 settimane circa). G1: dal 4 gennaio 2021 al 31 dicembre 2024. Poi **periodo chiuso** (`research/VAULT.md`).

## 5. Cancello 0 (prima di ogni rendimento)
Le monete e i lati sono quelli di F5/G1 per costruzione (quota sullo stesso lato 100%, **non** è motivo di stop). Il cancello guarda **che `ρ̄` non sia la volatilità con un altro nome** e che il moltiplicatore cambi davvero:
1. Correlazione per rango (Spearman, sulle settimane/giorni) di `ρ̄` con l'esposizione di **F6** (prova 42: 0,30/σ della serie di F5 delle 13 settimane prima, al massimo 2) per F5, e con quella di **VB** (prova 173) per G1:
   **si ferma («è il freno sulla volatilità, già bocciato») se |ρ| ≥ 0,70**.
2. Quota delle settimane/giorni con `m = 0,5`: fra 35% e 65% (altrimenti la mediana non separa: si ferma e si dice); numero di cambi di `m` l'anno (se oltre il 50% dei lunedì cambia stato si scrive «spese dei cambi alte»).
3. Descrittivo: correlazione con la volatilità media a 30 giorni delle 100 monete e con il rendimento di Bitcoin dei 30 giorni prima.

## 6. Cosa si misura e «promettente»
Per ciascuna delle 4 prove contro la base **sulle stesse settimane/giorni**: composto, Sharpe, volatilità, discesa a fine settimana, ogni anno 2021-2024, spese e funding, differenza con la base (media, t robusto di Newey e West),
conto senza la settimana migliore, esame in vigore `asticella.esame(nuove, candidate)["candidate"][nome]["in_vigore"]`, e **al 300% con lo stop del conto vero** (stesso motore della prova 187) numero di stop e discesa.
F5 di confronto solo dal motore o da `research/programma6/risultati_controllo_parita/settimane_F5.csv.gz`; G1 dalla serie «57 G1» di `asticella.serie_nuove()`.
**Controllo contro il caso**: 100 giri (semi = numero della prova + i) con **gli stessi valori di `m` messi in settimane/giorni mescolati a caso**; percentile dello Sharpe della variante vera.
**Promettente** (tutte, per almeno una delle 4): 1. Sharpe almeno **0,10 sopra** la base sulle stesse settimane; 2. discesa a fine settimana non più profonda; 3. differenza con la base positiva nel composto, in almeno
3 anni su 4 e anche senza la settimana migliore; 4. sopra il **95° percentile** del caso; 5. cancello 0 passato; 6. al 300%: stop non più numerosi; 7. esame in vigore come la base (se la base da sola non lo passa, vale la regola
delle compagne del 15 dicembre: la variante non deve peggiorare la base su nessun criterio). Promettente non vuol dire valida: la giudica backtest-auditor; il periodo chiuso non si apre prima.

## 7. Cosa si consegna
`research/programma7/<nome>.py`, `RISULTATI_<nome>.md`, serie settimanali/giornaliere delle 4 prove e delle basi sugli stessi periodi (colonna `netto`, solo sviluppo, `vault.controlla_serie` prima di salvare),
la serie di `ρ̄` e di `m`. A schermo al massimo 20 righe. Nessun dato dopo il 31 dicembre 2024.

## Riga del registro proposta
`CG: F5 e G1 con l'esposizione dimezzata quando la correlazione media delle 100 monete (30 giorni) è sopra (A) o sotto (B) la sua mediana di un anno (Pollet-Wilson 2010, Brunnermeier-Nagel-Pedersen 2008; LIB-0994); sviluppo fino al 31 dicembre 2024, periodo chiuso dal 2025.`

## Nota della sessione principale (17 dicembre 2026)
Regole di strategy-scout (libreria del proprietario del 17 dicembre, Pollet e Wilson 2010, Brunnermeier, Nagel e Pedersen 2008; strategy-scout), committate dalla sessione principale prima di ogni calcolo (bozza: `bozze/regole_correlazione_fra_monete_2026-12-17.md`).
F5 di confronto: dal suo motore sugli stessi giorni, o `programma6/risultati_controllo_parita/settimane_F5.csv.gz`; mai
`programma6/risultati_ventiquattresima/settimane_F5.csv.gz` (voce P44 del backlog). Solo il periodo di sviluppo (`research/VAULT.md`).
