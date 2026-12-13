# Prova 33: le coppie di azioni (regole scritte prima del calcolo, 13 dicembre 2026)

## Perché
Idea da **video e da studio**. Video trovati il 13 dicembre 2026 (`stock/fonti/video_youtube.md`): «I Backtested a Pairs Trading Strategy… Does It Actually
Work?» (`youtube.com/watch?v=qOsjfj5z_58`, prova su coppie dell'S&P 500 con la cointegrazione) e «Backtest a Pairs Trading Strategy in Python (2025 Tutorial)»
(`watch?v=qUMW9LEv4Qw`). Lo studio dietro: Gatev, Goetzmann e Rouwenhorst 2006, «Pairs Trading: Performance of a Relative-Value Arbitrage Rule», Review of
Financial Studies 19(3): comprare l'azione che è scesa e vendere la gemella che è salita; circa 11% l'anno lordo 1962-2002 (dichiarato dagli autori). Poi
Do e Faff 2010, «Does Simple Pairs Trading Still Work?», Financial Analysts Journal 66(4): il guadagno cala molto dopo il 2002 e i costi lo cancellano quasi tutto;
Krauss 2017, «Statistical arbitrage pairs trading strategies: review and outlook», Journal of Economic Surveys 31(2); Vidyamurthy 2004 (libro, «Pairs Trading:
Quantitative Methods and Analysis»). Perché si prova lo stesso: nessuna prova del registro usa coppie (cercato per «coppie», Gatev, cointegrazione: zero righe); i dati sono
già in casa; la strategia è **neutra al mercato** per costruzione, quindi non ha bisogno di battere lo SPY a forza di rischio; e una parte della letteratura recente
(Chen, Chen, Chen e Li 2019, Management Science, coppie per correlazione) riporta guadagni anche dopo il 2002 su titoli grandi. Chi perde dall'altra parte: chi
spinge un'azione lontano dalla sua gemella per una vendita forzata, e chi la rivende a prezzo sbagliato; il guadagno è il prezzo della liquidità che si offre.
Probabilità bassa: il guadagno pubblicato è già eroso; si prova perché i dati e i costi sono quelli nostri.

## Dati
`dati/giornalieri_universo_500.csv.gz` (500 più scambiate per mese, barre giornaliere 2016-2024; già in casa), prezzi aggiustati come le prove 18-31; settore:
`dati/sec_sic.csv` (due cifre del codice SIC, come nella prova 29). Nessun dato nuovo da scaricare.

## Segnali (tutti con dati fino alla chiusura del giorno t)
Ogni mese (primo giorno di borsa) parte un **gruppo** di coppie scelte con i F giorni di borsa precedenti; il gruppo vive 126 giorni (sei gruppi sovrapposti,
ognuno con 1/6 del capitale, come Gatev e altri). Titoli ammessi: quelli dell'universo del mese, con tutti i F prezzi presenti, prezzo non aggiustato almeno 5 $.
* **A distanza**: prezzi normalizzati (partono da 1 all'inizio della formazione); per ogni coppia la somma dei quadrati delle differenze; si tengono le
  P coppie con somma minore (filtro «stesso settore»: solo coppie dello stesso codice SIC a due cifre). Deviazione standard della differenza nella formazione = σ.
  Apertura alla chiusura di t se |differenza| > K·σ **e** il segnale era assente il giorno prima; ordine alla **chiusura di t+1** (convenzione della prova 28):
  comprata la gamba bassa, venduta l'alta, importi uguali. Chiusura quando la differenza torna a zero (incrocio), o alla fine dei 126 giorni; **chiusura forzata**
  anche a −3σ per perdita (non cambiare, scritta ora). Dopo la chiusura la coppia non si riapre nello stesso gruppo più di una volta (come GGR).
* **B residuo**: regressione dei logaritmi dei prezzi (A su B) nella formazione di 252 giorni; test di Dickey-Fuller aumentato sul residuo; si tengono le coppie con
  p < 0,05 e le P con p minore; σ = deviazione standard del residuo nella formazione; apertura a K·σ, chiusura a 0,5σ dallo zero o a 126 giorni, chiusura forzata a 3σ.
  La regressione non si rifà dopo l'apertura.
* Capitale: ogni gruppo ha 1/6 del capitale, ogni coppia aperta pesa 1/P del gruppo per lato (lordo del gruppo al massimo 100%); capitale a vuoto fermo.

## Costi
Come la prova 18: 0,02% per lato sulle 100 più scambiate in dollari, 0,05% sulle altre; tassa SEC sulle vendite; prestito del 3% l'anno sulla gamba venduta;
se `prova_030/risultati/costi_per_fascia.csv` esiste prima del calcolo, **seconda lettura** con i costi misurati (l'esame resta quello con i costi della 18).
Il costo delle coppie è alto (quattro operazioni per coppia): si **conta** il numero di operazioni all'anno e si scrive.

## Le varianti (`griglia.py`)
A distanza: F ∈ {126, 252} × P ∈ {20, 50} × K ∈ {1,5; 2,0} × filtro {tutte, stesso settore} = **16**. B residuo: P ∈ {20, 50} × K ∈ {1,5; 2,0} = **4**.
Totale **20 varianti** in 2 famiglie. Nessun'altra scelta (né altre scadenze né altre uscite), tutte registrate anche se falliscono.

## Periodo
Barre dal 4 gennaio 2016; il primo gruppo ha bisogno di F giorni, quindi tutte le varianti si giudicano dal **2 gennaio 2017** (primo gruppo con F = 252) al
31 dicembre 2024, anche quelle con F = 126 (per confrontarle). Il 2025-2026 non si guarda.

## L'esame
Come la prova 18: `prova_001/esame.py` (battere lo SPY con probabilità 0,80; una strategia neutra al mercato batte lo SPY solo se il rendimento in eccesso è netto)
con lo sconto **N = 20** in 2 famiglie (dispersione V delle 20), ogni anno positivo, t robusto almeno 3, beta fra −0,3 e +0,3. Accanto: operazioni all'anno, durata mediana, quota
di coppie chiuse per incrocio, per stop e per scadenza; Sharpe senza costi. Candidate → backtest-auditor → periodo chiuso, una volta sola (`stock/VAULT.md`).

## Cosa si consegna
`griglia.py`, `prova.py` (con un test sul gruppo di coppie: nessun dato oltre t), `RISULTATI.md` con la tabella delle 20 varianti per Sharpe netto, le candidate, la distribuzione degli Sharpe.
