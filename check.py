"""Asks the legislation site for a few pages the way the real job does, with no key.

Expected: 200 for the XML, and the API's own 401, which shows the request got through.
"""

import sys
import time
import urllib.error
import urllib.request

SITE = "https://www.legislation.govt.nz/"
API = "https://api.legislation.govt.nz/v0/works/?per_page=1"
XML = SITE + "act/public/1977/61/en/2026-06-06.xml"


def ask(url):
    request = urllib.request.Request(url, headers={"User-Agent": "nzleg/0.1"})
    try:
        with urllib.request.urlopen(request, timeout=60) as reply:
            return reply.status, reply.headers, reply.read()
    except urllib.error.HTTPError as error:
        return error.code, error.headers, error.read()


good = True
for name, url, status, sign in (
    [("API", API, 401, b"API key is required")] * 3 + [("XML", XML, 200, b"<act")] * 20
):
    try:
        got, headers, body = ask(url)
    except OSError as error:
        got, headers, body = repr(error), {}, b""
    passed = got == status and sign in body
    good &= passed
    print(
        "ok  " if passed else "FAIL", name, got, len(body), "bytes",
        "waf:", headers.get("x-amzn-waf-action"), "edge:", headers.get("x-amz-cf-pop"),
        "" if passed else body[:200],
        flush=True,
    )
    time.sleep(0.2)
sys.exit(not good)
