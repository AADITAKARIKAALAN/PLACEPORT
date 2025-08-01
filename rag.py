import os
from googlesearch import search
import google.generativeai as genai
import requests
from bs4 import BeautifulSoup
from langchain.text_splitter import RecursiveCharacterTextSplitter

# Load Gemini API Key from Environment Variable
GENAI_API_KEY = "AIzaSyANnXV-FlHGJMLmuAfgRR9EpTWsNFHwid8"
if not GENAI_API_KEY:
    raise ValueError("Missing GEMINI_API_KEY. Set it in environment variables.")
genai.configure(api_key=GENAI_API_KEY)

# Configure the model
generation_config = genai.GenerationConfig(
    temperature=0.4,  # Lower temperature for more focused responses
    top_p=0.9,
    top_k=32,
    max_output_tokens=4096,  # Increased token limit for more detailed responses
)

# Function to generate a response using Gemini API
def generate_response(prompt):
    try:
        # Initialize the model with the correct configuration
        safety_settings = [
            {"category": "HARM_CATEGORY_HARASSMENT", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
            {"category": "HARM_CATEGORY_HATE_SPEECH", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
            {"category": "HARM_CATEGORY_SEXUALLY_EXPLICIT", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
            {"category": "HARM_CATEGORY_DANGEROUS_CONTENT", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
        ]
        
        model = genai.GenerativeModel(
            model_name='gemini-2.0-flash',  # Updated to Gemini 2.0 Flash model
            generation_config=generation_config,
            safety_settings=safety_settings
        )
        
        # Enhanced prompt with structured sections
        structured_prompt = f"""
        Based on the following information, generate a clear and well-structured travel guide:
        {prompt}
        
        Please organize the response in the following sections:
        
        HISTORY:
        - Key historical events and significance
        - Cultural development
        
        LOCAL CUISINE:
        - Traditional dishes
        - Famous restaurants or food markets
        - Unique culinary experiences
        
        TOURIST ATTRACTIONS:
        - Must-visit landmarks
        - Cultural sites
        - Natural attractions
        - Best time to visit
        
        PRACTICAL TIPS:
        - Transportation
        - Best areas to stay
        - Local customs to be aware of
        """
        
        response = model.generate_content(structured_prompt)
        if response.text:
            return response.text.strip()
        return "Sorry, I couldn't generate a response. Please try again."
    except Exception as e:
        print(f"Error generating response: {e}")
        return "Sorry, there was an error generating the response. Please try again."

def google_search_scrape(place_name):
    query = f"{place_name} history, cuisine, and tourism site:wikipedia.org"
    
    try:
        search_results = list(search(query, tld="com", lang="en", stop=1))  # Get the first result
        if search_results:
            url = search_results[0]  # First Wikipedia page found on Google
            print(f"Scraping: {url}")
            response = requests.get(url)
            soup = BeautifulSoup(response.text, "html.parser")
            paragraphs = soup.find_all("p")
            return " ".join([p.get_text() for p in paragraphs[:5]])  # First 5 paragraphs
    except Exception as e:
        print(f"Google Search failed: {e}")

    return None 

# Web Scraping Function
def scrape_data(place_name):
    # Use Wikipedia API for better accuracy
    wiki_api_url = f"https://en.wikipedia.org/api/rest_v1/page/summary/{place_name.replace(' ', '_')}"
    
    response = requests.get(wiki_api_url)
    if response.status_code != 200:
        print("Wikipedia page not found. Trying Google search...")
        return google_search_scrape(place_name)
    
    data = response.json()
    return data.get("extract", None)  

# Main Function
def main():
    place_name = input("Enter a place name: ").strip()

    print(f"\nSearching for information about {place_name}...\n")
    scraped_text = scrape_data(place_name)

    if not scraped_text:
        print(f"Sorry, no information found for '{place_name}'. Please try another place name.")
        return

    # Create a prompt with the scraped content
    prompt = f"Using the following information about {place_name}:\n\n{scraped_text}"
    response = generate_response(prompt)

    print("\n=== Travel Guide ===\n")
    print(response)
    print("\n==================\n")

if __name__ == "__main__":
    main()
