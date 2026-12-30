# Prova 224: un conto solo, le strategie di pochi giorni a turno sopra quelle sempre dentro

Scritta il 30 dicembre 2026, prima di calcolare qualunque versione. Idea del proprietario: usare tutte insieme le strategie in paper e demo sullo stesso conto, per guadagnare il più possibile.
Obiettivo: più dello SPY degli stessi giorni, con una discesa non peggiore.

## 0. Cosa è già noto a chi scrive (da leggere prima di credere al risultato)
* Ho letto i risultati di 118, 120, 203, 217, 218 e ho fatto la misura preliminare (`misura/`): rendimento, discesa e Sharpe di ogni strategia e le somiglianze, 2018-2024. **La scelta di chi sta a turno (20, 35, 88) non è alla cieca**: sono fra quelle con il rapporto
  guadagno/rischio più alto. Il controllo del caso (sezione 7) è lì per questo.
* Le 13 strategie sono nel paper o sul demo perché il loro passato era buono: il confronto con lo SPY è gonfiato. Il confronto più pulito è contro le parti uguali.
* Versioni di conti insieme già provate su queste strategie e questi anni: 26. Con questa prova 29. L'esame conta solo le 3 di questa prova (`stock/README.md`), ma la migliore di 29 può essere fortuna.
* Tutte hanno già visto il 2025-2026 da sole.

## 1. Perché dovrebbe funzionare
* Le strategie di calendario e di rimbalzo (20, 35, 88) stanno in mercato pochi giorni. Con le fette separate il loro denaro dorme negli altri giorni, e nel conto delle 217 e 218 si pagava debito anche per fette ferme.
  Un conto solo presta quel denaro a chi è dentro e lo riprende, a debito, solo nei loro giorni. I giorni di calendario sono noti in anticipo; il segnale della 35 è noto alla chiusura prima.
* Sei strategie sullo SPY con un freno fanno quasi la stessa scommessa: contarle una per una dà a quella scommessa più di metà del conto (versione B).
* Fonti: DeMiguel, Garlappi e Uppal 2009 (le parti uguali sono difficili da battere); López de Prado 2016, «Building Diversified Portfolios that Outperform Out of Sample» (quote per gruppi simili); Moreira e Muir 2017 (rischio costante). Citate a memoria.
* Cosa cambia rispetto alle prove già fatte: non si accende e non si spegne nessuna strategia guardando il passato o il clima (217, 218); le posizioni si sommano in un conto solo e il debito si paga solo sui soldi davvero presi a prestito (217 e 218: fetta per fetta);
  non è una miscela di serie con pesi stimati (120, 203).

