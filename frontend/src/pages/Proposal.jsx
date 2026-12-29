import { FileDown, FileText, Shield, Smartphone, Users, Wifi, CheckCircle2, Building2 } from 'lucide-react'

const docs = [
  { name: 'Safaricom Proposal (PDF)', file: '/docs/Safaricom-Reverse-Browse-Proposal.pdf', desc: 'Full product proposal for Safaricom: problem, solution, flows, privacy, rollout, KPIs.' },
  { name: 'Customer Care Shop Handout (PDF)', file: '/docs/Safaricom-Customer-Care-Handout.pdf', desc: 'Short handout to leave at a Safaricom Customer Care shop.' },
  { name: 'Representation Pack — take to the shop (PDF)', file: '/docs/Representation-Pack.pdf', desc: 'Checklist, pitch script, receiving-stamp log and cover-letter template for the visit.' },
  { name: 'Single Shared Document — blank paper sheet (PDF)', file: '/docs/Single-Shared-Representation-Document.pdf', desc: 'ONE document many people sign: print it and everyone adds their signature to the same sheet. Digital version with all signatures: /documents page.' },
  { name: 'Deployment Guide (PDF)', file: '/docs/Deployment-Guide.pdf', desc: 'How to run the simulation locally/demo and deploy on Render for pilot.' },
]

export default function Proposal() {
  return (
    <div className="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      <div className="mb-8">
        <p className="text-sm font-medium text-emerald-700 mb-1">Safaricom proposal simulation</p>
        <h1 className="text-3xl font-bold text-slate-900">Reverse Browse - Proposal &amp; Documents</h1>
        <p className="mt-2 text-slate-600 max-w-3xl">
          Reverse Browse is a Safaricom-style service that lets a customer browse on the charge of another person or a sponsor,
          similar to Reverse Call. This repository contains a working simulation and the documents needed to present the idea at a
          Safaricom Customer Care shop and to collect willing pilot participants.
        </p>
      </div>

      <div className="bg-emerald-50 border border-emerald-200 rounded-lg p-4 mb-8 text-sm text-emerald-900">
        <strong>Simulation only.</strong> No real Safaricom billing, M-PESA, USSD gateway, or live network policy control is connected.
        The app demonstrates the customer journey, consent/privacy model, sponsor rules, and reporting needed for a Safaricom pilot.
      </div>

      <section className="mb-10">
        <h2 className="text-xl font-semibold text-slate-900 mb-4 flex items-center gap-2"><FileText className="h-5 w-5 text-emerald-700" />Documents (PDF)</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {docs.map((d) => (
            <a key={d.name} href={d.file} target="_blank" rel="noreferrer" className="block bg-white border border-slate-200 rounded-lg p-5 hover:shadow-md">
              <div className="flex items-start gap-3">
                <FileDown className="h-6 w-6 text-emerald-700 mt-0.5" />
                <div>
                  <div className="font-semibold text-slate-900">{d.name}</div>
                  <p className="text-sm text-slate-600 mt-1">{d.desc}</p>
                  <p className="text-xs text-emerald-700 mt-2">Open / print PDF</p>
                </div>
              </div>
            </a>
          ))}
        </div>
        <p className="text-xs text-slate-500 mt-3">PDF files are in the <code>docs/</code> folder (and also copied to <code>frontend/public/docs/</code> for the dev server). You can also open the files directly from disk for printing.</p>
      </section>

      <section className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-10">
        <div className="bg-white border border-slate-200 rounded-lg p-5">
          <h2 className="text-lg font-semibold text-slate-900 mb-3">What the simulation demonstrates</h2>
          <ul className="space-y-2 text-sm text-slate-700">
            {[
              'Customer can request/accept sponsored browsing (Reverse Browse).',
              'Clear payer, covered activity, remaining MB, and expiry meter.',
              'User consent: accept, decline, stop, choose allowed apps/sites.',
              'Sponsor rules: budgets, caps, time window, eligibility, approved destinations.',
              'Gift bundle codes and "Please Browse Me" sponsor request flow.',
              'Fair-use/fraud signals using coarse aggregates (no browsing history).',
              'Privacy: hashed token only; no URLs/IDs/location sold or shared.',
              'Low-data/USSD-ready access page (/lite/) and support/dispute capture.',
              'Aggregate sponsor and ISP dashboards (no individual browsing activity).',
            ].map((t) => <li key={t} className="flex gap-2"><CheckCircle2 className="h-4 w-4 text-emerald-600 mt-0.5" />{t}</li>)}
          </ul>
        </div>
        <div className="bg-white border border-slate-200 rounded-lg p-5">
          <h2 className="text-lg font-semibold text-slate-900 mb-3">Proposed Safaricom integration (pilot)</h2>
          <ul className="space-y-2 text-sm text-slate-700">
            {[
              ['USSD / MySafaricom', 'Entry point: *XXX# / app menu for "Reverse Browse / Browse for Me".', Smartphone],
              ['Consent & policy', 'Network policy applies sponsored bundle only to approved scope after consent.', Shield],
              ['Billing', 'Sponsor/benefactor is charged; customer sees meter and receipts.', Building2],
              ['Data bundle engine', 'Create/expire/revoke sponsored bundles; enforce caps and time windows.', Wifi],
              ['Reporting', 'Aggregate campaign/settlement reports; no browsing content stored.', Users],
            ].map(([title, text, Icon]) => (
              <li key={title} className="flex gap-2"><Icon className="h-4 w-4 text-emerald-700 mt-0.5" /><span><span className="font-medium">{title}:</span> {text}</span></li>
            ))}
          </ul>
        </div>
      </section>

      <section className="bg-slate-50 border border-slate-200 rounded-lg p-5">
        <h2 className="text-lg font-semibold text-slate-900 mb-2">How to use this in a Safaricom Customer Care shop</h2>
        <ol className="list-decimal pl-5 space-y-1 text-sm text-slate-700">
          <li>Print the <strong>Customer Care Handout</strong> and the <strong>Proposal</strong> PDF.</li>
          <li>Run the simulation (see Deployment Guide) and show the "Reverse Browse" flow on a phone/laptop.</li>
          <li>Ask interested customers to sign the <strong>one shared representation document</strong> — digitally at <strong>/documents</strong> or on the printed paper sheet. Many people sign the same single document; one signature per person.</li>
          <li>Submit the proposal and the signed single document (printed PDF with all signatures) to Safaricom for pilot consideration/approval. Use the Representation Pack checklist and stamp log.</li>
        </ol>
      </section>
    </div>
  )
}
