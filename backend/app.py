import os
from dotenv import load_dotenv
from flask import Flask, jsonify, request
from flask_cors import CORS
import pandas as pd
from datetime import datetime, timedelta
from forecasting import forecast_data 
import requests
import time
from bs4 import BeautifulSoup 
import traceback 

load_dotenv()

class Config:
    SECRET_KEY = os.getenv('SECRET_KEY', 'a_very_secret_key_for_dev')
    FACEBOOK_ACCESS_TOKEN = os.getenv("FACEBOOK_ACCESS_TOKEN")
    FACEBOOK_PAGE_ID = os.getenv("FACEBOOK_PAGE_ID")
    LINKEDIN_ACCESS_TOKEN = os.getenv("LINKEDIN_ACCESS_TOKEN")
    LINKEDIN_COMPANY_ID = os.getenv("LINKEDIN_COMPANY_ID")
    
    # --- Similarweb Insights API Configuration ---
    SIMILARWEB_API_HOST = os.getenv('SIMILARWEB_API_HOST', 'similarweb-insights.p.rapidapi.com')
    SIMILARWEB_API_KEY = os.getenv('SIMILARWEB_API_KEY', 'YOUR_SIMILARWEB_RAPIDAPI_KEY') # Make sure to set this in your .env
    USE_SIMILARWEB_API = os.getenv('USE_SIMILARWEB_API', 'False').lower() == 'true'
    SIMILARWEB_CALL_DELAY = 8.0 # Delay for Similarweb API calls (important for single call frequency)

    # Dummy API URLs (if you used mocki.io or similar)
    DUMMY_WEBSITE_ANALYTICS_API = os.getenv("DUMMY_WEBSITE_ANALYTICS_API", "https://mocki.io/v1/YOUR_MOCK_API_ID_WEBSITE")
    DUMMY_SEO_API = os.getenv("DUMMY_SEO_API", "https://mocki.io/v1/YOUR_MOCK_API_ID_SEO")

    # Forecasting parameters
    FORECAST_PERIOD = 30 # days

    # User-Agent for web scraping to mimic a browser
    USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    # Delay for web scraping to avoid being blocked
    SCRAPING_DELAY = 2 # seconds


app = Flask(__name__)
CORS(app) # Enable CORS for React frontend

# Global variable to store Similarweb data and timestamp for simple caching
# In a production app, use a more robust caching mechanism (e.g., Redis)
similarweb_cache = {
    "data": None,
    "timestamp": None,
    "domain": None,
    "ttl_seconds": 3600 # Cache for 1 hour (3600 seconds)
}

# --- Helper function to fetch Similarweb data once and cache it ---
def get_similarweb_data_from_api(website_url):
    """Fetches all insights data from Similarweb API for a given domain, with caching."""
    global similarweb_cache

    # Check cache first
    if (similarweb_cache["data"] is not None and
        similarweb_cache["domain"] == website_url and
        (time.time() - similarweb_cache["timestamp"]) < similarweb_cache["ttl_seconds"]):
        print(f"Serving Similarweb data from cache for: {website_url}")
        return similarweb_cache["data"]

    if Config.USE_SIMILARWEB_API and Config.SIMILARWEB_API_KEY and Config.SIMILARWEB_API_KEY != 'YOUR_SIMILARWEB_RAPIDAPI_KEY':
        similarweb_url = f"https://{Config.SIMILARWEB_API_HOST}/all-insights"
        similarweb_querystring = {"domain": website_url}
        similarweb_headers = {
            "x-rapidapi-key": Config.SIMILARWEB_API_KEY,
            "x-rapidapi-host": Config.SIMILARWEB_API_HOST
        }
        
        try:
            print(f"Attempting to fetch Similarweb data from API for: {website_url}")
            response = requests.get(similarweb_url, headers=similarweb_headers, params=similarweb_querystring, timeout=30)
            response.raise_for_status() # Raise HTTPError for bad responses (4xx or 5xx)
            similarweb_data = response.json()
            
            if similarweb_data:
                print(f"Successfully fetched Similarweb data from API for: {website_url}")
                # Update cache
                similarweb_cache["data"] = similarweb_data
                similarweb_cache["timestamp"] = time.time()
                similarweb_cache["domain"] = website_url
                return similarweb_data
            else:
                print(f"Similarweb API response is empty or malformed for {website_url}.")
                return None
        
        except requests.exceptions.RequestException as e:
            print(f"Error fetching Similarweb data from API: {e}")
            if 'response' in locals() and response is not None:
                print(f"Similarweb API Error Response Content: {response.text}")
            return None
        except Exception as e:
            print(f"An unexpected error occurred during Similarweb data fetch: {e}")
            return None
        finally:
            # Ensure delay happens even if there's an error, to respect rate limits
            time.sleep(Config.SIMILARWEB_CALL_DELAY) 

    return None


