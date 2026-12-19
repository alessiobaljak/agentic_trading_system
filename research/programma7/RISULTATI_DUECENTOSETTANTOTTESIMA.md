# Prova 278: la tendenza di ogni moneta su G11 e su F5 — risultati (sviluppo, 4 gennaio 2021 - 29 dicembre 2024)

## Riepilogo
* **Nessuna delle due scelte è «promettente»** secondo l'esame scritto prima (5 punti veri).
* **G11, scelta sul 2021: T1_s** (la media dei 20 giorni, tolte ogni giorno le monete contro tendenza): punti 1, 2, 4 e 5 sì, **punto 3 no** (la somma dei giorni in perdita del 2022-2024 è -8,14 contro -6,34 di G11 com'è; 513 giorni in perdita della base). Esame in vigore con le 24 nel conto: PROMETTENTE (probabilità 0,892, t robusto 3,93, 166 settimane efficaci, ogni anno positivo).
* **F5, scelta sul 2021: T2_e** (i 7 giorni, solo sulle entrate): **nessun punto passa** (composto 2022-2024 +445% contro +467%, Sharpe 1,55 contro 1,83, discesa -53,9% contro -43,0%, esame non promettente: probabilità 0,63).
* Controlli di partenza passati: base G11 ×31,3438 e base F5 ×29,2131 identiche a quelle della 257 (differenza finale ≤ 1e-16, massima giornaliera 2e-16), stop negli stessi giorni (G11 1 stop al giorno 19734 ora 14; F5 18671 ora 3 e 19734 ora 14), giorni fermi uguali; `pesi_e` senza filtro ridà W11 e W5 esatti.
* 24 varianti calcolate, nessun errore. Nessun giudizio sulla credibilità (lo dà il revisore); nessuna apertura del periodo chiuso.

## La prova come è scritta (citata, non riformulata) e scala di tempo
Regole: `research/programma7/DUECENTOSETTANTOTTESIMA.md` («Chiuso prima del calcolo» incluso) e `verifica_duecentosettantottesima.md` (parte delle regole, 16 proposte accettate), commit 0d005b9. Citazione: «**Le stesse 12 della 275** per ognuna delle due strategie (4 tendenze T1-T4 × 3 modi e, s, m [...]): **24 varianti**.» «Come la 275 (e la 274), per ognuna delle due strategie separata: la variante con il rendimento composto più alto sul 2021 (parità entro 0,1 punti percentuali, poi chi toglie meno monete, poi l'ordine T1-T4 ed e, s, m), scritta in `scelta_2021.json` prima delle misure del 2022-2024; poi sul 2022-2024 contro la stessa strategia senza il filtro, gli stessi 5 punti della 275.» Scala di tempo: G11 giornaliera con candele a 1 ora; F5 settimanale (lunedì) con candele a 1 ora; 300% con stop del conto vero, ripartenza «giusto», seme 0.

## Implementazione (file, commit)
* `research/programma7/duecentosettantottesima.py` (nuovo, non ancora committato quando ha girato; il registro porta il commit di partenza 0d005b9). Importa senza modificarli il motore e le misure della 275 (`periodi_G`, `simula`, `metriche`, `pesi_e`, `pesi_sm`, `conta_tolte`, `contesto`) e `periodi_F5` della 257. Nuovo: `tendenze278` (letture con indice negativo = NaN, punto 3; per G11 identica alla 275, verificato), segnale di G11 e di F5 per il modo «e» (punto 1), filtro su tutte le 260 righe di F5 (punto 2), le misure sulle 208 righe/1.456 giorni (punti 6, 7), l'esame con una sola chiamata e le 24 serie (punto 13).
* Dati solo con `vault.pannello_sviluppo` e `vault.ore_sviluppo`. Tempo di calcolo 732 s. Log: `risultati_duecentosettantottesima/log.txt`.

## Varianti provate
24 varianti (G11 e F5, T1-T4 × e, s, m), tutte calcolate, nessun errore. Registro: `research/trials/duecentosettantottesima.csv` (30 righe: 24 varianti, 2 riferimenti senza filtro, 2 controlli delle basi, 2 righe di sintesi dell'esito delle scelte con la stessa impronta della variante scelta). Scelte: `risultati_duecentosettantottesima/scelta_2021.json` (scritto dopo le 24 corse e prima delle misure del 2022-2024). Serie dei giorni: `giorni_<strategia>_<tendenza>_<modo>.csv.gz`; basi `base_G11_278.csv.gz`, `base_F5_278.csv.gz`; `controlli.json`, `esame.json`, `esame_con_12_non_ufficiale.json`, `tabella_varianti.json`.

## Risultati
Per anno solare: rendimento composto dalla corsa continua 2021-2024. «Tolte c/v»: monete tolte più dimezzate (contate intere) in media per lato, per giorno (G11) o per settimana (F5), lato comprato / venduto, sul periodo 2021-2024. «Spente dai 5»: giorni-lato (G11) o settimane-lato (F5) in cui la regola dei 5 ha spento il filtro. Punti 1-4: p1 composto e 2 anni su 3, p2 Sharpe, p3 perdite, p4 discesa. Costo = quota del capitale spesa in un anno (a mercato e a limite, scarto di prezzo incluso; il funding è nel rendimento). La tabella delle 12 per strategia comprende **T1_s e T1_m** (le due della 275 nel paper), anche se non sono le scelte.

### Tabelle e 5 punti

#### G11

Senza filtro (la base): composto 2021-2024 +3034%, 2022-2024 +294%, per anno 2021 +696%, 2022 +86%, 2023 +8%, 2024 +97%; Sharpe 2022-2024 1.48 (2021-2024 2.22); somma giorni in perdita 2022-2024 -6.34 (513 giorni); discesa oraria 2021-2024 -42.1%; costo medio 0.146 della quota del capitale l'anno; stop 1.

**Scelta sul 2021: T1_s** (2021 +1136% contro +696% senza filtro; in parità: ['T1_s']).

| variante | 2021 | 2022 | 2023 | 2024 | comp 22-24 | Sharpe 22-24 | somma perdite 22-24 | discesa oraria | costo annuo (quota del capitale) | stop | tolte c/v | spente dai 5 c/v | t sett. 22-24 | punti 1-4 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| G11_T1_e | +565% | +79% | +40% | +63% | +307% | 1.27 | -7.81 | -46.1% | 0.135 | 3 | 7.10/6.28 | 1/17 | 0.27 | 0000 |
| G11_T1_s **(scelta)** | +1136% | +127% | +46% | +162% | +767% | 1.73 | -8.14 | -36.6% | 0.280 | 1 | 7.21/5.38 | 393/384 | 1.73 | 1101 |
| G11_T1_m | +799% | +103% | +16% | +118% | +411% | 1.68 | -6.32 | -38.7% | 0.174 | 1 | 7.21/5.38 | 393/384 | 1.87 | 1111 |
| G11_T2_e | +421% | +96% | -5% | +119% | +308% | 1.34 | -7.34 | -41.5% | 0.141 | 2 | 5.40/5.72 | 1/10 | 0.31 | 1001 |
| G11_T2_s | +931% | +341% | -22% | +144% | +742% | 1.08 | -8.04 | -48.5% | 0.329 | 3 | 6.87/5.54 | 389/443 | 1.08 | 1000 |
| G11_T2_m | +799% | +121% | -2% | +121% | +379% | 1.55 | -6.44 | -40.8% | 0.190 | 1 | 6.87/5.54 | 389/443 | 1.33 | 1101 |
| G11_T3_e | +388% | +97% | +27% | +112% | +428% | 1.26 | -8.28 | -48.3% | 0.131 | 3 | 8.11/6.29 | 2/26 | 1.02 | 1000 |
| G11_T3_s | +821% | +33% | +73% | +99% | +361% | 1.29 | -9.00 | -39.1% | 0.242 | 2 | 7.82/4.66 | 345/393 | 0.53 | 1001 |
| G11_T3_m | +769% | +72% | +10% | +101% | +282% | 1.43 | -6.61 | -40.9% | 0.165 | 1 | 7.82/4.66 | 345/393 | -0.10 | 0001 |
| G11_T4_e | +377% | +84% | +13% | +126% | +370% | 1.54 | -6.81 | -41.5% | 0.140 | 2 | 2.98/3.47 | 2/1 | 0.96 | 1101 |
| G11_T4_s | +372% | +5% | -42% | -14% | -48% | -0.24 | -9.42 | -80.7% | 0.442 | 5 | 7.28/5.54 | 360/454 | -3.80 | 0000 |
| G11_T4_m | +619% | +66% | -5% | +57% | +148% | 1.02 | -6.78 | -43.9% | 0.214 | 1 | 7.28/5.54 | 360/454 | -3.31 | 0001 |

I 5 punti di G11_T1_s: 1) composto 2022-2024 +767% contro +294% e anni migliori della base: ['2022', '2023', '2024'] -> sì; 2) Sharpe 1.73 contro 1.48 -> sì; 3) somma perdite -8.14 contro -6.34 (529 contro 513 giorni) -> NO; 4) discesa -36.6% contro -42.1% (margine 3 punti) -> sì; 5) esame in vigore con le 24 nel conto: PROMETTENTE, probabilità 0.892, t robusto 3.93, settimane efficaci 166, nessun anno negativo sì -> sì. **Esito: non promettente.** Esame con le sole 12 (non ufficiale): PROMETTENTE (probabilità 0.892).


