# Scheda I97 — gli «angeli caduti» contro le obbligazioni ad alto rendimento

Scritta il 7 dicembre 2026 **prima di qualsiasi calcolo** su questa idea, con le regole comuni di `prove/BANCO.md`. Idea I97 di
`REGISTRO.md`, lotto 5 della coda della prova sui dati. Conta come **2 prove** (da sola e nella miscela).

## 1. L'idea e la fonte

Quando un'obbligazione perde il giudizio «sicuro» (un «angelo caduto»), assicurazioni e fondi sono obbligati a venderla: il prezzo scende
più del giusto e poi recupera. Un fondo che tiene solo angeli caduti (ANGL) dovrebbe rendere più di uno che tiene tutte le obbligazioni ad
alto rendimento (HYG).

* Ellul, Jotikasthira e Lundblad, «Regulatory Pressure and Fire Sales in the Corporate Bond Market», *Journal of Financial Economics* 101
  (2011): vendite forzate delle assicurazioni dopo i declassamenti, prezzi che scendono e poi recuperano (riga del registro; **non riletto
  in questa scheda**).
* Contro: Ambrose, Cai e Helwege (la pressione è «negligible»); LSEG / FTSE Russell, «Are Fallen Angels still angelic performers?»
  (ottobre 2025): l'effetto si riduce dopo le riforme del 2010.

## 2. La forma

**Nessuna delle cinque senza cambiarla.** L'idea non ha un segnale che sceglie: è una coppia fissa di fondi. La più vicina è la **D** con
due fondi; la regola è quella della prova 63 (metà comprato e metà venduto, riportati a metà ogni mese).

## 3. La regola esatta

* **I fondi:** ANGL (VanEck, angeli caduti, dal 2012) comprato; HYG (iShares, alto rendimento, dal 2007) venduto allo scoperto.
* All'asta di chiusura dell'ultimo giorno di borsa di ogni mese le due parti tornano al **50% del valore del conto** ciascuna (come la
  prova 63); si parte all'apertura del primo giorno di borsa di gennaio 2016.
* Nessun segnale e nessun parametro.

## 4. I dati

* Chiusure rettificate di Alpaca di ANGL e HYG (le cedole dentro); DTB3 di FRED. Nessun caricatore nuovo.
* Dal 4 gennaio 2016 al 31 dicembre 2024.

## 5. La famiglia

**Nuova: «obbligazioni delle aziende»** (con l'idea I100, le obbligazioni LQD a fine mese).

## 6. La previsione scritta prima (non decide)

Nessun t stimato. Il revisore del 5 dicembre l'aveva scartata così: il flusso obbligato è debole e diluito nel fondo (pressione
«negligible» per Ambrose, Cai e Helwege; FTSE Russell 2025: l'effetto si sta riducendo dopo le riforme del 2010).

## 7. I punti che la forma lascia aperti, chiusi prima

* **Una coppia fissa, non una rotazione:** senza segnale; un segnale sui declassamenti recenti chiederebbe i giudizi storici delle
  agenzie (Moody's, S&P: a pagamento, prezzo non verificato) e sarebbe un'altra variante.
* **La durata e la qualità diverse dei due fondi:** ANGL ha più obbligazioni BB e una durata diversa da HYG; la differenza contiene anche
  i tassi. Non si copre: la regola resta la più semplice.
* **Il prestito di HYG** allo 0,5% l'anno (la forma), l'1% nella versione con i costi doppi; nei periodi agitati il costo vero può salire.
* **I costi** di `p011.costi_per` per i due fondi, come le altre prove sui fondi.
