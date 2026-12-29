import { useEffect, useMemo, useState } from 'react'
import {
  AlertTriangle,
  CalendarDays,
  ChartBar,
  CircleDollarSign,
  Gauge,
  Gift,
  Megaphone,
  PlusCircle,
  ShieldExclamationPoint,
  Users,
  Wallet,
} from 'lucide-react'
import { sponsorship, formatMb, formatCurrency } from '../lib/api'
import { formatDate, formatDay, formatNumber, formatPercent, splitList } from '../lib/format'
import { useI18n } from '../lib/i18n'
import { Alert, Badge, EmptyState, ErrorBlock, LoadingBlock, PageHeader, StatCard } from '../components/Ui'

function toDatetimeLocal(date) {
  const pad = (value) => String(value).padStart(2, '0')
  return `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())}T${pad(date.getHours())}:${pad(date.getMinutes())}`
}

function initialCampaignForm(sponsors) {
  const now = new Date()
  const later = new Date(now.getTime() + 30 * 86400000)
  return {
    sponsor_id: sponsors[0]?.id || '',
    name: '',
    model_type: 'bundle',
    description: '',
    covered_activity: '',
    budget_mb: 5000,
    budget_amount: '250.00',
    currency: 'USD',
    per_user_cap_mb: 500,
    start_at: toDatetimeLocal(now),
    end_at: toDatetimeLocal(later),
    eligibility: '',
    approved_domains: '',
    approved_apps: '',
    max_impressions: 0,
    status: 'active',
  }
}

const severityTone = { high: 'red', medium: 'amber', low: 'sky' }

