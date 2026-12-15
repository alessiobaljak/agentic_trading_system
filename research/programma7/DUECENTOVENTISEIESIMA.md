# Prova 226: i gettoni che entrano nei portafogli di Binance, a settimana, fra le monete (Etherscan)

Regole di strategy-scout del 15 dicembre 2026 (giro delle 08:17), scritte prima di ogni calcolo; numero confermato e committate dalla sessione principale lo stesso giorno (bozza in `bozze/regole_afflusso_gettoni_borsa_2026-12-15.md`). **Aspetta la chiave** del servizio (iscrizione del proprietario).

Regole scritte il 15 dicembre 2026 da strategy-scout, **prima di ogni calcolo e prima di avere la chiave**. Idea 154 allargata (la 164 non è stata eseguita per mancanza del dato). Da
committare e numerare dalla sessione principale. Nessun risultato guardato.

## Perché (chi perde dall'altra parte)
Chi porta una moneta dal proprio portafoglio alla borsa lo fa quasi sempre per **venderla** (o darla in garanzia). La vendita arriva sul mercato dopo ore o giorni; chi compra il perpetuo senza guardare
la catena prende il prezzo prima dell'urto e paga la differenza. Al contrario, i prelievi netti dalla borsa (monete portate via per tenerle) tolgono offerta. Studio: arXiv 2411.06327 (titolo e autori non letti:
solo il riassunto dai risultati di ricerca del 15 dicembre 2026): l'afflusso netto di Ether verso le borse **prevede rendimenti più bassi dell'Ether**; per il Bitcoin non è significativo. Un altro studio, arXiv 2405.15716
(pannello settimanale di monete con segnali sulla catena, sociali e di mercato; il riassunto non dice cosa regge), avverte che cinque anni di dati sono pochi. Video (solo idea, non prova): «Exchange Inflow Mean MA7
(a.k.a. Buy-the-dip indicator)» (youtube.com/watch?v=vT-HstVVSAU) e «The Actual Best indicator on Binance (netflow)?» (youtube.com/watch?v=laf9UzWISpY): autori e date non letti, nessuna regola con soglie. Contro: gli
studi sono su una sola moneta nel tempo, non fra monete; sulle monete fra loro lo stesso tipo di segnale (stablecoin, prove 44 e 100) non ha retto. Nessuna prova nostra ha usato i movimenti sulla catena delle monete.

## Il dato (serie che serve, limiti noti)
* Interfaccia pubblica: Etherscan V2, `https://api.etherscan.io/v2/api?chainid=1&module=account&action=tokentx&contractaddress=<gettone>&address=<portafoglio>&startblock=…&endblock=…&page=…&offset=10000&sort=asc&apikey=<chiave>`
  (documentazione `https://docs.etherscan.io`). Limiti del piano gratuito, verificati il 15 dicembre sulla pagina `docs.etherscan.io/resources/rate-limits`: **3 chiamate al secondo, 100.000 al giorno**, solo «alcune catene»
  (Ethereum, chainid 1, da controllare alla prima chiamata: nel 2025 altre catene sono passate a pagamento); gli endpoint PRO non ci sono. Una risposta dà al massimo 10.000 righe (pagina per offset ≤ 10.000 righe): si
  scorre per **finestre di blocchi**. Storia: dal 2015, quindi il periodo di sviluppo c'è tutto.
* Portafogli: i portafogli caldi pubblici di Binance sulla pagina delle etichette (`etherscan.io/accounts/label/binance`). Elenco **a memoria, da controllare uno per uno sulla pagina**, da scrivere nel risultato **prima di vedere i
  rendimenti**: Binance 14 `0x28C6c06298d514Db089934071355E5743bf21d60`, 15 `0x21a31Ee1afC51d94C2eFcCAa2092aD1028285549`, 16 `0xDFd5293D8e347dFe59E90eFd55b2956a1343963d`, 18 `0x9696f59E4d72E237BE84fFD425DCaD154Bf96976`, 8 `0xF977814e90dA44bFA03b6295A0616a897441aceC`.
  I trasferimenti **fra** portafogli dell'elenco (e verso i portafogli freddi della stessa etichetta) non contano: contano solo le controparti fuori dall'elenco.
* Mappa moneta → contratto su Ethereum: l'elenco di CoinGecko con le piattaforme (`https://api.coingecko.com/api/v3/coins/list?include_platform=true`, senza chiave) per le monete che hanno un perpetuo su Binance; una moneta
  senza contratto su Ethereum non c'è (Bitcoin, Solana, XRP, BNB, Dogecoin… non ci sono: l'universo è **solo i gettoni su Ethereum**, di solito 35-55 monete dei perpetui). Se un contratto ha cambiato indirizzo (migrazioni), la moneta
  è tolta e scritta.
