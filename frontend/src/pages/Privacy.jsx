import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { Ban, CheckCircle2, EyeOff, Languages, Lock, ShieldCheck } from 'lucide-react'
import { sponsorship } from '../lib/api'
import { useI18n } from '../lib/i18n'
import { Alert, ErrorBlock, LoadingBlock, PageHeader } from '../components/Ui'

export default function Privacy() {
  const { t } = useI18n()
  const [info, setInfo] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const load = async () => {
    setError('')
    try {
      const response = await sponsorship.privacy()
      setInfo(response.data)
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

  if (loading) return <div className="max-w-5xl mx-auto px-4 py-8"><LoadingBlock label={t('loading')} /></div>
  if (error) return <div className="max-w-5xl mx-auto px-4 py-8"><ErrorBlock message={error} onRetry={load} /></div>

  return (
    <div className="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      <PageHeader title={t('privacyTitle')} description={t('privacySubtitle')} />

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
        <section aria-labelledby="collected-heading" className="rounded-lg border border-sky-200 bg-sky-50 p-5">
          <h2 id="collected-heading" className="flex items-center gap-2 text-lg font-semibold text-sky-900">
            <CheckCircle2 className="h-5 w-5" /> {t('collected')}
          </h2>
          <ul className="mt-3 space-y-2 text-sm text-sky-900">
            {(info?.collected || []).map((item) => (
              <li key={item} className="flex gap-2">
                <span aria-hidden="true">•</span>
                <span>{item}</span>
              </li>
            ))}
          </ul>
        </section>

        <section aria-labelledby="not-collected-heading" className="rounded-lg border border-emerald-200 bg-emerald-50 p-5">
          <h2 id="not-collected-heading" className="flex items-center gap-2 text-lg font-semibold text-emerald-900">
            <EyeOff className="h-5 w-5" /> {t('notCollected')}
          </h2>
          <ul className="mt-3 space-y-2 text-sm text-emerald-900">
            {(info?.not_collected || []).map((item) => (
              <li key={item} className="flex gap-2">
                <Ban className="mt-0.5 h-4 w-4 flex-none" aria-hidden="true" />
                <span>{item}</span>
              </li>
            ))}
          </ul>
        </section>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-8">
        <section className="rounded-lg border border-slate-200 bg-white p-5 shadow-sm">
          <h2 className="flex items-center gap-2 text-lg font-semibold text-slate-900">
            <Lock className="h-5 w-5 text-slate-700" /> {t('retention')}
          </h2>
          <p className="mt-2 text-sm text-slate-700">{info?.retention}</p>
        </section>
        <section className="rounded-lg border border-slate-200 bg-white p-5 shadow-sm">
          <h2 className="flex items-center gap-2 text-lg font-semibold text-slate-900">
            <ShieldCheck className="h-5 w-5 text-slate-700" /> {t('sharing')}
          </h2>
          <p className="mt-2 text-sm text-slate-700">{info?.sharing}</p>
        </section>
      </div>

      <section className="rounded-lg border border-slate-200 bg-white p-5 shadow-sm mb-8">
        <h2 className="text-lg font-semibold text-slate-900">{t('rights')}</h2>
        <ul className="mt-3 grid grid-cols-1 sm:grid-cols-2 gap-3 text-sm text-slate-700">
          {(info?.rights || [
            'You can decline any offer and it will stop being shown.',
            'You can stop a sponsored session at any time.',
            'You can choose which approved apps and sites may use the sponsored data.',
            'You can report a problem or dispute a charge without revealing your browsing history.',
          ]).map((item) => (
            <li key={item} className="flex gap-2 rounded-lg bg-slate-50 p-3">
              <CheckCircle2 className="mt-0.5 h-4 w-4 flex-none text-emerald-700" aria-hidden="true" />
              <span>{item}</span>
            </li>
          ))}
        </ul>
        <div className="mt-4 flex flex-wrap gap-2">
          <Link to="/sponsored" className="rounded-lg bg-sky-700 px-4 py-2 text-sm font-medium text-white hover:bg-sky-800">
            Manage sponsored access
          </Link>
          <Link to="/support" className="rounded-lg border border-slate-300 px-4 py-2 text-sm font-medium text-slate-700 hover:bg-slate-50">
            {t('supportLink')}
          </Link>
          <a href="/lite/" className="rounded-lg border border-slate-300 px-4 py-2 text-sm font-medium text-slate-700 hover:bg-slate-50">
            {t('liteLink')}
          </a>
        </div>
      </section>

      <section className="rounded-lg border border-purple-200 bg-purple-50 p-5">
        <h2 className="flex items-center gap-2 text-lg font-semibold text-purple-900">
          <Languages className="h-5 w-5" /> Accessibility and languages
        </h2>
        <p className="mt-2 text-sm text-purple-900">
          The interface supports screen readers, keyboard navigation, large text, high contrast, and local languages including
          English, Kiswahili, Français, العربية (right-to-left) and Español. A zero-JavaScript low-data page and a USSD/text
          flow are available for slow connections and older phones.
        </p>
        <div className="mt-3 flex flex-wrap gap-2 text-xs text-purple-900">
          {(info?.languages || []).map((language) => (
            <span key={language.code} className="rounded-full bg-white/70 px-3 py-1 font-medium">
              {language.name}
            </span>
          ))}
        </div>
      </section>

      <div className="mt-6">
        <Alert tone="info">
          Sponsors and ISPs receive billing and campaign results such as total megabytes, cost, session counts and availability.
          They do not receive identifiable browsing data. We do not sell identifiable browsing data.
        </Alert>
      </div>
    </div>
  )
}
