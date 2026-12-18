import AgreementBridge from './AgreementBridge'

type Instruction = {version: string; status: string; bank: string; account: string}
type Relationship = {
  company: string
  actions: string[]
  agreed: Instruction
  pending: Instruction | null
  history: Instruction[]
  affectedTransactions: number
}

const agreed = {version:'V02', status:'Agreed', bank:'Fictional Trade Bank B', account:'•••• 2846'}
const example: Relationship = {
  company:'Sample exporter and buyer',
  actions:['Review proposed V03'],
  agreed,
  pending:{version:'V03', status:'Awaiting buyer acceptance', bank:'Fictional Trade Bank C', account:'•••• 6173'},
  history:[agreed, {version:'V01', status:'Superseded', bank:'Fictional Trade Bank A', account:'•••• 4821'}],
  affectedTransactions:2,
}

export function RelationshipWorkspace({route, data}: {route: string; data: Relationship}) {
  const instructions = route === '#/app/instructions'
  return <main>
    <header>PAYTWIN</header>
    <nav aria-label="Workspace navigation" className="flex flex-wrap gap-6">
      <a href="#/app" aria-current={instructions ? undefined : 'page'}>Dashboard</a>
      <a href="#/app/instructions" aria-current={instructions ? 'page' : undefined}>Instructions</a>
      <a href="#/app/review-email">Review email</a>
      <a href="#/app/changes/demo">Review change</a>
      <a href="#/app/transactions/demo">Transactions</a>
      <a href="#/app/notifications">Notifications</a>
      <a href="#/app/audit">Audit history</a>
      <a href="#/fixtures">Response examples</a>
    </nav>
    <p role="status">Development fixture · Fictional data</p>
    <h1>{instructions ? 'Instructions' : 'Relationship dashboard'}</h1>
    <p>{data.company}</p>
    <div className="grid gap-4 md:grid-cols-2">
      {!instructions && <section>
        <h2>Needs your action</h2>
        {data.actions.length
          ? <ul>{data.actions.map(action => <li key={action}>{action}</li>)}</ul>
          : <p>No actions assigned.</p>}
        <a className="cta" href="#/app/instructions">View instructions</a>
      </section>}
      <section>
        <h2>Agreed version</h2>
        <AgreementBridge state="agreed"/>
        <InstructionDetails instruction={data.agreed}/>
      </section>
      {instructions ? <>
        <section>
          <h2>Pending change</h2>
          {data.pending ? <InstructionDetails instruction={data.pending}/> : <p>No pending changes.</p>}
        </section>
        <section className="md:col-span-2">
          <h2>Version history</h2>
          {data.history.length ? <ol className="space-y-4">
            {data.history.map(item => <li key={item.version}><InstructionDetails instruction={item}/></li>)}
          </ol> : <p>No versions recorded.</p>}
        </section>
      </> : <section>
        <h2>Transactions to review</h2>
        <p>{data.affectedTransactions} affected</p>
      </section>}
    </div>
  </main>
}

function InstructionDetails({instruction}: {instruction: Instruction}) {
  return <dl>
    <dt>Version</dt><dd><strong>{instruction.version}</strong> · {instruction.status}</dd>
    <dt>Bank</dt><dd>{instruction.bank}</dd>
    <dt>Account</dt><dd className="font-mono">{instruction.account}</dd>
  </dl>
}

export function useRelationshipExample() {
  return example
}
