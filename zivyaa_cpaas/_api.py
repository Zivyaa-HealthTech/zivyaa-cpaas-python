# Written by sdks/generate.ts from the API’s own description. Do not edit.
from typing import Any, Dict, Iterator, Optional
from urllib.parse import quote


def _part(value: Any) -> str:
    return quote(str(value), safe="")


class _Resource:
    def __init__(self, ask, pages):
        self._ask, self._pages = ask, pages


class Email(_Resource):
    def send(self, body: Dict[str, Any], *, idempotency_key: Optional[str] = None) -> Dict[str, Any]:
        """Send one mail. Permission: `cpaas.email.send`."""
        return self._ask("POST", "/v1/email/send", body=body, once=True, idempotency_key=idempotency_key)

    def send_batch(self, body: Dict[str, Any], *, idempotency_key: Optional[str] = None) -> Dict[str, Any]:
        """Send up to 500 mails. Each mail stands alone: one that is refused stops no other. The answers come in the order of the mails. Repeat the request with the same Idempotency-Key to try again only those that were refused. Permission: `cpaas.email.send`."""
        return self._ask("POST", "/v1/email/batch", body=body, once=True, idempotency_key=idempotency_key)

    def cancel(self, id: str) -> Dict[str, Any]:
        """Take back a scheduled mail. Only before its `send_at`. To change the time, cancel it and send it again. Permission: `cpaas.email.send`."""
        return self._ask("POST", f"/v1/email/{_part(id)}/cancel")


