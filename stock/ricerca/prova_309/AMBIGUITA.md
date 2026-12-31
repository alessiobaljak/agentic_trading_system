# Prova 309: letture scelte e dove sta ogni costo

Scritte il 31 dicembre 2026 alle 19:52 (ora universale), prima di ogni rendimento. Lette solo le regole, `README.md`, `VAULT.md`, `INCARICHI.md` e codice.

## Letture delle regole
1. **Comunicati**: moduli 8-K e 8-K/A con «2.06» fra le voci, accettati prima del 1 gennaio 2025 a New York; anche le correzioni «/A» sono un segnale. L'ora nel file della SEC è trattata come ora universale (controllo: quasi nessun comunicato nelle ore di chiusura della SEC) e portata a New York.
2. **Comunicati di prova della SEC**: circa 700 comunicati del 2018-2019 sono prove interne (società dal numero 1068125 al 1068128, «PRODUCTION DATA IN QA»). Non hanno azioni quotate, quindi cadono al filtro sui prezzi. Sono tolti anche per nome.
3. **Ingresso**: accettato prima delle 9:00 di un giorno di borsa, apertura di quel giorno; altrimenti apertura del giorno di borsa seguente. Se il titolo non ha scambi nel giorno d'ingresso il segnale si salta.
4. **Uscita**: chiusura della 126esima seduta dopo quella d'ingresso. Se quel giorno il titolo non ha scambi: ultima chiusura nota. Titolo la cui serie finisce prima (uscita dalla borsa, o cambio di simbolo che apre un'altra serie): ricomprato il giorno dell'ultima barra, a quella chiusura. Il 31 dicembre 2024 le posizioni aperte si chiudono.
5. **Società, serie di prezzi**: `legame_tutte.parquet` al giorno prima dell'ingresso; con più classi di azioni, quella con più scambi.
6. **Fondi e società veicolo**: esclusi per nome di Alpaca (fondi, certificati esteri, privilegiate, diritti, buoni, società veicolo) e per codice di settore 6770 (quello di oggi della SEC, l'unico disponibile). Le quote di società in accomandita quotate («Common Units») restano.
7. **Filtri di prezzo e scambi**: chiusura grezza del giorno prima almeno 5 $; mediana delle ultime 20 sedute (giorno senza scambi = 0) almeno 1 milione di dollari, fino al giorno prima.
8. **Evento** (soglia dei 200): comunicato che passa universo e filtri, contato una volta per società e giorno d'ingresso, prima dei limiti di posto, quota intera e posizione già aperta.
9. **Quote**: 4,5% (V2: 2%) del conto alla chiusura del giorno prima, diviso l'apertura grezza, per difetto; IWM a frazioni per lo stesso valore venduto, comprato all'apertura e rivenduto con quella posizione, senza ribilanciare. Al massimo 20 posizioni in ogni versione.
10. **Tetto 200%**: comprati più venduti ai prezzi della chiusura prima (aperture del giorno ai prezzi d'ingresso) entro il 200% del conto.
11. **Voce 2.02 (V3)**: si guarda nello stesso comunicato; un «/A» è giudicato dalle sue voci.
12. **SPY della V2**: 100% del conto, comprato all'apertura della prima seduta del 2016 e riportato al 100% alla chiusura della prima seduta di ogni mese.
13. **Periodo**: dalla prima seduta del 2016 al 31 dicembre 2024; i primi ingressi possibili richiedono 20 sedute di prezzi.
14. **Segnale rimescolato**: stesse date di ingresso; per ogni evento vero una società a caso fra quelle che quel giorno passano universo e filtri, con la stessa prima cifra del settore e senza comunicati 2.06 nelle 252 sedute fino al giorno d'ingresso (nessuno sguardo al futuro); senza doppioni nello stesso giorno. Seme 309, 100 giri, solo V1.
15. **Prezzi**: barre a volume zero scartate, `rettifiche.correggi()`, IWM da `dati/yahoo_IWM.csv`, SPY da `dati/SPY.csv` (dividendi compresi).

## Dove sta ogni costo (tutti in `conto.py`)
| Costo | Dove |
|---|---|
| Commissione Alpaca | 0 |
| Tassa SEC 20,60 $ per milione, FINRA 0,000166 $ per azione (max 8,30), registro 0,000003 $ per azione, aste 0,0043 $ per azione per lato | `spese()`, ogni ordine |
| Scarto 0,02% (100 più scambiate, SPY, IWM) o 0,05% | `spese()` |
| Prestito 3% l'anno (su 360, giorni di calendario); accanto prestito zero | ciclo di `simula()` |
| Dividendi pagati e incassati | dentro i prezzi corretti |
| Debito 6,75% l'anno sui comprati oltre il 100% del conto, ricavato dei corti non compensato | `simula()` |
| Interessi sui contanti (conto meno comprati), niente sul ricavato dei corti | `simula()`, `contanti.py` |
| Margine e chiusura forzata | `simula()`, alla chiusura |
| Tetto 200% all'apertura | `simula()` |
| Adesioni volontarie 100 $ | non capita: le regole non aderiscono a nessuna operazione |
| Fuori seduta 0,10% | non capita: si opera solo alle aste |
| Titoli difficili da prestare (lotti di 100) | non si sa quali erano sul passato: vale il 3% per tutti (limite dichiarato) |
