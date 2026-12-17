# Libreria crypto del proprietario (209 righe), 17 dicembre 2026: che cosa è già nel registro e che cosa no

Controllo fatto con `python3 -m research.src.registro --cerca` (parole: funding, base, carry, momento, inversione, MAX, liquidazioni, interesse aperto, quotazioni, sblocchi, opzioni, paura, stablecoin,
Tether, notizie, tendenza, coppie, settore, residuo, ritardo, stagionalità, ecc.), `--riepilogo` (244 prove, ultima 245) e la sezione 5. Dati: pannello di sviluppo (chiusure, apertura, massimo, minimo, volume,
acquisti aggressivi, funding giornalieri di 685 simboli) e le cartelle già raccolte (Hyperliquid, Bitfinex, Gate, DefiLlama, FRED, annunci). Nessun rendimento calcolato.

Righe senza una strategia o un segnale per i perpetui (non elencate sotto): libri e fondamenti della catena (0006, 0035, 0038, 0040, 0042-0044, 0140, 0141, 0154, 0156, 0660, 0669), mining e teoria dei giochi
(0635-0653), AMM, MEV e DeFi di protocollo (0008, 0010, 0015, 0019, 0020, 0026, 0028, 0029, 0146-0148, 0172, 0207, 0214, 0665), regolazione e stabilità finanziaria (0142-0145, 0149, 0454-0479), software e corsi
(1328-1494 e 0619), anomalie azionarie (0300, 0380, 0737, 0738, 0767, 0768, 0907, 0927, 0952, 1018, 1180-1189, 1261), strumenti di dati a pagamento o lenti (0633 Tardis: a pagamento; 0617 Binance Research: solo testi).

