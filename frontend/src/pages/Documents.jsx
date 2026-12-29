import { useEffect, useRef, useState } from 'react'
import {
  BadgeCheck,
  Eraser,
  FileText,
  PenLine,
  Printer,
  ShieldCheck,
  Users,
} from 'lucide-react'
import { documents } from '../lib/api'
import { formatDate } from '../lib/format'
import { Alert, Badge, EmptyState, LoadingBlock, PageHeader, StatCard } from '../components/Ui'

const KENYA_COUNTIES = [
  'Mombasa', 'Kwale', 'Kilifi', 'Tana River', 'Lamu', 'Taita-Taveta', 'Garissa', 'Wajir',
  'Mandera', 'Marsabit', 'Isiolo', 'Meru', 'Tharaka-Nithi', 'Embu', 'Kitui', 'Machakos',
  'Makueni', 'Nyandarua', 'Nyeri', 'Kirinyaga', "Murang'a", 'Kiambu', 'Turkana', 'West Pokot',
  'Samburu', 'Trans Nzoia', 'Uasin Gishu', 'Elgeyo-Marakwet', 'Nandi', 'Baringo', 'Laikipia',
  'Nakuru', 'Narok', 'Kajiado', 'Kericho', 'Bomet', 'Kakamega', 'Vihiga', 'Bungoma', 'Busia',
  'Siaya', 'Kisumu', 'Homa Bay', 'Migori', 'Kisii', 'Nyamira', 'Nairobi',
]

const ROLES = [
  ['customer', 'Safaricom customer'],
  ['parent', 'Parent / guardian'],
  ['sponsor', 'Potential sponsor'],
  ['representative', 'Community / organisation representative'],
  ['other', 'Other interested person'],
]

function SignaturePad({ onChange }) {
  const canvasRef = useRef(null)
  const drawingRef = useRef(false)
  const lastRef = useRef(null)
  const [hasDrawing, setHasDrawing] = useState(false)

  useEffect(() => {
    const canvas = canvasRef.current
    if (!canvas) return
    const scale = window.devicePixelRatio || 1
    const rect = canvas.getBoundingClientRect()
    canvas.width = Math.max(300, rect.width) * scale
    canvas.height = 160 * scale
    const ctx = canvas.getContext('2d')
    ctx.scale(scale, scale)
    ctx.lineWidth = 2.2
    ctx.lineCap = 'round'
    ctx.strokeStyle = '#064e3b'
    ctx.fillStyle = '#ffffff'
    ctx.fillRect(0, 0, rect.width, 160)
  }, [])

  const point = (event) => {
    const canvas = canvasRef.current
    const rect = canvas.getBoundingClientRect()
    return { x: event.clientX - rect.left, y: event.clientY - rect.top }
  }

  const emit = () => {
    const canvas = canvasRef.current
    if (!canvas) return
    onChange(hasDrawing ? canvas.toDataURL('image/png') : '')
  }

  const start = (event) => {
    drawingRef.current = true
    lastRef.current = point(event)
    event.preventDefault()
  }
  const move = (event) => {
    if (!drawingRef.current) return
    const canvas = canvasRef.current
    const ctx = canvas.getContext('2d')
    const p = point(event)
    ctx.beginPath()
    ctx.moveTo(lastRef.current.x, lastRef.current.y)
    ctx.lineTo(p.x, p.y)
    ctx.stroke()
    lastRef.current = p
    if (!hasDrawing) setHasDrawing(true)
  }
  const end = () => {
    drawingRef.current = false
    // Canvas already scaled by devicePixelRatio; toDataURL captures full bitmap.
    if (canvasRef.current) onChange(canvasRef.current.toDataURL('image/png'))
  }
  const clear = () => {
    const canvas = canvasRef.current
    if (!canvas) return
    const ctx = canvas.getContext('2d')
    const scale = window.devicePixelRatio || 1
    ctx.save()
    ctx.setTransform(1, 0, 0, 1, 0, 0)
    ctx.scale(scale, scale)
    ctx.fillStyle = '#ffffff'
    ctx.fillRect(0, 0, canvas.width / scale, canvas.height / scale)
    ctx.restore()
    setHasDrawing(false)
    onChange('')
  }

  return (
    <div>
      <canvas
        ref={canvasRef}
        aria-label="Draw your signature here (optional — you may also sign the printed sheet)"
        className="signature-pad w-full rounded-lg border border-slate-300 bg-white"
        style={{ height: 160, touchAction: 'none' }}
        onPointerDown={start}
        onPointerMove={move}
        onPointerUp={end}
        onPointerLeave={end}
      />
      <div className="mt-2 flex flex-wrap items-center gap-3">
        <button
          type="button"
          onClick={clear}
          className="inline-flex items-center gap-1.5 rounded-lg border border-slate-300 px-3 py-1.5 text-sm font-medium text-slate-700 hover:bg-slate-50"
        >
          <Eraser className="h-4 w-4" aria-hidden="true" /> Clear signature
        </button>
        <span className="text-xs text-slate-500">
          Optional. Drawing is stored as a small image on this single document only.
        </span>
      </div>
    </div>
  )
}

