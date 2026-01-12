# Weather Forecasting Frontend

React-based frontend for the Weather Forecasting & Extreme Event Detection System.

## Features

- **City Selection**: Choose between Casablanca, Beni Mellal, and Salé
- **7-Day Forecast**: Detailed daily forecasts with temperature, precipitation, wind, and visibility
- **Extreme Event Alerts**: Real-time alerts for severe weather events
- **Interactive Charts**: Temperature trends, precipitation, wind speed, and visibility visualizations
- **Modern UI**: Glass morphism design with gradient backgrounds and smooth animations

## Prerequisites

- Node.js 16+ and npm
- Backend API running on `http://localhost:8000`

## Installation

```bash
cd frontend
npm install
```

## Development

Start the development server:

```bash
npm start
```

The app will open at `http://localhost:3000` and automatically connect to the backend API at `http://localhost:8000`.

## Build for Production

```bash
npm run build
```

This creates an optimized production build in the `build/` directory.

## Project Structure

```
frontend/
├── public/
│   └── index.html          # HTML template
├── src/
│   ├── components/
│   │   ├── CitySelector.js    # City selection UI
│   │   ├── ForecastDisplay.js # Daily forecast cards
│   │   ├── EventAlerts.js     # Extreme event warnings
│   │   ├── ForecastChart.js   # Chart.js visualizations
│   │   └── *.css              # Component styles
│   ├── services/
│   │   └── api.js             # API client with axios
│   ├── App.js                 # Main application component
│   ├── App.css                # App-level styling
│   ├── index.js               # React entry point
│   └── index.css              # Global styles
└── package.json
```

## Available Scripts

- `npm start` - Start development server
- `npm run build` - Build for production
- `npm test` - Run tests
- `npm run eject` - Eject from Create React App (one-way operation)

## Technologies

- **React 18.3.1** - UI framework
- **Axios 1.7.9** - HTTP client
- **Chart.js 4.4.6** - Data visualization
- **date-fns 4.1.0** - Date formatting
- **lucide-react 0.469.0** - Icon library

## Design System

The app uses a consistent glass morphism design with:
- **Primary Gradient**: #667eea → #764ba2
- **Glass Cards**: White with 95% opacity and backdrop blur
- **Weather Icons**: Emoji-based for universal compatibility
- **Responsive**: Mobile-first design with breakpoints

## API Integration

The frontend connects to three main endpoints:

1. **GET /cities** - Fetch available cities
2. **POST /forecast** - Get 7-day forecast for a city
3. **GET /health** - Check API status

All API calls include error handling and loading states.

## Browser Support

- Chrome/Edge (latest)
- Firefox (latest)
- Safari (latest)
- Mobile browsers (iOS Safari, Chrome Mobile)

## Troubleshooting

### API Connection Issues

If you see "Error loading cities" or "Failed to fetch forecast":
- Ensure the backend API is running on `http://localhost:8000`
- Check CORS configuration in the backend
- Verify the proxy setting in `package.json`

### Chart Not Displaying

If charts don't appear:
- Clear browser cache
- Ensure Chart.js is installed: `npm install chart.js react-chartjs-2`
- Check browser console for errors

### Styling Issues

If styles look broken:
- Ensure CSS files are imported in components
- Check that `index.css` is imported in `index.js`
- Try hard refresh: Ctrl+F5 (Windows) or Cmd+Shift+R (Mac)
