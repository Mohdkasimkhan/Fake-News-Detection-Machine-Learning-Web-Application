import API_BASE_URL from "./config";
import { useState } from 'react'
import './App.css'
import Login from './pages/Login'
import Signup from './pages/Signup'
import {
  PieChart,
  Pie,
  Cell,
  Tooltip,
  ResponsiveContainer,
  Legend,
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid
} from 'recharts';


function App() {
  const [user, setUser] = useState(() => {
    const savedUser = sessionStorage.getItem('user')
    try {
      return savedUser ? JSON.parse(savedUser) : null
    } catch {
      sessionStorage.removeItem('user')
      return null
    }
  })

  const [showSignup, setShowSignup] = useState(false)
  const [activePage, setActivePage] = useState('dashboard')

  const [news, setNews] = useState('')
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)

  // Sentiment Analysis States
const [sentiment, setSentiment] = useState(null)
const [sentimentLoading, setSentimentLoading] = useState(false)
const [sentimentError, setSentimentError] = useState('')

  // Fact Check States
  const [evidenceAnalysis, setEvidenceAnalysis] = useState(null)
  const [factResults, setFactResults] = useState([])
  const [factLoading, setFactLoading] = useState(false)
  const [factError, setFactError] = useState('')
  const [factQuery, setFactQuery] = useState('')

  // URL Checker States
  const [articleUrl, setArticleUrl] = useState('')
  const [urlLoading, setUrlLoading] = useState(false)
  const [urlError, setUrlError] = useState('')
  const [extractedArticle, setExtractedArticle] = useState(null)

  // History States
  const [history, setHistory] = useState([])
  const [showHistory, setShowHistory] = useState(false)
  const [historyLoading, setHistoryLoading] = useState(false)
  const [historyError, setHistoryError] = useState('')

  // Login Success
  const handleLoginSuccess = (userData) => {
    sessionStorage.setItem('user', JSON.stringify(userData))
    setUser(userData)
  }

  // Logout
  const handleLogout = () => {
    sessionStorage.removeItem('user')
    sessionStorage.removeItem('access_token')

    setUser(null)
    setNews('')
    setResult(null)
    setHistory([])
    setShowHistory(false)
    setFactResults([])
    setFactError('')
    setEvidenceAnalysis(null)
  }

  // Fetch Analysis History
  const fetchHistory = async () => {
    setHistoryLoading(true)
    setHistoryError('')
    setShowHistory(true)

    try {
      const response = await fetch(
       API_BASE_URL + "/api/history",
        {
          headers: {
            Authorization: `Bearer ${sessionStorage.getItem('access_token')}`,
          },
        }
      )

      const data = await response.json()

      if (!response.ok) {
        throw new Error(
          data.msg || data.error || 'Unable to load history'
        )
      }

      setHistory(data.history || [])
    } catch (error) {
      setHistoryError(error.message || 'Unable to load history')
    } finally {
      setHistoryLoading(false)
    }
  }
  // Dashboard Statistics
const totalAnalyses = history.length;

const fakeNewsCount = history.filter(
  (item) => item.prediction?.toLowerCase() === 'fake'
).length;

const realNewsCount = history.filter(
  (item) => item.prediction?.toLowerCase() === 'real'
).length;

const recentAnalyses = history.slice(0, 5);
const chartData = [
  { name: 'Fake News', value: fakeNewsCount },
  { name: 'Real News', value: realNewsCount },
  {
    name: 'Other',
    value: totalAnalyses - fakeNewsCount - realNewsCount
  }
];

