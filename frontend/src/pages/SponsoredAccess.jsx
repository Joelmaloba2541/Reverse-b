import { useEffect, useMemo, useState } from 'react'
import { Link } from 'react-router-dom'
import {
  BadgeCheck,
  Ban,
  Clock3,
  Gift,
  HandCoins,
  Info,
  ShieldCheck,
  Sparkles,
  Square,
  Wallet,
} from 'lucide-react'
import { sponsorship, formatMb } from '../lib/api'
import { formatDate, daysUntil } from '../lib/format'
import { useI18n } from '../lib/i18n'
import { Alert, Badge, DataMeter, EmptyState, LoadingBlock, PageHeader, StatCard } from '../components/Ui'

function ScopePicker({ approvedDomains = [], approvedApps = [], selected, onChange, idPrefix }) {
  const allDomains = approvedDomains || []
  const allApps = approvedApps || []
  if (!allDomains.length && !allApps.length) return null

  const toggle = (kind, value) => {
    const current = selected[kind] || []
    const next = current.includes(value) ? current.filter((item) => item !== value) : [...current, value]
    onChange({ ...selected, [kind]: next })
  }

  return (
    <fieldset className="mt-3 rounded-lg border border-slate-200 bg-slate-50 p-3">
      <legend className="px-1 text-sm font-medium text-slate-700">Choose what may use sponsored data</legend>
      <div className="mt-2 grid gap-2 sm:grid-cols-2">
        {allDomains.map((domain) => {
          const id = `${idPrefix}-domain-${domain}`
          return (
            <label key={id} htmlFor={id} className="flex items-center gap-2 text-sm text-slate-700">
              <input
                id={id}
                type="checkbox"
                checked={(selected.domains || []).includes(domain)}
                onChange={() => toggle('domains', domain)}
                className="h-4 w-4 rounded border-slate-300 text-sky-600 focus:ring-sky-500"
              />
              <span>{domain}</span>
            </label>
          )
        })}
        {allApps.map((app) => {
          const id = `${idPrefix}-app-${app}`
          return (
            <label key={id} htmlFor={id} className="flex items-center gap-2 text-sm text-slate-700">
              <input
                id={id}
                type="checkbox"
                checked={(selected.apps || []).includes(app)}
                onChange={() => toggle('apps', app)}
                className="h-4 w-4 rounded border-slate-300 text-sky-600 focus:ring-sky-500"
              />
              <span>{app}</span>
            </label>
          )
        })}
      </div>
    </fieldset>
  )
}

const BROWSE_CATEGORIES = ['education', 'health', 'government', 'news', 'communication', 'entertainment', 'other']