* Costo in chiamate: circa 50 gettoni × 4 anni × alcune decine di finestre per gettone: sotto 20.000 chiamate, dentro il limite di un giorno.

## Universo e segnale
* Ogni lunedì, le monete con perpetuo su Binance **e** contratto su Ethereum, tra le 150 con più volume della settimana prima; la settimana vale solo con **almeno 30 monete**.
* Per la moneta *i* e la settimana *w* (da lunedì 00:00 a domenica 24:00 UTC): `f(i,w) = (afflusso − deflusso) ai portafogli dell'elenco, in unità del gettone × il prezzo di chiusura del perpetuo di Binance di domenica
  / il volume in dollari della settimana sul perpetuo`. **Alto = monete portate in borsa (da vendere)**.
* Esecuzione: lunedì 00:00 UTC con ordini a limite come F5 (banda 20/40, stesso codice di F5 per l'ingresso e l'uscita), costi 0,02% a limite per lato, scarto 0,01% su BTC, ETH, SOL e 0,02% sulle altre, funding vero.

## Le 3 varianti fisse
* **A, fra le monete**: short il 20% con *f* più alto, long il 20% con *f* più basso, pesi uguali, una settimana, esposizione per lato 100%, `f` su 7 giorni.
* **B, più corto**: come A con `f` sugli ultimi **3 giorni** (venerdì-domenica) invece di 7 (la vendita arriva presto dopo il deposito).
* **C, solo acquisto**: long il 20% con *f* più basso (prelievi netti), pesi uguali, 100% del capitale, una settimana; confrontato con la media uguale di tutte le monete dell'universo, stessa settimana. Guadagna anche quando il mercato sale.
Una famiglia (stesso dato).

## Cancello 0 contro F5 e G1
Ogni lunedì: quota **sullo stesso lato** con F5 (a caso circa 20%; qui l'universo è più piccolo, si scrive anche la quota attesa a caso calcolata con le liste mescolate) e correlazione per rango fra *f* e il punteggio di F5. **Si ferma**
se la quota sullo stesso lato supera 35% o |correlazione media| supera 0,30 (negativa sotto −0,30: «è il contrario di F5»). Per C anche la correlazione dei rendimenti settimanali con F5.

## Il periodo
Sviluppo: dal 4 gennaio 2021 (o dalla prima settimana con 30 monete) al **31 dicembre 2024**. Dal 1° gennaio 2025 **chiuso** (`research/VAULT.md`), si apre una volta sola per una prova che ha passato esame e revisione.

## Condizione «promettente» (scritta ora; tutte devono valere, sullo sviluppo)
1. Netto dopo i costi positivo, **ogni anno positivo**, t robusto 3, **Sharpe corretto 0,80** (V simmetrica, settimane efficaci; `asticella.esame(...)["candidate"][nome]["in_vigore"]`), 1 famiglia nuova nel conto.
2. **Almeno 150 settimane utili** nello sviluppo (su 208); sotto: inconcludente.
3. Prima dei costi, rendimento medio a settimana almeno 0,10% (A, B); le spese sono 4-5% l'anno, sotto non c'è margine.
4. Per C: **meglio della media uguale dell'universo** (differenza positiva con t robusto 2) e rendimento assoluto positivo ogni anno.
5. **Senza le 10 settimane migliori** ancora positivo; il lato short di A da solo e il lato long da solo si scrivono (se tutto sta nello short: detto, e va letto con le settimane di rialzo).
6. Regola delle compagne (come 225, punto 5) come strada alternativa; cancello 0 passato.
Il giudizio spetta a backtest-auditor; nessuna variante nuova dopo i risultati.

## Cosa si consegna
`RISULTATI_<numero>.md`, codice, elenco finale dei portafogli e dei contratti, serie di afflusso per moneta in una cartella accanto, ogni variante in `research/trials/`. Atteso (stima mia, USDT l'anno su 1.000 / probabilità / atteso):
A e B +150 / 0,04 / circa 6 (universo ristretto ai gettoni su Ethereum); C +100 / 0,04 / circa 4. **Idea 154 (monete che arrivano alla borsa prima della quotazione)** non scritta: i perpetui nuovi su Binance sono 2-3 al mese contro circa 30 un anno
fa, i gettoni su Ethereum fra loro un terzo, e sono casi pochi; si può leggere nel dato di questa prova come descrizione, senza giudizio.
