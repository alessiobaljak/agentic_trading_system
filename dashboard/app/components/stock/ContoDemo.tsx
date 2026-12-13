'use client';

import { useEffect, useState } from 'react';
import { onValue, ref } from 'firebase/database';
import { firebaseReady, getRtdb } from '../../lib/firebase';
import {
  RigaStatoBase, SchedaBase, durataFa, giornoNelFuso, metricheDaSerie, oraItaliana, soldi, useAdesso,
} from '../comuni';
import type { AvvisoStato, Giorni } from '../comuni';

/**
 * La pagina principale delle azioni (12 dicembre 2026): il conto demo di Alpaca come lo legge il servizio sulla macchina
 * (stock/servizio/servizio_azioni.py) ogni 5 minuti, da Firebase `/azioni`. I giorni sono quelli della borsa di New York.
 */
interface Posizione { simbolo?: string; quantita?: number | null; lato?: string; valore?: number | null; prezzo_medio?: number | null; guadagno?: number | null }
interface Ordine { simbolo?: string; lato?: string; tipo?: string; quantita?: number | null; eseguita?: number | null; prezzo_medio?: number | null; stato?: string; creato?: string; strategia?: string | null }
interface Demo {
  fonte?: string; aggiornato?: number; valuta?: string; stato_conto?: string; valore?: number | null; contanti?: number | null;
  valore_ieri?: number | null; bloccato?: boolean; mercato_aperto?: boolean; prossima_apertura?: string; prossima_chiusura?: string;
  posizioni?: Record<string, Posizione>; ordini_oggi?: Record<string, Ordine>;
}
interface Azioni {
  battito?: number; soglia_battito_s?: number; demo?: Demo; demo_giorni?: Giorni;
  allarmi?: Record<string, { ora?: number; testo?: string } | null>;
  strategie?: { vix_premio?: StatoVix };
}

/** Lo stato della regola sul VIX scritto dal servizio (stock/servizio/strategia_vix.py), un giro al giorno verso le 15:40 di New York. */
interface StatoVix {
  giorno?: string; ora?: number; nota?: string; giorno_segnale?: string; vix?: number; premio?: number; acceso?: boolean;
  fonte_vix?: string; valore_conto?: number; prezzo_riferimento?: number; quote_attuali?: number;
  ordine?: { lato?: string; quantita?: number; stato?: string } | null;
}

const FUSO = 'America/New_York';
const ATTESA = 'Lettura…';

function useAzioni(): { dati: Azioni | null; arrivato: boolean } {
  const [dati, setDati] = useState<Azioni | null>(null);
  const [arrivato, setArrivato] = useState(false);
  useEffect(() => {
    if (!firebaseReady) return undefined;
    return onValue(ref(getRtdb(), 'azioni'), (s) => { setDati((s.val() as Azioni) ?? null); setArrivato(true); },
      () => setArrivato(true));
  }, []);
  return { dati, arrivato };
}

function oraNY(iso?: string): string {
  if (!iso) return '—';
  const t = Date.parse(iso);
  return Number.isFinite(t) ? oraItaliana(Math.floor(t / 1000)) : '—';
}

