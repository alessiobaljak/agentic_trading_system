# Prova 223: letture scelte, scritte il 2026-12-30 alle 11:22:52 (ora universale), prima di scaricare i dati e prima di ogni rendimento

## Letture
1. **Giorni.** Sedute di GLD 2016-2024 (attese 2.264). Il rendimento del giorno t va dalla chiusura di t-1 alla chiusura di t: notte (t-1 -> t) e, per C e per il rimescolato, la seduta di t. 2.263 rendimenti.
2. **Aste.** Prezzi dall'elenco delle aste di Alpaca (non dalla barra giornaliera); se un'asta manca si usa la barra giornaliera e si conta quante volte.
3. **Quote intere.** Azioni = parte intera di quota x conto / prezzo di entrata. Per le aste si usa il prezzo d'asta stesso (l'ordine vero va messo pochi minuti prima: cambia al più qualche quota).
4. **Contanti.** La strategia non riceve interessi mai (neanche sul resto non investito); l'esame li sottrae da strategia e SPY.
5. **Debito (B).** 6,75% / 360 sulla parte del valore comprato oltre il conto, per ogni notte di calendario.
6. **SPY del confronto.** Rendimento totale da Yahoo (ricerca/dati/SPY.csv, Adj Close), chiusura su chiusura, negli stessi 2.263 giorni, senza spese.
7. **Versione C.** Dopo la notte, vendita allo scoperto di quote per 1,0 x conto all'apertura della barra al minuto delle 09:31, ricopertura all'apertura della barra delle 15:50. Nelle sedute che chiudono prima (ora dell'asta di chiusura) la ricopertura è 10 minuti prima della chiusura. Se la barra manca si prende la prima dopo, entro 5 minuti. 0,02% per lato; niente 0,0043 $ di giorno (non sono aste); prestito 0.
8. **Margine.** Notte: 25% del valore comprato (chiusura e apertura). C di giorno: il più alto fra 5 $ a quota e 30%, all'entrata, all'uscita e al massimo di giornata (GLD sopra 5 $). B usa 2 volte di notte, il massimo ammesso da Alpaca.
9. **Criterio 2.** Due numeri: probabilità di battere lo SPY di esame.py (Sharpe oltre i contanti) e probabilità con lo sconto per 3 versioni della serie (strategia meno SPY). Tutti e due almeno 0,80.
10. **Verdetto.** Si decide sulla versione A (fissata). B e C si calcolano con gli stessi quattro punti e si riportano.
11. **Criterio 3 (rimescolato).** Versione A, semi 0-99: per ogni giorno t, a sorte con probabilità 1/2, si tiene la notte (chiusura t-1 -> apertura t) oppure la seduta di t (compro all'asta d'apertura, vendo all'asta di chiusura), quota 1,0, stesse spese d'asta. "Il criterio 1 passa al massimo in 5" = il criterio 1 (contro lo SPY) passa in non più di 5 giri. "La media della notte vera sta sopra il 95% dei giri" = la media dei rendimenti netti giornalieri di A supera quella del giro in almeno 95 giri su 100.
12. **Fuori dal voto.** GLD comprato all'asta di chiusura del primo giorno e tenuto (quote intere, una commissione d'asta); in più, solo informazione, il solo giorno venduto di C.

## Dove sta ogni costo di stock/README.md (file prova.py)
| Voce di README | Dove |
|---|---|
| Commissione Alpaca 0 | nessuna riga: vale 0 |
| Tassa SEC 20,60 $ per milione venduto (applicata a tutti gli anni) | costante SEC, funzione vendita() |
| Tassa FINRA 0,000166 $ per azione, al massimo 8,30 $ per ordine | FINRA, FINRA_MAX, vendita() |
| Aste senza scarto | prezzi d'asta usati senza scarto |
| 0,0043 $ per azione per lato sulle aste (README, barre e aste) | costante ASTA, entrata e uscita di ogni operazione d'asta |
| Scarto 0,02% per lato in seduta | SCARTO, solo versione C di giorno (fuori seduta 0,10%: nessun ordine fuori seduta) |
| Prestito dei corti | 0 perché in giornata (regole della prova) |
| Dividendi | GLD non ne paga (si controlla: barre grezze uguali alle corrette); lo SPY li ha nel rendimento totale |
| Debito 6,75% su 360 | DEBITO, sulle notti con comprato oltre il 100% |
| Margine dei corti e dei lunghi, mai sotto zero | controllo in simula(), margine minimo riportato |
| Debito con gamba corta | non si presenta: corti e lunghi mai insieme |
| Commissione di GLD | dentro il prezzo |
| Base 10.000 $, quote intere | BASE, parte intera |

## Controlli dei dati fissati ora (se falliscono mi fermo)
2.264 sedute, nessuna doppia né a volume zero; aste mancanti al massimo 5 per lato; barre grezze uguali alle corrette; chiusura d'asta contro Yahoo: scarto al massimo 0,5%; apertura d'asta contro Yahoo al massimo 1%; barre 09:31 e 15:50 presenti (entro 5 minuti) in ogni seduta; 09:31 contro asta d'apertura al massimo 3%.

## Non verificato
Che le regole siano salvate in git non l'ho controllato (l'incarico vieta di leggere la storia di git). Le regole non citano risultati di altre prove né del 2025-2026 (solo nomi di parenti e una stima).

## Esito dei controlli (2026-12-30 11:24:42, ora universale; nessun rendimento calcolato)
Passati: 2.264 sedute (2016-01-04 / 2024-12-31), nessuna doppia né a volume zero, barre grezze uguali alle corrette, chiusure d'asta contro Yahoo al massimo 0,063%, aste d'apertura mancanti 0 e di chiusura 2, barre delle 15:50 tutte presenti.
**Falliti due, quindi mi sono fermato** come scritto sopra.
1. Apertura contro Yahoo oltre l'1%: un giorno, 2016-08-12. Asta Alpaca 129,10, barra giornaliera 129,12, barre al minuto dalle 09:30 intorno a 129,0-129,1, Yahoo 127,67. Lettura mia: è sbagliato Yahoo, non il prezzo che la prova userebbe.
2. Barra delle 09:31 mancante: un giorno, 2020-03-16. C'è la barra delle 09:30 e poi quella delle 09:45: lettura mia, è la sospensione di 15 minuti di tutta la borsa (circuito automatico), non un buco dei dati. Riguarda solo la versione C.

## Proposta per ripartire (decide la sessione principale)
(1) tenere il prezzo d'asta di Alpaca; (2) in C, il 2020-03-16 vendere alla riapertura delle 09:45 (un ordine a mercato mandato alle 09:31 si esegue lì). Proponendolo ho visto i prezzi di quel giorno: rispetto a saltare la vendita, questa è la scelta sfavorevole a C.

## Ripresa (2026-12-30 11:25:56, ora universale, ancora prima di ogni rendimento)
* Applicata l'«Aggiunta sui dati» di REGOLE.md: per il 12/8/2016 vale l'asta di Alpaca; in C l'entrata è la prima barra al minuto dalle 09:31 in poi, senza limite di 5 minuti (sostituisce quella frase della lettura 7). Il controllo su Yahoo esclude il solo 12/8/2016. La ricopertura delle 15:50 non cambia.
* Precisazione alle letture 10 e 11: il punto 3 è scritto sulla A. Per B lo calcolo con lo stesso sorteggio a quota 2,0 (con il suo debito). Per C (tiene già notte e seduta) il sorteggio non è definito: non lo calcolo. Il voto è sulla A.
