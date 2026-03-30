import os
from dotenv import load_dotenv

# Load environment variables from .env file at the module level
load_dotenv()

class Config:
    # --- General Configuration ---
    SECRET_KEY = os.getenv('SECRET_KEY', 'a_very_secret_key_for_dev') # Consider setting a real secret key in .env

    # --- Social Media API Credentials ---
    # These should be set in your .env file
    FACEBOOK_ACCESS_TOKEN = os.getenv("FACEBOOK_ACCESS_TOKEN")
    FACEBOOK_PAGE_ID = os.getenv("FACEBOOK_PAGE_ID")
    
    LINKEDIN_ACCESS_TOKEN = os.getenv("LINKEDIN_ACCESS_TOKEN")
    LINKEDIN_COMPANY_ID = os.getenv("LINKEDIN_COMPANY_ID")

    # --- SEO API Configuration (from RapidAPI or similar) ---
    # These should be set in your .env file
    SEO_API_HOST = os.getenv('SEO_API_HOST', 'website-seo-analyzer.p.rapidapi.com')
    SEO_API_KEY = os.getenv('SEO_API_KEY', 'YOUR_RAPIDAPI_KEY') # Ensure this is replaced in .env
    USE_EXTERNAL_SEO_API = os.getenv('USE_EXTERNAL_SEO_API', 'False').lower() == 'true'

    # --- Dummy API URLs (if you used mocki.io or similar) ---
    # These are fallback/mock URLs; actual integrations replace their usage in app.py
    DUMMY_WEBSITE_ANALYTICS_API = os.getenv("DUMMY_WEBSITE_ANALYTICS_API", "https://mocki.io/v1/YOUR_MOCK_API_ID_WEBSITE")
    DUMMY_SEO_API = os.getenv("DUMMY_SEO_API", "https://mocki.io/v1/YOUR_MOCK_API_ID_SEO")

    # --- Forecasting parameters ---
    FORECAST_PERIOD = 30 # days
