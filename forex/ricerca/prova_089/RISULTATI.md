# Prova 89: fermata al controllo 15.4 (conto delle occasioni)

## Riepilogo
La prova **non è stata eseguita**: il controllo 15.4 non è superato. **Nessun rendimento delle versioni calcolato**, esame non fatto. Il 2025-2026 non è stato
scaricato né letto.

**Il controllo 15.1 è stato cambiato dopo averlo visto e prima di ogni rendimento, dalla sessione principale.**

Che cosa è stato visto di guadagni: tre operazioni singole (controllo a mano, 15.6) e il guadagno prima delle spese con le guide mescolate (15.5). Nient'altro.

## La prova come è scritta
`forex/ricerca/prova_089/REGOLE.md` (impronta `48819be2`, con la modifica del controllo 15.1).

## I controlli
| N. | Esito | Numeri | File |
|---|---|---|---|
| 15.1 orologio | superato (solo legame) | borsa americana a ritardo 0 ovunque; spente: giapponese 2022, inglese 2017 | `controllo_orologio.csv` |
| 15.2 minuti | scritto | borsa americana: giorni quasi pieni 127-161 nel 2013-2017, 141 nel 2023 | `controllo_minuti.csv` |
| 15.3 niente futuro | superato | dieci istanti, scarto zero in segnali, pesi, previsioni | `controllo_futuro.csv` |
| **15.4 occasioni** | **non superato** | vedi sotto | `controllo_occasioni.csv`, `diagnosi_occasioni.csv` |
| 15.5 guide mescolate | superato, ma debole | 50 giri: 6 operazioni in media, 30 giri senza, t 0,75 | `controllo_mescolate.csv` |
| 15.6 a mano | superato | acquisto, vendita, notturna sullo yen: stessi minuti, scarto sotto 1e-16 | `controllo_mano.csv` |
| 15.7 finestre | superato | nessun ordine programmato nelle ore fisse; 92 decisioni e 90 ordini vicino a riunioni (ammessi) | `controllo_finestre.csv` |

Accanto al 15.5, senza decidere: la versione intera con le guide mescolate (10 giri, 416 operazioni in media) perde anche prima delle spese (t -4,4): i segnali
che guardano solo la valuta non si annullano mescolando le guide.

Il 15.3 taglia i prezzi già ripuliti: la pulizia comune (`dati.pulisci`) guarda i 5 minuti dopo per togliere i prezzi sbagliati.

## Il controllo 15.4
Atteso: circa 812 occasioni l'anno (2018-2020, 15 coppie), con un terzo di tolleranza, cioè da 541 a 1.083.

| Guide usate | ogni 10 minuti | sui soli istanti di decisione |
|---|---|---|
| **nove, come la prova** | **2.894** | **1.124** |
| borsa americana, petrolio, oro (quelle di chi ha scritto le regole) | 2.257 | 841 |
| otto, senza il dollaro comune | 2.310 | 909 |

* Il criterio scritto prima (AMBIGUITA.md, punto 37) era il conto ogni 10 minuti: **2.894, fuori**. La scelta del passo era sbagliata: il conto di chi ha scritto
  le regole torna sui soli istanti di decisione (841 contro 812 con le sue tre guide), quindi dati e programma lo rifanno.
* Anche sugli istanti di decisione le nove guide danno 1.124, cioè **38% in più** contro un terzo ammesso: fuori di poco.
* La differenza in più viene soprattutto dal dollaro comune (senza: 909), che chiede molto sulle coppie col dollaro.

**Domanda per chi decide (la scelta è fatta dopo aver visto il conto, non i guadagni):** accettare il 15.4 perché con le tre guide di partenza il conto torna
(841 contro 812) e la differenza con nove guide viene dalle guide in più? Proposta: sì, dichiarandolo. Nessun segnale, peso, spesa o soglia cambierebbe.

## Implementazione (non salvata in git)
`comune.py`, `segnali.py`, `motore.py` (provati: 15.3, 15.6), `comune_prova.py`, `prepara.py`, `scarica_guide.py`, `controlli.py`, `controllo_orologio.py`,
`controllo_mescolate.py`, `prova_giro.py`, `diagnosi_orologio.py`, `diagnosi_occasioni.py`. Dati in `forex/ricerca/dati/p089/`. Un giro di segnali e pesi
dura circa 6 secondi e usa 4,4 GB. Manca il programma delle versioni, delle coppie da sole e delle misure (la serie del conto c'è in `motore.py`, la perdita
dentro il giorno no).

## Versioni provate
Nessuna. `varianti.csv` registra le due fermate.

## Risultati, sensibilità
Non calcolati.

## Anomalie
Nessun errore trovato negli strumenti comuni. Un comando è stato rifiutato perché usava `env` per impostare il percorso dei moduli (vietato dalle regole del
progetto): non l'ho rifatto con `env`, ho scritto i file con lo strumento di scrittura e lanciato i programmi dalla cartella del progetto.

## Non verificato
La parte delle spese di `motore.py` oltre le tre operazioni a mano (nessuna aveva notte, riunione o valuta lira); le guide contro una seconda fonte.

## Fatti per la scheda
1. HistData ha a un minuto SPXUSD, JPXJPY, GRXEUR, UKXGBP, AUXAUD, HKXHKD, BCOUSD e XAUUSD per ogni anno 2013-2024.
2. In quella fonte Hong Kong comincia alle 9:15 e l'Australia alle 9:50 locali (contratti a termine), non all'apertura della borsa.
3. In SPXUSD i minuti di chiusura di New York sono spesso più ampi di quello di apertura: l'apertura si riconosce dal salto, non dal primato.

## Letture delle regole scelte
Tutte in `AMBIGUITA.md` (38 punti, con dove sta ogni spesa).
