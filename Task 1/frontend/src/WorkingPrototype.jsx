import React, { useState, useEffect /* PERF: consider useMemo for derived UI pieces later */ } from 'react';
import './WorkingPrototype.css';
import SplashButton from './components/splashButton/index';
import { Icon } from '@iconify/react/dist/iconify.js';
import { ArrowRight, ChevronUp, SlidersHorizontal } from 'lucide-react';
import TextUnderLine from './components/link/index';
import { PiNewspaper, PiUsers, PiCalendar, PiClockCountdown } from "react-icons/pi";
import SplashCursor from './components/fluid';

const WorkingPrototype = () => {
  // STATE ---------------------------------------------------------------------
  const [query, setQuery] = useState('');
  const [results, setResults] = useState([]);             // [{ title, link, authors, abstract, published_date, score?, author_profiles? }, ...]
  const [loading, setLoading] = useState(false);
  const [stats, setStats] = useState(null);               // { total_publications, total_unique_authors, years_range }
  const [searchTime, setSearchTime] = useState(null);     // seconds (number)
  const [authorFilter, setAuthorFilter] = useState('');
  const [yearFilter, setYearFilter] = useState('');
  const [showFilters, setShowFilters] = useState(false);
  const [allAuthors, setAllAuthors] = useState([]);       // ['Name A', 'Name B', ...] used for datalist
  const [isHovered, setIsHovered] = useState(null)        // hover index for "View Publication" link arrow
  const [isNavLinkHovered, setIsNavLinkHovered] = useState(null) // hover index for title underline

  // CONFIG --------------------------------------------------------------------
  const API_BASE_URL = 'http://localhost:8000';
  // TODO(config): Consider reading from env (e.g., import.meta.env.VITE_API_BASE_URL) for deploys.

  // EFFECTS -------------------------------------------------------------------
  useEffect(() => {
    // NOTE: Fire-and-forget initial fetches; optional: Promise.all to parallelize.
    fetchStats();
    fetchAuthors();
  }, []); // NOTE: empty deps = run once on mount

  // DATA FETCHES --------------------------------------------------------------
  const fetchStats = async () => {
    try {
      const response = await fetch(`${API_BASE_URL}/stats`);
      // EDGE: backend may return non-200 but still respond; consider checking response.ok (keep behavior unchanged).
      const data = await response.json();
      setStats(data);
    } catch (error) {
      console.error('Error fetching stats:', error);
      // EDGE: Setting [] makes `stats && ...` truthy. Prefer null/undefined to avoid partial UI with "undefined".
      // Keeping current behavior; minimal suggestion only:
      // setStats(null);
      setStats([]);
    }
  };

  const fetchAuthors = async () => {
    try {
      const response = await fetch(`${API_BASE_URL}/authors`);
      const data = await response.json();
      setAllAuthors(data.authors);
    } catch (error) {
      console.error('Error fetching authors:', error);
      // NOTE: leave as empty list; UI datalist will simply be empty.
    }
  };

  // SEARCH --------------------------------------------------------------------
  const handleSearch = async (e) => {
    e.preventDefault();
    if (!query.trim()) return; // UX: do nothing on empty query

    setLoading(true);
    setResults([]);

    try {
      const params = new URLSearchParams({
        q: query,
        limit: 50
      });

      if (authorFilter) params.append('author', authorFilter);
      if (yearFilter) params.append('year', yearFilter);

      const response = await fetch(`${API_BASE_URL}/search?${params}`);
      // EDGE: consider response.ok; if false, show a user-friendly message (kept as-is).
      const data = await response.json();

      setResults(data.results);
      setSearchTime(data.search_time);
    } catch (error) {
      console.error('Search error:', error);
      // SAFETY: user-facing message is good; consider in-UI banner in the future.
      alert('Error performing search. Please check if the backend is running.');
    } finally {
      setLoading(false);
    }
  };

  // RENDER HELPERS ------------------------------------------------------------
  const highlightQuery = (text) => {
    // SAFETY: regex injection risk if query includes special chars ((),[],*,+, etc.).
    // React escapes HTML so XSS is mitigated, but regex may break matching.
    // TODO: Escape query for RegExp: const safe = query.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')
    if (!query) return text;
    const parts = text.split(new RegExp(`(${query})`, 'gi'));
    return parts.map((part, i) =>
      part.toLowerCase() === query.toLowerCase() ?
        <mark key={i}>{part}</mark> : part
    );
  };

  const formatDate = (dateStr) => {
    // NOTE: backend may deliver ISO 8601 or YYYY-MM-DD or empty; keep simple here.
    return dateStr || 'Date not available';
  };

  const truncateAbstract = (abstract, maxLength = 300) => {
    if (!abstract) return 'No abstract available';
    if (abstract.length <= maxLength) return abstract;
    return abstract.substr(0, maxLength) + '...';
  };

  // UI ------------------------------------------------------------------------
  return (
    <div className="search-app bg-transparent rounded-3xl">
      {/* NOTE: Decorative cursor effect; ensure it doesn't capture input focus events */}
      <SplashCursor />

      <header className="search-header ">
        <h1>
          {/* ICON IDEA: add a small CU icon or book glyph left to the heading */}
          Coventry University Publications Search</h1>
        <p className="subtitle">School of Economics, Finance and Accounting</p>

        {stats && (
          // EDGE: if stats is [], these will render 'undefined'. Consider guarding with stats.total_publications != null.
          <div className="stats-bar">
            <span className=' gap-2 self-center items-center'><PiNewspaper className='h-8 w-8' /> {stats.total_publications} Publications</span>
            <span className=' gap-2  self-center items-center'><PiUsers className='h-8 w-8' />  {stats.total_unique_authors} Authors</span>
            <span className=' gap-2 self-center items-center'><PiCalendar className='h-8 w-8' /> {stats.years_range} Year Range </span>
          </div>
        )}
      </header>

      {/* Glow layers (visual only) */}
      {/* <div className='content-wrapper  sm:block '>
        <div className='glow -z-10'></div>
      </div> */}

      <div className='content-wrapper-2  sm:block '>
        <div className='glow-2 -z-10'></div>
      </div>

      <main className="search-main ">
        {/* SEARCH BAR --------------------------------------------------------- */}
        <form onSubmit={handleSearch} className="search-form z-[100]">
          <div className="search-box">
            <input
              type="text"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder={`Search for publications, authors, keywords...`}
              className="search-input"
              // UX: add aria-label for accessibility in non-visual contexts
              // aria-label="Search publications, authors, keywords"
            />

            {/* Advanced Filters toggle */}
            <button
              type="button"
              className="filter-toggle rounded-2xl pl-4 text-neutral-600 border border-neutral-300"
              onClick={() => {
                setShowFilters(!showFilters)
              }}
            >
              <span className='flex flex-row gap-3 items-center justify-center'>
                {/* NOTE: small typo 'text-netutral-600' below; visual only, not breaking */}
                {showFilters ? <ChevronUp className='text-neutral-600 h-4 w-4'/> : <SlidersHorizontal className='h-4 w-4 text-netutral-600'/>} Advanced Filters
              </span>
            </button>
          </div>

          {/* FILTERS ----------------------------------------------------------- */}
          {showFilters && (
            <div className="filters text-neutral-500">
              <div className="filter-group">
                <label>Author:</label>
                <input
                  type="text"
                  value={authorFilter}
                  className=' border border-[#e5e7eb] transition-all 0.3s rounded-xl pl-12 pr-4 '
                  onChange={(e) => setAuthorFilter(e.target.value)}
                  placeholder="Filter by author name"
                  list="authors-list"
                />
                <datalist id="authors-list">
                  {allAuthors.slice(0, 100).map((author, idx) => (
                    <option key={idx} value={author} />
                  ))}
                </datalist>
              </div>
              <div className="filter-group">
                <label>Year:</label>
                <input
                  type="text"
                  value={yearFilter}
                  onChange={(e) => setYearFilter(e.target.value)}
                  placeholder="e.g., 2024"
                  maxLength="4"
                  // TODO: Optionally restrict non-numeric with pattern or type="number" (keeping as-is).
                />
              </div>
            </div>
          )}

          {/* CTA --------------------------------------------------------------- */}
          <div className='flex items-center justify-center'>
            <SplashButton
              className=' bg-[#3F95EC] rounded-xl border-none  text-white justify-between items-center self-center place-self-center'
              disabled={loading}
              type="submit"
            >
              <Icon
                icon='mage-search'
                style={{
                  fontSize: '32px',
                  fill: 'white',
                  display: 'flex',
                  alignSelf: 'center',
                }}
              />
              <span className='w-full text-xl transition-all 0.3s'>{loading ? 'Searching...' : ' Look For Publications'}</span>
            </SplashButton>
          </div>
        </form>

        {/* SEARCH INFO -------------------------------------------------------- */}
        {searchTime !== null && results.length > 0 && (
          <div className="search-info">
            Found {results.length} results in {searchTime.toFixed(3)} seconds
          </div>
        )}

        {/* LOADING STATE ------------------------------------------------------ */}
        {loading && (
          <div className="loading">
            <div className="spinner"></div>
            <p>Searching publications...</p>
          </div>
        )}

        {/* RESULTS ------------------------------------------------------------ */}
        {!loading && results.length > 0 && (
          <div className="results">
            {results.map((pub, index) => {
              // PERF: avoid duplicate .find calls by caching match here (no behavior change)
              const foundProfile = pub.author_profiles?.find?.((p) => p.name === (pub.authors?.[0] ?? '')) ? null : null;
              // NOTE: not used further—kept as a pattern hint; actual code below keeps existing behavior.

              return (
                <article key={index} className="result-item">
                  <h3 className="result-title ">
                    <a
                      href={pub.link}
                      target="_blank"
                      rel="noopener noreferrer"
                      onMouseEnter={() => setIsNavLinkHovered(index)}
                      onMouseLeave={() => setIsNavLinkHovered(null)}
                    >
                      <TextUnderLine isNavLinkHovered={isNavLinkHovered === index}>
                        {highlightQuery(pub.title)}
                      </TextUnderLine>
                    </a>
                  </h3>

                  <div className="result-meta">
                    <span className="authors">
                      {pub.authors.map((author, idx) => {
                        // SAFETY: Avoid calling .find twice; store once (kept pattern minimal)
                        const prof = pub.author_profiles?.find?.(p => p.name === author);
                        return (
                          <span key={idx}>
                            {prof ? (
                              <a
                                href={prof.profile_link}
                                target="_blank"
                                rel="noopener noreferrer"
                                className="author-link"
                              >
                                {author}
                              </a>
                            ) : (
                              <span>{author}</span>
                            )}
                            {idx < pub.authors.length - 1 && ', '}
                          </span>
                        );
                      })}
                    </span>
                  </div>

                  <p className="result-abstract">
                    {highlightQuery(truncateAbstract(pub.abstract))}
                  </p>

                  <div className="result-actions jusitfy-between items-between ">
                    <a
                      href={pub.link}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="view-publication flex items-center "
                      onMouseEnter={() => setIsHovered(index)}
                      onMouseLeave={() => setIsHovered(null)}
                    >
                      View Publication
                      {/* UX: animated arrow on hover */}
                      <ArrowRight
                        width={11}
                        height={11}
                        style={{ marginLeft: '4px' }}
                        className={isHovered === index ? 'rotate-[-45deg] transition-all 0.8s' : ''}
                      />
                    </a>

                    <div className='flex gap-4 flex-row items-center justify-center'>
                      <span className="date flex gap-2">
                        <PiClockCountdown className='h-5 w-5' /> {formatDate(pub.published_date)}
                      </span>
                      {pub.score && (
                        <span className="relevance">
                          Relevance: {(pub.score * 100).toFixed(1)}%
                        </span>
                      )}
                    </div>
                  </div>
                </article>
              );
            })}
          </div>
        )}

        {/* EMPTY STATE -------------------------------------------------------- */}
        {!loading && query && results.length === 0 && (
          <div className="no-results">
            <p>No publications found for "{query}"</p>
            <p>Try different keywords or check the filters</p>
          </div>
        )}
      </main>

      <footer className="search-footer">
        {/* TODO: Add attribution, data freshness (last crawled date), and a small help/about link */}
      </footer>
    </div>
  );
};

export default WorkingPrototype;
