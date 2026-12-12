# Idee dello scout, 12 dicembre 2026 (richiesta del proprietario: strategie che guadagnano quando il mercato sale, da affiancare a F5)

Giudizio sempre sulla **miscela con F5**. La 204 (F5 + tendenza solo acquisto della 184) è già lanciata: non riproposta. Atteso = (guadagno se riesce) × probabilità, su 1.000 USDT.

## Con regole pronte (in ordine di atteso)
1. **205 BX: una quota di Bitcoin accanto a F5**, fissa (A) o con l'interruttore della media a 100 giorni (B), miscela 80/20. Fonte: fatto misurato (F5 −0,18 con Bitcoin) e richiesta del proprietario. Se riesce circa +7 punti l'anno,
   probabilità 0,30, **atteso circa 21 USDT**. Mai misurata in miscela con F5 (S1 44 e O1 47 erano da soli). È anche il paragone di tutte le altre. File: `regole_quota_bitcoin_2026-12-12e.md`.
2. **206 FR: F5 con il lato venduto ridotto quando Bitcoin è sopra la media dei 100 giorni** (A metà, B zero). **Variante strutturale di F5** (sembra un freno sul lato venduto, detto). Cooper-Gutierrez-Hameed, JF 2004
   (stato del mercato, indiretto). +15 punti, probabilità 0,12, **atteso circa 18**. Diversa da 57-60 (esposizione totale) e da F5N 86 (beta ogni settimana). File: `regole_f5_lato_venduto_2026-12-12e.md`.
3. **207 MF: le monete forti nei mercati in salita, solo acquisto** (A momento a 28 giorni, B vicinanza al massimo a 90, interruttore Bitcoin, miscela 75/25). Liu-Tsyvinski-Wu JF 2022, Cooper et al. 2004, George-Hwang 2004.
   +10 punti, probabilità 0,10, **atteso circa 10**. Rischio: sovrapposizione con la 184 A (cancello 0, soglia 0,85). File: `regole_monete_forti_2026-12-12e.md`.

## Controllate nel registro e non scritte
* **Le nuove quotazioni in acquisto**: N1/N2 (prova 18) short −18,5% e −22,3% l'anno (2025 −66%) ma mediana della moneta nuova −3,6% a settimana; il lungo è la lotteria (COAI +2.627% in una settimana) senza stima di quanto resti dopo i costi;
  Q1 (43) long dopo la quotazione +0,03%. È il segno opposto di una prova già fatta: probabilità circa 0,05, atteso circa 5. Non scritta; da rivalutare se N3 perde la materia prima (Binance quota 2-3 perpetui al mese).
* **Il funding negativo come acquisto nei rialzi**: già provato e bocciato (E3 della 26: 38% vinti, senza i 5 migliori +1,7%; FS 141: −0,98% a operazione, «no, e al contrario»; G3 60). Il lato lungo di F5 è già questo.
* **La rotazione fra altcoin e Bitcoin** (RA 127, idea 101): Sharpe −0,09; le ondate delle altcoin sono tardive e costose. Non riprovata.
* **Il beta alto nei rialzi** (versione con interruttore di B1 52, fallita da sola): probabilità circa 0,06; il segnale sovrapposto al momento di 207, già nel cancello 0 di quella. Non scritta.
* **Tendenza e momento solo in acquisto su Bitcoin ed Ether o sulle grandi**: la 184 A (già la 2A) e la 204 lo fanno; con l'interruttore su Bitcoin è dentro la 205 (B) e la 207.
* **Il ciclo del dimezzamento di Bitcoin**: 3 cicli completi, nessuna prova possibile con t da 3; non scritta.
* **Il lungo con funding alto e momento alto** («il contrario del lato venduto di F5»): è G1/F5 con il segno cambiato (voce (c) del LOG del 11 dicembre); la 207 ne copre l'effetto dichiarato (cancello 0 sul lato di F5).

## Fonti cercate in questo giro
Studi: Liu-Tsyvinski-Wu 2022, Cooper-Gutierrez-Hameed 2004, George-Hwang 2004 (da riverificare sui testi, noti da riassunti; sul caso crypto-specifico non verificati altri autori). Video, due ricerche con `allowed_domains: ["youtube.com"]`
(trend-following long-only crypto; media mobile di Bitcoin e rotazione di altcoin): solo titoli e riassunti dei risultati, le pagine non si leggono da qui (autore, data e descrizione assenti), nessuna regola verificabile;
titoli visti: «The Best Trend Trading Strategy for Crypto (Full Backtest & Results!)» (youtube.com/watch?v=xxXqTzVu7bw), «I Tested 8,080 Trend-Following Strategies. Only 10 Survived.» (youtube.com/watch?v=SWu3f6ie5S8),
«Momentum on Altcoins - The Best Way To Use Moving Averages In A Trading Strategy» (youtube.com/watch?v=5e6U1JnsI1c). Nessun guadagno dichiarato conta.

## Cosa serve
Nessun dato nuovo: pannello giornaliero, serie di F5 (186 e controllo parità) e della 184. `research/data` risulta in ricostruzione (`docs/SESSION_STATE.md`): se il pannello manca si ferma al cancello 0.
Decisione per la sessione principale: se la 205 passa, la miscela con la quota di Bitcoin si porta a portfolio-allocator; la 206 si giudica come variante di F5 (non si somma).
