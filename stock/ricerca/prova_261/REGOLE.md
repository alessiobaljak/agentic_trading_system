# Prova 261: comprare chi ha appena firmato un riacquisto accelerato con una banca

Regole scritte il 30 dicembre 2026, prima di ogni rendimento. Prova indipendente. Area azioni. Conto di partenza 10.000 $.

## Perché dovrebbe funzionare
Nel riacquisto accelerato la società paga subito la banca; la banca le consegna azioni prese in prestito e poi **deve** ricomprarle in borsa nei mesi dopo, entro una
scadenza. C'è quindi un compratore obbligato, con un importo scritto nel documento. In più la società si lega a una spesa certa, non a una semplice autorizzazione.
Chi paga: chi vende alla banca durante la finestra senza sapere che la domanda continuerà.

Fonti: Bargeron, Kulchania, Thomas, «Accelerated share repurchases», Journal of Financial Economics 101 (2011); Michel, Oded, Shaked, «Not all buybacks are created
equal: the case of accelerated stock repurchases», Financial Analysts Journal 66 (2010).
**Contro, detto prima**: il secondo studio trova una reazione piccola all'annuncio (circa 1%) e un andamento debole nel lungo periodo. La spinta degli acquisti della banca,
spalmati su mesi, può essere troppo piccola per vedersi.

Parente per nome: prova 23 (riacquisti). Domanda diversa: qui il segnale è il contratto con la banca (compratore obbligato, dal giorno del documento), non le azioni ricomprate nei bilanci.

## Dati
* **Documenti**: ricerca a testo intero della SEC (`efts.sec.gov`), moduli 8-K con allegati, frase «accelerated share repurchase». Gratis, provata il 30 dicembre 2026:
  318 documenti nel 2016, 302 nel 2020, 383 nel 2024. Sono documenti, non annunci nuovi: quanti annunci nuovi e quante società non è ancora contato (si conta al controllo).
* **Ora**: l'ora di accettazione del deposito (`acceptanceDateTime` degli elenchi dei depositi della SEC).
* **Prezzi**: barre giornaliere di Alpaca (rendimento totale), con `correggi()` di `ricerca/rettifiche.py`, senza le barre a volume zero, società agganciata con
  `ricerca/legame.py` (`attacca()`), mai dal simbolo. SPY da `ricerca/dati/SPY.csv`.
* **Valore di borsa**: `ricerca/dati/azioni_frontespizio.parquet` (dopo `depositato`), dove manca `ricerca/dati/conti/`.

## Universo
Azioni ordinarie americane; prezzo almeno 5 $ alla chiusura prima del segnale; scambiato mediano delle 60 sedute prima almeno 10 milioni di dollari. Niente fondi.

## Segnale (regole di lettura del testo, fissate qui)
Un evento è un 8-K (testo o allegato) in cui, nella stessa frase di «accelerated share repurchase» o in quella accanto:
1. c'è un verbo di accordo nuovo («entered into», «will enter into», «intends to enter into», «executed», «to repurchase ... under an accelerated»);
2. non ci sono «completion», «completed», «final settlement», «previously announced»;
3. c'è un importo in dollari.

Conta solo il primo documento: la stessa società senza un altro evento nei 90 giorni di calendario prima. Intensità = importo diviso valore di borsa della chiusura prima.

**Controllo prima di ogni rendimento**: 50 eventi a caso (seme 261) letti a mano; se meno di 40 sono annunci nuovi con importo giusto, si correggono le regole di lettura, si
scrive in `AMBIGUITA.md` e si ripete su altri 50. Dopo due giri falliti la prova si ferma. Se in un anno qualsiasi gli eventi validi con intensità almeno 2% sono meno di 30,
la prova è «non misurabile».

## Entrata, uscita, quote
* Entrata: apertura della prima seduta che comincia almeno 30 minuti dopo l'ora di accettazione.
* Uscita: chiusura della 60ª seduta (V3: 120ª) contata dall'entrata compresa. Società uscita prima: ultimo prezzo disponibile.
* Base: tutto il conto in SPY. Ogni evento aperto prende il 5% del conto togliendolo dallo SPY; al massimo 10 posti (50%). Posti pieni: l'evento si salta. Più eventi nello
  stesso giorno: prima l'intensità più alta. Alla chiusura della posizione i soldi tornano in SPY. Niente leva, niente corti, niente debito. Dividendi incassati.
* Azioni frazionate ammesse (solo lunghi).

## Spese (`stock/README.md`)
Commissione 0; tassa SEC 20,60 $ per milione venduto e tassa FINRA sulle vendite; scarto e slittamento 0,02% per lato su SPY e sulle 100 azioni più scambiate, 0,05% sulle
altre, sia sull'azione sia sulla parte di SPY venduta e ricomprata.

## Versioni (tre, scritte prima, tutte riportate in `varianti.csv`)
| Versione | Intensità minima | Tenuta |
|---|---|---|
| **V1 (fissata)** | 2% del valore di borsa | 60 sedute |
| V2 | nessuna | 60 sedute |
| V3 | 2% | 120 sedute |

Il 2% separa gli accordi che pesano sugli scambi da quelli piccoli; 60 sedute è la durata tipica dell'accordo (da due a sei mesi).

## Lettura, scritta prima (sul 2016-2024, decide la V1)
1. **Criterio del proprietario**: rende più dello SPY degli stessi giorni con una discesa massima non peggiore.
2. Probabilità di Sharpe sopra lo SPY almeno 0,80 **e** probabilità sulla serie differenza (strategia meno SPY), con lo sconto per le sole 3 versioni, almeno 0,80
   (`ricerca/prova_001/esame.py` con `contanti=`, `sharpe_versioni=`, `n_versioni=3`).
3. **Segnale rimescolato**: 1.000 giri (seme 261) in cui ogni evento tiene la sua data e la sua durata ma la società è presa a caso dall'universo di quel giorno. Il criterio
   del punto 1 deve passare al massimo in 5 giri su 100.
4. **Esame intero** (`ricerca/giudizio.py`): al massimo un anno del 2016-2024 in perdita (guadagno oltre gli interessi sui contanti), t robusto da 3, probabilità da 0,80.

A un soffio non passa: le soglie valgono come scritte, senza arrotondare. Accanto, solo come informazione: eventi annunciati insieme ai conti (voce 2.02) contro gli altri.

## 2025-2026 (solo se passa tutto e il revisore scrive PASS; una volta, stesso codice, V1)
Rende più dello SPY con una discesa non peggiore; Sharpe almeno la metà di quello del 2016-2024; discesa non oltre 1,5 volte.

## Cosa la farebbe fallire
La spinta della banca non si vede (accordi piccoli rispetto agli scambi); il prezzo sale tutto all'annuncio; chi fa il riacquisto accelerato è una grande società matura che va
come o meno dello SPY; il guadagno viene solo dai conti usciti insieme e non dall'accordo (il rimescolato non lo separa: si legge la riga di informazione).

## Cosa si consegna
`eventi.csv` (società, documento, ora, importo, intensità), il controllo a mano dei 50, `varianti.csv`, anni della V1 contro SPY, le quattro condizioni con il loro numero,
l'esito dell'esame intero, `AMBIGUITA.md`.

## Stima onesta (prima del calcolo)
Se riesce: circa 1-2 punti l'anno sopra lo SPY (metà conto, un vantaggio di 2-4 punti sui titoli scelti). Probabilità di passare tutto l'esame: bassa, circa 5%. È un giudizio
della sessione sul meccanismo e sugli studi qui sopra, non una misura.