# --- Dummy Data Generation ---
def generate_website_data(start_date, end_date):
    """Generates dummy daily website analytics data for a given date range."""
    dates = pd.date_range(start_date, end_date)
    data = []
    for date in dates:
        data.append({
            "date": date.strftime("%Y-%m-%d"),
            "visits": int(1000 + 500 * (0.5 + 0.5 * (date.day % 7))), # Simulate weekly fluctuations
            "bounce_rate": round(0.3 + 0.2 * (date.day % 5) / 5, 2),
            "load_time": round(2.0 + 1.0 * (date.day % 3) / 3, 2),
            "traffic_sources": {
                "organic": int(0.6 * (1000 + 500 * (0.5 + 0.5 * (date.day % 7)))),
                "direct": int(0.2 * (1000 + 500 * (0.5 + 0.5 * (date.day % 7)))),
                "social": int(0.15 * (1000 + 500 * (0.5 + 0.5 * (date.day % 7)))),
                "referral": int(0.05 * (1000 + 500 * (0.5 + 0.5 * (date.day % 7))))
            }
        })
    return data

def generate_social_media_data(platform, start_date, end_date):
    dates = pd.date_range(start_date, end_date)
    data = []
    for date in dates:
        if platform == "facebook":
            data.append({
                "date": date.strftime("%Y-%m-%d"),
                "likes": int(100 + 20 * (date.day % 10)),
                "shares": int(10 + 5 * (date.day % 5)),
                "engagement": int(50 + 15 * (date.day % 7)),
                "post_reach": int(500 + 100 * (date.day % 10)),
                "impressions": int(700 + 150 * (date.day % 10))
            })
        elif platform == "linkedin":
            data.append({
                "date": date.strftime("%Y-%m-%d"),
                "impressions": int(300 + 70 * (date.day % 8)),
                "clicks": int(20 + 10 * (date.day % 5)),
                "follower_growth": int(2 + (date.day % 3)),
                "engagement": int(30 + 10 * (date.day % 6))
            })
    return data

def scrape_onpage_seo_data(website_url):
    """
    Scrapes on-page SEO data from a given URL using BeautifulSoup.
    Returns a dictionary with extracted data or defaults on failure.
    """
    headers = {'User-Agent': Config.USER_AGENT}
    scraped_data = {
        "page_title": "N/A",
        "meta_description": "N/A",
        "h1_count": 0,
        "word_count": 0,
        "total_links": 0,
        "load_time": 0.0 # Cannot directly scrape load time, it's a performance metric
    }

    try:
        print(f"Attempting to scrape on-page SEO data from: {website_url}")
        start_time = time.time()
        response = requests.get(website_url, headers=headers, timeout=15)
        response.raise_for_status()
        end_time = time.time()
        scraped_data['load_time'] = round(end_time - start_time, 2)

        soup = BeautifulSoup(response.content, 'lxml')

        title_tag = soup.find('title')
        if title_tag:
            scraped_data['page_title'] = title_tag.get_text(strip=True)

        meta_description_tag = soup.find('meta', attrs={'name': 'description'})
        if meta_description_tag and meta_description_tag.get('content'):
            scraped_data['meta_description'] = meta_description_tag['content'].strip()

        h1_tags = soup.find_all('h1')
        scraped_data['h1_count'] = len(h1_tags)

        text_content = soup.get_text(separator=' ', strip=True)
        words = text_content.split()
        scraped_data['word_count'] = len(words)

        links = soup.find_all(['a', 'area'])
        scraped_data['total_links'] = len(links)

        print(f"Successfully scraped on-page SEO data for: {website_url}")

    except requests.exceptions.RequestException as e:
        print(f"Error during web scraping for {website_url}: {e}")
        if 'response' in locals() and response is not None:
            print(f"Scraping Error Response Status: {response.status_code}")
    except Exception as e:
        print(f"An unexpected error occurred during scraping for {website_url}: {e}")
    
    time.sleep(Config.SCRAPING_DELAY)
    return scraped_data


