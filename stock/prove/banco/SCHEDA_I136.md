# Scheda I136 — la forma del percorso dei prezzi nel mese (convessità)

Scritta il 7 dicembre 2026 **prima di qualsiasi calcolo** su questa idea, con le regole comuni di `prove/BANCO.md`. Idea I136 di
`REGISTRO.md`, lotto 1 della coda della prova sui dati. Conta come **2 prove** (da sola e nella miscela).

## 1. L'idea e la fonte

Conta come il prezzo è arrivato al rendimento del mese: le azioni con un percorso **curvo in su** (convesso: fermo e poi in salita alla
fine) rendono meno il mese dopo, quelle con un percorso **curvo in giù** (concavo) rendono di più. Chi guarda i prezzi pesa troppo gli
ultimi movimenti.

* Gulen e Woeppel, «Price-Path Convexity and Short-Horizon Return Predictability», *Journal of Financial and Quantitative Analysis*
  2025, copia libera della rivista: https://jfqa.org/wp-content/uploads/2025/05/25822_Price-path-convexity.pdf (pagine 2 e 16-17).
* Atilgan e altri, «Price-Path Convexity Around the World» (2026, 23 mercati): solo frasi del riassunto, non letto.
* La «rugosità» (Glasserman e He, «Buy Rough, Sell Smooth») **non** si usa: chiede dati di opzioni che non abbiamo.

## 2. La forma

**A**, passo **mensile**.

## 3. Il segnale esatto

* **Quando:** alla chiusura dell'ultimo giorno di borsa di ogni mese (giorno D).
* **Chi:** i membri con una chiusura in **ogni** giorno di borsa del mese e con la chiusura non rettificata di D di almeno **5 dollari**
  (filtro dello studio).
* **Il calcolo**, con le chiusure rettificate del mese: P1 = chiusura del primo giorno di borsa del mese, Pn = chiusura di D,
  M = (P1 + Pn) / 2, Media = media di tutte le chiusure del mese. **Convessità = (M − Media) / M.**
* **Il verso:** si compra il 20% con la convessità **più bassa** (percorso concavo, il gruppo CON1 dello studio), si vende allo scoperto il
  20% con la **più alta** (CON5); al massimo 50 per lato.

## 4. I dati

* Prezzi giornalieri di Alpaca nel lavoro di GitHub. Nessun caricatore nuovo.
* Decisioni da fine gennaio 2016 a fine novembre 2024.

## 5. La famiglia

**«rimbalzo»** (prove 3, 11, 57): gli autori scompongono il segnale come una media pesata dei movimenti del mese, con più peso agli
ultimi.

## 6. La previsione scritta prima (non decide)

Scettico del 7 dicembre (`IDEE_DA_SSRN_CATALOGO.md`, sezione 4, riga 10): prima dei costi t circa 0,74; con scarto, slittamento e prestito
ma senza commissioni t 0,28; **con le commissioni di Interactive Brokers «fisso» t −0,54** (costi doppi −1,81). Nello studio, fra le
grandi, 0,76% al mese (1963-2022), 0,70% nel 1993-2022 con Sharpe mensile 0,17.

## 7. I punti che la forma lascia aperti, chiusi prima

* **Pesi per capitalizzazione** (risultato principale dello studio) → pesi uguali della forma A; quinti → il 20%, uguale.
* **Il giorno saltato** dopo la formazione (una prova dello studio) non si usa: l'ordine all'apertura dopo è già un piccolo distacco.
* **Le chiusure rettificate** per il calcolo: un frazionamento a metà mese non deve sembrare un crollo; il filtro dei 5 dollari si legge
  sulla chiusura quotata.
* **Una sola finestra** (il mese di calendario, quella principale); le finestre di 10 e 5 giorni dello studio non si usano.
