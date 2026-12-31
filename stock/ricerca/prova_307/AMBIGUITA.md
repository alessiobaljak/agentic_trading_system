# Prova 307: ambiguità chiuse (31 dicembre 2026, 18:33 UTC, prima di ogni rendimento)

## Letture scelte
1. **Primo mese di segnale: marzo 2016** (le barre partono dal 4 gennaio 2016 e il controvalore chiede 60 sedute). Primo ingresso: quinta seduta di aprile 2016. Il 2016 dell'esame è quindi aprile-dicembre. Ultimo ingresso: quinta seduta di dicembre 2024; la serie finisce il 31/12/2024.
2. **Universo a fine mese m**: serie di prezzo con una società nota (`cik` da `attacca_serie` con `legame_tutte.parquet`), con una barra l'ultima seduta del mese e almeno 60 sedute di vita; fuori fondi e società veicolo (per nome: nome di Alpaca e nome della società nei moduli della SEC; società veicolo anche «Acquisition Corp» e simili), ricevute estere (ADR/ADS), privilegiate, warrant, diritti, «units»; una sola serie per società (la più scambiata); poi le prime 2.000 per controvalore mediano delle ultime 60 sedute (mediana dei giorni con scambi), e fra queste quelle con chiusura non aggiustata da 5 $ in su. Le barre senza controvalore si tolgono.
3. **Persona** = (`RPTOWNERCIK`, `ISSUERCIK`), qualunque ruolo (dirigente, amministratore, socio). In un modulo con più dichiaranti l'operazione vale per ognuno.
4. **Operazioni**: codice S o P nella tabella non derivata; il mese è quello di `TRANS_DATE`. Si usano anche le rettifiche (4/A). Le vendite con piano prestabilito non si distinguono.
5. **Solo il noto**: per il segnale del mese m dell'anno t si usano solo moduli con `FILING_DATE` non oltre il 4 del mese m+1, anche per gli anni t-1, t-2, t-3.
6. **Ancora dentro**: un modulo depositato fra la fine del mese m dell'anno t-1 (esclusa) e la fine del mese m (compresa). Attiva: almeno un venditore abituale con una vendita in m (anche se il modulo arriva nei primi 4 giorni di m+1). Silenziosa: almeno un abituale ancora dentro e nessun abituale (dentro o no) con S o P in m. Chi ha solo acquisti di abituali non è né l'una né l'altra.
7. **Quote**: peso di ogni titolo = il minore fra (grandezza della gamba / numero dei titoli) e 5%. Ogni quinta seduta si riporta tutto al peso giusto (si scambia solo la differenza). Un titolo senza barra il giorno d'ingresso non si apre. Senza barra dopo: vale l'ultimo prezzo; se la serie è finita si chiude a quel prezzo alla quinta seduta successiva (contata).
8. **Quote intere allo scoperto**: applicate nel calcolo (arrotondate per difetto sul prezzo non aggiustato, anche l'IWM della versione 2). Chi non arriva a 1 quota non si apre (contato). Comprati: frazioni ammesse.
9. **Interessi sui contanti**: tasso di `contanti.py` sulla parte del conto non impegnata in comprati, max(0, conto - comprati). Il ricavato dei corti non rende e non riduce il debito. `esame` e `giudizio` con `contanti=`.
10. **SPY** (confronto e gamba della 3): `dati/SPY.csv`, colonna aggiustata (dividendi compresi). **IWM**: `dati/yahoo_IWM.csv` (aggiustata per il rendimento, chiusura per le quote).
11. **Margine**: controllato ogni giorno alla chiusura; sotto il minimo si chiudono tutte le posizioni a quella chiusura e si resta in contanti fino al ribilanciamento dopo.
12. **Dividendi**: dentro i prezzi aggiustati (tipo «all»): i comprati li incassano, i venduti li pagano.
13. **Rettifiche**: `correggi()` di `rettifiche.py` sulle serie che portano il simbolo in elenco e hanno prezzo quel giorno.
14. **«Le due probabilità»**: (a) probabilità di battere lo SPY di `esame` (Sharpe sopra quello dello SPY, oltre i contanti); (b) probabilità con lo sconto per 3 versioni sulla serie differenza strategia meno SPY, con gli Sharpe delle differenze delle 3 versioni. Riportate anche con i giorni efficaci non sopra i giorni veri.
15. **Rimescolato**: ogni mese si permutano le etichette fra le società silenziose e attive dell'universo (stessi numeri), 1.000 giri, seme 307, stesso motore della versione 1. «Discesa non peggiore» e «rende di più» sul rendimento composto del conto.

## Dove sta ogni costo (`prova.py`, funzione `simula`)
| Costo | Dove |
|---|---|
| Scarto 0,05% per lato; 0,02% sulle 100 più scambiate, SPY, IWM | `tasso` in `prepara`, usato a ogni scambio |
| Tassa SEC 20,60 $ per milione venduto (tasso di oggi su tutti gli anni) | `tasse` |
| FINRA 0,000166 $ per azione venduta, massimo 8,30 $; registro scambi 0,000003 $ per azione | `tasse` |
| 0,0043 $ per azione per lato (ordini di chiusura) | `tasse` |
| Commissione Alpaca 0 | nessuna voce |
| Prestito 3% l'anno sui corti (360 giorni di calendario); difficili da prestare: non si sa quali fossero, niente lotti da 100 | `simula`, `prestito` |
| Debito 6,75% l'anno su comprati oltre il 100% del conto (360 giorni) | `simula`, `debito` |
| Dividendi | prezzi aggiustati |
| Margine dei corti e chiusura forzata | `simula`, `minimo` |
| Tetto 200% all'apertura | pesi delle versioni (100+100; 100+50+50) |
| Adesione volontaria 100 $ | non si applica: non si aderisce a nessuna operazione |
| Interessi sui contanti | `simula`, `resa` |
