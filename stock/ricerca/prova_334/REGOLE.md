# Prova 334 — Il rimbalzo prima dei conti: comprati i titoli scesi e venduti quelli saliti nei tre giorni prima dell'annuncio

Scritta il 1° gennaio 2027 da strategy-scout-azioni, prima di ogni calcolo. Nessun rendimento guardato.

## Perché dovrebbe funzionare
Chi fa il mercato di un titolo non vuole restare con un magazzino grande la notte dei conti. Nei giorni prima dell'annuncio chiede quindi un compenso più alto a chi deve comprare o vendere in fretta: il prezzo si sposta troppo e torna
indietro quando escono i conti. Paga chi ha fretta di uscire o di entrare prima della notizia; incassa chi gli fa da controparte e porta il rischio dell'annuncio.
Fonte: Eric So e Sean Wang, «News-driven return reversals: liquidity provision ahead of earnings announcements», Journal of Financial Economics 114, 2014: il ritorno indietro attorno ai conti è circa sei volte quello dei giorni normali.
Dati dello studio vecchi (pubblicato nel 2014): dal 2016 è tutto dopo la pubblicazione.
Parenti (solo nomi): 5 (settimana degli utili), 215 (volume prima dei conti), 287 (calma prima dei conti), 219, 251. Domanda diversa: il **verso del movimento del titolo stesso** nei tre giorni prima decide se si compra o si vende.

## Dati e disponibilità
* Annunci: comunicati 8-K con la voce 2.02 della SEC, con data e ora di accettazione (`data.sec.gov/submissions/CIK##########.json` e i file vecchi, oppure `submissions.zip` come in `ricerca/scarica_depositi.py`). Gratuito. Provato il
  1° gennaio 2027: su 30 società prese fra le prime 1.000, 24 hanno la voce 2.02 (le estere non la usano), in media 3,2 annunci l'anno per società del campione: circa 3.000 casi l'anno su 1.000 società (conta in `dati/p334/conta.py`).
  Si salvano in `dati/p334/annunci.parquet` (dal 2015 al 31/12/2024). Si tolgono le società 1068125-1068128 (prove interne della SEC).
* Prezzi: `dati/barre_tutte.parquet` con `dati/legame_tutte.parquet` (`serie_complete.attacca_serie`), `rettifiche.correggi()`, via le barre a volume zero e i titoli di prova (CBX, IGZ, ZBZX, IBO fino al 2018).
* SPY: rendimento totale da `dati/SPY.csv`; aste di SPY per la copertura.

## Definizioni
* **Giorno di reazione R**: la prima seduta in cui il comunicato si può scambiare (accettato prima delle 16:00 di New York: quel giorno; dopo: la seduta seguente). Più comunicati 2.02 entro 40 giorni: conta il primo.
* **Giorno previsto P**: per lo stesso trimestre, la R di un anno prima più 364 giorni (prima seduta da lì in poi). Si prende l'annuncio passato fra 320 e 410 giorni prima di P, il più vicino a 364. La previsione si annulla se la società
  ha già pubblicato un 2.02 nei 45 giorni precedenti (cosa nota in quel momento).
* **Universo**: ogni fine mese le prime 1.000 società per mediana degli scambi in dollari del mese, prezzo non corretto di almeno 5 $, con società legata. Vale per il mese dopo.
* **Segnale**: rendimento del titolo meno quello dello SPY dalla chiusura di P−5 alla chiusura di P−2. **Noto alla chiusura di P−2.**
* **Soglie**: il 20° e l'80° percentile del segnale di tutti i titoli dell'universo con un annuncio previsto nelle 63 sedute precedenti (P−2 minore di oggi). Sotto il 20°: si compra. Sopra l'80°: si vende allo scoperto. Nel 2016, finché i casi passati sono meno di 200, non si entra.

