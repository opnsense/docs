#!/usr/bin/env python3
"""
    Copyright (c) 2026 Deciso B.V.
    All rights reserved.

    Redistribution and use in source and binary forms, with or without
    modification, are permitted provided that the following conditions are met:

    1. Redistributions of source code must retain the above copyright notice,
     this list of conditions and the following disclaimer.

    2. Redistributions in binary form must reproduce the above copyright
     notice, this list of conditions and the following disclaimer in the
     documentation and/or other materials provided with the distribution.

    THIS SOFTWARE IS PROVIDED ``AS IS'' AND ANY EXPRESS OR IMPLIED WARRANTIES,
    INCLUDING, BUT NOT LIMITED TO, THE IMPLIED WARRANTIES OF MERCHANTABILITY
    AND FITNESS FOR A PARTICULAR PURPOSE ARE DISCLAIMED. IN NO EVENT SHALL THE
    AUTHOR BE LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY,
    OR CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF
    SUBSTITUTE GOODS OR SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS
    INTERRUPTION) HOWEVER CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN
    CONTRACT, STRICT LIABILITY, OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE)
    ARISING IN ANY WAY OUT OF THE USE OF THIS SOFTWARE, EVEN IF ADVISED OF THE
    POSSIBILITY OF SUCH DAMAGE.
"""

from concurrent.futures import ThreadPoolExecutor
from http.client import HTTPException
from ipaddress import ip_address
from pathlib import Path
import re
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

# relative to the script directory
SKIPPED_PATHS = [
    'source/releases',         # historical release notes naturally contain outdated links
    'source/development/api',  # generated API references
]

# excludes subdomains
EXCLUDED_HOSTNAMES = [
    'example.com',
    'internal',
    'local',
]

# exact URLs without fragments
EXCLUDED_URLS = [
    'https://github.com/USER_NAME/REPOSITORY_NAME/settings/keys/new',
    'https://www.paypal.com/cgi-bin/webscr',  # HTML form POST target.
]


def extract_urls(line):
    brackets = {')': '(', ']': '[', '}': '{'}
    for url in re.findall(r"https?://[^\s<>`\"']+", line):
        url = url.rstrip('.,;')
        while url and url[-1] in brackets:
            if url.count(url[-1]) <= url.count(brackets[url[-1]]):
                break
            url = url[:-1]
        yield url.split('#', 1)[0]


def check_link(link):
    url, locations = link
    if url in EXCLUDED_URLS:
        return
    try:
        host = (urlsplit(url).hostname or '').rstrip('.')
        if any(host == excluded or host.endswith('.' + excluded) for excluded in EXCLUDED_HOSTNAMES):
            return
        try:
            address = ip_address(host)
        except ValueError:
            if '.' not in host:
                return  # Skip single-label hostnames and placeholders.
        else:
            if address.is_private or address.is_loopback or address.is_link_local:
                return  # Skip internal IPs.
        # Some sites return API errors for Python's default User-Agent.
        request = Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urlopen(request, timeout=10):
            pass
    except HTTPError as error:
        if error.code == 404:
            for location in locations:
                print(f'{location}: 404: {url}', flush=True)
    except (URLError, OSError, ValueError, HTTPException) as error:
        for location in locations:
            print(f'{location}: UNREACHABLE: {url} ({error})', flush=True)


root = Path(__file__).resolve().parent
source = root / 'source'
links = {}

for path in sorted(source.rglob('*.rst')):
    if any(root / skipped in path.parents for skipped in SKIPPED_PATHS):
        continue
    for number, line in enumerate(path.read_text(encoding='utf-8').splitlines(), 1):
        for url in extract_urls(line):
            links.setdefault(url, []).append(f'{path}:{number}')

with ThreadPoolExecutor(max_workers=8) as pool:
    list(pool.map(check_link, links.items()))