function BrowseGate({ session, onResult, busy, setBusy }) {
  const [destination, setDestination] = useState('')
  const [category, setCategory] = useState('education')
  const [estimatedMb, setEstimatedMb] = useState(5)
  const [app, setApp] = useState('')
  const [result, setResult] = useState(null)
  const [localError, setLocalError] = useState('')

  const submit = async (event) => {
    event.preventDefault()
    setBusy(session.id)
    setLocalError('')
    setResult(null)
    try {
      const response = await sponsorship.browseSession(session.id, {
        destination: destination.trim(),
        category,
        app,
        estimated_mb: Number(estimatedMb) || 5,
      })
      setResult(response.data)
      onResult?.(response.data)
    } catch (err) {
      const data = err?.response?.data || {}
      setLocalError(data.detail || 'This destination is outside the approved sponsored scope.')
      setResult({ allowed: false, detail: data.detail || 'Blocked.', approved_domains: data.approved_domains })
    } finally {
      setBusy(null)
    }
  }

  return (
    <form onSubmit={submit} className="mt-4 rounded-lg border border-emerald-200 bg-emerald-50/60 p-4">
      <h4 className="font-semibold text-emerald-900">Browse on sponsor&apos;s data (simulation)</h4>
      <p className="mt-1 text-sm text-emerald-900/80">
        Enter a website in the approved scope. The gate checks it against your session, charges only the
        estimated MB if allowed, and never stores the address.
      </p>
      <div className="mt-3 grid grid-cols-1 gap-2 sm:grid-cols-2 lg:grid-cols-4">
        <div className="lg:col-span-2">
          <label htmlFor={`browse-dest-${session.id}`} className="mb-1 block text-sm font-medium text-slate-700">Website address</label>
          <input
            id={`browse-dest-${session.id}`}
            required
            value={destination}
            onChange={(e) => setDestination(e.target.value)}
            placeholder={(session.allowed_domains || [])[0] || 'learn.example.org'}
            className="w-full rounded-lg border border-slate-300 px-3 py-2 focus:border-emerald-600 focus:outline-none focus:ring-2 focus:ring-emerald-500"
          />
        </div>
        <div>
          <label htmlFor={`browse-cat-${session.id}`} className="mb-1 block text-sm font-medium text-slate-700">Category</label>
          <select id={`browse-cat-${session.id}`} value={category} onChange={(e) => setCategory(e.target.value)} className="w-full rounded-lg border border-slate-300 px-3 py-2">
            {BROWSE_CATEGORIES.map((c) => <option key={c} value={c}>{c}</option>)}
          </select>
        </div>
        <div>
          <label htmlFor={`browse-mb-${session.id}`} className="mb-1 block text-sm font-medium text-slate-700">Est. MB</label>
          <input id={`browse-mb-${session.id}`} type="number" min="1" max="500" value={estimatedMb} onChange={(e) => setEstimatedMb(e.target.value)} className="w-full rounded-lg border border-slate-300 px-3 py-2" />
        </div>
      </div>
      {(session.allowed_apps || []).length > 0 && (
        <div className="mt-2 max-w-xs">
          <label htmlFor={`browse-app-${session.id}`} className="mb-1 block text-sm font-medium text-slate-700">App (optional)</label>
          <select id={`browse-app-${session.id}`} value={app} onChange={(e) => setApp(e.target.value)} className="w-full rounded-lg border border-slate-300 px-3 py-2">
            <option value="">Browser</option>
            {(session.allowed_apps || []).map((a) => <option key={a} value={a}>{a}</option>)}
          </select>
        </div>
      )}
      <button type="submit" disabled={busy === session.id || !destination.trim()} className="mt-3 rounded-lg bg-emerald-700 px-5 py-2.5 text-sm font-semibold text-white hover:bg-emerald-800 disabled:opacity-60">
        {busy === session.id ? 'Checking…' : 'Open on sponsored data'}
      </button>
      {localError && <div className="mt-3"><Alert tone="error">{localError}</Alert></div>}
      {result?.allowed && (
        <div className="mt-3">
          <Alert tone="success">
            <span>{result.message} </span>
            <a href={result.launch_url} target="_blank" rel="noreferrer" className="font-semibold underline">
              Open {result.launch_url.replace(/^https?:\/\//, '')} →
            </a>
          </Alert>
        </div>
      )}
      {(session.allowed_domains || []).length > 0 && (
        <p className="mt-2 text-xs text-slate-600">Approved sites: {(session.allowed_domains || []).join(', ')}</p>
      )}
    </form>
  )
}

export default function SponsoredAccess() {
  const { t } = useI18n()
  const [offers, setOffers] = useState([])
  const [access, setAccess] = useState({ sessions: [], total_remaining_mb: 0, privacy_note: '' })
  const [sponsors, setSponsors] = useState([])
  const [offerScopes, setOfferScopes] = useState({})
  const [sessionScopes, setSessionScopes] = useState({})
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')
  const [busyId, setBusyId] = useState(null)
  const [giftCode, setGiftCode] = useState('')
  const [requestForm, setRequestForm] = useState({ sponsor_code: '', purpose: 'education' })
  const [supportNote, setSupportNote] = useState('')
  const [eligibilityCodes, setEligibilityCodes] = useState({})

  const load = async () => {
    setError('')
    try {
      const [offersResponse, accessResponse, sponsorsResponse] = await Promise.all([
        sponsorship.offers(),
        sponsorship.access(),
        sponsorship.sponsors().catch(() => ({ data: [] })),
      ])
      const nextOffers = offersResponse.data || []
      setOffers(nextOffers)
      setAccess(accessResponse.data)
      setSponsors(sponsorsResponse.data || [])
      setOfferScopes((current) => {
        const next = { ...current }
        nextOffers.forEach((offer) => {
          if (!next[offer.id]) {
            next[offer.id] = {
              domains: [...(offer.approved_domains || [])],
              apps: [...(offer.approved_apps || [])],
            }
          }
        })
        return next
      })
    } catch (err) {
      console.error(err)
      setError(t('error'))
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    load()
  }, [])

  const sessions = access.sessions || []
  const activeSessions = sessions.filter((session) => session.status === 'active')
  const offerById = useMemo(() => {
    const map = {}
    offers.forEach((offer) => { map[offer.id] = offer })
    return map
  }, [offers])

  const run = async (id, action, successMessage) => {
    setBusyId(id)
    setNotice('')
    setError('')
    try {
      const response = await action()
      setNotice(response?.data?.message || successMessage)
      await load()
    } catch (err) {
      console.error(err)
      setError(err?.response?.data?.detail || t('error'))
    } finally {
      setBusyId(null)
    }
  }

  const handleAccept = (offer) => {
    const scope = offerScopes[offer.id] || { domains: [], apps: [] }
    run(offer.id, () => sponsorship.acceptOffer(offer.id, {
      allowed_domains: scope.domains,
      allowed_apps: scope.apps,
      eligibility_code: (eligibilityCodes[offer.id] || '').trim(),
    }), 'Sponsored access activated.')
  }

  const handleDecline = (offer) => {
    run(offer.id, () => sponsorship.declineOffer(offer.id),
      'Offer declined. It will not be shown again.')
  }

  const handleStop = (session) => {
    run(session.id, () => sponsorship.stopSession(session.id), 'Session stopped. No more data will be charged.')
  }

  const handleSaveScope = (session) => {
    const scope = sessionScopes[session.id] || {
      domains: session.allowed_domains || [],
      apps: session.allowed_apps || [],
    }
    run(session.id, () => sponsorship.updateScope(session.id, {
      allowed_domains: scope.domains,
      allowed_apps: scope.apps,
    }), 'Your choices were saved.')
  }

  const handleSimulate = (session) => {
    run(session.id, () => sponsorship.recordUsage(session.id, {
      amount_mb: 25,
      destination_category: 'education',
    }), 'Demo usage recorded.')
  }

  const handleRedeem = async (event) => {
    event.preventDefault()
    if (!giftCode.trim()) return
    setBusyId('gift')
    setNotice('')
    try {
      const response = await sponsorship.redeemVoucher(giftCode.trim())
      setGiftCode('')
      setNotice(response.data.message || 'Gift data claimed.')
      await load()
    } catch (err) {
      setError(err?.response?.data?.detail || t('error'))
    } finally {
      setBusyId(null)
    }
  }

  const handleRequest = async (event) => {
    event.preventDefault()
    if (!requestForm.sponsor_code.trim()) return
    setBusyId('request')
    setNotice('')
    try {
      await sponsorship.createRequest({
        sponsor_code: requestForm.sponsor_code.trim(),
        purpose: requestForm.purpose,
      })
      setNotice('Request sent. The sponsor will see your coarse purpose, not your browsing history.')
      setRequestForm({ sponsor_code: '', purpose: 'education' })
    } catch (err) {
      setError(err?.response?.data?.detail || t('error'))
    } finally {
      setBusyId(null)
    }
  }

  if (loading) return <div className="max-w-7xl mx-auto px-4 py-8"><LoadingBlock label={t('loading')} /></div>

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      <PageHeader
        title={t('sponsoredTitle')}
        description={t('sponsoredSubtitle')}
        actions={
          <div className="flex flex-wrap gap-2">
            <Link to="/privacy" className="inline-flex items-center gap-2 rounded-lg border border-slate-300 bg-white px-4 py-2 text-sm font-medium text-slate-700 hover:bg-slate-50">
              <ShieldCheck className="h-4 w-4" /> {t('privacyLink')}
            </Link>
            <Link to="/support" className="inline-flex items-center gap-2 rounded-lg border border-slate-300 bg-white px-4 py-2 text-sm font-medium text-slate-700 hover:bg-slate-50">
              <Info className="h-4 w-4" /> {t('supportLink')}
            </Link>
            <a href="/lite/" className="inline-flex items-center gap-2 rounded-lg bg-slate-900 px-4 py-2 text-sm font-medium text-white hover:bg-slate-800">
              {t('liteLink')}
            </a>
          </div>
        }
      />

      {error && <div className="mb-6"><Alert tone="error">{error}</Alert></div>}
      {notice && <div className="mb-6"><Alert tone="success">{notice}</Alert></div>}

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-8">
        <StatCard label="Total sponsored data remaining" value={formatMb(access.total_remaining_mb)} icon={Wallet} />
        <StatCard label="Active sessions" value={activeSessions.length} icon={BadgeCheck} />
        <StatCard label="Offers available" value={offers.length} icon={Sparkles} />
      </div>

      <section aria-labelledby="active-access-heading" className="mb-10">
        <h2 id="active-access-heading" className="text-xl font-semibold text-slate-900 mb-4">{t('activeAccess')}</h2>
        {sessions.length === 0 ? (
          <EmptyState title={t('noSessions')} icon={HandCoins} />
        ) : (
          <div className="space-y-4">
            {sessions.map((session) => {
              const offer = offerById[session.campaign_id]
              const scope = sessionScopes[session.id] || {
                domains: session.allowed_domains || [],
                apps: session.allowed_apps || [],
              }
              const days = daysUntil(session.expires_at)
              return (
                <article key={session.id} className="rounded-lg border border-slate-200 bg-white p-5 shadow-sm">
                  <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
                    <div>
                      <div className="flex flex-wrap items-center gap-2">
                        <h3 className="text-lg font-semibold text-slate-900">{session.campaign_name}</h3>
                        <Badge tone={session.status === 'active' ? 'emerald' : 'slate'}>{session.status_display}</Badge>
                      </div>
                      <p className="mt-1 text-sm text-slate-600">
                        <span className="font-medium text-slate-800">{t('sponsorPays')}:</span> {session.sponsor_name}
                      </p>
                      <p className="text-sm text-slate-600">
                        <span className="font-medium text-slate-800">{t('coveredActivity')}:</span> {session.covered_activity || '—'}
                      </p>
                      <p className="mt-1 flex items-center gap-1.5 text-sm text-slate-600">
                        <Clock3 className="h-4 w-4" aria-hidden="true" />
                        {t('expires')}: {formatDate(session.expires_at)}
                        {days !== null && days >= 0 ? ` (${days} day${days === 1 ? '' : 's'})` : ''}
                      </p>
                    </div>
                    {session.status === 'active' && (
                      <button
                        type="button"
                        onClick={() => handleStop(session)}
                        disabled={busyId === session.id}
                        className="inline-flex items-center gap-2 rounded-lg border border-red-300 bg-white px-4 py-2 text-sm font-medium text-red-700 hover:bg-red-50 disabled:opacity-60"
                      >
                        <Square className="h-4 w-4" /> {t('stop')}
                      </button>
                    )}
                  </div>

                  <div className="mt-4">
                    <DataMeter label={t('dataRemaining')} used={session.data_used_mb} limit={session.data_limit_mb} />
                  </div>

                  {session.status === 'active' && (
                    <BrowseGate
                      session={session}
                      busy={busyId}
                      setBusy={setBusyId}
                      onResult={() => load()}
                    />
                  )}

                  {offer && (
                    <details className="mt-4">
                      <summary className="cursor-pointer text-sm font-medium text-sky-700">{t('chooseScope')}</summary>
                      <ScopePicker
                        approvedDomains={offer.approved_domains}
                        approvedApps={offer.approved_apps}
                        selected={scope}
                        onChange={(value) => setSessionScopes((current) => ({ ...current, [session.id]: value }))}
                        idPrefix={`session-${session.id}`}
                      />
                      <div className="mt-3 flex flex-wrap gap-2">
                        <button
                          type="button"
                          onClick={() => handleSaveScope(session)}
                          disabled={busyId === session.id}
                          className="rounded-lg bg-sky-700 px-4 py-2 text-sm font-medium text-white hover:bg-sky-800 disabled:opacity-60"
                        >
                          {t('saveScope')}
                        </button>
                        <button
                          type="button"
                          onClick={() => handleSimulate(session)}
                          disabled={busyId === session.id || session.status !== 'active'}
                          className="rounded-lg border border-slate-300 px-4 py-2 text-sm font-medium text-slate-700 hover:bg-slate-50 disabled:opacity-60"
                          title="Demo control: records a 25 MB usage event so you can see the meter and fair-use checks."
                        >
                          Demo: use 25 MB
                        </button>
                      </div>
                    </details>
                  )}
                </article>
              )
            })}
          </div>
        )}
      </section>

      <section aria-labelledby="offers-heading" className="mb-10">
        <h2 id="offers-heading" className="text-xl font-semibold text-slate-900 mb-4">{t('availableOffers')}</h2>
        {offers.length === 0 ? (
          <EmptyState title={t('noOffers')} icon={Gift} />
        ) : (
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
            {offers.map((offer) => {
              const scope = offerScopes[offer.id] || {
                domains: offer.approved_domains || [],
                apps: offer.approved_apps || [],
              }
              return (
                <article key={offer.id} className="flex flex-col rounded-lg border border-slate-200 bg-white p-5 shadow-sm">
                  <div className="flex flex-wrap items-start justify-between gap-2">
                    <div>
                      <h3 className="text-lg font-semibold text-slate-900">{offer.campaign_name}</h3>
                      <p className="text-sm text-slate-600">{t('sponsorPays')}: <span className="font-medium text-slate-800">{offer.sponsor_name}</span></p>
                    </div>
                    <Badge tone="sky">{offer.model_type_display}</Badge>
                  </div>
                  <p className="mt-3 text-sm text-slate-700">{offer.description || offer.covered_activity}</p>
                  <dl className="mt-3 grid grid-cols-2 gap-3 text-sm">
                    <div>
                      <dt className="text-slate-500">Data offered</dt>
                      <dd className="font-semibold text-slate-900">{formatMb(offer.data_limit_mb)}</dd>
                    </div>
                    <div>
                      <dt className="text-slate-500">{t('expires')}</dt>
                      <dd className="font-semibold text-slate-900">{formatDate(offer.expires_at)}</dd>
                    </div>
                    <div className="col-span-2">
                      <dt className="text-slate-500">{t('coveredActivity')}</dt>
                      <dd className="text-slate-800">{offer.covered_activity}</dd>
                    </div>
                    {offer.eligibility && (
                      <div className="col-span-2">
                        <dt className="text-slate-500">Eligibility</dt>
                        <dd className="text-slate-800">{offer.eligibility}</dd>
                      </div>
                    )}
                  </dl>

                  {offer.eligibility_required && (
                    <div className="mt-3">
                      <label htmlFor={`eligibility-${offer.id}`} className="mb-1 block text-sm font-medium text-slate-700">
                        Eligibility code (required for this offer)
                      </label>
                      <input
                        id={`eligibility-${offer.id}`}
                        value={eligibilityCodes[offer.id] || ''}
                        onChange={(event) => setEligibilityCodes((c) => ({ ...c, [offer.id]: event.target.value }))}
                        placeholder="e.g. STUDENT2026 (demo)"
                        className="w-full rounded-lg border border-amber-300 bg-amber-50 px-3 py-2 focus:border-amber-500 focus:outline-none focus:ring-2 focus:ring-amber-500 sm:max-w-xs"
                      />
                    </div>
                  )}

                  <ScopePicker
                    approvedDomains={offer.approved_domains}
                    approvedApps={offer.approved_apps}
                    selected={scope}
                    onChange={(value) => setOfferScopes((current) => ({ ...current, [offer.id]: value }))}
                    idPrefix={`offer-${offer.id}`}
                  />

                  <div className="mt-4 flex flex-wrap gap-2">
                    <button
                      type="button"
                      onClick={() => handleAccept(offer)}
                      disabled={busyId === offer.id}
                      className="inline-flex items-center gap-2 rounded-lg bg-emerald-700 px-4 py-2 text-sm font-medium text-white hover:bg-emerald-800 disabled:opacity-60"
                    >
                      <BadgeCheck className="h-4 w-4" /> {t('accept')}
                    </button>
                    <button
                      type="button"
                      onClick={() => handleDecline(offer)}
                      disabled={busyId === offer.id}
                      className="inline-flex items-center gap-2 rounded-lg border border-slate-300 px-4 py-2 text-sm font-medium text-slate-700 hover:bg-slate-50 disabled:opacity-60"
                    >
                      <Ban className="h-4 w-4" /> {t('decline')}
                    </button>
                  </div>
                </article>
              )
            })}
          </div>
        )}
      </section>

      <section className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="rounded-lg border border-slate-200 bg-white p-5 shadow-sm">
          <h2 className="flex items-center gap-2 text-lg font-semibold text-slate-900">
            <Gift className="h-5 w-5 text-purple-700" /> Gift code
          </h2>
          <p className="mt-1 text-sm text-slate-600">A sponsor can give you a fixed bundle without needing any personal details.</p>
          <form onSubmit={handleRedeem} className="mt-3 flex flex-col gap-2 sm:flex-row">
            <label htmlFor="gift-code" className="sr-only">Gift code</label>
            <input
              id="gift-code"
              value={giftCode}
              onChange={(event) => setGiftCode(event.target.value)}
              placeholder="RB-ABC123"
              className="flex-1 rounded-lg border border-slate-300 px-3 py-2 focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-500"
            />
            <button
              type="submit"
              disabled={busyId === 'gift' || !giftCode.trim()}
              className="rounded-lg bg-purple-700 px-4 py-2 text-sm font-medium text-white hover:bg-purple-800 disabled:opacity-60"
            >
              Claim gift data
            </button>
          </form>
        </div>

        <div className="rounded-lg border border-slate-200 bg-white p-5 shadow-sm">
          <h2 className="flex items-center gap-2 text-lg font-semibold text-slate-900">
            <HandCoins className="h-5 w-5 text-emerald-700" /> Ask a sponsor to pay
          </h2>
          <p className="mt-1 text-sm text-slate-600">Share only a sponsor code and a coarse purpose. Never a message or browsing record.</p>
          <form onSubmit={handleRequest} className="mt-3 grid gap-2 sm:grid-cols-2">
            <div className="sm:col-span-2">
              <label htmlFor="sponsor-code" className="mb-1 block text-sm font-medium text-slate-700">Sponsor code</label>
              <input
                id="sponsor-code"
                value={requestForm.sponsor_code}
                onChange={(event) => setRequestForm((current) => ({ ...current, sponsor_code: event.target.value }))}
                placeholder={sponsors[0]?.code || 'LIBRARY'}
                className="w-full rounded-lg border border-slate-300 px-3 py-2 focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-500"
              />
            </div>
            <div>
              <label htmlFor="request-purpose" className="mb-1 block text-sm font-medium text-slate-700">Purpose</label>
              <select
                id="request-purpose"
                value={requestForm.purpose}
                onChange={(event) => setRequestForm((current) => ({ ...current, purpose: event.target.value }))}
                className="w-full rounded-lg border border-slate-300 px-3 py-2 focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-500"
              >
                <option value="education">Education</option>
                <option value="work">Work</option>
                <option value="health">Health</option>
                <option value="family">Family</option>
                <option value="other">Other</option>
              </select>
            </div>
            <div className="flex items-end">
              <button
                type="submit"
                disabled={busyId === 'request' || !requestForm.sponsor_code.trim()}
                className="w-full rounded-lg bg-emerald-700 px-4 py-2 text-sm font-medium text-white hover:bg-emerald-800 disabled:opacity-60"
              >
                Send request
              </button>
            </div>
          </form>
        </div>
      </section>

      <div className="mt-8 grid grid-cols-1 lg:grid-cols-2 gap-6">
        <section aria-labelledby="consent-heading" className="rounded-lg border border-slate-200 bg-white p-5 shadow-sm">
          <h2 id="consent-heading" className="text-lg font-semibold text-slate-900">{t('consentHistory')}</h2>
          {sessions.length === 0 ? (
            <p className="mt-2 text-sm text-slate-600">No consent decisions yet.</p>
          ) : (
            <ul className="mt-3 divide-y divide-slate-100">
              {sessions.map((session) => (
                <li key={session.id} className="py-2 text-sm">
                  <div className="flex items-center justify-between gap-3">
                    <span className="font-medium text-slate-800">{session.campaign_name}</span>
                    <Badge tone={session.status === 'active' ? 'emerald' : 'slate'}>{session.status_display}</Badge>
                  </div>
                  <p className="mt-1 text-xs text-slate-600">
                    Allowed websites: {(session.allowed_domains || []).join(', ') || 'none'} ·
                    {' '}Allowed apps: {(session.allowed_apps || []).join(', ') || 'none'}
                  </p>
                </li>
              ))}
            </ul>
          )}
        </section>
        <section className="rounded-lg border border-emerald-200 bg-emerald-50 p-5">
          <h2 className="flex items-center gap-2 text-lg font-semibold text-emerald-900">
            <ShieldCheck className="h-5 w-5" /> Fair use and privacy
          </h2>
          <p className="mt-2 text-sm text-emerald-900">{t('fairUseNote')}</p>
          <p className="mt-2 text-sm text-emerald-900">{access.privacy_note}</p>
          <Link to="/privacy" className="mt-3 inline-block text-sm font-medium text-emerald-800 underline">
            {t('privacyLink')}
          </Link>
        </section>
      </div>

      <div className="mt-6">
        <label htmlFor="support-note" className="mb-1 block text-sm font-medium text-slate-700">
          Quick support note (optional)
        </label>
        <div className="flex flex-col gap-2 sm:flex-row">
          <input
            id="support-note"
            value={supportNote}
            onChange={(event) => setSupportNote(event.target.value)}
            placeholder="Describe a missing-data or failed-session problem"
            className="flex-1 rounded-lg border border-slate-300 px-3 py-2 focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-500"
          />
          <Link
            to="/support"
            state={{ message: supportNote }}
            className="rounded-lg bg-slate-900 px-4 py-2 text-center text-sm font-medium text-white hover:bg-slate-800"
          >
            Open support form
          </Link>
        </div>
      </div>
    </div>
  )
}
