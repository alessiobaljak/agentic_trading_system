# Prova 241: ambiguità chiuse prima del calcolo
Scritte il 2026-12-30 16:52:48 UTC, prima di calcolare qualunque rendimento (tutte e cinque le prove insieme, 238-242).

## Letture comuni (valgono per tutte e cinque)
1. **Ordini solo quando il segnale cambia.** Le quote si fissano all'apertura in cui la posizione cambia e restano ferme (niente ribilanciamento ogni giorno): la leva fra un ordine e l'altro si muove con il prezzo.
2. **Misura della posizione**: frazione x del valore del conto all'apertura, al netto dello scarto di quell'ordine (x = 1 non crea debito). Quote frazionarie (comprate, Alpaca le ammette).
3. **Stato al 1 gennaio 2016**: la regola gira dal primo giorno in cui le medie esistono; il conto parte il 31/12/2015 con 10.000 $ e, se in quel momento la regola tiene una posizione, la apre a quella chiusura pagando le spese. Così nessun regalo dal salto del primo giorno e nessun vantaggio rispetto allo SPY.
4. **Confronto SPY**: variazione giornaliera di `Adj Close` sugli stessi giorni, senza spese (a favore del confronto). Per le versioni su QQQ il confronto resta lo SPY.
5. **Prezzi**: esecuzione a `Open x Adj Close / Close`; i dividendi entrano così (reinvestiti nel prezzo rettificato).
6. **Contanti**: la parte ferma prende `contanti.py` per giorno di borsa (file già in casa `p61_fred_DTB3.csv`, dal 2006: prima del 2006, solo nelle informazioni 1993-2015, i contanti rendono zero). Nessun dato scaricato.
7. **Dove sta ogni costo di `stock/README.md`** (in `prova_238/motore.py`):
   * commissione Alpaca 0: nessuna voce;
   * tassa SEC 20,60 $ per milione venduto: `SEC`, su ogni vendita;
   * tassa FINRA 0,000166 $ per azione, al massimo 8,30 $: `FINRA`, su ogni vendita;
   * scarto 0,02% per lato (SPY e QQQ): `SCARTO`, su ogni ordine;
   * asta d'apertura 0,0043 $ per azione per lato (misura 193): `ASTA`, contata in aggiunta allo scarto (lettura prudente: l'ordine all'apertura può finire in asta);
   * fuori seduta 0,10%, corti e loro margine, debito compensato dal ricavato: non si applicano (nessun corto, nessun ordine fuori seduta);
   * dividendi: nel prezzo rettificato;
   * debito 6,75% su 360 giorni: `DEBITO`, sui giorni di calendario, sul contante negativo;
   * margine dei lunghi su fondi quotati 30%: `MARGINE`, controllato a ogni chiusura, con riduzione forzata alla chiusura.
8. **Segnale rimescolato**: si sposta in cerchio, dentro il 2016-2024, la serie giornaliera delle posizioni volute (già con il ritardo di un giorno), di k giorni con k uniforme fra 1 e n-1, seme = numero della prova; stesse spese e stesso motore; si conta quante volte su 100 valgono insieme guadagno composto sopra lo SPY e discesa non peggiore.
9. **Discesa** contata sulle chiusure, partendo dal valore iniziale del conto. «Non peggiore» = non più profonda di quella dello SPY.
10. **Probabilità**: (a) con S = Sharpe oltre i contanti delle tre versioni; (b) su x - SPY senza togliere di nuovo i contanti, con D = Sharpe delle tre differenze. La (a) passa solo se anche lo Sharpe è sopra lo SPY.
11. **Anni in perdita**: come `esame.py` (`not v > 0` sulla somma dei rendimenti giornalieri oltre i contanti): un anno senza nessuna operazione, a zero esatto, conta come non positivo. Accanto si riportano gli anni col guadagno composto del conto meno quello degli interessi.
12. **Operazioni**: rendimento della posizione dall'apertura d'entrata all'apertura d'uscita al netto delle spese, senza interessi né debito. Un'operazione ancora aperta il 31/12/2024 non è contata fra le chiuse.
13. **Regole salvate in git**: la storia di git non si può leggere (richiesta dell'incarico), quindi la data del salvataggio delle regole non è verificata; `git status` non mostra modifiche alle cartelle delle cinque prove prima di questo lavoro.

## Prova 241
* Operazioni chiuse = quelle la cui uscita è già stata eseguita quando si decide l'ingresso (alla chiusura di t). Vinta = rendimento netto sopra zero, persa = zero o sotto. Il rendimento netto toglie scarto, asta, SEC e FINRA (FINRA per azione sul prezzo), non interessi né debito.
* La quota è frazione del valore del conto all'apertura d'ingresso, quote ferme fino all'uscita. f non supera 1, quindi la quota non supera 0,5 (V3: esposizione al massimo 1,5).
* V3: se la quota non si può calcolare o f <= 0, resta il solo 100%.
* 1993-2015: le regole non lo chiedono, non si riporta.
* «Quota media usata nel tempo» = media della quota della regola sui giorni 2016-2024 (zeri compresi) e media nei soli giorni dentro.
* Aggiunta delle 16:55 UTC, prima di ogni calcolo: le operazioni della regola si contano tutte dal 1993 sui prezzi, anche quelle in cui il conto non è entrato (quota non calcolabile o f <= 0); altrimenti il conto delle 20 non partirebbe mai.
