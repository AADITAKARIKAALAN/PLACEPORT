import React, { useState } from 'react'
import './App.css'

function App() {
  const [mapCenter, setMapCenter] = useState({ lat: 0, lng: 0 });
  const [searchQuery, setSearchQuery] = useState('');
  const [place, setPlace] = useState('')
  const [guide, setGuide] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)

  const handleSubmit = async (e) => {
    e.preventDefault()
    setLoading(true)
    setError(null)
    setGuide(null)

    try {
      const response = await fetch('http://localhost:5000/api/travel-guide', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ place }),
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.error || 'Failed to fetch travel guide')
      }

      setGuide(data.guide)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  const renderSection = (content, title) => {
    if (!content) return null
    const sectionContent = content.split(title)[1]?.split('\n')
    if (!sectionContent) return null

    return (
      <div className="guide-section">
        <h2>{title.replace(':', '')}</h2>
        <div className="section-content">
          {sectionContent.map((line, index) => (
            line.trim() && <p key={index}>{line.trim()}</p>
          ))}
        </div>
      </div>
    )
  }

  return (
    <div className="app-container">
      <div className="side-panel">
        <h2>Location Search</h2>
        <div className="map-container">
          {/* Map component will be added here */}
        </div>
        <div className="current-location">
          <h3>Current Location</h3>
          <p>Latitude: {location?.lat}</p>
          <p>Longitude: {location?.lng}</p>
        </div>
        <div className="search-form">
          <input
            type="text"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            placeholder="Search for a location..."
          />
          <button type="button" onClick={() => handleLocationSearch(searchQuery)}>
            Search
          </button>
        </div>
      </div>
      <div className="main-content">
      <h1>Travel Guide Generator</h1>
      
      <form onSubmit={handleSubmit} className="search-form">
        <input
          type="text"
          value={place}
          onChange={(e) => setPlace(e.target.value)}
          placeholder="Enter a place name..."
          required
        />
        <button type="submit" disabled={loading}>
          {loading ? 'Generating...' : 'Generate Guide'}
        </button>
      </form>

      {error && <div className="error">{error}</div>}

      {guide && (
        <div className="guide-container">
          {renderSection(guide, 'HISTORY:')}
          {renderSection(guide, 'LOCAL CUISINE:')}
          {renderSection(guide, 'TOURIST ATTRACTIONS:')}
          {renderSection(guide, 'PRACTICAL TIPS:')}
        </div>
      )}
    </div>
  )
}

export default App