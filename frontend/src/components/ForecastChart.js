import React from 'react';
import { Line, Bar } from 'react-chartjs-2';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  Title,
  Tooltip,
  Legend,
  Filler
} from 'chart.js';
import { format } from 'date-fns';
import './ForecastChart.css';

// Register Chart.js components
ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  Title,
  Tooltip,
  Legend,
  Filler
);

function ForecastChart({ forecast }) {
  if (!forecast || forecast.length === 0) {
    return null;
  }

  // Prepare data
  const labels = forecast.map(day => format(new Date(day.date), 'EEE MMM d'));
  
  // Temperature chart data
  const temperatureData = {
    labels,
    datasets: [
      {
        label: 'Max Temperature',
        data: forecast.map(day => day.max_temperature.value),
        borderColor: 'rgb(231, 76, 60)',
        backgroundColor: 'rgba(231, 76, 60, 0.1)',
        fill: true,
        tension: 0.4
      },
      {
        label: 'Mean Temperature',
        data: forecast.map(day => day.mean_temperature.value),
        borderColor: 'rgb(52, 152, 219)',
        backgroundColor: 'rgba(52, 152, 219, 0.1)',
        fill: true,
        tension: 0.4
      },
      {
        label: 'Min Temperature',
        data: forecast.map(day => day.min_temperature.value),
        borderColor: 'rgb(52, 73, 94)',
        backgroundColor: 'rgba(52, 73, 94, 0.1)',
        fill: true,
        tension: 0.4
      }
    ]
  };

  // Precipitation chart data
  const precipitationData = {
    labels,
    datasets: [
      {
        label: 'Precipitation (mm)',
        data: forecast.map(day => day.total_precipitation.value),
        backgroundColor: 'rgba(74, 144, 226, 0.7)',
        borderColor: 'rgb(74, 144, 226)',
        borderWidth: 1
      }
    ]
  };

  // Wind & Visibility chart data
  const windVisibilityData = {
    labels,
    datasets: [
      {
        label: 'Wind Speed (m/s)',
        data: forecast.map(day => day.mean_windSpeed.value),
        borderColor: 'rgb(155, 89, 182)',
        backgroundColor: 'rgba(155, 89, 182, 0.1)',
        fill: true,
        tension: 0.4,
        yAxisID: 'y'
      },
      {
        label: 'Visibility (km)',
        data: forecast.map(day => day.mean_visibility.value),
        borderColor: 'rgb(26, 188, 156)',
        backgroundColor: 'rgba(26, 188, 156, 0.1)',
        fill: true,
        tension: 0.4,
        yAxisID: 'y1'
      }
    ]
  };

  const temperatureOptions = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: {
        position: 'top',
      },
      title: {
        display: true,
        text: 'Temperature Forecast (°C)',
        font: {
          size: 16,
          weight: 'bold'
        }
      },
      tooltip: {
        callbacks: {
          label: function(context) {
            return `${context.dataset.label}: ${context.parsed.y.toFixed(1)}°C`;
          }
        }
      }
    },
    scales: {
      y: {
        beginAtZero: false,
        title: {
          display: true,
          text: 'Temperature (°C)'
        }
      }
    }
  };

  const precipitationOptions = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: {
        position: 'top',
      },
      title: {
        display: true,
        text: 'Precipitation Forecast',
        font: {
          size: 16,
          weight: 'bold'
        }
      },
      tooltip: {
        callbacks: {
          label: function(context) {
            return `${context.dataset.label}: ${context.parsed.y.toFixed(1)} mm`;
          }
        }
      }
    },
    scales: {
      y: {
        beginAtZero: true,
        title: {
          display: true,
          text: 'Precipitation (mm)'
        }
      }
    }
  };

  const windVisibilityOptions = {
    responsive: true,
    maintainAspectRatio: false,
    interaction: {
      mode: 'index',
      intersect: false,
    },
    plugins: {
      legend: {
        position: 'top',
      },
      title: {
        display: true,
        text: 'Wind Speed & Visibility',
        font: {
          size: 16,
          weight: 'bold'
        }
      }
    },
    scales: {
      y: {
        type: 'linear',
        display: true,
        position: 'left',
        title: {
          display: true,
          text: 'Wind Speed (m/s)'
        }
      },
      y1: {
        type: 'linear',
        display: true,
        position: 'right',
        title: {
          display: true,
          text: 'Visibility (km)'
        },
        grid: {
          drawOnChartArea: false,
        },
      },
    }
  };

  return (
    <div className="forecast-charts glass-card">
      <h2>Weather Trends</h2>
      
      <div className="chart-container">
        <div className="chart-wrapper">
          <Line data={temperatureData} options={temperatureOptions} />
        </div>
      </div>

      <div className="charts-row">
        <div className="chart-container half">
          <div className="chart-wrapper">
            <Bar data={precipitationData} options={precipitationOptions} />
          </div>
        </div>

        <div className="chart-container half">
          <div className="chart-wrapper">
            <Line data={windVisibilityData} options={windVisibilityOptions} />
          </div>
        </div>
      </div>
    </div>
  );
}

export default ForecastChart;
