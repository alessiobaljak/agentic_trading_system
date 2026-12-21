# Prova 121: stop per operazione e fondi a leva sulle strategie lunghe sullo SPY (regole scritte prima del calcolo, 21 dicembre 2026)

**Dichiarazione 1: i segnali sono GIÀ STATI VISTI.** I momenti in cui le sei strategie sono dentro lo SPY non cambiano; si cambia **l'uscita** (stop sul prezzo) o **lo strumento** (SPY, SSO 2×, SPXL 3×).
**Dichiarazione 2: il periodo chiuso delle sei basi è GIÀ STATO APERTO** (20, 50, 56, 96, 116, 34). Il 2025-2026 delle **varianti nuove** (stop, fondi a leva) **non è mai stato visto e resta chiuso**: si apre una volta sola per la variante che passa esame e revisione
(`stock/VAULT.md`); le basi sono già note, le varianti no.

## Perché (il perché forte)
* **Idea del proprietario del 21 dicembre**: «prova leve, stop loss, alternative». La 118 ha provato lo stop **sul conto** (10% dal massimo del conto): toglie guadagno. Qui lo stop è **sul prezzo dello SPY, per ogni operazione**, e la leva è **comprata dentro il fondo** (SSO, SPXL: niente margine, niente debito).
* **Fonti**: Kaminski e Lo 2014, «When Do Stop-Loss Rules Stop Losses?», *Journal of Financial Markets* (su un cammino a caso lo stop toglie guadagno; aiuta solo se i rendimenti hanno memoria, cioè tendenza o ritorno);
  Cheng e Madhavan 2009, «The Dynamics of Leveraged and Inverse Exchange-Traded Funds», *Journal of Investment Management*, e Avellaneda e Zhang 2010, «Path-Dependence of Leveraged ETF Returns», *SIAM Journal on Financial Mathematics* (il fondo a leva
  perde con la volatilità: più forte nei mercati laterali; più guadagno del doppio nei mercati che salgono piano); Gayed e Bilello 2016, SSRN (prova 108: SSO e SPXL sopra la media a 200 giorni).
* **Dove hanno fallito le altre** (punto del proprietario): le sei strategie battono lo SPY nello Sharpe ma rendono meno: nel 2016-2024 la 116 14,1%, la 96 12,4%, la 56 12,3%, la 50 10,3%, la 20 9,9% contro 14,4% dello SPY (`ELENCO_PROVE.md`); il loro valore è nelle discese più corte
  (−13/−32% contro −33,7%). Un fondo a leva sul **segnale che sta fuori nei crolli** compra rendimento dove il fondo soffre meno (il 2018 e il 2020 dei fondi a leva sono i casi da guardare). Uno stop può accorciare la discesa residua dentro le operazioni.
* **Chi perde dall'altra parte**: chi vende il rischio al fondo a leva (il fondo ribilancia ogni giorno nella stessa direzione: compra dopo un rialzo, vende dopo un calo); chi tiene la posizione per ultimo dopo una discesa e non rientra (lo stop paga il rimbalzo che perde).
* **Stima del guadagno** (non misura): SSO sul segnale della 116, 96 o 20: rendimento fra 20 e 30% l'anno con discesa fra −25% e −45% (stima: 2× il rendimento delle serie meno il decadimento di circa 1-2 punti, e la leva moltiplica anche le discese, ma le serie escono nei crolli);
  probabilità circa 35% che almeno una variante con SSO faccia più dello SPY con discesa non oltre la sua. Gli stop: probabilmente tolgono guadagno (Kaminski e Lo; la 118 lo ha già visto sul conto), probabilità circa 15% che un stop migliori l'annuo senza peggiorare la discesa.
  **Guadagno atteso circa 0,8.**
* **Cercato nel registro**: 37, 38 e 89 (stop **dentro la giornata** su segnali nuovi); 118 (stop sul conto e presa di profitto, leva con margine); 108 (SSO e SPXL con la media a 200 giorni, non con i nostri segnali); 28 e 75 (tendenza sullo SPY).
  **Perché la 121 è diversa**: (a) 37 e 38 hanno segnali nuovi intraday e perdono per i segnali; la 89 è un segnale nuovo intraday; la 121 non cambia i segnali, che sono multigiorno e già promossi; (b) la 118 ferma tutto il conto dopo −10% dal massimo **del conto**,
  la 121 ferma **una operazione** dopo −3/−5% dall'entrata **dello SPY**; (c) la 108 usa un solo segnale (media a 200 giorni); la 121 mette SSO/SPXL sui nostri segnali.

