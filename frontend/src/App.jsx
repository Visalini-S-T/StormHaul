
import { useState } from 'react'
import {
  Truck,
  MapPin,
  Calendar,
  Weight,
  Route,
  ShieldCheck,
  Clock,
  AlertTriangle,
  CheckCircle,
  CloudRain,
} from 'lucide-react'

import api from './api'
import RouteMap from './RouteMap'
import './App.css'

function App() {
  const [form, setForm] = useState({
    origin: '',
    destination: '',
    departure_time: '',
    load_weight: '',
    interval_miles: '25',
  })

  const [routes, setRoutes] = useState([])
  const [recommendedRoute, setRecommendedRoute] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const handleChange = (e) => {
    setForm({
      ...form,
      [e.target.name]: e.target.value,
    })
  }

  const handleSubmit = async (e) => {
    e.preventDefault()

    setLoading(true)
    setError('')
    setRoutes([])
    setRecommendedRoute(null)

    try {
      const response = await api.post('calculate/', {
        ...form,
        load_weight: Number(form.load_weight),
        interval_miles: Number(form.interval_miles),
        departure_time: new Date(form.departure_time).toISOString(),
      })

      console.log('Routing API response:', response.data)

      setRoutes(response.data.routes || [])
      setRecommendedRoute(response.data.recommended_route || null)
    } catch (err) {
      console.error(
        'Routing API error:',
        err.response?.data || err.message
      )

      setError(
        err.response?.data?.error ||
        'Unable to calculate routes. Please check your backend connection.'
      )
    } finally {
      setLoading(false)
    }
  }

  const getRiskClass = (risk) => {
    switch (risk) {
      case 'Low':
        return 'risk-low'
      case 'Moderate':
        return 'risk-moderate'
      case 'High':
        return 'risk-high'
      case 'Severe':
        return 'risk-severe'
      case 'No Travel':
        return 'risk-no-travel'
      default:
        return ''
    }
  }

  const formatDuration = (minutes) => {
    const hours = Math.floor(minutes / 60)
    const remainingMinutes = Math.round(minutes % 60)

    return `${hours} hr ${remainingMinutes} min`
  }

  return (
    <div className="app">

      {/* Navigation */}
      <header className="navbar">
        <div className="brand">
          <div className="brand-icon">
            <Truck size={25} />
          </div>

          <div>
            <h1>StormHaul</h1>
            <span>WEATHER-AWARE TRUCK ROUTING</span>
          </div>
        </div>

        <div className="nav-status">
          <span className="status-dot"></span>
          Routing System
        </div>
      </header>

      <main className="main-content">

        {/* Introduction */}
        <section className="welcome">
          <div className="eyebrow">
            SMART LOGISTICS • SAFER JOURNEYS
          </div>

          <h2>
            Plan your route.
            <br />
            <span>Drive with confidence.</span>
          </h2>

          <p>
            Find safer truck routes using real-time route data,
            weather forecasts, and load-aware risk analysis.
          </p>
        </section>

        {/* Journey Form */}
        <section className="form-card">

          <div className="card-heading">
            <div className="heading-icon">
              <Route size={22} />
            </div>

            <div>
              <h3>Plan Your Journey</h3>
              <p>
                Enter your trip details to discover safer routes.
              </p>
            </div>
          </div>

          <form onSubmit={handleSubmit}>

            <div className="form-grid">

              <label>
                <span>
                  <MapPin size={16} />
                  Origin
                </span>

                <input
                  name="origin"
                  value={form.origin}
                  onChange={handleChange}
                  placeholder="e.g. Chennai, India"
                  required
                />
              </label>

              <label>
                <span>
                  <MapPin size={16} />
                  Destination
                </span>

                <input
                  name="destination"
                  value={form.destination}
                  onChange={handleChange}
                  placeholder="e.g. Bengaluru, India"
                  required
                />
              </label>

              <label>
                <span>
                  <Calendar size={16} />
                  Departure Date & Time
                </span>

                <input
                  type="datetime-local"
                  name="departure_time"
                  value={form.departure_time}
                  onChange={handleChange}
                  required
                />
              </label>

              <label>
                <span>
                  <Weight size={16} />
                  Load Weight (lbs)
                </span>

                <input
                  type="number"
                  name="load_weight"
                  value={form.load_weight}
                  onChange={handleChange}
                  placeholder="e.g. 35000"
                  min="1"
                  required
                />
              </label>

              <label>
                <span>
                  <Route size={16} />
                  Weather Checkpoint Interval
                </span>

                <select
                  name="interval_miles"
                  value={form.interval_miles}
                  onChange={handleChange}
                >
                  <option value="10">Every 10 miles</option>
                  <option value="25">Every 25 miles</option>
                  <option value="50">Every 50 miles</option>
                </select>
              </label>

            </div>

            <button
              type="submit"
              className="submit-button"
              disabled={loading}
            >
              <ShieldCheck size={19} />

              {loading
                ? 'Calculating Routes...'
                : 'Calculate Safe Routes'}
            </button>

          </form>
        </section>

        {/* Error Message */}
        {error && (
          <div className="error-message">
            <AlertTriangle size={20} />
            <span>{error}</span>
          </div>
        )}

        {/* Route Results */}
        {routes.length > 0 && (
          <section className="results-section">

            <div className="results-heading">
              <div>
                <div className="eyebrow">YOUR JOURNEY ANALYSIS</div>
                <h2>Available Route Options</h2>
                <p>
                  {routes.length} actual route
                  {routes.length !== 1 ? 's' : ''} returned by the routing service.
                </p>
              </div>
            </div>

            {/* Recommended Route */}
            {recommendedRoute && (
              <div className="recommendation-card">
                <div className="recommendation-icon">
                  <CheckCircle size={26} />
                </div>

                <div className="recommendation-content">
                  <span className="recommendation-label">
                    RECOMMENDED ROUTE
                  </span>

                  <h3>
                    Route {recommendedRoute.route_id}
                  </h3>

                  <p>
                    Best available option based on weather risk
                    and travel time.
                  </p>
                </div>

                <div className="recommendation-risk">
                  <span>Average Risk Score</span>
                  <strong>
                    {recommendedRoute.average_risk}
                  </strong>
                </div>
              </div>
            )}

            {/* Route Cards */}
            <div className="route-grid">

              {routes.map((item, index) => {
                const route = item.route
                const summary = item.risk_summary

                const isRecommended =
                  recommendedRoute?.route_id === summary.route_id

                const checkpoints = item.checkpoints || []

                const overallRisk =
                  checkpoints.reduce((highest, checkpoint) => {
                    const levels = [
                      'Low',
                      'Moderate',
                      'High',
                      'Severe',
                      'No Travel',
                    ]

                    const current = checkpoint.risk?.overall_risk || 'Low'

                    return levels.indexOf(current) >
                      levels.indexOf(highest)
                      ? current
                      : highest
                  }, 'Low')

                return (
                  <article
                    className="route-card"
                    key={summary.route_id ?? index}
                  >

                    <div className="route-card-header">
                      <div>
                        <span className="route-label">
                          ROUTE OPTION {index + 1}
                        </span>

                        <h3>Route {summary.route_id}</h3>
                      </div>

                      {isRecommended && (
                        <span className="recommended-badge">
                          <ShieldCheck size={14} />
                          Recommended
                        </span>
                      )}
                    </div>

                    <div className="route-stats">

                      <div className="route-stat">
                        <Route size={19} />
                        <div>
                          <strong>
                            {summary.distance_miles} mi
                          </strong>
                          <span>Distance</span>
                        </div>
                      </div>

                      <div className="route-stat">
                        <Clock size={19} />
                        <div>
                          <strong>
                            {formatDuration(summary.duration_minutes)}
                          </strong>
                          <span>Travel Time</span>
                        </div>
                      </div>

                    </div>

                    <div className="route-risk-row">
                      <span>Overall Weather Risk</span>

                      <span className={`risk-badge ${getRiskClass(overallRisk)}`}>
                        {overallRisk}
                      </span>
                    </div>

                    <div className="risk-summary">
                      <h4>Risk Summary</h4>

                      <div>
                        <span>No Travel miles</span>
                        <strong>{summary.no_travel_miles}</strong>
                      </div>

                      <div>
                        <span>Severe risk miles</span>
                        <strong>{summary.severe_miles}</strong>
                      </div>

                      <div>
                        <span>High risk miles</span>
                        <strong>{summary.high_miles}</strong>
                      </div>

                      <div>
                        <span>Average risk score</span>
                        <strong>{summary.average_risk}</strong>
                      </div>
                    </div>

                    <div className="checkpoint-section">
                      <h4>
                        <CloudRain size={17} />
                        Weather Checkpoints ({checkpoints.length})
                      </h4>

                      {checkpoints.map((checkpoint, checkpointIndex) => (
                        <div
                          className="checkpoint-row"
                          key={checkpointIndex}
                        >
                          <div>
                            <strong>
                              {checkpoint.distance_miles} miles
                            </strong>

                            <span>
                              {checkpoint.weather?.forecast_time || 'Forecast time unavailable'}
                            </span>
                          </div>

                          <span className={`risk-badge ${getRiskClass(
                            checkpoint.risk?.overall_risk
                          )}`}>
                            {checkpoint.risk?.overall_risk || 'Unavailable'}
                          </span>
                        </div>
                      ))}
                    </div>

                  </article>
                )
              })}

            </div>

            <p className="results-note">
              Weather risk is based on sampled checkpoints and
              estimated arrival times. Actual road and weather
              conditions may change during travel.
            </p>

            {/* Interactive Route Map */}
            <RouteMap routes={routes} />

          </section>
        )}

        {/* Feature Cards */}
        <section className="info-grid">

          <div className="info-card">
            <ShieldCheck size={22} />
            <h4>Weather Risk Analysis</h4>
            <p>
              Evaluate wind, rain, and snow conditions along your journey.
            </p>
          </div>

          <div className="info-card">
            <Route size={22} />
            <h4>Multiple Route Options</h4>
            <p>
              Compare available routes using distance, duration, and risk.
            </p>
          </div>

          <div className="info-card">
            <MapPin size={22} />
            <h4>Smart Checkpoints</h4>
            <p>
              Understand weather conditions at estimated arrival times.
            </p>
          </div>

        </section>

      </main>
    </div>
  )
}

export default App