## Entrata, uscita, quote
* Entrata all'asta d'apertura di P−1 (ordine «opg» mandato prima dell'apertura). Uscita all'asta di chiusura di P+2, qualunque cosa sia successa.
* Ogni posizione vale il **5% del conto**. Al massimo 20 comprate e 20 vendute insieme (100% e 100%). Se i candidati sono più dei posti, prima i segnali più estremi.
* **Copertura**: la differenza fra comprato e venduto si pareggia con lo SPY (comprato o venduto), rifatta quando entra o esce una posizione, alle aste. Il mercato lordo resta al massimo il 200%; ogni posizione si riporta al 5% solo all'entrata.
* Non si vende allo scoperto chi in P−2 è sceso di almeno il 10% (regola 201 della SEC). Due posizioni sullo stesso titolo insieme non si aprono.
* Conto di partenza 10.000 $: 500 $ a posizione. Allo scoperto solo azioni intere: i titoli sopra 500 $ non si vendono. Il ricercatore riporta quante posizioni non si aprono e quanto è piena davvero la gamba venduta.

## Spese (`stock/README.md`)
Aste: scarto zero, 0,0043 $ per azione per lato; tasse SEC e FINRA sulle vendite; prestito 3% l'anno sul valore venduto (accanto, solo come informazione: zero, 15%, e senza i titoli oggi non facili da prestare); dividendi incassati o pagati;
interessi sui contanti con `contanti=`; margine dei corti come da scheda. Accanto, come informazione: 0,05% di scarto per lato (se le aste non bastassero).

## Le versioni (tre, fissata la V1)
* **V1 (fissata)**: tutto come sopra.
* **V2**: universo le società dal 501° al 2.000° posto (meno scambiate: lo studio dice che l'effetto è più grande), con in più 0,05% di scarto per lato.
* **V3 (misura del limite alto)**: come V1 ma con la R vera al posto di P (le società annunciano la data settimane prima, ma non abbiamo l'elenco storico). Non può far passare la prova da sola.

## Il conto a mente
Circa 3.200 annunci l'anno, i due quinti estremi sono circa 1.300 operazioni; con i picchi di stagione ne entrano circa 1.000. Guadagno per operazione oltre il mercato: nello studio, **a memoria e da controllare sull'articolo**, circa 0,7% per
gamba; qui si suppone meno della metà (0,3%: società grandi, anni dopo la pubblicazione, data stimata). 1.000 × 5% × 0,3% = 15% l'anno, meno circa 1,5% di prestito e commissioni, più gli interessi sui contanti: circa 16%, sopra la media dello SPY
del periodo. Con l'effetto dello studio pieno, oltre il 30%. (Il testo dell'articolo non è stato letto numero per numero: un blocco ha fermato il comando.)

## Come può guadagnare in un anno di borsa che scende
Comprato e venduto sono pareggiati (con lo SPY il resto): il guadagno viene dalla differenza fra scesi e saliti, e il compenso per chi fa da controparte di solito cresce quando c'è paura.

## La lettura scritta prima
Passa solo se la V1 ha tutto questo sul 2016-2024:
1. rende più dello SPY degli stessi giorni con una discesa peggiore non superiore;
2. tutte e due le probabilità di battere lo SPY almeno 0,80 (`prova_001/esame.py` con `contanti=`, `sharpe_versioni=`, `n_versioni=3`);
3. segnale rimescolato (stessi giorni, stessi titoli candidati, comprato o venduto assegnato a caso con gli stessi numeri; 100 giri): il criterio del punto 1 passa al massimo in 5;
4. esame intero di `ricerca/giudizio.py`: **nessun anno 2016-2024 in perdita** oltre gli interessi sui contanti, t robusto da 3, probabilità da 0,80.

**2025-2026** (solo dopo esame e revisione, stesso codice): più dello SPY degli stessi giorni con discesa non peggiore, guadagno netto positivo, Sharpe almeno la metà di quello del 2016-2024.

## Cosa la fa fallire
Effetto sparito dopo la pubblicazione o solo nei titoli piccoli; data stimata troppo spesso sbagliata (il ricercatore riporta quante volte la R vera cade fra P−1 e P+2); prezzo già tornato nella notte fra P−2 e l'apertura di P−1; un anno in perdita.

## Nota della sessione (1° gennaio 2027, prima di ogni rendimento)
Il file degli annunci è `dati/p334/annunci.parquet` (colonne `cik`, `acc`, `items`, `utc`, `ny` = ora di New York), fatto da `ricerca/annunci.py`; 2015 - 31/12/2024, tutte le società, anche quelle uscite dalla borsa. Le circa 900 società che mancavano dai depositi si stanno aggiungendo dalla SEC: il file è completo quando `dati/p334/annunci.log` dice «ANNUNCI COMPLETI». Il ricercatore non scarica niente dalla SEC.