#### F5

Senza filtro (la base): composto 2021-2024 +2821%, 2022-2024 +467%, per anno 2021 +415%, 2022 +58%, 2023 +50%, 2024 +139%; Sharpe 2022-2024 1.83 (2021-2024 2.15); somma giorni in perdita 2022-2024 -6.38 (493 giorni); discesa oraria 2021-2024 -43.0%; costo medio 0.049 della quota del capitale l'anno; stop 2.

**Scelta sul 2021: T2_e** (2021 +454% contro +415% senza filtro; in parità: ['T2_e']).

| variante | 2021 | 2022 | 2023 | 2024 | comp 22-24 | Sharpe 22-24 | somma perdite 22-24 | discesa oraria | costo annuo (quota del capitale) | stop | tolte c/v | spente dai 5 c/v | t sett. 22-24 | punti 1-4 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| F5_T1_e | +280% | +63% | +38% | +266% | +724% | 1.88 | -7.40 | -41.7% | 0.055 | 2 | 6.03/6.82 | 1/6 | 1.11 | 1101 |
| F5_T1_s | +260% | +141% | +191% | +262% | +2441% | 2.43 | -8.12 | -37.8% | 0.072 | 2 | 6.71/5.39 | 52/58 | 2.13 | 1101 |
| F5_T1_m | +384% | +74% | +64% | +165% | +656% | 2.07 | -6.42 | -37.5% | 0.053 | 1 | 6.71/5.39 | 52/58 | 1.79 | 1101 |
| F5_T2_e **(scelta)** | +454% | +31% | +41% | +196% | +445% | 1.55 | -7.46 | -53.9% | 0.055 | 2 | 5.85/7.03 | 0/4 | 0.35 | 0000 |
| F5_T2_s | +446% | +74% | +23% | +132% | +396% | 1.37 | -8.51 | -43.2% | 0.087 | 4 | 6.54/5.49 | 56/66 | -0.02 | 0001 |
| F5_T2_m | +422% | +67% | +33% | +146% | +448% | 1.76 | -6.53 | -44.7% | 0.057 | 2 | 6.54/5.49 | 56/66 | -0.20 | 0001 |
| F5_T3_e | +389% | +26% | +54% | +199% | +480% | 1.54 | -8.18 | -52.0% | 0.054 | 2 | 7.08/6.90 | 0/8 | 0.37 | 1000 |
| F5_T3_s | +259% | -9% | +146% | +128% | +409% | 1.34 | -9.31 | -53.1% | 0.068 | 4 | 7.63/4.31 | 46/59 | 0.19 | 0000 |
| F5_T3_m | +382% | +43% | +61% | +124% | +413% | 1.69 | -6.70 | -46.1% | 0.052 | 2 | 7.63/4.31 | 46/59 | -0.59 | 0000 |
| F5_T4_e | +199% | +46% | +29% | +259% | +579% | 1.76 | -7.46 | -40.5% | 0.050 | 2 | 6.10/7.00 | 0/1 | 0.81 | 0001 |
| F5_T4_s | +191% | +52% | +57% | +300% | +854% | 1.85 | -8.34 | -42.1% | 0.084 | 3 | 7.25/5.72 | 54/57 | 1.00 | 1101 |
| F5_T4_m | +346% | +56% | +48% | +168% | +520% | 1.89 | -6.46 | -36.4% | 0.057 | 2 | 7.25/5.72 | 54/57 | 0.52 | 0101 |

