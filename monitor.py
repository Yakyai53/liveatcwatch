"""Email an alert when any LiveATC feed has more than THRESHOLD listeners."""
import json, os, re, smtplib, sys, urllib.request
from email.message import EmailMessage

URL = os.environ.get("LIVEATC_URL", "https://www.liveatc.net/topfeeds.php")
THRESHOLD = int(os.environ.get("THRESHOLD", "40"))
STATE = "state.json"

def fetch():
    req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0 (personal listener-count check)"})
    return urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "replace")

def parse(html):
    html = re.sub(r"(?is)<(script|style).*?</\1>", " ", html)
    text = re.sub(r"<[^>]+>", "\n", html)
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    feeds, last = {}, None
    for l in lines:
        m = re.search(r"Listeners:?\s*(\d+)", l, re.I)
        if m and last:
            feeds[last] = int(m.group(1))
        elif not re.search(r"Listeners|Feed Status|METAR|Webcam|FlightAware", l, re.I):
            last = l
    return feeds

def send(hot):
    body = "Feeds over %d listeners:\n\n" % THRESHOLD + "\n".join(f"{n}: {c}" for n, c in hot.items())
    msg = EmailMessage()
    msg["Subject"] = f"LiveATC: {len(hot)} feed(s) over {THRESHOLD} listeners"
    msg["From"] = os.environ["SMTP_USER"]
    msg["To"] = os.environ["EMAIL_TO"]
    msg.set_content(body)
    with smtplib.SMTP_SSL(os.environ.get("SMTP_HOST", "smtp.gmail.com"), 465) as s:
        s.login(os.environ["SMTP_USER"], os.environ["SMTP_PASS"])
        s.send_message(msg)

def main():
    feeds = parse(fetch())
    if not feeds:
        sys.exit("No feeds parsed - page layout may have changed.")
    hot = {n: c for n, c in feeds.items() if c > THRESHOLD}
    try:
        prev = set(json.load(open(STATE)))
    except Exception:
        prev = set()
    new = {n: c for n, c in hot.items() if n not in prev}  # only alert on newly-crossing feeds
    print(f"parsed {len(feeds)} feeds, {len(hot)} over threshold, {len(new)} new")
    if new:
        send(new)
    json.dump(sorted(hot), open(STATE, "w"))

main()
