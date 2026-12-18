# M04 email extraction and review

Use a Supabase Bearer session. Each POST requires Idempotency-Key. Reuse it for
transport retries. Use a fresh key to request a new model attempt after failure.

1. POST /extractions with email_text (1–20,000 Unicode code points) and relationship_id.
   The relationship can be omitted when there is exactly one accessible relationship.
   The email goes to Groq and is stored in the private extraction record. Use fictional data.
2. GET /extractions/{id} returns the original text, suggestions, evidence and saved
   review to the creator. Highlight quotes using Unicode code points and exclusive
   end offsets. The backend drops missing, repeated, conflicting and malformed
   evidence. A unique substring alone does not establish the correct field meaning.
3. Show editable suggestions separately from the original. PARTIAL requires checking
   omissions and ambiguity notes. INVALID or UNAVAILABLE allows manual entry.
   Use M03 instruction-preview for edits before saving.
4. POST /extractions/{id}/review with complete reviewed_fields. One final review
   is saved per run with actor, time, changed field names and normalized fingerprint.
   A second independent review returns 409. Start another run to revise a saved review.
   Neither endpoint submits a change or approves an instruction.

## Synthetic evaluation

Run backend/evaluate.py with the backend environment to repeat 16 live requests.
The fixed final four cases are held out. Results are stored in backend/evaluation.json.
On December 17, GPT-OSS 120B via Groq with prompt groq-1 matched 64 of 66 expected
non-null fields after normalization (97.0%). Zero of 64 retained predictions disagreed
with labels. Required missing-field sets matched on 15 of 16 emails. The routing
and SWIFT examples each needed one correction. All four held-out cases matched.
Median provider and validation latency was 740.5 ms. These short, mostly templated
fictional examples cannot establish accuracy on real correspondence.

Local PostgreSQL tests use synthetic authenticated sessions. Live Groq was tested
separately. Two-user hosted verification and Person 2's UI integration remain pending.
