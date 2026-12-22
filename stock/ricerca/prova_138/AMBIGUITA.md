# Prova 138: ambiguità chiuse prima del calcolo (22 dicembre 2026)

Scritte prima di scaricare i prezzi e di calcolare qualunque rendimento. Nessuna ferma la prova: sono chiuse con la lettura letterale o prudente.

## Universo delle quotazioni nuove
1. **Simboli**: unione dei titoli di Alpaca (attivi e non), della tabella DoltHub e dei simboli delle operazioni societarie (file già scaricati dalla prova 131, solo letti). Barre giornaliere «sip» dal 4/1/2016, `asof` di oggi (Alpaca segue i cambi di nome).
2. **Società ordinaria**: fuori per nome ETF, ETN, fondi, fondi chiusi, unità, warrant, diritti, privilegiate, obbligazioni, società veicolo (SPAC: «Acquisition Corp» e simili), e i titoli che Alpaca dà su ARCA o BATS. ADR, società immobiliari quotate e società in accomandita restano.
3. **Stesso simbolo, due società**: un buco di oltre 60 sedute divide la serie in due pezzi; ogni pezzo è una società diversa. Il debutto è la prima barra con volume sopra zero del pezzo, dopo il 1/7/2016.
4. **Doppioni** (stesso titolo sotto due simboli): se oltre metà delle sedute (stessa chiusura e stesso volume non rettificati) è già in una serie più lunga, la serie più corta si toglie.
5. **Cambi di simbolo, scissioni, fusioni**: fuori se entro 15 giorni di calendario dalla prima barra il simbolo è il nuovo simbolo di un cambio di nome, la società nata da uno scorporo, o la società che compra in una fusione con azioni.
6. **SPAC non riconosciute dal nome** (dopo la fusione il nome è quello nuovo): fuori se nelle prime 40 sedute tutte le chiusure non rettificate stanno fra 9 e 11,5 $ e la deviazione dei rendimenti giornalieri è sotto il 2%.
7. **Passaggi da altri mercati** (dal mercato fuori borsa, o titoli esteri già quotati altrove): una quotazione vera ha il primo giorno molto scambiato. Fuori se il volume del primo giorno è sotto 3 volte la mediana dei volumi delle sedute 2-21. Si sa molto prima del giorno del segnale.
8. **Controllo a mano dei 50 casi** (seme 138, fra le società che passano i filtri e danno almeno un evento): si guarda nome, prime barre e la prima data di scambio di Yahoo quando c'è. Serve almeno l'80% di quotazioni vere, altrimenti la prova si ferma. I filtri non si ritoccano dopo aver visto rendimenti.