export default function ContoDemo() {
  const { dati, arrivato } = useAzioni();
  const adesso = useAdesso();
  const demo = dati?.demo;
  const valuta = demo?.valuta ?? 'USD';

  const avvisi: AvvisoStato[] = Object.entries(dati?.allarmi ?? {})
    .filter(([, a]) => a && a.testo)
    .map(([k, a]) => ({ chiave: k, titolo: 'Servizio delle azioni', dettaglio: `${a!.testo} (${a!.ora ? durataFa(adesso, a!.ora) : '—'})` }));
  if (demo?.bloccato) avvisi.push({ chiave: 'bloccato', titolo: 'Conto demo bloccato', dettaglio: 'Alpaca dice che il conto non può operare' });

  const stato = (
    <RigaStatoBase battito={dati?.battito ?? null} arrivato={arrivato} adesso={adesso} sogliaS={dati?.soglia_battito_s ?? 1800}
      nomeVivo="Servizio vivo" nomeFermo="Servizio fermo?" aggiornato={demo?.aggiornato ?? null} aggiornatoNome="conto letto"
      avvisi={avvisi} nessunAvviso="Nessun allarme" />
  );

  if (!arrivato) return <div style={{ padding: 16 }}>{ATTESA}</div>;
  if (!demo) {
    return (
      <div style={{ padding: 16 }}>
        {stato}
        <p>Nessun dato del conto demo ancora su Firebase: il servizio sulla macchina lo scrive ogni 5 minuti.</p>
      </div>
    );
  }

  const serie = dati?.demo_giorni ?? {};
  const giorni = Object.keys(serie).sort();
  const base = giorni.length ? serie[giorni[0]] : demo.valore ?? null;
  const metriche = metricheDaSerie({
    serie, valore: demo.valore ?? null, base, aggiornato: demo.aggiornato ?? null,
    giornoDiOggi: demo.aggiornato ? giornoNelFuso(demo.aggiornato, FUSO) : null, primoGiornoDallaBase: false, adesso,
  });
  const posizioni = Object.values(demo.posizioni ?? {});
  const ordini = Object.values(demo.ordini_oggi ?? {}).sort((a, b) => String(b.creato).localeCompare(String(a.creato)));

  return (
    <div style={{ padding: '12px 16px', display: 'grid', gap: 16, maxWidth: 960 }}>
      {stato}
      <SchedaBase nome="Conto demo Alpaca" colore="var(--serie-1)" tipo="demo" unita={valuta} metriche={metriche} adesso={adesso}
        descrizione="Il conto demo delle azioni americane. Oggi nessuna strategia manda ordini: si accende solo quella che passa esame e revisione, con il tuo ok."
        partenza={giorni.length ? <>dal {giorni[0]} (giorni di New York)</> : null}
        righeExtra={(
          <>
            <span>Contanti: {soldi(demo.contanti ?? null, valuta)}</span>
            <span>Borsa {demo.mercato_aperto ? 'aperta' : 'chiusa'} · prossima apertura {oraNY(demo.prossima_apertura)} · prossima chiusura {oraNY(demo.prossima_chiusura)} (ora italiana)</span>
            <span>Fonte: {demo.fonte ?? 'Alpaca, conto demo'}</span>
          </>
        )} />

      <section aria-label="regola sul VIX">
        <h3 style={{ margin: '0 0 8px' }}>Regola sul VIX (prova 34)</h3>
        {(() => {
          const v = dati?.strategie?.vix_premio;
          if (!v) return <p style={{ margin: 0 }}>Nessun giro ancora: la regola decide ogni giorno di borsa verso le 15:40 di New York (21:40 in Italia).</p>;
          return (
            <p style={{ margin: 0, lineHeight: 1.6 }}>
              {v.giorno_segnale
                ? <>Segnale con le chiusure del {v.giorno_segnale}: <b>{v.acceso ? 'acceso (comprati SPY)' : 'spento (fuori)'}</b> · VIX {v.vix?.toFixed(2)} · premio {v.premio?.toFixed(1)} · quote di SPY {v.quote_attuali ?? 0}</>
                : <>Ultimo giro {v.giorno}: {v.nota ?? '—'}</>}
              {v.ordine ? <><br />Ordine all&apos;asta di chiusura: {v.ordine.lato === 'buy' ? 'acquisto' : 'vendita'} di {v.ordine.quantita} quote ({v.ordine.stato})</> : null}
              <br /><small>Fonte: servizio sulla macchina{v.fonte_vix ? `, VIX da ${v.fonte_vix}` : ''}, {v.ora ? oraItaliana(v.ora) : '—'}</small>
            </p>
          );
        })()}
      </section>

      <section aria-label="posizioni">
        <h3 style={{ margin: '0 0 8px' }}>Posizioni ({posizioni.length})</h3>
        {posizioni.length === 0 ? <p style={{ margin: 0 }}>Nessuna posizione aperta.</p> : (
          <table className="cr-tabella">
            <thead><tr><th>Azione</th><th>Lato</th><th>Quantità</th><th>Valore</th><th>Guadagno</th></tr></thead>
            <tbody>
              {posizioni.map((p) => (
                <tr key={p.simbolo}>
                  <td>{p.simbolo}</td><td>{p.lato === 'short' ? 'venduta' : 'comprata'}</td><td>{p.quantita ?? '—'}</td>
                  <td>{soldi(p.valore ?? null, valuta)}</td><td>{soldi(p.guadagno ?? null, valuta)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </section>

      <section aria-label="ordini del giorno">
        <h3 style={{ margin: '0 0 8px' }}>Ordini di oggi ({ordini.length})</h3>
        {ordini.length === 0 ? <p style={{ margin: 0 }}>Nessun ordine oggi.</p> : (
          <table className="cr-tabella">
            <thead><tr><th>Ora</th><th>Azione</th><th>Lato</th><th>Quantità</th><th>Prezzo</th><th>Stato</th></tr></thead>
            <tbody>
              {ordini.map((o, i) => (
                <tr key={`${o.creato}-${i}`}>
                  <td>{oraNY(o.creato)}</td><td>{o.simbolo}</td><td>{o.lato === 'sell' ? 'vendita' : 'acquisto'}</td>
                  <td>{o.eseguita ?? 0} di {o.quantita ?? '—'}</td><td>{soldi(o.prezzo_medio ?? null, valuta)}</td><td>{o.stato}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </section>
    </div>
  );
}