def generate_seo_data(website_url, similarweb_data=None):
    """
    Generates SEO data, combining scraped on-page data with Similarweb data (if provided)
    and dummy data for other metrics.
    """
    onpage_data = scrape_onpage_seo_data(website_url)

    # Initialize with dummy data for metrics not obtainable via simple scraping
    combined_seo_data = {
        "website_url": website_url,
        "seo_score": round(75 + (datetime.now().day % 20), 2), # Default dummy
        "keywords_ranked": 500 + (datetime.now().day * 10),     # Default dummy
        "organic_traffic_share": round(0.40 + (datetime.now().day % 10) / 100, 2), # Default dummy
        "top_keywords": ["predictive analytics", "marketing dashboard", "data science"], # Default dummy
        "backlinks": 1200 + (datetime.now().day * 5),           # Default dummy
        
        # On-page data from scraping
        "page_title": onpage_data['page_title'],
        "meta_description": onpage_data['meta_description'],
        "h1_count": onpage_data['h1_count'],
        "word_count": onpage_data['word_count'],
        "total_links": onpage_data['total_links'],
        "load_time": onpage_data['load_time'],
    }

    # --- Integrate Similarweb data for Top Keywords and Ranking (SEO Score) ---
    if similarweb_data: # Use the data passed to the function
        if 'ranking_information' in similarweb_data:
            global_rank = similarweb_data['ranking_information'].get('global_rank')
            if global_rank is not None:
                if global_rank > 0:
                    combined_seo_data['seo_score'] = round(max(0, 100 * (1 - (global_rank / 1000000))), 2) 
                    if combined_seo_data['seo_score'] < 0:
                        combined_seo_data['seo_score'] = 0
                else:
                    combined_seo_data['seo_score'] = 0
                
        if 'seo_insights' in similarweb_data:
            top_keywords_list = []
            for kw_data in similarweb_data['seo_insights'].get('top_keywords', []):
                if 'keyword' in kw_data:
                    top_keywords_list.append(kw_data['keyword'])
            
            combined_seo_data['top_keywords'] = top_keywords_list[:5] # Limit to top 5
            combined_seo_data['keywords_ranked'] = similarweb_data['seo_insights'].get('organic_keywords', combined_seo_data['keywords_ranked'])
        
        if 'traffic_sources_breakdown' in similarweb_data:
            organic_traffic = similarweb_data['traffic_sources_breakdown'].get('organic_search', 0)
            total_traffic = sum(similarweb_data['traffic_sources_breakdown'].values()) # Sum all traffic sources
            if total_traffic > 0:
                combined_seo_data['organic_traffic_share'] = round((organic_traffic / total_traffic) * 100, 2)
        
        print(f"Successfully integrated Similarweb data into SEO for: {website_url}")

    return combined_seo_data


# --- API Routes ---

