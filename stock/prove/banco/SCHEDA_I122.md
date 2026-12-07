# Scheda I122 — i riacquisti di azioni annunciati poco prima dei conti

Scritta il 7 dicembre 2026 **prima di qualsiasi calcolo** su questa idea, con le regole comuni di `prove/BANCO.md`. Idea I122 di
`REGISTRO.md`, lotto 3 della coda della prova sui dati. Conta come **2 prove** (da sola e nella miscela).

## 1. L'idea e la fonte

Chi annuncia un riacquisto grande di azioni poche settimane prima dei risultati di solito sa già che i conti saranno buoni: il titolo
sale intorno al comunicato.

* Amini e Singal, «Are Earnings Predictable?», *Journal of Economics and Finance* 44 (2020), pp. 528-562: solo il riassunto
  (https://ideas.repec.org/a/spr/jecfin/v44y2020i3d10.1007_s12197-019-09499-z.html): annunci da 6 a 15 e da 6 a 30 giorni prima dei conti;
  5,1% di rendimento anomalo in più dopo un riacquisto che dopo un'emissione (finestra da −1 a +30), 2,2% senza aggiustamento.
* Riassunti di terzi: CXO Advisory (https://www.cxoadvisory.com/buybacks-secondaries/repurchases-issuances-and-earnings-surprises/):
  riacquisti di almeno il 5% delle azioni, 891 casi in tutto il campione, circa 33 l'anno, più deboli nelle grandi e dopo il 2000;
  Quantpedia (https://quantpedia.com/strategies/earnings-announcements-combined-with-stock-repurchases): tenuta fino a 15 giorni dopo i conti.
* Contro: Fu e Huang (2016) e Bargeron, Bonaime e Thomas (2017). Dettagli: `IDEE_DA_SSRN.md`, pista 6 e allegato 7.

## 2. La forma

**C**, comprato, con N fissato dall'evento: dall'apertura dopo l'annuncio fino al **15° giorno di borsa dopo la data prevista del
comunicato**.

## 3. L'evento esatto

* **L'annuncio:** una notizia dell'archivio di Alpaca con **un solo** membro dell'S&P 500 fra i simboli (con due o più membri si salta e si
  conta) e nel titolo «buyback» o «repurchase» insieme a una fra «authoriz», «approv» e «announc» (minuscole). Per ogni titolo vale la
  prima notizia così in 30 giorni di calendario; le altre sono ripetizioni.
* **La taglia:** dal titolo o dal riassunto della notizia, il primo importo in dollari («$» seguito da un numero con «billion», «B»,
  «million» o «M») diviso la capitalizzazione alla chiusura del giorno di borsa prima (azioni in circolazione della prova 39 × chiusura non
  rettificata); oppure il primo numero di azioni («million shares») diviso le azioni in circolazione. Conta se è **almeno il 5%** (la soglia
  dello studio). Senza un importo leggibile si salta e si conta.
* **La vicinanza ai conti:** la data prevista del comunicato è la data di deposito dell'8-K con la voce 2.02 dell'anno prima **più 364
  giorni** (come la prova 30; se non è un giorno di borsa, il giorno di borsa dopo). L'annuncio conta se cade **da 6 a 30 giorni di
  calendario prima** della data prevista (la finestra più larga dello studio).
* **Ingresso:** all'apertura del primo giorno di borsa dopo la notizia (se esce prima delle 9:30 di New York, la stessa mattina) si compra
  il titolo per il 2% del conto e si vende lo SPY per lo stesso valore.
* **Uscita:** all'apertura del **16° giorno di borsa dopo la data prevista** (si tiene fino al +15). Al massimo 40 eventi aperti.

## 4. I dati

* Archivio delle notizie di Alpaca (`dati/notizie.py`, titoli e riassunti; mai nel repository). `prove/dati/P030_comunicati.csv.gz`
  (depositi dal 4 gennaio 2016, quindi date previste dal gennaio 2017) e `P039_azioni.csv.gz`: già nel repository. Prezzi di Alpaca.
* Nessun caricatore nuovo. Annunci da dicembre 2016 al 31 dicembre 2024.

## 5. La famiglia

**«comunicato»** (prove 30, 34 e 58), come la I121: il guadagno atteso sta nel comunicato sui risultati.

## 6. La previsione scritta prima (non decide)

Scettico del 7 dicembre (`IDEE_DA_SSRN.md`, allegato 7): debole proprio sulle grandi e dopo il 2000; circa 33 casi l'anno in tutta la
borsa; la sola replica fuori campione (2011-2016, +1,115%) sembra pari al mercato. Nella raccolta il segnale annuale «riacquista sì o no»
dà nel 2015-2024 +0,50% al mese (t 2,11) a pesi uguali e +0,18% (t 0,92) a pesi per valore. Nessun t stimato per questa regola.

## 7. I punti che la forma lascia aperti, chiusi prima

* **Le parole della notizia** prendono anche riacquisti già in corso: le parole dell'autorizzazione lo limitano; il resto è rumore che va
  contro l'idea (lettura prudente).
* **La data prevista e non quella vera** (come la I121): giusta nel 68% dei casi (prova 30).
* **Dall'annuncio fino a +15 dopo i conti:** l'ingresso è quello dell'abstract (si compra subito dopo l'annuncio); l'uscita quella di
  Quantpedia e CXO.
* **Solo il lato comprato:** il confronto con le emissioni dello studio non si fa (le emissioni sarebbero un'altra regola).
* **Il numero di casi** trovati nell'S&P 500 (la riga del registro chiedeva almeno 300) si scrive nei risultati: non decide più niente.
