import { BrowserRouter as Router, Routes, Route } from 'react-router-dom'
import { I18nProvider } from './lib/i18n'
import AccessibilityBar from './components/AccessibilityBar'
import Navbar from './components/Navbar'
import Home from './pages/Home'
import DataSources from './pages/DataSources'
import Search from './pages/Search'
import History from './pages/History'
import SponsoredAccess from './pages/SponsoredAccess'
import SponsorDashboard from './pages/SponsorDashboard'
import IspDashboard from './pages/IspDashboard'
import Support from './pages/Support'
import Privacy from './pages/Privacy'
import Proposal from './pages/Proposal'
import DataTransfers from './pages/DataTransfers'
import EmergencyAccess from './pages/EmergencyAccess'
import Documents from './pages/Documents'
import './App.css'

function Footer() {
  return (
    <footer className="border-t border-slate-200 bg-white">
      <div className="mx-auto grid max-w-7xl gap-3 px-4 py-6 text-sm text-slate-600 sm:grid-cols-3 sm:px-6 lg:px-8">
        <p><span className="font-semibold text-slate-900">Reverse Browse</span> — Safaricom proposal simulation.</p>
        <p>Simulation only: no real Safaricom billing, M-PESA, USSD gateway or network policy is connected.</p>
        <p className="sm:text-right">No browsing history is stored or sold. Aggregates only.</p>
      </div>
    </footer>
  )
}

function NotFound() {
  return (
    <div className="mx-auto max-w-3xl px-4 py-16 text-center">
      <h1 className="text-3xl font-bold text-slate-900">Page not found</h1>
      <p className="mt-2 text-slate-600">That page does not exist in this simulation.</p>
      <a href="/" className="mt-4 inline-block rounded-lg bg-emerald-700 px-5 py-2.5 font-medium text-white hover:bg-emerald-800">Back to home</a>
    </div>
  )
}

function App() {
  return (
    <I18nProvider>
      <Router>
        <div className="min-h-screen bg-slate-50 text-slate-900">
          <AccessibilityBar />
          <Navbar />
          <main id="main-content" tabIndex="-1">
            <Routes>
              <Route path="/" element={<Home />} />
              <Route path="/sponsored" element={<SponsoredAccess />} />
              <Route path="/sponsor" element={<SponsorDashboard />} />
              <Route path="/isp" element={<IspDashboard />} />
              <Route path="/support" element={<Support />} />
              <Route path="/privacy" element={<Privacy />} />
              <Route path="/proposal" element={<Proposal />} />
              <Route path="/transfers" element={<DataTransfers />} />
              <Route path="/emergency" element={<EmergencyAccess />} />
              <Route path="/documents" element={<Documents />} />
              <Route path="/datasources" element={<DataSources />} />
              <Route path="/search" element={<Search />} />
              <Route path="/history" element={<History />} />
              <Route path="*" element={<NotFound />} />
            </Routes>
          </main>
          <Footer />
        </div>
      </Router>
    </I18nProvider>
  )
}

export default App
