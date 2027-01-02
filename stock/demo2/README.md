# Secondo conto demo: 20-vigilia (50-VIX9D, 56-incertezza, 88-IEF-fine-mese e 96-volatilità chiuse)

> **2 gennaio 2027, «Sì, metti i soldi fermi delle feste nel fondo BOXX»** (il proprietario, dalla dashboard, 08:09 UTC). Quando la 20 è fuori dallo SPY, il 99,9% del valore della sua parte sta nel fondo **BOXX**
> (`PARCHEGGIO`, `PARCHEGGIANO` in `esegui.py`): rende come i buoni del Tesoro a 3 mesi e mette gli interessi nel prezzo (il conto demo non paga cedole). Le regole della 20 non cambiano.
> * **Ordine dei fatti nello stesso giro**: fine della festa, prima si vende lo SPY e poi, solo se la vendita è riuscita, si compra BOXX; inizio, prima si compra lo SPY (2 volte il valore della parte, fondo compreso) e poi si vende BOXX.
> * **Mai a debito**: se lo SPY non è stato venduto il fondo non si compra. Differenze sotto 50 $: nessun ordine.
> * **Il fondo non ferma lo SPY** (revisione `stock/revisioni/2027-01-02-demo2-boxx.md`). Prezzo mancante, o lontano oltre il 2% dall'ultimo saputo (`ultimi_prezzi` in `stato.json`): si usa l'ultimo saputo e quel giorno il fondo non si compra; il prezzo può avere fino a
>   due ore (sullo IEX scambia poco, e si muove di circa 0,01% al giorno). Ordine sul fondo ancora in volo, rifiutato o aperto a mano, oppure quote che non tornano con il conto (venduto dal sito, diviso dal gestore): allarme, fondo fermo, SPY avanti. Per
>   vendere tutto il fondo il suo prezzo non serve.
> * **Vendita eseguita in parte e poi chiusa** (SPY o fondo): le quote rimaste restano alla strategia, si incassa solo il venduto, e il resto si vende al giro dopo. Prima si perdevano.
> * **Non si torna a mano a una versione di prima** finché la parte ha BOXX: quella conterebbe solo i contanti (circa 10 $). Prima si fa vendere il fondo (togliere la 20 da `PARCHEGGIANO`).
> * Nello stato la parte ha il campo `fermi` (quote di BOXX; assente = zero). La strategia chiusa vende anche il fondo. Le altre strategie non lo usano mai.
> * Nello stesso gruppo: **l'IEF senza prezzo non ferma più lo SPY** quando nessuno lo tiene (backlog del 31/12).
> * Passato 2016 - 11/12/2026: 18,3% l'anno invece di 16,8%, discesa uguale (−27,5%), 66 mesi in guadagno su 100 invece di 53 (`stock/STATO.md`, 2/1/2027; prima di fine 2022 il fondo non esisteva).

> **2 gennaio 2027, pomeriggio: chiusa anche la 20** («Perché chiedi ancora di spegnerle se ti ho già detto la regola! Fallo se queste perdono dal 2021 a oggi» (il proprietario, chat, 2/1/2027)): a leva 2 perde l'8,9% nel 2022. È in `CHIUSE` come le altre: al primo giro con il codice nuovo vende tutto lo SPY e non compra né lo SPY né il fondo BOXX; la sua parte resta nello stato con i
> contanti fermi. Il secondo demo resta senza strategie finché una nuova non passa il percorso e il proprietario dice sì. Quello che segue sulla 20 e sul fondo descrive com'era.

> **31 dicembre 2026, «Ok solo queste 4»** (il proprietario, con davanti gli anni in perdita di ognuna): restano accese la 20 qui, la regola sul VIX sul primo demo, la 176 e il conto insieme 224 nel
> paper. La 50 e la 96 sono in `CHIUSE`: a leva 2 perdono nel 2018 e nel 2022, la 50 anche nel 2026 (`stock/paper/CONFRONTO_SPY.md`); la 20 perde solo nel 2022 (−8,9%) ed è un'eccezione decisa da lui.
> Il Cboe e la FRED non servono più; lo SPY e l'IEF di Yahoo si scaricano ancora per il calendario e la misura del giornale. Sulla macchina vale da quando il proprietario rilancia l'installatore.
> Revisione: `stock/revisioni/2026-12-31-demo2-chiusura-50-96.md` (caso «la 20 accesa»: APPROVE).

