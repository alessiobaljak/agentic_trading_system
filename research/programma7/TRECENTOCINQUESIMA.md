# Prova 305 (OA): ordini d'acquisto in attesa molto sotto il prezzo, per farsi vendere da chi è costretto

Regole scritte da strategy-scout il 27 dicembre 2026 (giro delle 08:17), rilette e corrette dalla sessione principale **prima di ogni calcolo della prova**. Idea 326.

**Da dichiarare**
* **Non è un'idea nuova** (lo scout non l'aveva trovata, la sessione principale sì): è la stessa rete d'acquisto delle idee I-016, J-009 e J-010 del programma 5, provata al minuto e a operazione. I-016 (12 monete grandi, 2020-2022 e 2023): con 6 scarti e 4 ore +1,69% a operazione
  (916), poi +0,60% nel 2023 (435, p 0,047); con 4 scarti +0,81% e +0,28% (p 0,044). J-010 (24 monete 2024-2025, poi 76 altre fino a settembre 2026): 6 scarti e 24 ore +2,58% e poi +1,04% (p 0,18), con la seconda metà del 2025 a −1,63%. Tutte **bocciate** dalle soglie di allora.
* **Che cosa è nuovo, ed è la sola domanda di questa prova**: il conto intero (ordini del 2%, tutto il mercato insieme) sulle 100 monete di ogni momento, comprese quelle poi rimosse, e il valore **accanto a F5**. I numeri a operazione sono in gran parte già visti e da soli non contano come conferma.
* Il 2025 e il 2026 sono già stati visti da questa famiglia: il periodo chiuso **non si apre** e non può confermare. Chi passa si conferma solo in avanti.
* **Numeri già visti**: la prova 4 (comprare **alla chiusura** dopo un crollo di 4 ore: con il crollo di mercato rimbalza, con la moneta che crolla da sola -2,0% a operazione), la 112 (+0,15%, p 0,33) e la 304 (+1,52% a evento). Qui cambia l'esecuzione:
  l'ordine è già nel libro e si compra **dentro** la caduta, al prezzo scelto prima, non alla chiusura dopo.
* Contati dallo scout solo gli eseguiti (nessun rendimento), 2021-2024, 100 monete di F5: con 5 scarti orari circa 13.400 in 800 giorni (2.100 / 3.500 / 4.700 / 3.200 per anno), con 8 circa 4.800 in 325 giorni. Il 73-81% arriva in ore con più di 20 eseguiti insieme (tutto il mercato).

## 1. Il perché
Chi ha leva e viene liquidato, o ha uno stop, vende a mercato a qualunque prezzo; in quei minuti chi offre liquidità si ritira (Nagel, "Evaporating Liquidity", RFS 2012: il guadagno di chi la offre sale nelle turbolenze; Brunnermeier e Pedersen, RFS 2009). Chi ha un ordine
già fermo molto sotto è pagato per comprare quando nessuno vuole. Il conto piccolo è favorito: il suo ordine si riempie intero anche su monete sottili, dove un grande non entra.
**Contro**: si compra proprio quando chi sa qualcosa vende (notizie, attacchi, rimozioni); le candele orarie non dicono la coda nel libro; gli eseguiti si ammassano nelle stesse ore, quindi i casi veri sono molti meno dei contati.

## 2. Dati e periodo
Solo sviluppo, 4 gennaio 2021 - 29 dicembre 2024: candele a 1 ora (`vault.ore_sviluppo`, minimo e chiusura), pannello (`vault.pannello_sviluppo`), funding vero. Universo: le 100 monete di F5 del giorno dell'ora t (`universo_del_giorno`, anche le rimosse poi).

