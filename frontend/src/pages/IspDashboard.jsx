import { useEffect, useMemo, useState } from 'react'
import {
  Activity,
  CalendarDays,
  Gauge,
  Server,
  ShieldCheck,
  Signal,
  Users,
  Wallet,
} from 'lucide-react'
import { sponsorship, formatMb, formatCurrency } from '../lib/api'
import { formatDay, formatNumber, formatPercent } from '../lib/format'
import { useI18n } from '../lib/i18n'
import { Alert, Badge, EmptyState, ErrorBlock, LoadingBlock, PageHeader, StatCard } from '../components/Ui'

export default function IspDashboard() {
  const { t } = useI18n()
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')
  const [availability, setAvailability] = useState('99.9')
  const [saving, setSaving] = useState(false)

  const load = async () => {
    setError('')
    try {
      const response = await sponsorship.ispDashboard()
      setData(response.data)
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

  const daily = data?.daily || []
  const maxDaily = useMemo(() => Math.max(1, ...daily.map((row) => Number(row.data_mb) || 0)), [daily])
  const summary = data?.summary || {}
  const byCampaign = data?.by_campaign || []

  const handleReport = async (event) => {
    event.preventDefault()
    setSaving(true)
    setError('')
    setNotice('')
    try {
      await sponsorship.reportAvailability({ availability_pct: availability })
      setNotice('Availability sample recorded for today.')
      await load()
    } catch (err) {
      setError(err?.response?.data?.detail || t('error'))
    } finally {
      setSaving(false)
    }
  }

  if (loading) return <div className="max-w-7xl mx-auto px-4 py-8"><LoadingBlock label={t('loading')} /></div>
  if (error && !data) return <div className="max-w-7xl mx-auto px-4 py-8"><ErrorBlock message={error} onRetry={load} /></div>

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      <PageHeader
        title={t('ispTitle')}
        description={t('ispSubtitle')}
        actions={
          <form onSubmit={handleReport} className="flex items-end gap-2">
            <div>
              <label htmlFor="availability-sample" className="mb-1 block text-xs font-medium text-slate-600">Today's availability %</label>
              <input
                id="availability-sample"
                type="number"
                min="0"
                max="100"
                step="0.1"
                value={availability}
                onChange={(event) => setAvailability(event.target.value)}
                className="w-28 rounded-lg border border-slate-300 px-3 py-2 text-sm"
              />
            </div>
            <button type="submit" disabled={saving} className="rounded-lg bg-sky-700 px-4 py-2 text-sm font-medium text-white hover:bg-sky-800 disabled:opacity-60">
              Report
            </button>
          </form>
        }
      />

      {error && <div className="mb-6"><Alert tone="error">{error}</Alert></div>}
      {notice && <div className="mb-6"><Alert tone="success">{notice}</Alert></div>}

      <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4 mb-6">
        <StatCard label={t('activeCampaigns')} value={formatNumber(summary.active_campaigns)} icon={Activity} />
        <StatCard label={t('sponsoredSessions')} value={formatNumber(summary.sponsored_sessions)} icon={Users} />
        <StatCard label={t('totalData')} value={formatMb(summary.total_data_mb)} hint={formatCurrency(summary.total_cost)} icon={Wallet} />
        <StatCard label={t('availability')} value={formatPercent(summary.avg_availability_pct)} icon={Gauge} />
      </div>

      <div className="grid grid-cols-1 xl:grid-cols-2 gap-6 mb-8">
        <section aria-labelledby="isp-campaign-heading" className="rounded-lg border border-slate-200 bg-white p-5 shadow-sm">
          <h2 id="isp-campaign-heading" className="flex items-center gap-2 text-lg font-semibold text-slate-900">
            <Server className="h-5 w-5 text-sky-700" /> {t('byCampaign')}
          </h2>
          <p className="mt-1 text-sm text-slate-600">{t('aggregateOnly')}</p>
          {byCampaign.length === 0 ? (
            <div className="mt-4"><EmptyState title="No sponsored campaigns yet." icon={Server} /></div>
          ) : (
            <div className="mt-4 overflow-x-auto">
              <table className="min-w-full text-sm">
                <thead>
                  <tr className="border-b border-slate-200 text-left text-slate-500">
                    <th scope="col" className="py-2 pr-4 font-medium">Campaign</th>
                    <th scope="col" className="py-2 pr-4 font-medium">Data</th>
                    <th scope="col" className="py-2 pr-4 font-medium">Sessions</th>
                    <th scope="col" className="py-2 pr-4 font-medium">Availability</th>
                    <th scope="col" className="py-2 pr-4 font-medium">Cost</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {byCampaign.map((campaign) => (
                    <tr key={campaign.id}>
                      <td className="py-3 pr-4">
                        <p className="font-medium text-slate-900">{campaign.name}</p>
                        <p className="text-xs text-slate-500">{campaign.sponsor_name}</p>
                      </td>
                      <td className="py-3 pr-4">{formatMb(campaign.data_mb)}</td>
                      <td className="py-3 pr-4">{formatNumber(campaign.sessions)}</td>
                      <td className="py-3 pr-4">
                        <Badge tone={Number(campaign.availability_pct) >= 99 ? 'emerald' : 'amber'}>
                          {formatPercent(campaign.availability_pct)}
                        </Badge>
                      </td>
                      <td className="py-3 pr-4">{formatCurrency(campaign.cost)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </section>

        <section aria-labelledby="isp-daily-heading" className="rounded-lg border border-slate-200 bg-white p-5 shadow-sm">
          <h2 id="isp-daily-heading" className="flex items-center gap-2 text-lg font-semibold text-slate-900">
            <CalendarDays className="h-5 w-5 text-sky-700" /> {t('dailyUsage')}
          </h2>
          {daily.length === 0 ? (
            <p className="mt-3 text-sm text-slate-600">No daily samples yet.</p>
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
          <div className="mt-5 flex items-start gap-2 rounded-lg bg-slate-50 p-3 text-sm text-slate-600">
            <Signal className="mt-0.5 h-4 w-4 flex-none" aria-hidden="true" />
            <p>
              Availability and cost are aggregate operational metrics. Sponsor and user identities are not exposed to ISP staff beyond campaign totals.
            </p>
          </div>
        </section>
      </div>

      <section className="rounded-lg border border-emerald-200 bg-emerald-50 p-5">
        <h2 className="flex items-center gap-2 text-lg font-semibold text-emerald-900">
          <ShieldCheck className="h-5 w-5" /> Privacy-preserving operations
        </h2>
        <p className="mt-2 text-sm text-emerald-900">
          The ISP dashboard shows total sponsored traffic, cost and service availability. It never shows which user visited which site.
          Fair-use signals are pattern-level only: data volume, timing, session counts and impression totals.
        </p>
      </section>
    </div>
  )
}
