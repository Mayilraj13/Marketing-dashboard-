import React, { useState, useEffect } from 'react';
import ChartComponent from './ChartComponent';
import { fetchWebsiteAnalytics, fetchSeoData, fetchSocialMediaPerformance, fetchForecast } from '../api/dashboardApi';

const Dashboard = ({ selectedPlatform }) => {
    const [data, setData] = useState([]);
    const [seoData, setSeoData] = useState({});
    const [forecasts, setForecasts] = useState({}); // Store forecasts for each metric
    const [loading, setLoading] = useState(true);
    const [startDate, setStartDate] = useState(() => {
        const d = new Date();
        d.setDate(d.getDate() - 90);
        return d.toISOString().split('T')[0];
    });
    const [endDate, setEndDate] = useState(new Date().toISOString().split('T')[0]);
    const websiteUrl = "https://ibeeanalytics.com/"; // Fixed for MVP

    // Define which metrics to forecast for each platform
    const forecastableMetrics = {
        website: ['visits'], // You can add more if needed, e.g., 'bounce_rate'
        facebook: ['post_reach', 'engagement'], // Or 'likes', 'impressions'
        linkedin: ['impressions', 'engagement'], // Or 'clicks', 'follower_growth'
    };

    useEffect(() => {
        const fetchData = async () => {
            setLoading(true);
            let fetchedData = [];
            let fetchedSeoData = {};
            setForecasts({}); // Clear previous forecasts

            if (selectedPlatform === 'website') {
                fetchedData = await fetchWebsiteAnalytics(websiteUrl, startDate, endDate);
                fetchedSeoData = await fetchSeoData(websiteUrl);
                setSeoData(fetchedSeoData);
            } else {
                fetchedData = await fetchSocialMediaPerformance(selectedPlatform, startDate, endDate);
                setSeoData({}); // Clear SEO data if not website
            }
            setData(fetchedData);
            setLoading(false);
        };
        fetchData();
    }, [selectedPlatform, startDate, endDate]);

    useEffect(() => {
        const runForecasts = async () => {
            if (data.length > 0) {
                const platformMetrics = forecastableMetrics[selectedPlatform] || [];
                const newForecasts = {};

                for (const metric of platformMetrics) {
                    // Ensure the metric exists in the fetched data before attempting to forecast
                    if (data.some(d => d.hasOwnProperty(metric))) {
                        const forecast = await fetchForecast(metric, data);
                        newForecasts[metric] = forecast;
                    } else {
                        console.warn(`Metric '${metric}' not found in data for ${selectedPlatform}. Skipping forecast.`);
                    }
                }
                setForecasts(newForecasts);
            } else {
                setForecasts({});
            }
        };
        runForecasts();
    }, [data, selectedPlatform]); // Rerun forecasts when data or platform changes

    const renderCharts = (metricsToDisplay) => {
        if (!data || data.length === 0) {
            return <p>No data available for charting.</p>;
        }

        return metricsToDisplay.map(metric => (
            <div key={metric} className="chart-wrapper">
                <ChartComponent
                    data={data}
                    forecastData={forecasts[metric] || []} // Pass forecast only for the current metric
                    metrics={[metric]} // Only display one metric per chart
                    title={`${metric.replace(/_/g, ' ').replace(/\b\w/g, char => char.toUpperCase())} Trend and Forecast`}
                />
            </div>
        ));
    };

    const renderContent = () => {
        if (loading) {
            return <p>Loading data...</p>;
        }

        if (selectedPlatform === 'website') {
            return (
                <>
                    <h2>Website Analytics</h2>
                    {seoData.website_url && (
                        <div className="seo-summary">
                            <h3>SEO Overview for {seoData.website_url}</h3>
                            <p><strong>SEO Score:</strong> {seoData.seo_score}</p>
                            <p><strong>Keywords Ranked:</strong> {seoData.keywords_ranked}</p>
                            <p><strong>Organic Traffic Share:</strong> {seoData.organic_traffic_share * 100}%</p>
                            <p><strong>Backlinks:</strong> {seoData.backlinks}</p>
                            <p><strong>Top Keywords:</strong> {seoData.top_keywords?.join(', ')}</p>
                            {/* Display new SEO fields if available from API */}
                            {seoData.page_title && <p><strong>Page Title:</strong> {seoData.page_title}</p>}
                            {seoData.meta_description && <p><strong>Meta Description:</strong> {seoData.meta_description}</p>}
                            {seoData.h1_count !== undefined && <p><strong>H1 Count:</strong> {seoData.h1_count}</p>}
                            {seoData.word_count !== undefined && <p><strong>Word Count:</strong> {seoData.word_count}</p>}
                            {seoData.total_links !== undefined && <p><strong>Total Links:</strong> {seoData.total_links}</p>}
                        </div>
                    )}
                    {renderCharts(['visits', 'bounce_rate', 'load_time'])}
                </>
            );
        } else if (selectedPlatform === 'facebook') {
            return (
                <>
                    <h2>Facebook Performance</h2>
                    {renderCharts(['likes', 'shares', 'engagement', 'post_reach', 'impressions'])}
                </>
            );
        } else if (selectedPlatform === 'linkedin') {
            return (
                <>
                    <h2>LinkedIn Performance</h2>
                    {renderCharts(['impressions', 'clicks', 'follower_growth', 'engagement'])}
                </>
            );
        }
        return null;
    };

    return (
        <div className="dashboard-container">
            <div className="date-filters">
                <label>
                    Start Date:
                    <input type="date" value={startDate} onChange={(e) => setStartDate(e.target.value)} />
                </label>
                <label>
                    End Date:
                    <input type="date" value={endDate} onChange={(e) => setEndDate(e.target.value)} />
                </label>
            </div>
            {renderContent()}
        </div>
    );
};

export default Dashboard;
