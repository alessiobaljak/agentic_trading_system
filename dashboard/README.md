# Plancia (la dashboard)

Next.js 14 (App Router, TypeScript) dashboard for the agentic crypto futures trading bot.
It reads live state from Firebase (Firestore + Realtime Database) using the modular Firebase
Web SDK v9/v10, and lets you adjust risk settings and trigger a kill switch. Deploys to Vercel.

The Python bot writes state to Firebase; this dashboard is read-mostly, with two write paths:

- **Risk settings** → `user_risk_settings/current` (Firestore)
- **Kill switch** → `/commands/kill_switch` (Realtime Database)

## Cosa mostra (dal 10 nov 2026): la Plancia

La dashboard si chiama **Plancia** («crypto e azioni · niente soldi veri»), pensata prima per il telefono:

* **In alto le aree**: la lista è in `app/components/aree.ts`. Oggi Crypto e Azioni; un'area nuova è una riga.
* **A sinistra il menu**: le pagine dell'area scelta. Sul telefono è il pulsante ☰.
* **Gli indirizzi** sono `#<area>/<pagina>/<resto>`, per esempio `#crypto/strategie`, `#crypto/dettagli/g1demo`,
  `#crypto/archivio/gate`, `#azioni/strategie`.
* **I vecchi segnalibri** (`#gate`, `#controllo`, `#dettagli`, `#azioni`…) aprono la pagina giusta. Guscio in
  `app/components/DashboardShell.tsx`.

**Crypto** (`app/components/crypto/area.tsx`), con in cima a ogni pagina il bot vivo e gli allarmi del demo:

- **Strategie** (la principale): come vanno tutte, adesso. Il riassunto a parole, la ruota e la classifica (`app/components/quadro/`); sotto, i conti con ordini veri
  con quello che la classifica non dice: quanto manca allo stop, l'ultimo cambio, «Chiudi tutto» e «Riparti», il conto vero spento.
- **Dettagli**: a sinistra l'elenco, a destra una cosa alla volta. La prima voce è «Tutte a confronto» (le curve messe a 100 alla stessa data); le altre
  raccontano una strategia: chi è, l'andamento con i giorni, cosa tiene, l'ultimo cambio, mese per mese dal 2021. Cornice comune in
  `app/components/dettagli/Cornice.tsx` e `Andamento.tsx`, dati in `app/lib/dettagli.ts`.
- **Agenti**: chi lavora (sotto).
- **Domande per te**: quello che aspetta una risposta del proprietario, con il consiglio e risposte da copiare in chat; il numero si vede in alto su ogni pagina. I testi stanno in `domande/<area>.json`
  (regole in `domande/README.md`), letti dal repository ogni cinque minuti: una domanda nuova non ha bisogno di una pubblicazione.
- **Archivio**: il vecchio sistema, fermo dal 13 ottobre 2026 (report, controllo, operatività, gate, learning, impostazioni con il
  kill switch del vecchio bot).

Ogni informazione sta in una sezione sola (il proprietario, 30 dicembre 2026: «ogni sezione abbia la propria dignità senza ripetizione di informazioni»);
controllo in `tests/test_dashboard_agenti.py`.

**Azioni**: le stesse pagine con la stessa cornice (`strategie/StrategieAzioni.tsx`, `dettagli/DettagliAzioni.tsx`, messe da `aggiunte.tsx`); i dati e i pannelli dei conti sono in
`app/components/stock/`, della sessione «trading stock» (`stock/Strategie.tsx` e `stock/Dettagli.tsx` non si vedono più dal 30 dicembre 2026). La guida è
`GUIDA_SCHEDA_AZIONI.md`.

**Trader AI** (`app/components/trader_ai/`, dal 27 novembre 2026): della sessione «trading AI». Adesso (conto, giorno contro il 3%,
operazione aperta al prezzo di adesso, conto del giorno, ultima decisione), Operazioni, Decisioni e Resoconti. Non legge Firebase: legge
i file che la macchina salva nel repository una volta l'ora (ogni 10 minuti dal 27 novembre al 6 dicembre 2026: ogni commit
fa partire Vercel, erano troppi) (`trader_ai/avanti/`, da raw.githubusercontent.com) e il prezzo di BTC da
Binance. Dal 2 gennaio 2027 le pubblicazioni automatiche sono spente (`vercel.json`): il sito va online al massimo ogni due ore, o a comando, con `.github/workflows/pubblica_dashboard.yml` (`REGOLE_COMUNI.md`, sezione 7). `strumenti/da_pubblicare.sh` resta come seconda rete.

