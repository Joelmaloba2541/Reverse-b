import { Link } from 'react-router-dom'
import {
  ArrowRight,
  Database,
  Gauge,
  Gift,
  HandCoins,
  LifeBuoy,
  ShieldCheck,
  Store,
  Wifi,
} from 'lucide-react'

export default function Home() {
  return (
    <div className="min-h-screen">
      <section className="bg-gradient-to-br from-emerald-900 via-emerald-800 to-slate-900 py-12 text-white sm:py-20">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <p className="inline-flex items-center rounded-full bg-emerald-700/60 px-3 py-1 text-sm font-medium mb-5">
            Safaricom proposal simulation
          </p>
          <h1 className="text-4xl font-bold mb-6 max-w-4xl leading-tight sm:text-5xl">Browse now. Someone else pays.</h1>
          <p className="text-lg text-emerald-50 max-w-3xl mb-8 sm:text-xl">
            Reverse Browse is a Safaricom-style “reverse call” for data: a customer with no bundle browses on the charge of
            a person or sponsor who approves the session. This working simulation demonstrates the customer journey,
            consent and privacy controls, sponsor rules, low-data access, and aggregate reporting.
          </p>
          <div className="flex flex-wrap gap-3">
            <Link
              to="/sponsored"
              className="inline-flex items-center gap-2 rounded-lg bg-white px-6 py-3 font-semibold text-emerald-900 hover:bg-emerald-50"
            >
              Try the simulation <ArrowRight className="h-5 w-5" aria-hidden="true" />
            </Link>
            <Link
              to="/proposal"
              className="inline-flex items-center gap-2 rounded-lg border border-emerald-200 px-6 py-3 font-semibold hover:bg-emerald-800"
            >
              Proposal &amp; PDF documents <Database className="h-5 w-5" aria-hidden="true" />
            </Link>
            <Link
              to="/documents"
              className="inline-flex items-center gap-2 rounded-lg bg-emerald-500 px-6 py-3 font-semibold text-white hover:bg-emerald-400"
            >
              Sign the one shared document
            </Link>
          </div>
        </div>
      </section>

      <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-16">
        <div className="text-center mb-10">
          <h2 className="text-3xl font-bold text-slate-900 mb-3">How it works — like Reverse Call, but for data</h2>
          <p className="max-w-3xl mx-auto text-slate-600">
            A sponsor or contact approves a scoped data bundle. The customer sees exactly who pays, what is covered,
            how much data remains, and when it expires — and can stop at any time.
          </p>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
          {[
            ['1. Request', 'User asks someone to pay, accepts an offer, or redeems a gift code.', HandCoins],
            ['2. Approve', 'Sponsor sets a cap, time window, eligible users, and approved sites/apps.', ShieldCheck],
            ['3. Browse', 'User browses on the sponsor’s charge with a visible meter.', Wifi],
            ['4. Settle', 'The session ends on cap/expiry/stop; reports stay aggregate-only.', Gauge],
          ].map(([title, text, Icon]) => (
            <div key={title} className="rounded-lg border border-slate-200 bg-white p-5 shadow-sm">
              <Icon className="h-7 w-7 text-emerald-700 mb-3" aria-hidden="true" />
              <h3 className="font-semibold text-slate-900 mb-1">{title}</h3>
              <p className="text-sm text-slate-600">{text}</p>
            </div>
          ))}
        </div>
      </section>

      <section className="border-y border-slate-200 bg-white py-16">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-10">
            <h2 className="text-3xl font-bold text-slate-900 mb-3">Built for the Safaricom proposal</h2>
            <p className="max-w-3xl mx-auto text-slate-600">
              Every feature in the simulation maps to a requirement in the proposal PDF: user control, sponsor limits,
              privacy, fair use, low-data access, support, and dashboards.
            </p>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            <Link to="/sponsored" className="rounded-lg border border-slate-200 p-5 hover:shadow-md">
              <HandCoins className="h-6 w-6 text-emerald-700 mb-2" aria-hidden="true" />
              <h3 className="font-semibold text-slate-900 mb-1">Clear payer &amp; data meter</h3>
              <p className="text-sm text-slate-600">Who pays, covered activity, used/remaining MB, and expiry.</p>
            </Link>
            <Link to="/sponsored" className="rounded-lg border border-slate-200 p-5 hover:shadow-md">
              <ShieldCheck className="h-6 w-6 text-emerald-700 mb-2" aria-hidden="true" />
              <h3 className="font-semibold text-slate-900 mb-1">Consent &amp; control</h3>
              <p className="text-sm text-slate-600">Accept, decline, stop, or choose allowed apps/sites.</p>
            </Link>
            <Link to="/sponsor" className="rounded-lg border border-slate-200 p-5 hover:shadow-md">
              <Store className="h-6 w-6 text-emerald-700 mb-2" aria-hidden="true" />
              <h3 className="font-semibold text-slate-900 mb-1">Sponsor rules</h3>
              <p className="text-sm text-slate-600">Budgets, caps, time windows, eligibility, approved destinations.</p>
            </Link>
            <Link to="/sponsor" className="rounded-lg border border-slate-200 p-5 hover:shadow-md">
              <Gift className="h-6 w-6 text-emerald-700 mb-2" aria-hidden="true" />
              <h3 className="font-semibold text-slate-900 mb-1">Flexible funding</h3>
              <p className="text-sm text-slate-600">Gift codes, “Please Browse Me” requests, service/group/ad bundles.</p>
            </Link>
            <Link to="/isp" className="rounded-lg border border-slate-200 p-5 hover:shadow-md">
              <Gauge className="h-6 w-6 text-emerald-700 mb-2" aria-hidden="true" />
              <h3 className="font-semibold text-slate-900 mb-1">Aggregate dashboards</h3>
              <p className="text-sm text-slate-600">Sponsor and ISP views show totals — never browsing history.</p>
            </Link>
            <Link to="/support" className="rounded-lg border border-slate-200 p-5 hover:shadow-md">
              <LifeBuoy className="h-6 w-6 text-emerald-700 mb-2" aria-hidden="true" />
              <h3 className="font-semibold text-slate-900 mb-1">Support &amp; low-data access</h3>
              <p className="text-sm text-slate-600">Report disputes; use the zero-JavaScript low-data page.</p>
            </Link>
          </div>
        </div>
      </section>

      <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-16">
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <Link to="/sponsored" className="rounded-lg bg-emerald-700 p-6 text-white hover:bg-emerald-800">
            <Wifi className="h-8 w-8 mb-3" aria-hidden="true" />
            <h3 className="text-lg font-semibold mb-1">Open simulation</h3>
            <p className="text-sm text-emerald-50">See offers, accept a session, redeem a code, or send a sponsor request.</p>
          </Link>
          <Link to="/proposal" className="rounded-lg border border-slate-200 bg-white p-6 hover:shadow-md">
            <Database className="h-8 w-8 mb-3 text-emerald-700" aria-hidden="true" />
            <h3 className="text-lg font-semibold mb-1 text-slate-900">Proposal &amp; documents</h3>
            <p className="text-sm text-slate-600">Print-ready PDFs for Safaricom Customer Care and willing-user sign-up.</p>
          </Link>
          <a href="/lite/" className="rounded-lg border border-slate-200 bg-white p-6 hover:shadow-md">
            <Gauge className="h-8 w-8 mb-3 text-emerald-700" aria-hidden="true" />
            <h3 className="text-lg font-semibold mb-1 text-slate-900">Low-data page</h3>
            <p className="text-sm text-slate-600">No scripts or images; designed for slow connections and older phones.</p>
          </a>
        </div>
        <p className="mt-8 text-sm text-slate-500">
          Simulation only: no real Safaricom billing, M-PESA, USSD gateway, or network policy control is connected.
        </p>
      </section>
    </div>
  )
}
