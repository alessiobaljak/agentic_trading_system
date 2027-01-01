# Prova 355 — la prima giornata in calo dopo una salita verticale, venduta contro il Bitcoin (idea 412)

## Fonte e perché
* Kristjan Kullamägi, la vendita delle salite «paraboliche», come la riporta Niv Goren, «Systemizing Kullamägi's Parabolic Short Setup», 10 febbraio 2025, https://stonkscapital.substack.com/p/systemizing-kullamagis-parabolic (titoli grandi: oltre il 50% in 3 giorni, tre giorni di fila in salita; obiettivo le medie a 10-20 giorni; stop stretto).
* Kazi Mezanur Rahman, «First Red Day Strategy», 27 luglio 2026, https://daytradingtoolkit.com/strategies/first-red-day-short-strategy (si vende quando il prezzo perde per la prima volta la chiusura del giorno prima).
* Video: «The Parabolic Short», https://www.youtube.com/watch?v=FdH01EimB6c (autore e data non letti; i guadagni dichiarati non contano).
Chi paga: chi è entrato negli ultimi giorni della salita, spesso a leva. Finché il prezzo sale la leva si regge da sola; alla prima chiusura in calo quei compratori sono in perdita e vendono o vengono liquidati. Le fonti sono di chi opera sulle azioni, non studi: la probabilità è bassa e va detto.

## Parenti (solo nomi) e domanda diversa
G5 (prova 62), G16 (prova 75), G26 (prova 104), PM (prova 134), la 156, FN (prova 308). Nessuna chiede di **aspettare la prima chiusura in calo dopo più giorni di salita** e di uscire al ritorno alla media a 10 giorni.

## Dati e disponibilità
Solo `lettori.giornaliere()` e `funding()`, in casa. Il segnale del giorno d si conosce alle 00:00 di d+1.

## Universo
Le 100 più scambiate con i 30 giorni fino a d−1 (metodo, punto 1, per un fatto del giorno). La moneta deve avere scambi in tutti i 15 giorni fino a d. Bitcoin non si opera (serve da copertura): se ha il segnale si salta.

## Segnale
Il giorno d:
1. le chiusure di d−3, d−2, d−1 sono ognuna più alta della precedente;
2. chiusura(d−1) / chiusura(d−4) − 1 ≥ S;
3. chiusura(d) < chiusura(d−1) (la prima giornata in calo).
Il «massimo della salita» H è il massimo più alto dal primo giorno della serie di chiusure in salita fino a d (la serie si guarda al massimo per 14 giorni all'indietro).

## Ordini: entrata, uscita, tipo di ordine, spese
* Entrata: vendita a mercato all'apertura di d+1. Se l'apertura è ≥ H si salta e si conta.
* Stop: H, dalla candela d'entrata (metodo, punto 33).
* Obiettivo: alla prima chiusura ≤ media delle ultime 10 chiusure (quella del giorno compresa), dall'entrata in poi, si esce all'apertura dopo.
* Uscita a tempo: all'apertura di d+11 (dieci giorni dopo l'entrata).
* Spese e funding come da metodo.

## Quote, posti, copertura
10% del conto venduto per posizione più, nelle versioni coperte, 10% comprato in Bitcoin (metodo, punti 28 e 56). Al massimo 5 posizioni (somma 100% copertura compresa). Più ordini che posti: prima la salita più grande. Senza copertura: stesso 10% e stesso limite di 5.

## Versioni (al massimo tre, fisse; una è la principale)
* **A (principale)**: S = 50% (la soglia della fonte), con copertura in Bitcoin.
* **B**: S = 30% (più casi: le monete fra le 100 più scambiate si muovono meno dei titoli piccoli), con copertura.
* **C**: S = 50%, senza copertura.

## Casi contati (solo conteggi, 2021-2024)
Operazioni senza sovrapposizioni per moneta, prima del limite dei posti (contate con Bitcoin compreso).

| | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|
| A e C (50%) | 147 | 28 (pochi casi) | 35 | 50 |
| B (30%) | 442 | 136 | 124 | 179 |

## Esame
Come da metodo. Anni 2018-2020: senza (lo stop chiede il massimo).

## Controlli scritti prima (informano, non bloccano)
1. Ritardo di un giorno nell'entrata.
2. Controllo a caso: 200 estrazioni, seme 355: stessi giorni, stesso numero di posizioni, monete a caso dell'universo, stesse uscite (H = massimo dei 4 giorni fino a d).
3. Senza i cinque giorni migliori; conto severo.
4. La stessa vendita senza aspettare la giornata in calo (entrata il giorno dopo che 1 e 2 sono veri), per sapere se l'attesa serve. È un controllo, non una versione.

## Il periodo chiuso: che cosa deve succedere per passare
Come da metodo, punto 12.

## Che cosa la farebbe fallire
La salita che riparte dopo un giorno di pausa e prende lo stop; il funding negativo pagato da chi vende le monete più affollate; pochi casi nel 2022 e nel 2023.

## Adottata dalla sessione principale (1° gennaio 2027, prima di ogni calcolo)
Regole com'erano, nessun cambio.

## Chiuso prima del calcolo (sessione principale, 1° gennaio 2027, dopo la verifica di strategy-researcher; nessun rendimento calcolato)
1. **Condizione 1**: tre salite di fila (d−3 sopra d−4, d−2 sopra d−3, d−1 sopra d−2). I conteggi tornano così.
2. **H**: il massimo più alto dal primo giorno che chiude sopra il giorno prima fino a d compreso, mai oltre d−14.
3. **Stop dentro il giorno**: l'ora non si conosce; la parte di Bitcoin di quella posizione si chiude all'apertura del giorno dopo.
4. **Funding del giorno dello stop**: tutti i regolamenti del giorno, esclusa la mezzanotte che apre il giorno dopo.
5. **Bitcoin**: ogni posizione porta il 10% del conto al suo ingresso; la somma si arrotonda in giù a 0,001 e cambia solo quando una posizione apre o chiude.
6. **Sotto i minimi**: se la somma resta sotto 0,001 la posizione nuova si salta e si conta. Un aumento della copertura sotto i 50 USDT non si esegue: la posizione si apre e lo scoperto si scrive. Riduzioni e chiusure sempre.
7. **Somma oltre il 100%**: si riduce la posizione nuova, copertura compresa, allo spazio rimasto; sotto il minimo si salta e si conta.
8. **Obiettivo**: vale anche la chiusura del giorno d'entrata, con uscita all'apertura di d+2; la media vuole tutte le 10 chiusure; uscita a mercato; lo stop toccato nello stesso giorno viene prima.
9. **Più ordini che posti**: prima la salita più grande (chiusura(d−1) / chiusura(d−4)); a parità il volume mediano, poi il nome.
10. **Ritardo di un giorno**: stesse operazioni, entrata all'apertura di d+2, H invariato, uscita a tempo all'apertura di d+12; si salta se l'apertura è da H in su.
11. **Controllo a caso**: per ognuna delle tre versioni, con la sua copertura; giorni e numero di entrate come quelle davvero aperte; monete estratte dall'universo di quel giorno (15 giorni di scambi, senza Bitcoin, non già in posizione, apertura sotto H); H = massimo da d−3 a d.
12. **Controllo senza attesa**: condizioni 1 e 2 fino a d−1, entrata all'apertura di d, H fino a d−1, uscita a tempo dieci giorni dopo; il resto uguale; sulle tre versioni.