## Le sei basi (serie già calcolate, tipo e file dal passo 0 di `prova_119/elenco.csv`)
| Base | Strategia | Serie salvata | Posizione (quota di SPY) |
|---|---|---|---|
| 20 | SPY dai 5 giorni prima ai 5 dopo le feste (C0) | `prova_020/risultati/serie_nette.csv.gz` colonna CAL vigilia di festa −5/+5 SPY lungo | giorni con rendimento diverso da zero |
| 50 | SPY fuori quando il VIX a 9 giorni sta sopra il VIX (C0) | `prova_050/risultati/serie_nette.csv.gz`, B3_VIX9D_sopra_VIX_fuori | idem |
| 56 | SPY fuori 4 settimane dopo un salto dell'incertezza dai giornali (C0) | `prova_056/risultati/rendimenti_giornalieri.csv`, colonna `4` | idem |
| 96 | SPY (o TLT) fuori quando la volatilità supera la sua soglia (C0) | `prova_096/risultati/rendimenti_giornalieri.csv`, V4 | `posizioni.csv` colonna `V4_SPY` (la gamba TLT non cambia) |
| 116 | quota dosata 125/100/50% (C0, 3% di prestito dentro la serie) | `prova_116/risultati/rendimenti_giornalieri.csv`, V5 | `posizioni.csv`, `V5_quota` |
| 34 | regola sul VIX del primo demo (`stock/servizio/strategia_vix.py` = 34, «premio, R=10, lungo o fuori», C0) | `prova_034/risultati/serie_nette.csv.gz`, B premio R=10 positivo lungo_o_fuori | giorni con rendimento diverso da zero |
La 34 ha una serie (nota nel file `servizio/strategia_vix.py`); la sua cassa propria da 10.000 $ del demo non cambia la serie. **Operazione** = serie continua di giorni con quota maggiore di zero; un cambio di quota dentro (116: 125%, 100%, 50%) **non** apre una nuova operazione.

## L'entrata e lo stop
* **Prezzo d'entrata** (deciso solo con la serie e i prezzi, senza guardare risultati nuovi): nel primo giorno dell'operazione, fra Close(t−1) e Open(t) dello SPY (`dati/SPY.csv`), il prezzo per cui il rendimento previsto (Adj Close(t) / prezzo − 1) × quota è più vicino al rendimento
  scritto nella serie quel giorno (i costi sono 1-2 punti base: si ignorano; limite dichiarato). Lo stesso confronto per ogni operazione. Si contano operazioni con le due scelte (se più di un quinto sono ambigue si scrive e si usa Open).
* **Controllo dello stop**: ogni giorno d, alla **chiusura**, per ogni operazione aperta: variante a stop fisso: Adj Close(d) / prezzo d'entrata − 1 ≤ −s; variante a stop mobile: Adj Close(d) / massimo delle chiusure dall'entrata − 1 ≤ −m. Il giorno d la posizione resta aperta (nessuno sguardo oltre la chiusura).
* **Uscita**: **all'apertura del giorno d+1**: il giorno d+1 la posizione rende la parte da chiusura d ad apertura d+1 (Open(d+1)/Close(d) − 1, aggiustato) × quota; poi contanti fino alla fine dell'operazione originale. **Rientro al segnale dopo**: l'operazione successiva (nuova entrata della serie) si fa come prima; non si rientra dentro la stessa operazione.
  Se la serie esce comunque alla chiusura di d o prima, nessun cambio.
* **Costi**: scarto 0,02% sul valore venduto allo stop (SPY: `stock/README.md`; l'uscita originale che non si paga più compensa l'ingresso: uno solo scarto in più per ogni stop); nessuna commissione; tassa SEC e FINRA sulla vendita come nelle altre prove (voci di `stock/README.md`).
* **Contabilità**: conto sul quale ogni variante e la base sono rifatte così: giorni dentro = serie (o rendimento rifatto); giorni fermi = **contanti** (`contanti.py`), perché il conto vero guadagna i contanti fuori. La base 121 è quindi la base con i contanti nei giorni fermi:
  per quadratura, con i giorni fermi a zero deve tornare allo Sharpe oltre i contanti di `ELENCO_PROVE.md` (scarto 0,02); la differenza fra le due letture si scrive. Il confronto con lo SPY è sugli stessi giorni.
