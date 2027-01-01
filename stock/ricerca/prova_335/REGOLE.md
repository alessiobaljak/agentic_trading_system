# Prova 335 — I vincenti dell'anno attorno ai conti: comprati prima dell'annuncio, venduti allo scoperto dopo

Scritta il 1° gennaio 2027 da strategy-scout-azioni, prima di ogni calcolo. Nessun rendimento guardato.

## Perché dovrebbe funzionare
I titoli che sono saliti di più nell'ultimo anno stanno sotto gli occhi dei piccoli investitori. Nei giorni prima dei conti li comprano per attenzione, non per informazione, e il prezzo sale; passato l'annuncio la domanda sparisce e il
prezzo torna indietro. Paga chi compra il titolo di moda alla vigilia.
Fonte: David Aboody, Reuven Lehavy, Brett Trueman, «Limited attention and the earnings announcement returns of past stock market winners», Review of Accounting Studies 15, 2010 (10.1007/s11142-009-9104-9): i titoli nel primo centesimo per
rendimento dei 12 mesi guadagnano oltre il mercato 1,58% nei cinque giorni fino all'annuncio e perdono 1,86% nei cinque dopo.
Parenti (solo nomi): 5 (settimana degli utili), 215 (volume prima dei conti). Domanda diversa: contano i **vincenti dell'anno**, e c'è la vendita dopo l'annuncio.

## Dati e disponibilità
Come la prova 334 (stessi file, tutti gratuiti e provati): annunci dai comunicati 8-K voce 2.02 della SEC con l'ora di accettazione, in `dati/p334/annunci.parquet` (se non c'è, si fa in `dati/p335/`; senza le società 1068125-1068128);
prezzi `dati/barre_tutte.parquet` e `dati/legame_tutte.parquet` con `correggi()`, via le barre a volume zero e i titoli di prova (CBX, IGZ, ZBZX, IBO fino al 2018); SPY da `dati/SPY.csv` e dalle aste. I prezzi partono dal gennaio 2016.

## Definizioni
* **R**: prima seduta in cui il comunicato 2.02 si può scambiare (accettato prima delle 16:00 di New York: quel giorno; dopo: la seduta seguente). Più comunicati entro 40 giorni: conta il primo.
* **P** (data prevista): la R dello stesso trimestre di un anno prima più 364 giorni (annuncio passato fra 320 e 410 giorni prima, il più vicino a 364); annullata se la società ha già un 2.02 nei 45 giorni precedenti.
* **Universo**: ogni fine mese le prime 1.500 società per mediana degli scambi in dollari, prezzo non corretto di almeno 5 $, con società legata.
* **Vincente**: rendimento a 12 mesi (252 sedute; nel 2016 quante ce ne sono, almeno 126) nel 5% più alto dell'universo, calcolato **alla chiusura della seduta prima dell'ordine**.

## Entrata, uscita, quote
* **Gamba prima dei conti**: vincente alla chiusura di P−6 → comprato all'asta di chiusura di P−5 (ordine «cls»), venduto all'asta di chiusura di P−1.
* Se il comunicato arriva prima (si vede l'8-K), si esce alla prima asta di chiusura dopo: succede, e si riporta quante volte.
* **Gamba dopo i conti** (non usa nessuna data stimata): società vincente alla chiusura di R−1 che pubblica il 2.02 → venduta allo scoperto all'asta di chiusura di R (ordine «cls»), ricomprata all'asta di chiusura di R+5. Per i comunicati usciti
  durante la seduta dopo le 15:45, R è la seduta seguente. Non si vende se il titolo in R o in R−1 è sceso di almeno il 10% (regola 201 della SEC; si guarda il prezzo delle 15:45 per R).
* Ogni posizione vale il **10% del conto**, al massimo 10 comprate e 10 vendute; se sono di più, prima i rendimenti a 12 mesi più alti.
* **Copertura**: la differenza fra comprato e venduto si pareggia con lo SPY alle aste; mercato lordo al massimo 200%. Le due gambe si riportano ai pesi solo all'entrata (le tenute sono di pochi giorni).
* Conto 10.000 $: 1.000 $ a posizione, corti in azioni intere (chi costa più di 1.000 $ si salta; si riporta quanti).

## Spese (`stock/README.md`)
Aste: scarto zero, 0,0043 $ per azione per lato; tasse SEC e FINRA sulle vendite; prestito 3% l'anno (accanto: zero, 15%, senza i titoli oggi non facili); dividendi; interessi sui contanti con `contanti=`; margine come da scheda.
Accanto, come informazione: 0,05% di scarto per lato.

## Le versioni (tre, fissata la V1)
* **V1 (fissata)**: le due gambe, vincenti nel 5% più alto.
* **V2**: solo la gamba dopo i conti (senza date stimate), coperta con lo SPY.
* **V3**: le due gambe, vincenti nel 10% più alto.

## Il conto a mente
5% di 1.500 sono 75 società, circa 3,2 annunci l'anno: 240 casi, cioè fino a 480 operazioni contando le due gambe. Nello studio il guadagno è 1,6-1,9% per operazione nel primo centesimo; qui si suppone la metà o meno (0,7%: 5% più alto, società
più scambiate, anni dopo la pubblicazione). 480 × 10% × 0,7% = circa 34% l'anno prima delle spese (prestito e commissioni circa 1-2%). Anche a un quarto dello studio (0,4%) fa circa 19%, sopra la media dello SPY del periodo.
I casi si ammassano nelle stagioni dei conti: il tetto di 10 per gamba ne taglia una parte.

## Come può guadagnare in un anno di borsa che scende
Il resto è pareggiato con lo SPY; in un anno di discesa i titoli di moda scendono dopo i conti più del mercato. Il pericolo è un crollo dei vincenti proprio mentre sono comprati (tenuta di pochi giorni).

## La lettura scritta prima
Passa solo se la V1 ha tutto questo sul 2016-2024:
1. rende più dello SPY degli stessi giorni con una discesa peggiore non superiore;
2. tutte e due le probabilità di battere lo SPY almeno 0,80 (`prova_001/esame.py` con `contanti=`, `sharpe_versioni=`, `n_versioni=3`);
3. segnale rimescolato (al posto dei vincenti, società dell'universo prese a caso fra quelle con un annuncio negli stessi giorni, stesso numero; 100 giri): il criterio del punto 1 passa al massimo in 5;
4. esame intero di `ricerca/giudizio.py`: **nessun anno 2016-2024 in perdita** oltre gli interessi sui contanti, t robusto da 3, probabilità da 0,80.

**2025-2026** (solo dopo esame e revisione, stesso codice): più dello SPY degli stessi giorni con discesa non peggiore, guadagno netto positivo, Sharpe almeno la metà di quello del 2016-2024.

## Cosa la fa fallire
Effetto sparito dopo la pubblicazione o solo nei titoli piccoli; vincenti che continuano a salire dopo i conti (la tendenza più forte dell'attenzione); troppi casi tagliati dal tetto o dai prestiti; un anno in perdita.

## Nota della sessione (1° gennaio 2027, prima di ogni rendimento)
Il file degli annunci è `dati/p334/annunci.parquet` (colonne `cik`, `acc`, `items`, `utc`, `ny` = ora di New York), fatto da `ricerca/annunci.py`; 2015 - 31/12/2024, tutte le società, anche quelle uscite dalla borsa. Le circa 900 società che mancavano dai depositi si stanno aggiungendo dalla SEC: il file è completo quando `dati/p334/annunci.log` dice «ANNUNCI COMPLETI». Il ricercatore non scarica niente dalla SEC.
