# Risultati della prova 171 (SR): i supporti e le resistenze come li usa un trader

## Riepilogo
Esito secondo l'esame in vigore (`asticella.esame`, parte `in_vigore`): **NON PROMETTENTE, tutte e quattro**. Nessuna passa: la probabilità che non sia fortuna è sotto 0,001 in tutte (soglia 0,80), il t robusto va da −1,75 a +0,33 (soglia 3). Tre su quattro hanno il netto negativo dopo i costi. L'unica con il netto positivo è la rottura a 1 giorno (RT1g: +4,4% l'anno, Sharpe 0,14, t robusto 0,33), con tre anni negativi su sei. Anche la regola di prima (non ufficiale) le boccia tutte. In tutte e quattro il controllo a caso fa meglio della strategia vera, ma il controllo come scritto è favorito (vedi «Anomalie»), quindi non dice che il livello «danneggia»: dice solo che non aggiunge niente. I segnali saltati per il tetto di 10 sono sempre meno di un terzo (da 2,6% a 8,4%).

## La prova come è scritta (citata, non riformulata) e scala di tempo
Regole: `research/programma7/CENTONONA.md` (commit 938ea98: regole di strategy-scout del 3 dicembre 2026 più la «Chiusura delle ambiguità» che accetta tutte le proposte 1-21 di `VERIFICA_CENTONONA.md`). Quattro varianti: RB (rimbalzo sul livello) e RT (rottura confermata), ciascuna a 4 ore e a 1 giorno. Parametri fissi: 5 barre per i punti locali, finestra 250 barre, ATR a 14, zona larga 1,0 ATR, 3 punti almeno a 5 barre uno dall'altro, 8 ATR di distanza massima, stop 0,5 ATR (RB) e 0,25 ATR (RT), rottura 0,25 ATR, obiettivo RT 2 volte lo stop, uscita a tempo alla 21ª barra, tetto 10 posizioni da 10% del capitale fisso (non composto). Universo: ogni mese le 30 monete con la media di `quote_volume` più alta nelle 90 giornate prima, almeno 60 giorni di storia. Costi: 0,05% a mercato, 0,02% con ordine limite, scarto 0,01% su BTC, ETH, SOL e 0,02% sulle altre, funding vero (regolamenti delle 00, 08, 16 UTC). Periodo: 1 gennaio 2021 - 31 ottobre 2026. Scala di tempo: barre da 4 ore e da 1 giorno (fatte da 4 e da 24 candele da 1 ora), rendimento sommato barra per barra, poi per giorno e per settimana (lunedì 00:00 UTC).

## Implementazione (file, commit)
* Codice: `research/programma7/centonona.py` (non committato; il commit di base è 7c32d1e). Esecuzione: `python3 -m research.programma7.centonona` (circa 4 minuti, seme 20261203 solo per il controllo a caso).
* Risultati: `research/programma7/risultati_centonona/` (`esame.json` con tutto; `operazioni_<variante>.csv.gz`, `giorni_<variante>.csv.gz`, `settimane_<variante>.csv.gz`).
* Registro delle varianti: `research/trials/centonona.csv`.
* Controlli di correttezza fatti: le uscite (stop, obiettivo, tempo) di 400 operazioni a caso per RB1g e RT1g rifatte con un codice semplice e separato: 0 differenze; con entrate a caso simmetriche (stop e obiettivo uguali) il motore rende circa meno i costi (−0,02% a operazione), cioè nessuna spinta dal motore.

## Varianti provate (numero totale, elenco, percorso del registro)
4 varianti (RB4h, RB1g, RT4h, RT1g), più il controllo a caso (20 estrazioni per variante, non conta). Il registro ha **8 righe**: le prime 4 (ore 07:17:18) sono di una prima esecuzione con un errore di implementazione mio (le posizioni aperte durante ore senza prezzo davano NaN, che la somma dei giorni ignorava in silenzio; livelli, ATR e durata non contavano «le barre che esistono» come scrive il punto 1 della verifica). L'ho corretto e rifatto tutto con lo stesso codice di regole: le altre 4 righe sono quelle valide (la nota lo dice). Nessun parametro è cambiato fra le due esecuzioni; i numeri della prima erano molto vicini (RB4h −15,0%, RB1g −24,6%, RT4h −5,0%, RT1g +4,7%) e l'esito identico.

## Risultati (303 settimane intere, 1 gennaio 2021 - 31 ottobre 2026; capitale fisso 1, posizioni al 10%)
| | RB4h | RB1g | RT4h | RT1g |
|---|---|---|---|---|
| Operazioni (al giorno) | 7.129 (3,35) | 1.123 (0,53) | 4.630 (2,17) | 662 (0,31) |
| Durata media | 41 ore | 239 ore | 32 ore | 201 ore |
| Quota vincente | 40,9% | 38,2% | 33,5% | 36,9% |
| Vincita / perdita media (su valore posizione) | +7,3% / −5,2% | +17,5% / −13,1% | +7,8% / −4,0% | +18,4% / −10,1% |
| Rendimento l'anno (somma, capitale fisso) | **−14,0%** | **−26,5%** | **−4,7%** | **+4,4%** |
| Anno per anno 2021 / 22 / 23 / 24 / 25 / 26 (a ott.) | −8 / −5 / −38 / −45 / +8 / +6 | −71 / +1 / +9 / −41 / −47 / −7 | −35 / +52 / −19 / +3 / +15 / −44 | +14 / −6 / +10 / −11 / +18 / 0 |
| Sharpe su 52 settimane (365 giorni) | −0,43 (−0,37) | −0,80 (−0,78) | −0,14 (−0,14) | +0,14 (+0,16) |
| Discesa più grande (somma) | −132% | −184% | −65% | −65% |
| t semplice / **t robusto** | −0,93 / **−0,98** | −1,84 / **−1,75** | −0,17 / **−0,17** | 0,33 / **0,33** |
| Settimane efficaci (su 301 dell'esame) | 340 | 273 | 312 | 315 |
| **Sharpe corretto, regola in vigore** (probabilità) | **<0,001** | **<0,001** | **<0,001** | **<0,001** |
| Regola di prima (non ufficiale) | <0,001, no | <0,001, no | <0,001, no | <0,001, no |
| Esito in vigore | NON PROMETTENTE: netto negativo; anni 2021-24 negativi; t robusto sotto 3; probabilità sotto 0,80 | NON PROMETTENTE: netto negativo; anni 2021, 24, 25; t robusto; probabilità | NON PROMETTENTE: netto negativo; anni 2021, 23, 26; t robusto; probabilità | NON PROMETTENTE: anni 2022, 24, 26 negativi; t robusto; probabilità |
| Costi l'anno: commissioni / scarto / funding | 11,3% / 4,1% / −3,6% | 1,8% / 0,6% / −4,2% | 7,4% / 2,7% / −2,3% | 1,1% / 0,4% / −1,4% |
| Costo medio a operazione (commissioni + scarto) | 0,126% | 0,125% | 0,127% | 0,126% |
| Uscite: stop / obiettivo / tempo / chiusura / fine dati | 3.537 / 1.706 / 1.879 / 0 / 7 | 569 / 265 / 286 / 0 / 3 | 1.086 / 944 / 858 / 1.737 / 5 | 134 / 147 / 142 / 238 / 1 |
| Lunghi: operazioni, quota vincente, netto l'anno | 3.696, 37,5%, −29,1% | 658, 34,0%, −25,8% | 2.356, 31,0%, −13,1% | 333, 32,7%, −0,2% |
| Corti: operazioni, quota vincente, netto l'anno | 3.433, 44,5%, +15,2% | 465, 44,1%, −0,7% | 2.274, 36,0%, +8,4% | 329, 41,0%, +4,6% |

Nota sulle cifre dell'esame: `asticella.esame` taglia le serie al 5 ottobre 2026 (301 settimane da lunedì 4 gennaio 2021) e dà gli anni come media delle settimane per 52; per questo i suoi anni (RB4h 2021 −14,3; 2022 −2,8; 2023 −37,4; 2024 −44,4; 2025 +11,4; 2026 +14,4; RB1g −77,7 / +3,6 / +9,7 / −35,8 / −55,6 / +10,6; RT4h −36,0 / +52,0 / −18,5 / +7,4 / +11,8 / −38,5; RT1g +14,7 / −9,0 / +11,1 / −10,6 / +17,7 / −2,5) differiscono un poco dalla mia somma per giorni fino al 31 ottobre. Il rendimento annuo qui sopra è la mia somma su 5,83 anni; quello dell'esame (settimane tagliate) è RB4h −13,4%, RB1g −25,6%, RT4h −2,2%, RT1g +3,8%. Il verdetto non cambia con nessuno dei due. Il mazzo dell'esame ha 204 famiglie su 295 serie, V con 153 famiglie.

**Segnali e posti** (candidati validi = dopo i filtri su stop e obiettivo; saltati per il tetto = validi ma senza posto):
| | RB4h | RB1g | RT4h | RT1g |
|---|---|---|---|---|
| Candidati prima dei filtri | 23.051 | 3.226 | 5.037 | 692 |
| Saltati: obiettivo più vicino di 1 volta lo stop (RB) | 15.263 | 2.049 | | |
| Saltati: stop oltre 4 ATR (RT) | | | 80 | 11 |
| Candidati validi | 7.786 | 1.176 | 4.956 | 680 |
| **Saltati per il tetto di 10** | **657 (8,4%)** | **53 (4,5%)** | **326 (6,6%)** | **18 (2,6%)** |
| Entrati | 7.129 | 1.123 | 4.630 | 662 |
Mai più di un terzo saltato per il tetto. Saltati con l'apertura oltre lo stop: 0 in tutte.

**Il controllo a caso** (20 estrazioni, seme 20261203, stesso numero di operazioni per moneta e mese, stesso verso, stessi stop e obiettivo in ATR e stessa uscita per chiusura; tetto 10; non conta):
| | RB4h | RB1g | RT4h | RT1g |
|---|---|---|---|---|
| Operazioni medie (vere) | 5.777 (7.129) | 954 (1.123) | 4.125 (4.630) | 612 (662) |
| Rendimento l'anno: media (min, max) | +19,3% (−8,5, +44,7) | +21,0% (−3,1, +35,8) | +13,9% (−10,7, +31,6) | +44,7% (+37,3, +58,8) |
| Sharpe medio | 0,67 | 0,68 | 0,65 | 1,89 |
| Estrazioni sopra la strategia vera | 20 su 20 | 20 su 20 | 19 su 20 | 20 su 20 |
Le operazioni a caso sono meno delle vere perché una barra a caso cade a volte mentre la moneta è occupata (bloccate in media 1.207, 149, 502, 48): in quel caso l'entrata si perde, non si ripesca.

## Variante migliore e sua sensibilità alle varianti vicine
La migliore per rendimento è RT1g (+4,4% l'anno, Sharpe 0,14, t robusto 0,33): è l'unica col netto positivo, ma tre anni su sei sono negativi e il t è lontanissimo da 3. Le varianti vicine (RT4h: −4,7%; RB1g: −26,5%; RB4h: −14,0%) sono tutte peggiori; il segno non regge nemmeno cambiando solo la scala di tempo (RT: +4,4% a 1 giorno, −4,7% a 4 ore). I corti sono quasi sempre meglio dei lunghi (RB4h +15% contro −29%, RT4h +8% contro −13%), in un periodo in cui le monete grandi per volume scendono molto: è descrizione, non una variante. Il lordo dei costi (prezzo più commissioni, scarto già dentro) è +0,9% (RB4h), −20,5% (RB1g), +5,0% (RT4h), +6,8% (RT1g) l'anno: a 4 ore i costi (15% l'anno RB4h, 10% RT4h) mangiano tutto quello che c'è.

## Anomalie e possibili errori di motore o dati
1. **Ore con prezzi vuoti in `esecuzione.ore_di`.** Per 41 monete ci sono righe orarie con apertura, massimo, minimo e chiusura vuoti: 120 ore (SOL, XRP, LTC, TRX, FIL, FTM e altre grandi: dal 26 febbraio 2022 per 72 ore e dall'1 aprile 2022 per 48 ore), ICP 626 ore, GMT 48, PUMP 7. La verifica diceva «0 ore mancanti» perché contava le righe, non i valori. Le ho trattate con la regola della verifica (la barra con meno ore non esiste, nessun segnale, livelli e ATR contano le barre che esistono); la prova non cambia, ma il dato è da guardare (non l'ho corretto né aggirato).
2. **Il primo calcolo aveva un errore mio** (posizioni aperte su barre vuote: valori NaN ignorati in silenzio nella somma dei giorni): corretto e rifatto, vedi sopra. 3 operazioni su 7.120 per RB4h, 4 su 1.118 per RB1g, 2 per RT4h, 1 per RT1g erano colpite.
3. **Candele ferme dopo la chiusura del contratto.** Ci sono 79.308 barre da 4 ore e 13.200 barre da 1 giorno con massimo uguale al minimo (prezzo fermo, monete tolte dal listino, per esempio FTT 1.437 giorni, WAVES, OCEAN, AGIX). Sono la quasi totalità dei punti scartati per uguaglianza (4 ore: 83.538 massimi e 83.430 minimi contro 101.957 massimi e 104.497 minimi validi; 1 giorno: 13.124 massimi e 13.098 minimi contro 16.762 e 18.084 validi); su BTC i punti scartati sono 0. Non ho tolto queste barre (non è nelle regole): le regole non permettono segnali su barre ferme (serve chiusura sopra l'apertura o una rottura), ma una moneta tolta dal listino resta nell'universo del mese finché la sua media sui 90 giorni è alta. Non misurato quante operazioni ne risentono.
4. **Il controllo a caso come è scritto è favorito.** Prende lo stesso numero di operazioni per moneta e mese e lo stesso verso delle operazioni vere: ma i segnali vere nascono nei mesi in cui la moneta si muove (le rotture e i rimbalzi che arrivano a destinazione), quindi anche un'entrata a caso nello stesso mese e con lo stesso verso eredita parte di quel movimento. Per questo a caso rende +14% / +45% l'anno con le stesse uscite delle operazioni vere (RT1g: 20 estrazioni su 20 sopra +37%). Con un test mio fuori prova (non eseguito sulle varianti, non registrato): entrate a caso su tutti i mesi con verso casuale e stop e obiettivo uguali, il motore rende circa meno i costi, quindi il motore non regala niente. Il controllo dice solo «il livello non aggiunge niente a stop e obiettivo»; non dice «il livello danneggia».
5. **Il programma di controllo dei dati** (`research.programma6.buchi_archivio`), lanciato prima della prova come richiesto dalle mie istruzioni, ha scritto: «monete con giorni mancanti: 3, riempiti: {}, non riempiti: 3» dal 1 settembre 2026 (3 monete senza i giorni dell'interfaccia pubblica); può aver aggiornato file di stato in `research/programma5/` e `research/programma6/` (appaiono modificati in `git status`, ma c'erano modifiche anche prima di me per il paper). Non ho letto quali 3 monete. Il volume medio di settembre-ottobre 2026 di quelle monete nell'universo di ottobre potrebbe essere più basso del vero.
6. Funding: 16 operazioni di RB4h hanno l'uscita dopo l'ultimo regolamento disponibile della moneta (funding fermo a zero per quel pezzo); nelle altre varianti 0.
7. L'universo con le regole scritte (media a 90 giorni, 60 giorni di storia, nessun minimo) dà 214 monete diverse nei 70 mesi (la verifica, con la regola del pannello, ne contava 162); ogni mese ha almeno 70 monete ammesse, quindi sempre 30 scelte.

## Varianti non previste che proporrei (non eseguite)
* Controllo a caso con verso casuale (non quello delle operazioni vere) e mesi di tutto il periodo, per togliere il favore del punto 4.
* Togliere dall'universo le monete con prezzo fermo (massimo uguale al minimo da più giorni) e rifare le 4 varianti: solo per sapere se i punti 3 e 7 contano, non per cercare un risultato.
* Solo corti (nelle quattro varianti i corti reggono meglio): sarebbe una scelta fatta dopo aver visto il risultato, quindi da proporre solo come prova nuova con regole scritte prima.

## Domande aperte
1. Il controllo a caso va tenuto così (stesso mese e stesso verso, favorito) o si vuole la versione con verso e mese casuali (punto 4)?
2. Le ore con prezzi vuoti (punto 1 delle anomalie) sono un errore di `ore_di` o buchi veri dell'archivio? Se sono dell'archivio: la regola «la barra con meno di 4 ore non esiste» è giusta; se sono del caricatore, andrebbe corretto e la prova rifatta.
3. Letture delle regole che ho dovuto scegliere:
   * Rottura (RT): «resistenza alla chiusura di t−1» letta alla lettera = chiusura di t−1 sotto il bordo basso della zona (non dentro la zona); la rottura deve quindi attraversare la zona in una barra.
   * Uscita per chiusura in RT: la zona è quella fissata al segnale (come stop e obiettivo), non ricalcolata.
   * Il mese per l'universo è quello della barra di entrata (apertura); per RT quella della barra t+2.
   * Se più zone soddisfano il segnale sulla stessa barra: quella con più punti, a parità la più alta (lunghi) o più bassa (corti); se lunghi e corti insieme, quella con più punti, a parità il lungo.
   * Le zone di RB sono quelle di t−1 con l'ATR di t−1; stop e obiettivo usano l'ATR di t (la barra del segnale); per RT l'ATR della barra di conferma (t+1). Regola degli 8 ATR (RB) con le zone di t−1 e l'ATR di t.
   * Obiettivo RB: la zona con il bordo basso (lungo) più vicino sopra la chiusura di t; zone calcolate alla chiusura di t.
   * Se l'apertura dell'ingresso è già oltre lo stop, il segnale si salta (non è mai successo); le distanze di stop e obiettivo si misurano dal prezzo di apertura (senza scarto).
   * Obiettivo preso se il massimo (minimo) lo supera strettamente, riempito al prezzo dell'obiettivo anche se la barra apre già oltre; stop che apre oltre: uscita all'apertura con scarto.
   * Funding: un regolamento conta se cade dopo l'entrata e fino all'uscita compresa; per uscite dentro la barra (stop, obiettivo) conta come tenuta fino alla fine della barra meno un millisecondo (a 1 giorno: anche i regolamenti delle 08 e 16 di quel giorno).
   * Fine dei dati (31 ottobre o fine del contratto): uscita all'apertura dell'ultima barra che esiste, a mercato.
   * La serie settimanale per l'esame usa solo settimane intere (lunedì-domenica) dal 4 gennaio 2021; i giorni 1-3 gennaio 2021 sono nei numeri per giorno e per anno ma non nell'esame; `asticella.esame` taglia comunque al 5 ottobre 2026.
   * Nel controllo a caso un'entrata a caso su una moneta occupata si perde (non si ripesca) e le barre sono prese fra quelle del mese con prezzo e ATR validi.
   * «Dopo l'uscita almeno una barra»: nessuna entrata nella barra dell'uscita e in quella dopo; il tetto si conta all'apertura dopo le uscite all'apertura.
