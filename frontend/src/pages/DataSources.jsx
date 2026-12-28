import { useState, useEffect } from 'react'
import { Database, RefreshCw } from 'lucide-react'
import axios from 'axios'

export default function DataSources() {
  const [dataSources, setDataSources] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    fetchDataSources()
  }, [])

  const fetchDataSources = async () => {
    try {
      setLoading(true)
      const response = await axios.get('/api/datasources/')
      setDataSources(response.data)
    } catch (error) {
      console.error('Error fetching data sources:', error)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      <div className="flex justify-between items-center mb-8">
        <h1 className="text-3xl font-bold text-slate-900">Data Sources</h1>
        <button
          onClick={fetchDataSources}
          className="flex items-center space-x-2 bg-sky-600 text-white px-4 py-2 rounded-lg hover:bg-sky-700 transition-colors"
        >
          <RefreshCw className="h-4 w-4" />
          <span>Refresh</span>
        </button>
      </div>

      {loading ? (
        <div className="text-center py-12">
          <div className="inline-block animate-spin rounded-full h-8 w-8 border-b-2 border-sky-600"></div>
          <p className="mt-4 text-slate-600">Loading data sources...</p>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {dataSources.map((source) => (
            <div key={source.id} className="bg-white border border-slate-200 rounded-lg p-6 shadow-sm hover:shadow-md transition-shadow">
              <div className="flex items-start justify-between mb-4">
                <div className="bg-sky-100 p-3 rounded-lg">
                  <Database className="h-6 w-6 text-sky-600" />
                </div>
                <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-sky-100 text-sky-800">
                  {source.data_type}
                </span>
              </div>
              <h3 className="text-lg font-semibold text-slate-900 mb-2">{source.name}</h3>
              <p className="text-slate-600 text-sm mb-4">{source.description}</p>
              <div className="flex items-center justify-between text-sm">
                <span className="text-slate-500">
                  {source.record_count} records
                </span>
                {source.source_url && (
                  <a
                    href={source.source_url}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="text-sky-600 hover:text-sky-700"
                  >
                    View Source
                  </a>
                )}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