@app.route('/api/website_analytics', methods=['GET'])
def get_website_analytics():
    website_url = request.args.get('url', 'https://ibeeanalytics.com/')
    start_date_str = request.args.get('start_date', (datetime.now() - timedelta(days=90)).strftime("%Y-%m-%d"))
    end_date_str = request.args.get('end_date', datetime.now().strftime("%Y-%m-%d"))

    similarweb_data = None
    # --- Fetch Similarweb data once using caching helper ---
    if Config.USE_SIMILARWEB_API and Config.SIMILARWEB_API_KEY and Config.SIMILARWEB_API_KEY != 'YOUR_SIMILARWEB_RAPIDAPI_KEY':
        similarweb_data = get_similarweb_data_from_api(website_url)

    # Prepare data to return for website analytics (combining Similarweb and dummy for time-series)
    website_analytics_data = []

    if similarweb_data and 'Traffic' in similarweb_data and 'Visits' in similarweb_data['Traffic']:
        # Similarweb provides monthly visits. Convert to daily for forecasting compatibility.
        monthly_visits = similarweb_data['Traffic']['Visits']
        
        # Sort monthly data by date
        sorted_months = sorted(monthly_visits.keys())

        # Generate daily data for the requested period
        current_date = datetime.strptime(start_date_str, "%Y-%m-%d").date()
        end_date_obj = datetime.strptime(end_date_str, "%Y-%m-%d").date()

        while current_date <= end_date_obj:
            month_key = current_date.strftime("%Y-%m-01") # Key for monthly data
            visits_for_month = monthly_visits.get(month_key, 0) # Get monthly visits, default to 0

            # For daily data, we can distribute monthly visits or just use the monthly value
            # Here, we'll assign the monthly value to each day of that month.
            # This is a simplification, but provides enough data points for Prophet.
            
            # Get latest available bounce_rate from Similarweb (it's aggregated)
            bounce_rate = similarweb_data.get('engagement_metrics', {}).get('bounce_rate', 0)
            
            # Traffic sources breakdown (also aggregated, use for each day)
            traffic_sources_breakdown = {
                "organic": similarweb_data.get('traffic_sources_breakdown', {}).get('organic_search', 0),
                "direct": similarweb_data.get('traffic_sources_breakdown', {}).get('direct', 0),
                "social": similarweb_data.get('traffic_sources_breakdown', {}).get('social', 0),
                "referral": similarweb_data.get('traffic_sources_breakdown', {}).get('referrals', 0)
            }

            website_analytics_data.append({
                "date": current_date.strftime("%Y-%m-%d"),
                "visits": visits_for_month, # Use monthly visits for each day of that month
                "bounce_rate": round(bounce_rate, 2),
                "load_time": round(2.0 + 1.0 * (current_date.day % 3) / 3, 2), # Dummy load time as Similarweb doesn't provide daily
                "traffic_sources": traffic_sources_breakdown
            })
            current_date += timedelta(days=1)
        
        print(f"Successfully processed Similarweb Website Analytics time-series data for: {website_url}")
    else:
        print("Using dummy data for Website Analytics (Similarweb API data not available or insufficient for time-series).")
        website_analytics_data = generate_website_data(start_date_str, end_date_str) # Fallback to dummy daily data
    
    return jsonify(website_analytics_data)

@app.route('/api/seo_data', methods=['GET'])
def get_seo_data():
    website_url = request.args.get('url', 'https://ibeeanalytics.com/')
    
    # Fetch Similarweb data here to ensure it's available for SEO metrics
    # This ensures that even if website_analytics wasn't called, SEO data can still use Similarweb.
    similarweb_data = get_similarweb_data_from_api(website_url) # Fetch data using the helper (uses cache)

    print("Fetching SEO data using web scraping, and potentially Similarweb data.")
    data = generate_seo_data(website_url, similarweb_data=similarweb_data) # Pass fetched data
    return jsonify(data)