**Agenti** (`app/components/agenti/`, dal 30 dicembre 2026, uguale per crypto e azioni: `#crypto/agenti`, `#azioni/agenti`): la mappa di chi lavora e di come si
passano il lavoro, il ripasso delle ultime 24 ore, la strada di ogni prova, le consegne, i prossimi giri. Si ricostruisce dai titoli dei commit
(`app/lib/agenti.ts`): lo storico è `app/data/agenti.json` (`python3 dashboard/strumenti/agenti_dati.py`), i più nuovi la pagina li legge da sola su GitHub ogni due
minuti. Un titolo che dice chi ha fatto cosa («prova 333: punti chiusi prima del calcolo», «prova 333: no (…)») tiene viva la pagina.

**Tema e mattoni comuni.** Dal 30 dicembre 2026 si apre scura («tipo Jarvis»); il tema chiaro si sceglie dal pulsante in alto e si ricorda sul dispositivo. Il
carattere è Saira, nel repository (`app/fonts/`). I mattoni
comuni (scheda, curve a 100, riga di stato, pesi) stanno in `app/components/comuni/`, i conti in `app/lib/conti.ts`.

## Hard limits

The UI mirrors the bot's hardcoded caps (`bot/risk/hard_limits.py`) and **never** lets a value
above them be sent. Single source of truth: `app/lib/hardLimits.ts`.

- `MAX_LEVERAGE = 5`
- `MAX_RISK_PER_TRADE = 0.03` (3%)

Values are clamped on the client before writing. The bot's final risk gate re-enforces the same
caps as the authoritative boundary — the client clamp is a UX guardrail, not a security control.

## Environment variables

All client config uses `NEXT_PUBLIC_*` so it can ship in the browser bundle. Copy
`.env.local.example` to `.env.local` and fill in (Firebase Console → Project settings → General →
Your apps → Web app → SDK setup):

| Variable | Description |
|---|---|
| `NEXT_PUBLIC_FIREBASE_API_KEY` | Web API key |
| `NEXT_PUBLIC_FIREBASE_AUTH_DOMAIN` | Auth domain (`your-project.firebaseapp.com`) |
| `NEXT_PUBLIC_FIREBASE_PROJECT_ID` | Firebase project id |
| `NEXT_PUBLIC_FIREBASE_DATABASE_URL` | Realtime Database URL (required for live data) |
| `NEXT_PUBLIC_FIREBASE_STORAGE_BUCKET` | Storage bucket |
| `NEXT_PUBLIC_FIREBASE_MESSAGING_SENDER_ID` | Messaging sender id |
| `NEXT_PUBLIC_FIREBASE_APP_ID` | App id |

If the required vars (API key, project id, app id, database URL) are missing, the dashboard
renders a "configure Firebase" notice instead of crashing.

## Local development

```bash
npm install
cp .env.local.example .env.local   # then fill in your Firebase values
npm run dev                        # http://localhost:3000
```

Scripts: `dev`, `build`, `start`, `lint`.

**Prova senza Firebase** (solo in locale, mai su Vercel): con `DASHBOARD_PROVA=1` `next.config.mjs` sostituisce i moduli di
firebase con quelli finti di `prova/` (dati inventati, nessuna rete, utente finto). Servono anche quattro variabili qualsiasi
perché la pagina si accenda:

```bash
DASHBOARD_PROVA=1 NEXT_PUBLIC_FIREBASE_API_KEY=prova NEXT_PUBLIC_FIREBASE_PROJECT_ID=prova \
  NEXT_PUBLIC_FIREBASE_APP_ID=prova NEXT_PUBLIC_FIREBASE_DATABASE_URL=https://prova.invalid npx next dev -p 3999
```

Scenari: `/?prova=calmo` (nessun allarme), `/?prova=fermo` (demo fermo), `/?prova=azioni_vuote#azioni/strategie` (Azioni vuota). Senza la variabile la configurazione è quella di sempre.

## Deploy to Vercel

1. Push this repo to GitHub.
2. In Vercel, **New Project** → import the repo.
3. Set the project **Root Directory** to `dashboard/`.
4. Framework preset: **Next.js** (auto-detected). Build command `next build`, output handled by
   the framework.
5. Add all `NEXT_PUBLIC_FIREBASE_*` variables under **Settings → Environment Variables** (they are
   safe to expose to the browser; secure your data with Firebase Security Rules, not by hiding the
   web config).
6. Deploy.

## Firebase security note

Because all config is public by design, protect your data with Firestore and Realtime Database
**Security Rules**. At minimum, restrict who can write `user_risk_settings/current` and
`/commands/kill_switch` (e.g. require authentication) and keep the bot's service-account writes
server-side. The hard caps here do not replace server-side enforcement.

## Schema

This dashboard matches the contract documented in the repo. See the project root `README.md`
(section 4 — risk, and the Dashboard section) and `docs/firebase_schema.md` if present. Shared
types live in `app/lib/types.ts`.

* Dal 20 dicembre 2026 le schede del paper comprendono anche G1 con la tendenza (`/paper_g1t`), G1 con la tendenza a metà (`/paper_g1tm`) e F5 con la
  tendenza (`/paper_f5t`), scritte da `bot/portafoglio/f5.py`.
