# Prova 375 — l'ancora del massimo dell'anno fra le monete: comprare chi è vicino al massimo di 52 settimane, vendere chi è lontano (idea 418)

Regole scritte da strategy-scout il 2 gennaio 2027 (giro delle 08:20), prima di ogni calcolo di rendimento. Lo scout non ha visto risultati di altre prove.

## Fonte e perché
Jia, Simkins, Yan, Zhang e Zhao, «Psychological anchoring effect and cross section of cryptocurrency returns», Journal of Banking & Finance 182, 2026
(https://ideas.repec.org/a/eee/jbfina/v182y2026ics0378426625002122.html): la vicinanza al massimo di 52 settimane predice in positivo i rendimenti fra le monete.
Chi paga: chi usa il massimo dell'anno come ancora. Vende troppo presto la moneta che ci è tornata vicino («è cara») e tiene o ricompra quella molto sotto («è a sconto»).
Letto solo il riassunto della pagina citata: la formula, la frequenza e le quote qui sotto sono scelte mie, fisse.

## Parenti (solo nomi) e domanda diversa
Prove 207, 319, 117, 79. Domanda nuova: la sola vicinanza al massimo di 52 settimane, **fra le monete**, comprate contro vendute, ogni lunedì e in ogni stato del mercato.

## Dati e disponibilità
In casa: `research.src.lettori.giornaliere()` (chiusure, volume, funding). Niente da scaricare. La chiusura del giorno d−1 è nota alle 00:00 di d.

## Universo
Come da metodo (100 monete, decisione del lunedì, universo fino alla domenica compresa). In più: almeno 180 giorni con scambi prima della decisione. Bitcoin ed Ether si possono operare.

## Segnale
Ogni lunedì: vicinanza = chiusura di domenica / chiusura più alta degli ultimi 364 giorni chiusi, domenica compresa (per chi ne ha meno di 364, tutti quelli che ha; mai meno di 180; i giorni senza scambi non contano nel massimo).
La classifica è quella del metodo (punto 8): il quinto con la vicinanza più alta si compra, il quinto più basso si vende (punto 54: almeno 5 per lato).

## Ordini: entrata, uscita, tipo di ordine, spese
A mercato all'apertura del lunedì 00:00; si scambia la sola differenza (punto 55). Spese e funding come da metodo.

## Quote, posti, copertura
Come scritto nelle versioni. Pesi uguali dentro il lato. Nessuna leva: lordo 100% del conto.

## Versioni (al massimo tre, fisse; una è la principale)
* **A (principale)**: 50% comprato sul quinto vicino, 50% venduto sul quinto lontano, rifatto ogni lunedì.
* **B**: stesse classifiche, ogni gruppo tenuto 4 settimane: quattro gruppi sovrapposti, ciascuno un quarto del conto, compensati sul netto.
* **C**: 50% comprato sul quinto vicino, 50% venduto in Bitcoin (copertura), rifatto ogni lunedì. Bitcoin, se è nel quinto, si tiene netto (punto 28).

## Casi contati (solo conteggi, 2021-2024)
208 lunedì. Monete ammesse con 180 giorni (minimo / mediana / massimo): 2021 31 / 75 / 91; 2022 87 / 91 / 96; 2023 78 / 86 / 96; 2024 75 / 80 / 85. Per lato almeno 6 in ogni lunedì.
(Conteggio fatto con le monete con almeno 180 giorni dal 1° gennaio 2020.)

## Esame
Come da metodo.

## Controlli scritti prima (informano, non bloccano)
Controllo a caso (punto 47); ritardo (46); conto severo (60); senza i cinque giorni migliori; i due lati separati; quanto cambia il lato venduto rispetto alle monete appena quotate escluse.

## Il periodo chiuso: che cosa deve succedere per passare
Punto 12 del metodo.

## Che cosa la farebbe fallire
Il rimbalzo violento delle monete lontanissime dal massimo (il lato venduto è fatto di quelle); le inversioni di mercato del 2021 e del 2022.

## Adottata dalla sessione principale (2 gennaio 2027, prima di ogni calcolo)
Regole com'erano, nessun cambio.

## Chiuso prima del calcolo (sessione principale, 2 gennaio 2027, dopo la verifica di strategy-researcher; nessun rendimento calcolato)
1. **180 giorni dopo le 100**: si prendono le 100 del metodo, poi si tolgono quelle con meno di 180 giorni, senza sostituti.
2. **Giorni e massimo**: contano i giorni con volume sopra zero dal 1° gennaio 2020 alla domenica compresa; il massimo è la chiusura più alta fra gli ultimi 364 giorni di calendario con volume sopra zero. Un giorno mancante non fa saltare la moneta.
3. **B, ogni lunedì**: peso voluto = somma dei quattro gruppi (un quarto ciascuno), sul conto di quel lunedì; si scambia la differenza netta.
4. **B, avvio**: un gruppo solo e il resto in contanti (25%, 50%, 75%, 100%); una moneta uscita dall'universo resta nel suo gruppo fino alla scadenza; se sparisce la quota resta in contanti.
5. **C**: vendita di Bitcoin pari alla somma delle comprate davvero, in giù a 0,001; un ordine solo, netto.
6. **Lati separati**: contributo di ogni lato dentro lo stesso conto, secondo il segno della posizione netta; la somma dà il totale.
7. **Monete appena quotate**: solo A, solo lato venduto: con il filtro dei 180 giorni e senza (massimo sui giorni che ci sono, almeno 30); è un controllo, non una versione.
8. **Controllo a caso** su tutte e tre, seme 375; in B ogni gruppo estratto dura 4 settimane; in C si estraggono solo le comprate; netto e lordo.
9. Accanto, lo stesso conto con **10.000 USDT** (metodo, punto 63). Minuti: scarico autorizzato solo per i dieci giorni peggiori di una versione che passa.
