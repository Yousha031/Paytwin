import {test} from 'node:test'
import assert from 'node:assert/strict'
import {initialState,transition} from '../src/demo/model.ts'

const now = '2026-12-18T12:00:00Z'
function proposal() {
  const state = initialState()
  return transition(state,{type:'propose',details:{...state.details, bank:'Fictional Bank B'},source:'Sample email'},now)
}
test('requester self-authorization is rejected without modifying state', () => {
  const state = proposal()
  const before = structuredClone(state)
  assert.throws(() => transition(state,{type:'decision',decision:'authorize'},now))
  assert.deepEqual(state,before)
})
test('denial leaves V01 and epoch active', () => {
  const state = {...proposal(), actor:'approver' as const}
  const next = transition(state,{type:'decision',decision:'deny'},now)
  assert.equal(next.active,1)
  assert.equal(next.epoch,1)
  assert.equal(next.hold,false)
})
test('authorization raises epoch once and expiration retains the hold', () => {
  const authorized = transition({...proposal(),actor:'approver'},{type:'decision',decision:'authorize'},now)
  assert.equal(authorized.epoch,2)
  assert.throws(() => transition(authorized,{type:'decision',decision:'authorize'},now))
  const expired = transition(authorized,{type:'decision',decision:'expire'},now)
  assert.equal(expired.hold,true)
  assert.equal(expired.active,1)
})
test('payment initiation blocks edits and rebinding', () => {
  const state = initialState()
  state.transaction.payment = 'INITIATED'
  assert.throws(() => transition(state,{type:'transaction',invoice:'sample',amount:'100.00',currency:'USD'},now))
  assert.throws(() => transition(state,{type:'rebind'},now))
})
test('decimal validation rejects negative and overprecision amounts', () => {
  for (const amount of ['-1','1.001','1e5','0','NaN']) {
    assert.throws(() => transition(initialState(),{type:'transaction',invoice:'sample',amount,currency:'USD'},now))
  }
})
test('authorization invalidates prior attestations even when version stays current', () => {
  const state = {...proposal(),actor:'approver' as const}
  state.transaction.attestations = ['approver','buyer']
  const authorized = transition(state,{type:'decision',decision:'authorize'},now)
  assert.deepEqual(authorized.transaction.attestations,[])
})
