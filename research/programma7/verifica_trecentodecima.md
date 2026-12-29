# Prova 310, verifica di eseguibilità (29 dicembre 2026)

Regole lette: `research/programma7/TRECENTODECIMA.md`, commit `3b5dbd6` (29 dicembre 2026 20:24 UTC). **Nessun rendimento calcolato né guardato**: solo conteggi
(entrate, giorni mancanti, ora del primo tocco, media del funding sui membri dell'universo). Dati solo con `vault.pannello_sviluppo()` e `vault.ore_sviluppo()`,
nulla dopo il 31 dicembre 2024. Niente registrato in `research/trials/` (nessuna variante eseguita), nessun commit.

## Esito
Le regole sono chiare nell'impianto; prima del calcolo vanno fissate le scelte sotto e va deciso cosa fare dei giorni mancanti del 2022.

## Domande da chiudere, con la scelta proposta

1. **Volume zero nei 30 giorni.** «Servono tutti i 30»: un giorno a volume zero (moneta ferma o tolta dal listino) conta? Con il conto letterale entrano 24 acquisti
   (FTTUSDT 2022) a escursione zero, cioè con soglia uguale all'apertura, su un prezzo fermo. **Proposta**: servono 30 giorni con volume sopra zero. Così spariscono
   tutti i casi a escursione zero senza una regola in più.
2. **Soglia quando l'escursione di ieri è zero o manca.** Se manca (buco o moneta nata ieri): nessun ordine. Se è zero: nessun ordine (con la scelta 1 non succede).
   Con escursione positiva la soglia è sempre sopra l'apertura. La soglia usa solo l'apertura di t e massimo e minimo di t−1; l'universo e il filtro usano dati fino
   a t−1. Il massimo di t serve solo a sapere se l'ordine è stato preso.
3. **Parità con la soglia.** 22 casi in A (11 in B) con massimo uguale alla soglia a meno dell'arrotondamento. **Proposta**: comprato se `massimo ≥ soglia × (1 − 1e-9)`.
4. **Moneta nell'universo senza candela in t.** Nessun ordine, il posto resta fermo: non si prende la ventunesima (userebbe un dato di t).
5. **Giorni mancanti nel pannello giornaliero (possibile errore dei dati, lo segnalo).** 26, 27 e 28 febbraio e 1 e 2 aprile 2022 mancano per 48-49 monete
   (242 delle 273 celle mancanti dal 2021, contando le monete-giorno interne). Bitcoin ed Ethereum sono completi. Effetti:
   - 8 acquisti di A (4 di B), del 25 febbraio e del 31 marzo 2022, si chiudono alla chiusura di t invece che all'apertura dopo;
   - le monete bucate escono dall'universo per 30 giorni (servono tutti i 30): circa 274 posti-giorno in 34 giorni, occupati da altre;
   - niente ordine il giorno dopo il buco, e il filtro delle 5 chiusure resta spento finché il buco è nella finestra.
   **Proposta**: eseguire alla lettera e dichiararlo; non riempire nulla (i dati sono della sessione principale). Se la sessione preferisce colmarli, va fatto **prima** del calcolo.
   Gli altri buchi noti delle candele a 1 ora (voci 60 e 65 del backlog) non toccano questa prova, che usa solo le giornaliere.
6. **Massimo del giorno e ordine dei fatti.** Confermato: non c'è stop né obiettivo, l'uscita è all'apertura dopo, quindi non serve sapere quando nella giornata è stato
   toccato il massimo. Conta solo per il funding (punto 9).
7. **Uscita e nuova entrata.** Si esce all'apertura di t+1 e lo stesso giorno può partire un ordine nuovo, più in alto: sono due operazioni distinte con spese piene,
   senza compensazione (4.069 volte in A, 1.928 in B, 209 in C).
8. **Ultimo giorno.** L'uscita del 31 dicembre 2024 sarebbe nel periodo chiuso: **proposta** chiusura del 31 (la regola «se non ha il giorno dopo»). 11 acquisti in A, 3 in B, 1 in C.
9. **Funding.** La colonna è la **somma dei tassi regolati dopo le 00:00 di t fino alle 00:00 di t+1 compresa** (le 00:00 di t sono del giorno prima). Chi compra in giornata
   ed esce alle 00:00 dopo paga quindi solo in eccesso i regolamenti caduti prima dell'entrata. Primo tocco della soglia (candele a 1 ora, 11.574 acquisti di A, conteggio
   del pannello di lettera): dalle ore 8 in poi 56%, dalle 16 in poi 20%; con regolamenti ogni 8 ore è in eccesso circa un quarto della somma addebitata.
   Funding medio per giorno di un membro dell'universo (non degli acquisti): 2021 +0,106%, 2022 −0,032%, 2023 −0,030%, 2024 +0,031%. A grandi linee l'approssimazione
   **penalizza** nel 2021 e 2024 e **accredita incassi non dovuti** nel 2022 e 2023; l'ordine di grandezza è di circa 1 punto l'anno sul capitale (stima, non misura sulle operazioni).
   Il funding stimato (senza il dato vero) tocca 44 acquisti di A, 23 di B, 0 di C.
