import { useEffect, useState } from 'react'
import { Copy, HandCoins, PhoneCall, ShieldCheck, Users } from 'lucide-react'
import { sponsorship, formatMb } from '../lib/api'
import { formatNumber } from '../lib/format'
import { useI18n } from '../lib/i18n'
import { Alert, Badge, EmptyState, LoadingBlock, PageHeader, StatCard } from '../components/Ui'

export default function DataTransfers() {
  const { t } = useI18n()
  const [transfers, setTransfers] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')
  const [busy, setBusy] = useState(false)
  const [toUser, setToUser] = useState('')
  const [fromSessionId, setFromSessionId] = useState('')
  const [amountMb, setAmountMb] = useState('')

  const load = async () => {
    setError('')
    try {
      const response = await sponsorship.dataTransfers()
      setTransfers(response.data || [])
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
  const handleCreate = async (event) => {
    event.preventDefault()
    if (!fromSessionId || !toUser || !amountMb) return
    setBusy(true)
    setError('')
    try {
      await sponsorship.createTransfer({
        from_session_id: Number(fromSessionId),
        to_user_hash: toUser.trim(),
        amount_mb: Number(amountMb),
      })
      setNotice('Data transfer created. The recipient can use the shared bundle.')
      setToUser('')
      setFromSessionId('')
      setAmountMb('')
      await load()
    } catch (err) {
      setError(err?.response?.data?.detail || t('error'))
    } finally {
      setBusy(false)
    }
  }

  if (loading) return <div className="max-w-7xl mx-auto px-4 py-8"><LoadingBlock label={t('loading')} /></div>

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      <PageHeader
        title="Transfer Sponsored Data"
        description="Share a portion of your remaining sponsored data with another anonymous user. No browsing history or personal details are exchanged."
        actions={
          <a href="/lite/" className="inline-flex items-center gap-2 rounded-lg border border-slate-300 bg-white px-4 py-2 text-sm font-medium text-slate-700 hover:bg-slate-50">
            <PhoneCall className="h-4 w-4" /> Low-data page
          </a>
        }
      />

      {error && <div className="mb-6"><Alert tone="error">{error}</Alert></div>}
      {notice && <div className="mb-6"><Alert tone="success">{notice}</Alert></div>}

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-8">
        <StatCard label="Total transfers" value={formatNumber(transfers.length)} icon={Users} />
        <StatCard label="Total MB transferred" value={formatMb(transfers.reduce((sum, t) => sum + Number(t.amount_mb || 0), 0))} icon={HandCoins} />
        <StatCard label="Completed" value={formatNumber(transfers.filter((t) => t.status === 'completed').length)} icon={ShieldCheck} />
      </div>

      <section className="mb-10 rounded-lg border border-slate-200 bg-white p-5 shadow-sm">
        <h2 className="text-lg font-semibold text-slate-900 mb-4">Create a data transfer</h2>
        <p className="mb-4 text-sm text-slate-600">
          Select one of your active sponsored sessions, enter the recipient\u2019s anonymous code and the MB to share.
        </p>
        <form onSubmit={handleCreate} className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div>
            <label htmlFor="from-session" className="mb-1 block text-sm font-medium text-slate-700">From session (ID)</label>
            <input
              id="from-session"
              type="number"
              min="1"
              value={fromSessionId}
              onChange={(event) => setFromSessionId(event.target.value)}
              placeholder="Session ID"
              className="w-full rounded-lg border border-slate-300 px-3 py-2 focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-500"
            />
          </div>
          <div>
            <label htmlFor="to-user" className="mb-1 block text-sm font-medium text-slate-700">Recipient anonymous code</label>
            <input
              id="to-user"
              value={toUser}
              onChange={(event) => setToUser(event.target.value)}
              placeholder="Opaque recipient code"
              className="w-full rounded-lg border border-slate-300 px-3 py-2 focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-500"
            />
          </div>
          <div>
            <label htmlFor="amount-mb" className="mb-1 block text-sm font-medium text-slate-700">Amount (MB)</label>
            <input
              id="amount-mb"
              type="number"
              min="1"
              value={amountMb}
              onChange={(event) => setAmountMb(event.target.value)}
              placeholder="e.g. 50"
              className="w-full rounded-lg border border-slate-300 px-3 py-2 focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-500"
            />
          </div>
          <div className="md:col-span-3 flex items-end">
            <button type="submit" disabled={busy || !fromSessionId || !toUser || !amountMb} className="rounded-lg bg-emerald-700 px-5 py-2 text-sm font-medium text-white hover:bg-emerald-800 disabled:opacity-60">
              {busy ? 'Creating…' : 'Create transfer'}
            </button>
          </div>
        </form>
        <p className="mt-3 text-xs text-slate-500">
          Transfers are clamped at the source session\u2019s remaining data. Both sides are identified only by anonymous token hashes.
        </p>
      </section>

      <section aria-labelledby="transfers-heading">
        <h2 id="transfers-heading" className="text-lg font-semibold text-slate-900 mb-4">Your transfers</h2>
        {transfers.length === 0 ? (
          <EmptyState title="No transfers yet." icon={HandCoins} />
        ) : (
          <div className="overflow-x-auto">
            <table className="min-w-full text-sm divide-y divide-slate-100">
              <thead>
                <tr className="border-b border-slate-200 text-left text-slate-500">
                  <th scope="col" className="py-3 pr-4 font-medium">To (hash)</th>
                  <th scope="col" className="py-3 pr-4 font-medium">Amount</th>
                  <th scope="col" className="py-3 pr-4 font-medium">Status</th>
                  <th scope="col" className="py-3 pr-4 font-medium">Created</th>
                </tr>
              </thead>
              <tbody>
                {transfers.map((transfer) => (
                  <tr key={transfer.id} className="hover:bg-slate-50">
                    <td className="py-3 pr-4">
                      <div className="flex items-center gap-2">
                        <span className="text-sm font-medium text-slate-900 truncate max-w-xs">{transfer.to_user_hash}</span>
                        <button
                          type="button"
                          onClick={() => navigator.clipboard.writeText(transfer.to_user_hash)}
                          className="rounded-md text-slate-400 hover:text-sky-600" title="Copy code"
                        >
                          <Copy className="h-3 w-3" aria-hidden="true" />
                        </button>
                      </div>
                    </td>
                    <td className="py-3 pr-4 text-sm font-medium text-slate-900">{formatMb(transfer.amount_mb)}</td>
                    <td className="py-3 pr-4">
                      <Badge tone={transfer.status === 'completed' ? 'emerald' : 'slate'}>{transfer.status}</Badge>
                    </td>
                    <td className="py-3 pr-4 text-sm text-slate-600">{new Date(transfer.created_at).toLocaleString()}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </div>
  )
}

