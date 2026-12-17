
# StormHaul – Weather-Aware Truck Routing System

StormHaul is a full-stack web application that helps truck drivers identify safer routes by considering weather conditions, vehicle load weight, checkpoint-level weather risks, and estimated travel time.

The application generates alternative routes, retrieves weather forecasts along each route, calculates weather risk levels, and recommends the safest available route.

## Features

- **Route Generation:** Generates alternative routes using the Mapbox Directions API.
- **Weather Integration:** Retrieves weather forecasts using the Open-Meteo API.
- **Weather Checkpoints:** Samples weather conditions at configurable intervals of 10, 25, or 50 miles.
- **Arrival-Time Estimation:** Estimates the arrival time at each checkpoint to retrieve relevant weather information.
- **Weather Risk Assessment:** Evaluates wind, rainfall, and snowfall conditions.
- **Load-Based Risk Assessment:** Considers truck load weight when determining wind-related risk.
- **Route Comparison:** Compares alternative routes based on safety and travel duration.
- **Best Route Recommendation:** Recommends the safest available route using the defined risk priorities.
- **Interactive Map:** Displays route lines and weather checkpoints using MapLibre GL JS.
- **Weather Heatmap:** Visualizes weather risk around checkpoints using colored heatmap areas.
- **Forecast Timeline:** Allows users to explore weather conditions using a 0–48-hour forecast slider.
- **Forecast Availability Handling:** Marks weather data as unavailable when the requested time is outside the provider's forecast horizon.
 

## Application Screenshots

### 1. Main Dashboard

![StormHaul Main Dashboard](screenshots/main-dashboard.png)

### 2. Route Map and Weather Heatmap

![StormHaul Route Map and Weather Heatmap](screenshots/route-map.png)

### 3. Route Comparison

![StormHaul Route Comparison](screenshots/route-comparison.png)

### 4. Weather Checkpoint Details

![StormHaul Weather Checkpoints](screenshots/weather-checkpoints.png)


## Technology Stack

### Frontend
- React
- JavaScript
- Vite
- Axios
- MapLibre GL JS
- CSS

### Backend
- Python
- Django
- Django REST Framework
- Requests

### External APIs
- Mapbox Geocoding API
- Mapbox Directions API
- Open-Meteo Weather API

## Application Architecture

The application follows a frontend-backend architecture.

1. The user enters the origin, destination, departure date and time, truck load weight, and checkpoint interval.
2. The React frontend sends the information to the Django backend.
3. The backend uses Mapbox to retrieve available route alternatives.
4. Each route is divided into weather checkpoints.
5. The backend estimates arrival times and retrieves weather forecasts from Open-Meteo.
6. Weather conditions are evaluated using the defined risk thresholds and truck load rules.
7. The backend calculates route risk summaries and selects a recommended route.
8. The frontend displays route comparisons, checkpoints, weather information, and the interactive map.

## Weather Risk Calculation

StormHaul evaluates wind speed, rainfall intensity, and snowfall intensity.

| Risk Level | Wind Speed (mph) | Rain (in/hr) | Snow (in/hr) |
|---|---:|---:|---:|
| Low | Below 25 | Below 0.10 | Below 0.5 |
| Moderate | 25–34 | 0.10–0.25 | 0.5–1.0 |
| High | 35–44 | 0.25–0.50 | 1.0–2.0 |
| Severe | 45–54 | 0.50–1.00 | 2.0–3.0 |
| No Travel | 55 or above | Above 1.00 | Above 3.0 |

### Load-Based Risk Rules

- Wind speed of 55 mph or above results in No Travel for every load.
- Wind speed between 45 and 54 mph with a load above 30,000 lb results in No Travel.
- Wind speed between 35 and 44 mph with a load above 40,000 lb results in Severe risk.

## Route Recommendation Logic

Routes are compared using the following priorities:

1. Fewest No Travel miles.
2. Fewest Severe-risk miles.
3. Fewest High-risk miles.
4. Lowest average risk.
5. Shortest travel duration.

The application uses actual routes returned by the routing provider. It does not create artificial alternatives when fewer routes are available.

## Weather Forecast Limitations

- Weather information is retrieved from Open-Meteo.
- The application requests forecasts for up to 16 days.
- Weather conditions outside the available forecast horizon are marked as Unavailable.
- Unavailable weather is not treated as safe weather.
- The map's 0–48-hour timeline displays forecast readings relative to each checkpoint's estimated arrival time.

## Project Structure

```text
StormHaul/
│
├── backend/
│   ├── config/
│   │   ├── settings.py
│   │   └── urls.py
│   │
│   ├── routing/
│   │   ├── migrations/
│   │   ├── models.py
│   │   ├── views.py
│   │   ├── services.py
│   │   ├── urls.py
│   │   ├── tests.py
│   │   ├── test_api.py
│   │   ├── test_weather.py
│   │   ├── test_risk.py
│   │   └── test_checkpoints.py
│   │
│   ├── manage.py
│   ├── requirements.txt
│   └── .env
│
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── App.css
│   │   ├── RouteMap.jsx
│   │   ├── RouteMap.css
│   │   ├── api.js
│   │   ├── index.css
│   │   └── main.jsx
│   │
│   └── package.json
│
└── README.md
```

## Installation and Setup

### Prerequisites

- Python
- Node.js and npm
- Mapbox access token

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd StormHaul
```

### 2. Backend Setup

Open a terminal:

```bash
cd backend
python -m venv venv
```

Activate the virtual environment.

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create a `.env` file inside the backend folder:

```env
MAPBOX_ACCESS_TOKEN=your_mapbox_access_token
```

Apply migrations:

```bash
python manage.py migrate
```

Start the backend:

```bash
python manage.py runserver
```

Backend URL:

`http://127.0.0.1:8000/`

### 3. Frontend Setup

Open a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Open the frontend URL displayed by Vite, normally:

`http://localhost:5173`

## Running Tests

Navigate to the backend directory and activate the virtual environment.

Run automated Django tests:

```bash
python manage.py test routing
```

The current automated test suite contains 28 passing tests covering:

- Weather risk thresholds.
- Load-based risk rules.
- Combined weather risk.
- Route risk summaries.
- Unavailable weather handling.
- Route recommendation priorities.

Run the API integration test:

```bash
python routing/test_api.py
```

## Configuration and Security

- Keep API credentials in the backend `.env` file.
- Do not commit `.env` or expose API tokens publicly.
- Add `.env`, `venv/`, `__pycache__/`, `*.pyc`, and `db.sqlite3` to `.gitignore`.

## Future Enhancements

- Real-time weather alerts.
- More detailed truck-specific safety constraints.
- Additional routing providers.
- Improved weather visualization.
- Historical weather and route-risk analytics.

## Live Application

The StormHaul application is deployed and accessible here:

[Open StormHaul Live](https://storm-haul-one.vercel.app/)

## Conclusion

StormHaul combines route optimization, weather forecasting, load-aware risk assessment, and interactive geospatial visualization to support safer truck transportation decisions.
