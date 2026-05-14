import praw
import time
from datetime import datetime

# ----------------------------
# CONFIGURATION
# ----------------------------

REDDIT_CLIENT_ID = "YOUR_CLIENT_ID"
REDDIT_CLIENT_SECRET = "YOUR_CLIENT_SECRET"
REDDIT_USER_AGENT = "MindsAI_Tracker/1.0 by YOUR_USERNAME"

SUBREDDITS = [
    "SEO",
    "BigSEO",
    "digital_marketing",
    "marketing",
    "PPC",
    "content_marketing",
    "growthhacking",
    "startups",
]

KEYWORDS = [
    # ICP / Audience research
    "ICP",
    "ideal customer profile",
    "customer persona",
    "buyer persona",
    "audience research",
    "target audience",
    "synthetic audience",
    "audience segmentation",
    "customer segmentation",
    "user research",
    "market research",
    "audience insights",
    "customer insights",
    "who is your customer",
    "define your audience",
    "niche down",

    # Messaging / validation
    "message testing",
    "validate messaging",
    "messaging strategy",
    "value proposition",
    "campaign testing",
    "ad copy testing",
    "copy testing",
    "positioning",
    "brand positioning",
    "go to market",
    "gtm strategy",
    "product market fit",
    "PMF",
    "resonating with",
    "does this resonate",

    # Pain point language
    "struggling with",
    "how do you know if",
    "best way to research",
    "how do you find your",
    "how do you identify",
    "how do you validate",
    "how do I know my",
    "not sure who",
    "hard to reach",
    "wasted ad spend",
    "low conversion",
    "low CTR",
    "ads not converting",
    "content not converting",
    "not getting leads",
    "traffic but no conversions",
    "high bounce rate",

    # SEO / content marketing
    "content strategy",
    "SEO content",
    "content marketing",
    "organic growth",
    "keyword research",
    "search intent",
    "topical authority",
    "content gap",
    "pillar content",
    "link building",
    "on page SEO",
    "technical SEO",
    "content calendar",
    "editorial calendar",
    "blog strategy",

    # Performance marketing / paid
    "paid social",
    "paid search",
    "Google Ads",
    "Meta Ads",
    "Facebook Ads",
    "LinkedIn Ads",
    "CPL",
    "CPA",
    "ROAS",
    "cost per acquisition",
    "demand generation",
    "demand gen",
    "lead generation",
    "lead gen",
    "top of funnel",
    "TOFU",
    "funnel optimization",

    # AI in marketing
    "AI for marketing",
    "AI marketing",
    "AI content",
    "AI copywriting",
    "AI SEO",
    "AI agents",
    "marketing automation",
    "personalization at scale",
    "AI tools for marketers",
    "using AI for",

    # General growth
    "growth strategy",
    "growth hacking",
    "B2B marketing",
    "SaaS marketing",
    "startup marketing",
    "early stage marketing",
    "scrappy marketing",
    "marketing on a budget",
    "marketing without a big team",
]

CHECK_INTERVAL_SECONDS = 300  # Check every 5 minutes


# ----------------------------
# SETUP
# ----------------------------

reddit = praw.Reddit(
    client_id=REDDIT_CLIENT_ID,
    client_secret=REDDIT_CLIENT_SECRET,
    user_agent=REDDIT_USER_AGENT,
)

subreddit_string = "+".join(SUBREDDITS)
subreddit = reddit.subreddit(subreddit_string)

seen_ids = set()


# ----------------------------
# HELPERS
# ----------------------------

def matches_keywords(text):
    text_lower = text.lower()
    return [kw for kw in KEYWORDS if kw.lower() in text_lower]

def log_hit(item_type, item):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    if item_type == "post":
        title = item.title
        body = item.selftext[:200] + "..." if len(item.selftext) > 200 else item.selftext
        url = f"https://reddit.com{item.permalink}"
        matched = matches_keywords(title + " " + item.selftext)
        print(f"\n[{timestamp}] NEW POST HIT")
        print(f"  Subreddit : r/{item.subreddit.display_name}")
        print(f"  Title     : {title}")
        print(f"  Preview   : {body}")
        print(f"  Keywords  : {', '.join(matched)}")
        print(f"  URL       : {url}")
        print(f"  Upvotes   : {item.score}")

    elif item_type == "comment":
        body = item.body[:300] + "..." if len(item.body) > 300 else item.body
        url = f"https://reddit.com{item.permalink}"
        matched = matches_keywords(item.body)
        print(f"\n[{timestamp}] NEW COMMENT HIT")
        print(f"  Subreddit : r/{item.subreddit.display_name}")
        print(f"  Preview   : {body}")
        print(f"  Keywords  : {', '.join(matched)}")
        print(f"  URL       : {url}")

    # Append to log file
    with open("hits_log.txt", "a") as f:
        f.write(f"[{timestamp}] {item_type.upper()} | r/{item.subreddit.display_name} | {url}\n")
        f.write(f"  Keywords matched: {', '.join(matched)}\n\n")


# ----------------------------
# MAIN LOOP
# ----------------------------

def run_tracker():
    print(f"Tracking {len(SUBREDDITS)} subreddits for {len(KEYWORDS)} keywords...")
    print(f"Subreddits: {', '.join(['r/' + s for s in SUBREDDITS])}")
    print(f"Checking every {CHECK_INTERVAL_SECONDS // 60} minutes.\n")

    while True:
        try:
            # Check new posts
            for post in subreddit.new(limit=50):
                if post.id in seen_ids:
                    continue
                seen_ids.add(post.id)
                combined_text = post.title + " " + post.selftext
                if matches_keywords(combined_text):
                    log_hit("post", post)

            # Check new comments
            for comment in subreddit.comments(limit=100):
                if comment.id in seen_ids:
                    continue
                seen_ids.add(comment.id)
                if matches_keywords(comment.body):
                    log_hit("comment", comment)

        except Exception as e:
            print(f"[ERROR] {e} — retrying in 60 seconds...")
            time.sleep(60)
            continue

        time.sleep(CHECK_INTERVAL_SECONDS)


if __name__ == "__main__":
    run_tracker()
