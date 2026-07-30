import os
import json
import urllib.parse
from datetime import date
import requests
import bsescraper

WATCHLIST_FILE = "watchlist.json"
SEEN_IDS_FILE = "seen_ids.json"

def get_watchlist():
    if os.path.exists(WATCHLIST_FILE):
        with open(WATCHLIST_FILE, "r") as f:
            return json.load(f)
    return []

def get_seen_ids():
    if os.path.exists(SEEN_IDS_FILE):
        with open(SEEN_IDS_FILE, "r") as f:
            return json.load(f)
    return []

def save_seen_id(news_id, seen_ids):
    seen_ids.append(news_id)
    if len(seen_ids) > 1000:
        seen_ids = seen_ids[-1000:]
    with open(SEEN_IDS_FILE, "w") as f:
        json.dump(seen_ids, f)

def send_whatsapp_alert(phone, api_key, headline, link, category):
    message = f"🚨 *BSE Market Alert* 🚨\n\n📁 *Category:* {category}\n📝 *Headline:* {headline}\n🔗 *Link:* {link}"
    encoded_message = urllib.parse.quote(message)
    url = f"https://api.callmebot.com/whatsapp.php?phone={phone}&text={encoded_message}&apikey={api_key}"
    requests.get(url)

def main():
    phone_number = os.environ.get("PHONE_NUMBER")
    api_key = os.environ.get("WHATSAPP_API_KEY")

    watchlist = get_watchlist()
    seen_ids = get_seen_ids()
    
    bs = bsescraper.BSE()
    today_str = date.today().strftime("%d/%m/%Y")
    
    print(f"Checking for updates for {len(watchlist)} stocks...")
    
    for stock_code in watchlist:
        try:
            # Using the updated library function parameters
            announcements = bs.get_corporate_ann(
                code=stock_code,
                category='Corp. Action', 
                startdate=today_str,
                enddate=today_str
            )
            
            # bsescraper returns a list of dictionaries.
            # If no announcements, it might be empty or None.
            if announcements:
                for item in announcements:
                    # Construct a unique ID using the headline and date
                    headline = item.get("headline", "No Headline")
                    unique_id = str(stock_code) + "_" + headline
                    
                    if unique_id not in seen_ids:
                        print(f"New Update Found for {stock_code}: {headline}")
                        
                        if phone_number and api_key:
                            send_whatsapp_alert(phone_number, api_key, headline, "Check BSE Website", "Corporate Action")
                        
                        save_seen_id(unique_id, seen_ids)
            else:
                 print(f"No announcements for {stock_code} today.")
        except Exception as e:
            print(f"Error checking stock {stock_code}: {e}")

if __name__ == "__main__":
    main()