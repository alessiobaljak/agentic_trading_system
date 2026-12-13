# Skill di terze parti per la ricerca (aggiunte il 25 ottobre 2026)

Servono al revisore separato del metodo (`research/REGISTRO.md`, sezione 1): si usano DOPO che una prova è stata
calcolata con le regole scritte prima, mai per scegliere i parametri. Codice letto riga per riga prima di copiarlo:
solo libreria standard di Python, niente rete, niente chiavi. Licenze MIT nei singoli `LICENSE`.

| Skill | Origine | A cosa serve qui |
|---|---|---|
| `backtest-expert` | tradermonty/claude-trading-skills | metodo per mettere alla prova un'idea; `scripts/evaluate_backtest.py` dà un punteggio su campione, attesa, rischio, robustezza, realismo (88 test) |
| `residual-edge-analyzer` | tradermonty/claude-trading-skills | scompone i rendimenti giornalieri di una strategia in esposizione al mercato (o ad altri fattori dichiarati) e residuo, con errori standard robusti; ingresso CSV in `references/input-contract.md` (26 test) |
| `backtest-review` | shakeebshaan/claude-code-quant-skills | lista di controllo: sguardo al futuro, sopravvivenza, troppi parametri, costi, regimi, esecuzione |
| `strategy-critique` | shakeebshaan/claude-code-quant-skills | critica avversaria: chi sta dall'altra parte, cosa la uccide, rischi nascosti |
| `risk-report` | shakeebshaan/claude-code-quant-skills | riassunto del rischio di una serie di rendimenti (Sharpe, Sortino, discesa, code, stabilità) |
| `data-scrub` | shakeebshaan/claude-code-quant-skills | controllo di una tabella di candele prima di usarla (buchi, doppioni, barre ferme, universo nel tempo) |

Le parti delle stesse raccolte legate ad azioni, a Finviz o alla loro pipeline di file YAML non si copiano.
`blave-quant` (manda ordini veri agli exchange) non si installa mai.

# Le skill del day trading sulle azioni americane (aggiunte il 13 dicembre 2026, richiesta del proprietario)

Undici cartelle `trader-*` da jakeschincariol/day-trader-skill (licenza MIT, `LICENSE` in ogni cartella; versione del 20 ottobre
2026, commit 3d0f4ef). Copiate su richiesta del proprietario («installa questa skill»), dopo il controllo della sessione crypto: solo
libreria standard di Python, nessuna chiave nei file, rete solo verso dati pubblici (Yahoo Finance, stooq, SEC EDGAR, House Clerk e
Senato, Nasdaq Trader); `trader-pelosi` lancia `pdftotext` se c'è. I test e i dati di prova del repository originale non sono copiati.

| Skill | A cosa serve |
|---|---|
| `trader-scanner` | cerca configurazioni sui grafici di migliaia di azioni americane (rotture del primo quarto d'ora, bandiere, rimbalzi) |
| `trader-news` | notizie e comunicazioni alla SEC delle azioni seguite |
| `trader-entry`, `trader-exit` | il momento d'entrata barra per barra; stop e obiettivo prima di entrare |
| `trader-timemachine` | rigioca 10.000 volte il resto della seduta e le volte passate con la stessa configurazione |
| `trader-risk`, `trader-budget` | controlla ogni operazione contro i limiti; misura la posizione sul budget e sulla perdita massima |
| `trader-broker` | prepara il biglietto dell'ordine per Alpaca; da solo non parla con nessun broker |
| `trader-alerts`, `trader-analyst`, `trader-pelosi` | avvisi di prezzo; conti trimestrali dalla SEC; operazioni dichiarate dai membri del Congresso |

Le nostre regole valgono sopra quelle delle skill:
* **Niente soldi veri.** `trader-broker` porta a un ordine solo con un connettore di Alpaca configurato dal proprietario (oggi non c'è) e
  due sì; nel nostro sistema solo conti demo o paper. Passare a un conto vero lo decide solo il proprietario, con una richiesta esplicita.
* **Aree.** Sono strumenti per le azioni americane: li usa di solito la sessione delle azioni. Gli script scrivono in una cartella `trader/`
  sotto la cartella da cui si lanciano: la sessione delle azioni li lancia da `stock/` (i file finiscono in `stock/trader/`), mai dalla
  radice del repository.
* **Niente dati personali.** Gli strumenti della SEC chiedono un nome e un'email nell'intestazione: si usa un identificativo generico,
  mai l'email del proprietario senza il suo sì.
* Sono strumenti, non prove: un risultato preso da qui per decidere una strategia passa dal metodo di sempre (regole scritte prima,
  esame, revisore).