class Messages(_Resource):
    def list(self, query: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """The mail this key’s sub-account sent. The last 45 days, or as far back as your company’s log goes, newest first. A live key sees live mail, a test key test mail. Needs the logs permission. Permission: `cpaas.logs.read`."""
        return self._ask("GET", "/v1/messages", query=query)

    def each(self, query: Optional[Dict[str, Any]] = None) -> Iterator[Dict[str, Any]]:
        """The same, one by one through every page."""
        return self._pages("GET", "/v1/messages", query, "id")

    def get(self, id: str) -> Dict[str, Any]:
        """One mail, with each step of its journey. Permission: `cpaas.logs.read`."""
        return self._ask("GET", f"/v1/messages/{_part(id)}")


class Usage(_Resource):
    def get(self, query: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """The counts of each day. The days are India’s. A test key’s mail is not counted. Needs the logs permission. Permission: `cpaas.logs.read`."""
        return self._ask("GET", "/v1/usage", query=query)


class Suppressions(_Resource):
    def list(self, query: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """The do-not-mail list. What stops this sub-account’s mail: its own list, and what covers the whole company. Needs the do-not-mail permission. Permission: `cpaas.suppressions.manage`."""
        return self._ask("GET", "/v1/suppressions", query=query)

    def each(self, query: Optional[Dict[str, Any]] = None) -> Iterator[Dict[str, Any]]:
        """The same, one by one through every page."""
        return self._pages("GET", "/v1/suppressions", query, "id")

    def add(self, body: Dict[str, Any]) -> Dict[str, Any]:
        """Put up to 500 addresses on it. All or none: one that is not an address refuses the request. With a test key it is checked and nothing changes. Permission: `cpaas.suppressions.manage`."""
        return self._ask("POST", "/v1/suppressions", body=body)

    def remove(self, address: str, query: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Take an address off it. The entry of this sub-account for the stream named. A person who reported your mail as spam cannot be taken off. Permission: `cpaas.suppressions.manage`."""
        return self._ask("DELETE", f"/v1/suppressions/{_part(address)}", query=query)


class Webhooks(_Resource):
    def list(self) -> Dict[str, Any]:
        """The webhooks of this key’s sub-account. A live key’s hear of live mail, a test key’s of test mail. Needs the webhooks permission. Permission: `cpaas.webhooks.manage`."""
        return self._ask("GET", "/v1/webhooks/endpoints")

    def create(self, body: Dict[str, Any]) -> Dict[str, Any]:
        """Add a webhook. Each delivery is signed by the Standard Webhooks rules (standardwebhooks.com). Permission: `cpaas.webhooks.manage`."""
        return self._ask("POST", "/v1/webhooks/endpoints", body=body)

    def get(self, id: str) -> Dict[str, Any]:
        """One webhook. Permission: `cpaas.webhooks.manage`."""
        return self._ask("GET", f"/v1/webhooks/endpoints/{_part(id)}")

    def update(self, id: str, body: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Change it, or switch it off or on. Permission: `cpaas.webhooks.manage`."""
        return self._ask("PATCH", f"/v1/webhooks/endpoints/{_part(id)}", body=body or {})

    def remove(self, id: str) -> Dict[str, Any]:
        """Remove it. Permission: `cpaas.webhooks.manage`."""
        return self._ask("DELETE", f"/v1/webhooks/endpoints/{_part(id)}")

    def rotate_secret(self, id: str) -> Dict[str, Any]:
        """A new secret. The old one signs beside it for 24 hours. Permission: `cpaas.webhooks.manage`."""
        return self._ask("POST", f"/v1/webhooks/endpoints/{_part(id)}/secret")

    def test(self, id: str) -> Dict[str, Any]:
        """Send it a test event. Permission: `cpaas.webhooks.manage`."""
        return self._ask("POST", f"/v1/webhooks/endpoints/{_part(id)}/test")

    def list_deliveries(self, id: str, query: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """What was sent to it, and what it answered. Permission: `cpaas.webhooks.manage`."""
        return self._ask("GET", f"/v1/webhooks/endpoints/{_part(id)}/deliveries", query=query)

    def each_delivery(self, id: str, query: Optional[Dict[str, Any]] = None) -> Iterator[Dict[str, Any]]:
        """The same, one by one through every page."""
        return self._pages("GET", f"/v1/webhooks/endpoints/{_part(id)}/deliveries", query, "id")

    def recover(self, id: str, body: Dict[str, Any]) -> Dict[str, Any]:
        """Send again all that failed since a time. Permission: `cpaas.webhooks.manage`."""
        return self._ask("POST", f"/v1/webhooks/endpoints/{_part(id)}/recover", body=body)

    def resend_delivery(self, id: str) -> Dict[str, Any]:
        """Send one again. With the same `webhook-id`, so your app can tell it has had it. Permission: `cpaas.webhooks.manage`."""
        return self._ask("POST", f"/v1/webhooks/deliveries/{_part(id)}/resend")


class Subaccounts(_Resource):
    def list(self, query: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Your sub-accounts. By id, A first. Permission: `cpaas.subaccounts.manage`, of an account key."""
        return self._ask("GET", "/v1/subaccounts", query=query)

    def each(self, query: Optional[Dict[str, Any]] = None) -> Iterator[Dict[str, Any]]:
        """The same, one by one through every page."""
        return self._pages("GET", "/v1/subaccounts", query, "id")

    def create(self, body: Dict[str, Any]) -> Dict[str, Any]:
        """Make a sub-account. One for each shop, client or app that sends: its keys, counts, limits and do-not-mail list are its own, and one that is stopped stops no other. Give an `id` of your own: if you did not hear our answer and ask again, the second is refused with `conflict` and no other is made. Permission: `cpaas.subaccounts.manage`, of an account key."""
        return self._ask("POST", "/v1/subaccounts", body=body)

    def get(self, id: str) -> Dict[str, Any]:
        """One sub-account, with its sending health. `health` counts its last few days: how many mails bounced for good and how many people reported spam, and how each rate stands: `good`, `watch`, `high`, or `stop`, at which its sending is stopped. Permission: `cpaas.subaccounts.manage`, of an account key."""
        return self._ask("GET", f"/v1/subaccounts/{_part(id)}")

    def update(self, id: str, body: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Rename it, stop it or start it again. While stopped it accepts no new mail, and mail already waiting stays until it is started again. A sub-account paused by Zivyaa is not started from here. Permission: `cpaas.subaccounts.manage`, of an account key."""
        return self._ask("PATCH", f"/v1/subaccounts/{_part(id)}", body=body or {})


class Keys(_Resource):
    def list(self, id: str) -> Dict[str, Any]:
        """The keys of a sub-account. Never the keys themselves. Permission: `cpaas.keys.manage`, of an account key."""
        return self._ask("GET", f"/v1/subaccounts/{_part(id)}/keys")

    def create(self, id: str, body: Dict[str, Any]) -> Dict[str, Any]:
        """Make an API key for it. To change a key: make a new one, move your app to it, then revoke the old one. An account key is made only in the console. Permission: `cpaas.keys.manage`, of an account key."""
        return self._ask("POST", f"/v1/subaccounts/{_part(id)}/keys", body=body)

    def revoke(self, id: str, key: str) -> Dict[str, Any]:
        """Revoke a key. It stops working at once, for good. Permission: `cpaas.keys.manage`, of an account key."""
        return self._ask("DELETE", f"/v1/subaccounts/{_part(id)}/keys/{_part(key)}")


class Domains(_Resource):
    def list(self, query: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Your sending domains. By name, A first, each as it was when its DNS was last looked at. Permission: `cpaas.domains.manage`, of an account key."""
        return self._ask("GET", "/v1/email/domains", query=query)

    def each(self, query: Optional[Dict[str, Any]] = None) -> Iterator[Dict[str, Any]]:
        """The same, one by one through every page."""
        return self._pages("GET", "/v1/email/domains", query, "domain")

    def add(self, body: Dict[str, Any]) -> Dict[str, Any]:
        """Add a domain. The answer names the DNS records its owner must add. Mail can go from it as soon as it is `proven`; add every record, or much of the mail will land in spam. One you have already is answered as it is. A subdomain of a proven domain needs no proof of its own. Permission: `cpaas.domains.manage`, of an account key."""
        return self._ask("POST", "/v1/email/domains", body=body)

    def get(self, domain: str) -> Dict[str, Any]:
        """One domain, with its records. Permission: `cpaas.domains.manage`, of an account key."""
        return self._ask("GET", f"/v1/email/domains/{_part(domain)}")

    def remove(self, domain: str) -> Dict[str, Any]:
        """Remove a domain. Nothing can be sent from it any more. Refused while something else of yours stands on it. Permission: `cpaas.domains.manage`, of an account key."""
        return self._ask("DELETE", f"/v1/email/domains/{_part(domain)}")

    def verify(self, domain: str) -> Dict[str, Any]:
        """Look at its DNS now. DNS changes can take from a few minutes to 48 hours to show. We also look every night, and the `domain.verified` webhook tells you when all is there. Permission: `cpaas.domains.manage`, of an account key."""
        return self._ask("POST", f"/v1/email/domains/{_part(domain)}/verify")


class Templates(_Resource):
    def list(self) -> Dict[str, Any]:
        """Your templates. All of them, by name. Every sub-account can send them. Permission: `cpaas.templates.manage`, of an account key."""
        return self._ask("GET", "/v1/email/templates")

    def create(self, body: Dict[str, Any]) -> Dict[str, Any]:
        """Make a template. It is sent only after it is published. Permission: `cpaas.templates.manage`, of an account key."""
        return self._ask("POST", "/v1/email/templates", body=body)

    def get(self, id: str, query: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """One template, with its words. Permission: `cpaas.templates.manage`, of an account key."""
        return self._ask("GET", f"/v1/email/templates/{_part(id)}", query=query)

    def update(self, id: str, body: Dict[str, Any]) -> Dict[str, Any]:
        """Write new words. Give all the words: they take the place of those before. They are kept as a version that is not live until you publish it; what is live goes on being sent. Permission: `cpaas.templates.manage`, of an account key."""
        return self._ask("PUT", f"/v1/email/templates/{_part(id)}", body=body)

    def remove(self, id: str) -> Dict[str, Any]:
        """Remove a template. Mail that names it is refused from then on. Permission: `cpaas.templates.manage`, of an account key."""
        return self._ask("DELETE", f"/v1/email/templates/{_part(id)}")

    def publish(self, id: str, body: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Make a version live. The newest, or an older one again. Permission: `cpaas.templates.manage`, of an account key."""
        return self._ask("POST", f"/v1/email/templates/{_part(id)}/publish", body=body or {})


class Contacts(_Resource):
    def list(self, query: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Your contacts. Newest first. Permission: `cpaas.broadcasts.manage`, of an account key."""
        return self._ask("GET", "/v1/contacts", query=query)

    def each(self, query: Optional[Dict[str, Any]] = None) -> Iterator[Dict[str, Any]]:
        """The same, one by one through every page."""
        return self._pages("GET", "/v1/contacts", query, "id")

    def create(self, body: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Add a contact. With an address, a WhatsApp number, or both. They have agreed to nothing until you say so with `/consent`. An address or number that is there already is refused with `conflict`: change that contact. Permission: `cpaas.broadcasts.manage`, of an account key."""
        return self._ask("POST", "/v1/contacts", body=body or {})

    def get(self, id: str) -> Dict[str, Any]:
        """One contact, with every yes and no. Permission: `cpaas.broadcasts.manage`, of an account key."""
        return self._ask("GET", f"/v1/contacts/{_part(id)}")

    def update(self, id: str, body: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Change a contact. Give only what changes. An address or a number may be added where there is none; one there is never changed. Permission: `cpaas.broadcasts.manage`, of an account key."""
        return self._ask("PATCH", f"/v1/contacts/{_part(id)}", body=body or {})

    def remove(self, id: str) -> Dict[str, Any]:
        """Remove a contact. With what they agreed to. If they are on the do-not-mail list, they stay on it. Permission: `cpaas.broadcasts.manage`, of an account key."""
        return self._ask("DELETE", f"/v1/contacts/{_part(id)}")

    def set_consent(self, id: str, body: Dict[str, Any]) -> Dict[str, Any]:
        """Write down a yes or a no. For mail or for WhatsApp, apart. Every change is kept with its time and source. The unsubscribe link in a broadcast writes a no by itself; on WhatsApp, so do Meta’s own “stop offers” setting and your stop words. Permission: `cpaas.broadcasts.manage`, of an account key."""
        return self._ask("POST", f"/v1/contacts/{_part(id)}/consent", body=body)

    def list_fields(self) -> Dict[str, Any]:
        """Your own fields. Permission: `cpaas.broadcasts.manage`, of an account key."""
        return self._ask("GET", "/v1/contact-fields")

    def create_field(self, body: Dict[str, Any]) -> Dict[str, Any]:
        """Add a field. Permission: `cpaas.broadcasts.manage`, of an account key."""
        return self._ask("POST", "/v1/contact-fields", body=body)

    def remove_field(self, key: str) -> Dict[str, Any]:
        """Remove a field. With what it held for every contact. Permission: `cpaas.broadcasts.manage`, of an account key."""
        return self._ask("DELETE", f"/v1/contact-fields/{_part(key)}")


class Segments(_Resource):
    def list(self) -> Dict[str, Any]:
        """Your segments. Permission: `cpaas.broadcasts.manage`, of an account key."""
        return self._ask("GET", "/v1/segments")

    def create(self, body: Dict[str, Any]) -> Dict[str, Any]:
        """Make a segment. Permission: `cpaas.broadcasts.manage`, of an account key."""
        return self._ask("POST", "/v1/segments", body=body)

    def update(self, id: str, body: Dict[str, Any]) -> Dict[str, Any]:
        """Rename a segment. Permission: `cpaas.broadcasts.manage`, of an account key."""
        return self._ask("PATCH", f"/v1/segments/{_part(id)}", body=body)

    def remove(self, id: str) -> Dict[str, Any]:
        """Remove a segment. Its contacts stay. Refused with `conflict` while a scheduled broadcast is to go to it. Permission: `cpaas.broadcasts.manage`, of an account key."""
        return self._ask("DELETE", f"/v1/segments/{_part(id)}")

    def change_contacts(self, id: str, body: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Put contacts in, or take them out. Permission: `cpaas.broadcasts.manage`, of an account key."""
        return self._ask("POST", f"/v1/segments/{_part(id)}/contacts", body=body or {})


class Broadcasts(_Resource):
    def list(self, query: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Your broadcasts. Newest first. Permission: `cpaas.broadcasts.manage`, of an account key."""
        return self._ask("GET", "/v1/broadcasts", query=query)

    def each(self, query: Optional[Dict[str, Any]] = None) -> Iterator[Dict[str, Any]]:
        """The same, one by one through every page."""
        return self._pages("GET", "/v1/broadcasts", query, "id")

    def create(self, body: Dict[str, Any]) -> Dict[str, Any]:
        """Write a broadcast. A draft: nothing goes until you send it. `checks` says what is still missing. Permission: `cpaas.broadcasts.manage`, of an account key."""
        return self._ask("POST", "/v1/broadcasts", body=body)

    def get(self, id: str) -> Dict[str, Any]:
        """One broadcast, with its checks or its report. Permission: `cpaas.broadcasts.manage`, of an account key."""
        return self._ask("GET", f"/v1/broadcasts/{_part(id)}")

    def update(self, id: str, body: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Change a draft. Give only what changes; `fields` are given whole. Permission: `cpaas.broadcasts.manage`, of an account key."""
        return self._ask("PATCH", f"/v1/broadcasts/{_part(id)}", body=body or {})

    def remove(self, id: str) -> Dict[str, Any]:
        """Remove a draft. Permission: `cpaas.broadcasts.manage`, of an account key."""
        return self._ask("DELETE", f"/v1/broadcasts/{_part(id)}")

    def send(self, id: str, body: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Send it, now or at a time. Refused with `conflict`, saying why, when a check stops it. Each contact gets a mail of their own, once. If credit or the day's limit runs out on the way it waits, `waiting_reason` says for what, and goes on by itself; when nothing could go for 3 days it is ended. Permission: `cpaas.broadcasts.manage`, of an account key."""
        return self._ask("POST", f"/v1/broadcasts/{_part(id)}/send", body=body or {})

    def cancel(self, id: str) -> Dict[str, Any]:
        """Take it back, or stop it. A scheduled one is a draft again. One on its way stops: what has gone cannot be called back, and the rest are not sent it. Permission: `cpaas.broadcasts.manage`, of an account key."""
        return self._ask("POST", f"/v1/broadcasts/{_part(id)}/cancel")

    def list_recipients(self, id: str, query: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Whom it was for, and what became of each. Permission: `cpaas.broadcasts.manage`, of an account key."""
        return self._ask("GET", f"/v1/broadcasts/{_part(id)}/recipients", query=query)

    def each_recipients(self, id: str, query: Optional[Dict[str, Any]] = None) -> Iterator[Dict[str, Any]]:
        """The same, one by one through every page."""
        return self._pages("GET", f"/v1/broadcasts/{_part(id)}/recipients", query, "id")


class Verify(_Resource):
    def list_services(self) -> Dict[str, Any]:
        """Your services. All of them, by id. A service is how the codes of one app look and behave; every sub-account can send by it. Permission: `cpaas.verify.manage`, of an account key."""
        return self._ask("GET", "/v1/verify/services")

    def create_service(self, body: Dict[str, Any]) -> Dict[str, Any]:
        """Make a service. Permission: `cpaas.verify.manage`, of an account key."""
        return self._ask("POST", "/v1/verify/services", body=body)

    def get_service(self, id: str) -> Dict[str, Any]:
        """One service. Permission: `cpaas.verify.manage`, of an account key."""
        return self._ask("GET", f"/v1/verify/services/{_part(id)}")

    def update_service(self, id: str, body: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Change a service. Give only what changes. A code already sent keeps its length, its time and its tries. Permission: `cpaas.verify.manage`, of an account key."""
        return self._ask("PATCH", f"/v1/verify/services/{_part(id)}", body=body or {})

    def remove_service(self, id: str) -> Dict[str, Any]:
        """Remove a service. Codes it has sent can no longer be checked. Permission: `cpaas.verify.manage`, of an account key."""
        return self._ask("DELETE", f"/v1/verify/services/{_part(id)}")

    def send(self, id: str, body: Dict[str, Any]) -> Dict[str, Any]:
        """Send a code. Ask again and, while the last code can still be used, the same one is sent. At most 5 mails for one code, 30 seconds apart; after too many wrong codes the address waits until that code's time is over. On WhatsApp it goes as any WhatsApp message of yours does (`GET /v1/whatsapp/messages` shows it, with the code hidden). Each of these is refused with `limit_reached`, and Retry-After says how long to wait. No Idempotency-Key is needed. The code is never in our answer or in any log. A test key sends nothing: its code is always 424242 (the digits 42 repeated, as long as the service's codes are). Permission: `cpaas.verify.use`."""
        return self._ask("POST", f"/v1/verify/{_part(id)}/send", body=body)

    def check(self, id: str, body: Dict[str, Any]) -> Dict[str, Any]:
        """Check what the person typed. Let them in only when `valid` is true. A right code works once. When `status` is `denied`, too many wrong ones were tried. `not_found`: no code is waiting for this address, so ask for a new one. Permission: `cpaas.verify.use`."""
        return self._ask("POST", f"/v1/verify/{_part(id)}/check", body=body)


class Whatsapp(_Resource):
    def send(self, body: Dict[str, Any], *, idempotency_key: Optional[str] = None) -> Dict[str, Any]:
        """Send one WhatsApp message. From a connected number of this key’s sub-account. Text, files, Flows and call requests go only within 24 hours of the person’s last message to that number (Meta’s customer service window); at any time, an approved template. The answer is at once: the message waits its turn to go to Meta, and webhooks or GET say what became of it. A live message costs one message of WhatsApp credit, held now, taken once Meta says it was delivered, given back if it fails; without enough the answer is `402`. Needs the WhatsApp permission. Permission: `cpaas.whatsapp.send`."""
        return self._ask("POST", "/v1/whatsapp/messages", body=body, once=True, idempotency_key=idempotency_key)

    def list(self, query: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """The WhatsApp messages of this key’s sub-account. Sent and received, newest first. A live key sees live ones, a test key test ones. Needs the logs permission. Permission: `cpaas.logs.read`."""
        return self._ask("GET", "/v1/whatsapp/messages", query=query)

    def each(self, query: Optional[Dict[str, Any]] = None) -> Iterator[Dict[str, Any]]:
        """The same, one by one through every page."""
        return self._pages("GET", "/v1/whatsapp/messages", query, "id")

    def get(self, id: str) -> Dict[str, Any]:
        """One WhatsApp message, with each step of its journey. Permission: `cpaas.logs.read`."""
        return self._ask("GET", f"/v1/whatsapp/messages/{_part(id)}")

    def get_media(self, id: str) -> Dict[str, Any]:
        """The file of a message that came in. A link that works for five minutes. Permission: `cpaas.logs.read`."""
        return self._ask("GET", f"/v1/whatsapp/messages/{_part(id)}/media")

    def show_typing(self, id: str) -> Dict[str, Any]:
        """Show the person "typing…" while you write the answer. On a message the person sent, while the chat’s 24-hour window is open: Meta marks it read (blue ticks) and shows "typing…" for 25 seconds, or until your answer goes. Ask again while you still write. Not a message: nothing is kept or charged. A test key’s is checked and goes nowhere. Needs the WhatsApp permission. Permission: `cpaas.whatsapp.send`."""
        return self._ask("POST", f"/v1/whatsapp/messages/{_part(id)}/typing")

    def list_numbers(self, query: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Your WhatsApp numbers, as Meta rates them. The connected numbers this key may send from, each with Meta’s quality rating (`quality`: GREEN, YELLOW, RED; NA until rated) and Meta’s status of it, read from Meta every hour, and the messaging limit of its WhatsApp account — how many different people it may start chats with in 24 hours (`per_day`; -1: no limit) — with what Meta has restricted. Changes come by the `whatsapp.number.*` and `whatsapp.account.*` webhooks. Needs the logs permission. Permission: `cpaas.logs.read`."""
        return self._ask("GET", "/v1/whatsapp/numbers", query=query)

    def list_templates(self, query: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """The WhatsApp templates you may send. Those of the WhatsApp accounts of this key’s numbers, by name — all of them (Meta allows 250 an account). `fill` says what a send must give for each. Meta’s changes come by the `whatsapp.template.*` webhooks. Needs the logs permission. Permission: `cpaas.logs.read`."""
        return self._ask("GET", "/v1/whatsapp/templates", query=query)

    def get_template(self, id: str) -> Dict[str, Any]:
        """One WhatsApp template. Permission: `cpaas.logs.read`."""
        return self._ask("GET", f"/v1/whatsapp/templates/{_part(id)}")

    def template_analytics(self, id: str, query: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """A WhatsApp template’s days: sent, delivered, read, clicks, cost. As Meta counts them (UTC days), copied every night and kept 400 days. Meta counts reads and clicks for 7 days after a message, so the last week still moves. Empty until your company turns template analytics on for the WhatsApp account in the console (Templates). `cost` is in `currency`, the WhatsApp account’s. Needs the logs permission. Permission: `cpaas.logs.read`."""
        return self._ask("GET", f"/v1/whatsapp/templates/{_part(id)}/analytics", query=query)

    def list_flows(self, query: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Your WhatsApp Flows. The Flows of the WhatsApp accounts of this key’s numbers, by name. Only a PUBLISHED one is sent (type `flow`, or a template’s Flow button). Made, changed and published in the CPaaS console (WhatsApp → Flows); Meta’s changes come by the `whatsapp.flow.*` webhooks. Needs the logs permission. Permission: `cpaas.logs.read`."""
        return self._ask("GET", "/v1/whatsapp/flows", query=query)

    def get_flow(self, id: str) -> Dict[str, Any]:
        """One WhatsApp Flow. Permission: `cpaas.logs.read`."""
        return self._ask("GET", f"/v1/whatsapp/flows/{_part(id)}")

    def list_orders(self, query: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """The orders your WhatsApp numbers sent. Each order sent (type `order`, or a template with a Review and Pay button), newest first, with its status and its payment as last known. The money goes from the person to your own payment gateway account, never through Zivyaa. A test key keeps no orders. Needs the logs permission. Permission: `cpaas.logs.read`."""
        return self._ask("GET", "/v1/whatsapp/orders", query=query)

    def each_orders(self, query: Optional[Dict[str, Any]] = None) -> Iterator[Dict[str, Any]]:
        """The same, one by one through every page."""
        return self._pages("GET", "/v1/whatsapp/orders", query, "id")

    def get_order(self, id: str) -> Dict[str, Any]:
        """One WhatsApp order, its payment asked of Meta. By its `id` or your `reference_id`. An order paid through a payment configuration has its payment asked of Meta’s lookup as well (Meta: never trust the webhook alone). An order paid by your UPI link: your gateway tells you the payment; WhatsApp does not. Needs the logs permission. Permission: `cpaas.logs.read`."""
        return self._ask("GET", f"/v1/whatsapp/orders/{_part(id)}")

    def move_order(self, id: str, body: Dict[str, Any]) -> Dict[str, Any]:
        """Move a WhatsApp order: processing, shipped, completed, canceled. Meta’s order status message: the person sees it on the order in WhatsApp. From pending to any; completed and canceled are its end; a paid order is refunded, not canceled. Needs the WhatsApp permission. Permission: `cpaas.whatsapp.send`."""
        return self._ask("POST", f"/v1/whatsapp/orders/{_part(id)}/status", body=body)

    def list_payment_configurations(self, query: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Your WhatsApp payment configurations. Your payment gateway accounts linked to the WhatsApp accounts of this key’s numbers (Meta’s payment configurations), by name — what `order.payment.configuration` names. Linked in the CPaaS console (WhatsApp → Payments); Meta’s changes come by `whatsapp.payment_configuration.updated`. Needs the logs permission. Permission: `cpaas.logs.read`."""
        return self._ask("GET", "/v1/whatsapp/payment-configurations", query=query)

    def list_catalogs(self, query: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Your WhatsApp catalogues. The catalogues connected to the WhatsApp accounts of this key’s numbers, by Meta’s id — what `product.catalog_id` and `product_list.catalog_id` name. The products themselves are in your catalogue at Meta (Commerce Manager). Added in the CPaaS console (WhatsApp → Catalogue). Needs the logs permission. Permission: `cpaas.logs.read`."""
        return self._ask("GET", "/v1/whatsapp/catalogs", query=query)

    def list_carts(self, query: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """The carts people sent from your catalogue. Each cart a person sent from your catalogue on WhatsApp (Meta’s `order` message), newest first; each also comes by `whatsapp.cart.received`. Answer one with an order to pay for (type `order`). Needs the logs permission. Permission: `cpaas.logs.read`."""
        return self._ask("GET", "/v1/whatsapp/carts", query=query)

    def each_carts(self, query: Optional[Dict[str, Any]] = None) -> Iterator[Dict[str, Any]]:
        """The same, one by one through every page."""
        return self._pages("GET", "/v1/whatsapp/carts", query, "id")

    def costs(self, query: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """What Meta counted and charged for your WhatsApp accounts, by day. Meta’s pricing analytics for the WhatsApp accounts of the key’s sub-account, copied every night and kept 400 days: messages and `cost` by UTC day, country, pricing category (marketing, utility, authentication, service …) and type (`regular` is charged; `free_customer_service`, `free_entry_point` are not). `cost` is Meta’s approximate figure in `currency`, the WhatsApp account’s; null for an account on a Solution Partner’s credit line, for which Meta gives none. Days after `settled_through` may still move. Needs the logs permission. Permission: `cpaas.logs.read`."""
        return self._ask("GET", "/v1/whatsapp/costs", query=query)


RESOURCES = {"email": Email, "messages": Messages, "usage": Usage, "suppressions": Suppressions, "webhooks": Webhooks, "subaccounts": Subaccounts, "keys": Keys, "domains": Domains, "templates": Templates, "contacts": Contacts, "segments": Segments, "broadcasts": Broadcasts, "verify": Verify, "whatsapp": Whatsapp}