## 3. Segnale ed esecuzione
* sigma(t-1) = scarto tipo dei rendimenti logaritmici orari nelle 720 ore fino a t-1 compresa (almeno 500). Griglia delle ore intera, buchi senza riempire.
* A inizio di ogni ora t, per ogni moneta senza posizione: ordine d'acquisto limite a `L = chiusura(t-1) * exp(-k * sigma(t-1))`, valido solo per l'ora t.
* **Eseguito** se `minimo(t) <= L * 0,999` (il prezzo deve passare sotto di 0,1%); prezzo pagato L, anche se l'ora apre sotto.
* Uscita a mercato alla chiusura dell'ora t+H. Nessuno stop, nessun obiettivo. Nuovo ordine sulla stessa moneta dall'ora t+H+1.
* Ogni ordine vale il **2% del conto** (valore del conto all'inizio dell'ora t): con 100 eseguiti insieme si arriva al 200%, senza dover decidere quali ordini annullare. Conto composto, valutato ogni ora alle chiusure.

## 4. Costi
Entrata: 0,02% (ordine limite), nessuno scarto. Uscita: 0,05% più scarto 0,01% su BTC, ETH e SOL e 0,02% sulle altre. Funding di ogni pagamento dall'inizio dell'ora t+1 all'uscita compresa. Se le candele finiscono prima di t+H, si esce all'ultima chiusura.

## 5. Varianti (3, nessuna scelta dopo)
| nome | k | H |
|---|---|---|
| OA-A | 5 | 4 ore |
| OA-B | 8 | 4 ore |
| OA-C | 5 | 24 ore |

## 6. Controlli (in quest'ordine)
* **Cancello 0**: almeno 40 giorni diversi con un eseguito e almeno 5 in tre anni su quattro; sotto, «inconcludente».
* **Ore a caso**: per ogni ora con almeno un eseguito si estrae un'ora dello stesso anno, la stessa per tutte le monete di quell'ora (così resta il loro legame); acquisto a mercato all'apertura, costi a mercato, uscita alla chiusura dopo H ore; una moneta senza candela si salta.
  1.000 estrazioni, seme 305. La media netta per operazione deve superare il 95° percentile.
* **Coda del libro**: rifare con eseguito solo se `minimo(t) <= L * 0,995`. La media netta per operazione resta sopra zero.
* **Scarto largo**: rifare con scarto 0,15% in uscita. La media netta resta sopra zero.
* Correlazioni settimanali con F5, F5 con la tendenza, Bitcoin, F5 + 20% Bitcoin (la quota di monete in comune non si usa).

## 7. Esame e lettura (settimane lunedì-domenica, conto orario chiuso a domenica)
1. **Da sola**: `asticella.esame(nuove, candidate)["candidate"][nome]["in_vigore"]`, 3 varianti nel conto, ogni anno positivo, t robusto da 3.
2. **Come compagna** (regola del 15 dicembre): 80% F5 + 20% variante, quota fissa, riportata ogni lunedì; base `risultati_duecentocinquantasettesima/base_F5.csv.gz`. Tutte: (a) Sharpe a 52 settimane almeno 0,10 sopra F5 da sola; (b) discesa più grande non più profonda;
   (c) anni negativi non più di F5; (d) Sharpe sopra F5 + 20% Bitcoin e discesa non più profonda; (e) guadagno di Sharpe sopra il 95° percentile di quello con le settimane della variante mescolate (200 giri, seme 305).
3. **Promettente** = controllo delle ore a caso, coda del libro e scarto largo passati, e poi il punto 1 o il punto 2. Dal revisore.

## 8. Si riporta (descrittivo, senza verdetto e da non adottare)
Per variante e anno: eseguiti, ore e giorni, media e mediana nette per operazione, quota in guadagno, composto, discesa oraria, esposizione massima e media, i 5 giorni migliori e peggiori e il risultato senza i 5 migliori; a parte gli eseguiti in ore con più di 20 eseguiti e gli altri;
lo stesso acquisto fatto a mercato alla chiusura dell'ora t (per vedere quanto vale l'ordine in attesa); F5 intera più la variante intera sopra (margine libero), con la discesa oraria; le settimane del Bitcoin sopra +5% e sotto -5%.

