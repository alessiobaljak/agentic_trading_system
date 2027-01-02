# Prova 361: la regola sul VIX con la variabilità misurata dentro la giornata (regole scritte prima del calcolo, 2 gennaio 2027)

Variante della strategia «la regola sul VIX» (prova 34, variante `B premio|R=10|positivo|lungo_o_fuori`: l'**originale**). Entra, se mai, **accanto**: l'originale resta com'è.

## 1. Cosa cambia e perché
La regola sta nello SPY quando il VIX al quadrato (la variabilità che il mercato si aspetta) è più alto della variabilità appena vista, e sta fuori quando è più basso. Oggi la variabilità appena vista si stima con **10 numeri** (i rendimenti da chiusura a chiusura). Qui si stima con le **barre di 5 minuti** più il salto della notte. Cambia solo questo: stesso segnale, stessi giorni di ordine, stesso strumento, nessuna leva.

* **Chi paga**: chi compra protezione sul mercato paga un premio; chi tiene lo SPY quando il premio c'è è pagato per portare il rischio. La regola funziona se il premio è misurato bene.
* **Perché la misura conta**: con pochi rendimenti giornalieri la variabilità è una stima molto rumorosa, e il segno della differenza cambia per rumore (Andersen e Bollerslev 1998, «Answering the Skeptics», International Economic Review 39). Lo studio da cui viene la regola (Bollerslev, Tauchen e Zhou 2009, Review of Financial Studies 22) dice che il suo risultato dipende da una misura fatta con dati dentro la giornata, non giornalieri [citato a memoria: il ricercatore in verifica ricontrolla il riassunto dello studio].
* **Perché potrebbe non funzionare**: lo studio prevede i rendimenti a uno-sei mesi, la regola decide ogni giorno; il VIX è molto più grande della differenza fra le due stime in quasi tutti i giorni, quindi i giorni che cambiano possono essere pochi e a caso; una stima rumorosa può per caso aver funzionato meglio.

**Doppioni controllati per nome** (`python3 -m research.src.registro --doppioni`, radici «realizzat», «Parkinson», «Garman», «Corsi», «Bekaert», «premio per la varianza»): parenti 34, 36 (finestre diverse sui giorni), 40-42 (altro fuori, altri segnali aggiunti), 344 (quanto investire). La misura dentro la giornata non risulta calcolata.

Cosa aveva già visto chi ha scritto: `../../miglioramenti/VISTO_361.md`.

## 2. I dati e quando si conoscono
* **Barre al minuto dello SPY**: `dati/alpaca_SPY_1Min_<inizio>_<fine>_all.csv.gz`, i **36 file trimestrali** dal 2016-01-01 al 2025-01-01 e nessun altro; righe doppie sull'ora tolte. Solo seduta normale: barre dalle 9:30 alle 15:59 di New York (nei giorni a mezza seduta fino alle 12:59: giorno dopo il Ringraziamento, 24 dicembre e 3 luglio quando sono di borsa). Note alle 16:00 di t.
* **VIX**: chiusura di t, `dati/p34_yahoo_VIX.csv`, come l'originale (esce alle 16:15; l'ordine è il giorno dopo).
* **SPY**: rendimento totale da `dati/SPY.csv` (chiusura aggiustata), come l'originale; per V2 le sue colonne Open, High, Low, Close.
* **Varianza di un giorno s** (V0 e V1): somma dei quadrati dei rendimenti logaritmici su blocchi di 5 minuti (il primo parte dall'apertura della barra delle 9:30; un blocco senza scambi tiene l'ultimo prezzo) **più** il quadrato del rendimento della notte (ultimo prezzo della seduta prima → apertura di s). Il VIX copre anche la notte: senza, la variabilità sarebbe sottostimata.
* **Variabilità vista** su R sedute fino a t compresa: media delle varianze giornaliere × 252 × 10.000.
* Premio `PV(t) = VIX(t)² − variabilità vista(t)`. **Acceso se PV > 0.**
* Ordine: **all'asta di chiusura di t+1** (come l'originale e il demo). Posizione 100% SPY o contanti.