* **Fondi a leva**: stessa quota in SSO (2×) o SPXL (3×) al posto dello SPY (`dati_comuni.giornalieri_yahoo(["SSO","SPXL"])`, prezzi aggiustati, come la 108): rendimento giornaliero del fondo × quota, con la quota **tagliata a 1** (la 116 a 125% si ferma a 100%: niente margine sui fondi a leva);
  segnali e giorni come la base; ordini agli stessi momenti; scarto 0,02% per lato (come la 108); le spese del fondo sono già nei prezzi; la perdita da volatilità è dentro i prezzi; giorni senza prezzo del fondo: la serie si ferma e si conta. Il 2007-2015 non si prova (le serie partono dal 2016).

## Le varianti (8, tutte e sole queste, scelte e scritte prima; ognuna su tutte e sei le basi = 48 combinazioni)
| V | Cosa cambia |
|---|---|
| V1 | stop fisso **−3%** dal prezzo d'entrata (sullo SPY) |
| V2 | stop fisso **−5%** |
| V3 | stop mobile **−5%** dal massimo delle chiusure dell'operazione |
| V4 | stop mobile **−8%** dal massimo |
| V5 | **SSO** al posto dello SPY (2×), senza stop |
| V6 | **SPXL** al posto dello SPY (3×), senza stop |
| V7 | SSO con stop mobile **−10%** dal massimo del fondo (circa −5% sullo SPY) |
| V8 | SPXL con stop mobile **−15%** dal massimo del fondo (circa −5% sullo SPY) |
Accanto (non varianti): la base; la base a **leva 2 di margine** (lunga oltre il 100%, prestito 6,75%, contabilità `prova_119/REGOLE.md`) per vedere se SSO fa meglio o peggio della leva di margine sullo stesso segnale; SSO e SPXL sempre tenuti; SPY tenuto.
Nessun parametro si ritocca dopo aver visto i risultati; se un numero mancava si scrive come ambiguità chiusa **prima** del calcolo (`VERIFICA.md`).

## Misure e criterio (stesse della 118 e 119)
2016-2024 sugli stessi giorni dello SPY: rendimento annuo composto sul conto, discesa massima, Sharpe oltre i contanti, t robusto, anni non positivi; per ogni variante anche: numero di stop, quota delle operazioni fermate, guadagno medio dell'operazione fermata dopo lo stop
(quanto avrebbe fatto fino alla fine originale: è il costo dello stop, nella tabella per base). **Criterio del proprietario**: annuo sul conto sopra quello dello SPY sugli stessi giorni (e sopra 14,4%); discesa non oltre quella dello SPY (e −34%).
**Esame** (`prova_001/esame.py`, `stock/METODO.md` sezione 1): Sharpe, t robusto da 3, ogni anno positivo (oltre i contanti), probabilità di battere lo SPY da 0,80; nessuno sconto per le prove nell'esame, lo sconto è nel controllo. Conto sotto zero o giorno peggiore sotto −40%: scartata.

## Controllo con le date d'ingresso spostate (e contro la fortuna)
1. **Date d'ingresso spostate**: per ogni base, 200 spostamenti **circolari** di tutte le operazioni di k giorni di borsa (k a caso fra 21 e 250, seme 121; le serie spostate si ricostruiscono come quota × rendimento dello SPY, con il costo di ingresso e di uscita), con la stessa regola di stop o lo stesso fondo.
   Per ogni variante si guarda la **differenza** variante − base (annuo, discesa) sulle serie vere e sulle serie spostate: lo stop o il fondo aiutano solo se la differenza vera sta sopra il **95° percentile** delle differenze spostate; altrimenti l'effetto non dipende dal segnale ma dal solo strumento o dal solo stop.
