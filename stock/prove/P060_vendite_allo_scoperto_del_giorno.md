# Prova 60 — le vendite allo scoperto di ogni giorno: comprate le aziende dell'S&P 500 meno vendute allo scoperto nell'ultima settimana, vendute le più vendute

Regole scritte il 2 dicembre 2026 **prima di qualsiasi calcolo** (la parte FINRA dell'idea I72 di `REGISTRO.md`, dall'audit del 27
novembre), committate prima del programma. Si conoscevano le prove 1-59: in particolare la 24 e la 32 (le vendite allo scoperto **in
essere**, due volte al mese, bocciate) e le 31, 39, 41, 55 e 56 (la stessa forma: ogni fine mese, membri dell'S&P 500, comprati e
venduti a metà conto). Contano come **2 prove** (la strategia da sola, e la miscela con lei).

**Cosa si è visto prima di scrivere.** Solo che i file giornalieri di FINRA si scaricano e da quando: ci sono dal 1° agosto 2018 (il 2
luglio 2018 e prima no), con le colonne `Date|Symbol|ShortVolume|ShortExemptVolume|TotalVolume|Market`, circa 10'000 righe al giorno.
Nessun valore guardato.

## Perché dovrebbe funzionare

Boehmer, Jones e Zhang, «Which Shorts Are Informed?», Journal of Finance 63 (2008): le azioni **molto vendute allo scoperto nei cinque
giorni prima** rendono meno di quelle poco vendute di 1,16% nei 20 giorni di borsa dopo (corretto per il rischio, circa il 15% l'anno),
sulla Borsa di New York 2000-2004. Diether, Lee e Werner (Review of Financial Studies 22, 2009) trovano lo stesso con i dati di tutte le
vendite del 2005. Chi vende allo scoperto è spesso informato, e il prezzo ci mette settimane a seguirlo. Qui c'è un dato **mai usato**:
il volume venduto allo scoperto **di ogni giorno** che FINRA pubblica gratis ogni sera (le prove 24 e 32 usavano le posizioni in essere,
che FINRA pubblica due volte al mese con una settimana di ritardo: un'altra misura).

**Sospetti scritti prima.**
* Il file di FINRA conta solo i volumi **fuori borsa** (circa il 40% di tutto), e la maggior parte delle vendite allo scoperto lì sono dei
  **market maker** che danno liquidità, non di chi sa qualcosa: un segnale molto più rumoroso di quello degli studi.
* Gli studi sono del 2000-2005; dopo la pubblicazione, e fra le 500 grandi, l'effetto può essere sparito.
* Il periodo è corto: dal settembre 2018 al dicembre 2024 (sei anni e un terzo), con una sola crisi vera (2020).
* Le più vendute possono costare care da prendere in prestito; qui il prestito vale 0,5% l'anno per tutte, come le prove sorelle: a
  favore della strategia.
* Ricambio mensile alto: la lezione della prova 55 (i costi cancellano un effetto piccolo).

## I dati

* **I file giornalieri di FINRA** (`https://cdn.finra.org/equity/regsho/daily/CNMSshvol{AAAAMMGG}.txt`, gratuiti, senza chiave), dal 1°
  agosto 2018: per ogni giorno e simbolo il volume venduto allo scoperto (`ShortVolume`) e il volume totale riportato a FINRA
  (`TotalVolume`). Si tengono solo i membri dell'indice, fuori dal repository (un caricatore in `stock/dati/`, come `finra.py`).
* **I membri dell'S&P 500** a ogni fine mese e i giorni di borsa: `dati/P028_membri.csv.gz`, come le prove 31-59.
* **Prezzi** di chiusura giornalieri rettificati di Alpaca, come le prove 31-59, sul lavoro di GitHub della ricerca (`azioni_ricerca.yml`),
  che committa solo i risultati.

## La regola

* **Quando:** alla chiusura dell'ultimo giorno di borsa di ogni mese, da agosto 2018 a novembre 2024 (si tiene da settembre 2018 a
  dicembre 2024). FINRA pubblica il file del giorno la sera: gli ordini partono all'apertura del giorno di borsa dopo, come sempre.
* **Il segnale:** per ogni membro dell'indice quel giorno, la **parte venduta allo scoperto** = la somma di `ShortVolume` diviso la somma
  di `TotalVolume` negli **ultimi 5 giorni di borsa** fino al giorno della decisione compreso (i 5 giorni dello studio). Un membro senza
  righe in FINRA in quei giorni, o con volume totale zero, resta fuori (si conta).
* **La scelta:** i **50 con la parte più bassa** si comprano, i **50 con la parte più alta** si vendono allo scoperto (al massimo 50 per
  parte, come le prove 31, 39, 41 e 56); a parità, ordine alfabetico. Se i membri con il segnale sono meno di 100, quel mese niente.
* **Quanto:** metà del conto nei comprati e metà nei venduti, a pesi uguali; si ribilancia ogni fine mese (un mese è circa i 20 giorni di
  borsa dello studio).
* **Periodo:** fino al 31 dicembre 2024. Il periodo chiuso non si usa.
* Nessun numero scelto sui dati: i 5 giorni sono quelli dello studio, il mese e i 50 quelli delle prove sorelle.

## I costi (come le prove 31, 39, 41, 55 e 56)

Metà dello scarto misurato di ogni titolo (`dati/ESITO_CONTROLLI_UNIVERSO.md`), slittamento come nelle prove 28-59, commissioni di
Interactive Brokers «fisso», prestito dei venduti allo scoperto 0,5% l'anno. Versione con tutti i costi raddoppiati.

## L'esame (uguale alle prove 28 e 30-59; lo Sharpe oltre i contanti dalla prova 59)

Ogni Sharpe, il t, i trimestri e l'asticella si calcolano sui rendimenti **meno il rendimento dei contanti dello stesso giorno**
(`METODO.md`, sezione 4; `riesame_contanti.oltre_i_contanti`), e i contanti del conto rendono il tasso dei buoni del Tesoro (come la
prova 58: la parte del conto in contanti alla chiusura prima, letta dal simulatore, compresi i soldi delle vendite allo scoperto).

**Da sola:** (1) Sharpe annuo con i costi più alto del tenere lo SPY sugli stessi giorni; (2) Sharpe corretto ≥ 0,80 con tutte le serie
del conto (le prove che perdono di sicuro fuori dalla varianza, `METODO.md`, sezione 1); (3) Sharpe sopra zero con i costi doppi; (4)
almeno il 60% dei trimestri in guadagno.

**Per entrare nella miscela:** Sharpe con i costi sopra zero, anche con i costi doppi; correlazione con la miscela della prova 25 sotto
0,3; la miscela nuova (tre quarti la miscela, un quarto la parte nuova) con lo Sharpe più alto della miscela e del tenere lo SPY; il t
dello Sharpe della parte almeno 1,3, anche senza marzo 2020; la miscela nuova più alta in almeno l'80% di 2000 campionamenti a blocchi
di 20 giorni.

**Da leggere accanto (non cambiano l'esito):** comprati meno venduti mese per mese prima dei costi (media, t, mesi positivi); lo stesso
con i 20 giorni di borsa al posto dei 5; lo stesso con i quinti (il quinto più basso meno il più alto, tutti i membri); la parte venduta
allo scoperto mediana per anno; quanti membri senza righe in FINRA per anno; quanto cambia il portafoglio ogni mese; i costi pagati;
l'anno per anno; marzo-aprile 2020 a parte.

**Se passa uno dei due esami:** revisore separato, poi il periodo chiuso (dal 2 gennaio 2025 al 30 settembre 2026) **una volta**: la
famiglia «vendite allo scoperto» (prove 24 e 32) non l'ha mai usato.

## Ambiguità chiuse il 2 dicembre 2026, prima del calcolo (dalla verifica del programma)

* **«I 50»** sono 50 e 50 fissi, come scritto. Le prove sorelle prendevano il 20% più alto e più basso con il tetto di 50: le due
  letture coincidono da 250 membri con il segnale in su; i mesi fra 100 e 249 (se ce ne sono) si contano nei risultati.
* **Un giorno di borsa senza il file di FINRA** fra i 5: la somma si fa sui giorni che hanno il file, senza allungare la finestra; i
  giorni e le decisioni toccate si contano. Se più di 20 giorni di borsa sono senza file il programma si ferma (vorrebbe dire che il
  server rifiuta, non che mancano i dati).
* **Un membro senza prezzo il giorno della decisione** resta fuori, come le prove 39-59; il «meno di 100» si conta sui membri con il
  segnale e il prezzo.
* **I simboli**: FINRA scrive le classi con la barra (`BRK/B`), i membri con il punto (`BRK.B`): la barra diventa un punto.

