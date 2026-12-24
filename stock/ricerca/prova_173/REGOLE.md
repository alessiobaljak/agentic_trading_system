# Prova 173: il giorno fra azioni alle aste (regole scritte prima del calcolo, 24/12/2026, 06:43 UTC)

**Idea**: la notte (172) lascia il capitale libero di giorno. Fra le 9:30 e le 16:00 il guadagno fra azioni va al contrario della notte (Lou, Polk e Skouras 2019): chi apre con un salto torna indietro, chi sale sempre di notte scende di giorno. Si entra all'asta d'apertura e si esce all'asta di chiusura, senza scarto.
**Già visto (dichiarato)**: sullo sviluppo, decile alto meno decile basso, mezzo capitale per lato: salto d'apertura misurato all'asta stessa (non eseguibile, limite alto) −13,2% l'anno, Sharpe 1,13 al contrario, stesso segno in tutti gli anni; notte a 63 sedute −9,2% (0,89), a 252 −7,7% (0,66). Mai calcolato con il prezzo di
prima dell'apertura.
**Dati**: barre al minuto 9:20-9:27 (prova 168), aste ufficiali. Salto noto = P0 / asta di chiusura di ieri − 1 (corretto per dividendi), P0 = prezzo medio 9:20-9:27, almeno 1 barra. **Decisione alle 9:27:30**, ordini d'asta d'apertura; uscita ordini d'asta di chiusura mandati prima delle 15:50.
**Segnali** (posti, al contrario): G1 = −salto; G2 = −salto − notte63; G3 = −salto − notte63 − notte252. **Titoli per lato** 25 e 50: 6 versioni. **V0 fissata: G2, 25.** Tassa SEC, prestito zero (chiuso in giornata), letture con 0,01% 0,02% 0,05% per lato.
**Unione**: 172 scelta + V0 sullo stesso capitale (di giorno e di notte non si sovrappongono). Lettura: definizione di «vincente» in `stock/PROGRAMMA_OGNI_GIORNO.md` sull'unione. Periodo chiuso: insieme alla 172, una volta, se V0 ha t almeno 2.
**Limite da dire**: sotto 25.000 $ la regola americana sulle operazioni in giornata; i titoli senza scambi prima dell'apertura non si possono ordinare.