> **31 dicembre 2026, «Togli anche dal demo quelle che non battono SPY»** (il proprietario): la 88 è in `CHIUSE`, con le stesse regole della 56 qui sotto. È
> l'unica del demo che dal 2016 rende meno dello SPY a leva 2 (5,3% l'anno contro 13,8%). Con la parte vuota i suoi contanti non coprono più il debito delle
> altre, quindi il prestito finto del gruppo sale. Sulla macchina vale da quando il proprietario rilancia l'installatore.

> **23 dicembre 2026, «Togli la 56»** (il proprietario, dopo il FAIL di `stock/revisioni/2026-12-23-prove-020-050-056-096.md`): la 56 è in `CHIUSE`
> (`esegui.py`). Vale sempre zero: al primo giro con il codice nuovo vende le sue quote, poi non compra più; i suoi dati (l'indice dei giornali, il VIX di
> Yahoo) non si scaricano; la sua parte resta nello stato con i suoi contanti fermi, fuori dal totale della pagina e dal prestito del gruppo. Quello che segue
> sulla 56 descrive com'era. Riaprirla: togliere la riga da `CHIUSE`, con live-path-reviewer e l'ok del proprietario. Sul passato, a leva 2, le quattro insieme:
> 16,6% l'anno e −24,0% nel 2016-2024 (SPY 14,4% e −33,7%); 16,7% e −15,2% nel 2025-2026, non pulito (SPY 11,1% e −18,8%): `prova_118/risultati/singole_leva2.csv`.

Decisioni del proprietario del 17 e del 18 dicembre 2026: sul secondo conto demo di Alpaca girano le strategie promosse su ETF, ognuna con
**10.000 $ al massimo** («ognuno usi 10k al massimo»). 20, 50, 56 e 96 tengono SPY o zero, 88 tiene IEF o zero. Il resto del conto resta in
contanti e non si usa.

**Leva 2 (21/12/2026, il proprietario: «Prepara demo leva 2»; prova 118)**: ogni parte tiene il suo simbolo a **leva 2**, cioè quote =
peso × 2 × valore della parte / prezzo. Il prestito è **virtuale**: una parte dentro il mercato ha i contanti sotto zero; il **debito del
gruppo** (quanto i contanti delle cinque parti, sommati, sono sotto zero: le parti fuori prestano i loro contanti a quelle dentro, come in un
conto vero che tiene solo queste parti) paga il **6,75% l'anno su 360 giorni** (`stock/README.md`), diviso fra le parti con i contanti sotto
zero. Sul conto di Alpaca (100.000 $) i 50.000 $ che le parti non usano coprono l'esposizione (al massimo 2 × 50.000 $ più i guadagni), quindi
Alpaca quasi mai presta davvero: gli interessi si tolgono a mano, a ogni giro, dai contanti delle parti. Con la leva fissa ogni giro rimette
l'esposizione a 2 volte il valore della parte (piccoli ordini quasi ogni giorno, come la leva fissa delle prove).
Numeri (serie della prova 118 per le cinque del demo, senza la 13 e la 116, tenute come qui: parti fisse mai ribilanciate, leva 2 ogni giorno,
debito del gruppo al 6,75% anche sulla 88; calcolo del 21/12: `stock/ricerca/prova_118/demo_cinque_leva2.py`, risultati in `risultati/demo_cinque_leva2.csv`): 2016-2024 **16,9% l'anno contro 14,7% dello SPY, discesa
−29,3% contro −33,7%**, 2016 e 2022 negativi (2022 −22,7%); 2025-2026 (solo riportato, periodo già aperto) 17,1% contro 11,1%, discesa
−13,5% contro −18,8%. A leva 1: 10,2% e 10,8%. Non passa l'esame (anni negativi, probabilità contro lo SPY 0,69): è una scelta del proprietario.

## Cosa fa (`esegui.py`)
A ogni giro, pensato per le **15:40 di New York** dei giorni di borsa:
1. legge orologio (`/v2/clock`), conto, posizioni e l'ultimo prezzo di SPY e IEF (feed IEX);
2. calcola il peso del suo simbolo (0 o 1) che ognuna deve avere **alla chiusura di oggi**, con le funzioni del paper e delle prove importate senza
   modifiche (`stock/paper/aggiorna.py`: `linea_20`, `futuri`, `_Periodo`, i dati `_yahoo`, `_cboe`, `_fred_epu`; `prova_050`: `su_calendario`,
   `segnale`; `prova_056`: `giorni_decisione`, `giorno_dati`, `serie_e5`, `v5_vix`, `segnali`, `eventi`; `prova_088`: `finestre`; `prova_096`:
   `segnale_soglia`, `PESO`, `posizioni`, con `_fine_mese_96` e `_soglia_96` del paper);
