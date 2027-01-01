# Prova 337: la notte dopo la spinta dei fondi a leva di settore

Regole scritte il 1° gennaio 2027, prima di ogni calcolo di rendimento. Periodo: solo 2016-2024.

## Perché dovrebbe funzionare
I fondi a leva e inversi di settore devono, per contratto, comprare a fine seduta quando il loro settore è salito e vendere quando è sceso, qualunque sia il prezzo. La quantità è maggiore quanto più il settore si è mosso. Chi paga è il fondo (cioè chi lo tiene); chi incassa è chi prende l'altro lato in chiusura e lo richiude quando la pressione è passata.

Fonti:
* Bai, Bond e Hatch, «The Impact of Leveraged and Inverse ETFs on Underlying Stock Returns» (SSRN 1716999; Real Estate Economics 2015): la spinta di fine seduta sui titoli dentro i fondi in parte torna indietro subito dopo.
* Tuzun, «Are Leveraged and Inverse ETFs the New Portfolio Insurers?» (2013): i prezzi tornano indietro il giorno dopo.
* Shum, Hejazi, Haryanto e Rodier (Review of Finance 2016): il ribilancio muove i prezzi nell'ultima ora.
* Dubbio scritto prima: Ivanov e Lenkey (2018) sostengono che i flussi dei clienti dei fondi compensano gran parte del ribilancio; e lo studio è noto da anni, quindi il ritorno può essere sparito.

Parenti (solo i nomi): 68 (SPY e QQQ nel senso del giorno dalle 15:30 alla chiusura), 84 (la notte scelta su SPY, QQQ e IWM), 314 (VIXY in chiusura). Domanda diversa: i settori rispetto allo SPY, di notte, al contrario del movimento del giorno.

## Dati
* Barre al minuto di Alpaca dal 2016 (gratuite, `stock/README.md`): prezzo delle 15:45.
* Aste di chiusura e di apertura di Alpaca (`stock/ricerca/aste.py`, `scarica_aste.py`).
* Dividendi da Yahoo: chi è comprato li incassa, chi è venduto li paga. Frazionamenti: prezzo grezzo delle aste corretto con l'elenco dei frazionamenti (GDXJ, SOXX e XBI li hanno avuti).
* Controllo prima dei rendimenti: per ogni fondo e anno, quota di giorni con barra delle 15:45 e le due aste. Sotto il 95% per un fondo e anno: quel fondo quell'anno si toglie e si scrive.
* Conto dei casi fatto con le chiusure di Yahoo (solo conteggio, `dati/p337/tmp/conta.py`): con soglia 2% le sere con almeno un settore vanno da 122 a 210 l'anno; con 3% da 45 a 144.

## Universo
Nove fondi normali, ognuno con un fondo a leva sullo stesso settore attivo dal 2016: SOXX, XBI, XLF, XLE, XLK, XOP, GDX, GDXJ, IYR. SPY serve solo da copertura.

## Segnale (noto alle 15:45 di New York)
`d = (prezzo 15:45 / chiusura rettificata del giorno prima - 1) del fondo di settore - lo stesso numero dello SPY`. Caso se `|d| >= soglia`. Nei giorni di chiusura anticipata: prezzo a 15 minuti dalla chiusura.

## Entrata, uscita, quote
* Entrata all'asta di chiusura (ordine «cls», mandato entro le 15:50), uscita all'asta di apertura della seduta dopo (ordine «opg»).
* `d` positivo: si **vende** il fondo di settore; `d` negativo: si **compra**.
* Quota: 50% del conto per caso; con più di due casi nella stessa sera, 100% diviso in parti uguali.
* Copertura: SPY in senso opposto per il netto delle posizioni di settore (stessa asta). Comprati più venduti mai oltre il 200%.
* Fuori dai casi il conto è in contanti con gli interessi.
* Spese: commissioni 0, scarto 0 nelle aste (`stock/README.md`), tasse SEC e FINRA sulle vendite, 0,0043 $ per azione per lato, prestito 3% l'anno sui venduti per le notti tenute (giorni di calendario). Accanto, solo come informazione: 0,02% per lato in entrata e in uscita (aste dei fondi piccoli), prestito zero e prestito al 15%.

## Versioni (tre)
* **V1 (fissata)**: nove fondi, soglia 2%, tutti e due i versi.
* V2: come V1 con soglia 3%.
* V3: come V1, solo dopo i cali (si compra il settore, si vende lo SPY).

## Il conto a mente
Circa 170 sere l'anno, con circa 100% in settori e 100% in SPY. Se il ritorno medio rispetto allo SPY è 0,10% a sera: 17% l'anno, meno 1-2% di prestito e tasse, più circa 2% di interessi: circa 17%. Con 0,05% a sera: circa 9%, sotto la borsa. Ci arriva solo se il ritorno è almeno di circa 0,08% a sera: possibile ma non probabile.

## Anno di borsa in calo
La versione fissata non tiene la borsa: nei ribassi i movimenti di settore sono più grandi e più frequenti, e può chiudere in guadagno.

## Lettura (scritta prima)
Passa se la V1, tutte insieme:
1. rende più dello SPY degli stessi giorni (2016-2024, SPY con dividendi) con una discesa peggiore non superiore;
2. ha le due probabilità di battere lo SPY almeno 0,80 (Sharpe sopra quello dello SPY, e serie differenza con lo sconto), con `stock/ricerca/prova_001/esame.py`, `contanti=`, `sharpe_versioni=` e `n_versioni=3` (solo queste);
3. segnale rimescolato: 100 giri; in ognuno, per ogni fondo e anno, lo stesso numero di sere per verso è sorteggiato fra tutte le sere. Il criterio del punto 1 passa al massimo in 5 giri su 100. Accanto, come informazione, la posizione del guadagno vero fra i 100.

**Esame intero (obbligatorio, `stock/ricerca/giudizio.py`)**: nessun anno del 2016-2024 in perdita (oltre gli interessi sui contanti), t robusto da 3, probabilità da 0,80.

Con 10.000 $: le posizioni sono fondi liquidi con quote intere sui venduti; il ricercatore conta quante non si aprono (attese: nessuna) e riporta quanto è venduta davvero la gamba.

## Secondo periodo (2025-2026)
Solo dopo esame e revisione, stesso codice: la V1 deve rendere più dello SPY degli stessi giorni con discesa non peggiore.

## Cosa la fa fallire
Ritorno medio troppo piccolo; i settori che continuano invece di tornare indietro (notizie vere del giorno); un anno di tendenza forte in un settore (energia, semiconduttori, oro) che porta un anno in perdita.
