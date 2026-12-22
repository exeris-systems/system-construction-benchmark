---
title: "Anti-requirements"
type: reference
visibility: public
owning-repo: system-construction-benchmark
status: active
last-verified: 2026-12-22
---

# Anti-requirements

These properties are not required of the system, and none of them is checked. They are of two kinds.

## User-visible

Properties that a user of the system would notice.

- Management or analytical reports, exports, and dashboards.
- Login through an external identity provider.
- i18n.
- Compliance with any regulation, or a compliance audit. Regulations are cited as provenance only (`domain-profile.md` §9).
- Data retention and erasure: no retention schedule, deletion on request, or pseudonymisation of history.
- Backups.
- High availability or multi-node deployment.
- User accounts, sign-up, passwords, or user management. Staff identities are issued outside the system; each request carries a signed token.
- Notifying people by e-mail, text message, or phone. Domain events go only to the event webhook.
- Route planning or automatic choice of a drone. The system validates the dispatcher's choice and never makes it.
- Remote piloting or real-time flight control. Flight control is on the drone (`domain-profile.md` §2).
- Weather data or forecasts.
- Billing, invoicing, or pricing of deliveries and inspections.
- Onboarding of new operating companies or management of tenants through the system.

## Technical

Properties of how the system is built.

- Autoscaling.
- A second-level cache.
- A message broker, queue, or coordinator. Every boundary is HTTP (`domain-profile.md` §3).
- Geometric or geospatial computation. Position is a location or a corridor; coordinates, if present, are descriptive (`domain-profile.md` §4, §6).
- Throughput or latency at the declared scale. Scale is data context (`domain-profile.md` §7); no fleet-scale load is applied while behaviour is checked.
