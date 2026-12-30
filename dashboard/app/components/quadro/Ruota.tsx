'use client';

import { useEffect, useRef, useState } from 'react';
import { pct } from '../../lib/conti';
import type { VoceQuadro } from './Quadro';

/**
 * La ruota: uno spicchio per strategia. La barra esce se oggi guadagna ed entra se perde, tanto quanto si è mossa; il segno sul bordo è il colore della
 * strategia. Le 60 tacche fuori sono il tempo dall'ultimo segnale del bot: piene appena arriva, poi si spengono fino alla soglia dell'allarme.
 */
const C = 180;
const ZERO = 108;
const FUORI = 38;
const DENTRO = 30;

const p = (r: number, a: number) => `${(C + r * Math.cos(a)).toFixed(2)} ${(C + r * Math.sin(a)).toFixed(2)}`;
function spicchio(r0: number, r1: number, a0: number, a1: number): string {
  const [i, e] = r0 < r1 ? [r0, r1] : [r1, r0];
  const g = a1 - a0 > Math.PI ? 1 : 0;
  return `M${p(i, a0)}A${i} ${i} 0 ${g} 1 ${p(i, a1)}L${p(e, a1)}A${e} ${e} 0 ${g} 0 ${p(e, a0)}Z`;
}
/** Il primo valore tondo che contiene tutte le barre. */
const tondo = (x: number) => [0.005, 0.01, 0.02, 0.03, 0.05, 0.1, 0.2, 0.3, 0.5].find((v) => v >= x) ?? 1;

export default function Ruota({ voci, acceso, onAcceso, quando, eta, soglia }: {
  voci: VoceQuadro[];
  acceso: string | null;
  onAcceso: (chiave: string | null) => void;
  /** «oggi» o «nell'ultimo giorno» */
  quando: string;
  /** i secondi dall'ultimo segnale (null: mai visto) */
  eta: number | null;
  soglia: number;
}) {
  const conOggi = voci.filter((v) => v.oggi != null);
  const scala = tondo(Math.max(0.0001, ...conOggi.map((v) => Math.abs(v.oggi!))));
  const [k, setK] = useState(0);
  const partita = useRef(false);
  const pronta = conOggi.length > 0;
  useEffect(() => {
    if (!pronta || partita.current) return undefined;
    partita.current = true;
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
      setK(1);
      return undefined;
    }
    let q = 0;
    const t0 = performance.now();
    const giro = (t: number) => {
      const x = Math.min((t - t0) / 900, 1);
      setK(1 - (1 - x) ** 3);
      if (x < 1) q = requestAnimationFrame(giro);
    };
    q = requestAnimationFrame(giro);
    return () => { cancelAnimationFrame(q); setK(1); };
  }, [pronta]);

  const passo = (2 * Math.PI) / Math.max(voci.length, 1);
  const vuoto = Math.min(0.035, passo * 0.14);
  const su = conOggi.filter((v) => v.oggi! > 0).length;
  const mostrata = voci.find((v) => v.chiave === acceso);
  const vivo = eta != null && eta < soglia;
  const piene = eta == null ? 0 : Math.round(60 * Math.max(0, 1 - eta / soglia));

  return (
    <div className={`q-ruota${vivo ? ' viva' : ''}`}>
      <svg viewBox="0 0 360 360" role="img" aria-label={`${su} strategie su ${conOggi.length} in guadagno ${quando}`}>
        {Array.from({ length: 60 }, (_, i) => {
          const a = -Math.PI / 2 + (i / 60) * 2 * Math.PI;
          return <path key={i} d={`M${p(i % 5 ? 172 : 169, a)}L${p(177, a)}`} className={`q-tacca${i < piene ? ' piena' : ''}`} />;
        })}
        <circle cx={C} cy={C} r={64} className="q-giro" />
        <circle cx={C} cy={C} r={ZERO + FUORI} className="q-guida" />
        <circle cx={C} cy={C} r={ZERO - DENTRO} className="q-guida" />
        {voci.map((v, i) => {
          const a0 = -Math.PI / 2 + i * passo + vuoto;
          const a1 = -Math.PI / 2 + (i + 1) * passo - vuoto;
          const r = v.oggi == null ? 0 : (v.oggi / scala) * (v.oggi > 0 ? FUORI : DENTRO) * k;
          return (
            <a key={v.chiave} href={v.link ?? undefined} className={`q-spicchio${acceso === v.chiave ? ' acceso' : acceso ? ' spento' : ''}`}
              onMouseEnter={() => onAcceso(v.chiave)} onMouseLeave={() => onAcceso(null)} onFocus={() => onAcceso(v.chiave)} onBlur={() => onAcceso(null)}
              aria-label={`${v.nome}: ${pct(v.oggi)} ${quando}`}>
              <path d={spicchio(ZERO - DENTRO, ZERO + FUORI, a0, a1)} className="q-fondo" />
              {v.oggi != null && <path d={spicchio(ZERO, ZERO + (Math.abs(r) < 1.5 ? 1.5 : r), a0, a1)} className={v.oggi >= 0 ? 'q-su' : 'q-giu'} />}
              <path d={spicchio(154, 159, a0, a1)} style={{ fill: v.colore }} />
            </a>
          );
        })}
        <circle cx={C} cy={C} r={ZERO} className="q-zero" />
      </svg>
      <div className="q-mozzo" aria-hidden="true">
        {mostrata ? (
          <><b className={mostrata.oggi == null ? undefined : mostrata.oggi > 0 ? 'cr-su' : mostrata.oggi < 0 ? 'cr-giu' : undefined}>{pct(mostrata.oggi)}</b><span>{mostrata.breve}</span></>
        ) : conOggi.length ? <><b>{su} su {conOggi.length}</b><span>in guadagno {quando}</span></> : <span>lettura…</span>}
      </div>
      <p className="q-scala">Bordo della ruota: {pct(scala, scala < 0.01 ? 1 : 0)}. Tacche: tempo dall&apos;ultimo segnale.</p>
    </div>
  );
}
