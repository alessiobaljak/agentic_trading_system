# Prova 155: letture delle regole, fissate PRIMA di calcolare qualunque rendimento (23 dicembre 2026)

| N | Punto | Lettura fissata | Può cambiare l'esito? |
|---|---|---|---|
| A1 | «Quote riportate ai pesi solo ai cambi mensili» | A ogni ultimo giorno del mese `T0` i pesi tornano a quelli voluti (anche se `e` non cambia); in mezzo si lasciano correre. Accanto, solo controllo: riportare i pesi solo quando `e` cambia | quasi no (la deriva in un mese è piccola) |
| A2 | «solo sui mesi fino a m (almeno 36)» | La stima usa le coppie (k−1, k) con k ≤ m, m compreso; almeno 36 coppie; deviazione dei resti con divisore n−1. `netto` parte da ottobre 2006 | no nel 2010-2024 |
| A3 | V6: «rendimento dello SPY del mese (fino a P(m))» | Rendimento con dividendi da `P(m−1)` a `P(m)` (stessa finestra delle quote) | poco |
| A4 | V6: «diviso la sua deviazione standard sui mesi passati» | Deviazione (n−1) dei rendimenti da ottobre 2006 a m compreso, **senza** togliere la media (alla lettera); soglie e quote come V1. Accanto, solo controllo: togliendo la media dei mesi fino a m | sì, in teoria (V1 contro V6): vale la lettera; si scrive anche l'altra |
| A5 | «rende più di V6» | Rendimento annuo composto sul conto, in **entrambi** i periodi (2016-2024 e 2019-2024) | lettura prudente |
| A6 | Criterio del proprietario | Rendimento annuo composto sul conto (interessi compresi) sopra lo SPY degli stessi giorni E discesa peggiore non peggiore (come nelle prove 142-153) | no |
| A7 | 2019-2024 | Stessa serie tagliata (la posizione continua), non un conto ripartito da zero | quasi no |
| A8 | Inizio | Primo acquisto alla chiusura dell'ultimo giorno di borsa del 2015 (2009 per il 2010-2015), con il suo costo nel primo giorno; lo SPY di confronto è tenuto senza costi | quasi no |
| A9 | V5, settimane | Settimana di calendario; `P` = penultimo giorno di borsa della settimana, `T0` = ultimo; `netto` dalle settimane con `P` da ottobre 2006; almeno 36 coppie settimanali. La settimana spezzata a fine dati (30-31/12/2024) non genera ordini | no |
| A10 | V2 | `e = 1 − 0,3 z`, tagliato fra 0,5 e 1,5 | no |
| A11 | Soglie di V1 | Strette: `z > +0,5` e `z < −0,5` | no |
| A12 | Tassa SEC | 20,60 $ per milione su tutte le vendite di SPY e SSO, in tutti gli anni (come nelle prove recenti) | no |
| A13 | Permutazioni | Si rimescolano le quote mensili di V1 fra i mesi dello stesso periodo (108 per il 2016-2024; accanto 72 per il 2019-2024), con i costi; seme 155 | non giudica |
| A14 | «t robusto con il tetto ai giorni veri» | Il rapporto fra varianze non supera 1 (giorni efficaci ≤ giorni) | non giudica |

Le quote del file al giorno `P(m)` si considerano note alla chiusura di `T0`, il giorno dopo [presunzione: ProShares le pubblica in serata; non
esiste una copia datata che lo provi]. La misura «ordine alla chiusura del giorno dopo» (accanto) copre un giorno di ritardo in più.
