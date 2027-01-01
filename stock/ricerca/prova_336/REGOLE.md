# Prova 336 — La reazione ai conti di tre mesi prima presa al contrario

Scritta il 1° gennaio 2027 da strategy-scout-azioni, prima di ogni calcolo. Nessun rendimento guardato.

## Perché dovrebbe funzionare
Per anni chi aveva reagito bene ai conti tendeva a reagire bene anche la volta dopo. La cosa è diventata famosa e molti comprano in anticipo i vincenti dell'ultima volta e vendono i perdenti: nei titoli facili da scambiare hanno esagerato, e
all'annuncio seguente il prezzo va al contrario. Paga chi si affolla su una regola vecchia.
Fonte: Jonathan Milian, «Unsophisticated arbitrageurs and market efficiency: overreacting to a history of underreaction?», Journal of Accounting Research 53, 2015: fra le società con opzioni quotate, il decimo con la reazione precedente più alta
rende all'annuncio seguente 1,59 punti meno del decimo con la più bassa.
Parenti (solo nomi): 3 (deriva dopo gli utili), 219, 251. Domanda diversa: la reazione **della stessa società al trimestre prima**, scambiata attorno all'annuncio dopo.

## Dati e disponibilità
Come la prova 334 (gratuiti e provati): comunicati 8-K voce 2.02 della SEC con l'ora di accettazione, in `dati/p334/annunci.parquet` (se non c'è, in `dati/p336/`; senza le società 1068125-1068128); `dati/barre_tutte.parquet` e
`dati/legame_tutte.parquet` con `correggi()`, via le barre a volume zero e i titoli di prova (CBX, IGZ, ZBZX, IBO fino al 2018); SPY da `dati/SPY.csv` e dalle aste. I prezzi partono dal 2016: si opera da quando c'è una reazione precedente.

## Definizioni
* **R**: prima seduta in cui il comunicato 2.02 si può scambiare (prima delle 16:00 di New York: quel giorno; dopo: la seguente). Più comunicati entro 40 giorni: conta il primo.
* **P** (data prevista): la R dello stesso trimestre di un anno prima più 364 giorni (annuncio fra 320 e 410 giorni prima, il più vicino a 364); annullata se la società ha già un 2.02 nei 45 giorni precedenti.
* **Universo**: ogni fine mese le prime 1.000 società per mediana degli scambi in dollari, prezzo non corretto di almeno 5 $, con società legata (al posto di «quelle con opzioni quotate», che nel passato non abbiamo).
* **Segnale**: per l'annuncio precedente (60-130 giorni prima di P), rendimento del titolo meno SPY dalla chiusura di R−2 alla chiusura di R+1. Noto settimane prima.
* **Soglie**: il 10° e il 90° percentile del segnale di tutti gli annunci dell'universo delle 63 sedute precedenti (almeno 200 casi). Sotto il 10°: si compra. Sopra il 90°: si vende allo scoperto.

## Entrata, uscita, quote
* Entrata all'asta di chiusura di P−2, uscita all'asta di chiusura di P+2.
* Ogni posizione vale il **10% del conto**, al massimo 10 comprate e 10 vendute; se sono di più, prima i segnali più estremi.
* **Copertura**: la differenza fra comprato e venduto si pareggia con lo SPY alle aste; mercato lordo al massimo 200%.
* Non si vende chi in P−3 o P−2 (prezzo delle 15:45) è sceso di almeno il 10% (regola 201 della SEC).
* Conto 10.000 $: 1.000 $ a posizione, corti in azioni intere (si riporta quanti non si aprono).

## Spese (`stock/README.md`)
Aste: scarto zero, 0,0043 $ per azione per lato; tasse SEC e FINRA sulle vendite; prestito 3% l'anno (accanto: zero, 15%, senza i titoli oggi non facili); dividendi; interessi sui contanti con `contanti=`; margine come da scheda.
Accanto, come informazione: 0,05% di scarto per lato.

## Le versioni (tre, fissata la V1)
* **V1 (fissata)**: come sopra.
* **V2**: soglie al 20° e all'80° percentile, posizioni del 5%, al massimo 20 per gamba.
* **V3 (misura del limite alto)**: come V1 ma con la R vera al posto di P, dalla chiusura di R−2 alla chiusura di R+1. Non può far passare la prova da sola.

## Il conto a mente
Circa 3.200 annunci l'anno, i due decimi estremi sono circa 640 operazioni, circa 600 entrano. Nello studio il divario è 1,59 punti, cioè circa 0,8% per gamba; qui si suppone 0,3% (data stimata, anni dopo la pubblicazione).
600 × 10% × 0,3% = 18% l'anno, meno circa 1,5% di spese, più gli interessi sui contanti: sopra la media dello SPY del periodo. A 0,1% per operazione non ci arriva.

## Come può guadagnare in un anno di borsa che scende
Comprato e venduto sono pareggiati (il resto con lo SPY): conta solo la differenza fra le due gambe.

## La lettura scritta prima
Passa solo se la V1 ha tutto questo sul 2016-2024:
1. rende più dello SPY degli stessi giorni con una discesa peggiore non superiore;
2. tutte e due le probabilità di battere lo SPY almeno 0,80 (`prova_001/esame.py` con `contanti=`, `sharpe_versioni=`, `n_versioni=3`);
3. segnale rimescolato (stessi annunci candidati, reazioni precedenti scambiate a caso fra le società; 100 giri): il criterio del punto 1 passa al massimo in 5;
4. esame intero di `ricerca/giudizio.py`: **nessun anno 2016-2024 in perdita** oltre gli interessi sui contanti, t robusto da 3, probabilità da 0,80.

**2025-2026** (solo dopo esame e revisione, stesso codice): più dello SPY degli stessi giorni con discesa non peggiore, guadagno netto positivo, Sharpe almeno la metà di quello del 2016-2024.

## Cosa la fa fallire
L'esagerazione si è corretta dopo la pubblicazione (2015) o è tornata la vecchia tendenza a proseguire (allora la V1 perde); data stimata spesso sbagliata; effetto nullo nelle 1.000 più scambiate; un anno in perdita.

## Nota della sessione (1° gennaio 2027, prima di ogni rendimento)
Il file degli annunci è `dati/p334/annunci.parquet` (colonne `cik`, `acc`, `items`, `utc`, `ny` = ora di New York), fatto da `ricerca/annunci.py`; 2015 - 31/12/2024, tutte le società, anche quelle uscite dalla borsa. Le circa 900 società che mancavano dai depositi si stanno aggiungendo dalla SEC: il file è completo quando `dati/p334/annunci.log` dice «ANNUNCI COMPLETI». Il ricercatore non scarica niente dalla SEC.