## 3. Le versioni
| Versione | Variabilità vista | |
|---|---|---|
| **V0** | barre di 5 minuti più notte, R = 10 (la finestra dell'originale) | **fissata** |
| V1 | barre di 5 minuti più notte, R = 21 (il mese, come il VIX e come lo studio) | accanto |
| V2 | solo dati giornalieri, R = 10: `notte² + 0,5·ln(H/L)² − (2·ln2 − 1)·ln(C/O)²` (Garman e Klass 1980) | accanto |

Tre versioni, nessun'altra. Solo V0 decide; le altre non la sostituiscono, neanche se vanno meglio.

## 4. Il conto
* 10.000 $. Periodo che decide: dal primo segnale alla chiusura del **3 febbraio 2016** (tutte le versioni hanno i dati) al 31/12/2024, uguale per V0, V1, V2, originale e SPY.
* Spese di `stock/README.md`: nelle aste scarto 0, commissione 0,0043 $ per azione per lato, tassa SEC 20,60 $ per milione venduto, FINRA 0,000166 $ per azione venduta (al massimo 8,30 $ a ordine). Quote intere: parte intera del conto diviso il prezzo; il resto sta in contanti.
* **Soldi fermi a zero** nei criteri 1, 2, 5 e 6 (sul demo non rendono). Per l'esame (criterio 4) i soldi fermi rendono i buoni del Tesoro a 3 mesi e l'esame li toglie (`contanti=`), come nelle altre prove.
* **Accanto**, senza decidere: le stesse righe con 0,02% di scarto per lato; con i soldi fermi che rendono; con l'ordine spostato di un giorno ancora (t+2).
* **V2 anche sul periodo lungo** 2008-2024 contro l'originale, solo come informazione (non ha bisogno delle barre al minuto).

## 5. Parità, prima di ogni rendimento delle versioni
1. Il codice, con la variabilità dell'originale e le spese dell'originale (0,01% per lato, SEC, senza quote intere), rifà la colonna della variante in `prova_034/risultati/serie_nette.csv.gz` sui giorni comuni: differenza massima 1e-6.
2. Barre: ogni seduta di SPY del periodo ha le barre (al massimo 3 mancanti; si elencano); le mezze sedute trovate si scrivono; ultimo prezzo al minuto contro la chiusura grezza del giorno: si contano i giorni oltre 0,3% di differenza sui rendimenti.
3. Nessun dato dopo il 31/12/2024 viene letto.
Se una fallisce ci si ferma e si cerca il perché.

## 6. La lettura, scritta prima (tutte, sulla V0)
1. **Contro lo SPY**: rende l'anno (composto) più dello SPY degli stessi giorni, con la discesa più grande non peggiore.
2. **Meglio dell'originale**: rende l'anno più dell'originale rifatto con lo stesso conto, il suo Sharpe oltre i contanti è più alto e la discesa al massimo 1 punto peggiore.
3. **Probabilità**: contro lo SPY e contro l'originale, tutti e due i numeri di `stock/README.md` almeno 0,80 (Sharpe sopra quello del confronto; serie differenza con lo sconto per 3 versioni).
4. **Esame intero** con `ricerca/giudizio.py` (`prova_001/esame.py`, `contanti=`, `sharpe_versioni=` delle tre, `n_versioni=3`): **nessun anno in perdita** oltre gli interessi, t robusto almeno 3, probabilità almeno 0,80.
5. **Contro il caso**: 1.000 scorrimenti circolari della serie delle posizioni di V0 (di almeno 60 sedute, seme 361), stessi giorni dentro e stessi grappoli ma nel momento sbagliato; al massimo 50 rendono quanto la V0 o di più.
6. **Non un anno solo**: tolto l'anno in cui il vantaggio sull'originale è più grande, la V0 rende ancora più dell'originale.

Si riportano accanto: anno per anno (V0, originale, SPY), mesi in guadagno su cento, discesa, giorni dentro, cambi l'anno, spese in dollari, **quanti giorni il segnale di V0 è diverso dall'originale e quanto rendono quei giorni**, V1 e V2.

## 7. Il periodo chiuso
Si apre solo se passano tutte le sei condizioni e il revisore scrive PASS; una volta sola, con lo stesso codice, il 2025-2026. Deve succedere: la V0 rende più dello SPY con discesa non peggiore e più dell'originale. Solo allora va nel paper, accanto all'originale. Il 2025-2026 dell'originale è già stato aperto: non è una conferma del tutto pulita.

## 8. Quando è fallita
Manca una sola condizione. Niente ritocchi alla finestra, ai blocchi, alla soglia o alla forma della stima dopo il risultato.
