# Prova 044: tutti gli indicatori tecnici fra di loro, su candele di 1 ora, 4 ore e un giorno

Scritta il 2 gennaio 2027, giro delle 08:15 UTC, **prima di ogni calcolo**. Idea del proprietario, con le sue parole: «prova tutti gli indicatori tecnici tra di loro» (2 gennaio 2027); «ti ho detto di usare tutti i tipi di pair e monete», «Prova candele da 1 ora a 4» (1° gennaio 2027).

Per scrivere queste regole non è stato guardato nessun rendimento. I prezzi sono serviti solo a contare le candele (fino al 31/12/2024).

## 1. Perché potrebbe funzionare, e perché probabilmente no
* **Chi paga**: chi deve cambiare valuta in fretta o per obbligo (importatori, fondi che si coprono, banche centrali che frenano un movimento) lascia tendenze e rimbalzi che una regola sul solo prezzo può vedere.
* **Fonti**: Hsu, Taylor e Wang, «Technical trading: Is it still beating the foreign exchange market?», Journal of International Economics 102, 2016 (oltre 21.000 regole su 30 valute, candele di un giorno: trovano prevedibilità, diversa per periodo e paese, [pagina](https://econpapers.repec.org/RePEc:eee:inecon:v:102:y:2016:i:c:p:188-208)). Neely, Weller e Dittmar, Journal of Finance 1997; Neely e Weller, Journal of International Money and Finance 2003 (in giornata, dopo le spese, niente). Metodo contro la fortuna: Sullivan, Timmermann e White, Journal of Finance 1999; White, Econometrica 2000. Video visti solo come spunto per la terna «tendenza lunga + segnale + filtro»: [multi tempo](https://www.youtube.com/watch?v=OEK710DuQho), [medie e MACD su più tempi](https://www.youtube.com/watch?v=c6KJwtQuq90), [filtro sull'ampiezza](https://www.youtube.com/watch?v=2ltELldLdN8) (autori e date non letti; non provano niente).
* **Perché probabilmente no**: sono regole note da decenni, su dati che tutti guardano; in giornata le spese pesano molto.
* **Conto a mente**: spesa mediana di un giro (differenza più due scarti, contata da `spese.py`) 0,024% sulle 28 e 0,063% sulle altre 20. Una regola che fa un giro ogni due giorni per coppia paga circa 3% l'anno per coppia, circa 9% l'anno con il conto a 3 volte. Deve guadagnare prima delle spese più di questo. Se riesce: da 3 a 8 punti l'anno; probabilità stimata di passare tutto: **circa 3 su 100**.
* **Come può chiudere in guadagno ogni anno**: mescolando fino a 20 regole poco legate fra loro su 28 coppie, se esistono.
* **Parenti** (solo nomi): forex 15, 16, 19, 22, 41; crypto 1, 3, 182. La domanda diversa: tutte le combinazioni di un elenco chiuso, scelte su una metà e provate sull'altra, con il conto di quante passerebbero per caso.

## 2. Dati
* Minuti di HistData già scaricati, letti con `forex/ricerca/dati.py`: `dati.minuti(coppia, anni=range(2014, 2025))`. Il 2014-2015 serve **solo** per dare storia agli indicatori; nessun guadagno prima del 1° gennaio 2016. Nessun volume.
* Spese e interessi: `forex/ricerca/spese.py`. Riunioni delle banche centrali: `forex/ricerca/banche_centrali.csv`. Esame: `forex/ricerca/esame.py`.
* File di passaggio in `forex/ricerca/dati/p044/`, mai nel repository (al massimo 5.000 MB). Niente scarichi nuovi. Il 2025-2026 non si tocca.

## 3. Universo
Tutte le 48 coppie di `coppie.TUTTE`.
* **Decide**: il gruppo delle 28 (`coppie.PRINCIPALI + coppie.INCROCI`).
* **Accanto**: le altre 20, come gruppo, con le stesse regole scelte sulle 28 (nessuna scelta a parte).
* **Una per una**: tutte le 48 (scelta a parte, sezione 7).

## 4. Candele, orari, esecuzione
* **Si tolgono tutti i minuti fra le 16:55 e le 18:00 di New York**, sia per le candele sia per i prezzi di esecuzione (lì il prezzo di vendita è distorto dalla differenza larga e crea rimbalzi finti).
* Il giorno di scambio va dalle 17:00 alle 17:00 di New York. Candele di **1 ora**, di **4 ore** (inizio 17, 21, 1, 5, 9, 13 di New York) e di **un giorno**. Una candela vale se ha almeno 15 minuti per ogni ora che le resta dopo il taglio (la candela 17-18 di 1 ora non esiste; la candela di un giorno vuole almeno 345 minuti).
* **Griglia comune**: ogni settimana ha 115 posti di 1 ora, 30 di 4 ore, 5 di un giorno, uguali per tutte le coppie. Un posto senza candela valida non decide niente: si tiene la posizione.
* Gli indicatori si calcolano sulle sole candele valide, in fila (i buchi si saltano). Segnale **noto alla chiusura** della candela.
* **Entrata e uscita**: l'apertura del primo minuto rimasto dopo la fine della candela. Per le candele che finiscono alle 17:00 è quindi il primo minuto dalle 18:00.
* Se quel prezzo arriva più di 30 minuti tardi in un giorno lavorativo: non si apre; se il nuovo segnale è diverso dalla posizione, la si chiude a quel prezzo. **Eccezione fine settimana**: la candela dopo cui il mercato chiude (venerdì) non cambia niente, si tiene la posizione e si decide alla candela seguente.

## 5. Posizione, spese, interessi
Posizione di una regola su una coppia: `q` = +1, -1 o 0, decisa alla chiusura della candela e tenuta fino all'esecuzione seguente. Per ogni passo da `p` a `q`, in frazione del valore della posizione piena:
* movimento: `q × (P_seguente / P − 1)` con `P` = prezzo di esecuzione (di vendita);
* differenza: `max(q − p, 0) × spese.differenza(coppia, ora, forti)` (si paga solo quando si compra: una volta per giro);
* scarto: `|q − p| × spese.scarto(coppia)`, **per 3** nelle notizie;
* notizie (`forti`): esecuzione entro 5 minuti da 8:30, 10:00, 14:00 di New York; 7:00 (dal 2020), 9:30 (prima), 12:00 di Londra; 13:45 (fino a giugno 2022) o 14:15 di Francoforte; oppure da una riunione in `banche_centrali.csv` di una delle due valute;
* interessi: `spese.notte(coppia, giorno, segno di q) × |q|` per ogni 17:00 di New York attraversata (il venerdì conta 1, il fine settimana 0, il triplo lo mette la funzione).

Tutto il passo va nel giorno di scambio della candela che lo ha deciso. La posizione si riporta allo stesso valore a ogni candela, senza spese: il cambio della seconda valuta contro il dollaro dentro un passo si trascura (scelta dichiarata).

**Conto 10.000 $.** Gruppo delle 28: ogni coppia `3/28` del conto (al massimo 3 volte il conto; su una valuta al massimo 0,75 volte). Gruppo delle 20: `3/20`. Coppia da sola: 1 volta.

## 6. L'elenco chiuso degli indicatori
Simboli: `O H L C` della candela; `SMA(n)` media semplice; `EMA(n)` media con peso `2/(n+1)`, partita dal primo valore; `W(n)` media di Wilder (peso `1/n`); `TR = max(H−L, |H−C₋₁|, |L−C₋₁|)`; `ATR = W(TR,14)` se non detto; `MAX/MIN(n)` su n candele **compresa** quella in corso; `dev(n)` deviazione standard (divisa per n); `med = (H+L)/2`; `tip = (H+L+C)/3`; indice `₋k` = k candele prima. Dove il denominatore è zero il segnale è fermo. Dove non è detto: +1 compra, −1 vendi, 0 fermo; in parità 0. Nessun segnale finché la finestra non è piena.

«**Tiene**» = lo stato resta finché non scatta la condizione di uscita o quella opposta.

### Tendenza (24 segnali, 19 indicatori)
| Codice | Indicatore | Regola alla chiusura |
|---|---|---|
| T1a, T1b | prezzo contro media, n = 20; 100 | segno di `C − SMA(n)` |
| T2a, T2b | due medie (10,50); (50,200) | segno di `SMA(corta) − SMA(lunga)` |
| T3a, T3b | due medie esponenziali (9,21); (20,50) | segno di `EMA(corta) − EMA(lunga)` |
| T4 | tre medie 5, 10, 20 | +1 se `SMA5 > SMA10 > SMA20`, −1 se al contrario, 0 altrimenti |
| T5 | MACD contro la sua linea | `M = EMA12 − EMA26`; segno di `M − EMA9(M)` |
| T6 | MACD contro zero | segno di `M` |
| T7a, T7b | pendenza della retta sui minimi quadrati di C, n = 20; 100 | segno della pendenza |
| T8 | Aroon 25 | `su = 100×(25 − candele dal massimo di H su 26)/25`, `giù` uguale sul minimo di L; +1 se `su − giù > 50`, −1 se `< −50` |
| T9 | Parabolic SAR di Wilder, passo 0,02, massimo 0,2 | +1 se il SAR è sotto il prezzo, −1 se sopra |
| T10 | Supertrend (ATR 10, 3) | bande `med ± 3×ATR10` che si muovono solo nel verso che le stringe finché C non le supera; +1 dopo C sopra la banda alta, −1 dopo C sotto la bassa; tiene |
| T11 | Ichimoku linee | `tenkan = (MAX H9 + MIN L9)/2`, `kijun` su 26; segno di `tenkan − kijun` |
| T12 | Ichimoku nuvola | `A = (tenkan+kijun)/2`, `B = (MAX H52 + MIN L52)/2`, presi di 26 candele prima; +1 se `C > max(A,B)`, −1 se `C < min(A,B)` |
| T13 | direzione di Wilder 14 | `+DM = H−H₋₁` se positivo e maggiore di `L₋₁−L`, altrimenti 0; `−DM` al contrario; segno di `W(+DM) − W(−DM)` |
| T14 | Vortex 14 | segno di `somma|H−L₋₁| − somma|L−H₋₁|` |
| T15 | media di Hull 20 | `X = WMA(2×WMA(C,10) − WMA(C,20), 4)` (WMA a pesi 1..n); segno di `X − X₋₁` |
| T16 | media adattiva di Kaufman (10,2,30) | segno di `C − KAMA` |
| T17a, T17b | canale di Donchian n = 20; 55 | +1 se `C > MAX H delle n precedenti`, −1 se `C < MIN L delle n precedenti`; tiene |
| T18 | Heikin-Ashi | `hC = (O+H+L+C)/4`, `hO = (hO₋₁+hC₋₁)/2` (primo: `(O+C)/2`); segno di `hC − hO` |
| T19 | TRIX 15 | tripla EMA15 di C; segno della sua variazione su una candela |

### Forza (15 segnali, 14 indicatori)
| Codice | Indicatore | Regola |
|---|---|---|
| F1a, F1b | variazione su n = 10; 50 | segno di `C − C₋ₙ` |
| F2 | RSI 14 di Wilder, lato | +1 se > 55, −1 se < 45, 0 in mezzo |
| F3 | stocastico (14,3,3) | `k = SMA3(100×(C − MIN L14)/(MAX H14 − MIN L14))`, `d = SMA3(k)`; segno di `k − d` |
| F4 | CCI 20 | `(tip − SMA20(tip))/(0,015×scarto medio assoluto)`; +1 se > 100, −1 se < −100, 0 in mezzo |
| F5 | TSI (25,13) | `EMA13(EMA25(ΔC))/EMA13(EMA25(|ΔC|))`; segno |
| F6 | Awesome | `AO = SMA5(med) − SMA34(med)`; segno |
| F7 | Accelerator | segno di `AO − SMA5(AO)` |
| F8 | Chande 14 | `100×(somma su − somma giù)/(somma su + somma giù)` delle variazioni di C; +1 se > 20, −1 se < −20 |
| F9 | forza di Elder 13 | segno di `(H − EMA13) + (L − EMA13)` |
| F10 | Fisher 10 | `x = 0,66×((med − MIN med10)/(MAX med10 − MIN med10) − 0,5) + 0,67×x₋₁`, limitato a ±0,999; `f = 0,5×ln((1+x)/(1−x)) + 0,5×f₋₁`; segno di `f − f₋₁` |
| F11 | Coppock | `X = WMA10(ROC14 + ROC11)` (`ROC = C/C₋ₙ − 1`); segno di `X − X₋₁` |
| F12 | KST | `K = SMA10(ROC10) + 2×SMA10(ROC15) + 3×SMA10(ROC20) + 4×SMA15(ROC30)`; segno di `K − SMA9(K)` |
| F13 | equilibrio compratori e venditori | segno di `SMA14((C−O)/(H−L))` |
| F14 | linea psicologica 12 | quota di chiusure in salita: +1 se > 0,6, −1 se < 0,4 |

### Ritorno (13 segnali, 12 indicatori): si compra l'eccesso in basso, si vende quello in alto
Dove c'è «centro», lo stato **tiene** fino a che il valore torna oltre il centro.
| Codice | Indicatore | Entrata +1 / −1 | Centro (uscita) |
|---|---|---|---|
| R1a | RSI 14 | < 30 / > 70 | 50 |
| R1b | RSI 2 | < 10 / > 90 | 50 |
| R2 | stocastico `k` di F3 | < 20 / > 80 | 50 |
| R3 | Williams 14, `−100×(MAX H − C)/(MAX H − MIN L)` | < −80 / > −20 | −50 |
| R4 | bande di Bollinger (20,2) | `C < SMA20 − 2dev` / `C > SMA20 + 2dev` | SMA20 |
| R5 | scarto tipico da SMA50, `z = (C − SMA50)/dev50` | z < −2 / z > 2 | 0 |
| R6 | CCI 20 | < −200 / > 200 | 0 |
| R7 | distanza da EMA20 in ATR, `(C − EMA20)/ATR` | < −2 / > 2 | 0 |
| R8 | stocastico dell'RSI (14,14) | < 0,2 / > 0,8 | 0,5 |
| R9 | posizione nella candela, `(C−L)/(H−L)` | < 0,2 / > 0,8 | nessuno: vale solo quella candela |
| R10 | oscillatore di Williams a tre tempi (7,14,28) | < 30 / > 70 | 50 |
| R11 | tre chiusure di fila | 3 in discesa / 3 in salita | nessuno: vale solo quella candela |
| R12 | scarto senza tendenza, `(C₋₁₁ − SMA20)/ATR` | < −1 / > 1 | 0 |

R10: `pa = C − min(L,C₋₁)`, `tr = max(H,C₋₁) − min(L,C₋₁)`, `a_n = somma pa / somma tr`; valore `100×(4a7 + 2a14 + a28)/7`.

### Ampiezza (6 segnali)
| Codice | Figura | Regola |
|---|---|---|
| A1 | rottura di Bollinger (20,2) | +1 se `C > SMA20+2dev`, −1 se sotto la banda bassa; tiene fino a che C ripassa la SMA20 |
| A2 | rottura di Keltner (EMA20 ± 2×ATR) | come A1, uscita sulla EMA20 |
| A3 | spinta di ampiezza | +1 se `C − C₋₁ > 1,5×ATR₋₁`, −1 al contrario; tiene fino al segnale opposto |
| A4 | rottura dopo la candela più stretta di 7 | la candela prima ha `H−L` minimo delle ultime 7 (contando quella); +1 se `C > H₋₁`, −1 se `C < L₋₁`; vale 3 candele |
| A5 | compressione | compressione = banda alta di Bollinger sotto quella di Keltner (EMA20 ± 1,5×ATR) e bassa sopra; alla prima candela senza compressione, segno di `C − SMA20`; tiene fino a che C ripassa la SMA20 |
| A6 | candela larga | `H−L > 2×ATR₋₁`: segno di `C−O`; vale 3 candele |

### Figure di candele (10 segnali)
Corpo `b = |C−O|`, campo `g = H−L`, ombra alta `a = H − max(O,C)`, ombra bassa `z = min(O,C) − L`. «Scese» = `C₋₁ < C₋₄` riferito alla candela prima della figura («salite» al contrario). La figura vale la candela in cui si chiude e le 2 dopo; una opposta la sostituisce.
| Codice | +1 | −1 |
|---|---|---|
| C1 inghiottimento | candela prima rossa, questa verde, `O ≤ C₋₁` e `C ≥ O₋₁`, corpo più grande | specchio |
| C2 ombra lunga | `z ≥ 2b` e `a ≤ 0,25g` dopo discesa | `a ≥ 2b` e `z ≤ 0,25g` dopo salita |
| C3 tre di fila | tre verdi con `b ≥ 0,5g` e chiusure crescenti | tre rosse, specchio |
| C4 candela dentro, poi rottura | `₋1` dentro `₋2` (H e L), e `C > H₋₂` | `C < L₋₂` |
| C5 candela fuori | `H > H₋₁`, `L < L₋₁`, verde | stessa, rossa |
| C6 stella | `₋2` rossa con `b ≥ 0,5g`, `₋1` con `b ≤ 0,3g`, questa verde con `C > (O₋₂+C₋₂)/2`, dopo discesa | specchio dopo salita |
| C7 candela piena | verde con `b ≥ 0,9g` | rossa |
| C8 corpo dentro | `₋1` rossa larga (`b ≥ 0,5g`), questa verde con corpo dentro il suo, dopo discesa | specchio |
| C9 mezza ripresa | `₋1` rossa, `O ≤ C₋₁`, `C` sopra la metà del corpo di `₋1` e sotto `O₋₁`, dopo discesa | specchio |
| C10 indecisione dopo tre | `b ≤ 0,1g` dopo tre chiusure in discesa | dopo tre in salita |

**Totale: 61 indicatori, 68 segnali** (24 + 15 + 13 + 6 + 10).

## 7. Le combinazioni (elenco chiuso)
Per ogni durata di candela:
1. **da soli**: 68;
2. **a coppie**: posizione = il segnale solo se i due sono uguali e non zero, altrimenti 0. Tutte le coppie di segnali di indicatori diversi: `68×67/2 − 7 = 2.271` (escluse le 7 coppie di due parametri dello stesso indicatore: T1, T2, T3, T7, T17, F1, R1);
3. **terne**: tendenza del tempo più lungo × segnale × filtro: `4 × 68 × 6 = 1.632`. Posizione = il segnale solo se è uguale alla tendenza lunga e il filtro è vero, altrimenti 0.

Tempo più lungo: per 1 ora le candele di 4 ore; per 4 ore quelle di un giorno; per un giorno quelle di una settimana (chiusa il venerdì). Vale **l'ultima candela lunga già chiusa**.
* Tendenze lunghe: G1 segno di `C − SMA50`; G2 segno di `SMA10 − SMA50`; G3 segno di `EMA12 − EMA26`; G4 stato di Donchian 20 (come T17).
* Filtri (sulla candela del segnale): V1 `ATR > mediana delle ultime 100`; V2 `ATR < mediana`; V3 `ADX14 > 25`; V4 `ADX14 < 20`; V5 larghezza di Bollinger (4dev/SMA20) nel quarto più basso delle ultime 100; V6 `H−L > 1,5×ATR₋₁`. ADX = `W14(100×|+DI − −DI|/(+DI + −DI))`.

Per durata: 3.971. Per le tre durate: 11.913. **Due versi** (dritto e contrario, cioè posizione cambiata di segno): **23.826 regole**. Regole per coppia: 23.826 × 48 = **1.143.648 prove coppia-regola**.

## 8. Il metodo in due tempi
Primo tempo **2016-2020**, secondo tempo **2021-2024**. Durante la scelta il programma non calcola né stampa niente del secondo tempo.

**Gruppo delle 28.** Sul solo 2016-2020 passa una regola se: guadagno netto positivo in **ognuno dei 5 anni**; t robusto (Newey e West, 20 giorni, come `esame.py`) almeno **2,0**; almeno **250 aperture** sommate sulle 28 coppie. Si ordinano per t e se ne prendono **al massimo 20**, saltando quelle con correlazione dei giorni (2016-2020) sopra 0,7 con una già presa.

**Coppie da sole.** Passa una coppia-regola se: ogni anno 2016-2020 in guadagno; t robusto almeno **2,5**; almeno **100 aperture**. Per t: **al massimo 1 per coppia e al massimo 20 in tutto**.

Le liste si salvano (`scelte_gruppo.csv`, `scelte_coppie.csv`) **prima** di calcolare il secondo tempo. Poi, senza ritocchi, **2021-2024**: una scelta «regge» se è in guadagno netto e non ha anni in perdita.

**Le tre versioni:**
* **G (fissata)**: la miscela di tutte le scelte del gruppo, a pesi uguali; per ogni coppia la posizione è la media delle posizioni delle regole, e le spese si pagano sulla variazione netta. Si giudica sulle 28; accanto sulle 20.
* **M**: la prima regola della lista del gruppo, da sola.
* **S**: la miscela delle scelte sulle coppie da sole, pesi uguali (1 volta il conto diviso per il numero, per 3, mai oltre 3 volte in tutto: ogni scelta vale `min(1, 3/K)`).

Accanto, ogni singola scelta ha il suo esame.

## 9. L'esame (intero, 2016-2024)
`esame.esame(serie, sharpe_versioni)`: guadagno netto positivo, **nessun anno del 2016-2024 in perdita**, t robusto da 3, probabilità che non sia fortuna da 0,80.
* `sharpe_versioni` per il gruppo (G, M e le singole scelte): gli Sharpe 2016-2024 di **tutte le 23.826 regole** sul gruppo. Per S e le coppie da sole: gli Sharpe di **tutte le 1.143.648** coppie-regola. Non si tolgono regole uguali, senza operazioni o perdenti (la funzione già misura la dispersione su quelle con t fra −3 e +3). Le miscele si aggiungono alla lista.
* **La prova passa** se G oppure M ha «esame intero: passa» **e** regge il 2021-2024; per S lo stesso con la sua lista. Se passa una singola scelta diversa dalla prima: quella con il t 2016-2020 più alto fra quelle che reggono e passano.
* L'esame intero contiene gli anni della scelta: va letto insieme al secondo tempo, che è l'unico pulito.

Scritto accanto, senza decidere: mesi in guadagno su 100, discesa e perdita peggiore nel giorno, i giorni 7 ottobre 2016, 3 gennaio 2019, 5 agosto 2024 (il 15 gennaio 2015 è fuori dai dati del conto), quota di guadagno per valuta, lo stesso conto con differenza doppia, e per le scelte con USDTRY o EURTRY comprate l'interesse pagato più alto di 20 punti.

## 10. Il confronto con il caso
Si rompe il legame fra segnale e movimento **facendo ruotare i segnali di un numero intero di settimane** sulla griglia 2016-2024 (quello che esce in fondo rientra in testa). Lo stesso spostamento per tutte le coppie, tutte le regole e le tre durate: restano la lunghezza delle posizioni, il numero di operazioni, i legami fra coppie e fra regole, l'ora e il giorno; spese e interessi si pagano dove il segnale atterra. Spostamenti: interi a caso fra 26 e (settimane − 26), senza ripetizioni, seme 44.

Su ogni rotazione si rifà **tutta** la sezione 8 (scelta 2016-2020 e verifica 2021-2024). Obiettivo 100 rotazioni, **minimo 40**. Si riporta, per il gruppo e per le coppie: quante regole passano il primo tempo (prima del limite di 20), quante scelte reggono il secondo, e il t della miscela G sul 2021-2024; per ciascuno i valori veri, la media e il 95° valore su 100 del caso. Se i veri non superano il 95° valore del caso, **in cima ai risultati si scrive «indistinguibile dalla fortuna»**, anche se l'esame passa.

## 11. Il 2025-2026 (chiuso)
Si apre solo secondo `forex/VAULT.md`. Stesse regole scelte (nessuna nuova scelta), stesso codice. Passa se: guadagno netto positivo, Sharpe almeno la metà di quello 2016-2024, discesa non oltre 1,5 volte.

## 12. Cosa la fa fallire
Nessuna regola passa il primo tempo; le scelte non reggono il 2021-2024; un anno in perdita; t sotto 3; probabilità sotto 0,80. Una lista vuota è un esito valido: non si abbassano le soglie.

## 13. Il conto del tempo (4 processori, 15 GB, `numba`): circa 40 minuti, a pezzi
1. **Candele e segnali** (circa 8 minuti): una coppia per processo, al massimo 2 processi (minuti caricati e poi liberati). Per coppia e durata si salvano su `dati/p044/`: i segnali `int8` (68 + 4 tendenze lunghe + 6 filtri) × posti della griglia, i prezzi di esecuzione, il costo di una compera, lo scarto, l'interesse per passo nei due versi, il giorno di ogni posto. In tutto sotto 1 GB.
2. **Una sola funzione `numba`** con `prange` sulle regole (`parallel=True`, 4 fili, un solo processo). Ogni regola è una terna di numeri `(a, b, f)`: `q = S[a]`; se `b ≥ 0` e `S[b] ≠ q` allora 0; se `f ≥ 0` e filtro falso allora 0. Dritto e contrario nello stesso giro. Così i singoli, le coppie e le terne sono la stessa cosa. Ordine dei cicli: regola, coppia, posto.
3. **In memoria**: serie giornaliera del gruppo per regola (`float32`, 23.826 × 2.340, circa 220 MB); per coppia-regola solo somme per anno, somma e somma dei quadrati dei giorni per tempo e aperture. Il t robusto per le coppie da sole si calcola ricostruendo la serie solo per chi supera anni, aperture e t semplice almeno 2,0.
4. La candela di 1 ora vale circa 10 miliardi di passi su 48 coppie: pochi minuti in tutto per il calcolo vero. La **rotazione** è uno spostamento dell'indice dei segnali dentro la stessa funzione, senza ricalcolare niente.
5. **Ordine**: prova del programma su 2 coppie; controllo a mano; primo tempo; salvataggio delle liste; secondo tempo ed esame; rotazioni a blocchi di 5, salvando ogni blocco, finché restano 40 minuti totali (ma almeno 40 rotazioni, anche se si sfora: in quel caso scriverlo).
6. **Controlli prima di credere ai numeri**: tre operazioni a mano (ora, prezzi, spese, interessi); troncando i dati a una data i segnali prima di quella non cambiano (tutti i 68, le tendenze lunghe comprese); un segnale a caso fa circa zero prima delle spese.

## 14. Cosa si salva
`varianti.csv` (una riga per regola e gruppo: codice, Sharpe, t, per anno, aperture; può essere `.csv.gz`), `per_coppia.csv` (solo la migliore del primo tempo e le scelte), `scelte_gruppo.csv`, `scelte_coppie.csv`, `serie_G.csv`, `serie_M.csv`, `serie_S.csv`, `serie_coppie_G.csv.gz`, `operazioni_G.csv.gz`, `caso.csv` (una riga per rotazione). Niente prezzi nei file; niente milioni di righe nel repository (le coppie-regola intere restano in `dati/p044/`).
