# Prova 196 — verifica delle regole (12 dicembre 2026, prima del calcolo dei rendimenti)

Regole: `research/programma7/CENTONOVANTASEIESIMA.md`, committate in d374ad7. Esito: **eseguibili senza ambiguità che cambino il verdetto in modo da fermarsi; letture scelte scritte qui sotto (stesse del 189 dove vale).**

| # | Punto | Lettura scelta | Alternativa |
|---|---|---|---|
| 1 | Primo lunedì | 30 giorni dal 4 gennaio 2021 (inizio di F5), come il 189 con 180 giorni: **8 febbraio 2021**; l'ultimo lunedì è il 23 dicembre 2024 (203 settimane) | partire il 4 gennaio 2021 (il pannello ha dati dal 2020, ma con pochissime monete) |
| 2 | Mercato m | media semplice dei rendimenti chiusura su chiusura delle monete dell'universo della settimana di quel giorno (`prima.universo_del_giorno`), come il 189 | universo del lunedì |
| 3 | Residuo | regressione con intercetta sui giorni validi sia della moneta sia di m; scarto tipico con n-1 (campionario) | n-2 (cambia solo di poco la scala fra monete con n diverso) |
| 4 | Parkinson | giorni validi: massimo e minimo finiti, minimo > 0, massimo >= minimo; media del quadrato di ln(H/L) / (4 ln 2), radice; almeno 25 giorni validi | nessuna |
| 5 | Segno e pesi | punteggio = meno la volatilità; `pesi_banda` come F5 (long il quinto con la volatilità più bassa, short il più alta), esposizione 200%, nessuna regola di ripartenza (come il 189) | nessuna |
| 6 | Cancello 0, quota in comune | come il 189: lista = monete con peso diverso da zero; si ferma se la media sui lunedì «qualunque lato» supera il 60% con F5 o G1 | altra definizione |
| 7 | Beta a 90 giorni sul Bitcoin (cancello) | rendimenti chiusura su chiusura, minimo 60 giorni validi | nessuna |

Cancello 0 (solo liste, nessun rendimento): non ferma (55-57% qualunque lato, 28-32% stesso lato). Esame con il mazzo tagliato al periodo di sviluppo, come il 189; correlazioni con `settimane_F5` e `settimane_G1` tagliate al periodo di sviluppo.