## Tabella delle righe utili
Colonne: ID; titolo breve; già provata (prova o idea del registro, esito); dato gratis dal 2021-22 da questa macchina; atteso (USDT l'anno su 1.000, stima).

| ID | Titolo breve | Già provata | Dato | Atteso |
|---|---|---|---|---|
| 0002, 0014, 0045 | Prezzo e fondamenti dei perpetui | sì: 97 (funding coperto), 157, 161, 128 (premio): no | sì (funding, premio) | 0 |
| 0003, 0016 | Crypto Carry (basis e funding) | sì: F5/G1 sono il carry; 157, 159, 161 (coperto, no); 185, 197 (no); 193 (basis momentum, no) | sì | 0 |
| 0001, 0031 | Arbitraggio tra borse | sì: 135, 137 (Hyperliquid), 163, 231-233 (Gate) | sì | 0 |
| 0011, 0023, 0664 | Fattori di mercato, dimensione, momento (Liu-Tsyvinski) | sì: 3 e 10 (CTREND), 49 (momento e dimensione), 194 (dimensione), 207 e 210, 214 | sì | 0 |
| 0151 | Moneta quotate insieme si muovono insieme | in parte: 52 (beta), 86, 88 | sì | 0 |
| 0022, 0024, 0150, 0153, 0657 | Analisi tecnica su Bitcoin e monete (medie mobili, KAMA) | sì: 1, 3, 46, 182, 184 (tutte no) | sì | 0 |
| 0216, 0178 | Tendenza (trend following) a più orizzonti | sì: 184 (no), 204 (F5 + tendenza, no) | sì | 0 |
| 0659 | Anomalie comportamentali: momento a 14 giorni, inversione | sì: 49, 67, 85, 192 (no) | sì | 0 |
| 0655 | **Valore da teoria del prospetto (30 giorni)** | **no** (vicine: 66 MAX no, 150 asimmetria no, 189 rischio al ribasso no) | sì, dalle chiusure | **6** (bozza TK) |
| 0204, 0211, 0666 | **Coppie di monete cointegrate** | **no** (la 40 è un'altra regola: z del rapporto a 1 giorno, no) | sì, dalle chiusure e dai settori | **8** (bozza CP) |
| 0155, 0153 | **Persistenza per moneta (Hurst, rapporto di varianza)** | **no** (vicine: 182, 213, 215 imparano per moneta altri indicatori, no) | sì | **4** (bozza VR) |
| 0668 | Premio del ribilanciamento (paniere a pesi uguali) | in parte: 127 (rotazione fra altcoin e Bitcoin, no) e la parte L/S è l'inversione 67/85/192 (no) | sì | 1 |
| 0667 | Stagionalità oraria di Bitcoin | sì: 191 (no), 25 e 203 (giorno della settimana, no) | sì | 0 |
| 0168 | Rischio che cambia con l'ora (memecoin) | in parte: 191, 202 (ore piene contro fine settimana, no) | sì (ore) | 0 |
| 0017, 0025 | Liquidazioni | sì: 112 (cascate, no), 20, 78; 220 in avanti; 225 aspetta la chiave Coinalyze | in parte (Coinalyze a giorni, chiave) | 9 (già in coda) |
| 0160 | Auto-deleverage dei perpetui | no | **no**: nessuno storico gratis | – |
| 0034, 0041, 0175 | Pump-and-dump, nuove monete | in parte: 62 (G5), 75 (G16), 78, 19, 30 (N3), 244 (Hyperliquid); i segnali Telegram non esistono gratis | in parte | 0 |
| 0013, 0004 | Piccoli investitori entrano dopo i rialzi | in parte: 11 (grandi contro piccoli, no), 125 (paura e avidità, no) | solo proxy (rapporti conti) | 0 |
| 0032, 0030 | Rischio di coda; Tether | sì: 189, 150 (no); 130 (Tether, no) | sì | 0 |
| 0009, 0007, 0142, 0177, 0200 | Stablecoin e fughe | sì: 44, 100, 130, 222 (aspetta la chiave) | sì | 0 |
| 0192, 0189, 0213, 0208 | Sentimento, notizie, Reddit, Twitter | sì: 125, 138 (notizie), 145; Reddit e Twitter senza storia gratis | in parte | 0 |
| 0165, 0194, 0174 | Mercati di previsione (Polymarket) | sì: 177 (no); 175 aperta | sì | 0 |
| 0161 | Superficie di volatilità delle opzioni | sì: 47, 121, 122, 110, 155 | dal 2021 (DVOL); prezzi veri dal 22 nov 2024 | 0 |
| 0212, 0210 | Balene e coorti della catena | in parte: 143 e 152 (balene, in attesa), 226 e 227 (Etherscan, in attesa della chiave) | in parte (chiave) | 4 (in coda) |
| 0005, 0021, 0037 | Volumi finti, liquidità e costi | in parte: 101 (speculazione/uso), 154, 194 (illiquidità, no) | sì | 0 |
| 0186, 0166 | Tassi di interesse, base con la garanzia | sì: 159, 161, 219 (FRED, no) | sì | 0 |
| 0018, 0027, 0167, 0183, 0184 | Microstruttura (libro a 1 secondo, BitMEX) | in parte: 153 (libro a giorni), 29; il libro a 1 secondo non c'è gratis per il 2021-22 | no (solo bookDepth dal 2023) | – |
| 0169 | Fonte di shock fra monete (Markov) | in parte: 127, 242 (anticipare le grandi mosse, no come strategia) | sì | 0 |
| 0187, 0185, 0188, 0190, 0195, 0197, 0202, 0203, 0205, 0206, 0209, 0215, 0217, 0218, 0634, 0654, 0656, 0162, 0163 | Apprendimento automatico, reti neurali, rinforzo (previsione e mercato) | sì: 182, 213, 215, 216, 208; lezione già scritta: dall'apprendimento sul solo prezzo non è uscito niente | sì | 0 |
| 0661, 0662, 0663, 0658, 0036 | Rassegne e ricodifiche (P2P contro borsa, backtest generici) | sì (famiglie sopra) o senza regola | – | 0 |
| 0616, 0618, 0621, 0633, 0617 | Dati: Binance Public Data, API, DefiLlama, Tardis, Research | usati: la serie di sviluppo viene da qui; DefiLlama in 44, 64, 67, 95, 100 | sì (Tardis a pagamento) | – |

## Conteggio
* Righe in tabella (raggruppate): 31, che coprono **92 righe della libreria** con una strategia o un segnale per i perpetui (le altre 117 sono libri, teoria, regolazione, software, anomalie azionarie).
* **Già provate nel registro: 16 gruppi su 31** (con numero di prova e esito in tabella; in tutte l'esito è «no», «inconcludente» o «in avanti»; il carry vero è F5 e G1, in corso).
* **In parte** (la regola precisa della fonte non c'è, c'è la famiglia vicina bocciata o la prova aspetta la chiave): 9 gruppi.
* **Non provate con una regola nuova e dato gratis**: 3 gruppi (TK, CP, VR). Uno senza dato (0160 auto-deleverage). Due neutri (rassegne, elenco dei dati).
* **Nessuna delle tre ha una probabilità alta**: 0,05, 0,08, 0,04; il pozzo è quasi vuoto come scritto dal 13 dicembre (atteso migliore circa 8 USDT l'anno).

## Le tre scelte (regole intere in file separati)
1. **CP, coppie cointegrate dentro lo stesso settore** (atteso circa 8): `regole_coppie_cointegrate_2026-12-17.md`. Compagna neutra al mercato; controllo contro il caso con coppie a caso.
2. **TK, valore da teoria del prospetto** (atteso circa 6): `regole_teoria_prospetto_2026-12-17.md`. Il paper dice che il peso delle probabilità è il motore, che MAX e asimmetria non misurano.
3. **VR, persistenza per moneta** (atteso circa 4): `regole_persistenza_per_moneta_2026-12-17.md`. La più debole, tenuta perché cambia il modo di usare il prezzo.
Tutte e tre: a settimana come F5, sviluppo fino al 31 dicembre 2024 (`research/VAULT.md`), cancello 0 con quota sullo stesso lato e correlazione per rango contro F5 e G1, confronto con F5 sulle stesse settimane
(`settimane_F5.csv.gz` solo come parità), regola delle compagne con quote 90/10, 80/20, 70/30, controllo contro il caso con 100 giri. Dati: tutti dal pannello di sviluppo e (CP) dai settori già in `research/data/coingecko_settori.json`: **niente da scaricare**.
