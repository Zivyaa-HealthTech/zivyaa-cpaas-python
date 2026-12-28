# Zivyaa CPaaS for Python

Email and WhatsApp from your own server. Python 3.9 or newer; no other package is needed.

```bash
pip install zivyaa-cpaas
```

## Send a mail

```python
import os
from zivyaa_cpaas import Zivyaa, ZivyaaError

zivyaa = Zivyaa(os.environ["ZIVYAA_KEY"])

try:
    mail = zivyaa.email.send({
        "from": "Meri Dukaan <bills@meridukaan.example>",
        "to": "asha@example.in",
        "subject": "Your bill 1042",
        "html": "<p>Thank you, Asha.</p>",
    }, idempotency_key="bill/1042")
except ZivyaaError as e:
    if e.code == "domain_not_proven":
        ...
    raise
```

An answer is the API's own JSON, as a dict. Every request and field: <https://cpaas.zivyaa.in/docs/api>.

## What it does for you

- **Never twice.** Each send carries an `Idempotency-Key`, the same on every try. Give your own (such as `bill/1042`) and even your app starting again does not send it twice.
- **Asks again** after 429 and 503 when the API says how long to wait, and after a lost line or a 5xx when that is safe (reading, and sending). Twice at most, and never after a wait of more than a minute.
- **Says what is wrong**: `ZivyaaError` has the `status`, the `code`, the `detail`, the `errors` by field, how long to wait and the request's id.

## Lists

```python
for mail in zivyaa.messages.each({"status": "bounced"}):
    print(mail["id"], mail["subject"])
```

`list` gives one page; `each` goes through all of them.

## Webhooks

```python
from zivyaa_cpaas import webhook_event

@app.post("/hooks/zivyaa")
def hook():
    event = webhook_event(request.get_data(), request.headers, os.environ["ZIVYAA_WEBHOOK_SECRET"])  # raises if it is not ours
    if event["type"] == "email.bounced":
        mark_bad(event["data"]["to"])
    return "", 204
```

Use the request's body exactly as it came, before any JSON parsing.
