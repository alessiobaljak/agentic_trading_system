'use client';

import { useEffect, useMemo, useRef, useState } from 'react';
import { GIRO, agentiDi, type AreaAgenti, type Evento, type IdAgente, type Percorso } from '../../lib/agenti';

/**
 * Il nastro della giornata: una corsia per agente, un segno per ogni consegna, una barra per il tempo in cui una prova è stata in lavorazione. La riga
 * verticale è l'istante mostrato sulla mappa: si trascina (o si tocca un punto) per rivedere quel momento.
 */
const CORSIE: IdAgente[] = ['sessione', ...GIRO];
const ALTA = 19;

const ora = (t: number, conGiorno: boolean) => new Intl.DateTimeFormat('it-IT', {
  timeZone: 'Europe/Rome', ...(conGiorno ? { day: 'numeric', month: 'short' } : { hour: '2-digit', minute: '2-digit' }),
}).format(t * 1000);

export default function Nastro({ area, eventi, prove, da, adesso, istante, scelto, onScelto, onIstante }: {
  area: AreaAgenti;
  eventi: Evento[];
  prove: Percorso[];
  /** l'inizio del periodo, in secondi */
  da: number;
  adesso: number;
  istante: number;
  scelto: IdAgente;
  onScelto: (id: IdAgente) => void;
  onIstante: (t: number) => void;
}) {
  const campo = useRef<HTMLDivElement>(null);
  const [w, setW] = useState(0);
  const [sotto, setSotto] = useState<Evento | null>(null);
  useEffect(() => {
    if (!campo.current) return undefined;
    const o = new ResizeObserver(() => setW(campo.current?.clientWidth ?? 0));
    o.observe(campo.current);
    return () => o.disconnect();
  }, []);
  const nomi = useMemo(() => Object.fromEntries(agentiDi(area).map((a) => [a.id, a.nome])), [area]);
  const x = (t: number) => ((t - da) / (adesso - da)) * w;
  const visti = useMemo(() => eventi.filter((e) => !e.implicito && e.t >= da), [eventi, da]);
  const h = CORSIE.length * ALTA;

  const ore = (adesso - da) / 3600;
  const passo = ore <= 24 ? (w < 420 ? 6 : 3) * 3600 : 86400;
  const tacche: number[] = [];
  // le tacche cadono sulle ore tonde dell'ora italiana (o a mezzanotte)
  const fuso = -new Date(new Date(adesso * 1000).toLocaleString('en-US', { timeZone: 'Europe/Rome' })).getTime() / 1000
    + new Date(new Date(adesso * 1000).toLocaleString('en-US', { timeZone: 'UTC' })).getTime() / 1000;
  for (let t = Math.ceil((da - fuso) / passo) * passo + fuso; t < adesso; t += passo) tacche.push(t);

  const vicino = (px: number, py: number) => {
    const corsia = CORSIE[Math.floor(py / ALTA)];
    let meglio: Evento | null = null;
    let dist = 12;
    for (const e of visti) {
      if (e.da !== corsia) continue;
      const d = Math.abs(x(e.t) - px);
      if (d < dist) { dist = d; meglio = e; }
    }
    return meglio;
  };
  // mentre si rivede, sotto scorre l'ultima cosa consegnata in quel momento
  const detto = sotto ?? (adesso - istante > 60 ? visti.filter((e) => e.t <= istante).pop() ?? null : null);
  const dove = (e: React.PointerEvent) => {
    const r = e.currentTarget.getBoundingClientRect();
    return [e.clientX - r.left, e.clientY - r.top] as const;
  };
  const sposta = (px: number) => onIstante(da + (Math.min(Math.max(px, 0), w) / Math.max(w, 1)) * (adesso - da));

  return (
    <div className="ag-nastro">
      <div className="ag-nastro-nomi" style={{ paddingBottom: 20 }}>
        {CORSIE.map((id) => (
          <button key={id} type="button" aria-pressed={id === scelto} onClick={() => onScelto(id)} style={{ height: ALTA }}>{nomi[id]}</button>
        ))}
      </div>
      <div className="ag-nastro-campo" ref={campo}>
        {w > 0 && (
          <svg width={w} height={h + 20} role="img" aria-label="le consegne degli agenti nel tempo"
            onPointerDown={(e) => {
              const [px, py] = dove(e);
              e.currentTarget.setPointerCapture(e.pointerId);
              const v = vicino(px, py);
              if (v) { onScelto(v.da); onIstante(v.t + 1); } else sposta(px);
            }}
            onPointerMove={(e) => {
              const [px, py] = dove(e);
              if (e.buttons) sposta(px);
              setSotto(vicino(px, py));
            }}
            onPointerLeave={() => setSotto(null)}>
            {CORSIE.map((id, i) => (
              <rect key={id} x={0} y={i * ALTA + 1} width={w} height={ALTA - 2} className={`ag-corsia${id === scelto ? ' scelta' : ''}`} />
            ))}
            {tacche.filter((t) => x(t) > 16 && x(t) < w - 18).map((t) => (
              <g key={t}>
                <line x1={x(t)} x2={x(t)} y1={0} y2={h} className="ag-tacca" />
                <text x={x(t)} y={h + 14} textAnchor="middle" className="ag-tacca-testo">{ora(t, passo === 86400)}</text>
              </g>
            ))}
            {prove.map((p) => {
              const inizio = p.passi.regole;
              const fine = p.passi.calcolo ?? p.passi.chiusi ?? (p.esito ? p.ultimo : adesso);
              if (!inizio || fine < da || fine - inizio > 10 * 3600) return null;
              const y = CORSIE.indexOf(p.daRegista ? 'regista' : 'ricercatore') * ALTA + ALTA / 2;
              const x0 = Math.max(x(inizio), 0);
              return <line key={p.numero} x1={x0} x2={Math.max(x(fine), x0 + 1)} y1={y} y2={y} className="ag-durata" />;
            })}
            {visti.map((e) => (
              <circle key={e.chiave} cx={x(e.t)} cy={CORSIE.indexOf(e.da) * ALTA + ALTA / 2} r={sotto?.chiave === e.chiave ? 5 : 3}
                className={`ag-punto ${e.esito ?? ''}${e.t > istante ? ' dopo' : ''}`} />
            ))}
            <line x1={x(istante)} x2={x(istante)} y1={0} y2={h} className="ag-lancetta" />
            <circle cx={x(istante)} cy={h} r={4.5} className="ag-lancetta-pomo" />
          </svg>
        )}
      </div>
      <p className="ag-nastro-sotto" aria-live="off">
        {detto ? <><b>{ora(detto.t, false)} {nomi[detto.da]}</b> {detto.testo}</> : 'Trascina la riga per rivedere un momento; passa su un punto per leggere cosa è stato consegnato.'}
      </p>
    </div>
  );
}
