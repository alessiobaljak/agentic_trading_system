# Idee dello scout, 12 dicembre 2026 (sera, seconda richiesta sui rialzi: un guadagno con un motivo proprio, anche a mercato fermo)

Giudizio sempre sulla miscela 75/25 con F5 **e** su un guadagno positivo della parte nuova togliendo il rendimento medio di Bitcoin (t robusto almeno 2). Già provate o in coda oggi: 204, 205, 206, 207: non riproposte.
Atteso = (guadagno se riesce) × probabilità, su 1.000 USDT. Il guadagno «a mercato fermo» è scritto a parte.

## Con regole pronte (in ordine di atteso)
1. **209 VG: Bitcoin ed Ether in acquisto con la quantità decisa dalla volatilità** (Moreira-Muir, JF 2017; idea del proprietario «la volatilità scende nei rialzi»). Motivo proprio: compra di più quando la volatilità è bassa (rialzi lenti), meno nei crolli; nessun segnale di direzione.
   +6 punti, probabilità 0,12; a mercato fermo +1-2 punti, probabilità 0,05. **Atteso circa 7.** File: `regole_bitcoin_volatilita_2026-12-12f.md`.
2. **210 TS: le monete forti senza la folla del funding, solo acquisto** (Liu-Tsyvinski-Wu 2022, Koijen e altri 2018, Schmeling e altri 2022). Motivo proprio: la forza dove la folla con leva non c'è (meno funding pagato, meno cascate). +9 punti, probabilità 0,07; a mercato fermo +3, probabilità 0,04.
   **Atteso circa 6.** Rischio: lato lungo di F5 o 207 con filtro (cancello 0, soglie scritte). File: `regole_tendenza_funding_basso_2026-12-12f.md`.
3. **208 HR: la capitolazione dei minatori e la ripresa** (dato mai usato: potenza di calcolo della rete da blockchain.com; Hash Ribbons di Edwards 2019, solo spunto). Motivo proprio: i minatori che vendono a forza smettono di vendere. +8 punti, probabilità 0,05;
   a mercato fermo +0-2, probabilità 0,03. **Atteso circa 4.** Pochissimi eventi (5-8): il cancello 0 si ferma sotto 4 eventi o 30 settimane in posizione. File: `regole_hash_ribbon_2026-12-12f.md`.

## Controllate nel registro e non scritte
* **Il funding negativo come acquisto nei rialzi**: già provato (E3 della 26, FS 141, G3 60); **le nuove quotazioni in acquisto**: segno opposto di N1/N2 (18), Q1 43; **la rotazione** (127); **il beta alto** (52); **la paura e avidità** (125); **la paura delle opzioni** (47, 155); **vendere opzioni** (110) e **l'inclinazione** (121-123): il dato delle opzioni esiste solo su Bitcoin ed Ether e le prove sono fatte; **le stablecoin** (44, 100, 104); **il premio di Coinbase** (72, 87); **la diluizione** (131); **gli indirizzi attivi** (116); **gli acquisti aggressivi** (9, 63); **la stagionalità** (129, 191, 203).
* **Monete che seguono Bitcoin dopo un rialzo forte** (inseguimento): al minuto bruciata (I-007, programma 5); a un giorno è la 196 RD (ritardo di prezzo, bozza). Non riscritta.
* **Il rimbalzo dei perdenti dopo un ribasso** (Daniel e Moskowitz, «Momentum Crashes», JFE 2016: il lato venduto del momento è una opzione che vale nei rimbalzi; spiegherebbe perché F5 rende poco nei rialzi dopo un ribasso): il segnale di «rimbalzo» si sa solo dopo; la versione che compra i perdenti nello stato di ribasso con volatilità alta è
  un'idea di fondo di tempi di entrata (pochi episodi: 2021 maggio-luglio, 2022 giugno e novembre); probabilità circa 0,04, atteso circa 3. Non scritta; riprenderla se la 208 non è valutabile (stesso problema di pochi eventi).
* **La dominanza di Bitcoin e il rapporto ETH/BTC**: 140 (non si fa, dato Wikipedia) e 127.
* **Sblocchi di monete (offerta che sale a gradini)**: 74 (G15) è già short prima dello sblocco; il lato lungo dopo lo sblocco non ha dato nei dati (assente la storia completa).

## Fonti cercate in questo giro
Ricerche web con `allowed_domains: ["youtube.com"]` (due): capitolazione dei minatori e ritardo delle altcoin su Bitcoin. Solo titoli e riassunti di risultati, nessuna regola verificabile, percentuali dichiarate non contano.
Titoli visti: «Hash Ribbons Buy Signal: Should You Trust It?» (youtube.com/watch?v=UNtZ7b1aN0g), «Bitcoin Miner Capitulation is Complete. History Says Buy.» (youtube.com/watch?v=4d9E1_x9_7Y), «Is the Bitcoin Bottom In? I Tested 178 Bottom Signals to Find Out...» (youtube.com/watch?v=ucP_8ejlFZM:
da guardare per le regole di fondo, il titolo dice 178 segnali: l'avviso è sul peso del caso). Studi da riverificare sui testi: Moreira-Muir 2017; Liu-Tsyvinski-Wu 2022; Koijen-Moskowitz-Pedersen-Vrugt 2018; Schmeling-Schrimpf-Todorov BIS 1087; Daniel-Moskowitz 2016.

## Cosa serve
Per la 208: scaricare la potenza di calcolo da blockchain.com (gratuito, raggiungibile il 12 dicembre; nessuna registrazione). Per 209 e 210: nessun dato nuovo (pannello giornaliero, F5, 184, 205/207 se già calcolate). Sviluppo fino al 31 dicembre 2024.
Decisione per la sessione principale: tutte e tre si giudicano con la miscela 75/25 e il test a mercato fermo (condizione 6 di ognuna).