const activityData = Object.values(
  history.reduce((acc, item) => {
    const date = new Date(item.created_at).toLocaleDateString();

    if (!acc[date]) {
      acc[date] = { date, analyses: 0 };
    }

    acc[date].analyses += 1;
    return acc;
  }, {})
).sort((a, b) => new Date(a.date) - new Date(b.date));


  // ML Prediction + Gemini Explanation
  const analyzeNews = async () => {
    if (!news.trim()) {
      alert('Please enter a news article first.')
      return
    }

    setLoading(true)
    setResult(null)
    setFactResults([])
    setFactError('')
    setEvidenceAnalysis(null)
    setFactQuery('')

    try {
      const response = await fetch(
        API_BASE_URL + "/api/analyze",
        {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            Authorization: `Bearer ${sessionStorage.getItem('access_token')}`,
          },
          body: JSON.stringify({ news: news.trim() }),
        }
      )

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.error || 'Analysis failed')
      }

      setResult(data)
    } catch (error) {
      alert(error.message || 'Unable to connect to backend.')
    } finally {
      setLoading(false)
    }
  }

  // Real-Time Fact Search using Tavily + Gemini
  const verifyNews = async () => {
    if (!news.trim()) {
      alert('Please enter news before searching for evidence.')
      return
    }

    setFactLoading(true)
    setFactError('')
    setFactResults([])
    setEvidenceAnalysis(null)
    setFactQuery(news)

    try {
      const response = await fetch(
        API_BASE_URL + "/api/fact-check",
        {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            Authorization: `Bearer ${sessionStorage.getItem('access_token')}`,
          },
          body: JSON.stringify({
            query: news.trim().slice(0, 1000),
          }),
        }
      )

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.error || 'Unable to verify news.')
      }

      setFactResults(data.search_results || [])
      setEvidenceAnalysis(data.evidence_analysis || null)

    } catch (error) {
      setFactError(error.message || 'Fact verification failed.')
    } finally {
      setFactLoading(false)
    }
  }

  // Extract article content from a URL
  const extractNewsFromUrl = async () => {
    if (!articleUrl.trim()) {
      setUrlError('Please enter a news article URL.')
      return
    }

    setUrlLoading(true)
    setUrlError('')
    setExtractedArticle(null)

    try {
      const response = await fetch(
        	API_BASE_URL + "/extract-url",
        
        {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            Authorization: `Bearer ${sessionStorage.getItem('access_token')}`,
          },
          body: JSON.stringify({
            url: articleUrl.trim(),
          }),
        }
      )

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.error || data.message || 'Article extraction failed.')
      }

      if (!data.text || !data.text.trim()) {
        throw new Error('No readable article text could be extracted from this URL.')
      }

      setExtractedArticle(data)
      setNews(data.text)
      setResult(null)
      setFactResults([])
      setFactError('')
      setEvidenceAnalysis(null)
    } catch (error) {
      setUrlError(error.message || 'Unable to extract article.')
    } finally {
      setUrlLoading(false)
    }
  }

  // Login / Signup Screen
  if (!user) {
    return showSignup ? (
      <Signup
        onSignupSuccess={() => setShowSignup(false)}
        onSwitchToLogin={() => setShowSignup(false)}
      />
    ) : (
      <Login
        onLoginSuccess={handleLoginSuccess}
        onSwitchToSignup={() => setShowSignup(true)}
      />
    )
  }

  // Sentiment Analysis Function
