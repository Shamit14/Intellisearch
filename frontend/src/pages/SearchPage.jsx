import { useState } from 'react';
import { Link } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import API from '../api/axios';
import './SearchPage.css';

export default function SearchPage() {
  const { user, logout } = useAuth();

  // Search state
  const [query, setQuery] = useState('');
  const [topK, setTopK] = useState(10);
  const [minScore, setMinScore] = useState(0.0);
  const [sourceFilter, setSourceFilter] = useState('');
  const [showFilters, setShowFilters] = useState(false);

  // Results state
  const [results, setResults] = useState(null);
  const [insight, setInsight] = useState(null);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [searched, setSearched] = useState(false);

  const handleSearch = async (e) => {
    e.preventDefault();
    if (!query.trim()) return;

    setLoading(true);
    setError('');
    setInsight(null);
    setResults(null);
    setSearched(true);

    try {
      const res = await API.post('/search/', {
        query: query.trim(),
        top_k: topK,
        min_score: minScore,
        source_filter: sourceFilter || null,
      });
      setResults(res.data.results);
      setTotal(res.data.total);
      setInsight(res.data.insight);
    } catch (err) {
      setError(err.response?.data?.detail || 'Search failed. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="search-page">
      {/* ─── Header ─── */}
      <header className="header glass-card">
        <div className="header-inner">
          <h1 className="header-logo">⚡ IntelliSearch</h1>
          <div className="header-right">
            {user?.is_admin && (
              <Link to="/admin" className="btn btn-secondary btn-sm" id="admin-link">
                Admin
              </Link>
            )}
            <span className="header-user">{user?.username}</span>
            <button className="btn btn-danger btn-sm" onClick={logout} id="logout-btn">
              Logout
            </button>
          </div>
        </div>
      </header>

      <main className="search-main container">
        {/* ─── Search Bar ─── */}
        <form className="search-bar-wrapper fade-in" onSubmit={handleSearch}>
          <div className="search-bar glass-card">
            <input
              id="search-input"
              className="search-input"
              type="text"
              placeholder="Ask anything… e.g. What is machine learning?"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              minLength={1}
              maxLength={500}
              required
              autoFocus
            />
            <button id="search-btn" className="btn btn-primary" type="submit" disabled={loading}>
              {loading ? <div className="spinner" /> : 'Search'}
            </button>
          </div>

          <button
            type="button"
            className="filters-toggle"
            onClick={() => setShowFilters(!showFilters)}
            id="filters-toggle"
          >
            {showFilters ? '▲ Hide Filters' : '▼ Filters'}
          </button>

          {showFilters && (
            <div className="filters-panel glass-card fade-in">
              <div className="filter-item">
                <label className="form-label" htmlFor="top-k">Results (top_k)</label>
                <input
                  id="top-k"
                  className="form-input"
                  type="number"
                  min={1}
                  max={50}
                  value={topK}
                  onChange={(e) => setTopK(Math.min(50, Math.max(1, Number(e.target.value))))}
                />
              </div>
              <div className="filter-item">
                <label className="form-label" htmlFor="min-score">
                  Min Score: {minScore.toFixed(1)}
                </label>
                <input
                  id="min-score"
                  className="filter-slider"
                  type="range"
                  min={0}
                  max={1}
                  step={0.1}
                  value={minScore}
                  onChange={(e) => setMinScore(Number(e.target.value))}
                />
              </div>
              <div className="filter-item">
                <label className="form-label" htmlFor="source-filter">Source Domain</label>
                <input
                  id="source-filter"
                  className="form-input"
                  type="text"
                  placeholder="e.g. espncricinfo.com"
                  value={sourceFilter}
                  onChange={(e) => setSourceFilter(e.target.value)}
                />
              </div>
            </div>
          )}
        </form>

        {/* ─── Insight Box ─── */}
        {insight && (
          <div className="insight-box glass-card fade-in" id="insight-box">
            <div className="insight-icon">💡</div>
            <p className="insight-text">{insight}</p>
          </div>
        )}

        {/* ─── Loading ─── */}
        {loading && (
          <div className="loading-center">
            <div className="spinner spinner-lg" />
          </div>
        )}

        {/* ─── Error ─── */}
        {error && <div className="alert alert-error fade-in">{error}</div>}

        {/* ─── Results ─── */}
        {!loading && results && (
          <div className="results-section fade-in">
            <p className="results-count">
              {total} result{total !== 1 ? 's' : ''} found
            </p>

            {results.length === 0 ? (
              <div className="empty-state">
                <p>No results found. Try a different query or adjust your filters.</p>
              </div>
            ) : (
              <div className="results-list">
                {results.map((r, i) => (
                  <div className="result-card glass-card" key={i} style={{ animationDelay: `${i * 0.05}s` }}>
                    <div className="result-header">
                      <h3 className="result-title">{r.title}</h3>
                      <span className="result-score">{(r.score * 100).toFixed(1)}%</span>
                    </div>
                    <p className="result-snippet">{r.snippet}</p>
                    <div className="result-meta">
                      <a
                        className="result-url"
                        href={r.url}
                        target="_blank"
                        rel="noopener noreferrer"
                      >
                        {r.url}
                      </a>
                      {r.source && <span className="result-source">{r.source}</span>}
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}

        {/* ─── Initial State ─── */}
        {!searched && !loading && (
          <div className="welcome-state fade-in">
            <p className="welcome-text">Search through crawled web content using natural language.</p>
          </div>
        )}
      </main>
    </div>
  );
}
