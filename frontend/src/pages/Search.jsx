import { useState } from 'react'
import { Search as SearchIcon, Loader2, Database } from 'lucide-react'
import axios from 'axios'

export default function Search() {
  const [query, setQuery] = useState('')
  const [dataType, setDataType] = useState('')
  const [results, setResults] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const handleSearch = async (e) => {
    e.preventDefault()
    if (!query.trim()) return

    setLoading(true)
    setError('')
    setResults(null)

    try {
      const response = await axios.post('/api/lookups/search/', {
        query: query.trim(),
        data_type: dataType
      })
      setResults(response.data)
    } catch (error) {
      setError('Failed to perform search. Please try again.')
      console.error('Search error:', error)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      <h1 className="text-3xl font-bold text-slate-900 mb-8">Reverse Search</h1>

      <div className="bg-white border border-slate-200 rounded-lg p-6 shadow-sm mb-8">
        <form onSubmit={handleSearch} className="space-y-4">
          <div>
            <label htmlFor="query" className="block text-sm font-medium text-slate-700 mb-2">
              Search Query
            </label>
            <input
              type="text"
              id="query"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Enter IP, email, domain, or phone number..."
              className="w-full px-4 py-3 border border-slate-300 rounded-lg focus:ring-2 focus:ring-sky-500 focus:border-sky-500 outline-none"
            />
          </div>

          <div>
            <label htmlFor="dataType" className="block text-sm font-medium text-slate-700 mb-2">
              Data Type (Optional)
            </label>
            <select
              id="dataType"
              value={dataType}
              onChange={(e) => setDataType(e.target.value)}
              className="w-full px-4 py-3 border border-slate-300 rounded-lg focus:ring-2 focus:ring-sky-500 focus:border-sky-500 outline-none"
            >
              <option value="">All Types</option>
              <option value="IP Address">IP Address</option>
              <option value="Email">Email</option>
              <option value="Domain">Domain</option>
              <option value="Phone">Phone</option>
            </select>
          </div>

          <button
            type="submit"
            disabled={loading || !query.trim()}
            className="w-full flex items-center justify-center space-x-2 bg-sky-600 text-white px-6 py-3 rounded-lg font-medium hover:bg-sky-700 transition-colors disabled:bg-slate-400 disabled:cursor-not-allowed"
          >
            {loading ? (
              <>
                <Loader2 className="h-5 w-5 animate-spin" />
                <span>Searching...</span>
              </>
            ) : (
              <>
                <SearchIcon className="h-5 w-5" />
                <span>Search</span>
              </>
            )}
          </button>
        </form>
      </div>

      {error && (
        <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-lg mb-8">
          {error}
        </div>
      )}

      {results && (
        <div className="space-y-6">
          <div className="bg-white border border-slate-200 rounded-lg p-6 shadow-sm">
            <h2 className="text-xl font-semibold text-slate-900 mb-4">Search Results</h2>
            <div className="grid grid-cols-2 gap-4 mb-4">
              <div>
                <p className="text-sm text-slate-500">Query</p>
                <p className="font-medium text-slate-900">{results.query}</p>
              </div>
              <div>
                <p className="text-sm text-slate-500">Total Matches</p>
                <p className="font-medium text-slate-900">{results.total_count}</p>
              </div>
            </div>
          </div>

          {results.results.length > 0 ? (
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              {results.results.map((result) => (
                <div key={result.id} className="bg-white border border-slate-200 rounded-lg p-6 shadow-sm hover:shadow-md transition-shadow">
                  <div className="flex items-start justify-between mb-4">
                    <div className="bg-sky-100 p-3 rounded-lg">
                      <Database className="h-6 w-6 text-sky-600" />
                    </div>
                    <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-emerald-100 text-emerald-800">
                      {result.data_source_name}
                    </span>
                  </div>
                  <h3 className="text-lg font-semibold text-slate-900 mb-2">{result.identifier}</h3>
                  <div className="bg-slate-50 rounded-lg p-4">
                    <pre className="text-sm text-slate-700 overflow-x-auto">
                      {JSON.stringify(result.data, null, 2)}
                    </pre>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <div className="bg-white border border-slate-200 rounded-lg p-12 text-center">
              <Database className="h-12 w-12 text-slate-400 mx-auto mb-4" />
              <p className="text-slate-600">No results found for your query</p>
            </div>
          )}
        </div>
      )}
    </div>
  )
}
