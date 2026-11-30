
import { useState } from 'react'
import {
  Search as SearchIcon,
  FileText,
  LoaderCircle,
  SlidersHorizontal,
  Sparkles,
} from 'lucide-react'
import { searchAPI } from '../services/api'

export default function Search() {
  const [query, setQuery] = useState('')
  const [k, setK] = useState(5)
  const [results, setResults] = useState([])
  const [totalResults, setTotalResults] = useState(0)
  const [searchedQuery, setSearchedQuery] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [hasSearched, setHasSearched] = useState(false)

  const handleSearch = async (event) => {
    event.preventDefault()

    const searchQuery = query.trim()

    if (!searchQuery || loading) return

    setLoading(true)
    setError('')
    setResults([])
    setTotalResults(0)
    setHasSearched(false)

    try {
      const response = await searchAPI.search({
        query: searchQuery,
        k: Number(k),
      })

      const data = response.data

      setResults(data.results || [])
      setTotalResults(data.total_results || 0)
      setSearchedQuery(data.query || searchQuery)
      setHasSearched(true)
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        'Search failed. Please try again.'
      )
    } finally {
      setLoading(false)
    }
  }

  const formatScore = (score) => {
    if (score === null || score === undefined) return 'N/A'

    const numericScore = Number(score)

    return Number.isFinite(numericScore)
      ? numericScore.toFixed(4)
      : 'N/A'
  }

  return (
    <div className="search-page">
      <div className="page-heading">
        <div>
          <h1>Document Search</h1>
          <p>
            Find relevant information across your uploaded PDF documents.
          </p>
        </div>
      </div>

      <form className="search-panel" onSubmit={handleSearch}>
        <div className="search-input-wrapper">
          <SearchIcon size={21} />

          <input
            type="text"
            value={query}
            onChange={(event) => setQuery(event.target.value)}
            placeholder="Search your documents..."
            disabled={loading}
          />
        </div>

        <div className="search-controls">
          <label>
            <SlidersHorizontal size={16} />
            Results
          </label>

          <select
            value={k}
            onChange={(event) => setK(Number(event.target.value))}
            disabled={loading}
          >
            <option value={3}>3</option>
            <option value={5}>5</option>
            <option value={10}>10</option>
            <option value={15}>15</option>
            <option value={20}>20</option>
          </select>

          <button
            type="submit"
            className="search-button"
            disabled={loading || !query.trim()}
          >
            {loading ? (
              <>
                <LoaderCircle size={18} />
                Searching...
              </>
            ) : (
              <>
                <SearchIcon size={18} />
                Search
              </>
            )}
          </button>
        </div>
      </form>

      {error && (
        <div className="search-error">
          {error}
        </div>
      )}

      {loading && (
        <div className="search-loading">
          <LoaderCircle size={24} />
          <p>Searching, reranking and expanding document context...</p>
        </div>
      )}

      {!loading && hasSearched && (
        <div className="search-results-section">
          <div className="search-results-heading">
            <div>
              <h2>Search Results</h2>
              <p>
                {totalResults} result chunks for "{searchedQuery}"
              </p>
            </div>
          </div>

          {results.length === 0 ? (
            <div className="search-empty">
              <FileText size={35} />
              <h3>No relevant results found</h3>
              <p>Try a different search phrase or question.</p>
            </div>
          ) : (
            <div className="search-results-list">
              {results.map((result, index) => {
                const metadata = result.metadata || {}

                return (
                  <article
                    className="search-result-card"
                    key={`${metadata.document_id || 'doc'}-${metadata.chunk_id ?? index}`}
                  >
                    <div className="result-card-heading">
                      <div className="result-document">
                        <FileText size={19} />

                        <div>
                          <h3>
                            {metadata.filename || 'Uploaded document'}
                          </h3>

                          <p>
                            Page {metadata.page_number ?? 'N/A'}
                            {' · '}
                            Chunk {metadata.chunk_id ?? 'N/A'}
                          </p>
                        </div>
                      </div>

                      <span
                        className={`result-type ${
                          result.is_retrieved
                            ? 'retrieved'
                            : 'expanded'
                        }`}
                      >
                        {result.is_retrieved
                          ? 'Retrieved'
                          : 'Context expanded'}
                      </span>
                    </div>

                    <div className="result-text">
                      {result.text}
                    </div>

                    {result.is_retrieved && (
                      <div className="result-scores">
                        <span>
                          Hybrid score: <strong>
                            {formatScore(result.hybrid_score)}
                          </strong>
                        </span>

                        <span>
                          Rerank score: <strong>
                            {formatScore(result.rerank_score)}
                          </strong>
                        </span>
                      </div>
                    )}
                  </article>
                )
              })}
            </div>
          )}
        </div>
      )}

      {!loading && !hasSearched && !error && (
        <div className="search-empty-state">
          <div className="search-empty-icon">
            <Sparkles size={32} />
          </div>

          <h2>Search your knowledge base</h2>

          <p>
            Enter a question or keyword to find relevant passages
            from your uploaded documents.
          </p>
        </div>
      )}
    </div>
  )
}
