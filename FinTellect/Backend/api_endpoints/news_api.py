import requests

def fetch_news(query: str) -> dict:
    """
    Fetches news articles related to the given query using NewsAPI.org.
    """
    url = "https://newsapi.org/v2/everything"
    
    # API key yahan direct daal di hai
    api_key = "a063cf61413f48e6997c7c23e7478a08"
    
    params = {
        "q": query,
        "apiKey": api_key,
        "pageSize": 5,          # Top 5 news fetch karega
        "sortBy": "publishedAt" # Latest news pehle
    }
    
    try:
        response = requests.get(url, params=params)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as e:
        return {"error": f"Failed to fetch news: {e}"}