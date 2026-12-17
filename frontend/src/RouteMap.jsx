
import { useEffect, useRef, useState } from 'react'

import {
  Map as MapLibreMap,
  NavigationControl,
  LngLatBounds,
  Popup,
  setWorkerUrl,
} from 'maplibre-gl'

import workerUrl from 'maplibre-gl/dist/maplibre-gl-worker.mjs?worker&url'

import 'maplibre-gl/dist/maplibre-gl.css'
import './RouteMap.css'

setWorkerUrl(workerUrl)

function buildCheckpointFeatures(routes, selectedHour) {
  const features = []

  const riskWeights = {
    Low: 0.2,
    Moderate: 0.4,
    High: 0.6,
    Severe: 0.8,
    'No Travel': 1,
  }

  routes.forEach((item) => {
    const checkpoints = item.checkpoints || []

    checkpoints.forEach((cp) => {
      if (cp.longitude == null || cp.latitude == null) return

      const forecast = cp.weather_forecast || []
      const reading = forecast[selectedHour]

      const available = reading?.available === true
      const risk = available
        ? reading.risk?.overall_risk || 'Unavailable'
        : 'Unavailable'

      features.push({
        type: 'Feature',
        geometry: {
          type: 'Point',
          coordinates: [
            Number(cp.longitude),
            Number(cp.latitude),
          ],
        },
        properties: {
          route: item.route.route_id,
          distance: cp.distance_miles,
          risk,
          riskWeight: riskWeights[risk] || 0,
          wind: available ? reading.wind_mph : 'Unavailable',
          rain: available
            ? reading.rain_inches_per_hour
            : 'Unavailable',
          snow: available
            ? reading.snow_inches_per_hour
            : 'Unavailable',
          arrival: cp.estimated_arrival || '',
          forecastTime: reading?.forecast_time || 'Unavailable',
          available,
        },
      })
    })
  })

  return {
    type: 'FeatureCollection',
    features,
  }
}

