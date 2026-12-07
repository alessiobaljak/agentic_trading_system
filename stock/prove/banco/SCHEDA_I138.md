# Scheda I138 — lo squilibrio fra giorni su e giù del mese («binary bias»)

Scritta il 7 dicembre 2026 **prima di qualsiasi calcolo** su questa idea, con le regole comuni di `prove/BANCO.md`. Idea I138 di
`REGISTRO.md`, lotto 1 della coda della prova sui dati. Conta come **2 prove** (da sola e nella miscela).

## 1. L'idea e la fonte

Chi guarda **quanti** giorni un'azione è salita, e non **quanto**, sbaglia: le azioni con molti giorni in calo nel mese rendono di più il
mese dopo, quelle con molti giorni in salita rendono di meno.

* Fattinger, Hanspal, Koval e Steshkova, «Binary Bias and Stock Returns», 2026: **solo su SSRN, non letto**.
* Il lavoro precedente, Koval e Steshkova, «Do Investors Care About Negative Returns?», 2022: letto solo nei riassunti di terzi —
  Swedroe, https://www.evidenceinvestor.com/post/do-recency-bias-and-loss-aversion-lead-to-mispricings ;
  https://paperswithbacktest.com/strategies/do-investors-care-about-negative-returns ; 9epoch, https://9epoch.ai/research/failed-replication/
* **La regola qui sotto è la versione più vicina a quello che si legge**: il conto dei giorni in calo a peso uguale (la versione «FL»
  del 2022); la versione con i pesi che crescono verso i giorni recenti («WFL») e lo schema del 2026 hanno parametri che le fonti
  aperte non danno.

## 2. La forma

**A**, passo **mensile**.

## 3. Il segnale esatto

* **Quando:** alla chiusura dell'ultimo giorno di borsa di ogni mese (giorno D).
* **Chi:** i membri con almeno **15 rendimenti giornalieri** nel mese (come la prova 70), chiusure rettificate.
* **Il calcolo:** quota dei giorni in calo = (numero dei giorni del mese con rendimento **sotto zero**) / (numero dei giorni con un
  rendimento). I giorni a zero contano solo nel denominatore.
* **Il verso:** si compra il 20% con la quota **più alta** di giorni in calo, si vende allo scoperto il 20% con la **più bassa**; al
  massimo 50 per lato.

## 4. I dati

* Prezzi giornalieri di Alpaca nel lavoro di GitHub. Nessun caricatore nuovo.
* Decisioni da fine gennaio 2016 a fine novembre 2024.

## 5. La famiglia

**«rimbalzo»** (prove 3, 11, 57): è un segnale del mese appena finito, parente dell'inversione di breve.

## 6. La previsione scritta prima (non decide)

Scettico del 7 dicembre (`IDEE_DA_SSRN_CATALOGO.md`, sezione 4, riga 12): prima dei costi t circa 0,4 per la versione a peso uguale
(0,6 per quella con i pesi); **con i costi circa −0,8** (fra −1,2 e −0,4). Per passare servirebbe fra le grandi più di quanto gli autori
trovano su tutto il mercato. Riassunto di terzi del 2022: la versione a peso uguale rende 7,2% l'anno e «non è robusta».

## 7. I punti che la forma lascia aperti, chiusi prima

* **Peso uguale e non pesi crescenti:** la sola versione scritta per intero nelle fonti aperte. Lo dico chiaro: secondo il riassunto è
  la più debole.
* **Un mese di formazione** (con tre mesi, dice il riassunto, il segnale sparisce o si rovescia): un mese.
* **Decili, punti di taglio NYSE, dati tagliati allo 0,5%** del lavoro del 2022 → il 20% e i pesi uguali della forma A; nessun taglio dei
  dati (si contano solo i segni).
