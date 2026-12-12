# Lab 4 — Architecture

The model is one text file: [workspace.dsl](workspace.dsl) (Structurizr DSL). Both pictures below are **views of that
one model**, exported from it.

## System context view

![System context view](context.svg)

## Container view

![Container view](containers.svg)

| Container | Technology | What it is responsible for |
|---|---|---|
| **Web App** | HTML, JavaScript | the pages that students and lab assistants see; no business rules |
| **API** | Python | every business rule: active loan limit, available quantity, and the `Loan` life cycle |
| **Database** | SQLite | everything the system must remember, including e-mails waiting to be sent |

## ADR-001 — E-mails are stored first and sent later

**Status:** accepted

**Context.** When a student submits a loan request, the lab assistant must be notified by e-mail (`UC2`, step 6). The e-mail service is an external system and can be slow or temporarily unavailable. Extension `6a` requires that the loan request is still saved and the e-mail is sent later.

**Decision.** The API does not call the E-mail Service while the student waits. Instead, it writes the notification into the `outbox` table in the same database transaction as the `Loan`. A background job inside the API sends stored e-mails, marks them as sent, and retries on failure.

**Consequences.**

- ✓ A loan request is never lost or refused because of an e-mail outage.
- ✓ The API response to the student is fast and does not block on an external service.
- ✗ The lab assistant may receive the notification with a short delay.
- ✗ Adds one more table (`outbox`) and a background job that must be monitored.
- ✗ An e-mail may be sent twice if the job crashes after sending but before marking the row as sent.

**Alternatives that were rejected.** Sending the e-mail synchronously inside the request is simpler, but fails or hangs whenever the E-mail Service is down. Publishing to a separate message broker is reliable, but adds another container to deploy and monitor for a small department system.
