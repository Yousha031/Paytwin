import {useState} from 'react'

const scenarios = {
  authorization:{status:'Awaiting exporter authorization', hold:false, epoch:1, actions:['Authorize V03', 'Deny V03'], actor:'Exporter reviewer'},
  acceptance:{status:'Awaiting buyer acceptance', hold:true, epoch:2, actions:['Accept V03', 'Reject V03'], actor:'Buyer reviewer'},
  agreed:{status:'Agreed', hold:false, epoch:2, actions:[], actor:'Buyer reviewer'},
  denied:{status:'Denied', hold:false, epoch:1, actions:[], actor:'Exporter reviewer'},
  rejected:{status:'Rejected', hold:true, epoch:2, actions:['Confirm keep V02'], actor:'Buyer reviewer'},
  expired:{status:'Expired after authorization', hold:true, epoch:2, actions:['Confirm keep V02'], actor:'Exporter reviewer'},
  stale:{status:'State changed during review', hold:true, epoch:3, actions:[], actor:'Buyer reviewer'},
  recovery:{status:'Keep-current recovery pending', hold:true, epoch:2, actions:['Confirm keep V02'], actor:'Exporter reviewer'},
  recovered:{status:'Both companies confirmed keep-current', hold:false, epoch:2, actions:[], actor:'Exporter reviewer'},
}
type Scenario = keyof typeof scenarios
export default function ChangeReview() {
  const [scenario, setScenario] = useState<Scenario>('authorization')
  const [reviewed, setReviewed] = useState(false)
  const [decision, setDecision] = useState<string | null>(null)
  const [message, setMessage] = useState('')
  const current = scenarios[scenario]
  const active = scenario === 'agreed' ? 'V03' : 'V02'
  function reset(next: Scenario) {
    setScenario(next)
    setReviewed(false)
    setDecision(null)
    setMessage('')
  }
  return <main>
    <header>PAYTWIN</header>
    <a href="#/app">← Dashboard</a>
    <p role="status">Development fixture · Fictional decision states</p>
    <label>Preview scenario
      <select value={scenario} onChange={event => reset(event.target.value as Scenario)}>
        {Object.keys(scenarios).map(name => <option key={name}>{name}</option>)}
      </select>
    </label>
    <h1>Review instruction change</h1>
    <p>{current.status}</p>
    <p>Viewing as {current.actor}. This scenario represents actions returned for that reviewer.</p>
    <div className="grid gap-6 lg:grid-cols-2">
      <section>
        <h2>Agreement</h2>
        <dl>
          <dt>Current version</dt><dd>{active}</dd>
          <dt>Agreement epoch</dt><dd>{current.epoch}</dd>
          <dt>Review hold</dt><dd>{current.hold ? 'Active' : 'Clear'}</dd>
          <dt>Request revision</dt><dd>{scenario === 'stale' ? 8 : 7}</dd>
        </dl>
        {current.hold && <p>Transactions need review while the hold is active.</p>}
        {scenario === 'recovered' && <p>V02 remains agreed. Existing transaction attestations still require fresh review.</p>}
        {scenario === 'recovery' && <p>Buyer confirmation is recorded for V02 at epoch 2. Exporter confirmation is pending.</p>}
        {scenario === 'stale' && <><p role="alert">Reload the latest request and review it before making a decision.</p>
          <button onClick={() => reset('acceptance')}>Load fresh fixture</button></>}
      </section>
      <section>
        <h2>Proposed V03</h2>
        <p className="font-mono">Fingerprint — DEMO-FINGERPRINT-V03</p>
        <p>Sample expiry — 20 December 2026, 12:00 UTC. The server determines whether the request has expired.</p>
        <table className="w-full text-left"><caption>Changed fields</caption>
          <thead><tr><th>Field</th><th>V02</th><th>V03</th></tr></thead>
          <tbody><tr className="bg-amber-100"><th>Bank</th><td>Fictional Bank B</td><td>Fictional Bank C</td></tr></tbody>
        </table>
        {current.actions.length > 0 && <>
          <label className="flex gap-3 items-start">
            <input className="w-auto" type="checkbox" checked={reviewed}
              onChange={event => {setReviewed(event.target.checked); setDecision(null); setMessage('')}}/>
            I reviewed the exact version and changed fields.
          </label>
          {current.actions.map(action => <button key={action} className="mr-3" disabled={!reviewed}
            onClick={() => {setDecision(action); setMessage('')}}>{action}</button>)}
        </>}
        {decision && <div role="group" aria-label="Confirm decision">
          <h2>Confirm {decision}</h2>
          <p>This decision references {decision === 'Confirm keep V02' ? 'V02 · DEMO-FINGERPRINT-V02' : 'V03 · DEMO-FINGERPRINT-V03'}, epoch {current.epoch}, request revision 7.</p>
          {decision === 'Confirm keep V02' && <p>Recovery requires fresh confirmation from both companies for this exact version and epoch.</p>}
          <button onClick={() => {setDecision(null); setReviewed(false); setMessage('Decision preview prepared. Live submission requires the connected backend.')}}>Confirm preview</button>
          <button onClick={() => setDecision(null)}>Cancel</button>
        </div>}
        <p role="status">{message}</p>
      </section>
    </div>
  </main>
}
