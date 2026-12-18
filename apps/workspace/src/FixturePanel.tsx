import {useEffect, useState} from 'react'
import {ApiError} from './api/client'
import {examples, readExample} from './api/fixtures'
import {RelationshipWorkspace, useRelationshipExample} from './RelationshipWorkspace'
import EmailReview from './EmailReview'
import ChangeReview from './ChangeReview'
import TransactionReview from './TransactionReview'
import Activity from './Activity'

export default function FixturePanel() {
  const [result, setResult] = useState('')
  const [route, setRoute] = useState(location.hash)
  const data = useRelationshipExample()
  useEffect(() => {
    const update = () => setRoute(location.hash)
    window.addEventListener('hashchange', update)
    return () => window.removeEventListener('hashchange', update)
  }, [])
  async function select(name: string) {
    setResult('')
    if (!Object.hasOwn(examples, name)) return
    try {
      setResult(JSON.stringify(await readExample(name as keyof typeof examples), null, 2))
    } catch (error) {
      setResult(error instanceof ApiError ? `${error.status} ${error.code}\n${error.message}` : 'Fixture failed.')
    }
  }
  if (route === '#/app/review-email') return <EmailReview/>
  if (route === '#/app/changes/demo') return <ChangeReview/>
  if (route === '#/app/transactions/demo') return <TransactionReview/>
  if (route === '#/app/notifications') return <Activity key="notifications"/>
  if (route === '#/app/audit') return <Activity key="audit" audit/>
  if (route === '#/app' || route === '#/app/instructions') {
    return <RelationshipWorkspace route={route} data={data}/>
  }
  return <main>
    <h1>Development fixtures</h1>
    <a className="cta" href="#/app">Open relationship dashboard</a>
    <p>Fictional response examples. Live API and sign-in are disabled in this mode.</p>
    <label>Response example
      <select defaultValue="" onChange={event => void select(event.target.value)}>
        <option value="">Choose an example</option>
        {Object.keys(examples).map(name => <option key={name}>{name}</option>)}
      </select>
    </label>
    <pre role="status">{result}</pre>
  </main>
}
