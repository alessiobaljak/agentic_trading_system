# Prova 301: il trimestre che di solito è il migliore (stagionalità dei conti)

Scritta il 31 dicembre 2026, prima di ogni calcolo. Nessun rendimento guardato.

## Perché dovrebbe funzionare, e la fonte
Fonte: Chang, Hartzmark, Solomon e Soltes, «Being Surprised by the Unsurprising: Earnings Seasonality and Stock Returns», Review of Financial Studies, 2017
(https://papers.ssrn.com/abstract=2460166). Molte società guadagnano di più sempre nello stesso trimestre dell'anno. Chi prevede i conti guarda troppo agli ultimi trimestri, più deboli, e sottostima
il trimestre forte: prima e durante quel comunicato il prezzo sale più del normale, nel trimestre debole meno. Paga chi ha le attese troppo basse.

Parenti (solo nomi): 215, 232, 213, 15, 22. Domanda diversa: qui il segnale è la posizione del trimestre in arrivo nella storia degli utili della stessa società.

## Dati e disponibilità (gratuiti)
* Utile netto per trimestre dai depositi: `stock/ricerca/dati/conti/` (voce `NetIncomeLoss`, dal 2009q2, con i confronti degli anni prima). Si usa l'utile netto e non l'utile per azione per non dover correggere i frazionamenti.
  `qtrs=1` è il trimestre; il quarto trimestre è l'anno (`qtrs=4`) meno i nove mesi (`qtrs=3`). Per ogni periodo vale il **primo** valore depositato; si usa solo se `accettato` è prima dell'ora del segnale.
* Date dei comunicati dei conti: moduli 8-K con voce 2.02 da `https://data.sec.gov/submissions/` (controllato il 31 dicembre 2026: risponde). Al massimo 1 richiesta ogni 2 secondi.
* Prezzi e società: `stock/ricerca/serie_complete.py` (`barre_complete.parquet`, `attacca_serie()`), con `correggi()` di `rettifiche.py`; barre a volume zero buttate.
* Se prima del 2016 mancano abbastanza trimestri (grandi società a parte), il periodo parte dal primo mese con almeno 200 società col segnale, e si scrive quale.

## Universo
Ogni fine mese: le 1.000 azioni ordinarie con la mediana più alta del valore scambiato nelle 63 sedute prima, prezzo almeno 5 $, fondi esclusi con un elenco proprio, con il segnale calcolabile.

## Segnale (noto alla chiusura dell'ultima seduta del mese m−1)
1. **Società attese nel mese m**: quelle il cui comunicato dello stesso trimestre fiscale di un anno prima è uscito nello stesso mese di calendario di m.
2. **Voto di stagione**: si prendono i 20 trimestri che vanno da 23 a 4 trimestri prima di quello atteso (cinque anni, saltando l'ultimo); si ordinano per utile netto (il più alto vale 20, il più basso 1); il voto è la media dei voti
   dei 5 trimestri dello stesso trimestre fiscale di quello atteso. Servono tutti i 20; si ammettono al massimo 4 mancanti, con gli stessi conti sui presenti (almeno 3 dello stesso trimestre fiscale).

## Entrata, uscita, quote
Entrata all'asta di chiusura dell'ultima seduta di m−1, uscita all'asta di chiusura dell'ultima seduta di m. Quote uguali, ribilancio solo a fine mese.

## Versioni (tre; **fissata la V1**)
* **V1 (fissata)**: comprate le 30 col voto più alto (in tutto 100% del conto), vendute allo scoperto le 30 col voto più basso (100%).
* V2: comprate le 30 col voto più alto (100%), venduto allo scoperto IWM per 100%.
* V3: come V1, ma ogni titolo si tiene solo dalla chiusura della quinta seduta prima del giorno atteso (data di un anno prima più 364 giorni) alla chiusura della seconda seduta dopo il comunicato vero, al massimo 20 sedute dopo l'entrata.

Posizione massima per titolo 5% del conto. Con 10.000 $ una quota corta è di circa 333 $: il ricercatore conta e riporta quante posizioni corte non si possono aprire a quote intere, e le salta nel conto.

## Spese (`stock/README.md`)
Commissione 0; tassa SEC 20,60 $ per milione venduto e tassa FINRA; 0,0043 $ per azione per lato alle aste (scarto 0 nelle aste); prestito dei corti 3% l'anno (accanto, solo informazione, prestito zero); dividendi incassati dai lunghi e pagati dai corti;
interesse 6,75% l'anno su 360 giorni sui lunghi oltre il 100% (il ricavato dei corti non lo riduce); margine di Alpaca controllato ogni giorno con chiusura forzata; contanti secondo `stock/ricerca/contanti.py`.

## La lettura, scritta prima
Sulla V1, sul 2016-2024, tutte insieme:
1. **Criterio del proprietario**: rende più dello SPY degli stessi giorni (con dividendi) e la discesa peggiore non è superiore.
2. Le due probabilità di battere lo SPY almeno 0,80 (`stock/ricerca/prova_001/esame.py` con `contanti=`, `sharpe_versioni=`, `n_versioni=3`, solo queste tre versioni).
3. **Segnale rimescolato**: ogni mese il voto è assegnato a caso fra le società attese in quel mese (100 giri, seme 301); il criterio 1 passa al massimo 5 volte.
4. **Esame intero** (`stock/ricerca/giudizio.py`): nessun anno del 2016-2024 in perdita, contando il guadagno oltre gli interessi sui contanti; t robusto almeno 3; probabilità almeno 0,80. Si riportano anche gli anni col guadagno composto e il conto con i giorni efficaci mai sopra i giorni veri.

Nessun modello stimato.

## Secondo periodo (dal 1° gennaio 2025), solo se passa tutto e c'è il PASS del revisore
Stesso codice, V1: rende più dello SPY degli stessi giorni con una discesa non superiore.

## Cosa la farebbe fallire
Effetto consumato dopo la pubblicazione, soprattutto fra le società grandi; lato corto che mangia il guadagno nei rimbalzi; troppo poco per battere lo SPY anche con 200% di esposizione; un anno in perdita.

## Nota della sessione (31 dicembre 2026)
**Non si calcola**: stesso studio (Chang, Hartzmark, Solomon e Soltes 2017) e stesso segnale della 195, già provata. Lo scout non poteva vederlo: la riga della 195 non portava gli autori; ora li porta.
