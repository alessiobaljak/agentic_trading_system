'use client';

import { useState, type ReactNode } from 'react';
import { giornoBreve } from '../lib/conti';
import { useRegistroForex, type EsitoForex, type ProvaForex } from '../lib/registroForex';
import { domande, pagina } from './aggiunte';
import Agenti from './agenti/Agenti';
import type { Area } from './aree';
import { Pannello } from './comuni/Pannello';
import { ContoDomande, Passato } from './domande/Domande';

/**
 * L'area Forex (sessione «trading forex», dal 1° gennaio 2027), con le stesse pagine delle altre due. Non ha ancora una strategia nel paper: «Strategie» lo dice e mostra a che punto è la ricerca, i «Dettagli»
 * arriveranno con la prima strategia. Le prove si leggono dal registro nel repository (lib/registroForex.ts). Quando la sessione del forex avrà conti suoi li mette in `components/forex/`.
 */
const NOMI: Record<EsitoForex, string> = { passa: 'passa', no: 'no', ferma: 'manca il dato', conferma: 'confermata', 'in corso': 'in corso' };
const CLASSI: Record<EsitoForex, string> = { passa: 'passa', no: 'no', ferma: '', conferma: 'quasi', 'in corso': 'corso' };

function Elenco({ prove, titolo, quante }: { prove: ProvaForex[]; titolo: string; quante: number }) {
  const [mostra, setMostra] = useState(quante);
  return (
    <Pannello titolo={titolo} destra={`${prove.length}`}>
      <ul className="fx-prove">
        {prove.slice(0, mostra).map((p) => (
          <li key={p.numero}>
            <span><b>{p.numero}</b> {p.idea}<small>{[giornoBreve(p.data), p.tipo, p.perche].filter(Boolean).join(' · ')}</small></span>
            <span className={`ag-esito ${CLASSI[p.esito]}`}>{NOMI[p.esito]}</span>
          </li>
        ))}
      </ul>
      {prove.length > mostra && <button type="button" className="cr-link" onClick={() => setMostra((m) => m + 20)}>Mostra altre {Math.min(20, prove.length - mostra)}</button>}
    </Pannello>
  );
}

const Attesa = ({ errore }: { errore: boolean }) => <p className="cr-nota">{errore ? 'Non riesco a leggere le prove da GitHub: riprovo da solo fra un minuto.' : 'Leggo le prove…'}</p>;

function Strategie() {
  const { prove, letto, errore } = useRegistroForex();
  if (!letto) return <Attesa errore={errore} />;
  const conta = (e: EsitoForex) => prove.filter((p) => p.esito === e).length;
  const passate = prove.filter((p) => p.esito === 'passa');
  return (
    <>
      <div className="ag-testa">
        <h1>Ancora nessuna strategia nel paper</h1>
        <p>Una strategia entra qui solo se guadagna in ogni anno del 2016-2024, il revisore la conferma e regge anche il 2025-2026. Tutto con soldi finti.</p>
      </div>
      <div className="cr-riquadri">
        <div className="cr-riquadro"><span>Prove fatte</span><b>{prove.length}</b></div>
        <div className="cr-riquadro"><span>Passano l&apos;esame</span><b>{passate.length}</b></div>
        <div className="cr-riquadro"><span>Non passano</span><b>{conta('no')}</b></div>
        <div className="cr-riquadro"><span>In corso</span><b>{conta('in corso')}</b></div>
        <div className="cr-riquadro"><span>Solo verifiche, o senza dato</span><b>{conta('conferma') + conta('ferma')}</b></div>
      </div>
      {passate.length > 0 && <Elenco prove={passate} titolo="Hanno passato l'esame" quante={10} />}
      <Elenco prove={prove} titolo="Le ultime prove" quante={6} />
    </>
  );
}

function Archivio() {
  const { prove, letto, errore } = useRegistroForex();
  return <><Passato area="forex" />{letto ? <Elenco prove={prove} titolo="Tutte le prove del forex" quante={40} /> : <Attesa errore={errore} />}</>;
}

const icona = (d: ReactNode) => (
  <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" strokeWidth="1.9" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">{d}</svg>
);

export const AREA_FOREX: Area = {
  id: 'forex',
  nome: 'Forex',
  Conto: () => <ContoDomande area="forex" />,
  pagine: [
    { id: 'strategie', nome: 'Strategie', icona: icona(<path d="M3 17l5-6 4 3 5-7 4 4" />), Contenuto: Strategie },
    pagina(() => <Agenti area="forex" battito={null} />),
    domande('forex'),
    { id: 'archivio', nome: 'Archivio', icona: icona(<><path d="M3 4h18v4H3zM5 8v12h14V8M10 12h4" /></>), Contenuto: Archivio },
  ],
};
