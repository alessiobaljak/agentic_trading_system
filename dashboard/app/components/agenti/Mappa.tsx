'use client';

import { forwardRef, useEffect, useImperativeHandle, useMemo, useRef, useState } from 'react';
import { GIRO, agentiDi, type AreaAgenti, type Evento, type IdAgente, type SituazioneAgente } from '../../lib/agenti';
import Segno from './icone';

/**
 * La mappa degli agenti: la sessione principale al centro, gli altri attorno nell'ordine del lavoro (in senso orario: da te, all'idea, al calcolo, al
 * controllo, al bot, e dai conti di nuovo a te). Gli agenti non si parlano fra loro: tutto passa dal centro, e si vede passare. Ogni consegna è una scia
 * che va al centro, ogni incarico una scia che ne parte; chi lavora ha l'anello che gira. Le scie e gli anelli sono su un canvas, i nodi sono pulsanti veri.
 */
export interface MandoMappa { lancia: (e: Pick<Evento, 'da' | 'a' | 'esito'>) => void }

interface Scia { chi: IdAgente; versoCentro: boolean; nata: number; colore: string; forte: boolean }
const DURATA = 1500;

export function menoMovimento(): boolean {
  return typeof window !== 'undefined' && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
}

const Mappa = forwardRef<MandoMappa, {
  area: AreaAgenti;
  situazione: Record<IdAgente, SituazioneAgente>;
  scelto: IdAgente;
  onScelto: (id: IdAgente) => void;
  /** il numero e le parole al centro */
  centro: { numero: string; parole: string };
  /** l'istante mostrato, in secondi: accende le tacche del secondo */
  istante: number;
}>(function Mappa({ area, situazione, scelto, onScelto, centro, istante }, rif) {
  const scatola = useRef<HTMLDivElement>(null);
  const tela = useRef<HTMLCanvasElement>(null);
  const scie = useRef<Scia[]>([]);
  const [lato, setLato] = useState({ w: 0, h: 0 });
  const nomi = useMemo(() => Object.fromEntries(agentiDi(area).map((a) => [a.id, a.nome])), [area]);

  useEffect(() => {
    const el = scatola.current;
    if (!el) return undefined;
    const o = new ResizeObserver(() => setLato({ w: el.clientWidth, h: el.clientHeight }));
    o.observe(el);
    return () => o.disconnect();
  }, []);

  const stretta = lato.w > 0 && lato.w < 560;
  const posti = useMemo(() => {
    const rx = lato.w / 2 - (stretta ? 44 : 84);
    const ry = lato.h / 2 - (stretta ? 54 : 64);
    return Object.fromEntries(GIRO.map((id, i) => {
      const a = -Math.PI / 2 + (i * 2 * Math.PI) / GIRO.length;
      return [id, { x: lato.w / 2 + rx * Math.cos(a), y: lato.h / 2 - (stretta ? 12 : 16) + ry * Math.sin(a), a }];
    })) as Record<IdAgente, { x: number; y: number; a: number }>;
  }, [lato, stretta]);

  useImperativeHandle(rif, () => ({
    lancia: (e) => {
      if (menoMovimento()) return;
      const chi = e.da === 'sessione' ? e.a : e.da;
      if (chi === 'sessione') return;
      const colore = e.esito === 'no' ? '--giu-testo' : e.esito === 'passa' ? '--su-testo' : e.esito === 'quasi' ? '--amber' : e.da === 'sessione' ? '--amber' : '--accent';
      scie.current.push({ chi, versoCentro: e.da !== 'sessione', nata: performance.now(), colore, forte: true });
      if (scie.current.length > 60) scie.current.splice(0, scie.current.length - 60);
    },
  }), []);

  // quello che il disegno legge a ogni fotogramma, senza far ripartire il giro
  const vivo = useRef({ situazione, scelto, posti, istante });
  vivo.current = { situazione, scelto, posti, istante };

  useEffect(() => {
    const c = tela.current;
    if (!c || !lato.w) return undefined;
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    c.width = lato.w * dpr;
    c.height = lato.h * dpr;
    const g = c.getContext('2d')!;
    const fermo = menoMovimento();
    const colori: Record<string, string> = {};
    const leggiColori = () => {
      const s = getComputedStyle(document.documentElement);
      for (const n of ['--accent', '--amber', '--su-testo', '--giu-testo', '--border', '--text-faint']) colori[n] = s.getPropertyValue(n).trim();
    };
    leggiColori();
    const tema = new MutationObserver(leggiColori);
    tema.observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
    const cx = lato.w / 2;
    const cy = lato.h / 2 - (stretta ? 12 : 16);
    const raggio = stretta ? 58 : 84;
    const nodo = stretta ? 22 : 28;
    let prossimaScia = 0;
    let turno = 0;
    let quadro = 0;

    /** il punto a `k` (0 = bordo del centro, 1 = bordo del nodo) sulla curva fra il centro e un nodo */
    const punto = (id: IdAgente, k: number) => {
      const p = vivo.current.posti[id];
      const dx = p.x - cx;
      const dy = p.y - cy;
      const d = Math.hypot(dx, dy) || 1;
      const [ux, uy] = [dx / d, dy / d];
      const [x0, y0] = [cx + ux * (raggio + 8), cy + uy * (raggio + 8)];
      // sopra il centro il nome sta fra il nodo e la strada: la strada si ferma prima del nome
      const fine = nodo + 5 + Math.max(0, -uy) * (stretta ? 24 : 30);
      const [x2, y2] = [p.x - ux * fine, p.y - uy * fine];
      const piega = d * 0.1;
      const [x1, y1] = [(x0 + x2) / 2 - uy * piega, (y0 + y2) / 2 + ux * piega];
      const m = 1 - k;
      return [m * m * x0 + 2 * m * k * x1 + k * k * x2, m * m * y0 + 2 * m * k * y1 + k * k * y2] as const;
    };

    const disegna = (ora: number) => {
      const { situazione: sit, scelto: sel, posti: p, istante: t } = vivo.current;
      g.setTransform(dpr, 0, 0, dpr, 0, 0);
      g.clearRect(0, 0, lato.w, lato.h);
      g.lineCap = 'round';

      // il giro del lavoro: il tratteggio scorre nel verso in cui passa
      g.strokeStyle = colori['--border'];
      g.globalAlpha = 0.9;
      g.lineWidth = 1;
      g.setLineDash([2, 9]);
      g.lineDashOffset = fermo ? 0 : -ora / 90;
      g.beginPath();
      const tu = p.tu;
      const ry = Math.abs(tu.y - cy);
      const rx = Math.abs(p.scout.x - cx) / Math.abs(Math.cos(p.scout.a));
      g.ellipse(cx, cy, rx, ry, 0, 0, 2 * Math.PI);
      g.stroke();
      g.setLineDash([]);

      // le strade fra il centro e ogni agente
      for (const id of GIRO) {
        const lavora = sit[id].stato === 'lavora';
        g.strokeStyle = id === sel ? colori['--accent'] : colori['--border'];
        g.globalAlpha = id === sel ? 0.9 : lavora ? 0.95 : 0.55;
        g.lineWidth = id === sel ? 1.4 : 1;
        g.beginPath();
        for (let i = 0; i <= 14; i += 1) {
          const [x, y] = punto(id, i / 14);
          if (i) g.lineTo(x, y); else g.moveTo(x, y);
        }
        g.stroke();
      }

      // il centro: 60 tacche, una al secondo
      const secondo = Math.floor(t) % 60;
      for (let i = 0; i < 60; i += 1) {
        const a = -Math.PI / 2 + (i / 60) * 2 * Math.PI;
        const lunga = i % 5 === 0 ? 7 : 4;
        g.strokeStyle = i <= secondo ? colori['--accent'] : colori['--border'];
        g.globalAlpha = i === secondo ? 1 : i <= secondo ? 0.55 : 0.8;
        g.lineWidth = i === secondo ? 2.2 : 1.2;
        g.beginPath();
        g.moveTo(cx + raggio * Math.cos(a), cy + raggio * Math.sin(a));
        g.lineTo(cx + (raggio - lunga) * Math.cos(a), cy + (raggio - lunga) * Math.sin(a));
        g.stroke();
      }
      // dentro, un arco per agente: più è acceso, più ha consegnato nelle ultime 24 ore
      const massimo = Math.max(1, ...GIRO.map((id) => sit[id].oggi));
      GIRO.forEach((id, i) => {
        const a0 = -Math.PI / 2 + ((i - 0.42) / GIRO.length) * 2 * Math.PI;
        const a1 = -Math.PI / 2 + ((i + 0.42) / GIRO.length) * 2 * Math.PI;
        g.strokeStyle = sit[id].oggi ? colori['--accent'] : colori['--border'];
        g.globalAlpha = sit[id].oggi ? 0.35 + 0.65 * Math.sqrt(sit[id].oggi / massimo) : 0.7;
        g.lineWidth = 3;
        g.lineCap = 'butt';
        g.beginPath();
        g.arc(cx, cy, raggio - 14, a0, a1);
        g.stroke();
      });
      g.lineCap = 'round';

      // chi lavora: un arco che gira attorno al nodo
      for (const id of GIRO) {
        if (sit[id].stato !== 'lavora') continue;
        const a = fermo ? 0 : ora / 620 + p[id].a;
        g.strokeStyle = colori['--accent'];
        g.globalAlpha = 0.95;
        g.lineWidth = 2;
        for (const s of [0, Math.PI]) {
          g.beginPath();
          g.arc(p[id].x, p[id].y, nodo + 5, a + s, a + s + 0.95);
          g.stroke();
        }
      }

      // una scia leggera ogni tanto sulle strade di chi sta lavorando
      if (!fermo && ora > prossimaScia) {
        const chi = GIRO.filter((id) => sit[id].stato === 'lavora' && id !== 'macchina');
        if (chi.length) {
          turno += 1;
          scie.current.push({ chi: chi[Math.floor(turno / 2) % chi.length], versoCentro: turno % 2 === 0, nata: ora, colore: turno % 2 ? '--amber' : '--accent', forte: false });
        }
        prossimaScia = ora + (chi.length > 1 ? 1300 : 2100);
      }
      scie.current = scie.current.filter((s) => ora - s.nata < DURATA + 500);
      for (const s of scie.current) {
        const k = (ora - s.nata) / DURATA;
        g.strokeStyle = colori[s.colore];
        g.fillStyle = colori[s.colore];
        const passi = s.forte ? 16 : 9;
        for (let i = passi; i >= 0; i -= 1) {
          const q = k - i * 0.022;
          if (q < 0 || q > 1) continue;
          const dolce = q * q * (3 - 2 * q);
          const [x, y] = punto(s.chi, s.versoCentro ? 1 - dolce : dolce);
          g.globalAlpha = (1 - i / (passi + 1)) * (s.forte ? 1 : 0.6);
          g.beginPath();
          g.arc(x, y, (s.forte ? 3.4 : 2) * (1 - i / (passi * 1.6)), 0, 2 * Math.PI);
          g.fill();
        }
        // l'arrivo: un anello che si allarga
        if (k > 0.92 && s.forte) {
          const e = (k - 0.92) / 0.4;
          const dove = s.versoCentro ? { x: cx, y: cy, r: raggio + 2 } : { ...p[s.chi], r: nodo + 2 };
          g.globalAlpha = Math.max(0, 1 - e);
          g.lineWidth = 2;
          g.beginPath();
          g.arc(dove.x, dove.y, dove.r + e * 12, 0, 2 * Math.PI);
          g.stroke();
        }
      }
      g.globalAlpha = 1;
      if (!fermo) quadro = requestAnimationFrame(disegna);
    };
    quadro = requestAnimationFrame(disegna);
    const lento = fermo ? setInterval(() => disegna(performance.now()), 1000) : undefined;
    return () => {
      cancelAnimationFrame(quadro);
      if (lento) clearInterval(lento);
      tema.disconnect();
    };
  }, [lato, stretta]);

  return (
    <div className={`ag-mappa${stretta ? ' stretta' : ''}`} ref={scatola}>
      <canvas ref={tela} aria-hidden="true" />
      {lato.w > 0 && (
        <>
          <button type="button" className="ag-centro" aria-pressed={scelto === 'sessione'} onClick={() => onScelto('sessione')}
            style={{ left: lato.w / 2, top: lato.h / 2 - (stretta ? 12 : 16) }} aria-label={`Sessione principale: ${centro.numero} ${centro.parole}`}>
            <b>{centro.numero}</b>
            <span>{centro.parole}</span>
          </button>
          {GIRO.map((id) => (
            <button key={id} type="button" className="ag-nodo" data-stato={situazione[id].stato} aria-pressed={scelto === id} onClick={() => onScelto(id)}
              style={{ left: posti[id].x, top: posti[id].y }} title={situazione[id].frase}>
              <span className="ag-nodo-segno"><Segno di={id} lato={stretta ? 19 : 24} /></span>
              <span className="ag-nodo-nome">{nomi[id]}</span>
            </button>
          ))}
        </>
      )}
    </div>
  );
});
export default Mappa;
