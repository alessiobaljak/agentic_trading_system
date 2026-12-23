# Controllo dell'intento, area azioni, 23 dicembre 2026 (chiesto dal proprietario)

La richiesta: «riguardare tutto il lavoro fatto per essere sicuro che è allineato con l'obiettivo e le linee guida impostate». La sessione l'aveva letta
come «internet review» e la mattina aveva fatto un'altra cosa (`ricerca/REVISIONE_INTERNET_2026-12-23.md`). Le regole le ha controllate un agente
separato, senza indicazioni su cosa avrebbe trovato; i rendimenti li ha misurati la sessione, che ha scritto parte del codice.

## 1. L'obiettivo: rendere più dello SPY senza scendere di più (21 dicembre)
Come gira oggi il secondo demo (leva 2, prestito 6,75%), `ricerca/prova_118/singole_leva2.py` → `risultati/singole_leva2.csv`.

| Strategia | 2016-2024 (SPY 14,4% e −33,7%) | rispetta | 2025-2026, non pulito (SPY 11,1% e −18,8%) | rispetta |
|---|---|---|---|---|
| Le cinque insieme | 17,0% e −29,5% | sì | 17,1% e −13,5% | sì |
| 20 feste di borsa | 16,8% e −27,5% | sì | 20,4% e −19,0% | no, per 0,2 punti di discesa |
| 50 paura a breve | 13,3% e −34,2% | no | 17,8% e −24,3% | no, discesa |
| 56 incertezza dai giornali | 16,3% e −47,9% | no, discesa | 17,5% e −33,3% | no, discesa |
| 88 titoli di Stato | 5,4% e −6,1% | no, rendimento | 4,6% e −5,1% | no, rendimento |
| 96 fuori se agitata | 18,0% e −38,3% | no, discesa | 13,2% e −23,1% | no, discesa |

* La probabilità che il gruppo batta davvero lo SPY è 0,69 (`demo_cinque_leva2.csv`): sotto la soglia di 0,80.
* **Quando la borsa scende** (richiesta del 15 dicembre): 2018 +6,2% contro −4,6%; 2022 −22,8% contro −18,2%. Non rispettata.
* Fuori dal demo: la 153 rispetta l'obiettivo nei due periodi, di poco (15,8% e 11,3% con i costi veri); la 13 a leva 2 rende molto di più (18,9% e
  41,8%) ma scende di più nel 2025-2026 (−21,4%), non si esegue sul demo e dal 18/12 è a −4,68%; la 34 (primo demo) sì nel 2016-2024, no dopo
  (10,4% contro 11,1%); la 116, la 35, la 60 e la 61 no.
* **Causa**: la regola che promuoveva guardava lo Sharpe (17 dicembre), l'obiettivo guarda il guadagno (21 dicembre). Non era stata cambiata.

## 2. Le regole: cosa non era rispettato
| Peso | Cosa | Correzione |
|---|---|---|
| Alto | **Lo sconto per le versioni provate** (17 dicembre) mancava dall'esame nelle prove 117-158 | messo dentro `esame()`, test nuovi. Riconto dell'unica che passava (142 V3): 0,999 con 6 versioni, 0,968 con 158. **Nessun esito cambia** |
| Alto | **Quattro strategie su cinque del demo mai giudicate da un indipendente** (20, 50, 56, 96) | revisione lanciata il 23/12 |
| Alto | **Il secondo demo parte dentro una sessione**, non sulla macchina (regola comune 6); il 18/12 non è partito | codice da preparare; serve il proprietario per l'installazione |
| Medio | **Periodo chiuso**: 87 aperture, 86 senza esame passato; 13 senza un sì esplicito, 11 di queste senza revisore | regola unica in `VAULT.md`, controllo nel codice dalla 159 |
| Medio | **Confronto del lunedì e scelta del capitale** mai fatti (14 e 21 dicembre) | nel lavoro automatico del lunedì, dal 28/12 |
| Medio | **La pagina del demo non mostrava il confronto con lo SPY** | aggiunto, per il gruppo e per ogni strategia |
| Medio | Tre testi falsi nelle pagine («nessuna strategia manda ordini», «asta di chiusura», «tetto in installazione») | corretti |
| Medio | Mancano in dashboard i periodi 7 e 30 giorni e il confronto paper, demo e ricerca | `backlog.md` |
| Medio | `CLAUDE.md` dice ancora «niente sconto» e cita un file che non esiste | testo pronto in `PROPOSTA_CLAUDE_MD.md`, lo scrive la sessione crypto |
| Medio | Difetti noti sparsi fra i rapporti | lista unica `backlog.md` |
| Medio | Al proprietario sono state raccontate prove bocciate una per una; la proposta di profitto quotidiana non è mai stata scritta nei file | istruzioni del giro cambiate |
| Basso | Documenti vecchi (`STATO.md` in testa, `README.md`, `ELENCO_PROVE.md`, `demo2/README.md`, lista per il proprietario) | aggiornati |

## 3. Cosa era rispettato
* Solo soldi finti; nessuna chiave nel repository; ogni modifica agli ordini con una revisione finita in APPROVE e l'ok del proprietario; nessuna
  strategia spenta senza il suo ok (112 controlli del codice degli ordini rilanciati dall'agente: passati).
* 158 prove, 158 righe nel registro, 158 file di regole; varianti registrate anche quando falliscono; regole più vecchie del calcolo nelle 13 guardate.
* Guadagno sempre oltre i contanti dalla prova 69; giudizio dal 2016; nessun tipo di strategia dimenticato (in giornata, notte, settimana, eventi,
  quotazioni nuove).
* I calcoli delle promosse tornano rifatti da zero (controllo di qualità del 22/12).

## 4. Cosa non si è potuto verificare
Ordine dei salvataggi prima del 22/12 (storia bloccata); la vendita delle 42 SPY del primo demo; impostazioni di Alpaca, della macchina e di Firebase.