2. **Contro la fortuna**: 48 combinazioni: la probabilità di una variante che batte lo SPY si dà con lo sconto di Šidák per M = 48 e per M = 48 + 330 (le combinazioni della 119); in più il massimo nullo come nella 119 (serie spostate, un massimo per estrazione).
3. **Quadratura**: ogni base senza modifiche deve tornare al suo Sharpe di `ELENCO_PROVE.md` (20: 0,91; 50: 0,74; 56: 0,74; 96: 0,91; 116: 0,79; 34: 1,08) con scarto 0,02; altrimenti la base si esclude e si scrive.
4. Stop che scatta il giorno stesso dell'entrata: si conta e si scrive; per ogni base il numero di stop per anno.

## Cosa NON prova
Gli ordini veri (stop a mercato sul demo, esecuzione all'apertura, i primi minuti dopo l'apertura sono i più larghi; il demo di Alpaca simula i prezzi); il prezzo d'entrata è inferito dalla serie (non registrato); il decadimento dei fondi a leva è nei prezzi di Yahoo (che il demo
replicherebbe); SSO e SPXL dopo il 2024 non sono visti. Il 2025-2026 resta chiuso. Su un conto da 1.000 € una quota piccola di SSO non è un problema di quantità (quote frazionarie? da verificare per i fondi su Alpaca).

## Perché 37, 38 e 89 sono diverse (richiesto)
Le 37 e 38 provavano **segnali nuovi** dentro la giornata con stop e obiettivo di una catena precisa (skill da trader): perdevano perché i segnali non avevano vantaggio dopo i costi (−4,8% l'anno la 37). La 89 è un segnale nuovo (rottura dell'area di rumore) con stop su una banda e su VWAP, in giornata.
La 121 non cerca segnali: parte da strategie già promosse (multigiorno, lunghe sullo SPY) e prova **solo l'uscita** e **lo strumento**; lo stop è a chiusura (nessun stop dentro la giornata), l'unità di tempo è il giorno. La 118 ha provato lo stop sul conto intero.

## Il periodo chiuso, la consegna
Giudizio sul 2016-2024; il 2025-2026 si apre una volta sola, per una variante che passa esame, criterio e revisione, con lo stesso codice (`vault.segna_apertura`). Consegna: `RISULTATI.md` (al massimo 20 righe: tabella base × variante con annuo, discesa, anni non positivi, stop; confronto con SSO a margine; controllo date spostate),
`varianti.csv` (8 righe + 3 accanto, per base), `prova.py`, `VERIFICA.md` (prezzo d'entrata ambiguo, quadratura, giorni senza prezzo dei fondi), serie giornaliere. **Dati che servono**: tutti già in casa (SPY, SSO, SPXL di Yahoo già scaricati dalla 108; serie salvate; contanti). Nessun costo, nessuna registrazione.
Famiglia **nuova «uscita per prezzo e fondi a leva sui segnali promossi»** (vicine 37, 38, 89, 108, 118).

## Chiarimenti del 21 dicembre, prima di ogni calcolo (domande della verifica in `AMBIGUITA.md`)
1. **Entrata e prezzo d'entrata**: non si deducono dai rendimenti. Un'operazione comincia quando la quota della base, presa dal codice importato della prova, passa da 0 a più di 0; il prezzo d'entrata è quello del momento in cui la base entra (chiusura per 20, 34, 50, 56; apertura per 96). Lo stop si misura da quel prezzo, sulle chiusure.
2. **La 116** (quota sempre 0,50, 1,00 o 1,25, mai 0): gli stop non sono definiti per una strategia sempre dentro. La 116 si prova solo con le varianti dei fondi a leva senza stop (SSO e SPXL al posto dello SPY, con la stessa quota); le celle con stop della 116 non esistono e non contano nel numero delle prove.
3. **Fondi a leva**: entrata e uscita negli stessi istanti della base; per la 96 la notte del giorno d'uscita resta dentro l'operazione, come nella base. Dopo uno stop: deciso alla chiusura, uscita all'apertura del giorno dopo, contanti fino al prossimo ingresso della base.
4. **Prezzi**: gli stop si controllano sugli stessi prezzi che usa la base (Alpaca dove la base usa Alpaca); Yahoo solo per SSO e SPXL. Limite scritto: SSO e SPXL da Yahoo e SPY da Alpaca possono differire di qualche punto base al giorno.
