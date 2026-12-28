import { useEffect, useState } from 'react'
import { Accessibility, Globe2, Moon, Sun } from 'lucide-react'
import { availableLanguages, useI18n } from '../lib/i18n'

const LARGE_TEXT_KEY = 'reverse_large_text'
const CONTRAST_KEY = 'reverse_high_contrast'

export default function AccessibilityBar() {
  const { t, locale, setLocale } = useI18n()
  const [largeText, setLargeText] = useState(() => localStorage.getItem(LARGE_TEXT_KEY) === '1')
  const [highContrast, setHighContrast] = useState(() => localStorage.getItem(CONTRAST_KEY) === '1')

  useEffect(() => {
    document.documentElement.classList.toggle('a11y-large-text', largeText)
    document.documentElement.classList.toggle('a11y-high-contrast', highContrast)
    localStorage.setItem(LARGE_TEXT_KEY, largeText ? '1' : '0')
    localStorage.setItem(CONTRAST_KEY, highContrast ? '1' : '0')
  }, [largeText, highContrast])

  return (
    <div className="bg-slate-900 text-slate-100 text-xs sm:text-sm">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-1.5 flex flex-wrap items-center justify-between gap-2">
        <a href="#main-content" className="skip-link rounded bg-white text-slate-900 px-3 py-1 font-semibold">
          {t('skipToContent')}
        </a>
        <div className="flex flex-wrap items-center gap-3 sm:gap-4">
          <span className="inline-flex items-center gap-1.5 text-slate-300">
            <Accessibility className="h-4 w-4" aria-hidden="true" />
            <span className="hidden sm:inline">Accessibility</span>
          </span>
          <button
            type="button"
            onClick={() => setLargeText((value) => !value)}
            aria-pressed={largeText}
            className="underline-offset-2 hover:underline focus-visible:outline focus-visible:outline-2 focus-visible:outline-white rounded"
          >
            {t('textSize')}
          </button>
          <button
            type="button"
            onClick={() => setHighContrast((value) => !value)}
            aria-pressed={highContrast}
            className="inline-flex items-center gap-1 underline-offset-2 hover:underline focus-visible:outline focus-visible:outline-2 focus-visible:outline-white rounded"
          >
            {highContrast ? <Sun className="h-4 w-4" aria-hidden="true" /> : <Moon className="h-4 w-4" aria-hidden="true" />}
            {highContrast ? t('normalContrast') : t('highContrast')}
          </button>
          <label className="inline-flex items-center gap-1.5">
            <Globe2 className="h-4 w-4 text-slate-300" aria-hidden="true" />
            <span className="sr-only">{t('language')}</span>
            <select
              value={locale}
              onChange={(event) => setLocale(event.target.value)}
              aria-label={t('language')}
              className="bg-slate-800 text-slate-100 border border-slate-600 rounded px-1.5 py-0.5 focus-visible:outline focus-visible:outline-2 focus-visible:outline-white"
            >
              {availableLanguages.map((language) => (
                <option key={language.code} value={language.code}>
                  {language.label}
                </option>
              ))}
            </select>
          </label>
        </div>
      </div>
    </div>
  )
}