## 9. Se passa, prima del paper
Il bot non ha questo modo di operare (ordini limite rinnovati ogni ora, margine tenuto dagli ordini aperti, limiti di prezzo di Binance da controllare): ombra in avanti con la misura degli eseguiti veri, poi revisione del percorso degli ordini e ok del proprietario.

## 10. Consegna
`trecentocinquesima.py`, `RISULTATI_TRECENTOCINQUESIMA.md`, `risultati_trecentocinquesima/`, `research/trials/trecentocinquesima.csv`. A schermo al massimo 20 righe. Prima del calcolo la verifica di strategy-researcher chiude le ambiguità.

## Chiuso prima del calcolo (27 dicembre 2026; verifica in `verifica_trecentocinquesima.md`, 18 chiusure tutte accettate, nessun rendimento guardato)
* **Cancello 0 passato** da tutte (eseguiti / giorni): OA-A 13.299 / 801, OA-B 4.831 / 325, OA-C 11.384 / 766; almeno 53 giorni in ogni anno.
* **Conto**: il 2% si calcola sul valore alla chiusura di t-1; nessun limite di esposizione (dagli eseguiti: massimo 200%, mai più di 100 posizioni; OA-C sopra il 100% in 2.193 ore su 34.944). Discesa ufficiale alle chiusure orarie; accanto una pessimistica sui minimi.
* **Uscite**: a t+H; se manca la candela, l'ultima chiusura. Ordine solo se t+H sta entro il 29 dicembre 2024. Funding dall'inizio di t+1 fino all'uscita comprese. Scarto largo: 0,15% al posto di quello normale. Nessun filtro sulle candele.
* **Ore a caso**: uscita a t'+H, lo stesso orologio della variante; le ore con eseguiti non si escludono (lettura letterale).
* **F5 con la variante sopra** (solo descrittivo): discesa giornaliera, la serie base di F5 non è oraria. **Parità con I-016**: sugli eseguiti comuni, lordo orario a chiusura di t+4 contro lordo al minuto, solo descrittivo.
* **Compagna**: i soli cinque criteri (a)-(e), senza limite di correlazione. BNXUSDT: si tolgono le ore di prima del rilancio, che il caricatore orario legge ancora (nessun effetto sugli eseguiti).

## Il periodo chiuso, per richiesta del proprietario (sessione principale, 29 dicembre 2026, prima di ogni calcolo)
Il proprietario vuole vedere in dashboard anche il 2025 e il 2026 (apertura in `research/vault/aperture.json`). Le regole qui sopra non lo aprivano: è una sua eccezione, come per la prova 205.
* **Stesso codice della prova, senza cambiarlo**, su OA-B e OA-C (esecuzione, 2% a ordine, spese e funding della prova, un conto intero ciascuna), dal 30 dicembre 2024 al 27 dicembre 2026 (il giorno prima della partenza nel bot), con il capitale che riparte da 1. I dati che mancano si scaricano con i caricatori di sempre.
* **Criterio** (quello di base di `research/VAULT.md`, regola 3): netto positivo, Sharpe almeno la metà di quello dello sviluppo, discesa non oltre 1,5 volte. Nessun ritocco dopo i numeri.
* **Corretto alle 06:13 UTC, prima di avere i numeri** (il proprietario: «come hai potuto aprire in paper prima di aprire 2025 e 2026? Questo è un errore gravissimo di processo»): questa apertura andava fatta **prima** del paper e il criterio **decide**. Passa → la strategia resta nel paper. Non passa → è bocciata, e la sessione chiede al proprietario di toglierla dal paper. Va detto accanto che parenti della strategia avevano già visto quel periodo, quindi passare vale meno che per un'idea nuova.
* Uscite: file che cominciano con `vault_` in `risultati_trecentocinquesima/`, con i giorni (per la tabella dei mesi) e il confronto con F5 negli stessi giorni; i risultati in coda a `RISULTATI_TRECENTOCINQUESIMA.md`.
