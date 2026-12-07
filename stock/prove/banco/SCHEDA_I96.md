# Scheda I96 — il seguito del mese nelle azioni molto scambiate

Scritta il 7 dicembre 2026 **prima di qualsiasi calcolo** su questa idea, con le regole comuni di `prove/BANCO.md`. Idea I96 di
`REGISTRO.md`, lotto 1 della coda della prova sui dati. Conta come **2 prove** (da sola e nella miscela).

## 1. L'idea e la fonte

Fra le azioni scambiate molto nell'ultimo mese, chi è salito continua a salire il mese dopo e chi è sceso continua a scendere (fra le poco
scambiate succede il contrario).

* Medhat e Schmeling, «Short-term Momentum», *Review of Financial Studies* 35 (2022); manoscritto accettato degli autori su City
  Research Online, https://openaccess.city.ac.uk/id/eprint/31278/ (letto: sezione 2.2, tabella I, tabella III pannello C).
* La versione che fa per noi è quella dello studio **sulle 500 azioni più grandi**: ogni fine mese le 500 si dividono in due metà per
  rendimento del mese e, separatamente, in due metà per giro (volume / azioni in circolazione); si compra la metà salita fra quelle molto
  scambiate, si vende la metà scesa fra quelle molto scambiate; pesi per capitalizzazione. Risultato: +0,42% al mese (t 4,91), 1963-2018.

## 2. La forma

**A**, passo **mensile**, solo sulla metà più scambiata.

## 3. Il segnale esatto

* **Quando:** alla chiusura dell'ultimo giorno di borsa di ogni mese (giorno D).
* **Il giro del mese** di ogni membro = somma, sui giorni del mese, di (volume del giorno / azioni in circolazione quel giorno). Azioni:
  l'ultimo numero di copertina depositato alla SEC prima del giorno (`prove/dati/P039_azioni.csv.gz`, codice di allora da
  `P039_codici.csv.gz`), con i frazionamenti fra la sua data di riferimento e il giorno (come la prova 39); volume non rettificato di
  Alpaca (tutte le borse). Senza azioni dalla SEC il titolo resta fuori.
* **La metà molto scambiata:** i membri con il giro del mese **sopra la mediana** dei membri con il giro quel mese.
* **Il segnale**, solo per questa metà: il rendimento del mese (chiusura rettificata di D / chiusura rettificata dell'ultimo giorno di
  borsa del mese prima − 1).
* **Il verso:** dentro la metà molto scambiata, si compra il 20% con il rendimento **più alto**, si vende allo scoperto il 20% **più
  basso**; al massimo 50 per lato. Gli altri membri non hanno il segnale; con meno di 100 titoli nella metà, quel mese in contanti.

## 4. I dati

* Prezzi e volumi giornalieri di Alpaca nel lavoro di GitHub; azioni in circolazione della SEC già nel repository (prova 39). Nessun
  caricatore nuovo.
* Decisioni da fine gennaio 2016 a fine novembre 2024.

## 5. La famiglia

**«il momento dei titoli»** (prove 13 e 73).

## 6. La previsione scritta prima (non decide)

Revisore delle idee del 5 dicembre (riga del registro): anche con l'effetto intero, fra le grandissime lo Sharpe dopo i costi è circa
0,41-0,45; su 9 anni il t verrebbe **circa 1,2**, sotto l'esame.

## 7. I punti che la forma lascia aperti, chiusi prima

* **Due metà × due metà, pesi per capitalizzazione** (lo studio sulle 500) → il 20% più alto e più basso dentro la metà molto scambiata,
  pesi uguali (forma A): scommesse più estreme sul rendimento del mese.
* **Nessun giorno saltato** a fine mese: la versione dello studio che salta gli ultimi giorni (più forte) non si usa; l'ordine
  all'apertura dopo è la sola distanza.
* **Il giro:** volume / azioni in circolazione, senza la correzione del NASDAQ (serve solo prima del 2004).
* Le 500 dello studio sono le più grandi del mese; qui i membri dell'S&P 500 di allora (quasi gli stessi).
