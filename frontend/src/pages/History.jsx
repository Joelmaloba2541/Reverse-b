import { useState, useEffect } from 'react'
import { History as HistoryIcon, RefreshCw, Clock } from 'lucide-react'
import axios from 'axios'

export default function History() {
  const [lookups, setLookups] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    fetchHistory()
  }, [])

  const fetchHistory = async () => {
    try {
      setLoading(true)
      const response = await axios.get('/api/lookups/history/')
      setLookups(response.data)
    } catch (error) {
      console.error('Error fetching history:', error)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      <div className="flex justify-between items-center mb-8">
        <h1 className="text-3xl font-bold text-slate-900">Search History</h1>
        <button
          onClick={fetchHistory}
          className="flex items-center space-x-2 bg-sky-600 text-white px-4 py-2 rounded-lg hover:bg-sky-700 transition-colors"
        >
          <RefreshCw className="h-4 w-4" />
          <span>Refresh</span>
        </button>
      </div>

      {loading ? (
        <div className="text-center py-12">
          <div className="inline-block animate-spin rounded-full h-8 w-8 border-b-2 border-sky-600"></div>
          <p className="mt-4 text-slate-600">Loading history...</p>
        </div>
      ) : lookups.length === 0 ? (
        <div className="bg-white border border-slate-200 rounded-lg p-12 text-center">
          <HistoryIcon className="h-12 w-12 text-slate-400 mx-auto mb-4" />
          <p className="text-slate-600">No search history yet. Start searching to see your history here.</p>
        </div>
      ) : (
        <div className="space-y-4">
          {lookups.map((lookup) => (
            <div key={lookup.id} className="bg-white border border-slate-200 rounded-lg p-6 shadow-sm hover:shadow-md transition-shadow">
              <div className="flex items-start justify-between">
                <div className="flex items-start space-x-4">
                  <div className="bg-purple-100 p-3 rounded-lg">
                    <Clock className="h-6 w-6 text-purple-600" />
                  </div>
                  <div>
                    <h3 className="text-lg font-semibold text-slate-900 mb-1">{lookup.query}</h3>
                    <p className="text-sm text-slate-500 mb-2">
                      {new Date(lookup.created_at).toLocaleString()}
                    </p>
                    {lookup.data_source_name && (
                      <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-sky-100 text-sky-800">
                        {lookup.data_source_name}
                      </span>
                    )}
                  </div>
                </div>
                <div className="text-right">
                  <p className="text-sm text-slate-500 mb-1">Results</p>
                  <p className="text-2xl font-bold text-slate-900">{lookup.results.count || 0}</p>
                </div>
              </div>
              {lookup.results.matches && lookup.results.matches.length > 0 && (
                <div className="mt-4 pt-4 border-t border-slate-200">
                  <p className="text-sm text-slate-500 mb-2">Top matches:</p>
                  <div className="flex flex-wrap gap-2">
                    {lookup.results.matches.map((match, index) => (
                      <span
                        key={index}
                        className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-slate-100 text-slate-700"
                      >
                        {match}
                      </span>
                    ))}
                  </div>
                </div>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
