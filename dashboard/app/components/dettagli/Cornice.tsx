'use client';

import type { CSSProperties, ReactNode } from 'react';
import { soldi, pct, useAdesso } from '../../lib/conti';
import { ETICHETTE_TIPO, type TipoScheda } from '../comuni/SchedaBase';

/**
 * La cornice della pagina Dettagli, uguale per crypto e azioni (30 dicembre 2026, il proprietario: «la sezione dettagli è rimasta come prima, riesci a rifare
 * anche quella? [...] ogni sezione abbia la propria dignità senza ripetizione di informazioni»): a sinistra l'elenco (solo nomi: i numeri a confronto stanno
 * in Strategie), a destra una strategia sola, con il suo ritratto in cima. La prima voce è il confronto fra tutte.
 */
export interface VoceElenco { id: string; nome: string; colore?: string; gruppo: string }

export function Cornice({ voci, scelta, onScelta, children }: { voci: VoceElenco[]; scelta: string; onScelta: (id: string) => void; children: ReactNode }) {
  const gruppi = Array.from(new Set(voci.map((v) => v.gruppo)));
  return (
    <div className="dt-cornice">
      <nav className="dt-elenco" aria-label="strategia">
        {gruppi.map((g) => (
          <div key={g} role="group" aria-label={g}>
            <span>{g}</span>
            {voci.filter((v) => v.gruppo === g).map((v) => (
              <button key={v.id} type="button" aria-current={v.id === scelta ? 'true' : undefined} style={{ '--colore-voce': v.colore ?? 'var(--accent)' } as CSSProperties}
                onClick={() => onScelta(v.id)}>{v.nome}</button>
            ))}
          </div>
        ))}
      </nav>
      <div className="dt-corpo" key={scelta}>{children}</div>
    </div>
  );
}

export interface Fatto { nome: ReactNode; valore: ReactNode; sotto?: ReactNode; cls?: string }

/** Una fila di fatti corti, senza riquadri: il nome sopra, il valore sotto. Quelli vuoti (null) si saltano. */
export function Fatti({ voci }: { voci: (Fatto | null | false | undefined)[] }) {
  const vere = voci.filter((v): v is Fatto => !!v);
  return (
    <dl className="dt-fatti">
      {vere.map((v, i) => <div key={i}><dt>{v.nome}</dt><dd className={v.cls}>{v.valore}{v.sotto && <small>{v.sotto}</small>}</dd></div>)}
    </dl>
  );
}

/** «5:12:33», «4 giorni e 6 h»: un conto alla rovescia che batte da solo. */
export function FraQuanto({ calcola }: { calcola: (adesso: number) => number }) {
  const adesso = useAdesso(1000);
  const s = Math.max(0, calcola(adesso) - adesso);
  if (s >= 48 * 3600) return <>{Math.floor(s / 86400)} giorni e {Math.floor((s % 86400) / 3600)} h</>;
  const n = (x: number) => String(Math.floor(x)).padStart(2, '0');
  return <>{Math.floor(s / 3600)}:{n((s % 3600) / 60)}:{n(s % 60)}</>;
}

/** Chi è la strategia: nome, cosa fa in parole, quanto vale. Senza numeri (spenta, in attesa) una frase. */
export function Ritratto({ nome, colore, tipo, etichetta, descrizione, valore, unita, inizio, frase, children }: {
  nome: string; colore: string; tipo: TipoScheda; etichetta?: string; descrizione: string;
  valore: number | null; unita: string; inizio: number | null; frase?: string | null; children?: ReactNode;
}) {
  return (
    <section className="cr-pannello dt-ritratto" style={{ '--luce': colore } as CSSProperties}>
      <div className="dt-ritratto-testa">
        <div>
          <h1>{nome}</h1>
          <p>{descrizione}</p>
        </div>
        <div className="dt-valore">
          <span className={`cr-etichetta ${tipo}`} style={tipo === 'demo' ? { borderColor: colore } : undefined}>{etichetta ?? ETICHETTE_TIPO[tipo]}</span>
          {frase ? <span className="dt-frase">{frase}</span> : (
            <>
              <b>{soldi(valore, unita)}</b>
              <span><span className={inizio == null ? undefined : inizio > 0 ? 'cr-su' : inizio < 0 ? 'cr-giu' : undefined}>{pct(inizio)}</span> dalla partenza</span>
            </>
          )}
        </div>
      </div>
      {children}
    </section>
  );
}
