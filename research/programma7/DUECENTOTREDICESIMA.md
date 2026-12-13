# Prova 213 (MI) — F5 con la misura di ogni moneta imparata dai dati: centinaia di combinazioni e un modello (variante strutturale di F5)

Regole della sessione principale del 13 dicembre 2026, **scritte prima di ogni calcolo**, su richiesta del proprietario: «il mio punto era
provare diverse centinaia di combinazioni di leve, non avere un approccio così statico, hai tutti i dati delle singole crypto comprate negli
anni che dovrebbero permetterti di fare ragionamenti molto più complessi». La esegue strategy-researcher (prima in modalità verifica);
giudizio di backtest-auditor se promettente. **Variante strutturale di F5**: entrerebbe nel paper accanto a F5, mai al suo posto.

## Il perché
* La prova 212 cambia il peso con una regola fissa (tre livelli). Qui il peso di ogni moneta lo **sceglie una procedura che impara**, con
  tutto quello che sappiamo di ogni moneta ogni lunedì: forza del segnale, funding e come cambia, volatilità, andamento del prezzo, volumi,
  chi compra a mercato, da quanto è in portafoglio, come è andata quando l'avevamo, lo stato del mercato.
* Il metodo è quello dei libri di finanza quantitativa per decidere **quanto** puntare su un segnale già scelto (López de Prado, «Advances
  in Financial Machine Learning», 2018, capitolo 3, la «meta-etichetta»: un secondo modello decide la misura, il primo la direzione).
* **Come si provano centinaia di combinazioni senza ingannarsi**: ogni lunedì la scelta usa **solo le settimane prima** (in avanti a
  finestra); il risultato che si giudica è quello delle settimane dopo, mai viste dalla scelta. Così la ricerca fra centinaia di
  combinazioni è parte della strategia, non un ritocco sul risultato. È una prova sola (una famiglia), con due varianti.
* **Già provato e diverso**: i modelli ad alberi con ~70 ingredienti (prove 14, 23, 84) **sceglievano le monete** al posto di F5 (Sharpe
  1,0-1,35, fragili); qui le monete e i lati restano **esattamente quelli di F5**, il modello decide solo il peso. La 89 e la 178
  cambiavano l'esposizione totale; la 186 la scelta; la 212 il peso con una regola fissa.
* **La riserva scritta prima**: i modelli che imparano sui rendimenti delle crypto si adattano facilmente al rumore; per questo i controlli
  con le combinazioni a caso e con i rendimenti mescolati. Stima: probabilità 0,15; se riesce, qualche punto l'anno a parità di esposizione.

## Periodo di sviluppo e periodo chiuso (regola dell'11 dicembre)
* **Sviluppo: solo settimane finite entro il 31 dicembre 2024**, anche per imparare. Dal 1° gennaio 2025: **periodo chiuso**
  (`research/VAULT.md`): nessun uso. Lo apre una sola volta la sessione principale se passa condizione e revisione; per passare lì:
  rendimento netto positivo e Sharpe almeno la metà di quello dello sviluppo, stesso codice, nessuna ritaratura (la procedura continua a
  imparare in avanti, con le stesse regole).
* Si giudica dal lunedì **4 gennaio 2021**; le settimane prima servono solo per imparare.

## Base: F5 com'è (riferimento, ricalcolato nello stesso giro)
Motore della 174 come nella 186, 206 e 212: `pan = sc.pannello()`, `ps = te.pannello_settimane(...)`, `S7 = se.funding_7(pan, lun)`,
`sig = ot.sigma_30(pan, lun)`, `W5 = vq.pesi_banda(np.where(np.isfinite(sig), -S7, np.nan), ps["U"], sig)`: 100 monete, entrata nel 20%,
uscita sotto il 40%, pesi inverso della volatilità, esposizione 200%, quantità ferme dal lunedì al lunedì, ordini limite come la 56, funding
vero. Costi confermati: 0,05% a mercato, 0,02% a limite, scarto 0,01% su BTC, ETH, SOL e 0,02% sulle altre.

