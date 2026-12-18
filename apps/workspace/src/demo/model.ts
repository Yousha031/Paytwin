export type Details = {beneficiary: string; bank: string; branch: string; account: string; swift: string}
export type Actor = 'requester' | 'approver' | 'buyer'
export type Phase = 'NONE' | 'AUTHORIZATION' | 'ACCEPTANCE' | 'AGREED' | 'DENIED' | 'REJECTED' | 'EXPIRED'
export type Event = {id: number; time: string; actor: string; text: string}
export type DemoState = {
  actor: Actor; active: number; epoch: number; revision: number; hold: boolean
  phase: Phase; details: Details; proposed: Details | null; recovery: Actor[]
  source: string; versions: Details[]
  transaction: {invoice: string; amount: string; currency: string; version: number; revision: number; payment: string; attestations: Actor[]}
  savedTransactions: DemoState['transaction'][]
  events: Event[]; unread: number[]
}
export function initialState(): DemoState {
  return {
    actor:'requester', active:1, epoch:1, revision:1, hold:false, phase:'NONE', proposed:null, recovery:[], source:'', versions:[],
    details:{beneficiary:'Sample Exporter Ltd', bank:'Fictional Bank A', branch:'Sample Dhaka Branch', account:'DEMO-004821', swift:'DEMOONLY'},
    transaction:{invoice:'DEMO-1042', amount:'12500.00', currency:'USD', version:1, revision:1, payment:'UNPAID', attestations:[]},
    savedTransactions:[],
    events:[{id:1, time:'2026-12-18T06:00:00Z', actor:'System', text:'PAY-001 / V01 initialized with fictional data.'}], unread:[],
  }
}
export type Command =
  | {type:'actor'; actor:Actor}
  | {type:'propose'; details:Details; source:string}
  | {type:'decision'; decision:'authorize' | 'deny' | 'accept' | 'reject' | 'expire'}
  | {type:'recover'}
  | {type:'transaction'; invoice:string; amount:string; currency:string}
  | {type:'create-transaction'; invoice:string; amount:string; currency:string}
  | {type:'select-transaction'; invoice:string}
  | {type:'rebind'}
  | {type:'attest'}
  | {type:'read'; id:number}

export function transition(state: DemoState, command: Command, now: string): DemoState {
  if (command.type === 'actor') return {...state, actor:command.actor}
  if (command.type === 'read') return {...state, unread:state.unread.filter(id => id !== command.id)}
  if (command.type === 'select-transaction') {
    const selected = state.savedTransactions.find(item => item.invoice === command.invoice)
    if (!selected) throw new Error('Transaction unavailable.')
    return {...state, transaction:structuredClone(selected), savedTransactions:[...state.savedTransactions.filter(item => item.invoice !== selected.invoice),structuredClone(state.transaction)]}
  }
  const next: DemoState = structuredClone(state)
  let text = ''
  const fail = () => {throw new Error('This action is unavailable. Review the latest state.')}
  switch (command.type) {
    case 'propose':
      if (state.actor !== 'requester' || state.hold || ['AUTHORIZATION','ACCEPTANCE'].includes(state.phase)) return fail()
      if (Object.values(command.details).some(value => !value.trim()) ||
        Object.entries(command.details).every(([key,value]) => value === state.details[key as keyof Details])) {
        throw new Error('Complete all fields and change at least one detail.')
      }
      if (!command.source.trim()) throw new Error('Include the source for human review.')
      next.source = command.source
      next.proposed = {...command.details}; next.phase = 'AUTHORIZATION'; next.recovery = []
      text = 'Proposed V' + (state.active + 1)
      break
    case 'decision':
      if (command.decision === 'authorize' || command.decision === 'deny') {
        if (state.actor !== 'approver' || state.phase !== 'AUTHORIZATION') return fail()
        next.phase = command.decision === 'authorize' ? 'ACCEPTANCE' : 'DENIED'
        if (command.decision === 'authorize') {next.hold = true; next.epoch++}
      } else if (command.decision === 'expire') {
        if (!['AUTHORIZATION','ACCEPTANCE'].includes(state.phase)) return fail()
        next.phase = 'EXPIRED'
      } else {
        if (state.actor !== 'buyer' || state.phase !== 'ACCEPTANCE') return fail()
        next.phase = command.decision === 'accept' ? 'AGREED' : 'REJECTED'
        if (command.decision === 'accept' && state.proposed) {
          next.versions.push({...state.details})
          next.details = {...state.proposed}; next.active++; next.hold = false
        }
      }
      text = 'Change decision — ' + command.decision
      break
    case 'recover':
      if (!state.hold || !['REJECTED','EXPIRED'].includes(state.phase) || state.actor === 'requester' || state.recovery.includes(state.actor)) return fail()
      next.recovery.push(state.actor)
      if (next.recovery.length === 2) next.hold = false
      text = 'Confirmed keep V' + state.active + ' at epoch ' + state.epoch
      break
    case 'create-transaction':
    case 'transaction':
      if (command.type === 'transaction' && state.transaction.payment !== 'UNPAID') return fail()
      if (!command.invoice.trim() || !/^\d{1,12}(\.\d{1,2})?$/.test(command.amount) || Number(command.amount) <= 0 ||
          !['USD','EUR','GBP'].includes(command.currency)) throw new Error('Enter an invoice and a positive amount with up to two decimal places.')
      next.transaction = {...state.transaction, invoice:command.invoice, amount:command.amount, currency:command.currency,
        revision:state.transaction.revision + 1, attestations:[]}
      if (state.savedTransactions.some(item => item.invoice === command.invoice) ||
        (command.type === 'create-transaction' && state.transaction.invoice === command.invoice)) throw new Error('Use a unique invoice reference.')
      if (command.type === 'create-transaction') {
        next.savedTransactions.push({...state.transaction})
        next.transaction.version = state.active
        next.transaction.revision = 1
        next.transaction.payment = 'UNPAID'
      }
      text = command.type === 'create-transaction' ? 'Created transaction ' + command.invoice : 'Edited transaction. Fresh attestations required.'
      break
    case 'rebind':
      if (state.transaction.payment !== 'UNPAID' || state.hold) return fail()
      next.transaction.version = state.active; next.transaction.revision++; next.transaction.attestations = []
      text = 'Rebound transaction to V' + state.active
      break
    case 'attest':
      if (state.actor === 'requester' || state.hold || state.transaction.version !== state.active || state.transaction.payment !== 'UNPAID' || state.transaction.attestations.includes(state.actor)) return fail()
      next.transaction.attestations.push(state.actor)
      text = 'Confirmed transaction revision ' + state.transaction.revision + ', V' + state.active + ', epoch ' + state.epoch
      break
  }
  if (command.type === 'decision' && command.decision === 'authorize') next.transaction.attestations = []
  if (command.type === 'decision' && command.decision === 'authorize') {
    next.savedTransactions = next.savedTransactions.map(item => ({...item,attestations:[]}))
  }
  next.revision++
  const id = state.events.length + 1
  next.events.push({id, time:now, actor:state.actor, text})
  next.unread.push(id)
  return next
}