3. interessi del prestito virtuale dal giro prima (solo in un giro non bloccato: `interessi_fino_al` in `stato.json`); quote volute di ogni
   parte = peso × 2 × valore della parte / prezzo (mai oltre 2 volte il valore della parte); una
   strategia ferma oggi (sotto, «Una fonte giù») tiene le sue quote, ma mai oltre 2 volte il suo valore (revisione del 21/12, Alto 1: vende
   solo l'eccesso, non compra mai). **Quote frazionarie** (decisione del proprietario del 18/12: «Frazioni di
   quota»; SPY e IEF hanno `fractionable: true` sul demo): ogni parte investe il 100% di quanto dice la regola, non più le sole quote intere
   (con le quote intere la 50 da sola ne comprava 13 su 13,91, il 93,5% della parte: revisione del 18/12, Basso 4, ora chiuso);
4. manda **al massimo un ordine per simbolo** (SPY netto delle parti 20, 50, 56 e 96; IEF della 88), a mercato, `time_in_force: "day"` (mai
   «cls»: sul demo scade, `stock/STATO.md`; le frazioni Alpaca le accetta solo a mercato «day» in orario di borsa: va bene con il giro delle
   15:40), per la differenza con la posizione vera, con la quantità come testo: acquisti e vendite parziali **per difetto a 4 decimali** (mai
   oltre la somma voluta), e quando la somma voluta è zero la **vendita di tutta la posizione con la quantità esatta** letta da
   `/v2/positions` (fino a 9 decimali); una differenza sotto **1 $** (resti degli arrotondamenti) non si ordina, tranne la vendita di tutto;
   aspetta fino a 60 secondi l'esecuzione;
5. scrive una riga per simbolo in `giornale.csv`, lo stato in `stato.json` e `STATO_DEMO2.md`.

```
python3 -m stock.demo2.esegui --prova   # calcola e stampa cosa farebbe: nessun ordine, nessun file scritto
python3 -m stock.demo2.esegui           # il giro vero (solo dopo il revisore e l'ok del proprietario)
python3 -m pytest stock/demo2 -q        # test senza rete
```

## Sicurezza (costanti in cima a `esegui.py`; revisione `stock/revisioni/2026-12-17-secondo-demo.md`)
* Solo `https://paper-api.alpaca.markets` (e `data.alpaca.markets` per il prezzo): ogni altro indirizzo, in particolare `api.alpaca.markets`
  dei soldi veri, è rifiutato; nessun rimando seguito. Nessuna chiave nel codice: le aggiunge il proxy dell'ambiente.
* **Rifiuto del giro** (nessun ordine, nessun file scritto, uscita 2): conto diverso da quello del primo giro (impronta = hash del numero di
  conto, mai il numero in chiaro, in `stato.json`); al primo giro SPY o IEF già nel conto, o ordini aperti; conto sotto i 50.000 $; `stato.json` mancante ma giornale con
  righe o ordini `demo2-*` passati; posizione corta o illeggibile (una posizione frazionaria va bene: dal 18/12 le quote sono frazionarie).
* **Nessun ordine quel giorno, per tutte** (scritto nel giornale e stampato a schermo con tutte le note): mercato chiuso; fuori da 5-30 minuti
  alla chiusura; prezzo più vecchio di 10 minuti; giro già fatto; ordine aperto su SPY o IEF; id del giorno e del simbolo
  (`demo2-AAAA-MM-GG-SPY`, `...-IEF`) già usato; un ordine «in volo» non chiuso; il file **`stock/demo2/FERMO`** presente (interruttore
  manuale); una fonte che nessuna strategia dichiara. I controlli del conto, dell'orologio, delle posizioni e dell'interruttore restano per tutti.
