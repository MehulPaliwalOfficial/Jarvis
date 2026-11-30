import os

import requests
from dotenv import load_dotenv

load_dotenv()
NEWS_API_KEY = os.getenv("NEWS_API_KEY")

print("📰 Jarvis News Intelligence Ready (Advanced Mode)")


# =========================
# 🧠 MEMORY
# =========================
last_articles = []


# =========================
# 🧠 SUMMARIZER
# =========================
def summarize(text):
    if not text:
        return "No details available."
    return text.split(".")[0].strip()


# =========================
# 🌐 FETCH NEWS
# =========================
def fetch_news(query="latest"):
    if not NEWS_API_KEY:
        return []

    url = f"https://newsapi.org/v2/everything?q={query}&sortBy=publishedAt&language=en&apiKey={NEWS_API_KEY}"

    try:
        res = requests.get(url)
        data = res.json()

        if data.get("status") != "ok":
            return []

        return data.get("articles", [])[:5]

    except requests.RequestException:
        return []


# =========================
# 📍 LOCAL NEWS
# =========================
def get_local_news(location):
    query = f"{location} news"
    return get_news(query)


# =========================
# 🎯 NORMAL NEWS
# =========================
def get_news(query="latest"):
    global last_articles

    articles = fetch_news(query)

    if not articles:
        return [f"Sir, I could not find news on {query}."]

    last_articles = articles

    results = []

    for i, a in enumerate(articles, 1):
        title = a.get("title", "")
        desc = summarize(a.get("description", ""))
        source = a.get("source", {}).get("name", "Unknown source")

        results.append(f"{i}. {title}. {desc}. Source: {source}.")

    return results


# =========================
# 🧠 EXPLAIN NEWS
# =========================
def explain_news(index):
    if not last_articles:
        return "Sir, there is no news to explain yet."

    if index < 1 or index > len(last_articles):
        return "Sir, invalid news number."

    a = last_articles[index - 1]

    return f"Sir, here is a detailed explanation. {a.get('title')}. {a.get('description')}. {a.get('content') or ''}"


# =========================
# 🧠 OPINION MODE
# =========================
def opinion_news(index):
    if not last_articles:
        return "Sir, there is no news to analyze yet."

    if index < 1 or index > len(last_articles):
        return "Sir, invalid news number."

    a = last_articles[index - 1]

    title = a.get("title", "")
    
    # Simple intelligence layer (can upgrade later to GPT)
    opinion = f"This development could have significant impact depending on how it evolves. It may influence industry trends, public response, or future decisions related to the topic."

    return f"Sir, here is my analysis on this news. {title}. {opinion}"


# =========================
# 🎯 COMMAND HANDLER
# =========================
def handle_news(command):
    command = command.lower().strip()

    # 📍 LOCAL NEWS
    if "in" in command:
        location = command.split("in")[-1].strip()
        return get_local_news(location)

    # 🧠 EXPLAIN
    if "explain" in command:
        try:
            num = int(command.split()[-1])
            return [explain_news(num)]
        except:
            return ["Sir, please specify the news number."]

    # 🧠 OPINION
    if "opinion" in command or "think" in command:
        try:
            num = int(command.split()[-1])
            return [opinion_news(num)]
        except:
            return ["Sir, please specify the news number."]

    # 📰 NORMAL
    command = command.replace("news", "").replace("on", "").strip()

    if not command:
        command = "latest"

    return get_news(command)


# =========================
# 🧪 TEST MODE
# =========================
if __name__ == "__main__":
    while True:
        cmd = input("\n💬 Command: ")
        results = handle_news(cmd)

        for r in results:
            print("\n", r)