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
import './App.css'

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
              <Route path="/datasources" element={<DataSources />} />
              <Route path="/search" element={<Search />} />
              <Route path="/history" element={<History />} />
            </Routes>
          </main>
        </div>
      </Router>
    </I18nProvider>
  )
}

export default App
