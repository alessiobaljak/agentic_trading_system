# Prova 296: verifica prima del calcolo

Scritta il 2026-12-23 12:23 UTC, **dopo il cancello di partenza e prima di ogni numero della griglia**. Regole: `DUECENTONOVANTASEIESIMA.md` (commit a0fa35d, 23 dicembre 2026 12:19 UTC).
Programma: `duecentonovantaseiesima.py` (non ancora committato).

## Esito
Le regole sono eseguibili. I punti ambigui qui sotto hanno una scelta sola; nessuna cambia il senso delle regole.

## Cancello di partenza: passato
| base | finale mio | finale salvato | differenza massima di un giorno | pesi identici a quelli originali |
|---|---|---|---|---|
| F5 (lunedì) | 29,213123 | 29,213123 | 4,4e-16 | sì |
| G1 (ogni giorno) | 17,095967 | 17,095967 | 2,2e-16 | sì |

I valori finali sono il conto partito da 1. Stessi giorni fermi per lo stop. Dettagli in `risultati_duecentonovantaseiesima/cancello.json`.

## Punti ambigui e scelta fatta
1. **«Funding medio» nelle regole, somma nel codice.** Si usa la somma degli N giorni prima, arrotondata a 12 decimali come `sesta.funding_7`. A finestra fissa somma e media danno lo stesso ordine fra le monete, e con 7 giorni ridà esattamente la base.
2. **Monete con meno giorni della finestra.** Non succede per le monete scelte: l'universo chiede almeno 200 giorni di storia. Nessun filtro in più. Un giorno di funding mancante resta zero, come nel motore.
3. **Inizio del pannello con finestre lunghe.** Il pannello parte il 1 gennaio 2020: per le prime settimane del 2020 la finestra andrebbe prima del primo giorno (e in Python l'indice negativo rileggerebbe la fine del pannello). La somma parte dal primo giorno disponibile. Tocca solo la memoria della banda di F5 prima del 2021.
4. **La banda «entrata / uscita».** Come `pesi_banda`: si entra nel 20% (10%, 30%) con il funding più basso (comprati) o più alto (venduti) e si esce solo quando la moneta lascia il 40% (30%, 50%). Stesse disuguaglianze del codice originale.
5. **«20/20 (nessuna banda)».** Nessuna memoria: ogni volta stanno dentro solo le monete che entrano quel giorno. Con la formula originale e uscita pari all'entrata resterebbe una piccola memoria per le monete in parità esatta sul confine.
6. **Pesi uguali.** 1 diviso il numero di monete del lato; ogni lato somma 1 come con la volatilità.
7. **La moneta senza volatilità con i pesi uguali.** Resta fuori come nella regola usata: si cambiano solo i pesi, non le monete ammesse (servono almeno 20 rendimenti negli ultimi 30 giorni).
8. **Minimo di monete.** Resta quello del codice: meno di 20 monete utilizzabili, niente posizioni e memoria azzerata. Nessun minimo per lato oltre a questo (il minimo di 5 è della regola sulla tendenza, qui assente).
9. **Universo e partenza della memoria.** Le 100 monete della settimana, invariate. Come negli originali: la memoria della banda di F5 parte dal 2020, quella di G1 dal 4 gennaio 2021.
10. **Sharpe e anni.** Per lunedì e ogni giorno: rendimenti di tutti i 1456 giorni, base 365; «anno positivo» = rendimento composto dell'anno sopra zero.
11. **La posizione su 32.** Per Sharpe fra tutte le 32, come dice la «lettura scritta prima». Accanto si scrive la posizione con il criterio di allora applicato alla lettera (prima le regole con ogni anno positivo, poi lo Sharpe).
12. **I quarti della lettura.** Nessuna sovrapposizione: «regge» = posizione da 1 a 8 e almeno 90%; «non regge» = dalla 17 in giù oppure sotto il 75%; il resto «incerta».
13. **Confronto di G11 con G1.** Serie già salvate con lo stesso motore al 300% con lo stop: `base_G11_278` e `base_G1_275`.
14. **Confronto di G1 neutra con G1.** Non esiste una serie salvata di G1 neutra al 300% che copra anche il 2021. Si usa la coppia salvata dalla prova 88 (`risultati_ventiseiesima`, settimane, 100%, senza stop, ordini a mercato, base 52), tagliata al 29 dicembre 2024; accanto la coppia al 300% della prova 258 senza regola di uscita, che copre solo il 2022-2024. Quei file contengono o seguono altri periodi: si tengono solo le righe fino al 2024.
