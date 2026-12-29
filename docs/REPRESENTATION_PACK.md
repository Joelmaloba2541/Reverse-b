# Safaricom Customer Care — Representation Pack

**What to take to the shop, what to say, and how the one shared signature document works.**
Print this pack together with the PDFs in `docs/`. Total print: ~6 pages.

> **Simulation only.** This is a customer proposal for Safaricom's consideration. It is not a
> live Safaricom service, and this pack must never be presented as one. Do not collect ID
> numbers, M-PESA PINs, passwords, or Safaricom account credentials from anyone — ever.

---

## 1. The pack (print / carry these)

| # | Document | File | Copies |
|---|----------|------|--------|
| 1 | This Representation Pack (checklist + script + stamp log) | `docs/Representation-Pack.pdf` | 1 |
| 2 | Proposal (full) | `docs/Safaricom-Reverse-Browse-Proposal.pdf` | 1–2 |
| 3 | Customer Care Handout | `docs/Safaricom-Customer-Care-Handout.pdf` | 5–10 (leave-behinds) |
| 4 | **Single shared document, blank paper sheet** | `docs/Single-Shared-Representation-Document.pdf` | 3–5 sheets |
| 5 | Deployment/Demo guide (keep for yourself) | `docs/Deployment-Guide.pdf` | 1 (on phone/laptop) |
| 6 | Phone or laptop with the simulation live | Render URL or `http://localhost:8000` | — |

Before you leave home, open the deployed app and check `/documents` loads and the
signature count is visible. Screenshot the signatures page as backup.

## 2. The ONE shared document — how signing works

There is **one** document (`RB-SAF-REP-2026-01` — *Safaricom Reverse Browse — Customer
Representation & Pilot Support Document*). Many people sign **that same document**:

- **Digitally:** app page `/documents` — name, optional phone (duplicate-check only,
  stored as a one-way hash, never shown), county, role, optional drawn signature,
  consent checkbox. Each signature is appended to the same document.
- **On paper:** print the sheet (`/documents` → *Print sheet*, or
  `Single-Shared-Representation-Document.pdf`). Everyone signs rows on the **same
  printed sheet** — name, phone (optional), county, role, signature, date. One row per person.
- **The living PDF:** app → `/documents` → *Download PDF* always regenerates the single
  document with **every digital signature collected so far** plus blank paper rows.
  Print that PDF when submitting, so the shop receives one complete document.
- **Duplicates:** the same phone/name+county is rejected with “already signed” (HTTP 409).
- **Privacy on the sheet:** only displayed name, county, role and date appear publicly.
  No browsing history, ID numbers, PINs or account details are requested anywhere.

When a paper sheet fills up, start a fresh printed copy of the *same* document
(same reference code) and staple them together; note the total count on the cover letter.

## 3. Two-minute pitch script (at the counter)

> “Good afternoon. I am a Safaricom customer presenting a proposal called
> **Reverse Browse** — like Reverse Call, but for data. When a customer has no bundle,
> a parent, sponsor or organisation can approve a small, scoped data session, and the
> customer browses on their charge with a clear meter showing who pays, what is covered
> and how much is left. I have built a working simulation — may I show you in two minutes?
>
> [Open `/sponsored`, accept an offer, show the meter, stop the session.]
>
> We are asking Safaricom to consider a small pilot. Customers who support the idea are
> signing **one shared document** — here it is. If you are able to receive it, I would be
> grateful for a stamp and signature on my copy so I can show customers it was received.
> Thank you.”

Key privacy line if asked: *“No browsing history is stored or shared. Sponsors and the
network see totals only, and the customer can decline or stop at any time.”*

## 4. Visit checklist

- [ ] Pack printed (table above), pen ×2, folder/clipboard
- [ ] App live on phone/laptop; test one accept + one signature before travelling
- [ ] Ask for the shop-in-charge / customer care lead politely; explain and demo (2 min)
- [ ] Offer handouts; invite willing customers to sign the single document
- [ ] Digital signing: `/documents` on your device, or customer phones
- [ ] Paper signing: same printed sheet circulating — remind: **no ID/PIN/passwords**
- [ ] Ask receiving staff to stamp + sign the *Received by* box (§6) on your copy
- [ ] Fill the stamp log (§5) immediately after — names, time, reference number if given
- [ ] Photograph every signed paper sheet the same day; transcribe paper signatures
      into `/documents`? **No** — paper rows stay on paper; the PDF already includes
      blank rows. Keep originals safe and bring copies next visit.
- [ ] Thank the team; leave handouts + proposal copy; take business-card/contact if offered

## 5. Receiving-stamp log (fill in at the shop)

| Date & time | Shop / location | Received by (name & role) | Stamp ref. no. | Signatures collected so far | Notes |
|---|---|---|---|---|---|
| | | | | | |
| | | | | | |
| | | | | | |

## 6. Received-by box (counts as part of the single document copy you keep)

Received by Safaricom Customer Care: ______________________ (name)
Role: ______________________  Shop: ______________________
Date/time: ______________________  Stamp/reference: ______________________

*Receipt acknowledges delivery of a customer proposal. It is not Safaricom approval
of the product.*

## 7. Likely questions — short honest answers

- **“Is this a Safaricom service already?”** No. It is a customer proposal and a
  simulation we are asking Safaricom to consider for a pilot.
- **“Can you charge my account / reverse my data now?”** No. Nothing is charged and
  no real bundle is applied by this simulation.
- **“What data do you keep?”** Only anonymous session totals in the simulation; on
  this sheet, only the name/county/role you choose to display. No browsing history.
- **“Who pays?”** In the proposal: an approving person/sponsor, under caps they set,
  only for approved sites/apps, expiring automatically.
- **“What if I stop?”** Browsing on the sponsor's charge stops immediately.

## 8. After the visit

1. Update the signature count; download the living PDF (`/documents` → Download PDF).
2. Scan/photograph signed paper sheets; staple originals behind the printed document.
3. Send the follow-up email (§9) within 48 hours with attachments.
4. Log outcome in §5; note any named contact/team referral for the next step
   (Product/Innovation/Partnerships) and ask there — Customer Care shops normally
   cannot approve products, they can only forward them.

## 9. Follow-up email template

Subject: Customer proposal — Reverse Browse pilot consideration (single signed document attached)

> Dear Safaricom Customer Care / Product Innovation Team,
>
> I visited your [shop/location] shop on [date] and presented **Reverse Browse**, a
> customer proposal for reverse-charged mobile data (like Reverse Call, for data),
> with a working simulation at [app URL].
>
> Attached: (1) proposal, (2) handout, (3) the single shared representation document
> signed by [N] customers/representatives, received by [name] at [shop] on [date]
> (stamp ref: [___]).
>
> I kindly request that this be forwarded for consideration as a possible small pilot.
> I am available to demo and to provide the source/simulation. Thank you.
>
> [Your full name] · [phone] · [email]

## 10. Cover letter (attach in front of the signed single document)

Use the §9 template on paper/letterhead with: title, reference code
`RB-SAF-REP-2026-01`, date, shop received-by details from §6, total signature count
(digital + paper), and your contact details. One letter, one document, all signatures.
