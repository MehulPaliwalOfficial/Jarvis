import urllib.parse
from playwright.sync_api import sync_playwright

print("🔥 Simple WebSearch Loaded")


# =========================
# 🧠 INTENT DETECTION
# =========================
def detect_intent(query):
    q = query.lower()

    if "play" in q:
        return "play"

    if "youtube" in q:
        return "youtube"

    if any(word in q for word in ["map", "location", "near"]):
        return "maps"

    if any(word in q for word in ["open", "website"]):
        return "open_site"

    return "google"


# =========================
# 🌐 MAIN EXECUTION
# =========================
def Execute_Web(query):
    intent = detect_intent(query)

    print(f"🎯 Intent: {intent}")
    print("🚀 Launching browser...")

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()

        # =========================
        # 🔎 GOOGLE SEARCH
        # =========================
        if intent == "google":
            url = "https://www.google.com/search?q=" + urllib.parse.quote(query)
            print(f"🌐 Searching: {url}")
            page.goto(url)

        # =========================
        # 🌍 OPEN WEBSITE (FIXED)
        # =========================
        elif intent == "open_site":
            site = query.lower().replace("open", "").strip()

            if site.startswith("http"):
                url = site
            else:
                if "." not in site:
                    site += ".com"
                url = "https://" + site

            print(f"🌐 Opening: {url}")
            page.goto(url)

        # =========================
        # 🎥 YOUTUBE SEARCH
        # =========================
        elif intent == "youtube":
            url = "https://www.youtube.com/results?search_query=" + urllib.parse.quote(query)
            print(f"📺 YouTube Search: {url}")
            page.goto(url)

        # =========================
        # 🗺️ GOOGLE MAPS
        # =========================
        elif intent == "maps":
            url = "https://www.google.com/maps/search/" + urllib.parse.quote(query)
            print(f"🗺️ Maps: {url}")
            page.goto(url)

        print("\n👀 Browser is now under your control.")
        input("Press ENTER to close browser...")
        browser.close()


# =========================
# 🔥 RUN LOOP
# =========================
if __name__ == "__main__":
    while True:
        q = input("\n💬 Enter your query: ")
        Execute_Web(q)