I 5 punti di F5_T2_e: 1) composto 2022-2024 +445% contro +467% e anni migliori della base: ['2024'] -> NO; 2) Sharpe 1.55 contro 1.83 -> NO; 3) somma perdite -7.46 contro -6.38 (484 contro 493 giorni) -> NO; 4) discesa -53.9% contro -43.0% (margine 3 punti) -> NO; 5) esame in vigore con le 24 nel conto: NON PROMETTENTE: probabilita' che non sia fortuna 0.63 sotto 0,80, probabilità 0.633, t robusto 3.06, settimane efficaci 150, nessun anno negativo sì -> NO. **Esito: non promettente.** Esame con le sole 12 (non ufficiale): NON PROMETTENTE: probabilita' che non sia fortuna 0.63 sotto 0,80 (probabilità 0.633).

### Confronto della 275 (G1) accanto, solo come richiamo
Nella 275 la scelta T1_s su G1 aveva dato ×63,0 sul 2021-2024 e passato i punti 1, 2, 4 e 5, non il 3 (come qui G11).

## Variante migliore e sua sensibilità alle varianti vicine
* **G11**: la scelta T1_s ha il punto 3 sbagliato: i giorni in perdita pesano di più (-8,14 contro -6,34) anche se il composto cresce. Le vicine: T1_m (stessa tendenza a metà peso) passa **tutti e 4 i punti** (composto 2022-2024 +411% contro +294%, Sharpe 1,68, perdite -6,32, discesa -38,7%) ma non è la scelta e non si giudica; T1_e (solo entrate) no (0000); T3_s e T3_m pure no. Le tendenze dei 7 giorni (T2) e di un giorno (T4) non passano i 4 punti (al massimo 1101 per T2_m e T4_e); T4_s dà 2022-2024 -48% e discesa -80,7% (il filtro del giorno prima aggiunge molto costo, 0,44 del capitale l'anno).
* **F5**: la scelta T2_e non passa niente e le vicine non sono stabili: T2_s 0001, T2_m 0001, T3_* quasi tutte 0000. Fra le non scelte, T1_s (+2.441% sul 2022-2024, Sharpe 2,43, 1101) e T1_e/T1_m (1101) mostrano il filtro a 20 giorni sul 2022-2024, ma sul 2021 T1_s rendeva meno della base (+260% contro +415%), per questo non è stata scelta; **non si usa** come risultato (lo ha fatto la regola: la scelta è solo sul 2021).
* In generale la scelta sul 2021 è fragile: il 2021 premia le varianti con tanto filtro, e il 2022-2024 no per F5.

## Anomalie e possibili errori di motore o dati
* Nessun errore del motore o dei dati. Basi ridate esatte (differenza 1e-16). Nessuna variante in errore.
* G11: 1 giorno ha il lato venduto a 4 monete (la base ha già meno di 5: il filtro non si applica, come previsto dalla verifica).
* G11_T4_s: discesa oraria -80,7%, rendimento 2022-2024 negativo: il filtro del giorno prima gira il portafoglio ogni giorno (costo 0,44 l'anno); non è un errore, è un risultato.
* Le prime righe di F5 (prima del 4 gennaio 2021) hanno T3 non calcolabile fino a 50 giorni di storia: «d'accordo» come scritto nella verifica, punto 3.
* L'esame ha impiegato circa 7 minuti (le 24 serie più due chiamate non ufficiali con 12 serie).
* Non fatto: l'analisi «quanto pesano le monete contro la tendenza nelle perdite» della 275 (le regole della 278 chiedono «gli stessi 5 punti», non quell'analisi); si può fare.

## Varianti non previste che proporrei (non eseguite)
* G11 con T1 a metà peso (T1_m) è già fra le 24: se la sessione principale la vuole per il paper accanto a G1, serve la sua revisione (passa i punti 1-4 ma non è la scelta; l'esame con le 24 nel conto non è stato calcolato per lei).
* Per F5 la tendenza a 20 giorni applicata anche a metà settimana (non solo il lunedì) o con soglia diversa: da scrivere prima.

## Domande aperte
1. T1_m di G11 passa i punti 1-4 ma non è la scelta del 2021 (T1_s lo è, e non passa il punto 3): la regola non permette di cambiare scelta dopo; serve una nuova prova scritta prima se si vuole giudicarla (dettaglio per la sessione principale).
2. Le 12 serie della 275 non sono nel conto dell'esame (decisione scritta); le famiglie per correlazione potrebbero contare G11 e G1 insieme: l'esame con le sole 12 di G11 dà lo stesso esito PROMETTENTE (probabilità 0,892 per la scelta di G11).

## Letture delle regole che ho dovuto scegliere
* Registro: per «a ogni variante» ho scritto ogni variante subito dopo la sua corsa con le sole misure della corsa (esito «calcolata»), e le due righe di sintesi dei 5 punti alla fine con la stessa impronta delle varianti scelte (non aumentano il conto delle varianti diverse).
* Tolte per F5 per settimana (verifica 8) e per la scelta del 2021 la media sulle 52 settimane con lunedì nel 2021.
* Lo Sharpe è su 365 giorni sulla serie dei giorni (F5: giorni a metà settimana stimati dal motore, punto 6 della verifica). Il codice non è stato committato.
