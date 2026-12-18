import {useState} from 'react'
import AgreementBridge from './AgreementBridge'

const scenarios = {
  draft:{status:'DRAFT', payment:'UNPAID', version:'V02', reasons:['Both companies must review this transaction.'], exporter:false, buyer:false, actions:['Review transaction', 'Preview rebind']},
  awaiting:{status:'AWAITING_CONFIRMATIONS', payment:'UNPAID', version:'V02', reasons:['Buyer confirmation is pending.'], exporter:true, buyer:false, actions:['Review transaction']},
  confirmed:{status:'BOTH_PARTIES_CONFIRMED', payment:'UNPAID', version:'V02', reasons:[], exporter:true, buyer:true, actions:[]},
  stale:{status:'REVALIDATION_REQUIRED', payment:'UNPAID', version:'V01', reasons:['Selected instruction is superseded.', 'Previous attestations refer to an older agreement epoch.'], exporter:false, buyer:false, actions:['Preview rebind']},
  hold:{status:'REVIEW_HOLD', payment:'UNPAID', version:'V02', reasons:['An authorized instruction change is under review.'], exporter:false, buyer:false, actions:[]},
  initiated:{status:'BOTH_PARTIES_CONFIRMED', payment:'INITIATED', version:'V02', reasons:['Editing and rebinding are unavailable after initiation.'], exporter:true, buyer:true, actions:[]},
  paid:{status:'BOTH_PARTIES_CONFIRMED', payment:'PAID_REPORTED', version:'V02', reasons:['Payment is reported by a user.'], exporter:true, buyer:true, actions:[]},
  conflict:{status:'REVALIDATION_REQUIRED', payment:'UNPAID', version:'V02', reasons:['Transaction revision changed. Reload and review the latest details.'], exporter:false, buyer:false, actions:[]},
}
type Scenario = keyof typeof scenarios

export default function TransactionReview() {
  const [scenario, setScenario] = useState<Scenario>('stale')
  const [reviewed, setReviewed] = useState(false)
  const [action, setAction] = useState<string | null>(null)
  const [message, setMessage] = useState('')
  const transaction = scenarios[scenario]
  function reset(next: Scenario) {
    setScenario(next)
    setReviewed(false)
    setAction(null)
    setMessage('')
  }
  return <main>
    <header>PAYTWIN</header>
    <a href="#/app">← Dashboard</a>
    <p role="status">Development fixture · Fictional transaction</p>
    <label>Preview scenario
      <select value={scenario} onChange={event => reset(event.target.value as Scenario)}>
        {Object.keys(scenarios).map(name => <option key={name}>{name}</option>)}
      </select>
    </label>
    <h1>Transaction review</h1>
    <div className="grid gap-6 lg:grid-cols-2">
      <section>
        <h2>Invoice DEMO-1042</h2>
        <dl>
          <dt>Amount</dt><dd className="font-mono">12,500.00 USD</dd>
          <dt>Payment state</dt><dd>{transaction.payment}</dd>
          <dt>Transaction revision</dt><dd>{scenario === 'conflict' ? 8 : 7}</dd>
          <dt>Selected instruction</dt><dd>{transaction.version}</dd>
          <dt>Current agreed instruction</dt><dd>V02</dd>
          <dt>Current agreement epoch</dt><dd>2</dd>
          <dt>Selected instruction fingerprint</dt><dd className="font-mono break-all">DEMO-FINGERPRINT-{transaction.version}</dd>
        </dl>
        <p>Confirm the invoice, amount and instruction details before submitting a fresh attestation.</p>
      </section>
      <section>
        <h2>Validation result</h2>
        <AgreementBridge state={scenario === 'stale' ? 'revalidation' : scenario === 'confirmed' ? 'agreed' : 'pending'}/>
        <p role="status">{transaction.status.replaceAll('_', ' ')}</p>
        <p>Sample checked time — 18 December 2026, 06:00 UTC</p>
        <ul>{transaction.reasons.map(reason => <li key={reason}>{reason}</li>)}</ul>
        <h2>Company attestations</h2>
        <p>Exporter — {transaction.exporter ? 'Confirmed revision 7 · V02 · epoch 2' : 'Fresh confirmation required'}</p>
        <p>Buyer — {transaction.buyer ? 'Confirmed revision 7 · V02 · epoch 2' : 'Fresh confirmation required'}</p>
        {scenario === 'confirmed' && <p>Both attestations match this transaction revision, instruction fingerprint and agreement epoch.</p>}
        {scenario === 'conflict' && <button onClick={() => reset('draft')}>Load fresh fixture</button>}
        {transaction.actions.length > 0 && <>
          <label className="flex gap-3 items-start">
            <input className="w-auto" type="checkbox" checked={reviewed}
              onChange={event => {setReviewed(event.target.checked); setAction(null); setMessage('')}}/>
            I reviewed this invoice, amount, instruction and agreement epoch.
          </label>
          {transaction.actions.map(item => <button className="mr-3" key={item} disabled={!reviewed}
            onClick={() => setAction(item)}>{item}</button>)}
        </>}
        {action && <div role="group" aria-label="Confirm transaction action">
          <h2>{action}</h2>
          <p>Transaction revision 7 · {action === 'Preview rebind' ? 'V02 · DEMO-FINGERPRINT-V02' : transaction.version + ' · DEMO-FINGERPRINT-' + transaction.version} · epoch 2</p>
          {action === 'Preview rebind' && <p>Rebinding requires new attestations from both companies.</p>}
          <button onClick={() => {setMessage('Action preview prepared. Live submission requires the connected backend.'); setAction(null); setReviewed(false)}}>Confirm preview</button>
          <button onClick={() => setAction(null)}>Cancel</button>
        </div>}
        <p role="status">{message}</p>
      </section>
    </div>
  </main>
}
