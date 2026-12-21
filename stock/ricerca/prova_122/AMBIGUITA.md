# Prova 122: ambiguità trovate prima del calcolo (21 dicembre 2026)

Fermata: nessun dato scaricato, nessun rendimento calcolato, niente scritto in `varianti.csv`. Regole lette: `REGOLE.md` (pulite in git: `git status` non mostra
modifiche; la storia con `git log` è bloccata dall'area, quindi non ho potuto controllare che il salvataggio sia proprio `cc3d009`). Codice letto: `prova_013/prova.py`,
`prova_013/scarica.py`, `prova_006/prova.py`, `prova_117/prova_tipoE.py`, `contanti.py`, `prova_001/esame.py`.

## Bloccante (cambia i risultati di V1, V2, V6 e dell'eseguibilità)

**1. Lo scarto misurato S_m: la frase sulla mediana non si può eseguire.** Le regole dicono: «metà dello scarto percentuale della barra scelta,
(massimo − minimo)/chiusura/2, per lato e per titolo, **tolta** la mediana dei giorni del mese precedente per quel titolo **solo se serve a non scendere
sotto 0,00%** (mai uno scarto negativo)». Togliere un numero non può evitare che un valore scenda sotto zero: la condizione non ha senso così. Tre letture
possibili, con risultati molto diversi (la 13 rende circa 8% l'anno con costi d'asta di 0,001-0,003% per lato; qui basta mezzo punto base di differenza per
cambiare il segno del netto):
* (a) nessuna sottrazione: S_m = (max − min)/chiusura/2 della barra di quel giorno (il più caro: la barra contiene anche il movimento di prezzo);
* (b) S_m = max(0, mezza ampiezza di quel giorno − mediana delle mezze ampiezze dello stesso titolo, stessa barra, nei giorni del mese precedente)
  (il più basso: la mediana per gruppo viene vicina a zero);
* (c) S_m = mezza ampiezza di quel giorno, ma con un **pavimento** a 0,00% dopo una correzione per la mediana del mese precedente (un'altra misura di
  riferimento, per esempio la mezza ampiezza delle barre di metà seduta): le regole non dicono quale.
Serve una frase sola, non interpretabile, scelta dalla sessione principale, e va riscritta in `REGOLE.md` (o in una nota di chiarimento firmata e committata
prima del calcolo). Mia proposta: la lettura (a), perché è la più prudente e non ha ingredienti non scritti; la (b) accanto solo come informazione.

## Da chiudere (scelte che chiudo io se non mi dite altro; pesano meno ma le scrivo)

**2. M2 con due barre, scarto misurato.** «La barra scelta» per M2 sono due barre (15:58 e 15:59; 09:30 e 09:31). Propongo: (massimo delle due − minimo delle
due)/chiusura dell'ultima/2 (ampiezza unita, più prudente). Alternativa: media delle due ampiezze pesata col volume.

**3. Dati che servono oltre alle barre al minuto.** Per correggere dividendi e frazionamenti «con i fattori delle barre giornaliere» servono le barre
giornaliere **non aggiustate** (raw) di ogni giorno e titolo tenuto: la 13 le ha scaricate solo per un giorno su 10. Propongo di scaricare anche le barre
giornaliere raw degli stessi titoli e giorni (poche richieste, una per giorno per blocco di 100 titoli) e di calcolare il rendimento della notte come
(1 + notte della 13 aggiustata) × (prezzo minuto uscita / apertura raw giornaliera) / (prezzo minuto entrata / chiusura raw giornaliera) − 1. Se preferite
solo barre al minuto, la correzione non si può fare e i giorni con dividendo o frazionamento vanno saltati: ditemelo.

**4. Dati per la variante 6.** La V6 usa le posizioni del giorno t con i prezzi della notte t+1: servono le barre al minuto anche dei titoli tenuti nei due
giorni prima. Propongo di scaricare, per ogni giorno d, l'unione dei titoli tenuti nelle notti che toccano d, d−1 e d−2 (circa 300 al giorno, molto
sovrapposti). Sono sempre titoli tenuti una notte; ma è più dei «circa 100 al giorno» scritti. Serve un sì.

**5. Rendimento semplice o logaritmo.** Le regole scrivono ln(uscita/entrata); la 13 (e quindi la V5 e la somma con peso 0,01) usa il rendimento semplice.
Uso il semplice, così la V5 coincide con la 13 (la differenza è del secondo ordine, ma lo scrivo).

**6. Esame e contanti.** Per «contanti=» senza toglierli due volte: passo a `esame` la serie del conto (serie della variante + contanti) con `contanti=` DTB3
(equivale al tipo E della 117). SPY di confronto: quello di `prova_006.prova.carica()` (aggiustato, come nella 13); il criterio sul conto a leva L usa
L × SPY senza interesse (con 6,75% sull'(L−1) accanto, solo informazione); il conto della strategia a leva L = contanti + L × serie, con in più il debito
6,75%/360 su 0,5·L del valore (accanto, solo informazione), come nella 117.

**7. Barre senza scambi.** «Barra utile» = barra presente con volume > 0 nel minuto richiesto (M1) o in almeno una delle due barre (M2); nelle mezze giornate
(chiusura alle 13:00) nessuna barra alle 15:58: caso senza prezzo, posizione saltata (contanti), contata nella quota.

**8. Eseguibilità.** Peso 0,01 × lordo 80.000 = 800 $ per posizione; quote = parte intera di 800/prezzo d'entrata M1; costi e tasse della serie ridotta
proporzionali al valore reale delle quote (SEC sul venduto, prestito sul corto); confronto con la V1 a leva 2.

Se mi date la lettura di (1) e un sì a (3) e (4), parto con lo scarico (riprendibile) e poi calcolo la parte A, poi la parte B.