@app.route('/api/social_media_performance', methods=['GET'])
def get_social_media_performance():
    platform = request.args.get('platform')
    start_date_str = request.args.get('start_date', (datetime.now() - timedelta(days=90)).strftime("%Y-%m-%d"))
    end_date_str = datetime.now().strftime("%Y-%m-%d") # Corrected this line, was missing request.args.get

    if platform not in ['facebook', 'linkedin']:
        return jsonify({"error": "Invalid platform specified. Choose 'facebook' or 'linkedin'."}), 400

    data = [] # Initialize data list

    if platform == "facebook":
        since_timestamp = int(datetime.strptime(start_date_str, "%Y-%m-%d").timestamp())
        until_timestamp = int(datetime.strptime(end_date_str, "%Y-%m-%d").timestamp())

        endpoint = f"https://graph.facebook.com/v19.0/{Config.FACEBOOK_PAGE_ID}/insights"
        metrics = "page_fans,page_post_engagements,page_impressions_unique,page_posts_impressions"
        
        params = {
            "metric": metrics,
            "period": "day",
            "since": since_timestamp,
            "until": until_timestamp,
            "access_token": Config.FACEBOOK_ACCESS_TOKEN
        }

        try:
            print(f"Attempting to fetch Facebook data for page ID: {Config.FACEBOOK_PAGE_ID}")
            response = requests.get(endpoint, params=params)
            response.raise_for_status()
            facebook_data = response.json()

            daily_metrics = {}

            if 'data' in facebook_data:
                for metric_obj in facebook_data['data']:
                    metric_name = metric_obj['name']
                    for value_entry in metric_obj['values']:
                        date = value_entry['end_time'].split('T')[0]
                        val = value_entry['value']

                        if date not in daily_metrics:
                            daily_metrics[date] = {"date": date}
                        
                        if metric_name == 'page_fans':
                            daily_metrics[date]['likes'] = val
                        elif metric_name == 'page_post_engagements':
                            daily_metrics[date]['engagement'] = val
                        elif metric_name == 'page_impressions_unique':
                            daily_metrics[date]['post_reach'] = val
                        elif metric_name == 'page_posts_impressions':
                            daily_metrics[date]['impressions'] = val
                        daily_metrics[date]['shares'] = daily_metrics[date].get('shares', 0)

                data = sorted(list(daily_metrics.values()), key=lambda x: x['date'])
                
                for entry in data:
                    entry['likes'] = entry.get('likes', 0)
                    entry['shares'] = entry.get('shares', 0)
                    entry['engagement'] = entry.get('engagement', 0)
                    entry['post_reach'] = entry.get('post_reach', 0)
                    entry['impressions'] = entry.get('impressions', 0)

            if not data:
                print("No data received from Facebook API, falling back to dummy data.")
                data = generate_social_media_data(platform, start_date_str, end_date_str)

        except requests.exceptions.RequestException as e:
            print(f"Error fetching Facebook data from API: {e}")
            if response is not None and not response.ok:
                print(f"Facebook API Error Response: {response.text}")
            print("Falling back to dummy data for Facebook.")
            data = generate_social_media_data(platform, start_date_str, end_date_str)
        except Exception as e:
            print(f"An unexpected error occurred during Facebook data fetch: {e}")
            print("Falling back to dummy data for Facebook.")
            data = generate_social_media_data(platform, start_date_str, end_date_str)

    elif platform == "linkedin":
        data = generate_social_media_data(platform, start_date_str, end_date_str)
    
    return jsonify(data)


@app.route('/api/forecast', methods=['POST'])
def get_forecast():
    data = request.json
    metric = data.get('metric')
    historical_data = data.get('historical_data')

    if not metric or not historical_data:
        print("Forecast Error: Missing 'metric' or 'historical_data' in request body.")
        return jsonify({"error": "Missing 'metric' or 'historical_data' in request body."}), 400

    try:
        print(f"Forecast: Received metric: {metric}")
        print(f"Forecast: Received historical_data (first 5 entries): {historical_data[:5]}")

        df = pd.DataFrame(historical_data)
        df['ds'] = pd.to_datetime(df['date'])
        
        if metric not in df.columns:
            print(f"Forecast Error: Metric '{metric}' not found in historical data columns: {df.columns.tolist()}")
            return jsonify({"error": f"Metric '{metric}' not found in historical data."}), 400

        df['y'] = df[metric]
        df = df[['ds', 'y']]

        # Ensure there are enough non-NaN rows for Prophet
        if df['y'].dropna().shape[0] < 2:
            error_msg = 'Dataframe has less than 2 non-NaN rows for forecasting. Prophet requires at least 2 data points.'
            print(f"Forecast Error: {error_msg}")
            return jsonify({"error": error_msg}), 400


        print("Forecast: DataFrame prepared for forecasting.")
        forecast_df = forecast_data(df, Config.FORECAST_PERIOD)
        print("Forecast: Data forecasted successfully.")
        forecast_df['ds'] = forecast_df['ds'].dt.strftime("%Y-%m-%d")
        forecast_json = forecast_df.to_dict(orient='records')
        print("Forecast: Forecast data converted to JSON.")
        return jsonify(forecast_json)
    except Exception as e:
        print(f"Forecast Error: Forecasting failed: {str(e)}")
        # If there's a traceback, print it for more details
        import traceback
        traceback.print_exc()
        return jsonify({"error": f"Forecasting failed: {str(e)}"}), 500

if __name__ == '__main__':
    load_dotenv() 
    app.run(debug=True, port=5000)