function RouteMap({ routes }) {
  const mapContainer = useRef(null)
  const mapRef = useRef(null)

  const [selectedHour, setSelectedHour] = useState(0)
  const [mapReady, setMapReady] = useState(false)

  useEffect(() => {
    if (!mapContainer.current || !routes?.length) return

    setMapReady(false)

    const map = new MapLibreMap({
      container: mapContainer.current,
      style: 'https://demotiles.maplibre.org/style.json',
      center: [80.2707, 13.0827],
      zoom: 5,
    })

    mapRef.current = map
    map.addControl(new NavigationControl(), 'top-right')

    map.on('load', () => {
      const bounds = new LngLatBounds()

      // Add all route lines first.
      routes.forEach((item, index) => {
        const route = item.route
        const coordinates = route.geometry?.coordinates || []

        if (!coordinates.length) return

        coordinates.forEach((coordinate) => {
          bounds.extend(coordinate)
        })

        const routeId = `route-${index}`

        map.addSource(routeId, {
          type: 'geojson',
          data: {
            type: 'Feature',
            geometry: route.geometry,
            properties: {},
          },
        })

        map.addLayer({
          id: `${routeId}-line`,
          type: 'line',
          source: routeId,
          layout: {
            'line-join': 'round',
            'line-cap': 'round',
          },
          paint: {
            'line-color': index === 0 ? '#15977f' : '#3478d4',
            'line-width': 5,
            'line-opacity': 1,
          },
        })
      })

      // Create one shared checkpoint source for all routes.
      map.addSource('weather-checkpoints', {
        type: 'geojson',
        data: buildCheckpointFeatures(routes, selectedHour),
      })

      const riskColor = [
        'match',
        ['get', 'risk'],
        'Low', '#20a464',
        'Moderate', '#e3a323',
        'High', '#ed862c',
        'Severe', '#d74747',
        'No Travel', '#852b9a',
        '#777777',
      ]

      // Colored weather heatmap.
      map.addLayer({
        id: 'weather-heatmap',
        type: 'heatmap',
        source: 'weather-checkpoints',
        paint: {
          'heatmap-weight': [
            'interpolate',
            ['linear'],
            ['get', 'riskWeight'],
            0, 0,
            0.2, 0.5,
            0.4, 1,
            0.6, 1.5,
            0.8, 2,
            1, 3,
          ],
          'heatmap-intensity': [
            'interpolate',
            ['linear'],
            ['zoom'],
            4, 2,
            8, 4,
            12, 6,
          ],
          'heatmap-radius': [
            'interpolate',
            ['linear'],
            ['zoom'],
            4, 45,
            7, 65,
            10, 85,
            13, 100,
          ],
          'heatmap-opacity': 0.85,
          'heatmap-color': [
            'interpolate',
            ['linear'],
            ['heatmap-density'],
            0, 'rgba(0,0,0,0)',
            0.05, '#20a464',
            0.25, '#e3d323',
            0.45, '#ed862c',
            0.7, '#d74747',
            1, '#852b9a',
          ],
        },
      })

      // Soft colored glow around individual checkpoints.
      map.addLayer({
        id: 'weather-glow',
        type: 'circle',
        source: 'weather-checkpoints',
        paint: {
          'circle-radius': [
            'interpolate',
            ['linear'],
            ['zoom'],
            4, 18,
            7, 28,
            10, 38,
            13, 48,
          ],
          'circle-color': riskColor,
          'circle-opacity': 0.35,
          'circle-blur': 1,
        },
      })

      // Visible checkpoint markers.
      map.addLayer({
        id: 'weather-checkpoint-markers',
        type: 'circle',
        source: 'weather-checkpoints',
        paint: {
          'circle-radius': 7,
          'circle-color': riskColor,
          'circle-stroke-width': 2,
          'circle-stroke-color': '#ffffff',
        },
      })

      // Checkpoint popup.
      map.on('click', 'weather-checkpoint-markers', (event) => {
        const p = event.features[0].properties

        const content = document.createElement('div')
        content.className = 'checkpoint-popup'

        const title = document.createElement('strong')
        title.textContent = `Route ${p.route} • ${p.distance} miles`
        content.append(title)

        const details = [
          `Weather risk: ${p.risk}`,
          `Wind: ${p.wind} mph`,
          `Rain: ${p.rain} in/hr`,
          `Snow: ${p.snow} in/hr`,
          `Forecast time: ${p.forecastTime}`,
          `Estimated arrival: ${p.arrival || 'Unavailable'}`,
        ]

        details.forEach((detail) => {
          const paragraph = document.createElement('p')
          paragraph.textContent = detail
          content.append(paragraph)
        })

        new Popup()
          .setLngLat(event.lngLat)
          .setDOMContent(content)
          .addTo(map)
      })

      map.on('mouseenter', 'weather-checkpoint-markers', () => {
        map.getCanvas().style.cursor = 'pointer'
      })

      map.on('mouseleave', 'weather-checkpoint-markers', () => {
        map.getCanvas().style.cursor = ''
      })

      if (!bounds.isEmpty()) {
        map.fitBounds(bounds, {
          padding: 55,
          maxZoom: 10,
          duration: 1000,
        })
      }

      setMapReady(true)
    })

    return () => {
      mapRef.current = null
      map.remove()
    }
  }, [routes])

  // Update the heatmap when the forecast slider moves.
  useEffect(() => {
    const map = mapRef.current

    if (!map || !mapReady || !map.isStyleLoaded()) return

    const source = map.getSource('weather-checkpoints')

    if (source) {
      source.setData(
        buildCheckpointFeatures(routes, selectedHour)
      )
    }
  }, [selectedHour, mapReady, routes])

  return (
    <section className="map-section">
      <div className="map-heading">
        <div>
          <span className="map-eyebrow">
            LIVE ROUTE VISUALIZATION
          </span>

          <h2>Journey Map</h2>

          <p>
            Explore routes and see how weather risk changes
            throughout the 48-hour forecast.
          </p>
        </div>
      </div>

      <div className="forecast-control">
        <div className="forecast-labels">
          <strong>Weather Forecast Timeline</strong>
          <span>Hour +{selectedHour}</span>
        </div>

        <input
          type="range"
          min="0"
          max="48"
          step="1"
          value={selectedHour}
          onChange={(event) =>
            setSelectedHour(Number(event.target.value))
          }
          className="forecast-slider"
          aria-label="Weather forecast hour"
        />

        <div className="forecast-ticks">
          <span>Now (0h)</span>
          <span>+12h</span>
          <span>+24h</span>
          <span>+36h</span>
          <span>+48h</span>
        </div>

        <p className="forecast-note">
          Forecast offset is measured from each checkpoint's
          estimated arrival time. Map colors update when you
          move the slider.
        </p>
      </div>

      <div className="map-legend">
        <span><i className="legend-route-one"></i>Route 1</span>
        <span><i className="legend-route-two"></i>Route 2</span>
        <span><i className="legend-low"></i>Low risk</span>
        <span><i className="legend-moderate"></i>Moderate risk</span>
        <span><i className="legend-high"></i>High risk</span>
        <span><i className="legend-severe"></i>Severe / No Travel</span>
      </div>

      <div ref={mapContainer} className="route-map"></div>
    </section>
  )
}

export default RouteMap
