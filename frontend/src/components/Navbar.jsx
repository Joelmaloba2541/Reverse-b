import { useState } from 'react'
import { Link, NavLink } from 'react-router-dom'
import {
  ArrowLeftRight,
  ChevronDown,
  Database,
  Gauge,
  HandCoins,
  History,
  Home,
  LifeBuoy,
  Menu,
  Search,
  ShieldCheck,
  Siren,
  Store,
  Wifi,
  X,
  FileText,
} from 'lucide-react'
import { useI18n } from '../lib/i18n'

function navClass({ isActive }) {
  return [
    'flex items-center gap-1.5 rounded-md px-2.5 py-2 text-sm font-medium transition-colors',
    isActive
      ? 'bg-sky-50 text-sky-700'
      : 'text-slate-700 hover:bg-slate-100 hover:text-sky-700',
  ].join(' ')
}

function closeDetails(event) {
  const details = event.currentTarget.closest('details')
  if (details) details.removeAttribute('open')
}

export default function Navbar() {
  const { t } = useI18n()
  const [open, setOpen] = useState(false)

  const primary = [
    { to: '/', label: t('home'), icon: Home, end: true },
    { to: '/sponsored', label: 'Reverse Browse', icon: HandCoins },
    { to: '/documents', label: 'Sign the document', icon: FileText },
    { to: '/proposal', label: 'Proposal', icon: Store },
  ]
  const secondary = [
    { to: '/sponsor', label: t('sponsorDashboard'), icon: Store },
    { to: '/isp', label: t('ispDashboard'), icon: Wifi },
    { to: '/transfers', label: 'Transfer data', icon: ArrowLeftRight },
    { to: '/emergency', label: 'Emergency access', icon: Siren },
    { to: '/support', label: t('support'), icon: LifeBuoy },
    { to: '/privacy', label: t('privacy'), icon: ShieldCheck },
    { href: '/lite/', label: t('lite'), icon: Gauge },
    { to: '/datasources', label: t('dataSources') + ' (demo)', icon: Database },
    { to: '/search', label: t('search') + ' (demo)', icon: Search },
    { to: '/history', label: t('history') + ' (demo)', icon: History },
  ]

  return (
    <nav className="sticky top-0 z-40 border-b border-slate-200 bg-white/95 shadow-sm backdrop-blur" aria-label="Main navigation">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex justify-between h-16 gap-3">
          <div className="flex items-center min-w-0">
            <Link to="/" className="flex items-center gap-2 min-w-0" onClick={() => setOpen(false)}>
              <Database className="h-8 w-8 flex-none text-sky-600" aria-hidden="true" />
              <span className="truncate text-lg sm:text-xl font-bold text-slate-900">Reverse Browse</span>
            </Link>
          </div>

          <div className="hidden lg:flex items-center gap-1">
            {primary.map((item) => (
              <NavLink key={item.to} to={item.to} end={item.end} className={navClass}>
                <item.icon className="h-4 w-4" aria-hidden="true" />
                <span>{item.label}</span>
              </NavLink>
            ))}
            <details className="relative">
              <summary className="flex cursor-pointer list-none items-center gap-1 rounded-md px-2.5 py-2 text-sm font-medium text-slate-700 hover:bg-slate-100 hover:text-sky-700">
                More <ChevronDown className="h-4 w-4" aria-hidden="true" />
              </summary>
              <div className="absolute right-0 z-20 mt-1 w-60 rounded-lg border border-slate-200 bg-white p-1.5 shadow-lg">
                {secondary.map((item) =>
                  item.href ? (
                    <a
                      key={item.href}
                      href={item.href}
                      onClick={closeDetails}
                      className="flex items-center gap-2 rounded-md px-3 py-2 text-sm text-slate-700 hover:bg-slate-100 hover:text-sky-700"
                    >
                      <item.icon className="h-4 w-4" aria-hidden="true" />
                      {item.label}
                    </a>
                  ) : (
                    <NavLink key={item.to} to={item.to} onClick={closeDetails} className={navClass}>
                      <item.icon className="h-4 w-4" aria-hidden="true" />
                      <span>{item.label}</span>
                    </NavLink>
                  ),
                )}
              </div>
            </details>
          </div>

          <div className="hidden md:flex items-center pl-2">
            <NavLink to="/documents" className="rounded-lg bg-emerald-700 px-3.5 py-2 text-sm font-semibold text-white hover:bg-emerald-800">
              Sign the document
            </NavLink>
          </div>

          <div className="flex items-center lg:hidden">
            <button
              type="button"
              onClick={() => setOpen((value) => !value)}
              aria-expanded={open}
              aria-controls="mobile-menu"
              className="inline-flex items-center justify-center rounded-md p-2 text-slate-700 hover:bg-slate-100"
            >
              <span className="sr-only">{open ? 'Close menu' : 'Open menu'}</span>
              {open ? <X className="h-6 w-6" aria-hidden="true" /> : <Menu className="h-6 w-6" aria-hidden="true" />}
            </button>
          </div>
        </div>
      </div>

      {open && (
        <div id="mobile-menu" className="lg:hidden border-t border-slate-200 bg-white">
          <div className="max-w-7xl mx-auto px-3 py-3 grid gap-1">
            {[...primary, ...secondary].map((item) =>
              item.href ? (
                <a
                  key={item.href}
                  href={item.href}
                  onClick={() => setOpen(false)}
                  className="flex items-center gap-2 rounded-md px-3 py-2 text-sm font-medium text-slate-700 hover:bg-slate-100"
                >
                  <item.icon className="h-4 w-4" aria-hidden="true" />
                  {item.label}
                </a>
              ) : (
                <NavLink key={item.to} to={item.to} end={item.end} onClick={() => setOpen(false)} className={navClass}>
                  <item.icon className="h-4 w-4" aria-hidden="true" />
                  <span>{item.label}</span>
                </NavLink>
              ),
            )}
          </div>
        </div>
      )}
    </nav>
  )
}
