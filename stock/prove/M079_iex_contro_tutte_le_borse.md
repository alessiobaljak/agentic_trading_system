# Misura 79 — la candela di IEX contro quella di tutte le borse, nei giorni del demo

Regole scritte il 1° dicembre 2026 **prima di qualsiasi calcolo** (idea I79 di `REGISTRO.md`, dall'audit del 27 novembre). È una
**misura**, non una prova: non ha un esame, non entra nel conto delle prove e non cambia le regole del demo da sola. Serve a sapere se il
demo, che vede solo la borsa IEX (piano gratuito di Alpaca), decide come deciderebbe con i prezzi di tutte le borse, che sono quelli del
passato su cui le strategie sono state provate (prove 17, 23 e 45).

## Perché

* **La prima candela** (`stock/avanti/REGOLE.md`): alle 9:45 di New York il demo calcola la candela delle 9:30-9:44 di ogni titolo
  dell'elenco con le barre al minuto di **IEX** (`avanti.py`, `feed=iex`), e da lei lato, stop e obiettivo. Sul passato la candela era
  quella di **tutte le borse**. IEX fa circa il 2-3% degli scambi: aperture, massimi e minimi possono essere diversi, e con loro la
  direzione e lo stop. Dall'inizio il demo perde (−2'541 dollari in 130 operazioni al 30 novembre, `avanti/resoconto.md`): se la candela
  di IEX sbaglia spesso, una parte della differenza dal passato viene da qui.
* **La prova 45** (`stock/avanti/GAMMA.md`): il segnale è la chiusura della barra delle 15:29 dello SPY di IEX contro la chiusura di
  ieri; sul passato era la barra di tutte le borse.

## I dati

Barre al minuto di Alpaca con `feed=iex` e con `feed=sip` (tutte le borse; gratuite dopo 15 minuti), sul lavoro di GitHub della ricerca
(`azioni_ricerca.yml`), che committa solo i risultati. I giorni e i titoli: quelli di `stock/avanti/diario.csv` (la prima candela) e di
`stock/avanti/gamma_diario.csv` (la prova 45), dal primo giorno fino all'ultimo giorno di borsa finito.

## La misura

**La prima candela**, per ogni giorno del diario e ogni titolo di quel giorno:
* la candela e il piano con le stesse funzioni del demo (`avanti.candela`, `avanti.piano`), una volta con le barre di IEX e una con
  quelle di tutte le borse;
* **controllo**: il piano di IEX rifatto deve dare lo stesso lato, lo stesso stop e lo stesso riferimento scritti nel diario (le
  differenze si contano e si elencano: dicono se il demo ha visto barre diverse da quelle che si scaricano dopo);
* **quante volte cambia**: la direzione (lato opposto), il segnale (una candela c'è con una fonte e manca o è piatta con l'altra), lo
  stop (differenza in punti base del prezzo: media, mediana, massimo) e il riferimento (la chiusura delle 9:44, in punti base);
* **quanto vale la differenza**, sullo stesso percorso dei prezzi di tutte le borse: per ogni titolo e giorno si segue il piano di IEX e
  quello di tutte le borse dall'apertura della barra delle 9:45 (prezzo d'ingresso per tutti e due) con le barre al minuto di tutte le
  borse fino alle 15:55: esce allo stop se una barra lo tocca, all'obiettivo se lo tocca, allo stop se li tocca tutti e due nella stessa
  barra, al prezzo d'apertura della barra se la barra si apre già oltre lo stop o l'obiettivo, altrimenti alla chiusura della barra delle
  15:54. Il guadagno in punti base del prezzo d'ingresso, per operazione, senza costi; la somma e la media della differenza (IEX meno
  tutte le borse) per giorno, con il t sui giorni.

**La prova 45**, per ogni giorno del diario della prova 45: il rendimento del segnale con la barra delle 15:29 di IEX e con quella di
tutte le borse (la chiusura di ieri è la stessa, di tutte le borse); quante volte cambia il segno; la differenza media in punti base.

**Cosa si scrive**: tutti i numeri sopra, i giorni e i titoli dove la direzione cambia, e una frase per ognuna delle due strategie
(«IEX cambia poco» o «IEX cambia la decisione in X casi su Y»). Nessuna decisione sul demo: se la differenza conta, la sessione
principale la scrive come idea nuova (per esempio i dati di tutte le borse a pagamento) e la porta al proprietario.
