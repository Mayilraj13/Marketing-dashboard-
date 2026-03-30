const API_BASE_URL = 'http://127.0.0.1:5000/api'; // Flask backend URL

export const fetchWebsiteAnalytics = async (url, startDate, endDate) => {
    try {
        const response = await fetch(`${API_BASE_URL}/website_analytics?url=${url}&start_date=${startDate}&end_date=${endDate}`);
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        return await response.json();
    } catch (error) {
        console.error("Error fetching website analytics:", error);
        return [];
    }
};

export const fetchSeoData = async (url) => {
    try {
        const response = await fetch(`${API_BASE_URL}/seo_data?url=${url}`);
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        return await response.json();
    } catch (error) {
        console.error("Error fetching SEO data:", error);
        return {};
    }
};

export const fetchSocialMediaPerformance = async (platform, startDate, endDate) => {
    try {
        const response = await fetch(`${API_BASE_URL}/social_media_performance?platform=${platform}&start_date=${startDate}&end_date=${endDate}`);
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        return await response.json();
    } catch (error) {
        console.error(`Error fetching ${platform} performance:`, error);
        return [];
    }
};

export const fetchForecast = async (metric, historicalData) => {
    try {
        const response = await fetch(`${API_BASE_URL}/forecast`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ metric, historical_data: historicalData }),
        });
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        return await response.json();
    } catch (error) {
        console.error("Error fetching forecast:", error);
        return [];
    }
};