# Prova 260: quando le notti sono state troppo buone, meno SPY (regole scritte il 30 dicembre 2026, prima di ogni calcolo)

## Perché dovrebbe funzionare
Di notte (chiusura-apertura) muovono il prezzo soprattutto le famiglie; di giorno i grandi intermediari. Quando per molti mesi le notti hanno reso
tanto, vuol dire che le famiglie sono molto ottimiste: il mercato è caro e nei trimestri dopo rende meno. Chi paga: chi compra per entusiasmo.
Fonte: D. Lou, C. Polk e S. Skouras, «The Day Destroys the Night, Night Extends the Day: A Clientele Perspective on Equity Premium Variation»,
LSE Financial Markets Group, studio 961, versione di maggio 2026 (il rendimento notturno passato e lisciato prevede col segno meno il rendimento del
mercato nel trimestre dopo).
**Detto onestamente**: letto solo il riassunto e l'inizio; la lisciatura esatta degli autori non è usata, quella qui sotto è una scelta nostra scritta
prima. Il loro campione contiene presumibilmente i nostri anni. Nel registro non risulta un tempo sullo SPY deciso dalle notti passate (parenti solo di
nome: 1, «La notte su SPY e QQQ»; qui la notte è il segnale, non ciò che si tiene).

## Dati
`stock/ricerca/dati/SPY.csv` (Yahoo, dal 29 gennaio 1993, gratuito, controllato il 30 dicembre 2026): apertura, chiusura e chiusura rettificata.
Contanti da `contanti.py`; prima del 2006 serve FRED DTB3 (solo per il segnale). Solo fino al 31/12/2024. Casi: 36 trimestri nel 2016-2024.

## Segnale
Rendimento notturno del giorno = apertura / chiusura del giorno prima - 1 (nei giorni di stacco il dividendo si somma all'apertura), meno il tasso dei
contanti di un giorno. N = media degli ultimi 252 rendimenti notturni, all'ultima seduta di ogni trimestre. Soglia = mediana di tutti gli N di fine
trimestre dal 1994 fino a quello di oggi compreso. «Notti alte» se N > soglia; a distanza minore di 0,1 punti l'anno si tiene la posizione di prima.
Il segnale usa solo aperture e chiusure già avvenute; l'ordine è all'asta d'apertura della seduta dopo (alla chiusura di fine trimestre il prezzo
della notte successiva non è usato).

## Esecuzione e versioni (fissata la V1)
Posizione tenuta un trimestre; cambio solo se cambia lo stato, all'asta d'apertura della prima seduta del trimestre; nessun ritocco dentro.
* **V1 (fissata)**: notti alte 50% SPY e 50% contanti; altrimenti 150% SPY.
* **V2**: notti alte 0% SPY; altrimenti 100%.
* **V3**: notti alte 0% SPY; altrimenti 150%.

## Spese
Commissione 0, tassa SEC sulle vendite, 0,0043 $ per azione per lato (asta), dividendi incassati, 6,75% su 360 giorni sulla parte oltre il 100%,
interessi sui contanti da `contanti.py`, margine 30% sui fondi quotati controllato ogni giorno. Conto 10.000 $.

## Lettura scritta prima (V1; le altre riportate)
1. **Criterio del proprietario**: rende più dello SPY degli stessi giorni (2016-2024) con discesa massima non peggiore.
2. **Due probabilità almeno 0,80**: (a) `confronto_spy.probabilita_di_battere_lo_spy`; (b) la serie differenza V1 meno SPY con lo sconto per 3 versioni
   (`esame(differenza, sharpe_versioni=[le tre differenze], n_versioni=3)`, `esame.sconto.probabilita`).
3. **Esame intero**: `esame(x, confronto=spy, contanti=c, sharpe_versioni=[le tre], n_versioni=3)` e `giudizio.giudizio()`: al massimo un anno in perdita
   oltre gli interessi, t robusto almeno 3, probabilità almeno 0,80.
4. **Rimescolato**: 1.000 giri in cui la sequenza degli stati di tutti i trimestri 1994-2024 è fatta scorrere o rimescolata a blocchi di 4 trimestri: il
   criterio 1 passa al massimo in 5 giri su 100.
5. Da riportare: quante volte cambia lo stato nel 2016-2024 (se meno di 3, scrivere in cima che la prova non misura un segnale) e la stessa regola sul
   1994-2015, solo informazione.

## Cosa la farebbe fallire
Lo stato resta fermo per anni; il 2016-2024 è quasi sempre in salita e ridurre lo SPY costa; t sotto 3 (molto probabile con poche decisioni).

## 2025-2026
Si apre solo se passano 1-4 e l'esame e il revisore scrive PASS; una volta, stesso codice. Passa se la V1 rende più dello SPY degli stessi giorni con
discesa non superiore, netto positivo, Sharpe almeno la metà e discesa non oltre 1,5 volte quelli del 2016-2024.