* **Una fonte giù ferma solo le strategie che la usano** (revisione del 18/12, Medio 2; prima fermava tutte e cinque e le uscite a calendario
  slittavano di un giorno). Quel giorno la strategia ferma tiene le sue quote e non ordina (nel giornale: `50=1 ferma`), tranne la vendita
  della parte oltre 2 volte il suo valore, che passa anche quando sono ferme tutte le strategie del simbolo; le altre vanno
  avanti con il loro ordine. Lo stesso per un calcolo fallito di una strategia e per la 50 senza il segnale del giorno prima. Se sono ferme
  tutte le strategie di un simbolo (per esempio la 88 sull'IEF), su quel simbolo nessun ordine (tranne quella vendita). L'attesa normale del dato FRED della 56 non
  ferma nemmeno la 56 (tiene il peso di prima).

  | strategia | fonti (`FONTI` in `esegui.py`) |
  |---|---|
  | 20-vigilia | nessuna: solo il calendario (SPY di Yahoo se c'è, altrimenti il calendario pubblicato `FESTIVI`) |
  | 50-VIX9D | VIX9D e VIX del Cboe (calendario come la 20) |
  | 56-incertezza | indice dell'incertezza di FRED e VIX di Yahoo (calendario come la 20) |
  | 88-IEF-fine-mese | SPY di Yahoo (calendario; serve la chiusura di ieri) |
  | 96-volatilità | SPY di Yahoo (segnale; serve la chiusura di ieri) |

  L'IEF di Yahoo serve solo alla misura del giornale e non ferma niente.
* **Subito prima dell'ordine** si rileggono orologio, posizione e interruttore: se la finestra è scaduta durante lo scarico dei dati, niente.
* **Ordine in volo**: prima di mandarlo si salva su disco (`in_volo` in `stato.json`); al giro dopo si cerca con l'id del cliente e si chiude
  (parti e riga del giornale). Giornale, stato e `STATO_DEMO2.md` si scrivono con file temporaneo e rinomina, prima il giornale e poi lo stato.
* Simboli in una lista chiusa (`SIMBOLI = ("SPY", "IEF", "BOXX")`): ogni altro simbolo è rifiutato prima di qualsiasi chiamata.
* Niente corti; leva al massimo 2 sul valore di ogni parte (`LEVA`, e `LEVA_MASSIMA` = 2 anche se qualcuno alzasse `LEVA`: di notte Alpaca
  non dà di più); gli acquisti dei due simboli insieme al massimo il 99,5% del **potere d'acquisto della notte** di Alpaca
  (`regt_buying_power`, 2 × patrimonio − posizioni), o del contante se Alpaca non lo dà; una vendita non supera mai la posizione (la vendita
  di tutto usa la quantità esatta del conto); valore di un ordine ≤ 110% del conto.

## Dove gira
**Dal 23 dicembre 2026 sulla macchina** (`stock/demo2/macchina/`, guida in `INSTALLARE.md`): `trading-stock-demo2.timer`, 15:33 e 15:43 di New York nei giorni di
borsa, 12:33 e 12:43 nei giorni corti. Stato, giornale e `STATO_DEMO2.md` vivono in `/var/lib/trading-stock-demo2/`; quelli in questa cartella sono fermi al giro
del 22 dicembre, quello consegnato alla macchina. Il giro dentro la sessione (`giro.sh`) è spento e bloccato dal file `stock/demo2/FERMO`: non toglierlo.
Per fermare gli ordini: `sudo touch /var/lib/trading-stock-demo2/FERMO`. Un cambio di questo codice arriva sulla macchina solo rilanciando l'installatore.

## Letture scelte (da confermare)
* **Capitale** (18/12): al primo giro (non in `--prova`) ogni strategia riceve una parte fissa di **10.000 $** in contanti (`CAPITALE_PARTE`),
  salvata in `stato.json`; il resto del conto non si usa (dal 21/12 copre la leva 2). Poi ogni parte è un conto virtuale (contanti, anche sotto zero a leva 2, + quote frazionarie del suo simbolo) che
  segue solo i suoi ordini: dopo ogni giro le quote volute delle parti di un simbolo si scalano perché la somma sia la posizione vera, e la
  differenza si paga al prezzo eseguito. Una parte investe al massimo 2 volte il suo valore (10.000 $ più il suo guadagno, meno le sue perdite e gli interessi). I
  dividendi entrano nel conto vero ma non nelle parti (e i contanti delle parti non prendono interessi): a leva 2 una parte sempre nello SPY
  misura circa 2,4 punti l'anno meno del modello (stima della revisione del 21/12, Medio 3). **Corretto il 2/1/2027**: il conto demo di Alpaca non paga le cedole, quindi non le ha nemmeno il conto intero.
* **Partenza**: come il paper, dal **18/12/2026** (prima di quel giorno tutte a zero): la 20 compra alle 15:40 del 18/12 (finestra di Natale,
  sotto); la 50 alla chiusura del 18/12 usa il segnale del 17/12; la 56 alla prima decisione (venerdì 18/12); la 88 alla prima finestra (entrata alla chiusura del 28/12, uscita alla chiusura del 31/12);
  la 96 alla prima decisione (chiusura del 18/12), eseguita il 21/12.
* **20** (correzione del 18/12, revisione `stock/revisioni/2026-12-18-regole-paper-demo.md`, Alto 1): le finestre sono quelle di
  `linea_20` del paper, contate su un calendario che parte dal 2/11/2026 (solo date): come la regola, **Natale tenuta (17/12/2026 →
  4/1/2027), Capodanno saltata** (23/12 → 8/1, si sovrappone), poi 8/1 → 25/1/2027. Peso 1 se entrata ≤ oggi < uscita. **Differenza di un
  giorno sull'entrata**: la regola entra alla chiusura del 17/12, prima della partenza; il demo entra alla prima chiusura possibile, alle
  **15:40 del 18/12**, ed esce alle **15:40 del 4/1/2027**, il giorno dell'uscita della regola. Prima della correzione il demo teneva
  Capodanno (23/12 → 8/1), una finestra che la regola non tiene mai. L'8/1 non c'è più un'uscita che coincide con un'entrata: il demo
  compra quel giorno. (Il testo di prima diceva che lì la prova «vende e ricompra»: non era vero, il motore della prova paga solo la
  differenza di quote, `prova_018/fabbrica.py`.)
* **50**: peso = segnale della chiusura del giorno di borsa prima. Se il Cboe non l'ha ancora pubblicato, tiene il peso di prima e lo scrive.
* **56**: la decisione del venerdì usa il dato fino al giovedì, che FRED di solito pubblica **dopo** la chiusura del venerdì. Il demo tiene
  il peso di prima e lo scrive; al primo giro in cui il dato c'è, prende la decisione (lo stesso peso del paper) e la esegue a quella chiusura,
  cioè di solito **lunedì o martedì invece che venerdì**. Una decisione presa non cambia più (`decisioni_56` in `stato.json`).
* **88**: finestre di `P88.finestre` (variante 3) sul calendario pubblicato: IEF comprato alle 15:40 di T−3 (3 giorni di borsa prima
  dell'ultimo del mese) e venduto alle 15:40 di T0 (l'ultimo); la prova compra e vende all'asta di chiusura di quei giorni.
* **96**: la prova decide l'ultimo giorno di borsa del mese dopo la chiusura e ordina all'**apertura** del giorno dopo; qui l'ordine va alle
  **15:40 del primo giorno di borsa del mese nuovo** (per la prima decisione del 18/12: il 21/12). Differenza: il demo resta col peso vecchio
  per quasi tutto quel giorno (dall'apertura alle 15:40), la prova no.
* Un giro bloccato (mercato chiuso, fuori orario) scrive la riga nel giornale ma non cambia pesi, decisioni né parti.

## Limiti
* L'ordine parte alle 15:40 a mercato, **non all'asta di chiusura** delle prove: il prezzo è diverso. La differenza si misura nel giornale
  (`chiusura_del_giorno` e `scarto_pb_su_chiusura`, in punti base, positivo = costo), riempite al giro dopo con la chiusura di Yahoo.
* Il peso della 56 arriva in ritardo rispetto al paper, quello della 96 di quasi un giorno (vedi sopra); il paper resta il confronto.
* **La 13 non è sul demo** (resta nel paper a tavolino): sul demo di Alpaca i prezzi delle aste sono simulati e gli ordini alla chiusura
  («cls») scadono senza esecuzione (`stock/STATO.md`, 14/12); e la 13 avrebbe bisogno anche di un giro all'apertura, cioè nell'orario in cui le
  routine del cloud partono in ritardo (le mattine di New York sono le ore più cariche). Il demo non misurerebbe la strategia provata.
* Prezzi ed esecuzioni del demo di Alpaca sono simulati: non misurano il costo vero di un conto con soldi veri.
* Il calendario delle feste (`FESTIVI` nel paper) finisce il 31/12/2027: il programma si ferma 45 giorni prima.
