'use client';

import { useEffect, useState } from 'react';
import { GIRI, prossimaVolta, type AreaAgenti } from '../../lib/agenti';
import { pct, useAdesso } from '../../lib/conti';
import type { VoceQuadro } from './Quadro';

/**
 * Il riassunto a parole in cima alla pagina (30 dicembre 2026, «tipo Jarvis»): quante strategie guadagnano, la migliore e la peggiore, il prossimo passo.
 * «Ascolta» lo legge ad alta voce con la voce italiana del dispositivo (niente servizi esterni).
 */
const saluto = () => {
  const h = Number(new Intl.DateTimeFormat('en-GB', { timeZone: 'Europe/Rome', hour: '2-digit', hourCycle: 'h23' }).format(Date.now()));
  return h < 5 ? 'Buonanotte' : h < 13 ? 'Buongiorno' : h < 18 ? 'Buon pomeriggio' : 'Buonasera';
};
function fra(s: number, aVoce = false): string {
  const [g, h, m] = [Math.floor(s / 86400), Math.floor((s % 86400) / 3600), Math.floor((s % 3600) / 60)];
  if (g >= 2) return `${g} giorni`;
  if (aVoce) return [h + 24 * g ? `${h + 24 * g} ${h + 24 * g === 1 ? 'ora' : 'ore'}` : '', `${m} minuti`].filter(Boolean).join(' e ');
  return `${h + 24 * g}:${String(m).padStart(2, '0')}:${String(Math.floor(s % 60)).padStart(2, '0')}`;
}
/** Il giro della macchina che interessa: la prossima decisione del bot, o l'apertura della borsa. */
const passo = (area: AreaAgenti, adesso: number) => GIRI[area].filter((g) => g.chi === 'macchina').map((g) => ({ nome: g.nome, t: prossimaVolta(g, adesso) })).sort((a, b) => a.t - b.t)[0];

function Prossimo({ area }: { area: AreaAgenti }) {
  const adesso = useAdesso(1000);
  const p = passo(area, adesso);
  return <> {p.nome} fra <b>{fra(p.t - adesso)}</b>.</>;
}

export default function Voce({ area, voci, vivo }: { area: AreaAgenti; voci: VoceQuadro[]; vivo: boolean | null }) {
  const [parla, setParla] = useState(false);
  const [puo, setPuo] = useState(false);
  const [ciao, setCiao] = useState('');
  useEffect(() => {
    setCiao(saluto());
    setPuo('speechSynthesis' in window);
    return () => { if ('speechSynthesis' in window) window.speechSynthesis.cancel(); };
  }, []);
  const con = voci.filter((v) => v.oggi != null).sort((a, b) => b.oggi! - a.oggi!);
  if (!con.length) return <div className="q-voce"><h1>{ciao ? `${ciao}.` : ''} Leggo i conti…</h1></div>;
  const su = con.filter((v) => v.oggi! > 0).length;
  const [prima, ultima] = [con[0], con[con.length - 1]];
  const giorno = area === 'crypto' ? 'oggi' : "nell'ultimo giorno di borsa";
  const quante = con.length === 1 ? `Una sola strategia accesa: ${su ? 'guadagna' : 'non guadagna'} ${giorno}.` : su === 0 ? `Nessuna strategia guadagna ${giorno}.` : su === con.length ? `Tutte le ${con.length} strategie guadagnano ${giorno}.`
    : `${su} strategie su ${con.length} ${su === 1 ? 'guadagna' : 'guadagnano'} ${giorno}.`;
  const salute = vivo == null ? '' : vivo ? '' : area === 'crypto' ? 'Attenzione: il bot non dà segnali.' : 'Attenzione: il servizio non dà segnali.';
  const veri = voci.filter((v) => v.tipo === 'demo' && v.inizio != null);
  const demo = veri.length ? `Sui conti demo, dalla partenza: ${veri.map((v) => `${v.breve} ${pct(v.inizio)}`).join(', ')}.` : '';

  const ascolta = () => {
    const s = window.speechSynthesis;
    if (parla) { s.cancel(); setParla(false); return; }
    const adesso = Date.now() / 1000;
    const p = passo(area, adesso);
    const detto = (x: number | null) => pct(x).replace('−', 'meno ').replace('+', 'più ').replace('%', ' per cento');
    const testo = [`${saluto()}.`, salute, quante, con.length === 1 ? `${prima.breve}, ${detto(prima.oggi)}.` : `La migliore è ${prima.breve}, ${detto(prima.oggi)}. La peggiore è ${ultima.breve}, ${detto(ultima.oggi)}.`,
      veri.length ? `Sui conti demo, dalla partenza: ${veri.map((v) => `${v.breve}, ${detto(v.inizio)}`).join('; ')}.` : '', `${p.nome} fra ${fra(p.t - adesso, true)}.`].join(' ');
    const u = new SpeechSynthesisUtterance(testo);
    u.lang = 'it-IT';
    u.voice = s.getVoices().find((v) => v.lang.startsWith('it')) ?? null;
    u.onend = u.onerror = () => setParla(false);
    s.cancel();
    s.speak(u);
    setParla(true);
  };

  return (
    <div className="q-voce">
      <div>
        <h1>{ciao ? `${ciao}. ` : ''}{salute || quante}</h1>
        <p>
          {salute && `${quante} `}{con.length === 1 ? <><b>{prima.breve} {pct(prima.oggi)}</b>.</> : <>La migliore è <b>{prima.breve} {pct(prima.oggi)}</b>, la peggiore <b>{ultima.breve} {pct(ultima.oggi)}</b>.</>} {demo}<Prossimo area={area} />
        </p>
      </div>
      {puo && (
        <button type="button" className="q-ascolta" onClick={ascolta} aria-pressed={parla}>
          <svg viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
            {parla ? <path d="M7 6v12M17 6v12" /> : <><path d="M4 9.5v5h3.5L12 18.5v-13L7.5 9.5H4z" /><path d="M15.5 9a4 4 0 0 1 0 6M18 6.5a8 8 0 0 1 0 11" /></>}
          </svg>
          {parla ? 'Ferma' : 'Ascolta'}
        </button>
      )}
    </div>
  );
}
