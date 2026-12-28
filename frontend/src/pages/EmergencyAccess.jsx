import { useEffect, useState } from 'react'
import { LifeBuoy, ShieldAlert, ShieldCheck, Users, Wallet } from 'lucide-react'
import { sponsorship, formatMb } from '../lib/api'
import { formatNumber } from '../lib/format'
import { useI18n } from '../lib/i18n'
import { Alert, Badge, EmptyState, LoadingBlock, PageHeader, StatCard } from '../components/Ui'

export default function EmergencyAccess() {
  const { t } = useI18n()
  const [grants, setGrants] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')
  const [busy, setBusy] = useState(false)
  const [serviceType, setServiceType] = useState('health')
  const [dataMb, setDataMb] = useState('50')

  const load = async () => {
    setError('')
    try {
      const response = await sponsorship.emergencyAccess()
      setGrants(response.data || [])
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
    if (!dataMb) return
    setBusy(true)
    setError('')
    try {
      await sponsorship.createEmergency({
        service_type: serviceType,
        data_mb: Number(dataMb),
      })
      setNotice('Emergency access grant created for critical services.')
      setDataMb('50')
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
        title="Emergency Access"
        description="Request a small fixed data bundle for critical services (health, education, government) when you have zero data. No browsing history is stored."
        actions={
          <a href="/lite/" className="inline-flex items-center gap-2 rounded-lg border border-slate-300 bg-white px-4 py-2 text-sm font-medium text-slate-700 hover:bg-slate-50">
            <LifeBuoy className="h-4 w-4" /> Low-data page
          </a>
        }
      />

      {error && <div className="mb-6"><Alert tone="error">{error}</Alert></div>}
      {notice && <div className="mb-6"><Alert tone="success">{notice}</Alert></div>}

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-8">
        <StatCard label="Emergency grants" value={formatNumber(grants.length)} icon={ShieldCheck} />
        <StatCard label="Total MB" value={formatMb(grants.reduce((sum, g) => sum + Number(g.data_mb || 0), 0))} icon={Wallet} />
        <StatCard label="Used" value={formatNumber(grants.filter((g) => g.status === 'used').length)} icon={Users} />
      </div>

      <section className="mb-10 rounded-lg border border-slate-200 bg-white p-5 shadow-sm">
        <h2 className="text-lg font-semibold text-slate-900 mb-4">Request emergency access</h2>
        <p className="mb-4 text-sm text-slate-600">
          Choose a critical service type and the data bundle you need. This is intended for essential services only.
        </p>
        <form onSubmit={handleCreate} className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div>
            <label htmlFor="service-type" className="mb-1 block text-sm font-medium text-slate-700">Service type</label>
            <select
              id="service-type"
              value={serviceType}
              onChange={(event) => setServiceType(event.target.value)}
              className="w-full rounded-lg border border-slate-300 px-3 py-2 focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-500"
            >
              <option value="health">Health</option>
              <option value="education">Education</option>
              <option value="government">Government services</option>
              <option value="emergency">Emergency</option>
              <option value="other">Other</option>
            </select>
          </div>
          <div>
            <label htmlFor="data-mb" className="mb-1 block text-sm font-medium text-slate-700">Data (MB)</label>
            <input
              id="data-mb"
              type="number"
              min="1"
              max="100"
              value={dataMb}
              onChange={(event) => setDataMb(event.target.value)}
              placeholder="50"
              className="w-full rounded-lg border border-slate-300 px-3 py-2 focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-500"
            />
          </div>
          <div className="md:col-span-3 flex items-end">
            <button type="submit" disabled={busy || !dataMb} className="rounded-lg bg-sky-700 px-5 py-2 text-sm font-medium text-white hover:bg-sky-800 disabled:opacity-60">
              {busy ? 'Creating…' : 'Request emergency access'}
            </button>
          </div>
        </form>
        <p className="mt-3 text-xs text-slate-500">
          Emergency grants expire after 24 hours (simulation). Only anonymous token hashes and coarse service type are stored.
        </p>
      </section>

      <section aria-labelledby="grants-heading">
        <h2 id="grants-heading" className="text-lg font-semibold text-slate-900 mb-4">Your emergency grants</h2>
        {grants.length === 0 ? (
          <EmptyState title="No emergency grants yet." icon={ShieldAlert} />
        ) : (
          <div className="overflow-x-auto">
            <table className="min-w-full text-sm divide-y divide-slate-100">
              <thead>
                <tr className="border-b border-slate-200 text-left text-slate-500">
                  <th scope="col" className="py-3 pr-4 font-medium">Service type</th>
                  <th scope="col" className="py-3 pr-4 font-medium">Data (MB)</th>
                  <th scope="col" className="py-3 pr-4 font-medium">Used (MB)</th>
                  <th scope="col" className="py-3 pr-4 font-medium">Status</th>
                  <th scope="col" className="py-3 pr-4 font-medium">Expires</th>
                </tr>
              </thead>
              <tbody>
                {grants.map((grant) => (
                  <tr key={grant.id} className="hover:bg-slate-50">
                    <td className="py-3 pr-4 text-sm font-medium text-slate-900 capitalize">{grant.service_type}</td>
                    <td className="py-3 pr-4 text-sm font-medium text-slate-900">{formatMb(grant.data_mb)}</td>
                    <td className="py-3 pr-4 text-sm font-medium text-slate-900">{formatMb(grant.used_mb)}</td>
                    <td className="py-3 pr-4">
                      <Badge tone={grant.status === 'used' ? 'emerald' : grant.status === 'expired' ? 'slate' : 'sky'}>{grant.status}</Badge>
                    </td>
                    <td className="py-3 pr-4 text-sm text-slate-600">{new Date(grant.expires_at).toLocaleString()}</td>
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

