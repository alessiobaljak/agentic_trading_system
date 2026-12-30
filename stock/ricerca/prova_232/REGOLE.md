# Prova 232: lo stesso giorno della settimana fra azioni

Scritte il 30 dicembre 2026, prima di ogni calcolo di rendimento. Nessun risultato di questa idea è stato guardato.

## Perché dovrebbe funzionare
Keloharju, Linnainmaa, Nyberg, «Return Seasonalities», Journal of Finance 71 (2016), 1557-1590, lavoro NBER 20815
(https://www.nber.org/papers/w20815): le azioni tendono a ripetere il rendimento relativo nello stesso periodo del calendario, e il
riassunto dice che succede anche alla frequenza giornaliera. **Non verificato**: la costruzione esatta della versione giornaliera del
lavoro; quella sotto è fissata qui. Meccanismo possibile: flussi che ritornano a giorni fissi (ribilanci, versamenti, coperture
settimanali) e che qualcuno deve assorbire. Chi paga: chi compra o vende per calendario e non per prezzo. Il campione del lavoro
finisce prima del 2016: tutto il 2016-2024 è successivo allo studio originale (lavoro del 2014).

Parenti (solo il nome): prove 213 (stesso mese del calendario), 14 (stessa mezz'ora), 179 (lunedì e venerdì, calme contro agitate).
Domanda nuova: il rendimento passato di ogni azione **nello stesso giorno della settimana** dice chi sale di più in quel giorno.

## Dati
* Barre giornaliere di Alpaca 2016-2024 (rettifica «all»), simboli da `simboli_noti()` di `stock/ricerca/simboli.py` (anche le società
  uscite), `correggi()` di `stock/ricerca/rettifiche.py`, barre a volume zero buttate. Gratis (chiavi aggiunte dal proxy).
* Solo società operative: serie agganciate con `attacca()` di `stock/ricerca/legame.py`; fondi quotati esclusi.
* SPY totale da Yahoo (`stock/ricerca/dati/SPY.csv`); contanti da `stock/ricerca/contanti.py`.
* Niente dopo il 31 dicembre 2024.

## Universo
Ogni primo giorno di borsa del mese: le 500 azioni con la mediana più alta di (prezzo per volume) nei 63 giorni precedenti, prezzo
grezzo almeno 5 $. Vale per tutto il mese. Niente elenchi di oggi.

## Segnale (noto una settimana prima)
Per il giorno di borsa d, per ogni azione dell'universo: media dei rendimenti chiusura su chiusura (dividendi compresi) nelle ultime
20 volte in cui il giorno della settimana era quello di d (almeno 16 presenti). Usa solo dati fino a d meno 7 giorni di calendario.

## Conto, entrata e uscita
Conto di 10.000 $. SPY sempre tenuto al 100%, più 40% comprato nelle 25 azioni con il segnale più alto e 40% venduto allo scoperto
nelle 25 più basse, a quote uguali (160 $ a titolo). Entrata all'asta di chiusura del giorno prima di d (ordine «cls»), uscita
all'asta di chiusura di d; si scambia solo la differenza netta. **Quote intere** da tutti e due i lati (gli ordini d'asta non
ammettono frazioni), arrotondate in giù sempre sui 10.000 $ di base: la posizione che non si apre resta vuota e si conta.
Si scrive quante sono e quanto è il lordo vero di ciascun lato.

## Spese (`stock/README.md`)
Scarto 0 nelle aste; 0,0043 $ per azione per lato; tassa SEC 20,60 $ per milione venduto; FINRA 0,000166 $ per azione; prestito 3%
l'anno sullo scoperto; dividendi pagati sul corto; debito 6,75% l'anno (su 360) sui lunghi oltre il 100% del conto, il ricavato dei
corti non lo riduce; margini e chiusura forzata come da README. SPY: scarto 0,02% solo alla prima entrata e nei ritocchi.
Accanto, solo come informazione: scarto 0,02% per lato sulle azioni (se l'asta non bastasse) e le 25+25 senza lo SPY.

## Versioni (tre, fissata la V1)
* **V1 (fissata)**: media delle ultime 20 volte.
* V2: media delle ultime 20 volte meno la media degli altri giorni nello stesso tratto di 20 settimane.
* V3: media delle ultime 52 volte (almeno 42).

Serie di tutte e tre dal 3 gennaio 2017 (il 2016 serve alla V3): otto anni. Tutte in `varianti.csv`.

## Lettura, scritta prima (tutte, sulla V1)
1. Criterio del proprietario: rende più dello SPY degli stessi giorni con discesa peggiore non superiore.
2. Le due probabilità di battere lo SPY almeno 0,80: Sharpe sopra quello dello SPY (`confronto_spy`) e serie differenza dallo SPY con
   lo sconto per 3 versioni (`esame` sulla differenza, `sharpe_versioni=` delle tre differenze, `n_versioni=3`).
3. Segnale rimescolato: 100 giri con la classifica mescolata a caso fra le azioni di ogni giorno, stesse spese; il criterio 1 passa al
   massimo in 5 giri su 100.
4. Esame intero (`esame(..., contanti=, sharpe_versioni=, n_versioni=3)` letto da `stock/ricerca/giudizio.py`): al massimo un anno in
   perdita oltre gli interessi, t robusto da 3, probabilità da 0,80.

## Il 2025-2026
Si apre solo dopo passaggio e revisione, stesso codice, V1: rende più dello SPY con discesa non superiore, netto positivo, Sharpe
almeno la metà di quello del 2017-2024.

## Cosa la fa fallire
Effetto sparito dopo la pubblicazione; margine più piccolo delle tasse e del prestito con scambio quasi totale ogni giorno; le quote
intere che svuotano il lato corto (azioni sopra 160 $); un solo lato che fa tutto il risultato con un rischio di mercato nascosto.