export default function Documents() {
  const [docs, setDocs] = useState([])
  const [detail, setDetail] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')
  const [busy, setBusy] = useState(false)
  const [form, setForm] = useState({
    display_name: '', phone: '', county: '', role: 'customer', consent: false,
  })
  const [signatureData, setSignatureData] = useState('')

  const loadDetail = async (slug) => {
    const response = await documents.detail(slug)
    setDetail(response.data)
  }

  useEffect(() => {
    ;(async () => {
      try {
        const list = await documents.list()
        const items = list.data || []
        setDocs(items)
        if (items.length) await loadDetail(items[0].slug)
        else setError('No shared document is available yet. Please try again shortly.')
      } catch {
        setError('Could not load the shared document. Check your connection and retry.')
      } finally {
        setLoading(false)
      }
    })()
  }, [])

  const handleSign = async (event) => {
    event.preventDefault()
    if (!detail) return
    setBusy(true)
    setError('')
    setNotice('')
    try {
      const response = await documents.sign(detail.document.slug, {
        display_name: form.display_name.trim(),
        phone: form.phone.trim(),
        county: form.county.trim(),
        role: form.role,
        consent: form.consent,
        signature_data: signatureData || '',
      })
      setNotice(response.data.message || 'Thank you — your signature was added to the single shared document.')
      setForm({ display_name: '', phone: '', county: '', role: 'customer', consent: false })
      setSignatureData('')
      await loadDetail(detail.document.slug)
    } catch (err) {
      const data = err?.response?.data || {}
      setError(data.detail || data.consent?.[0] || data.display_name?.[0] || 'Could not add your signature. Please try again.')
    } finally {
      setBusy(false)
    }
  }

  if (loading) return <div className="mx-auto max-w-7xl px-4 py-8"><LoadingBlock label="Loading the shared document…" /></div>

  const doc = detail?.document
  const signatures = detail?.signatures || []
  const count = doc?.signature_count ?? signatures.length

  return (
    <div className="mx-auto max-w-7xl px-4 py-8 sm:px-6 lg:px-8">
      <PageHeader
        title="One shared document — many signatures"
        description="This is the single Safaricom Customer Care representation document. Every person signs the SAME document: sign digitally below, or print it and add your name to the paper sheet inside. One signature per person."
        actions={doc && (
          <>
            <a href={documents.printUrl(doc.slug)} target="_blank" rel="noreferrer" className="inline-flex items-center gap-2 rounded-lg border border-slate-300 bg-white px-4 py-2 text-sm font-medium text-slate-700 hover:bg-slate-50">
              <Printer className="h-4 w-4" aria-hidden="true" /> Print sheet
            </a>
            <a href={documents.pdfUrl(doc.slug)} className="inline-flex items-center gap-2 rounded-lg bg-emerald-700 px-4 py-2 text-sm font-medium text-white hover:bg-emerald-800">
              <FileText className="h-4 w-4" aria-hidden="true" /> Download PDF
            </a>
          </>
        )}
      />

      {error && <div className="mb-6"><Alert tone="error">{error}</Alert></div>}
      {notice && <div className="mb-6"><Alert tone="success">{notice}</Alert></div>}

      {!doc ? (
        <EmptyState title="No shared document yet" icon={FileText} />
      ) : (
        <>
          <div className="mb-8 grid grid-cols-1 gap-4 sm:grid-cols-3">
            <StatCard label="Signatures on this document" value={count} icon={Users} />
            <StatCard label="Goal" value={doc.goal_signatures} hint={`${doc.progress_pct}% of goal`} icon={BadgeCheck} />
            <StatCard label="Reference" value={doc.reference_code || '—'} icon={ShieldCheck} />
          </div>

          <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
            <section aria-labelledby="document-text-heading" className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm sm:p-7">
              <h2 id="document-text-heading" className="text-xl font-bold text-emerald-800">{doc.title}</h2>
              {doc.subtitle && <p className="mt-1 font-medium text-slate-700">{doc.subtitle}</p>}
              <div className="mt-4 space-y-3 text-sm leading-relaxed text-slate-700 sm:text-[15px]">
                {(doc.body || '').split('\n').map((para, i) =>
                  para.trim() ? <p key={i}>{para}</p> : <div key={i} />,
                )}
              </div>
              {doc.call_to_action && (
                <div className="mt-5 rounded-lg border-l-4 border-emerald-600 bg-emerald-50 p-4 text-sm font-medium text-emerald-900">
                  {doc.call_to_action}
                </div>
              )}
              <div className="mt-6">
                <div className="mb-1.5 flex justify-between text-sm text-slate-600">
                  <span>Progress to {doc.goal_signatures} signatures</span>
                  <span>{count} signed</span>
                </div>
                <div className="h-3 overflow-hidden rounded-full bg-slate-200" role="progressbar" aria-valuemin={0} aria-valuemax={doc.goal_signatures} aria-valuenow={Math.min(count, doc.goal_signatures)}>
                  <div className="h-full rounded-full bg-emerald-600 transition-all" style={{ width: `${doc.progress_pct}%` }} />
                </div>
              </div>
            </section>

            <section aria-labelledby="sign-heading" className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm sm:p-7">
              <h2 id="sign-heading" className="flex items-center gap-2 text-xl font-bold text-slate-900">
                <PenLine className="h-5 w-5 text-emerald-700" aria-hidden="true" /> Add your signature
              </h2>
              <p className="mt-1 text-sm text-slate-600">
                Your name, county, role and date are shown on the shared document. Your phone number is
                used only to prevent duplicates and is stored as a one-way hash — never shown publicly.
                Never write an ID number, M-PESA PIN or password.
              </p>
              <form onSubmit={handleSign} className="mt-4 space-y-4">
                <div>
                  <label htmlFor="signer-name" className="mb-1 block text-sm font-medium text-slate-700">Full name *</label>
                  <input id="signer-name" required minLength={2} value={form.display_name} onChange={(e) => setForm({ ...form, display_name: e.target.value })} className="w-full rounded-lg border border-slate-300 px-3 py-2.5 focus:border-emerald-600 focus:outline-none focus:ring-2 focus:ring-emerald-500" placeholder="e.g. Amina Otieno" autoComplete="name" />
                </div>
                <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
                  <div>
                    <label htmlFor="signer-phone" className="mb-1 block text-sm font-medium text-slate-700">Phone (optional, for duplicate-check only)</label>
                    <input id="signer-phone" type="tel" value={form.phone} onChange={(e) => setForm({ ...form, phone: e.target.value })} className="w-full rounded-lg border border-slate-300 px-3 py-2.5 focus:border-emerald-600 focus:outline-none focus:ring-2 focus:ring-emerald-500" placeholder="+254…" autoComplete="tel" />
                  </div>
                  <div>
                    <label htmlFor="signer-county" className="mb-1 block text-sm font-medium text-slate-700">County</label>
                    <input id="signer-county" list="ke-counties" value={form.county} onChange={(e) => setForm({ ...form, county: e.target.value })} className="w-full rounded-lg border border-slate-300 px-3 py-2.5 focus:border-emerald-600 focus:outline-none focus:ring-2 focus:ring-emerald-500" placeholder="Choose county" />
                    <datalist id="ke-counties">
                      {KENYA_COUNTIES.map((c) => <option key={c} value={c} />)}
                    </datalist>
                  </div>
                </div>
                <div>
                  <label htmlFor="signer-role" className="mb-1 block text-sm font-medium text-slate-700">I am signing as</label>
                  <select id="signer-role" value={form.role} onChange={(e) => setForm({ ...form, role: e.target.value })} className="w-full rounded-lg border border-slate-300 px-3 py-2.5 focus:border-emerald-600 focus:outline-none focus:ring-2 focus:ring-emerald-500">
                    {ROLES.map(([value, label]) => <option key={value} value={value}>{label}</option>)}
                  </select>
                </div>
                <div>
                  <span className="mb-1 block text-sm font-medium text-slate-700">Draw your signature (optional)</span>
                  <SignaturePad onChange={setSignatureData} />
                </div>
                <label className="flex items-start gap-2 text-sm text-slate-700">
                  <input type="checkbox" required checked={form.consent} onChange={(e) => setForm({ ...form, consent: e.target.checked })} className="mt-0.5 h-4 w-4 rounded border-slate-300 text-emerald-700 focus:ring-emerald-500" />
                  <span>I consent to my displayed name, county and role appearing on this single shared Safaricom representation document.</span>
                </label>
                <button type="submit" disabled={busy || !doc.is_open} className="w-full rounded-lg bg-emerald-700 px-5 py-3 text-sm font-semibold text-white hover:bg-emerald-800 disabled:opacity-60 sm:w-auto">
                  {busy ? 'Adding your signature…' : 'Sign this document'}
                </button>
                {!doc.is_open && <p className="text-sm text-red-600">This document is no longer accepting signatures.</p>}
              </form>
            </section>
          </div>

          <section aria-labelledby="signatures-heading" className="mt-8">
            <h2 id="signatures-heading" className="mb-4 flex items-center gap-2 text-xl font-semibold text-slate-900">
              <Users className="h-5 w-5 text-emerald-700" aria-hidden="true" /> Signatures on this single document ({count})
            </h2>
            {signatures.length === 0 ? (
              <EmptyState title="No digital signatures yet — be the first, or use the printed paper sheet." icon={PenLine} />
            ) : (
              <div className="overflow-x-auto rounded-xl border border-slate-200 bg-white shadow-sm">
                <table className="min-w-full text-left text-sm">
                  <thead className="border-b border-slate-200 bg-emerald-50 text-emerald-900">
                    <tr>
                      <th scope="col" className="px-4 py-3 font-semibold">#</th>
                      <th scope="col" className="px-4 py-3 font-semibold">Name</th>
                      <th scope="col" className="px-4 py-3 font-semibold">County</th>
                      <th scope="col" className="hidden px-4 py-3 font-semibold sm:table-cell">Role</th>
                      <th scope="col" className="px-4 py-3 font-semibold">Date</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100">
                    {signatures.map((sig, i) => (
                      <tr key={sig.id} className="hover:bg-slate-50">
                        <td className="px-4 py-3 text-slate-500">{i + 1}</td>
                        <td className="px-4 py-3 font-medium text-slate-900">{sig.display_name}</td>
                        <td className="px-4 py-3 text-slate-600">{sig.county || '—'}</td>
                        <td className="hidden px-4 py-3 sm:table-cell"><Badge tone="emerald">{sig.role_display}</Badge></td>
                        <td className="px-4 py-3 text-slate-600">{formatDate(sig.signed_at)}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
            <p className="mt-3 text-sm text-slate-500">
              Prefer paper? Use <strong>Print sheet</strong> above — the printed page contains this same
              document plus blank rows so many people can sign one sheet at a Safaricom Customer Care shop.
            </p>
          </section>
        </>
      )}
    </div>
  )
}