## Le posizioni e il loro risultato
Una **posizione** è una coppia (lunedì k, moneta j) con W5[k, j] ≠ 0; il suo lato s = segno di W5 (+1 lungo, −1 venduto). Il suo
**risultato** è il rendimento della settimana k per un dollaro nella direzione del lato, prezzo più funding incassato o pagato, senza costi,
con le stesse serie R e F che `te.conto` usa; per imparare si divide per la volatilità settimanale della moneta (σ30·√7). Il risultato della
settimana k si conosce solo dal lunedì k+1: una settimana entra fra quelle da cui imparare solo quando è finita.

## Gli ingredienti (15, noti il lunedì alle 00:00 con i dati fino alla domenica)
Tutti dal pannello (`sc.pannello()`: chiusure, massimi, minimi, volumi, acquisti a mercato, funding); «col lato» vuol dire moltiplicato per s.
1. forza del segnale: |p − 0,5|, p il rango percentuale di ct come in `vq.pesi_banda`;
2. funding a 7 giorni, col lato (−s·S7: il funding che il lato incassa);
3. cambio del funding: S7 meno un quarto della somma del funding dei 28 giorni prima dei 7 (cioè meno la somma settimanale media di
   quelle 4 settimane), col lato (−s·);
4. funding a 30 giorni, col lato (−s·);
5. volatilità a 30 giorni (σ30);
6. rendimento del prezzo degli ultimi 7 giorni, col lato;
7. rendimento del prezzo degli ultimi 28 giorni, col lato;
8. logaritmo della media dei volumi in dollari dei 30 giorni;
9. quota degli acquisti a mercato sui volumi dei 7 giorni meno 0,5, col lato;
10. escursione media giornaliera (massimo − minimo) / chiusura dei 7 giorni;
11. settimane consecutive già in portafoglio con lo stesso lato (0 se appena entrata);
12. media dei risultati delle ultime 12 posizioni della moneta (qualunque lato, col lato di allora) finite prima del lunedì; 0 se nessuna;
13. rendimento di Bitcoin degli ultimi 28 giorni;
14. Bitcoin sopra la media delle ultime 100 chiusure (1) o no (0);
15. dispersione del funding: deviazione standard di S7 fra le monete dell'universo di quel lunedì.
Un ingrediente mancante per una posizione vale la mediana di quel lunedì. Se un ingrediente non si può calcolare dal pannello, si toglie e si
scrive; nessun ingrediente si aggiunge.

## Il peso
Per ogni posizione un moltiplicatore m ≥ 0; il peso è W5[k, j]·m, poi ogni lato si riporta a somma 1 (lungo +1, venduto −1): l'esposizione
resta il 200% come F5. Se un lato avrebbe somma zero, quel lato usa i pesi di F5. Prima del primo lunedì con almeno **52 settimane finite**
di posizioni da cui imparare, m = 1 (F5).

