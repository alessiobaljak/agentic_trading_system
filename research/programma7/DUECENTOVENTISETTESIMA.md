# Prova 227: le stablecoin che entrano nei portafogli di Binance e il Bitcoin con l'Ether in acquisto (Etherscan)

Regole di strategy-scout del 15 dicembre 2026 (giro delle 08:17), scritte prima di ogni calcolo; numero confermato e committate dalla sessione principale lo stesso giorno (bozza in `bozze/regole_afflusso_stablecoin_borsa_2026-12-15.md`). **Aspetta la chiave** del servizio (iscrizione del proprietario).

Regole scritte il 15 dicembre 2026 da strategy-scout, **prima di ogni calcolo e prima di avere la chiave**. Da committare e numerare dalla sessione principale. Nessun risultato guardato. Usa gli stessi portafogli e lo
stesso scarico della prova 226 (una raccolta, due prove).

## Perché (chi perde dall'altra parte)
Il dollaro digitale che entra in borsa è **potere d'acquisto pronto**: chi vende Bitcoin o Ether a quel punto trova più compratori, e chi sta fuori (in contanti, non in borsa) compra più caro la settimana dopo. È l'idea della
«polvere asciutta», diffusa in commenti e video di analisi sulla catena; **non c'è per ora uno studio serio che l'abbia provata sul flusso verso la borsa**: il lavoro di Griffin e Shams (JF 2020) sull'emissione di Tether
si riferisce a un'altra cosa, e la nostra prova 130 non l'ha confermato (−0,46% a operazione). Prove vicine già no: 44 (offerta totale delle stablecoin, Sharpe 0,66 ma pari al Bitcoin tenuto, corretto 0,00), 100 (stablecoin nelle catene, fra
i gettoni). La differenza qui: non l'offerta totale ma **dove sta** (in borsa o fuori) e la variazione settimanale. Fonti video (solo idea): «Key Indicator Shows Capital Beginning to Flow Back Into Bitcoin»
(youtube.com/watch?v=upQXt02O0xw, autore e data non letti). **Motivo per cui conviene provarla anche con poca fiducia**: è la sola idea dei due dati che guadagna **quando il mercato sale** per un motivo proprio e non
è un lato di F5. Limite scritto: Tron (dove passa gran parte dell'USDT) non è nel dato; si legge solo Ethereum.

## Il dato (serie che serve, limiti noti)
Come la 226: Etherscan V2 `tokentx` (3 chiamate al secondo, 100.000 al giorno, Ethereum), con i contratti **USDT** `0xdAC17F958D2ee523a2206206994597C13D831ec7` e **USDC** `0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48` (a memoria; da verificare
sulla pagina del gettone prima del calcolo), sui portafogli dell'elenco della 226. Ogni stablecoin ha decine di milioni di trasferimenti nei portafogli caldi: per le finestre di blocchi servono circa 2.000-6.000 chiamate per portafoglio
e gettone (dentro il limite di un giorno, ma da fare in più giorni). Se non si finisce: si dice quale portafoglio manca e si usano solo i completi. Storia dal 2015; l'USDC dal 2018: lo sviluppo c'è tutto.

## Segnale
* Settimana *w* (lunedì 00:00 - domenica 24:00 UTC): `n(w)` = afflusso netto di USDT+USDC (dollari, 1 gettone = 1 dollaro) verso l'elenco, escludendo i giri interni dell'elenco.
* `z(w)` = (n(w) − media delle 26 settimane prima) / deviazione standard delle 26 settimane prima (solo passato). Prima della 27ª settimana di dati niente.
* Esecuzione: lunedì all'apertura 00:00 UTC (ordine a limite, costi 0,02% e scarto 0,01% su BTC e ETH, funding vero del perpetuo), una settimana.

## Le 3 varianti fisse
* **A**: se `z(w) > 0` comprare 50% Bitcoin + 50% Ether (perpetui, leva 1) per la settimana dopo; altrimenti contanti.
* **B**: come A ma con soglia `z(w) > +1` (solo gli afflussi eccezionali).
* **C**: come A ma con il **cambio di 4 settimane** dell'afflusso cumulato (somma di n sulle ultime 4 settimane contro le 4 prima): comprare se positivo.
Una famiglia, 3 varianti.

## Cancello 0 contro F5 e G1
Correlazione dei rendimenti settimanali di ogni variante (con gli zeri) con F5 sulle stesse settimane: soglia 0,30 (**si ferma** sopra). Si scrive anche la correlazione col Bitcoin tenuto: se oltre 0,85 la variante è «il Bitcoin con
un po' di contanti» e vale solo la parte seguente.

## Il periodo
Dal **4 gennaio 2021 (con le 26 settimane di partenza: il primo lunedì operativo è il 4 luglio 2021)** al **31 dicembre 2024**: sono circa 183 settimane; se l'USDC/USDT non coprono si dice. Dal 1° gennaio 2025 chiuso (`research/VAULT.md`).

## Condizione «promettente» (scritta ora; tutte devono valere, sullo sviluppo)
1. Netto positivo, **ogni anno positivo** (2021 mezzo anno, 2022, 2023, 2024), t robusto 3, **Sharpe corretto 0,80** (`asticella.esame`, V simmetrica e settimane efficaci; l'esame conta una famiglia nuova).
2. **A mercato fermo**: rendimento della variante meno (la quota di settimane in posizione × la media settimanale di 50% Bitcoin + 50% Ether nello stesso periodo) **positivo con t robusto almeno 2** (la 44 non l'avrebbe passato).
3. **Settimane in posizione fra 30% e 80%** (non sempre in posizione, non quasi mai); almeno 50 settimane in posizione.
4. **Discesa massima minore** di quella di 50% Bitcoin + 50% Ether tenuti (si scrive la differenza).
5. Controllo mescolato: lo stesso segnale con i valori di `z` **mescolati** a caso fra le settimane (1.000 volte): il rendimento reale deve stare sopra il 95° percentile dei mescolati.
6. Regola delle compagne (come 225): F5 + quota fissa 20% della variante deve battere in Sharpe F5 da sola **e** F5 + 20% Bitcoin, nello stesso periodo.
Non basta una condizione sola. Nessuna variante nuova dopo i risultati; giudizio a backtest-auditor.

## Cosa si consegna
`RISULTATI_<numero>.md`, codice, la serie `n(w)` e `z(w)`, ogni variante in `research/trials/`. Atteso (stima mia, USDT l'anno su 1.000 / probabilità / atteso): +150 / 0,03 / circa 4. Non è un'idea nuova nel concetto:
solo il dato è nuovo.