10. **Colonna severa.** Lo scarto d'entrata 0,10% **sostituisce** 0,01/0,02% (l'uscita resta normale, commissione 0,05% invariata). «Solo il funding che si paga»: per ogni
    operazione `max(somma del giorno, 0)` sulla colonna del pannello. È il riparo contro l'incasso non dovuto del punto 9.
11. **Spese sul nozionale.** Con peso w: ingresso `w × (0,0005 + scarto)`, uscita `w × (0,0005 + scarto) × prezzo d'uscita / soglia`; funding `w × somma`. Leva al massimo 1 e
    solo acquisti: nessuna liquidazione possibile. Non c'è un motore ufficiale per questa forma: codice proprio con i costi di `motore5` (`scarto`) e `motore` (`TAKER`).
12. **Peso per posto.** Sempre 1/20 (C: 1/2), anche se i candidati fossero meno di 20: i posti vuoti restano fermi. Nel 2021-2024 sono sempre 20.
13. **Conto composto.** Rendimento del giorno = somma dei pesi per il netto delle operazioni aperte quel giorno, sul capitale d'inizio giorno; capitale composto ogni giorno.
    La discesa più grande è sul capitale a fine giornata (le discese dentro il giorno non si vedono).
14. **Serie per l'esame.** Settimane da lunedì, composte (prodotto di 1 + giorno, meno 1). L'esame (`asticella.periodo`) parte dal **4 gennaio 2021**: l'1-3 gennaio restano
    nei giorni ma non nell'esame (38 acquisti di A). La settimana del **30 dicembre 2024** ha solo 2 giorni e il suo lunedì + 6 cade nel 2025: `controlla_serie(..., "settimane")`
    e `tests/test_vault.py` la rifiutano. **Proposta**: si toglie dalla serie settimanale (resta in quella giornaliera); esame su 4 gennaio 2021 - 29 dicembre 2024, 208 settimane.
    Il «netto positivo ogni anno» è quello dell'esame (media delle settimane × 52, anno del lunedì); accanto l'anno composto.
15. **Monete rinate e contratti che non sono monete.** Nell'universo ci sono tre colonne di prima del rilancio (BNXUSDT, LITUSDT, TLMUSDT), trattate come contratti a sé;
    la colonna nuova rientra solo dopo 30 giorni suoi. Nell'universo entrano 176 colonne in tutto (conto di lettera); nessun contratto in `non_monete`, nessuna moneta stabile
    né indice. Stablecoin: elenco `trentesima.STABILI` + `USDT`, più `USTUSDT` (nessuna è nel pannello). Nessuna apertura lontana più del 20% dalla chiusura prima sui membri,
    nessuna candela incoerente.
16. **Esame e altre prove.** `asticella.esame` legge per i numeri non ufficiali le serie salvate delle altre prove: si stampa e si salva **solo** la voce delle candidate
    310 A, B, C (verdetto in vigore e regola di prima), senza gruppi né nomi.

## Conteggi rifatti (acquisti per anno 2021 / 2022 / 2023 / 2024)

| Variante | Nelle regole | Di lettera (media, volume zero ammesso) | Proposta (30 giorni con volume) |
|---|---|---|---|
| A | 2.972 / 2.691 / 2.955 / 2.959 | 2.972 / 2.709 / 2.955 / 2.959 | 2.972 / 2.695 / 2.955 / 2.959 |
| B | 1.598 / 1.226 / 1.517 / 1.499 | 1.598 / 1.223 / 1.517 / 1.499 | 1.598 / 1.228 / 1.517 / 1.499 |
| C | 171 / 135 / 162 / 171 | 171 / 135 / 162 / 171 | 171 / 135 / 162 / 171 |

Il 2022 di A e B non si riproduce esattamente con nessuna lettura provata (scarto da 2 a 18 acquisti); gli altri anni e C tornano al numero. Con la mediana al posto della media
non torna nessun anno di A: «volume medio» = media aritmetica.

Il filtro di B: `chiusura[t−1] > media(chiusura[t−5 .. t−1])`, compresa quella di t−1.

## Cancello proposto, prima dei rendimenti
1. I conteggi del programma sono **identici** alla colonna «Proposta» (o a quella di lettera, se la sessione sceglie il volume zero ammesso).
2. Minimo di acquisti in ogni anno: **A 2.000, B 900, C 100**.
3. Bitcoin ed Ethereum senza giorni mancanti; nessuna serie oltre il 31 dicembre 2024 (`controlla_serie`).

Se uno fallisce: ci si ferma senza calcolare rendimenti.

## Note
- `programma6/buchi_archivio.py` non è stato eseguito (scarica dati).
- Un comando iniziale conteneva per errore la lista della cartella dei dati: è stato bloccato dal divieto e non ripetuto.