## Le 2 varianti (fisse)
* **A — centinaia di combinazioni, scelte ogni lunedì col passato.** Sei ingredienti: 1, 3, 5, 7, 9, 12. Ogni lunedì ognuno si divide in
  terzi fra le posizioni di quel lunedì (per rango, `np.array_split` sull'ordine crescente, a parità l'ordine dei simboli). Una combinazione
  dà a ogni terzo di ogni ingrediente un moltiplicatore in {0,5; 1; 1,5} (18 numeri); m della posizione = prodotto dei 6 moltiplicatori dei
  suoi terzi, **tagliato** a [0,25; 3] (sotto 0,25 vale 0,25, sopra 3 vale 3). **501 combinazioni**: quella con tutti 1 (F5) più 500 estratte a caso con seme 213 (senza ripetizioni). Ogni
  lunedì k si sceglie la combinazione con lo **Sharpe più alto sulle 52 settimane finite prima di k** (rendimenti senza costi delle
  posizioni con quei pesi; a parità la prima nell'elenco) e la si usa per la settimana k.
* **B — un modello che impara.** `sklearn.ensemble.HistGradientBoostingRegressor(max_depth=3, learning_rate=0.05, max_iter=200,
  min_samples_leaf=50, l2_regularization=1.0, early_stopping=False, random_state=213)` sui 15 ingredienti, obiettivo il risultato diviso
  la volatilità; impara da **tutte** le posizioni delle settimane finite prima di k (finestra che cresce), si riallena ogni **4 lunedì**.
  Ogni lunedì: previsione per ogni posizione, z = (previsione − media) / deviazione standard fra le posizioni di quel lunedì (z = 0 se la
  deviazione è zero), **m = 1 + z fra 0 e 3**.
Il costo del cambio dei pesi si paga (con `te.conto`, come F5). Entrambe nel conto; nessuna scelta dal risultato.

## Letture chiuse prima del calcolo (verifica di strategy-researcher, 13 dicembre)
Ingrediente 12 con i risultati grezzi (non divisi per la volatilità); ingrediente 14 con la chiusura della domenica contro la media delle
100 chiusure fino a quel giorno compreso; ingrediente 11 senza contare la settimana corrente; finestre di 7, 28 e 30 giorni come in
`se.funding_7` e `ot.sigma_30`; risultato di una posizione = s·(R − F) come in `te.conto`; A usa le settimane da k−52 a k−1 e i terzi su
tutte le posizioni del lunedì (lunghe e vendute insieme); B si allena la prima volta al primo lunedì con 52 settimane finite e poi ogni 4
lunedì da quello. Le altre letture minori in `risultati_duecentotredicesima/VERIFICA.md`.

## Cancello 0 (descrittivo, prima di ogni giudizio, senza guardare i rendimenti)
Quanto i pesi si allontanano da F5: la media di ½·Σ|peso variante − peso F5| (se sotto il 5% del capitale, la variante è quasi F5: si ferma
e si scrive); giro medio a settimana contro F5; per A quante combinazioni diverse vengono scelte e quanto spesso cambia; per B quanto è
stabile l'importanza degli ingredienti fra i riallenamenti (si riporta, non si giudica).

## Cosa si misura e come si giudica
Dal 4 gennaio 2021 alle ultime settimane finite entro il 31 dicembre 2024, per F5 ricalcolata, A e B: composto l'anno, Sharpe su 52
settimane, discesa più grande, ogni anno 2021-2024, spese e funding l'anno, giro medio, differenza settimana per settimana con F5 (media e
t robusto), esame in vigore (`asticella.esame`) con la probabilità di F5 da sola accanto, conto senza la settimana migliore.
**Controlli contro il caso** (semi fissi):
* per A, **200 giri** in cui ogni lunedì la combinazione è estratta a caso fra le 501 (seme 213 + i) invece della migliore;
* per B, **20 giri** con lo stesso modello allenato sui risultati mescolati fra le posizioni dentro ogni settimana di allenamento (seme
  213 + i), tutto il resto uguale.
Si riporta il percentile dello Sharpe della variante fra i suoi controlli.
**Condizione per dire la variante promettente** (tutte, scritta prima): (1) Sharpe di almeno 0,10 sopra quello di F5; (2) discesa più
grande non più profonda di 3 punti rispetto a F5; (3) differenza con F5 positiva in almeno 3 anni su 4 e anche senza la settimana
migliore; (4) Sharpe sopra il 95° percentile dei suoi controlli.

## Conto delle prove
Famiglia di F5, 2 varianti: conto +2, N invariato (la sessione principale conferma). La ricerca fra le 501 combinazioni è dentro la
procedura scelta prima, non conta come prove separate.

## Cosa si consegna
`research/programma7/duecentotredicesima.py`, `RISULTATI_DUECENTOTREDICESIMA.md`, `risultati_duecentotredicesima/` (settimane_riferimento,
settimane_A, settimane_B con l'indice dei giorni come le altre prove dalla 184; colonna `netto`; le combinazioni scelte da A e le importanze
di B in file `vault_`-esenti solo se senza date dopo il 2024, altrimenti con l'indice dei giorni), varianti in `research/trials/`. A schermo
al massimo 20 righe. Nessun dato dopo il 31 dicembre 2024 letto né stampato.

## Riga del registro proposta
`213: MI: F5 con la misura di ogni moneta imparata dai dati, in avanti a finestra (idea 208; richiesta del proprietario del 13 dicembre:
centinaia di combinazioni di leve, non un approccio statico): stesse monete di F5, A 501 combinazioni di moltiplicatori su 6 ingredienti
scelte ogni lunedì con le 52 settimane prima, B modello ad alberi su 15 ingredienti riallenato ogni 4 settimane; sviluppo fino al 31
dicembre 2024, periodo chiuso dal 2025.`
