# Prova 195 (RD) — il ritardo di prezzo fra le monete, a settimana come F5

Regole di strategy-scout del 12 dicembre 2026 (pomeriggio), scritte prima di ogni calcolo; numerate e committate dalla sessione principale lo stesso giorno.

Bozza di strategy-scout, 12 dicembre 2026 (pomeriggio), **scritta prima di ogni calcolo**; il numero 194-197 è provvisorio (lo assegna la sessione principale, che committa e mette la riga nel registro).
La esegue strategy-researcher (prima in modalità verifica); giudizio di backtest-auditor. Non tocca il registro.

## Il perché
* **Studio**: Hou e Moskowitz, «Market frictions, price delay, and the cross-section of expected returns», Review of Financial Studies 18(3), 2005: i titoli che reagiscono in ritardo ai rendimenti del mercato (misura: quanto la regressione migliora aggiungendo i
  rendimenti di mercato dei giorni prima) rendono di più, e il premio non sta nella dimensione né nel beta. Numeri e formule esatte da riverificare sul testo (le conosco da riassunti); **le formule sotto sono fissate qui e non cambiano**.
* **Ragionamento (chi perde dall'altra parte)**: nelle monete poco seguite l'informazione del mercato arriva con giorni di ritardo; chi compra una moneta lenta accetta di non poter uscire subito (attrito) e viene pagato; chi tiene le monete che reagiscono in giornata
  (le più seguite) ha la liquidità e paga per averla. È un premio per l'attrito di informazione, non un indicatore sul prezzo.
* **Non è già provata**: `--cerca` su `ritardo` (solo cose che non c'entrano: FG, TX, SO), `Hou`, `Moskowitz` (solo 143 e 186, altri studi), `Dimson`: 0. Vicine: le reti di anticipi e ritardi fra monete (Chinco e altri, scartata il 6 dicembre perché il vantaggio per operazione è sotto il costo di un giro: lì
  il giro era giornaliero; qui il giro è settimanale e il segnale è un'attitudine lenta della moneta, non una previsione per il giorno dopo). **Rischio detto**: la misura è molto rumorosa e può coincidere con la poca liquidità (prova LQ).
* **Stima onesta (1.000 USDT l'anno)**: se riesce +20 punti l'anno (+200 USDT); probabilità 0,04 (premio nelle azioni piccole, misura rumorosa, fattore pubblicato su dati vecchi). **Atteso circa 8 USDT**.

## Periodo di sviluppo e periodo chiuso (regola dell'11 dicembre)
* **Sviluppo: dal primo lunedì con 180 giorni di storia (circa luglio 2021 per le 100 grandi; si dice la data vera) ai lunedì con settimana finita entro il 31 dicembre 2024.** Dal 1° gennaio 2025: **periodo chiuso** (`research/VAULT.md`, `research/src/vault.py`): nessun uso, nemmeno guardare. Lo apre una sola volta la
  sessione principale se la prova passa esame e revisione; per passare lì: netto positivo e Sharpe almeno la metà di quello dello sviluppo, stesso codice, nessuna ritaratura. Il 2021 conta solo dal primo lunedì ammesso (si dice).

## Dati (già disponibili; nessuno nuovo)
* Pannello giornaliero `vault.pannello_sviluppo()`: `close`, universo `ps["U"]`. Nessun dato nuovo. Pesi e motore come la 189.

## Il segnale (fissato), ogni lunedì 00:00 UTC con i soli dati fino alla domenica prima
Finestra: gli ultimi 180 giorni chiusi; la moneta entra con almeno 150 giorni validi. Mercato m(t) = media semplice dei rendimenti giornalieri (chiusura a chiusura) delle monete dell'universo di quel giorno (anche la moneta stessa: effetto piccolo, lasciato).
Per ogni moneta due regressioni con minimi quadrati sui giorni validi della finestra: **ristretta** r(t) = a + b0·m(t) + e; **piena** r(t) = a + b0·m(t) + b1·m(t−1) + b2·m(t−2) + b3·m(t−3) + b4·m(t−4) + e.
* **A — D1**: 1 − R²(ristretta)/R²(piena). Long il 20% con D1 **più alto** (più in ritardo), short il 20% più basso.
* **B — D3**: Σ(n=1..4) n·|t(bn)| / ( |t(b0)| + Σ(n=1..4) n·|t(bn)| ), dove t è il rapporto fra il coefficiente e il suo errore standard nella regressione piena. Stesso verso.
Il segno (long il ritardo) è fissato dallo studio; l'opposto non si prova.
Pesi e costruzione: **come F5** (inverso della volatilità a 30 giorni `ot.sigma_30`, banda 20/40 con `vq.pesi_banda`, ogni lato 100% del conto, esposizione 200%, quantità ferme dal lunedì al lunedì, ordini limite come la 56, motore della 174,
funding vero, costi confermati: 0,05% a mercato, 0,02% a limite, scarto 0,01% su BTC, ETH, SOL e 0,02% sulle altre). Nessuna regola di ripartenza (come la 189; se la 174 ne ha una, si usa la stessa e si scrive).

## Le varianti (fisse, al massimo 2)
A (D1) e B (D3) come sopra. Nessun'altra finestra (90, 365 giorni), nessun ritardo diverso da 4 giorni, nessun mercato ponderato, nessun segno opposto.

## Cancello 0 (prima di ogni giudizio, descrittivo, senza guardare i rendimenti)
Monete con il segnale per lunedì; correlazione per rango media fra D1 e il segnale di LQ (Amihud 30 giorni, se già calcolato, altrimenti il logaritmo del volume mediano) e quota di monete in comune con le liste di F5 e G1 (**sopra 60% si ferma**);
distribuzione di D1 (se per la maggioranza delle monete D1 è sotto 0,02, la misura è solo rumore: si scrive e la prova si fa lo stesso, ma lo si dice nel verdetto).

## Esame
`asticella.esame` (in vigore: Sharpe corretto da 0,80 con le famiglie, ogni anno positivo, t da 3, t robusto, settimane efficaci, V simmetrica senza le bocciate) sulle serie settimanali nette delle varianti. In più: correlazione con F5 e con G1 sugli stessi
lunedì, Sharpe dopo F5 (come la 180), beta verso il Bitcoin del netto, spese e funding l'anno, il conto senza la settimana migliore e senza il 2021. **Promettente solo se** supera l'esame, la correlazione con F5 è sotto 0,3 (o l'Sharpe regge dopo F5)
e regge senza la settimana migliore.

## Conto delle prove
Famiglia nuova («ritardo di prezzo»), 2 varianti: conto +2, N +1 (conferma con `asticella.gruppi`; se D1 e LQ risultano nello stesso gruppo per correlazione, un'unica famiglia).

## Cosa si consegna
`research/programma7/centonovantacinquesima.py`, `RISULTATI_CENTONOVANTACINQUESIMA.md`, `risultati_centonovantacinquesima/` (settimane_A, settimane_B; colonna `netto`), varianti in `research/trials/`. A schermo al massimo 20 righe. Nessun dato dopo il 31 dicembre 2024 letto né stampato.
Se `research/data` non c'è (ricostruzione, `docs/SESSION_STATE.md`), si ferma al cancello 0 e lo si scrive.

## Riga del registro proposta
`195: RD: il ritardo di prezzo fra le monete, a settimana come F5 (Hou e Moskowitz, RFS 2005): A D1, B D3, rendimenti di mercato fino a 4 giorni prima, finestra 180 giorni, quinti, pesi di F5; sviluppo fino al 31 dicembre 2024, periodo chiuso dal 2025.`
