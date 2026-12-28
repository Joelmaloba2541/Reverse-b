import { useEffect, useState } from 'react'
import { useLocation } from 'react-router-dom'
import { LifeBuoy, MessageSquareWarning, Send, ShieldCheck } from 'lucide-react'
import { sponsorship } from '../lib/api'
import { formatDate } from '../lib/format'
import { useI18n } from '../lib/i18n'
import { Alert, Badge, EmptyState, ErrorBlock, LoadingBlock, PageHeader } from '../components/Ui'

const statusTone = { open: 'amber', in_review: 'sky', resolved: 'emerald' }

export default function Support() {
  const { t } = useI18n()
  const location = useLocation()
  const [tickets, setTickets] = useState([])
  const [campaigns, setCampaigns] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')
  const [saving, setSaving] = useState(false)
  const [form, setForm] = useState({
    kind: 'missing_data',
    message: location.state?.message || '',
    campaign_id: '',
  })

  const load = async () => {
    setError('')
    try {
      const [ticketsResponse, campaignsResponse] = await Promise.all([
        sponsorship.tickets(),
        sponsorship.campaigns().catch(() => ({ data: [] })),
      ])
      setTickets(ticketsResponse.data || [])
      setCampaigns(campaignsResponse.data || [])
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

  const handleSubmit = async (event) => {
    event.preventDefault()
    setSaving(true)
    setError('')
    setNotice('')
    try {
      await sponsorship.createTicket({
        kind: form.kind,
        message: form.message.trim(),
        campaign_id: form.campaign_id ? Number(form.campaign_id) : undefined,
      })
      setNotice('Report sent. You can track its status below.')
      setForm({ kind: 'missing_data', message: '', campaign_id: '' })
      await load()
    } catch (err) {
      console.error(err)
      setError(err?.response?.data?.detail || t('error'))
    } finally {
      setSaving(false)
    }
  }

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      <PageHeader
        title={t('supportTitle')}
        description={t('supportSubtitle')}
      />

      {error && <div className="mb-6"><Alert tone="error">{error}</Alert></div>}
      {notice && <div className="mb-6"><Alert tone="success">{notice}</Alert></div>}

      <div className="grid grid-cols-1 lg:grid-cols-5 gap-6">
        <section aria-labelledby="report-heading" className="lg:col-span-3 rounded-lg border border-slate-200 bg-white p-5 shadow-sm">
          <h2 id="report-heading" className="flex items-center gap-2 text-lg font-semibold text-slate-900">
            <MessageSquareWarning className="h-5 w-5 text-sky-700" /> {t('supportTitle')}
          </h2>
          <p className="mt-1 text-sm text-slate-600">
            You can report a problem without sharing your browsing history. Only the report text you write is stored.
          </p>
          <form onSubmit={handleSubmit} className="mt-4 space-y-4">
            <div>
              <label htmlFor="ticket-kind" className="mb-1 block text-sm font-medium text-slate-700">{t('issueType')}</label>
              <select
                id="ticket-kind"
                value={form.kind}
                onChange={(event) => setForm((current) => ({ ...current, kind: event.target.value }))}
                className="w-full rounded-lg border border-slate-300 px-3 py-2 focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-500"
              >
                <option value="missing_data">Missing data</option>
                <option value="failed_session">Failed session</option>
                <option value="unexpected_charge">Unexpected charge</option>
                <option value="inappropriate_content">Inappropriate sponsor content</option>
              </select>
            </div>

            <div>
              <label htmlFor="ticket-campaign" className="mb-1 block text-sm font-medium text-slate-700">Related campaign (optional)</label>
              <select
                id="ticket-campaign"
                value={form.campaign_id}
                onChange={(event) => setForm((current) => ({ ...current, campaign_id: event.target.value }))}
                className="w-full rounded-lg border border-slate-300 px-3 py-2"
              >
                <option value="">Not sure / other</option>
                {campaigns.map((campaign) => (
                  <option key={campaign.id} value={campaign.id}>{campaign.name}</option>
                ))}
              </select>
            </div>

            <div>
              <label htmlFor="ticket-message" className="mb-1 block text-sm font-medium text-slate-700">{t('message')}</label>
              <textarea
                id="ticket-message"
                value={form.message}
                onChange={(event) => setForm((current) => ({ ...current, message: event.target.value }))}
                rows={5}
                minLength={5}
                required
                placeholder="For example: my sponsored data did not appear after I accepted the offer."
                className="w-full rounded-lg border border-slate-300 px-3 py-2 focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-500"
              />
              <p className="mt-1 text-xs text-slate-500">Do not include passwords, ID numbers, or personal browsing details.</p>
            </div>

            <button
              type="submit"
              disabled={saving || form.message.trim().length < 5}
              className="inline-flex items-center gap-2 rounded-lg bg-sky-700 px-5 py-2.5 text-sm font-medium text-white hover:bg-sky-800 disabled:opacity-60"
            >
              <Send className="h-4 w-4" /> {saving ? 'Sending…' : t('submitTicket')}
            </button>
          </form>
        </section>

        <aside className="lg:col-span-2 space-y-4">
          <section className="rounded-lg border border-emerald-200 bg-emerald-50 p-5">
            <h2 className="flex items-center gap-2 text-lg font-semibold text-emerald-900">
              <ShieldCheck className="h-5 w-5" /> What happens next
            </h2>
            <ul className="mt-2 space-y-2 text-sm text-emerald-900">
              <li>Your report gets a status you can follow here.</li>
              <li>Support can see the report and the related campaign or session — not your browsing history.</li>
              <li>Unexpected charge disputes are reviewed against aggregate usage totals.</li>
            </ul>
          </section>
          <section className="rounded-lg border border-slate-200 bg-white p-5 shadow-sm">
            <h2 className="flex items-center gap-2 text-lg font-semibold text-slate-900">
              <LifeBuoy className="h-5 w-5 text-sky-700" /> Other ways to get help
            </h2>
            <p className="mt-2 text-sm text-slate-600">
              If you cannot use this page because of a slow connection, open the low-data page and choose “Help and support”.
            </p>
            <a href="/lite/" className="mt-3 inline-block rounded-lg bg-slate-900 px-4 py-2 text-sm font-medium text-white hover:bg-slate-800">
              Open low-data page
            </a>
          </section>
        </aside>
      </div>

      <section aria-labelledby="tickets-heading" className="mt-8">
        <h2 id="tickets-heading" className="text-xl font-semibold text-slate-900 mb-4">{t('myTickets')}</h2>
        {loading ? (
          <LoadingBlock label={t('loading')} />
        ) : tickets.length === 0 ? (
          <EmptyState title={t('noTickets')} icon={LifeBuoy} />
        ) : (
          <div className="space-y-3">
            {tickets.map((ticket) => (
              <article key={ticket.id} className="rounded-lg border border-slate-200 bg-white p-4 shadow-sm">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div className="flex flex-wrap items-center gap-2">
                    <h3 className="font-semibold text-slate-900">{ticket.kind_display}</h3>
                    <Badge tone={statusTone[ticket.status] || 'slate'}>{ticket.status}</Badge>
                    {ticket.campaign_name && <Badge tone="slate">{ticket.campaign_name}</Badge>}
                  </div>
                  <span className="text-xs text-slate-500">{formatDate(ticket.created_at)}</span>
                </div>
                <p className="mt-2 whitespace-pre-wrap text-sm text-slate-700">{ticket.message}</p>
              </article>
            ))}
          </div>
        )}
      </section>

      {error && <div className="mt-4"><ErrorBlock message={error} onRetry={load} /></div>}
    </div>
  )
}
