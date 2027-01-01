"""What is the same for every request: the key, the wait, asking again, refusals, webhooks. No other package is needed."""
import base64
import hashlib
import hmac
import json
import os
import random
import re
import time
import urllib.error
import urllib.request
import uuid
from datetime import datetime
from typing import Any, Dict, Iterator, List, Mapping, Optional, Union
from urllib.parse import urlencode

from ._api import RESOURCES, Broadcasts, Contacts, Domains, Email, Keys, Messages, Segments, Subaccounts, Suppressions, Templates, Usage, Verify, Webhooks, Whatsapp

VERSION = "0.1.1"
# A longer wait than this is yours to decide on: the refusal is given to you, with retry_after.
LONGEST_WAIT = 60


class ZivyaaError(Exception):
    """The API refused, or could not be reached (status 0). `code` is for your program, `detail` for a person."""

    def __init__(self, code: str, detail: str, status: int = 0, errors: Optional[List[Dict[str, str]]] = None, retry_after: Optional[int] = None, request_id: Optional[str] = None):
        super().__init__(f"{code}: {detail}")
        self.code, self.detail, self.status, self.errors, self.retry_after, self.request_id = code, detail, status, errors or [], retry_after, request_id


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    """The API never sends anyone elsewhere; a key is not carried to where a redirect points."""

    def redirect_request(self, *_: Any) -> None:
        return None


def _word(value: Any) -> str:
    return "true" if value is True else "false" if value is False else value.isoformat() if isinstance(value, datetime) else str(value)


class Zivyaa:
    """zivyaa = Zivyaa("zc_live_…"), or with ZIVYAA_KEY in the environment."""

    email: Email
    messages: Messages
    usage: Usage
    contacts: Contacts
    segments: Segments
    broadcasts: Broadcasts
    suppressions: Suppressions
    webhooks: Webhooks
    subaccounts: Subaccounts
    keys: Keys
    domains: Domains
    templates: Templates
    verify: Verify
    whatsapp: Whatsapp

    def __init__(self, key: Optional[str] = None, *, base_url: str = "https://cpaas-api.zivyaa.in", timeout: float = 30, retries: int = 2):
        key = key or os.environ.get("ZIVYAA_KEY")
        if not key:
            raise ValueError("Give your API key: Zivyaa(key), or ZIVYAA_KEY in the environment.")
        self._key, self._base, self._timeout, self._retries = key, base_url.rstrip("/"), timeout, retries
        self._open = urllib.request.build_opener(_NoRedirect).open
        for name, resource in RESOURCES.items():
            setattr(self, name, resource(self._ask, self._pages))

    def _once(self, request: urllib.request.Request) -> Any:
        try:
            with self._open(request, timeout=self._timeout) as answer:
                status, headers, text = answer.status, answer.headers, answer.read()
        except urllib.error.HTTPError as refused:
            with refused:
                status, headers, text = refused.code, refused.headers, refused.read()
        try:
            data = json.loads(text)
        except ValueError:  # not ours: a proxy on the way
            data = None
        if 200 <= status < 300 and data is not None:
            return data
        said = data if isinstance(data, dict) else {}
        wait = headers.get("Retry-After") or ""
        raise ZivyaaError(said.get("code", f"http_{status}"), said.get("detail", "The answer was not from the API."), status, said.get("errors"), int(wait) if re.fullmatch(r"[0-9]+", wait) else None, headers.get("X-Request-Id"))

    def _ask(self, method: str, path: str, body: Optional[Dict[str, Any]] = None, query: Optional[Dict[str, Any]] = None, once: bool = False, idempotency_key: Optional[str] = None) -> Any:
        asked = urlencode([(k, _word(v)) for k, v in (query or {}).items() if v is not None])
        headers = {"Authorization": f"Bearer {self._key}", "Accept": "application/json", "User-Agent": f"zivyaa-python/{VERSION}"}
        if body is not None:
            headers["Content-Type"] = "application/json"
        if once:  # the same name on every try, so that what was accepted is never sent twice
            headers["Idempotency-Key"] = idempotency_key or str(uuid.uuid4())
        safe, data = method == "GET" or once, None if body is None else json.dumps(body, default=_word).encode()
        tried = 0
        while True:
            try:
                return self._once(urllib.request.Request(self._base + path + (f"?{asked}" if asked else ""), data, headers, method=method))
            except ZivyaaError as e:
                refused = e
            except OSError as e:  # no line, or no answer in time
                refused = ZivyaaError("no_answer", "The API could not be reached, or did not answer in time.")
                refused.__cause__ = e
            again = refused.status == 429 or (refused.status == 503 and refused.retry_after is not None) or (safe and (refused.status == 0 or refused.status >= 500 or refused.code == "request_in_progress"))
            if not again or tried >= self._retries or (refused.retry_after or 0) > LONGEST_WAIT:
                raise refused
            time.sleep(refused.retry_after if refused.retry_after is not None else 0.5 * 2**tried * (0.5 + random.random() / 2))
            tried += 1

    def _pages(self, method: str, path: str, query: Optional[Dict[str, Any]], cursor: str) -> Iterator[Dict[str, Any]]:
        query = dict(query or {})
        while True:
            page = self._ask(method, path, query=query)
            yield from page["data"]
            if not page["has_more"] or not page["data"]:
                return
            query["after"] = page["data"][-1][cursor]


def webhook_event(body: Union[bytes, str], headers: Mapping[str, str], secret: str) -> Dict[str, Any]:
    """The event in a webhook call, once it is shown to be ours. `body` is the request's body exactly as it came, before any JSON
    parsing. Raises ZivyaaError with the code `bad_signature` for anything else."""
    raw = body.encode() if isinstance(body, str) else body
    h = {k.lower(): v for k, v in headers.items()}
    at = h.get("webhook-timestamp", "")
    key = base64.b64decode(secret[6:] if secret.startswith("whsec_") else secret)
    right = "v1," + base64.b64encode(hmac.new(key, f"{h.get('webhook-id', '')}.{at}.".encode() + raw, hashlib.sha256).digest()).decode()
    ours = any(hmac.compare_digest(one.encode(), right.encode()) for one in h.get("webhook-signature", "").split(" "))
    # Older than five minutes: a call someone recorded and sends again.
    if not ours or not re.fullmatch(r"[0-9]+", at) or abs(time.time() - int(at)) > 300:
        raise ZivyaaError("bad_signature", "This call was not signed by Zivyaa with this secret, or is too old.")
    return json.loads(raw)