export default function SponsorDashboard() {
  const { t } = useI18n()
  const [sponsors, setSponsors] = useState([])
  const [sponsorId, setSponsorId] = useState('')
  const [dashboard, setDashboard] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')
  const [showForm, setShowForm] = useState(false)
  const [form, setForm] = useState(null)
  const [saving, setSaving] = useState(false)
  const [voucherForm, setVoucherForm] = useState({ campaign_id: '', bundle_mb: 100, label: '', count: 1, expires_at: '' })
  const [voucherCodes, setVoucherCodes] = useState([])
  const [requests, setRequests] = useState([])

  const load = async (selectedSponsor = sponsorId) => {
    setError('')
    try {
      const [sponsorsResponse, dashboardResponse, requestsResponse] = await Promise.all([
        sponsorship.sponsors(),
        sponsorship.sponsorDashboard(selectedSponsor || undefined),
        sponsorship.requestsAll().catch(() => ({ data: [] })),
      ])
      setRequests((requestsResponse.data || []).filter((r) => r.status === 'pending'))
      const nextSponsors = sponsorsResponse.data || []
      setSponsors(nextSponsors)
      setDashboard(dashboardResponse.data)
      setForm((current) => current || initialCampaignForm(nextSponsors))
      setVoucherForm((current) => ({
        ...current,
        campaign_id: current.campaign_id || dashboardResponse.data?.campaigns?.[0]?.id || '',
        expires_at: current.expires_at || toDatetimeLocal(new Date(Date.now() + 30 * 86400000)),
      }))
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

  const campaigns = dashboard?.campaigns || []
  const daily = dashboard?.daily || []
  const maxDaily = useMemo(() => Math.max(1, ...daily.map((row) => Number(row.data_mb) || 0)), [daily])

  const handleSponsorChange = async (event) => {
    const value = event.target.value
    setSponsorId(value)
    setLoading(true)
    await load(value)
  }

  const updateField = (field, value) => setForm((current) => ({ ...current, [field]: value }))

  const handleCreateCampaign = async (event) => {
    event.preventDefault()
    setSaving(true)
    setError('')
    setNotice('')
    try {
      await sponsorship.createCampaign({
        sponsor_id: Number(form.sponsor_id),
        name: form.name.trim(),
        model_type: form.model_type,
        description: form.description.trim(),
        covered_activity: form.covered_activity.trim(),
        budget_mb: Number(form.budget_mb),
        budget_amount: String(form.budget_amount),
        currency: form.currency || 'USD',
        per_user_cap_mb: Number(form.per_user_cap_mb),
        start_at: form.start_at,
        end_at: form.end_at,
        eligibility: form.eligibility.trim(),
        approved_domains: splitList(form.approved_domains),
        approved_apps: splitList(form.approved_apps),
        max_impressions: Number(form.max_impressions) || 0,
        status: form.status,
      })
      setNotice('Campaign created. Budgets, time windows and approved destinations are now enforced.')
      setShowForm(false)
      setForm(initialCampaignForm(sponsors))
      await load()
    } catch (err) {
      console.error(err)
      const detail = err?.response?.data
      setError(typeof detail === 'object' ? JSON.stringify(detail) : (detail?.detail || t('error')))
    } finally {
      setSaving(false)
    }
  }

  const handleCreateVoucher = async (event) => {
    event.preventDefault()
    if (!voucherForm.campaign_id) return
    setSaving(true)
    setError('')
    setVoucherCodes([])
    try {
      const response = await sponsorship.createVoucher({
        campaign_id: Number(voucherForm.campaign_id),
        bundle_mb: Number(voucherForm.bundle_mb),
        label: voucherForm.label.trim(),
        count: Number(voucherForm.count) || 1,
        expires_at: voucherForm.expires_at,
      })
      setVoucherCodes(response.data.codes || [])
      setNotice(response.data.message || 'Gift codes created.')
    } catch (err) {
      console.error(err)
      setError(err?.response?.data?.detail || err.message || t('error'))
    } finally {
      setSaving(false)
    }
  }

  const handleDecide = async (id, decision) => {
    setSaving(true)
    setError('')
    try {
      await sponsorship.decideRequest(id, decision)
      setNotice(decision === 'approved' ? 'Request approved — sponsored access opened for that user.' : 'Request denied.')
      await load()
    } catch (err) {
      setError(err?.response?.data?.detail || t('error'))
    } finally {
      setSaving(false)
    }
  }

  if (loading && !dashboard) return <div className="max-w-7xl mx-auto px-4 py-8"><LoadingBlock label={t('loading')} /></div>
  if (error && !dashboard) return <div className="max-w-7xl mx-auto px-4 py-8"><ErrorBlock message={error} onRetry={() => load()} /></div>

  const summary = dashboard?.summary || {}

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      <PageHeader
        title={t('sponsorTitle')}
        description={t('sponsorSubtitle')}
        actions={
          <>
            <label htmlFor="sponsor-filter" className="sr-only">Sponsor</label>
            <select
              id="sponsor-filter"
              value={sponsorId}
              onChange={handleSponsorChange}
              className="rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm"
            >
              <option value="">All sponsors</option>
              {sponsors.map((sponsor) => (
                <option key={sponsor.id} value={sponsor.id}>{sponsor.name}</option>
              ))}
            </select>
            <button
              type="button"
              onClick={() => setShowForm((value) => !value)}
              className="inline-flex items-center gap-2 rounded-lg bg-sky-700 px-4 py-2 text-sm font-medium text-white hover:bg-sky-800"
            >
              <PlusCircle className="h-4 w-4" /> {t('createCampaign')}
            </button>
          </>
        }
      />

      {error && <div className="mb-6"><Alert tone="error">{error}</Alert></div>}
      {notice && <div className="mb-6"><Alert tone="success">{notice}</Alert></div>}

      <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4 mb-8">
        <StatCard label={t('totalBudget')} value={formatMb(summary.total_budget_mb)} hint={`${formatMb(summary.remaining_budget_mb)} remaining`} icon={Wallet} />
        <StatCard label={t('spent')} value={formatMb(summary.spent_mb)} hint={`${formatCurrency(summary.total_cost, summary.currency)} total cost`} icon={CircleDollarSign} />
        <StatCard label={t('activeSessions')} value={formatNumber(summary.active_sessions)} hint={`${formatNumber(campaigns.length)} campaigns`} icon={Users} />
        <StatCard label={t('availability')} value={formatPercent(summary.availability_pct)} icon={Gauge} />
      </div>

      {showForm && form && (
        <section aria-labelledby="create-campaign-heading" className="mb-8 rounded-lg border border-slate-200 bg-white p-5 shadow-sm">
          <h2 id="create-campaign-heading" className="flex items-center gap-2 text-lg font-semibold text-slate-900">
            <Megaphone className="h-5 w-5 text-sky-700" /> {t('createCampaign')}
          </h2>
          <form onSubmit={handleCreateCampaign} className="mt-4 grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label htmlFor="campaign-sponsor" className="mb-1 block text-sm font-medium text-slate-700">Sponsor</label>
              <select id="campaign-sponsor" value={form.sponsor_id} onChange={(event) => updateField('sponsor_id', event.target.value)} required className="w-full rounded-lg border border-slate-300 px-3 py-2">
                <option value="">Choose a sponsor</option>
                {sponsors.map((sponsor) => <option key={sponsor.id} value={sponsor.id}>{sponsor.name}</option>)}
              </select>
            </div>
            <div>
              <label htmlFor="campaign-name" className="mb-1 block text-sm font-medium text-slate-700">{t('campaignName')}</label>
              <input id="campaign-name" value={form.name} onChange={(event) => updateField('name', event.target.value)} required className="w-full rounded-lg border border-slate-300 px-3 py-2" />
            </div>
            <div>
              <label htmlFor="campaign-model" className="mb-1 block text-sm font-medium text-slate-700">{t('modelType')}</label>
              <select id="campaign-model" value={form.model_type} onChange={(event) => updateField('model_type', event.target.value)} className="w-full rounded-lg border border-slate-300 px-3 py-2">
                <option value="service">Fund a specific service</option>
                <option value="bundle">Fixed data bundle</option>
                <option value="group">Access for a defined group</option>
                <option value="ad">Pay per advertisement</option>
              </select>
            </div>
            <div>
              <label htmlFor="campaign-activity" className="mb-1 block text-sm font-medium text-slate-700">{t('coveredActivity')}</label>
              <input id="campaign-activity" value={form.covered_activity} onChange={(event) => updateField('covered_activity', event.target.value)} required className="w-full rounded-lg border border-slate-300 px-3 py-2" />
            </div>
            <div className="md:col-span-2">
              <label htmlFor="campaign-description" className="mb-1 block text-sm font-medium text-slate-700">Description</label>
              <textarea id="campaign-description" value={form.description} onChange={(event) => updateField('description', event.target.value)} rows={2} className="w-full rounded-lg border border-slate-300 px-3 py-2" />
            </div>
            <div>
              <label htmlFor="campaign-budget-mb" className="mb-1 block text-sm font-medium text-slate-700">{t('budgetMb')}</label>
              <input id="campaign-budget-mb" type="number" min="1" value={form.budget_mb} onChange={(event) => updateField('budget_mb', event.target.value)} required className="w-full rounded-lg border border-slate-300 px-3 py-2" />
            </div>
            <div>
              <label htmlFor="campaign-budget-amount" className="mb-1 block text-sm font-medium text-slate-700">{t('budgetAmount')}</label>
              <input id="campaign-budget-amount" type="number" min="0" step="0.01" value={form.budget_amount} onChange={(event) => updateField('budget_amount', event.target.value)} required className="w-full rounded-lg border border-slate-300 px-3 py-2" />
            </div>
            <div>
              <label htmlFor="campaign-cap" className="mb-1 block text-sm font-medium text-slate-700">{t('perUserCap')}</label>
              <input id="campaign-cap" type="number" min="1" value={form.per_user_cap_mb} onChange={(event) => updateField('per_user_cap_mb', event.target.value)} required className="w-full rounded-lg border border-slate-300 px-3 py-2" />
            </div>
            <div>
              <label htmlFor="campaign-impressions" className="mb-1 block text-sm font-medium text-slate-700">{t('maxImpressions')}</label>
              <input id="campaign-impressions" type="number" min="0" value={form.max_impressions} onChange={(event) => updateField('max_impressions', event.target.value)} className="w-full rounded-lg border border-slate-300 px-3 py-2" />
            </div>
            <div>
              <label htmlFor="campaign-start" className="mb-1 block text-sm font-medium text-slate-700">{t('startDate')}</label>
              <input id="campaign-start" type="datetime-local" value={form.start_at} onChange={(event) => updateField('start_at', event.target.value)} required className="w-full rounded-lg border border-slate-300 px-3 py-2" />
            </div>
            <div>
              <label htmlFor="campaign-end" className="mb-1 block text-sm font-medium text-slate-700">{t('endDate')}</label>
              <input id="campaign-end" type="datetime-local" value={form.end_at} onChange={(event) => updateField('end_at', event.target.value)} required className="w-full rounded-lg border border-slate-300 px-3 py-2" />
            </div>
            <div className="md:col-span-2">
              <label htmlFor="campaign-eligibility" className="mb-1 block text-sm font-medium text-slate-700">{t('eligibility')}</label>
              <input id="campaign-eligibility" value={form.eligibility} onChange={(event) => updateField('eligibility', event.target.value)} className="w-full rounded-lg border border-slate-300 px-3 py-2" placeholder="e.g. Library members, community group, household programme" />
            </div>
            <div>
              <label htmlFor="campaign-domains" className="mb-1 block text-sm font-medium text-slate-700">{t('approvedDomains')}</label>
              <input id="campaign-domains" value={form.approved_domains} onChange={(event) => updateField('approved_domains', event.target.value)} className="w-full rounded-lg border border-slate-300 px-3 py-2" placeholder="learn.example.org, library.example.org" />
            </div>
            <div>
              <label htmlFor="campaign-apps" className="mb-1 block text-sm font-medium text-slate-700">{t('approvedApps')}</label>
              <input id="campaign-apps" value={form.approved_apps} onChange={(event) => updateField('approved_apps', event.target.value)} className="w-full rounded-lg border border-slate-300 px-3 py-2" placeholder="Library Reader, Health Helper" />
            </div>
            <div className="md:col-span-2 flex flex-wrap items-end gap-3">
              <div>
                <label htmlFor="campaign-status" className="mb-1 block text-sm font-medium text-slate-700">Status</label>
                <select id="campaign-status" value={form.status} onChange={(event) => updateField('status', event.target.value)} className="rounded-lg border border-slate-300 px-3 py-2">
                  <option value="active">Active</option>
                  <option value="draft">Draft</option>
                  <option value="paused">Paused</option>
                </select>
              </div>
              <button type="submit" disabled={saving} className="rounded-lg bg-sky-700 px-5 py-2 text-sm font-medium text-white hover:bg-sky-800 disabled:opacity-60">
                {saving ? 'Creating…' : t('submit')}
              </button>
            </div>
          </form>
        </section>
      )}

      <div className="grid grid-cols-1 xl:grid-cols-3 gap-6 mb-8">
        <section aria-labelledby="campaign-performance-heading" className="xl:col-span-2 rounded-lg border border-slate-200 bg-white p-5 shadow-sm">
          <h2 id="campaign-performance-heading" className="flex items-center gap-2 text-lg font-semibold text-slate-900">
            <ChartBar className="h-5 w-5 text-sky-700" /> {t('campaignPerformance')}
          </h2>
          <p className="mt-1 text-sm text-slate-600">{t('aggregateOnly')}</p>
          {campaigns.length === 0 ? (
            <div className="mt-4"><EmptyState title="No campaigns yet." icon={Megaphone} /></div>
          ) : (
            <div className="mt-4 overflow-x-auto">
              <table className="min-w-full text-sm">
                <thead>
                  <tr className="border-b border-slate-200 text-left text-slate-500">
                    <th scope="col" className="py-2 pr-4 font-medium">Campaign</th>
                    <th scope="col" className="py-2 pr-4 font-medium">Status</th>
                    <th scope="col" className="py-2 pr-4 font-medium">Spent / budget</th>
                    <th scope="col" className="py-2 pr-4 font-medium">Sessions</th>
                    <th scope="col" className="py-2 pr-4 font-medium">Cost</th>
                    <th scope="col" className="py-2 pr-4 font-medium">Fair-use</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {campaigns.map((campaign) => {
                    const spentPercent = campaign.budget_mb ? Math.min(100, Math.round((campaign.spent_mb / campaign.budget_mb) * 100)) : 0
                    return (
                      <tr key={campaign.id}>
                        <td className="py-3 pr-4">
                          <p className="font-medium text-slate-900">{campaign.name}</p>
                          <p className="text-xs text-slate-500">{campaign.model_type}</p>
                        </td>
                        <td className="py-3 pr-4"><Badge tone={campaign.status === 'active' ? 'emerald' : 'slate'}>{campaign.status}</Badge></td>
                        <td className="py-3 pr-4">
                          <p>{formatMb(campaign.spent_mb)} / {formatMb(campaign.budget_mb)}</p>
                          <div className="mt-1 h-1.5 w-28 overflow-hidden rounded-full bg-slate-200" aria-hidden="true">
                            <div className="h-full rounded-full bg-sky-600" style={{ width: `${spentPercent}%` }} />
                          </div>
                        </td>
                        <td className="py-3 pr-4">{formatNumber(campaign.sessions)}</td>
                        <td className="py-3 pr-4">{formatCurrency(campaign.cost, summary.currency)}</td>
                        <td className="py-3 pr-4">
                          <Badge tone={campaign.fair_use_events ? 'amber' : 'slate'}>{campaign.fair_use_events}</Badge>
                        </td>
                      </tr>
                    )
                  })}
                </tbody>
              </table>
            </div>
          )}
        </section>

        <section aria-labelledby="fair-use-heading" className="rounded-lg border border-slate-200 bg-white p-5 shadow-sm">
          <h2 id="fair-use-heading" className="flex items-center gap-2 text-lg font-semibold text-slate-900">
            <ShieldExclamationPoint className="h-5 w-5 text-amber-700" /> {t('fairUseAlerts')}
          </h2>
          {(dashboard?.fair_use_alerts || []).length === 0 ? (
            <p className="mt-3 text-sm text-slate-600">{t('noAlerts')}</p>
          ) : (
            <ul className="mt-3 space-y-3">
              {dashboard.fair_use_alerts.map((alert, index) => (
                <li key={`${alert.kind}-${alert.created_at}-${index}`} className="rounded-lg border border-slate-200 p-3">
                  <div className="flex items-center justify-between gap-2">
                    <span className="text-sm font-medium capitalize text-slate-900">{alert.kind.replaceAll('_', ' ')}</span>
                    <Badge tone={severityTone[alert.severity] || 'slate'}>{alert.severity}</Badge>
                  </div>
                  <p className="mt-1 text-xs text-slate-600">{alert.campaign_name}</p>
                  <p className="text-xs text-slate-500">{formatDate(alert.created_at)}</p>
                </li>
              ))}
            </ul>
          )}
          <p className="mt-4 text-xs text-slate-500">
            Detection uses data amounts, timing and session counts — never browsing history.
          </p>
        </section>
      </div>

      <div className="grid grid-cols-1 xl:grid-cols-3 gap-6">
        <section aria-labelledby="daily-usage-heading" className="xl:col-span-2 rounded-lg border border-slate-200 bg-white p-5 shadow-sm">
          <h2 id="daily-usage-heading" className="flex items-center gap-2 text-lg font-semibold text-slate-900">
            <CalendarDays className="h-5 w-5 text-sky-700" /> {t('dailyUsage')}
          </h2>
          {daily.length === 0 ? (
            <p className="mt-3 text-sm text-slate-600">No usage recorded yet.</p>
          ) : (
            <ul className="mt-4 space-y-3">
              {daily.map((row) => (
                <li key={row.date} className="grid grid-cols-[4rem_1fr_auto] items-center gap-3">
                  <span className="text-sm text-slate-600">{formatDay(row.date)}</span>
                  <div className="h-3 overflow-hidden rounded-full bg-slate-200" aria-hidden="true">
                    <div className="h-full rounded-full bg-sky-600" style={{ width: `${Math.max(2, Math.round((Number(row.data_mb) / maxDaily) * 100))}%` }} />
                  </div>
                  <span className="text-sm text-slate-700">{formatMb(row.data_mb)}</span>
                </li>
              ))}
            </ul>
          )}
        </section>

        <section aria-labelledby="voucher-heading" className="rounded-lg border border-slate-200 bg-white p-5 shadow-sm">
          <h2 id="voucher-heading" className="flex items-center gap-2 text-lg font-semibold text-slate-900">
            <Gift className="h-5 w-5 text-purple-700" /> Gift vouchers
          </h2>
          <p className="mt-1 text-sm text-slate-600">Create fixed bundles for a defined group without collecting personal details.</p>
          <form onSubmit={handleCreateVoucher} className="mt-3 space-y-3">
            <div>
              <label htmlFor="voucher-campaign" className="mb-1 block text-sm font-medium text-slate-700">Campaign</label>
              <select id="voucher-campaign" value={voucherForm.campaign_id} onChange={(event) => setVoucherForm((current) => ({ ...current, campaign_id: event.target.value }))} className="w-full rounded-lg border border-slate-300 px-3 py-2">
                {campaigns.map((campaign) => <option key={campaign.id} value={campaign.id}>{campaign.name}</option>)}
              </select>
            </div>
            <div className="grid grid-cols-2 gap-3">
              <div>
                <label htmlFor="voucher-mb" className="mb-1 block text-sm font-medium text-slate-700">Bundle (MB)</label>
                <input id="voucher-mb" type="number" min="1" value={voucherForm.bundle_mb} onChange={(event) => setVoucherForm((current) => ({ ...current, bundle_mb: event.target.value }))} className="w-full rounded-lg border border-slate-300 px-3 py-2" />
              </div>
              <div>
                <label htmlFor="voucher-count" className="mb-1 block text-sm font-medium text-slate-700">Codes</label>
                <input id="voucher-count" type="number" min="1" max="100" value={voucherForm.count} onChange={(event) => setVoucherForm((current) => ({ ...current, count: event.target.value }))} className="w-full rounded-lg border border-slate-300 px-3 py-2" />
              </div>
            </div>
            <div>
              <label htmlFor="voucher-expiry" className="mb-1 block text-sm font-medium text-slate-700">Expires</label>
              <input id="voucher-expiry" type="datetime-local" value={voucherForm.expires_at} onChange={(event) => setVoucherForm((current) => ({ ...current, expires_at: event.target.value }))} required className="w-full rounded-lg border border-slate-300 px-3 py-2" />
            </div>
            <button type="submit" disabled={saving || !voucherForm.campaign_id} className="w-full rounded-lg bg-purple-700 px-4 py-2 text-sm font-medium text-white hover:bg-purple-800 disabled:opacity-60">
              Generate codes
            </button>
          </form>
          {voucherCodes.length > 0 && (
            <Alert tone="warning">
              <p className="flex items-center gap-2 font-medium"><AlertTriangle className="h-4 w-4" /> Show these once. They are not stored in readable form.</p>
              <ul className="mt-2 space-y-1 font-mono text-sm">
                {voucherCodes.map((code) => <li key={code}>{code}</li>)}
              </ul>
            </Alert>
          )}
        </section>
      </div>

      <section aria-labelledby="requests-heading" className="mt-8 rounded-lg border border-slate-200 bg-white p-5 shadow-sm">
        <h2 id="requests-heading" className="flex items-center gap-2 text-lg font-semibold text-slate-900">
          <Users className="h-5 w-5 text-emerald-700" aria-hidden="true" /> “Please Browse Me” requests ({requests.length} pending)
        </h2>
        <p className="mt-1 text-sm text-slate-600">
          Approve to open a sponsored session for that anonymous user, or deny. You only ever see the coarse
          purpose and sponsor — never browsing history.
        </p>
        {requests.length === 0 ? (
          <p className="mt-3 text-sm text-slate-600">No pending requests. New requests sent from Sponsored Access appear here.</p>
        ) : (
          <ul className="mt-4 divide-y divide-slate-100">
            {requests.map((r) => (
              <li key={r.id} className="flex flex-col gap-2 py-3 sm:flex-row sm:items-center sm:justify-between">
                <div>
                  <span className="font-medium text-slate-900">{r.sponsor_name}</span>
                  <span className="text-sm text-slate-600"> · {r.purpose_display} · {formatDate(r.created_at)}</span>
                  {r.message && <p className="text-sm text-slate-600">“{r.message}”</p>}
                </div>
                <div className="flex gap-2">
                  <button type="button" disabled={saving} onClick={() => handleDecide(r.id, 'approved')} className="rounded-lg bg-emerald-700 px-4 py-2 text-sm font-medium text-white hover:bg-emerald-800 disabled:opacity-60">Approve</button>
                  <button type="button" disabled={saving} onClick={() => handleDecide(r.id, 'denied')} className="rounded-lg border border-slate-300 px-4 py-2 text-sm font-medium text-slate-700 hover:bg-slate-50 disabled:opacity-60">Deny</button>
                </div>
              </li>
            ))}
          </ul>
        )}
      </section>
    </div>
  )
}
