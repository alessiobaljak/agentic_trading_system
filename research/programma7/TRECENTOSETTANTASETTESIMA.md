# Prova 377 — l'ordine dei rendimenti: comprare le monete andate bene tempo fa e male di recente nell'ordine, vendere le opposte (idea 420)

Regole scritte da strategy-scout il 2 gennaio 2027 (giro delle 08:20), prima di ogni calcolo di rendimento. Lo scout non ha visto risultati di altre prove.

## Fonte e perché
Mohrschladt, «The ordering of historical returns and the cross-section of subsequent returns», Journal of Banking & Finance 125, 2021
(https://ideas.repec.org/a/eee/jbfina/v125y2021ics0378426621000224.html): sulle azioni, conta **in che ordine** sono arrivati i rendimenti, a parità di quanto hanno reso.
Chi paga: chi dà troppo peso agli ultimi giorni. Compra caro ciò che è andato bene di recente (dentro lo stesso mese) e vende a sconto ciò che è andato male di recente.
Sulle monete, che scambiano al dettaglio, l'errore dovrebbe essere più forte: è un'ipotesi, lo studio è sulle azioni. Formula presa da riassunti di seconda mano, verso compreso: è fissata qui.

## Parenti (solo nomi) e domanda diversa
Prove 144, 192, 316. Domanda nuova: la correlazione fra rendimento di un giorno e la sua distanza nel tempo, che non guarda quanto la moneta ha reso.

## Dati e disponibilità
In casa: `research.src.lettori.giornaliere()`. Niente da scaricare.

## Universo
Come da metodo (100 monete, decisione del lunedì).

## Segnale
Per ogni moneta, sui rendimenti degli ultimi 28 giorni chiusi (domenica compresa): CRO = correlazione fra il rendimento del giorno e k, il numero di giorni fra quel giorno e la domenica (domenica 0, il più vecchio 27).
CRO alto = rendimenti più alti lontano e più bassi di recente. Si comprano il quinto con CRO più alto, si vendono il quinto con CRO più basso. Servono tutti i 28 rendimenti.

## Ordini: entrata, uscita, tipo di ordine, spese
A mercato il lunedì alle 00:00; si scambia la differenza. Spese e funding come da metodo.

## Quote, posti, copertura
50% comprato, 50% venduto, pesi uguali nel lato, nessuna leva.

## Versioni (al massimo tre, fisse; una è la principale)
* **A (principale)**: CRO a 28 giorni, ogni gruppo tenuto 4 settimane (quattro gruppi sovrapposti da un quarto, compensati), come la tenuta di un mese dello studio.
* **B**: CRO a 28 giorni, rifatto tutto ogni lunedì.
* **C**: CRO su 52 rendimenti settimanali (k = settimane di distanza; per chi ne ha meno, almeno 26), ogni lunedì.

## Casi contati (solo conteggi, 2021-2024)
208 lunedì. Monete con i 30 giorni richiesti: 76-100 nel 2021, 100 dal 2022: almeno 15 per lato. Per C (180 giorni) minimo per anno 31 / 87 / 78 / 75.

## Esame
Come da metodo.

## Controlli scritti prima (informano, non bloccano)
Controllo a caso (punto 47); ritardo (46); conto severo (60); senza i cinque giorni migliori; i due lati separati.

## Il periodo chiuso: che cosa deve succedere per passare
Punto 12 del metodo.

## Che cosa la farebbe fallire
L'effetto non passa dalle azioni alle monete; il lato venduto preso in una fiammata.

## Adottata dalla sessione principale (2 gennaio 2027, prima di ogni calcolo)
Regole com'erano, nessun cambio.

## Chiuso prima del calcolo
Lo riempie la sessione principale dopo la verifica.
