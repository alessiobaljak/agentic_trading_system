# Prova 336 — letture delle regole, chiuse prima di ogni rendimento

Ora: 1° gennaio 2027, 09:56 (ora universale). Nessun rendimento calcolato né guardato. Lettera fissa: la più ovvia.

## Dati e segnale
1. **R**: comunicati 2.02 di `dati/p334/annunci.parquet` (senza le società 1068125-1068128). Accettato prima delle 16:00 di New York in un giorno di borsa: quel giorno; altrimenti la seduta dopo. Chiusure anticipate alle 13:00 non trattate.
2. **Più comunicati entro 40 giorni**: si conta il primo; il successivo conta solo se la sua R dista più di 40 giorni di calendario dall'ultimo contato.
3. **P**: da ogni comunicato contato, prima seduta dal giorno R + 364. Due previsioni della stessa società nello stesso giorno contano una volta.
4. **Annullata**: un 2.02 (anche non contato) con R fra P − 45 giorni di calendario e l'ordine, cioè **già noto alle 15:45 di New York del giorno P−2**. Un comunicato uscito dopo non si può sapere: la posizione si apre.
5. **Annuncio precedente**: comunicato contato con R fra 60 e 130 giorni di calendario prima di P (prima di R nella V3); se più di uno, il più recente. Segnale: chiusura corretta di R+1 su R−2 meno lo stesso di SPY (Yahoo, con dividendi).
6. **Universo**: per ogni mese, serie con almeno 10 barre, con l'ultima barra del mese, prezzo non corretto di almeno 5 $, società legata (`legame_tutte`), una serie per società, prime 1.000 per mediana degli scambi. Si usa quello del mese prima del giorno di entrata. Fondi tolti col nome solo se la società non ha comunicati 2.02.
7. **Soglie** («tutti gli annunci dell'universo delle 63 sedute precedenti»): i segnali di tutti i comunicati **veri** (non previsti) di società dell'universo la cui finestra R−2..R+1 è finita nelle 63 sedute prima del giorno di entrata (R+1 fra entrata−63 ed entrata−1). Almeno 200, altrimenti niente operazioni. «Sotto» e «sopra» sono stretti.
8. **Prezzi**: `barre_tutte.parquet`, via volume zero e titoli di prova, con `correggi()`.

## Entrata, uscita, quote
9. V1 e V2: asta di chiusura di P−2, uscita asta di chiusura di P+2. V3: asta di chiusura di R−2, uscita asta di chiusura di **R+1** (come scritto nella V3). Casi senza seduta di uscita entro il 31/12/2024: non si aprono.
10. Quota 10% (V2 5%) del conto alla chiusura precedente; quante azioni si decide col prezzo della chiusura precedente; i corti in azioni intere (arrotondati per difetto; se zero, non si apre e si conta). Ogni gamba al massimo 100% del conto quando si apre (lordo con la copertura al massimo 200%): l'ultima posizione si riduce allo spazio rimasto, sotto l'1% non si apre.
11. Stessa società già in portafoglio: la nuova si salta. I posti liberati dalle uscite di un'asta si possono riusare nella stessa asta.
12. **Copertura SPY**: rifatta a ogni asta di chiusura in cui c'è un'entrata o un'uscita, non nei giorni fermi. SPY venduto in azioni intere (per difetto); SPY comprato anche in frazioni.
13. **Regola 201**: non si vende se la chiusura di P−3 è almeno 10% sotto quella di P−4, oppure se il prezzo delle 15:45 di P−2 (ultima barra al minuto prima delle 15:45) è almeno 10% sotto la chiusura di P−3 (V3: R−3 e R−2). Il filtro vale anche per i casi del segnale rimescolato. Il calo toccato solo dentro la seduta (minimo) non blocca: si conta a parte quante vendite aveva toccato il −10%.
14. Titolo senza barra il giorno di uscita: ultimo prezzo noto. Asta mancante o lontana oltre 5% dalla barra grezza (anche richiesta col nome di allora): chiusura della barra, più 0,05% di scarto.

## Rimescolato e esame
15. **Segnale rimescolato**: fra tutti i casi candidati (tutte le previsioni con un segnale, non solo i decimi estremi) dello stesso giorno di entrata, il valore della reazione precedente si scambia a caso fra le società; poi si ricalcolano lato e ordine con le stesse soglie e gli stessi vincoli. 100 giri, seme 336.
16. Esame con `contanti=`, Sharpe delle tre versioni, `n_versioni=3`; periodo dal 4 gennaio 2016 (in contanti finché non c'è il segnale). La seconda probabilità è sulla serie «strategia meno SPY».
17. Lettura 1: rendimento composto l'anno sopra lo SPY e discesa più grande non più profonda.

## Costi di `stock/README.md`: dove stanno
| Costo | Dove (`conto.py`) |
|---|---|
| Commissione Alpaca 0 | non contata |
| 0,0043 $ per azione per lato, azioni e SPY | `commissione()` |
| Tassa SEC 20,60 $ per milione venduto; FINRA 0,000166 $ per azione, massimo 8,30 $ | `commissione()`, solo vendite |
| Scarto 0 nelle aste (0,05% se si ripiega sulla barra); accanto 0,05% per lato su tutto | `conto()`, variabile `sl` e `extra` |
| Prestito 3% l'anno sul valore dei corti, SPY compreso; accanto 0, 15%, senza i non facili | `conto()`, `costi["prestito"]` |
| Dividendi (incassati e pagati) | prezzi corretti `c_a` e Adj Close di SPY |
| Debito 6,75% (360 giorni) sui comprati oltre il 100%, non ridotto dai corti; accanto quello compensato | `conto()`, `costi["debito"]` |
| Interessi sui contanti (solo sulla parte non investita, i ricavi dei corti non rendono) | `conto()`, `interessi` |
| Margine dei corti e dei lunghi (SPY fondo 30%) | `conto()`, conta i giorni sotto il minimo |
| Adesioni volontarie 100 $ | non applicabili: nessuna adesione in tenute di 3-4 sedute |
| Regola 201 | punto 13 |
