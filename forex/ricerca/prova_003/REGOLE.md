# Prova 003 del forex: il dollaro attorno ai cambi di riferimento europei, ogni giorno

Scritte il 1° gennaio 2027 da strategy-scout-forex, prima di ogni calcolo. Nessun rendimento guardato: dei prezzi sono stati contati solo i giorni disponibili.

## Perché dovrebbe funzionare
Chi deve comprare dollari al cambio di riferimento (aziende, fondi che si coprono, gestori che replicano indici) lo fa senza guardare il prezzo. Le banche che
glieli vendono accumulano in anticipo e vogliono un compenso per il rischio: il dollaro sale prima del cambio di riferimento e scende dopo. Chi paga: chi scambia
al cambio di riferimento e nelle ore d'ufficio di casa propria.

Fonti:
* Krohn, Mueller, Whelan, «Foreign Exchange Fixings and Returns around the Clock», Journal of Finance 79(1), 2024 (documento di lavoro della Banca del Canada 2021-48).
* Breedon, Ranaldo, «Intraday Patterns in FX Returns and Order Flow», Journal of Money, Credit and Banking 45(5), 2013: una valuta tende a scendere nelle ore di lavoro di casa sua.

Parente nel forex: prova 1 (cambio di riferimento di Tokyo nei soli giorni delle scadenze giapponesi). Domanda diversa: tutti i giorni, le valute europee, i due cambi di riferimento europei.

## Dati (controllati il 1° gennaio 2027)
* Prezzi a un minuto 2016-2024 (`dati.minuti`), già presenti. Spese e tassi degli strumenti comuni.
* Date e ore delle decisioni della Banca centrale europea dal sito ufficiale (gratis); servono solo per le spese triple.
* Giorni con tutti i prezzi (contati): circa 258-260 l'anno per gamba; 2023 circa 190-204 (buchi della fonte).

## Gruppo di coppie (deciso prima)
EURUSD e GBPUSD: le due grandi valute europee, le cui ore di lavoro coincidono con le finestre, e le meno care fra le europee. Non si toglie e non si aggiunge dopo.

## Regole (versione A, FISSATA)
Ogni giorno di `calendario()`, per ciascuna coppia, due operazioni indipendenti. Le ore seguono l'ora legale della città indicata (conversione con il fuso, mai differenze fisse).
1. **Mattina, comprati in dollari**: si VENDE la coppia alle 08:00 di Francoforte e si ricompra alle 14:15 di Francoforte (cambio di riferimento della Banca centrale europea).
2. **Pomeriggio, venduti in dollari**: si COMPRA la coppia alle 16:00 di Londra (cambio di riferimento di Londra) e si vende alle 16:55 di New York.

* Segnale: l'orologio. Noto in anticipo; nessun prezzo entra nella decisione.
* Prezzo: apertura del primo minuto all'ora indicata o dopo, entro 5 minuti. Se manca all'entrata, quella gamba quel giorno non si fa. Se manca all'uscita, si esce al primo prezzo dopo; se non ce n'è prima delle 16:59 di New York, all'ultimo prezzo prima. Il numero di gambe saltate va nei risultati.
* Quota: 1,5 volte il conto per coppia, quindi al massimo **3 volte** il conto, tutto sul dollaro contro euro e sterlina. La quota si ricalcola sul conto di ogni giorno.
* Nessuna posizione passa le 17:00 di New York: nessun interesse della notte.
* Spese: `spese.differenza` all'ora di entrata e di uscita (metà e metà), `spese.scarto` per ogni ordine (quattro al giorno per coppia). Ordine entro 5 minuti da una decisione della Banca centrale europea (e da ogni altro dato forte o riunione di banca centrale dentro i 5 minuti): differenza e scarto per 3.

## Altre versioni (in tutto tre)
* **B**: le sette principali (`PRINCIPALI`), stesse ore, sempre comprati in dollari la mattina e venduti il pomeriggio; 3/7 del conto per coppia.
* **C**: A più la finestra di Tokyo sulle stesse due coppie: vendere la coppia alle 07:00 di Tokyo e ricomprare alle 09:55; comprarla alle 09:55 di Tokyo e vendere alle 07:55 di Francoforte dello stesso giorno. Stesse quote e spese.

Si giudica A. B e C informano.

## Il conto a mente
* Operazioni: circa 260 giorni x 2 coppie x 2 gambe = **1.040 l'anno**.
* Guadagno dello studio, 1999-2019, comprati in dollari prima del cambio europeo e venduti dopo quello di Londra: 1 diventa 27 sull'euro e 14 sulla sterlina (circa 16% e 13% l'anno lordi). Numeri presi dal riassunto di una ricerca web, **non letti sulle tavole** dell'articolo, e con finestre non identiche alle nostre.
* Spese: euro circa 1,2 e sterlina circa 1,6 punti base a giro, più 0,4 di scarto: in media circa 3,5 punti base al giorno per coppia, circa 9% l'anno sul valore scambiato. Interessi: zero.
* Resta circa il **5% l'anno a una volta il conto, circa 15% a tre volte**, se lo studio ha ragione e l'effetto non si è consumato.
* Onestà: con quelle cifre il rapporto fra guadagno e oscillazione è circa 0,85 e il t su nove anni circa 2,5, sotto il 3. Gli autori trovano più piccolo dopo il 2014 l'effetto di Tokyo. Probabilità di passare: circa 6 su 100.
* **Come può chiudere in guadagno ogni anno**: mille operazioni piccole l'anno, tutte i giorni, senza dipendere dalla direzione del dollaro nell'anno.

## Esame (2016-2024)
Con `ricerca/esame.py`, contando le tre versioni: guadagno netto positivo dopo tutte le spese; nessun anno del 2016-2024 in perdita; t robusto da 3; probabilità che non sia fortuna da 0,80 sulla serie di A.
Accanto, senza decidere: 7 ottobre 2016, 3 gennaio 2019, 5 agosto 2024 (il 15 gennaio 2015 è fuori dai dati); quota di guadagno per coppia; guadagno per gamba (mattina, pomeriggio); differenza doppia; risultato senza il 2023.
Controllo a mano di tre giorni, di cui uno in una settimana in cui l'ora legale di New York e quella europea non coincidono.

## 2025-2026 (solo se passa e il revisore dà PASS)
Stesso codice: guadagno netto positivo, Sharpe almeno metà di quello del 2016-2024, discesa massima non oltre 1,5 volte.

## Cosa la farebbe fallire
Le spese che superano il movimento; l'effetto consumato dopo il 2015 (riforma del cambio di riferimento di Londra, chi ci specula sopra); un solo anno di dollaro che si muove contro le finestre; il 2023 con un quarto dei giorni mancanti.

## Chiuso prima del calcolo (sessione principale, 1° gennaio 2027)
* Nella parte sul 2025-2026 tolta una coda senza senso: valgono le tre condizioni scritte.
* Spese per 3: la decisione della Banca centrale europea usciva alle 13:45 di Francoforte fino a giugno 2022 e alle 14:15 dal 21 luglio 2022; da allora, in quei giorni, l'uscita del mattino delle 14:15 paga per 3. Le altre ore fisse di A non cadono entro 5 minuti da dati o riunioni regolari.
* L'uscita delle 16:55 di New York e i venerdì seguono la stessa regola; nessuna posizione passa le 17:00.
