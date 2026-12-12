# Prova 189 (RB) — il rischio al ribasso fra le monete, a settimana come F5

Regole di strategy-scout, 12 dicembre 2026 (giro delle 08:17), **scritte prima di ogni calcolo**; numerate e committate dalla sessione principale il 12 dicembre.
La esegue strategy-researcher (prima in modalità verifica); giudizio di backtest-auditor. Non tocca il registro.

## Il perché
* **Studi**: Ang, Chen e Xing, «Downside Risk», Review of Financial Studies 19(4), 2006: le azioni che cadono di più quando il mercato cade rendono di più in media (circa 6% l'anno
  fra il quinto alto e il basso, misura: beta nei giorni di mercato in calo meno beta di sempre). Harvey e Siddique, «Conditional Skewness in Asset Pricing Tests», Journal of Finance 55(3), 2000:
  chi ha la co-asimmetria bassa (si muove male quando il mercato si muove male) è pagato di più. Numeri da riverificare sui testi: li conosco da riassunti.
* **Ragionamento (chi perde dall'altra parte)**: chi tiene monete che crollano insieme al mercato soffre nel momento peggiore, e vuole essere pagato; chi vende quella protezione (monete che
  tengono nei crolli) la paga cara. È un premio per il rischio di crollo, non un indicatore sul prezzo. In crypto la «lotteria» (G2) e i rialzi estremi pagano male, quindi il segno potrebbe
  invertirsi: **il segno è fissato qui dagli studi (long il rischio al ribasso alto); il segno opposto non si prova, e se la prova esce molto negativa non si ribalta** (sarebbe una prova nuova, conta in N).
* **Non è già provata**: `--cerca` su `ribasso`, `coskew`, `Ang`, `Harvey`, `idiosincr`, `coda`, `beta`: B1 (prova 52) usa il beta pieno sul Bitcoin (Frazzini-Pedersen, scommessa contro il beta,
  Sharpe 0,53, corretto 0,01, correlazione con F5 −0,06); EMI/EWIL (117) usano salita dal minimo e crollo dal massimo; nessuna usa il beta dei soli giorni di mercato in calo né la co-asimmetria.
* **Perché lo provo anche se B1 è fallita**: la fonte del vantaggio è diversa da B1 (momento del rischio, non il livello); sono due misure fissate in anticipo, non un ritocco di B1.
* **Stima onesta (1.000 USDT l'anno)**: se riesce, +30 punti l'anno (+300 USDT; B1 senza esame ha fatto +25,6%); probabilità 0,04 (due prove sorelle, premio che nelle azioni è sceso dopo la pubblicazione,
  in crypto B1 è fallita). **Atteso circa 12 USDT**. Si somma a F5 e G1 solo se la correlazione con loro è bassa (attesa vicino a zero come B1).

## Periodo di sviluppo e periodo chiuso (regola del proprietario dell'11 dicembre)
* **Sviluppo: dal primo lunedì con 180 giorni di storia (circa luglio 2021) ai lunedì con settimana finita entro il 31 dicembre 2024.** Dal 1° gennaio 2025: **periodo chiuso** (`research/VAULT.md`,
  `research/src/vault.py`): nessun uso, nemmeno guardare. Lo apre una sola volta la sessione principale se la prova passa esame e revisione; per passare lì: rendimento netto positivo e Sharpe almeno
  la metà di quello dello sviluppo, stesso codice, nessuna ritaratura.

## Dati (tutti già nel pannello; nessuno nuovo)
Pannello giornaliero `programma6.seconda.pannello()` (rendimenti giornalieri, funding vero, universo di 100 monete del lunedì `ps["U"]`), volatilità a 30 giorni `ot.sigma_30`, motore della 174 e
costruzione della 52 (`cinquantaduesima.py`) per la parte delle settimane e delle spese. Nota: `research/data` risulta in ricostruzione (`docs/SESSION_STATE.md`): se il pannello non c'è, si ferma al
cancello 0 e lo si scrive.

## Il segnale (fissato)
Ogni lunedì 00:00 UTC, con i soli dati fino alla domenica prima:
* **Mercato** m = media semplice dei rendimenti giornalieri delle monete dell'universo di quel giorno (anche la moneta stessa: effetto piccolo, lasciato).
* **Finestra** = gli ultimi 180 giorni; la moneta entra solo con almeno 150 giorni validi, altrimenti resta fuori.
* **A — rischio al ribasso relativo (Ang-Chen-Xing)**: β⁻ = cov(r, m) / var(m) calcolati solo sui giorni con m sotto la media di m nella finestra; β = su tutti i giorni; segnale = β⁻ − β.
  Long il 20% più alto, short il 20% più basso (entrata nel 20%, uscita sotto il 40%, come F5).
* **B — co-asimmetria (Harvey-Siddique)**: ε = r − media(r), μ = m − media(m); coskew = media(ε·μ²) / (radice(media(ε²)) · media(μ²)). Long il 20% più **basso**, short il 20% più alto.
Pesi, costruzione: **come F5** (inverso della volatilità a 30 giorni, ogni lato 100% del conto, esposizione 200%, quantità ferme dal lunedì al lunedì, ordini limite come la 56, funding vero, costi confermati:
0,05% a mercato, 0,02% a limite, scarto 0,01% su BTC, ETH, SOL e 0,02% sulle altre). Nessuna regola di ripartenza (non c'è stop sul conto a 200%; se la 174 lo ha, si usa la stessa regola, scritta nei risultati).

## Le 2 varianti (fisse, nessun'altra)
A e B come sopra. Non si provano altre finestre (90, 365), altri quinti, il segno opposto, il beta sul Bitcoin al posto della media.

## Cancello 0 (prima di ogni giudizio, descrittivo e senza guardare i rendimenti)
Quante monete per lunedì hanno il segnale; quota di monete in comune fra la lista di A e quella di F5 e G1 (se sopra 60%, la prova è F5 con un altro nome: si ferma e si scrive).

## Esame
`asticella.esame` (in vigore: Sharpe corretto da 0,80 con le famiglie, ogni anno positivo, t da 3, t robusto, settimane efficaci, V simmetrica senza le bocciate) sulle serie settimanali nette di A e B.
**Anni**: il 2021 conta solo da luglio; si dice. In più: correlazione con F5 e con G1 sugli stessi lunedì, Sharpe dopo F5 (come la 180); beta verso il Bitcoin del netto; spese e funding l'anno; il conto
senza la settimana migliore e senza il 2021. **Promettente solo se** supera l'esame, la correlazione con F5 è sotto 0,3 e regge senza la settimana migliore.

## Conto delle prove
Famiglia nuova («rischio al ribasso»), 2 varianti: conto +2, N +1 (la sessione principale conferma con `asticella.py`).

## Cosa si consegna
`research/programma7/centottantanovesima.py`, `RISULTATI_CENTOTTANTANOVESIMA.md`, `risultati_centottantanovesima/` (settimane_A, settimane_B; colonna `netto`), varianti in `research/trials/`. A schermo al massimo
20 righe. Nessun dato dopo il 31 dicembre 2024 letto né stampato.

## Riga del registro proposta
`189: RB: il rischio al ribasso fra le monete, a settimana come F5 (Ang-Chen-Xing 2006, Harvey-Siddique 2000): A beta dei giorni di mercato in calo meno beta pieno, B co-asimmetria; finestra 180 giorni, quinti, pesi di F5; sviluppo fino al 31 dicembre 2024, periodo chiuso dal 2025.`
