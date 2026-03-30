import React, { useEffect, useRef } from 'react';
import { Chart, registerables } from 'chart.js';
import 'chartjs-adapter-date-fns';

Chart.register(...registerables);

const ChartComponent = ({ data, forecastData, metrics, title }) => {
    const chartRef = useRef(null);
    const chartInstance = useRef(null);

    // Define a consistent color palette for charts
    const chartColors = {
        'visits': 'rgb(74, 144, 226)', // Primary Blue
        'bounce_rate': 'rgb(255, 159, 64)', // Orange
        'load_time': 'rgb(80, 227, 194)', // Accent Green
        'likes': 'rgb(255, 99, 132)', // Red
        'shares': 'rgb(153, 102, 255)', // Purple
        'engagement': 'rgb(255, 205, 86)', // Yellow
        'post_reach': 'rgb(75, 192, 192)', // Teal
        'impressions': 'rgb(54, 162, 235)', // Light Blue
        'clicks': 'rgb(255, 99, 132)', // Red (reused)
        'follower_growth': 'rgb(80, 227, 194)', // Accent Green (reused)
        'forecast_line': 'rgb(255, 99, 132)', // Forecast Red
        'forecast_fill': 'rgba(255, 99, 132, 0.15)', // Slightly more opaque Light Red for confidence interval
        'grid_line': 'rgba(0, 0, 0, 0.05)', // Even lighter grid lines
        'text_color': '#5F748D', // text-medium from CSS variables
        'title_color': '#2C3E50' // text-dark from CSS variables
    };

    // Deterministic color generation based on metric name for consistency
    const getMetricColor = (metricName) => {
        return chartColors[metricName] || `rgb(${Math.floor(Math.random() * 200 + 50)}, ${Math.floor(Math.random() * 200 + 50)}, ${Math.floor(Math.random() * 200 + 50)})`;
    };

    useEffect(() => {
        if (chartInstance.current) {
            chartInstance.current.destroy(); // Destroy previous chart instance
        }

        if (!data || data.length === 0 || !metrics || metrics.length === 0) {
            return; // Don't render if no data or metrics
        }

        const ctx = chartRef.current.getContext('2d');
        const primaryMetric = metrics[0]; // Assuming only one metric will be passed now

        const primaryColor = getMetricColor(primaryMetric);

        // Create a gradient for the historical line background
        const gradient = ctx.createLinearGradient(0, 0, 0, 400);
        gradient.addColorStop(0, primaryColor.replace('rgb', 'rgba').replace(')', ', 0.4)')); // Start with more opacity
        gradient.addColorStop(1, primaryColor.replace('rgb', 'rgba').replace(')', ', 0)')); // Fade to transparent

        // Prepare datasets for historical data
        const datasets = [{
            label: primaryMetric.replace(/_/g, ' ').replace(/\b\w/g, char => char.toUpperCase()),
            data: data.map(d => ({ x: new Date(d.date), y: d[primaryMetric] })),
            borderColor: primaryColor,
            backgroundColor: gradient, // Use gradient for background fill
            tension: 0.4, // Smoother lines
            fill: 'origin', // Fill from the line to the origin (x-axis)
            pointRadius: 4, // Slightly larger points
            pointBackgroundColor: primaryColor,
            pointBorderColor: '#fff',
            pointBorderWidth: 2,
            pointHoverRadius: 8, // Larger hover radius
            pointHoverBackgroundColor: primaryColor,
            pointHoverBorderColor: '#fff',
            pointHoverBorderWidth: 2,
        }];

        // Add forecast data if available
        if (forecastData && forecastData.length > 0) {
            const historicalDates = new Set(data.map(d => d.date));
            const forecastPoints = forecastData.filter(d => !historicalDates.has(d.ds));

            if (forecastPoints.length > 0) {
                const lastHistoricalPoint = data[data.length - 1];
                
                const combinedDataForForecastLine = [
                    { x: new Date(lastHistoricalPoint.date), y: lastHistoricalPoint[primaryMetric] },
                    ...forecastPoints.map(d => ({ x: new Date(d.ds), y: d.yhat }))
                ];

                const combinedLowerBound = [
                    { x: new Date(lastHistoricalPoint.date), y: lastHistoricalPoint[primaryMetric] },
                    ...forecastPoints.map(d => ({ x: new Date(d.ds), y: d.yhat_lower }))
                ];
                const combinedUpperBound = [
                    { x: new Date(lastHistoricalPoint.date), y: lastHistoricalPoint[primaryMetric] },
                    ...forecastPoints.map(d => ({ x: new Date(d.ds), y: d.yhat_upper }))
                ];

                datasets.push({
                    label: `Forecast`,
                    data: combinedDataForForecastLine,
                    borderColor: chartColors.forecast_line,
                    borderDash: [8, 6], // More distinct dotted line for forecast
                    tension: 0.4,
                    fill: false,
                    pointRadius: 0,
                    borderWidth: 3, // Thicker forecast line
                });

                datasets.push({
                    label: 'Forecast Confidence',
                    data: combinedLowerBound,
                    borderColor: chartColors.forecast_fill,
                    borderWidth: 0,
                    tension: 0.4,
                    fill: '+1',
                    backgroundColor: chartColors.forecast_fill,
                    pointRadius: 0,
                });

                datasets.push({
                    label: '',
                    data: combinedUpperBound,
                    borderColor: chartColors.forecast_fill,
                    borderWidth: 0,
                    tension: 0.4,
                    fill: false,
                    pointRadius: 0,
                });
            }
        }

        chartInstance.current = new Chart(ctx, {
            type: 'line',
            data: {
                datasets: datasets,
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    title: {
                        display: true,
                        text: title,
                        font: {
                            size: 22, // Slightly larger title
                            weight: '600',
                            family: 'Inter, sans-serif'
                        },
                        color: chartColors.title_color,
                        padding: {
                            top: 15,
                            bottom: 25
                        }
                    },
                    legend: {
                        display: true,
                        position: 'bottom',
                        labels: {
                            boxWidth: 25, // Slightly larger legend box
                            padding: 25, // More padding
                            font: {
                                size: 14, // Slightly larger font
                                family: 'Inter, sans-serif'
                            },
                            color: chartColors.text_color,
                            usePointStyle: true,
                        }
                    },
                    tooltip: {
                        mode: 'index',
                        intersect: false,
                        backgroundColor: 'rgba(44, 62, 80, 0.9)', // Darker, more solid tooltip background
                        titleFont: { size: 15, weight: 'bold', family: 'Inter, sans-serif' },
                        bodyFont: { size: 14, family: 'Inter, sans-serif' },
                        padding: 12,
                        cornerRadius: 8, // More rounded corners
                        caretSize: 8, // Larger caret
                        displayColors: true,
                        callbacks: {
                            label: function(context) {
                                let label = context.dataset.label || '';
                                if (label) {
                                    label += ': ';
                                }
                                if (context.parsed.y !== null) {
                                    label += new Intl.NumberFormat('en-US', { maximumFractionDigits: 2 }).format(context.parsed.y);
                                }
                                return label;
                            }
                        }
                    }
                },
                scales: {
                    x: {
                        type: 'time',
                        time: {
                            unit: 'day',
                            tooltipFormat: 'MMM dd, yyyy',
                            displayFormats: {
                                day: 'MMM dd'
                            }
                        },
                        title: {
                            display: true,
                            text: 'Date',
                            font: {
                                size: 15,
                                weight: '500',
                                family: 'Inter, sans-serif'
                            },
                            color: chartColors.text_color,
                        },
                        ticks: {
                            color: chartColors.text_color,
                            font: { family: 'Inter, sans-serif' }
                        },
                        grid: {
                            color: chartColors.grid_line,
                            drawBorder: false,
                        }
                    },
                    y: {
                        beginAtZero: true,
                        title: {
                            display: true,
                            text: 'Value',
                            font: {
                                size: 15,
                                weight: '500',
                                family: 'Inter, sans-serif'
                            },
                            color: chartColors.text_color,
                        },
                        ticks: {
                            color: chartColors.text_color,
                            font: { family: 'Inter, sans-serif' }
                        },
                        grid: {
                            color: chartColors.grid_line,
                            drawBorder: false,
                        }
                    },
                },
                layout: {
                    padding: {
                        left: 15, // More padding
                        right: 15,
                        top: 10,
                        bottom: 15
                    }
                }
            },
        });

        // Cleanup on unmount
        return () => {
            if (chartInstance.current) {
                chartInstance.current.destroy();
            }
        };
    }, [data, forecastData, metrics, title]);

    return (
        <div className="chart-container">
            <canvas ref={chartRef}></canvas>
        </div>
    );
};

export default ChartComponent;