const analyzeSentiment = async () => {
  if (!news.trim()) {
    setSentimentError("Please enter news text first.")
    return
  }

  setSentimentLoading(true)
  setSentimentError("")
  setSentiment(null)

  try {
    const token = sessionStorage.getItem("access_token")

    const response = await fetch(API_BASE_URL + "/sentiment", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${token}`,
      },
      body: JSON.stringify({ news }),
    })

    const data = await response.json()

    if (!response.ok) {
      throw new Error(data.error || "Sentiment analysis failed.")
    }

    setSentiment(data)
  } catch (error) {
    setSentimentError(error.message)
  } finally {
    setSentimentLoading(false)
  }
}
  // Main Dashboard
  return (
    <div className="app">

      {/* Navbar */}
      <nav className="navbar">
        <div className="logo">
          <h2>TruthLens AI</h2>
          <span>AI-Powered News Verification</span>
        </div>

       <div className="nav-actions">
  <span className="welcome-user">
    Welcome, {user.name || user.email}
  </span>

  <button
    onClick={() => setActivePage('dashboard')}
  >
    Dashboard
  </button>

  <button
    onClick={() => setActivePage('about')}
  >
    About
  </button>

  <button
    onClick={fetchHistory}
    disabled={historyLoading}
  >
    {historyLoading ? 'Loading...' : 'History'}
  </button>

  <button onClick={handleLogout}>
    Logout
  </button>
</div>
      </nav>

      <main>
        {activePage === 'dashboard' ? (
  <>
  {/* Dashboard Overview */}
<section className="dashboard-overview">
  <div className="dashboard-title">
    <div>
      <h1>Dashboard Overview</h1>
      <p>Your news analysis activity at a glance.</p>
    </div>

    <button onClick={fetchHistory} disabled={historyLoading}>
      {historyLoading ? 'Loading...' : 'Refresh Statistics'}
    </button>
  </div>

  <div className="dashboard-stats">
    <div className="stat-card">
      <h3>Total Analyses</h3>
      <h2>{totalAnalyses}</h2>
    </div>

    <div className="stat-card">
      <h3>Fake News</h3>
      <h2>{fakeNewsCount}</h2>
    </div>

    <div className="stat-card">
      <h3>Real News</h3>
      <h2>{realNewsCount}</h2>
    </div>

    <div className="stat-card">
      <h3>Other Results</h3>
      <h2>{totalAnalyses - fakeNewsCount - realNewsCount}</h2>
    </div>
  </div>
</section>


{/* Dashboard Analytics Charts */}
<section className="analytics-section">
  <div className="analytics-header">
    <h2>Analytics Overview</h2>
    <p>Visual summary of your news analysis activity.</p>
  </div>

  <div className="analytics-grid">

    {/* Fake vs Real News Chart */}
    <div className="analytics-card">
      <h3>News Distribution</h3>

      <ResponsiveContainer width="100%" height={280}>
        <PieChart>
          <Pie
            data={chartData}
            dataKey="value"
            nameKey="name"
            cx="50%"
            cy="50%"
            outerRadius={90}
            label
          >
            <Cell fill="#ef4444" />
            <Cell fill="#22c55e" />
            <Cell fill="#94a3b8" />
          </Pie>
          <Tooltip />
          <Legend />
        </PieChart>
      </ResponsiveContainer>
    </div>

    {/* Daily Activity Chart */}
    <div className="analytics-card">
      <h3>Analysis Activity</h3>

      <ResponsiveContainer width="100%" height={280}>
        <LineChart data={activityData}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis dataKey="date" />
          <YAxis allowDecimals={false} />
          <Tooltip />
          <Line
            type="monotone"
            dataKey="analyses"
            stroke="#3b82f6"
            strokeWidth={3}
            dot={{ r: 4 }}
          />
        </LineChart>
      </ResponsiveContainer>
    </div>

  </div>
</section>


        {/* Dashboard Heading */}
        <section className="hero-section">
          <h1>Verify Before You Believe.</h1>
          <p>
            Analyze news credibility using Machine Learning,
            Gemini AI and real-time web evidence.
          </p>
        </section>
{/* Dashboard Overview */}
<section className="dashboard-overview">
  <div className="overview-card">
    <span>Total Analyses</span>
    <h2>{history.length}</h2>
    <p>News articles analyzed</p>
  </div>

  <div className="overview-card">
    <span>Fake News Detected</span>
    <h2>
      {history.filter(
        (item) => item.prediction?.toLowerCase() === "fake"
      ).length}
    </h2>
    <p>Predicted as fake</p>
  </div>

  <div className="overview-card">
    <span>Real News Detected</span>
    <h2>
      {history.filter(
        (item) => item.prediction?.toLowerCase() === "real"
      ).length}
    </h2>
    <p>Predicted as real</p>
  </div>
</section>
        {/* News Analyzer */}
        <section className="analyzer-card">
          <div className="card-heading">
            <div>
              <h2>News Analyzer</h2>
              <p>
                Paste a news article or claim to analyze its credibility.
              </p>
            </div>

            <span className="ai-badge">AI POWERED</span>
          </div>

          <textarea
            value={news}
            onChange={(e) => setNews(e.target.value)}
            placeholder="Paste your news article or claim here..."
            rows={8}
          />

          <button
            className="analyze-button"
            onClick={analyzeNews}
            disabled={loading || !news.trim()}
          >
            {loading ? 'Analyzing News...' : 'Analyze News →'}
          </button>

          {/* Sentiment Analysis Button */}
<button
  className="analyze-button"
  onClick={analyzeSentiment}
  disabled={sentimentLoading || !news.trim()}
>
  {sentimentLoading ? "Analyzing Sentiment..." : "Analyze Sentiment"}
</button>

{sentimentError && (
  <p className="error-message">{sentimentError}</p>
)}

{/* Sentiment Analysis Result */}
{sentiment && (
  <div className="result-box">
    <span className="result-label">SENTIMENT ANALYSIS</span>

    <h2>{sentiment.sentiment}</h2>

    <div className="sentiment-scores">
      <p>
        Positive: <strong>{sentiment.scores.positive}%</strong>
      </p>

      <p>
        Negative: <strong>{sentiment.scores.negative}%</strong>
      </p>

      <p>
        Neutral: <strong>{sentiment.scores.neutral}%</strong>
      </p>

      <p>
        Compound Score: <strong>{sentiment.scores.compound}</strong>
      </p>
    </div>
  </div>
)}

          {/* ML Prediction */}
          {result && (
            <div
              className={`result-box ${
                result.prediction.toLowerCase()
              }`}
            >
              <span className="result-label">
                ML MODEL PREDICTION
              </span>

              <h2>{result.prediction}</h2>
              <p>{result.message}</p>
            </div>
          )}
          {/* URL Based News Checker */}
<div className="url-checker">
  <h3>Analyze News from URL</h3>
  <p>Enter a news article link to extract and analyze its content.</p>

  <div className="url-input-group">
    <input
      type="url"
      value={articleUrl}
      onChange={(e) => setArticleUrl(e.target.value)}
      placeholder="https://example.com/news-article"
    />

    <button
      className="analyze-button"
      onClick={extractNewsFromUrl}
      disabled={urlLoading || !articleUrl.trim()}
    >
      {urlLoading ? 'Extracting...' : 'Fetch Article'}
    </button>
  </div>

  {urlError && (
    <p className="error-message">{urlError}</p>
  )}

  {extractedArticle && (
    <div className="extracted-article">
      <h4>{extractedArticle.title}</h4>
      <p>{extractedArticle.word_count} words extracted successfully.</p>
      <p>{extractedArticle.text}</p>
    </div>
  )}
</div>

          {/* Gemini AI Explanation */}
          {result?.ai_explanation && (
            <div className="ai-explanation-card">
              <div className="card-heading">
                <div>
                  <h2>✦ Gemini AI Explanation</h2>
                  <p>
                    AI-powered analysis of the submitted news.
                  </p>
                </div>

                <span className="ai-badge">GEMINI AI</span>
              </div>

              <div className="ai-explanation-content">
                {result.ai_explanation}
              </div>
            </div>
          )}

          {/* Tavily Fact Search + Gemini Evidence Verdict */}
          <div className="fact-check-section">
            <div className="card-heading">
              <div>
                <h2>🔎 Real-Time Fact Search</h2>
                <p>
                  Search the web and compare available evidence using Gemini AI.
                </p>
              </div>

              <span className="ai-badge">
                TAVILY + GEMINI AI
              </span>
            </div>

            <button
              className="fact-search-button"
              onClick={verifyNews}
              disabled={factLoading || !news.trim()}
            >
              {factLoading
                ? 'Analyzing Evidence...'
                : 'Search & Verify News →'}
            </button>

            {factError && (
              <p className="auth-error">{factError}</p>
            )}

            {/* Evidence Verdict */}
            {evidenceAnalysis && (
              <div className="evidence-verdict-card">
                <span className="result-label">
                  GEMINI EVIDENCE ASSESSMENT
                </span>

                <h2 className="evidence-verdict">
                  {evidenceAnalysis.verdict}
                </h2>

                <p>{evidenceAnalysis.summary}</p>

                {evidenceAnalysis.supporting_evidence?.length > 0 && (
                  <div className="evidence-group">
                    <h3>✓ Supporting Evidence</h3>

                    {evidenceAnalysis.supporting_evidence.map(
                      (item, index) => (
                        <div className="evidence-item" key={index}>
                          <strong>{item.title}</strong>
                          <p>{item.reason}</p>

                          {item.url && (
                            <a
                              href={item.url}
                              target="_blank"
                              rel="noopener noreferrer"
                            >
                              View Source ↗
                            </a>
                          )}
                        </div>
                      )
                    )}
                  </div>
                )}

                {evidenceAnalysis.contradicting_evidence?.length > 0 && (
                  <div className="evidence-group">
                    <h3>⚠ Contradicting Evidence</h3>

                    {evidenceAnalysis.contradicting_evidence.map(
                      (item, index) => (
                        <div className="evidence-item" key={index}>
                          <strong>{item.title}</strong>
                          <p>{item.reason}</p>

                          {item.url && (
                            <a
                              href={item.url}
                              target="_blank"
                              rel="noopener noreferrer"
                            >
                              View Source ↗
                            </a>
                          )}
                        </div>
                      )
                    )}
                  </div>
                )}

                {evidenceAnalysis.limitations?.length > 0 && (
                  <div className="evidence-group">
                    <h3>Important Limitations</h3>

                    <ul>
                      {evidenceAnalysis.limitations.map(
                        (item, index) => (
                          <li key={index}>{item}</li>
                        )
                      )}
                    </ul>
                  </div>
                )}
              </div>
            )}

            {/* Tavily Search Results */}
            {factResults.length > 0 && (
              <div className="fact-results">
                <h3>Retrieved Web Sources</h3>

                <p className="fact-query">
                  Search query: {factQuery.slice(0, 150)}
                  {factQuery.length > 150 ? '...' : ''}
                </p>

                {factResults.map((item, index) => (
                  <div
                    className="fact-result-card"
                    key={`${item.url}-${index}`}
                  >
                    <span className="result-label">
                      SOURCE {index + 1}
                    </span>

                    <h3>{item.title || 'Untitled article'}</h3>

                    <p>
                      {item.content || 'No description available.'}
                    </p>

                    {item.url && (
                      <a
                        href={item.url}
                        target="_blank"
                        rel="noopener noreferrer"
                      >
                        Read Original Article ↗
                      </a>
                    )}
                  </div>
                ))}
              </div>
            )}

            {!factLoading &&
              !factError &&
              factQuery &&
              factResults.length === 0 && (
                <p>No search results found.</p>
              )}

            <p className="fact-disclaimer">
              AI-generated evidence assessment is not a guarantee of truth.
              Always review original sources before drawing conclusions.
            </p>
          </div>
        </section>

        {/* Analysis History */}
        {showHistory && (
          <section className="analyzer-card history-section">
            <div className="card-heading">
              <div>
                <h2>Analysis History</h2>
                <p>Your previous news analysis records.</p>
              </div>

              <button onClick={() => setShowHistory(false)}>
                Close
              </button>
            </div>

            <p className="history-count">
              Total Analyses: {history.length}
            </p>

            {historyLoading && (
              <p>Loading your history...</p>
            )}

            {historyError && (
              <p className="auth-error">{historyError}</p>
            )}

            {!historyLoading &&
              history.length === 0 &&
              !historyError && (
                <p>No analysis history found.</p>
              )}

            {history.map((item) => (
              <div
                className={`result-box ${item.prediction.toLowerCase()}`}
                key={item.id}
              >
                <span className="result-label">
                  {new Date(item.created_at).toLocaleString()}
                </span>

                <h2>{item.prediction}</h2>
                <p>{item.news}</p>

                {item.ai_explanation && (
                  <div className="ai-explanation-content">
                    <h3>✦ Gemini AI Explanation</h3>
                    <p>{item.ai_explanation}</p>
                  </div>
                )}
              </div>
            ))}
          </section>
        )}

        {/* Disclaimer */}
        <div className="disclaimer">
          <span>ⓘ</span>
          This tool provides an ML-based prediction, not independent
          fact verification. Always check reliable sources.
        </div>

        {/* Features */}
        <section className="features">
          <div>
            <span>01</span>
            <h3>Machine Learning</h3>
            <p>
              News classification using trained ML models.
            </p>
          </div>

          <div>
            <span>02</span>
            <h3>AI Intelligence</h3>
            <p>
              Gemini-powered explanations and language analysis.
            </p>
          </div>

          <div>
            <span>03</span>
            <h3>Fact Verification</h3>
            <p>
              Search relevant web evidence from external sources.
            </p>
          </div>
        </section>
      </>
    ) : (
      <section className="about-page">
        <div className="hero-section">
          <h1>About TruthLens AI</h1>
          <p>
            An AI-powered platform designed to analyze news credibility,
            verify information and help users make informed decisions.
          </p>
        </div>

        <section className="analyzer-card">
          <h2>Our Project</h2>
          <p>
            TruthLens AI combines Machine Learning, Artificial Intelligence
            and real-time web evidence to help users evaluate news content.
          </p>
        </section>

        <section className="analyzer-card">
          <h2>Our Technology</h2>
          <p>Python, Flask, React, Machine Learning, MongoDB, Gemini AI and Tavily.</p>
        </section>

        <section className="analyzer-card">
          <h2>Developer</h2>
          <h3>Mohd Kasim Khan</h3>
          <p>B.Tech Computer Science Student</p>

          <div className="social-links">
  <a
    href="https://github.com/Mohdkasimkhan"
    target="_blank"
    rel="noopener noreferrer"
  >
    GitHub
  </a>

  <a
    href="https://www.linkedin.com/in/mohd-kasim-khan-195b952aa/"
    target="_blank"
    rel="noopener noreferrer"
  >
    LinkedIn
  </a>

  <a
    href="https://www.instagram.com/qasim_khan_021/"
    target="_blank"
    rel="noopener noreferrer"
  >
    Instagram
  </a>
</div>
        </section>
      </section>
    )}
      </main>

      {/* Footer */}
      <footer>
        © 2026 TruthLens AI · Built for a more informed world.
      </footer>

    </div>
  )
}

export default App
