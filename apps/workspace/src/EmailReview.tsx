import {useState} from 'react'

const fields = ['Beneficiary', 'Bank', 'Branch', 'Account', 'SWIFT / BIC'] as const
type Field = typeof fields[number]
type Details = Record<Field, string>
const approved: Details = {
  Beneficiary:'Sample Exporter', Bank:'Fictional Bank A', Branch:'Sample Branch A',
  Account:'DEMO-004821', 'SWIFT / BIC':'DEMOONLY',
}
const extracted: Details = {
  ...approved, Bank:'Fictional Bank B', Branch:'Sample Branch B',
}
const source = 'Sample email for frontend testing only.\nPlease change the bank to Fictional Bank B and the branch to Sample Branch B.\nOther details remain unchanged.'

export default function EmailReview() {
  const [details, setDetails] = useState<Details>({...extracted})
  const [unavailable, setUnavailable] = useState(false)
  const [reviewed, setReviewed] = useState(false)
  const [prepared, setPrepared] = useState(false)
  const changes = fields.filter(field => details[field] !== approved[field])
  function update(field: Field, value: string) {
    setDetails(current => ({...current, [field]:value}))
    setReviewed(false)
    setPrepared(false)
  }
  function fallback() {
    setUnavailable(true)
    setDetails({Beneficiary:'', Bank:'', Branch:'', Account:'', 'SWIFT / BIC':''})
    setReviewed(false)
    setPrepared(false)
  }
  return <main>
    <header>PAYTWIN</header>
    <a href="#/app">← Dashboard</a>
    <p role="status">Development fixture · Fictional details</p>
    <h1>Review payment details</h1>
    <div className="grid gap-6 lg:grid-cols-2">
      <section>
        <h2>Source email</h2>
        <pre className="whitespace-pre-wrap">{source}</pre>
        <button onClick={fallback} disabled={unavailable}>Preview extraction unavailable</button>
        {unavailable && <p role="status">Extraction is unavailable. Enter the details manually and review each field.</p>}
        <h2>Evidence</h2>
        <p>Bank — “Fictional Bank B”</p>
        <p>Branch — “Sample Branch B”</p>
        <p>Beneficiary, account and SWIFT have no explicit values in this email. Their initial values come from the agreed instruction.</p>
      </section>
      <section>
        <h2>{unavailable ? 'Manual entry' : 'Extracted details and corrections'}</h2>
        <form onSubmit={event => {event.preventDefault(); setPrepared(true)}}>
          {fields.map(field => <div key={field}>
            <label>{field}<input value={details[field]} required maxLength={200}
              onChange={event => update(field, event.target.value)}
              aria-describedby={'original-' + fields.indexOf(field)}/></label>
            <p id={'original-' + fields.indexOf(field)}>
              {unavailable ? 'Extraction unavailable' : 'Original review value — ' + extracted[field]}
              {!unavailable && details[field] !== extracted[field] && ' · Corrected by reviewer'}
            </p>
          </div>)}
          <label className="flex gap-3 items-start">
            <input className="w-auto" type="checkbox" checked={reviewed}
              onChange={event => {setReviewed(event.target.checked); setPrepared(false)}}/>
            I reviewed all details against the source and agreed instruction.
          </label>
          <button disabled={!reviewed || changes.length === 0}>Prepare proposal preview</button>
          {prepared && <p role="status">Proposal preview prepared locally. Submission requires the connected backend.</p>}
        </form>
      </section>
      <section className="lg:col-span-2 overflow-x-auto">
        <h2>Compare with agreed V02</h2>
        <table className="w-full text-left">
          <thead><tr><th>Field</th><th>Agreed</th><th>Proposed</th><th>Change</th></tr></thead>
          <tbody>{fields.map(field => {
            const changed = details[field] !== approved[field]
            return <tr key={field} className={changed ? 'bg-amber-100' : ''}>
              <th className="p-3">{field}</th><td className="p-3 font-mono">{approved[field]}</td>
              <td className="p-3 font-mono">{details[field] || 'Missing'}</td>
              <td className="p-3">{changed ? 'Changed' : 'Unchanged'}</td>
            </tr>
          })}</tbody>
        </table>
      </section>
    </div>
  </main>
}