## 2. Strategie, dati, periodo
* **Undici su fondi quotati**: 20, 35, 50, 56, 60, 61, 88, 96, 116, 153, VIX (prova 34). Comprabili con 10.000 $.
* **176**: solo nella versione C. **13**: fuori da tutte le versioni per il capitale: dentro un conto insieme avrebbe 50 $ o meno per titolo su 100 titoli, e le vendite allo scoperto vogliono azioni intere. Resta nel paper com'è.
* Posizioni: `posizioni.py` (per ogni strategia e strumento, quota di notte e di giorno), dalle regole e dal codice delle singole prove, nessun segnale ritoccato. 176: serie netta con commissione e tasse, `stock/ricerca/dati/p218/serie_176.csv`, dal 2/1/2018 (prima non c'è).
* Prezzi: gli stessi file delle prove (SPY, QQQ, IEF, TLT, GLD, DBC, UUP), con dividendi. Contanti: `ricerca/contanti.py`. Niente dopo il 31/12/2024; niente dati nuovi.
* **Periodo giudicato**: dal 2/5/2016 (servono 63 giorni per il moltiplicatore) al 31/12/2024, uguale per versioni e confronti. 2016 parziale.
* **Controllo di parità, prima di tutto**: ogni strategia da sola, posizioni per prezzi con le sue spese, il suo debito e i suoi interessi, deve ridare la serie salvata: correlazione almeno 0,998 e rendimento annuo entro 0,5 punti. Se no ci si ferma e si scrive in `AMBIGUITA_224.md`.

## 3. Come si decide e quando
* Il conto ha due momenti, apertura e chiusura. In ciascuno l'obiettivo per strumento è la somma delle quote che le strategie chiedono **in quel momento con la loro regola**, per la loro quota nel conto; si manda un solo ordine per strumento, la differenza.
  Quello che una compra e un'altra vende si annulla e non paga spese.
* Quote interne di ogni strategia: esattamente le sue (60 fino a 150%, 116 fino a 125%, gamba della 61, IEF al 100% della 153).
* **Moltiplicatore del conto** `m`, uguale per tutte le versioni e le parti uguali: a fine mese (D), volatilità dello SPY degli ultimi 63 giorni fino a D-1 divisa per la volatilità negli stessi giorni del conto a m = 1 (posizioni davvero chieste, prima delle spese). Vale da D+2.
* **Tetto**: in ogni momento la somma dei valori assoluti di tutte le posizioni (già unite) non supera 1,9 volte il conto; se supera, si riducono tutte in proporzione. Controllo anche in chiusura con i prezzi: sopra 2 si rientra a 1,9 al momento dopo.
* Nessuno stop, nessuna soglia sul risultato, nessuna accensione o spegnimento dal passato.

## 4. Spese e capitale
* Scarto per lato sul solo scambio netto: 0,02% SPY e QQQ, 0,05% IEF, TLT, GLD, DBC, UUP (`stock/README.md`, senza contare sulle aste); tassa SEC e FINRA sulle vendite; prestito 3% l'anno sulle posizioni corte.
* Debito 6,75% l'anno su 360 giorni di calendario sulla parte comprata oltre il 100% tenuta di notte; il ricavato dei corti non riduce il debito. Contanti: `max(0, 1 - comprato)` al tasso dei buoni del Tesoro.
* Conto di 10.000 $: allo scoperto azioni intere, comprato anche a frazioni; margine minimo di Alpaca controllato ogni giorno; conto mai sotto zero.
* Si riporta: scambio più piccolo e posizione corta più piccola in dollari, e quante volte un arrotondamento ad azioni intere cambia una posizione di oltre il 20%.

## 5. Versioni (tre, nessun'altra)
| Versione | Quote prima di m |
|---|---|
| **A (fissata), a turni** | sempre dentro il «fondo»: 50, 56, 60, 61, 96, 116, 153, VIX, 1/8 ciascuna. Sopra, solo quando la loro regola li ha in mercato: 20, 35, 88, **1/3** ciascuna (in più, non tolto al fondo) |
| B, per famiglie | quattro famiglie con 1/4 ciascuna, in parti uguali dentro: freno (50, 56, 60, 96, 116, VIX); borsa sempre dentro (61, 153); calendario (20, 88); rimbalzo (35). Nessuna aggiunta |
| C, tutte insieme con la notte | come A, più la 176 sopra, di notte, con lorda 50% del conto (25% comprato, 25% venduto). La 176 non si riduce per il tetto: si riducono le altre |

C vale solo con ordini d'asta (conto da 30.000 $, prova 193): con 10.000 $ ha 100 $ per titolo. Si scrive quanti titoli a quel prezzo non si possono comprare interi. **A e B non dipendono dalla notte.**

## 6. Confronti (stessi giorni, stesso motore, stesse spese)
1. **SPY** comprato e tenuto.
2. **La migliore da sola**: fra le 11, quella con il rendimento annuo più alto sul periodo giudicato, rifatta dal motore con la sua leva (senza m). Per C si confronta anche con la 176 da sola sul 2018-2024.
3. **Parti uguali in un conto solo** (U): le 11 a 1/11, stesso m, stesso tetto. Per C: U più la 176 allo stesso modo di C.
4. **La migliore alla stessa discesa**: la migliore da sola con un moltiplicatore fisso (al massimo 2, con il debito) che porta la sua discesa massima a quella della versione.
* Solo informazione: parti uguali a fette separate (come nella 217); ogni versione con m = 1.

## 7. La lettura (scritta prima)
A passa solo se sono vere **tutte**:
1. **SPY**: rende più dello SPY (annuo composto) con discesa massima non peggiore;
2. **migliore da sola**: rende di più con discesa non peggiore, oppure almeno quanto lei con discesa più piccola di almeno 5 punti;
3. **parti uguali**: annuo più alto, Sharpe oltre i contanti più alto, discesa non peggiore;
4. **stessa discesa**: annuo più alto della migliore portata alla stessa discesa;
5. **due probabilità di battere lo SPY almeno 0,80**: `prova_001/esame.py` con `contanti=`, `n_versioni=3`, `sharpe_versioni=` di A, B, C (a) `probabilita_di_battere_lo_spy`; (b) probabilità con lo sconto della serie differenza da SPY, senza `contanti=`, con gli Sharpe delle tre differenze;
6. **esame intero** (`ricerca/giudizio.py`): al massimo un anno in perdita oltre gli interessi, t robusto da 3, probabilità da 0,80, netto positivo;
7. **controlli**, con 1 e 3 ancora veri in ognuno (le stesse condizioni applicate anche ai confronti): (a) ogni ordine una seduta più tardi; (b) scarto e tasse doppi; (c) tolte le 60 sedute consecutive in cui A ha guadagnato di più rispetto a U (tolte a tutti);
8. **il caso**: (a) tutte le 165 scelte possibili di 3 strategie a turno fra le 11 (le altre 8 nel fondo a 1/8): lo Sharpe di A è almeno al 95° percentile; (b) 200 giri (seme 224) in cui i segnali di 20, 35 e 88 scorrono in tondo di un numero a caso di sedute (almeno 63): lo Sharpe di A è almeno al 95° percentile.

B e C si riportano con le condizioni 1-7 (per B il caso: 200 assegnazioni a caso delle 11 alle famiglie con le stesse grandezze, seme 224); **non possono prendere il posto di A**.
**Se A non batte U** (condizione 3) lo si scrive chiaro e la proposta è la cosa semplice, U, ma solo se U passa 1, 5 e 6 (n_versioni=3); se non passa neanche U, non si propone niente.

**Si riporta accanto**: anno per anno di A, B, C, U, migliore da sola e SPY; anni in perdita; A senza ciascuna delle 11 (con U senza la stessa); esposizione media e massima di giorno e di notte, m, debito e spese in punti l'anno, scambi risparmiati unendo le posizioni; contributo per strategia; C senza la 176 (che è A) e sul solo 2018-2024.

## 8. Il 2025-2026
Si apre una volta sola, per una sola versione (A; oppure U se è la proposta), solo se ha passato quanto sopra e backtest-auditor scrive PASS; lo apre la sessione principale, stesso codice, dal 1/1/2025 all'ultimo mese intero disponibile (i segnali usano il passato come storia).
Passa se: rende più dello SPY degli stessi giorni con discesa non peggiore; rende più di U (per A); Sharpe oltre i contanti almeno la metà di quello del periodo giudicato. Si riporta, senza farne condizione, il confronto con la migliore da sola scelta sul 2016-2024.
**Il 2025-2026 di queste strategie è già stato visto**: un esito buono non è una conferma. La conferma vera è in avanti, nel conto paper.

## 9. Cosa la fa fallire e cosa resta fuori
Una sola condizione falsa. Nessuna quota, finestra o tetto si ritocca dopo i risultati. Consegna: `calcolo_224.py`, `AMBIGUITA_224.md` (prima di ogni rendimento), `RISULTATI_224.md`, `varianti_224.csv`, serie giornaliere in `risultati_224/`. Ordini veri e orari del conto paper non fanno parte di questa prova.

## 10. Aggiunta della sessione principale (30 dicembre 2026, prima di ogni calcolo)
* La 13 fuori dal conto insieme per il capitale: sì. Nel paper resta com'è.
* Se A non batte U, U si può proporre solo se passa anche lei 1, 5 e 6, **e** se la condizione 1 resta vera nei controlli 7a, 7b e 7c (qui le 60 sedute migliori sono quelle di U contro lo SPY). Per U gli esami contano **4 versioni** (A, B, C e U):
  è una seconda occasione e va pagata. Niente altre alternative.
* Il confronto con U nella condizione 3 e quello con lo SPY si scrivono anche per ogni anno.
