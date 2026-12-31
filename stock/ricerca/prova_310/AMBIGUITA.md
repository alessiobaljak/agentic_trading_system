# Prova 310: ambiguità chiuse prima di ogni rendimento
Chiuse il 31/12/2026 alle 20:03 (ora universale), dopo aver scaricato le emissioni e contato gli agganci. Nessun rendimento calcolato.

## Dati
1. **Anni delle emissioni.** La parte «Dati» dice 2014-2022, ma la parte «Segnale» (formazione di ottobre dell'anno A col file A-1, ultima a ottobre 2024) e il secondo periodo («file fino al 2024») chiedono il 2023 per l'ultima formazione. Vale il segnale: scaricato anche il 2023 (pubblicato entro ottobre 2024).
2. **Capogruppo.** «PARENT CO NAME» si usa dove «STANDARD PARENT CO NAME» è vuoto o «NA». Impianti senza capogruppo: fuori. Unità: solo libbre.
3. **Nome normalizzato.** Maiuscole, tolti i punti e la punteggiatura, la sigla dello stato aggiunta dalla SEC («/DE/») e le forme societarie in coda (Inc, Corp, Co, Ltd, LLC, LP, PLC, NV, SA, AG, SE, anche per esteso). «Holdings», «Group» e «The» restano.
4. **Bilancio annuale.** Moduli 10-K, 10-KT, 20-F, 40-F (non le correzioni «/A»), beni in dollari alla data del bilancio; depositato prima del giorno del segnale e da non più di 540 giorni. Nome e settore sono quelli di quel deposito.
5. **Più società con lo stesso nome** fra quelle con prezzi: quella con più beni. **Più classi di azioni**: la più scambiata.
6. **Scambi mediani di 20 giorni**: i 20 giorni di borsa fino al segnale, giorno senza barra = zero. Prezzo: chiusura grezza del giorno del segnale.
7. **Formazione 2015**: segnale e bilanci al 30/10/2015; i prezzi cominciano il 4/1/2016, quindi filtri di prezzo e scambi di quel solo giorno, entrata alla sua chiusura.
8. **Le 100 più scambiate** (scarto 0,02%): fra tutte le serie di prezzi, con la stessa mediana al giorno dei filtri.

## Scelta e conti
9. **Posto nel settore**: (graduatoria - 1) / (società del settore - 1). Alte a parità: misura più alta. Basse a parità (tanti rilasci zero): misura più bassa, poi la più scambiata.
10. **Quota intera**: fra le basse si sceglie chi ha la chiusura grezza del giorno del segnale non sopra la posizione (conto del segnale x quota / 20); le quote vendute si contano poi al prezzo d'entrata, per difetto. La posizione dipende dalla versione.
11. **Alla formazione** si scambia solo la differenza fra quello che c'è e il nuovo peso.
12. **Uscita dalla borsa** = la serie di prezzi finisce prima della formazione dopo (anche per cambio di simbolo): chiusura all'ultima chiusura. «Versioni con lo SPY» = V2 e V3: i soldi dei comprati vanno nello SPY; le vendite si ricoprono.
13. **Margine sotto il minimo**: tutte le posizioni ridotte in proporzione alla chiusura del giorno.
14. **Fine 2024**: posizioni valutate, non chiuse.
15. **Seconda probabilità**: la serie differenza (versione meno SPY) passata a `esame()` con gli Sharpe delle differenze delle 3 versioni, `n_versioni=3`.
16. **Azioni difficili da prestare**: sul passato non si sa quali erano; nessuno scarto, 3% per tutte.

## Dove sta ogni costo di `stock/README.md` (`conto.py`)
| Costo | Dove |
|---|---|
| Commissione 0 | nessuna riga |
| Tassa SEC 20,60 $ per milione venduto | `scambia()`, sulle vendite |
| Tassa FINRA 0,000166 $ per azione, massimo 8,30 $ | `scambia()`, sulle vendite |
| Registro degli scambi 0,000003 $ e asta 0,0043 $ per azione per lato | `scambia()` (si entra alla chiusura: tenuta per prudenza insieme allo scarto) |
| Scarto 0,02% (SPY e 100 più scambiate) o 0,05% | `scambia()` |
| Prestito 3% l'anno (accanto: zero) | giorno per giorno sul valore dei venduti, giorni di calendario su 360 |
| Dividendi | dentro i prezzi corretti di Alpaca («all»); SPY da Yahoo (chiusura corretta) |
| Debito 6,75% su 360 giorni, senza compenso dei corti | giorno per giorno sui comprati oltre il conto |
| Interessi sui contanti | `contanti.py`, sul conto meno i comprati (mai sul ricavato delle vendite) |
| Margine (comprati 25%, SPY 30%, venduti 30%/100% con minimi a quota) | controllo di ogni giorno |
| Tetto 200% | le tre versioni aprono al massimo al 180% |
| Operazione volontaria 100 $ | non si aderisce a nessuna |
| Quote intere allo scoperto | per difetto; la quota venduta davvero è in `risultati.csv` |
