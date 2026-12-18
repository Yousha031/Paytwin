import {useState} from 'react'

const initialNotifications = [
  {id:'change', title:'V03 needs buyer review', detail:'Exporter authorization is recorded.', href:'#/app/changes/demo', read:false, delivery:'Provider accepted'},
  {id:'transaction', title:'Transaction needs revalidation', detail:'Invoice DEMO-1042 references a superseded instruction.', href:'#/app/transactions/demo', read:false, delivery:'Queued'},
  {id:'failed', title:'Email delivery failed', detail:'The in-app notification remains available.', href:'#/app/changes/demo', read:true, delivery:'Failed'},
]
const events = [
  {time:'2026-12-18T06:00:00Z', actor:'Exporter requester · Sample Exporter', action:'Proposed V03', detail:'Bank changed from Fictional Bank B to Fictional Bank C. Request revision 1.'},
  {time:'2026-12-18T06:02:00Z', actor:'Exporter reviewer · Sample Exporter', action:'Authorized V03', detail:'Review hold activated. Agreement epoch advanced to 2.'},
  {time:'2026-12-18T06:02:01Z', actor:'System', action:'Marked transaction for revalidation', detail:'Invoice DEMO-1042 requires fresh confirmation against the current agreement.'},
  {time:'2026-12-18T06:02:02Z', actor:'Notification service', action:'Queued buyer email', detail:'Notification available in the buyer inbox.'},
  {time:'2026-12-18T06:03:00Z', actor:'Notification service', action:'Provider accepted email', detail:'Provider acceptance recorded. Inbox receipt requires external verification.'},
]

export default function Activity({audit = false}: {audit?: boolean}) {
  const [notifications, setNotifications] = useState(initialNotifications)
  const [unreadOnly, setUnreadOnly] = useState(false)
  const unread = notifications.filter(item => !item.read).length
  const visible = notifications.filter(item => !unreadOnly || !item.read)
  return <main>
    <header>PAYTWIN</header>
    <nav aria-label="Activity navigation" className="flex flex-wrap gap-6">
      <a href="#/app">Dashboard</a>
      <a href="#/app/notifications" aria-current={audit ? undefined : 'page'}>Notifications</a>
      <a href="#/app/audit" aria-current={audit ? 'page' : undefined}>Audit history</a>
    </nav>
    <p role="status">Development fixture · Fictional activity</p>
    <h1>{audit ? 'Audit history' : 'Notifications'}</h1>
    {audit ? <section>
      <h2>Sample exporter–buyer relationship</h2>
      <p>Times shown in UTC, oldest first.</p>
      <ol className="space-y-6">
        {events.map(event => <li key={event.time}>
          <time dateTime={event.time}>{event.time.replace('T', ' ').replace('Z', ' UTC')}</time>
          <h3 className="font-bold">{event.action}</h3>
          <p>{event.actor}</p><p>{event.detail}</p>
        </li>)}
      </ol>
    </section> : <>
      <p aria-live="polite">{unread} unread in this preview</p>
      <label className="flex gap-3 items-start">
        <input className="w-auto" type="checkbox" checked={unreadOnly} onChange={event => setUnreadOnly(event.target.checked)}/>
        Show unread only
      </label>
      <p>Read status is temporary in this preview. Live persistence requires the notification API.</p>
      <div className="grid gap-4">
        {visible.map(item => <section key={item.id}>
          <h2>{item.title}</h2>
          <p>{item.read ? 'Read' : 'Unread'} · Email — {item.delivery}</p>
          <p>{item.detail}</p>
          {item.delivery === 'Provider accepted' && <p>The provider accepted the message. Recipient inbox receipt is unverified.</p>}
          <a className="cta mr-3" href={item.href}>Open review</a>
          <button onClick={() => setNotifications(current => current.map(notification =>
            notification.id === item.id ? {...notification, read:!notification.read} : notification))}>
            Mark {item.read ? 'unread' : 'read'}
          </button>
        </section>)}
        {visible.length === 0 && <section><h2>All caught up</h2><p>No unread notifications in this preview.</p></section>}
      </div>
    </>}
  </main>
}
