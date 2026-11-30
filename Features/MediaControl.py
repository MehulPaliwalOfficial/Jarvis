import urllib.parse
from playwright.sync_api import sync_playwright

print("🔥 MediaControl Ready")


# =========================
# 🧠 INTENT DETECTION
# =========================
def detect_intent(query):
    q = query.lower()

    if "play" in q:
        return "play"

    return "unknown"


# =========================
# 🎬 PLAY YOUTUBE
# =========================
def play_youtube(query):
    search_query = query.replace("play", "").strip()
    encoded = urllib.parse.quote(search_query)

    search_url = f"https://www.youtube.com/results?search_query={encoded}"

    print("🔍 Searching YouTube...")

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()

        page.goto(search_url)

        page.wait_for_selector("a#video-title")

        video = page.query_selector("a#video-title")

        if video:
            href = video.get_attribute("href")
            video_url = "https://www.youtube.com" + href

            print(f"🎬 Opening: {video_url}")

            page.goto(video_url)

            page.wait_for_timeout(4000)

            try:
                page.click("button.ytp-play-button")
                print("▶️ Playing...")
            except:
                print("⚠️ Autoplay fallback triggered")

        else:
            print("❌ No video found")

        input("⏸️ Press ENTER to close...")
        browser.close()


# =========================
# 🚀 MAIN EXECUTOR
# =========================
def Execute_Media(query):
    intent = detect_intent(query)

    print(f"🎯 Intent: {intent}")

    if intent == "play":
        play_youtube(query)
    else:
        print("❌ Unknown media command")


# =========================
# 🧪 TEST LOOP
# =========================
if __name__ == "__main__":
    while True:
        q = input("\n💬 Media Command: ")
        Execute_Media(q)