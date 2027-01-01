# Example content for an invented web shop. Copy this file, keep the names in capitals, replace everything else.
# Text fields take HTML (<code>, <a>); TITLE and item titles are plain text. Item numbers never change once the owner has seen them.
# box, line, txt and fig come from build.py.

TITLE = "Checkout audit"
HEADLINE = "Checkout is quick. The receipt holds it up"
LEDE = "Half of the wait at checkout is an email the shopper does not need to wait for. The audit also found two copies of the refund rule that no longer agree, so some shoppers are refused a refund they are owed."
STAMP = "Audit of the shop's checkout, 1 March 2030, at commit <code>abc1234</code>. No code, settings or tickets were changed."
FACTS = [
    ("1.8 s", "median checkout, 2,140 orders over seven days."),
    ("0.9 s", "of that is spent sending the receipt."),
]
# (question, answer, item numbers)
QUESTIONS = [
    ("Why is checkout slow?", "It waits for the receipt email. Payment itself takes 0.6 s.", [1]),
    ("Is the refund code safe to change?", "Not yet. The rule exists twice and the copies differ.", [2]),
]

xs = (0, 250, 500, 750)
b = txt(0, 20, "Today", "lane")
for x, (lines, cls) in zip(xs, [(["order placed"], "bx"), (["payment taken", "0.6 s"], "bx"), (["receipt sent", "0.9 s"], "bxb"), (["shopper sees", "the order number"], "bx")]):
    b += box(x, 34, 206, 56, lines, cls)
for x in xs[:-1]:
    b += line(x + 206, 62, x + 246, 62, bad=x == 500)
b += txt(0, 128, "After", "lane")
for x, (lines, cls) in zip(xs, [(["order placed"], "bx"), (["payment taken", "0.6 s"], "bx"), (["shopper sees", "the order number"], "bxn"), (["receipt sent", "from the job queue"], "bx")]):
    b += box(x, 142, 206, 56, lines, cls)
for x in xs[:-1]:
    b += line(x + 206, 170, x + 246, 170)
receipt = fig("receipt", 960, 208, "Today the shopper waits for the receipt email before seeing the order number. After the change the receipt is sent from the job queue.", b,
              "The receipt moves behind the answer. Nothing else changes order.")

ITEMS = [
    {"n": 1, "title": "Send the receipt after answering the shopper", "rank": "Do first", "size": "S", "gain": "0.9 s per order",
     "why": "The shopper waits for the mail server. When it is down, a paid order shows an error.",
     "figure": receipt,
     "change": ["Put the receipt on the job queue the shop already uses.", "Keep the retry the mail client has today."],
     "proof": "Measured in production logs. The error is reproduced with the mail server stopped. Not tested with the queue full."},
    {"n": 2, "title": "Keep one refund rule", "rank": "Your choice", "size": "M", "gain": "one place to edit, one bug fixed",
     "why": "The shop and the admin tool each hold the refund rule. The shop refuses on day 30, the admin tool on day 31.",
     "change": ["Keep the version in <code>orders/refund.py</code> and call it from both.", "Decide which day is right. Day 31 costs a few more refunds."],
     "proof": "Read in both files. No test covers the last day."},
]
ORDER = ["Item 1 can start now.", "Item 2 waits for your answer on the last day."]
GOOD = ["Payment retries cannot charge twice: the key is stored first."]
REJECTED = ["Caching the basket: it takes 4 ms to load."]
NOT_CHECKED = ["The mobile app's own checkout screen."]
