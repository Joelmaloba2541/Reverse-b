# Reverse Browse (Data Reverse Call) — Safaricom Product Proposal

**Prepared:** 15 December 2026  
**Version:** 1.0 (Simulation)  
**Product:** Reverse Browse (browse on someone else's charge)  
**Audience:** Safaricom (Customer Care / Product / Innovation / Partnerships)

## 1. Executive summary
Reverse Browse is a Safaricom-style service that allows a customer to browse the internet when they have no data bundle by having the browsing cost charged to another person, organization, or sponsor — similar to **Reverse Call**, but for mobile data.

This package includes a working software simulation, privacy-by-design controls, sponsor/ISP reporting, and pilot sign-up materials for presentation at a Safaricom Customer Care shop.

## 2. Problem
Many Safaricom customers run out of data at critical moments (job applications, school portals, health information, government services, contacting family). A willing parent, employer, NGO, or business may want to pay for that specific browsing session, but there is no simple, consented, auditable “browse on my charge” flow.

## 3. Proposed solution
Reverse Browse enables a data session where the payer is not the browsing customer. The user requests access (USSD/MySafaricom/app/low-data web), the payer approves or a sponsor offer is accepted, Safaricom applies a scoped sponsored data bundle/policy, and the user browses with a visible meter showing who pays, what is covered, remaining MB, and expiry. The session can be stopped by the user at any time.

## 4. Customer journey
1. **Request:** User dials USSD / opens MySafaricom / low-data page and selects Reverse Browse.
2. **Consent & scope:** User sees who pays, covered sites/apps, data cap, expiry; accepts/declines/limits scope.
3. **Approval:** Payer/sponsor approves amount/scope (or campaign auto-applies under rules).
4. **Browse:** Sponsored policy/bundle is applied only to approved scope; meter shows remaining data.
5. **End/settle:** Ends on cap/expiry/user stop/revoke; settlement record and aggregate reports created.

## 5. Use cases
- Parent/guardian pays for a student's learning portal access.
- Employer/NGO pays for approved work/health/government sites.
- Safaricom Foundation/partners sponsor essential-service access.
- Business promotion (opt-in) sponsors a small bundle for approved service.
- Emergency gift bundle code or benefactor-paid session.

## 6. Product controls (requirements met)
- **Clear sponsor/data meter:** payer/sponsor, covered activity, used/remaining/total MB, expiry, status.
- **User consent and control:** optional; accept/decline/stop; choose allowed apps/sites; consent events logged (no browsing history).
- **Sponsor rules & spending limits:** budget MB/KES, per-user cap, start/end time, eligibility, approved domains/apps, max impressions/uses, status.
- **Fair-use/fraud protection:** coarse-signal checks (unusual volume, rapid repeats, capped/expired reuse, voucher abuse patterns); aggregate alerts; no URL/personal content inspection.
- **Privacy protections:** no browsing history/URLs/hostnames/device IDs/precise location/personal IDs stored; only SHA-256 hashed anonymous token + coarse totals/categories; aggregate-only sponsor/ISP views; no sale of identifiable browsing data.
- **Low-data access:** zero-JS `/lite/` page and simulated USSD/text endpoint `/lite/ussd/`.
- **Flexible sponsorship options:** service-specific, fixed bundle, group/eligibility, ad-sponsored, gift voucher, person-to-person “Please Browse Me” request.
- **Support/disputes:** missing data, failed session, unexpected charge, inappropriate sponsor content.
- **Accessibility/language:** mobile-friendly, keyboard/screen-reader labels, high-contrast/large-text, language selector, low-data page.
- **Dashboards:** aggregate sponsor/ISP usage/cost/performance/availability; no individual browsing activity.

## 7. Privacy & data protection
**Collected (minimum):** anonymous token hash; campaign/session IDs; consent choice; selected allowed apps/sites; coarse usage totals (MB) and coarse category; timestamps; aggregate counters; support message submitted by user.

**Not collected:** browsing history, visited URLs/hostnames, page content, search terms, precise location, contacts, device identifiers, national ID, M-PESA PIN.

**Sharing:** sponsors/ISPs receive aggregate reports only. No identifiable browsing data shared or sold.

## 8. Safaricom integration points (pilot)
| Component | Role |
|---|---|
| USSD / MySafaricom / App | Customer entry point for request/approve/redeem/check/stop |
| Consent & policy engine | Applies sponsored policy only to approved scope after consent |
| Data bundle/charging | Creates/charges sponsored bundles, enforces cap/expiry, settles |
| SMS/notifications | Approval/receipt/expiry/low-balance/stop notifications |
| Fraud/risk | Velocity checks, limits, voucher abuse detection, audit logs |
| Reporting/BI | Aggregate campaign/settlement reports (privacy-safe) |

## 9. Pilot rollout
- **Phase 0 Demo (1-2 weeks):** internal demo using this simulation.
- **Phase 1 Closed pilot (4-8 weeks):** limited users/shops, capped budgets, essential services, USSD + low-data page.
- **Phase 2 Controlled launch (8-12 weeks):** person-to-person requests, gift codes, partner sponsors.
- **Phase 3 Scale:** broader segments, more sponsors, MySafaricom integration.

## 10. KPIs
Sponsored sessions started/completed, MB sponsored, privacy-safe unique beneficiaries, cost per session, opt-in/decline/stop rates, dispute rate/resolution time, fraud alert rate, availability/latency, pilot sign-ups/satisfaction.

## 11. Risks & mitigations
- **Unexpected charges:** visible meter, explicit consent, caps, expiry, stop, receipts/SMS, disputes.
- **Fraud/abuse:** rate limits, coarse anomaly detection, per-user caps, campaign budgets, voucher one-time/expiry, audit events.
- **Privacy concern:** no browsing history; hashed token; aggregate-only views; clear notice; no data sale.
- **Low-end devices:** USSD + zero-JS low-data page.
- **Inappropriate content:** sponsor rules, reporting channel, campaign disable controls.

## 12. Simulation deliverables
- Working Django + React simulation (offers, meter, consent/scope/stop, voucher redeem, sponsor request, support, dashboards).
- Low-data page `/lite/` and USSD simulation `/lite/ussd/`.
- Admin auto-created on run/migrate: **admin / admin** (simulation only).
- PDFs: proposal, customer-care handout, willing-user sign-up form, deployment guide.

*Disclaimer: Simulation/proposal for Safaricom consideration. Not affiliated with or endorsed by Safaricom. No real customer data, mobile money, USSD gateway, or network charging is connected.*
