# Prova 329 (azioni): comprare chi ha chiuso appena sopra un dollaro intero, vendere chi ha chiuso appena sotto
Regole scritte da strategy-scout-azioni il 1° gennaio 2027, prima di ogni rendimento. Solo dati fino al 31 dicembre 2024.

## Perché dovrebbe funzionare, e la fonte
Chi compra e vende usa i numeri interi come riferimento: ordini fermi e ordini di comando si ammassano sui dollari pieni, e la gente legge 24,99 come «ancora 24» e 25,01 come «ormai 25». Chi vende appena sotto il numero pieno
e chi compra appena sopra si muove per abitudine e non per notizie: paga chi sta dall'altra parte.
* Johnson, Johnson e Shanthikumar, «Round Numbers and Security Returns» (Harvard / Berkeley, 2007-2008; https://www.chesler.us/resources/academia/RoundNumbersandReturns.pdf): dopo una chiusura appena sopra un numero tondo il giorno
  dopo rende più che dopo una chiusura appena sotto; dal riassunto, fra 5 e 20 centesimi di punto al giorno, misurati sui prezzi a metà fra denaro e lettera, in tutti i gruppi per anno, grandezza, scambi e borsa.
* Bhattacharya, Holden e Jacobsen, «Penny Wise, Dollar Foolish» (Management Science, 2012): squilibrio fra compratori e venditori proprio attorno ai numeri tondi.
Limite detto subito: lo studio usa i primi anni dopo il 2001 e il vantaggio può essere sparito. Il testo intero dello studio non è stato letto oltre le prime pagine.

## Parenti nel registro (solo nomi)
Nessuna sul prezzo vicino al numero intero (cercati: autori, «tondo», «cifre finali», «numero intero», «centesim», «arrotond»). Vicine per il solo mestiere delle aste: 173, 272. Domanda diversa: le ultime due cifre del prezzo di chiusura.

## Dati (gratuiti, già in casa o raggiungibili)
* `stock/ricerca/dati/barre_tutte.parquet` (`c_r` = chiusura non corretta, quella che si vede sullo schermo; `o_a`, `c_a` corretti, da passare a `correggi()` di `ricerca/rettifiche.py`) e `legame_tutte.parquet` con `attacca_serie()`.
* Solo per la versione 2: barre al minuto di Alpaca (`feed=sip`, senza rettifiche), una richiesta al giorno di borsa per i titoli dell'universo, prezzo dell'ultimo scambio del minuto 15:44. Circa 2.250 richieste.
* Conteggio dei casi (fatto, `dati/p329/conta.py`, fondi non ancora tolti): 2.245 giorni dal febbraio 2016; in media 50 titoli al giorno «appena sopra» e 50 «appena sotto» fra i 500 più scambiati; minimi 28 e 26; prezzo mediano 87 $.

## Universo
Ogni giorno t le 500 società (fondi esclusi con un elenco proprio) con il più alto controvalore mediano degli ultimi 20 giorni, note alla chiusura di t, chiusura non corretta fra 5 e 250 $ (il tetto serve alle quote intere).
Barre a volume zero tolte; un nome e il suo vecchio nome contano una volta.

## Segnale
Centesimi = ultime due cifre di `c_r` del giorno t. «Sopra»: da 01 a 10. «Sotto»: da 90 a 99. Lo 00 non conta. Ordine: prima i più vicini al numero intero (sopra: centesimi; sotto: 100 meno centesimi), a pari distanza i più scambiati.
Noto alle 16:00 di t (versione 2: alle 15:45 di t).

## Entrata, uscita, quote
* **V1 (fissata).** Si comprano i primi 20 «sopra» e si vendono allo scoperto i primi 20 «sotto» all'asta d'apertura di t+1 (ordini consegnati prima delle 9:28); si chiude tutto all'asta di chiusura di t+1. Il 100% del conto per lato,
  pesi uguali (500 $ a posizione). Niente posizioni la notte. Se un lato ha meno di 20 nomi, ogni posizione resta al 5% e il resto sta fermo.
* **V2.** Stesso segnale sul prezzo delle 15:45 di t: si entra all'asta di chiusura di t e si esce all'asta di chiusura di t+1.
* **V3.** Come V1 ma solo centesimi 01-05 e 95-99 e prezzo fino a 100 $.
Vendita saltata se il titolo è sotto il divieto del calo del 10% (regola SEC 201) nel giorno d'entrata, cioè se in t è sceso del 10% o più.

## Spese (`stock/README.md`)
Commissione 0; tassa SEC 20,60 $ per milione venduto; tassa FINRA 0,000166 $ per azione venduta (al massimo 8,30 $); aste senza scarto, più 0,0043 $ per azione per lato; prestito 3% l'anno sul valore venduto allo scoperto,
contato per ogni giorno in cui c'è la posizione (anche se in giornata, per prudenza). Nessun debito: comprato 100%, venduto 100%. Dividendi: nella V2, chi è comprato incassa, chi è venduto paga.
Accanto, solo come informazione: prestito zero, prestito cinque volte più caro, senza i titoli oggi non facili da prestare, e scarto 0,02% per lato (se l'asta non si prende).

## Conto a mente
V1: 252 giorni × da 5 a 20 centesimi di punto di differenza fra i due lati (100% per lato) = da 13% a 50% l'anno lordo. Spese: circa 5 punti di commissione per azione (prezzo medio 80 $, quattro lati al giorno), 1 di tasse, 3 di prestito.
Netto atteso, se lo studio regge e il guadagno è nella seduta: da 4% a 40%. Se regge solo in parte o sta nella notte, sotto zero. Probabilità di passare stimata: 0,08. Se riesce può rendere 10-25 punti l'anno senza dipendere dalla borsa.
**Anno di borsa in forte calo:** comprato e venduto sono uguali e non c'è borsa sotto, quindi il guadagno dipende solo dalla differenza fra «sopra» e «sotto».

## Capitale di 10.000 $
40 posizioni da 500 $; col tetto di 250 $ ogni posizione apre almeno 2 azioni. Il ricercatore riporta quanto è comprata e venduta davvero ogni gamba (l'arrotondamento la tiene sotto il 100%) e quante posizioni non si aprono.

## La lettura scritta prima (2016-2024), tutte obbligatorie per la V1
1. Più dello SPY degli stessi giorni (rendimento totale, Yahoo) con una discesa peggiore non superiore.
2. Le due probabilità di battere lo SPY almeno 0,80 (Sharpe sopra quello dello SPY, e serie differenza), `ricerca/prova_001/esame.py` con `contanti=`, `sharpe_versioni=`, `n_versioni=3`.
3. Segnale rimescolato: ogni giorno le etichette «sopra» e «sotto» date a caso ad altrettanti titoli dell'universo; in 100 giri il criterio del punto 1 passa al massimo 5 volte.
4. Esame intero (`ricerca/giudizio.py`): nessun anno del 2016-2024 in perdita, guadagno contato oltre gli interessi sui contanti; t robusto da 3; probabilità da 0,80.

## Nel 2025-2026
Si apre solo se passa tutto e il revisore dice PASS. Stesso codice, V1: rende più dello SPY degli stessi giorni con discesa non superiore, e guadagno netto positivo.

## Cosa la fa fallire
Vantaggio sparito dopo la pubblicazione; guadagno solo nella notte (V1 in perdita, V2 no: si scrive, ma decide la V1); spese per azione sui titoli a basso prezzo più grandi della differenza; un anno in perdita.