## Segnale ed esecuzione
9. **E** = primo giorno di borsa uguale o successivo al debutto + 180 giorni di calendario. «E-5» e «E+10» sono sedute; gli ordini sono alle chiusure.
10. **Giorno del segnale** = la seduta prima dell'entrata. Prezzo non rettificato di quel giorno almeno 5 $; mediana di chiusura × volume (non rettificati) sulle ultime 63 sedute fino a quel giorno (meno, se la società ne ha meno; almeno 20) almeno 5 milioni di $.
11. **V4**: chiusura rettificata del giorno del segnale sopra la chiusura rettificata del primo giorno.
12. **Più segnali che posti**: nello stesso giorno entra prima chi ha il controvalore mediano più alto.
13. **Taglia**: 5% del conto (valore alla chiusura d'entrata) venduto allo scoperto e 5% di IWM comprato; quantità fisse fino all'uscita. Al massimo 20 eventi insieme.
14. **Tetto di 2 volte**: un evento nuovo entra solo se dopo l'entrata lunghi più corti restano entro 2 volte il conto. In V5 e V6, con lo SPY al 100%, ci stanno quindi al massimo circa 10 eventi insieme. Se i movimenti portano la somma oltre 2, le posizioni degli eventi si riducono in proporzione alla chiusura.
15. **SPY in V5 e V6**: tenuto al 100% del conto, riportato al 100% ogni giorno senza costo (lo scarto giornaliero è trascurabile); costo pagato all'acquisto iniziale.
16. **Titolo che sparisce** mentre è venduto: coperto all'ultima chiusura che c'è.
17. **Uscita oltre il 31/12/2024**: l'evento non si apre nello sviluppo.
18. **Prezzi**: rendimenti dalle barre `adjustment=all` (frazionamenti e dividendi: chi è corto li paga); prezzo per i filtri dalle barre non rettificate. Barre a volume zero tolte.
19. **Errori di rettifica**: nelle finestre dei titoli venduti, ogni giorno con movimento oltre il 30% o con rettificato e non rettificato diversi di oltre il 2% si confronta con Yahoo, se Yahoo ha lo stesso titolo (90% dei giorni entro il 2%): se differiscono di oltre 10 punti si usa il movimento di Yahoo (regola della prova 136). Ogni caso va nell'elenco degli errori.

## Conto e costi
20. Costo per lato 0,02% su IWM, SPY e sulle 100 azioni più scambiate del mese prima (fra tutte le società), 0,05% sulle altre; tassa SEC 20,60 $ per milione venduto.
21. Prestito titoli 3% l'anno (10% e 30% accanto) sul valore del corto, giorni di calendario su 360.
22. Contanti: il conto meno i lunghi rende il tasso dei buoni del Tesoro a 3 mesi; il ricavato dei corti non rende e non riduce il debito. Debito (lunghi oltre il conto) 6,75% su 360. Accanto, solo informazione, il debito compensato dal ricavato.
23. Margine ogni giorno con le regole di `stock/README.md` sul prezzo non rettificato; sotto il minimo si chiudono tutte le posizioni degli eventi a quella chiusura. Il conto non va sotto zero.

## Giudizio e controlli
24. Serie giudicata dal 3/1/2017 al 31/12/2024 per tutte le varianti; SPY con dividendi sugli stessi giorni.
25. **Controllo a caso**: per ogni società degli eventi un giorno finto scelto fra il 60° e il 400° giorno di calendario dal debutto, escluso E ± 30 giorni di calendario; stessa finestra, stessi filtri e stesso conto di V1. 1.000 giri, seme 138. Si riporta dove cade V1 (rendimento annuo e Sharpe oltre i contanti).
26. **Accanto, dichiarati ora** (non sono varianti): prestito 10% e 30%; debito compensato; senza il filtro del punto 7; solo i titoli oggi prestabili (segno di Alpaca di oggi: è guardare avanti, solo informazione).
27. **Periodo chiuso**: si apre solo se V1 sul 2017-2024 rende più dello SPY con una discesa non peggiore. Altrimenti resta chiuso.

## Aggiunte durante il controllo dei dati (ancora prima di ogni rendimento)
28. **Errore nel filtro sui nomi**: il primo scarico toglieva società vere (UiPath per «iPath», American Vanguard per «Vanguard», Daily Journal, le
    ADR il cui nome dice «representing the right», i nomi con «Capital Trust»). Corretto; i simboli mancanti si scaricano con `completa.py`.
29. **Elenco di Alpaca incompleto** (trappola 47): si cercano anche tutti i simboli di 1-4 lettere fuori dagli elenchi (barre mensili 2016-2024); si
    aggiungono quelli con almeno un mese da 50 milioni di $ scambiati e un pezzo di serie nuovo. Senza nome: non si può sapere se sono fondi (li
    vedono il filtro 7 e il controllo a mano). I simboli di 5 lettere fuori elenco restano non cercati.
30. **Primo controllo dei 50 casi** (universo prima del completamento): 42 quotazioni vere, 8 no (APY, BPR, CARS, CHRD, DO, LILAK, XOG, FUBO:
    scorpori e ritorni in borsa non riconosciuti), cioè 84%. Si ripete sull'universo completo. I filtri non si cambiano.
31. **Controllo dei 50 casi sull'universo completo** (stesso seme): quotazioni vere 40, no 10 (APY, BPR, DO, FYBR, LEV, LIN, LKSD, MFGP, NVEI, PRSP:
    scorpori, ritorni dal fallimento, fusione SPAC, nuova capogruppo, già quotate altrove). 80%: passa, ma esattamente al limite. Il completamento aveva
    riammesso per errore delle azioni privilegiate: tolte al caricamento (nessun evento né caso del campione cambia).
