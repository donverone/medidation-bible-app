import { useState } from 'react'
import { Search, Loader2 } from 'lucide-react'
import { SearchResult } from '../types'
import apiService from '../services/api'

interface SearchPanelProps {
  collectionName: string
}

export default function SearchPanel({ collectionName }: SearchPanelProps) {
  const [query, setQuery] = useState('')
  const [topK, setTopK] = useState(5)
  const [results, setResults] = useState<SearchResult[]>([])
  const [loading, setLoading] = useState(false)

  const handleSearch = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!query.trim()) return

    setLoading(true)
    try {
      const response = await apiService.search(query, topK, collectionName)
      setResults(response.results)
    } catch (error) {
      console.error('Erreur de recherche:', error)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="h-full flex flex-col">
      {/* Search Form */}
      <div className="bg-white border-b border-gray-200 p-6">
        <form onSubmit={handleSearch} className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Recherche sémantique
            </label>
            <div className="flex gap-2">
              <input
                type="text"
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                placeholder="Ex: passages sur l'amour de Dieu"
                className="flex-1 px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
              />
              <button
                type="submit"
                disabled={loading || !query.trim()}
                className="px-6 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 disabled:opacity-50 flex items-center gap-2"
              >
                {loading ? (
                  <Loader2 className="w-5 h-5 animate-spin" />
                ) : (
                  <Search className="w-5 h-5" />
                )}
                Rechercher
              </button>
            </div>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Nombre de résultats: {topK}
            </label>
            <input
              type="range"
              min="1"
              max="20"
              value={topK}
              onChange={(e) => setTopK(Number(e.target.value))}
              className="w-full"
            />
          </div>
        </form>
      </div>

      {/* Results */}
      <div className="flex-1 overflow-y-auto p-6">
        {results.length === 0 ? (
          <div className="text-center text-gray-500 mt-20">
            <Search className="w-12 h-12 mx-auto mb-4 text-gray-400" />
            <p className="text-lg">Aucun résultat</p>
            <p className="text-sm">Effectuez une recherche pour commencer</p>
          </div>
        ) : (
          <div className="space-y-4">
            <p className="text-sm text-gray-600">
              {results.length} résultat(s) trouvé(s)
            </p>
            {results.map((result, index) => (
              <div
                key={index}
                className="bg-white border border-gray-200 rounded-lg p-4"
              >
                <div className="flex items-start justify-between mb-2">
                  <span className="text-sm font-medium text-gray-900">
                    Résultat {index + 1}
                  </span>
                  <span className="text-xs bg-primary-100 text-primary-700 px-2 py-1 rounded">
                    Score: {result.score.toFixed(3)}
                  </span>
                </div>
                <p className="text-gray-700 mb-3">{result.content}</p>
                <details className="text-sm">
                  <summary className="cursor-pointer text-gray-500">
                    Métadonnées
                  </summary>
                  <pre className="mt-2 bg-gray-50 p-2 rounded text-xs overflow-x-auto">
                    {JSON.stringify(result.metadata, null, 2)}
                  </pre>
                </details>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}
