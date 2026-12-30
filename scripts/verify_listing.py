#!/usr/bin/env python3
"""Standalone unauthenticated directory listing & indexability verifier (MIT).

Checks whether one or more public directory listing URLs:
  1. Are publicly reachable without cookies or login (detects login-wall redirects).
  2. Expose an anchor (<a href>) linking to a target domain in raw HTML.
  3. Carry any page-level noindex / none / nofollow directive in HTML meta tags
     or HTTP X-Robots-Tag headers.

Honest limits:
  - Verifies unauthenticated HTTP reachability and indexability signals only;
    NEVER confirms that Google or any search engine has indexed a URL.
  - Does not execute JavaScript (client-rendered links require a browser check).
  - Does not fetch or evaluate the host's robots.txt or rel="canonical".

Exit codes:
  0  Every checked URL is live (HTTP 200, target link found, not login-walled)
     and indexable (no global/googlebot noindex or none directive).
  1  Invalid CLI arguments or unreadable input file.
  2  One or more checked URLs failed reachability, link presence, or indexability.
"""
from __future__ import annotations

import argparse
import http.client
import json
import re
import socket
import sys
import urllib.error
import urllib.request
from dataclasses import asdict, dataclass, field
from html.parser import HTMLParser
from pathlib import Path
from typing import Iterable
from urllib.parse import parse_qs, urljoin, urlparse

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
)
MAX_BODY_BYTES = 2_000_000
ALLOWED_SCHEMES = frozenset({"http", "https"})

# Segment-boundary login/auth path detection (avoids false positives like /author/ or /auth0-alternative).
LOGIN_PATH_RE = re.compile(
    r"/(?:auth|login|log-in|signin|sign-in|signup|sign-up|register|account|join)(?:$|[/?#])",
    re.IGNORECASE,
)
LOGIN_QUERY_KEYS = frozenset({"login", "signin", "signup", "loginpage", "returnurl", "redirect_to"})

# Known robots directives (used to distinguish value-bearing directives from crawler prefixes).
KNOWN_ROBOTS_DIRECTIVES = frozenset(
    {
        "all",
        "index",
        "noindex",
        "follow",
        "nofollow",
        "none",
        "noarchive",
        "nosnippet",
        "notranslate",
        "noimageindex",
        "nocache",
        "indexifembedded",
        "max-snippet",
        "max-image-preview",
        "max-video-preview",
        "unavailable_after",
    }
)
VALUE_BEARING_DIRECTIVES = frozenset(
    {"max-snippet", "max-image-preview", "max-video-preview", "unavailable_after"}
)
BLOCKED_HTTP_STATUSES = frozenset({403, 429, 503})
CHALLENGE_MARKERS = (
    "just a moment...",
    "cf-browser-verification",
    "attention required! | cloudflare",
    "verify you are human",
    "enable javascript and cookies to continue",
)
NON_STANDARD_RELS = ("nofollow", "ugc", "sponsored")


class CliUsageError(Exception):
    """Raised on CLI argument validation errors (maps to exit code 1)."""


class StrictArgumentParser(argparse.ArgumentParser):
    def error(self, message: str) -> None:
        self.print_usage(sys.stderr)
        sys.stderr.write(f"{self.prog}: error: {message}\n")
        raise SystemExit(1)


class UnsafeRedirectError(urllib.error.URLError):
    """Raised when a redirect targets a non-http(s) scheme."""


class SafeRedirectHandler(urllib.request.HTTPRedirectHandler):
    """Records every redirect hop and enforces http/https scheme on every hop."""

    def __init__(self, hops: list[tuple[int, str]]) -> None:
        super().__init__()
        self._hops = hops

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        resolved = urljoin(req.full_url, newurl)
        scheme = (urlparse(resolved).scheme or "").lower()
        if scheme not in ALLOWED_SCHEMES:
            raise UnsafeRedirectError(f"Blocked redirect to disallowed scheme: {scheme or 'empty'}")
        self._hops.append((code, resolved))
        return super().redirect_request(req, fp, code, msg, headers, resolved)


class ListingHTMLParser(HTMLParser):
    """Lightweight stdlib HTML parser capturing <base>, <meta robots/googlebot>, and <a href>."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.base_href: str | None = None
        self.meta_robots: list[tuple[str, str]] = []
        self.anchors: list[tuple[str, list[str]]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        t = tag.lower()
        attr_map = {k.lower(): (v or "") for k, v in attrs if k}
        if t == "base" and self.base_href is None:
            href = attr_map.get("href", "").strip()
            if href:
                self.base_href = href
        elif t == "meta":
            name = attr_map.get("name", "").strip().lower()
            content = attr_map.get("content", "").strip()
            if name in ("robots", "googlebot") and content:
                self.meta_robots.append((name, content))
        elif t == "a":
            href = attr_map.get("href", "").strip()
            if href:
                rel_tokens = [tok for tok in re.split(r"\s+", attr_map.get("rel", "").lower()) if tok]
                self.anchors.append((href, rel_tokens))


@dataclass
class VerificationResult:
    url: str
    final_url: str
    redirected: bool
    redirect_chain: list[str] = field(default_factory=list)
    http_status: int | None = None
    status_category: str = "network_error"
    truncated: bool = False
    login_walled: bool = False
    target_link_found: bool = False
    matched_link_count: int = 0
    observed_rel: str | None = None
    all_links_dofollow: bool = False
    matched_rels: list[str] = field(default_factory=list)
    page_nofollow: bool = False
    noindex_detected: bool = False
    meta_robots: list[str] = field(default_factory=list)
    x_robots_tags: list[str] = field(default_factory=list)
    live: bool = False
    indexable: bool = False
    error: str | None = None
    notes: list[str] = field(default_factory=list)


def normalize_target_domain(raw: str) -> str:
    """Validate and normalize --target to a bare lowercase root hostname (no leading www.)."""
    val = (raw or "").strip()
    if not val:
        raise CliUsageError("--target must be a non-empty domain or URL (e.g. example.com)")
    if "://" in val:
        parsed = urlparse(val)
        if (parsed.scheme or "").lower() not in ALLOWED_SCHEMES:
            raise CliUsageError(f"--target URL must use http:// or https://: {raw!r}")
        host = parsed.hostname or ""
    else:
        parsed = urlparse(f"https://{val}")
        host = parsed.hostname or ""
    host = host.strip().lower().rstrip(".")
    if host.startswith("www."):
        host = host[4:]
    labels = [lbl for lbl in host.split(".") if lbl]
    if len(labels) < 2 or any(not re.fullmatch(r"[a-z0-9-]+", lbl) for lbl in labels):
        raise CliUsageError(f"Invalid --target domain: {raw!r} (must include a domain and TLD, e.g. example.com)")
    if len(labels[-1]) < 2:
        raise CliUsageError(f"Invalid --target TLD: {raw!r}")
    return host


def is_login_wall_url(url: str) -> bool:
    try:
        parsed = urlparse(url)
    except ValueError:
        return False
    if LOGIN_PATH_RE.search(parsed.path or ""):
        return True
    qkeys = {k.lower() for k in parse_qs(parsed.query or "", keep_blank_values=True)}
    return bool(qkeys & LOGIN_QUERY_KEYS)


def parse_x_robots_header(header_value: str) -> list[tuple[str, set[str]]]:
    """Parse one X-Robots-Tag header into (crawler_scope, directive_names).

    Distinguishes crawler prefixes (e.g. `bingbot: nofollow, noindex`, `googlebot: noindex`)
    from value-bearing directives (e.g. `max-image-preview:large`, `unavailable_after: ...`).
    Crawler scope applies to all subsequent comma-separated directives in the same header
    until end of header or another crawler prefix.
    """
    results: list[tuple[str, set[str]]] = []
    current_bot = "*"
    current_directives: set[str] = set()

    def flush() -> None:
        if current_directives:
            results.append((current_bot, set(current_directives)))
            current_directives.clear()

    for raw_part in header_value.split(","):
        part = raw_part.strip()
        if not part:
            continue
        if ":" in part:
            left, right = part.split(":", 1)
            left_clean = left.strip().lower()
            right_clean = right.strip()
            if left_clean in VALUE_BEARING_DIRECTIVES:
                # e.g. max-image-preview:large or unavailable_after: 2026-12-31 23:59:59 UTC
                current_directives.add(left_clean)
                continue
            if re.fullmatch(r"[a-z0-9._-]+", left_clean) and left_clean not in KNOWN_ROBOTS_DIRECTIVES:
                # Crawler prefix starts a new scope for this header
                flush()
                current_bot = left_clean
                if right_clean:
                    for tok in re.split(r"\s+", right_clean.lower()):
                        tok_name = tok.split(":", 1)[0].strip()
                        if tok_name:
                            current_directives.add(tok_name)
                continue
        for tok in re.split(r"\s+", part.lower()):
            tok_name = tok.split(":", 1)[0].strip()
            if tok_name:
                current_directives.add(tok_name)

    flush()
    return results


def evaluate_robots_directives(
    meta_robots: list[tuple[str, str]],
    x_robots_headers: list[str],
) -> tuple[bool, bool]:
    """Return (noindex_detected, page_nofollow) for general web search (scope '*' or 'googlebot')."""
    applicable_scopes = frozenset({"*", "robots", "googlebot"})
    noindex = False
    nofollow = False

    for name, content in meta_robots:
        if name.lower() not in applicable_scopes:
            continue
        tokens = {
            tok.split(":", 1)[0].strip()
            for tok in re.split(r"[\s,]+", content.lower())
            if tok.strip()
        }
        if "noindex" in tokens or "none" in tokens:
            noindex = True
        if "nofollow" in tokens or "none" in tokens:
            nofollow = True

    for header_val in x_robots_headers:
        for bot, directives in parse_x_robots_header(header_val):
            if bot not in applicable_scopes:
                continue
            if "noindex" in directives or "none" in directives:
                noindex = True
            if "nofollow" in directives or "none" in directives:
                nofollow = True

    return noindex, nofollow


def host_matches_target(anchor_host: str, target_domain: str) -> bool:
    h = (anchor_host or "").strip().lower().rstrip(".")
    if h.startswith("www."):
        h = h[4:]
    return h == target_domain or h.endswith("." + target_domain)


def classify_anchor_rel(rel_tokens: list[str], page_nofollow: bool) -> str:
    found = [tok for tok in NON_STANDARD_RELS if tok in rel_tokens]
    if page_nofollow and "nofollow" not in found:
        found.insert(0, "nofollow")
    if not found:
        return "dofollow"
    return "+".join(found)


def looks_like_anti_bot_challenge(body_text: str) -> bool:
    lower = body_text[:8192].lower()
    return any(marker in lower for marker in CHALLENGE_MARKERS)


def verify_url(url: str, target_domain: str, timeout: int = 15) -> VerificationResult:
    notes = [
        "Checks unauthenticated HTTP reachability and raw HTML only (no JS execution, no robots.txt or canonical fetch, and does NOT confirm Google search indexing)."
    ]
    try:
        parsed_in = urlparse(url)
    except ValueError as exc:
        return VerificationResult(
            url=url,
            final_url=url,
            redirected=False,
            status_category="invalid_url",
            error=f"Malformed URL: {exc}",
            notes=notes,
        )

    if (parsed_in.scheme or "").lower() not in ALLOWED_SCHEMES or not parsed_in.netloc:
        return VerificationResult(
            url=url,
            final_url=url,
            redirected=False,
            status_category="invalid_url",
            error=f"Only http:// and https:// URLs with a valid host are supported: {url}",
            notes=notes,
        )

    hops: list[tuple[int, str]] = []
    opener = urllib.request.build_opener(SafeRedirectHandler(hops))
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "text/html,application/xhtml+xml;q=0.9,*/*;q=0.8",
        },
    )

    try:
        with opener.open(req, timeout=timeout) as resp:
            status = int(resp.status)
            final_url = resp.geturl()
            raw_bytes = resp.read(MAX_BODY_BYTES + 1)
            truncated = len(raw_bytes) > MAX_BODY_BYTES
            if truncated:
                raw_bytes = raw_bytes[:MAX_BODY_BYTES]
            content_type = (resp.headers.get("Content-Type") or "").lower()
            charset = resp.headers.get_content_charset() or "utf-8"
            x_robots_headers = resp.headers.get_all("X-Robots-Tag") or []
    except UnsafeRedirectError as exc:
        return VerificationResult(
            url=url,
            final_url=hops[-1][1] if hops else url,
            redirected=bool(hops),
            redirect_chain=[u for _, u in hops],
            status_category="invalid_url",
            error=str(exc.reason),
            notes=notes,
        )
    except urllib.error.HTTPError as exc:
        final_u = exc.geturl() or (hops[-1][1] if hops else url)
        err_x_robots = (exc.headers.get_all("X-Robots-Tag") or []) if exc.headers else []
        cat = "blocked" if exc.code in BLOCKED_HTTP_STATUSES else "http_error"
        login_walled = any(is_login_wall_url(u) for _, u in hops) or (
            (bool(hops) or exc.code in (401, 403)) and is_login_wall_url(final_u)
        )
        if login_walled:
            cat = "login_walled"
        return VerificationResult(
            url=url,
            final_url=final_u,
            redirected=bool(hops) or (final_u != url),
            redirect_chain=[u for _, u in hops],
            http_status=int(exc.code),
            status_category=cat,
            login_walled=login_walled,
            x_robots_tags=err_x_robots,
            error=f"HTTP {exc.code}",
            notes=notes,
        )
    except (
        urllib.error.URLError,
        http.client.HTTPException,
        UnicodeEncodeError,
        ValueError,
        socket.timeout,
        TimeoutError,
        OSError,
    ) as exc:
        reason = getattr(exc, "reason", exc)
        cat = "invalid_url" if isinstance(exc, (http.client.InvalidURL, UnicodeEncodeError, ValueError)) else "network_error"
        return VerificationResult(
            url=url,
            final_url=hops[-1][1] if hops else url,
            redirected=bool(hops),
            redirect_chain=[u for _, u in hops],
            status_category=cat,
            error=str(reason)[:240] or type(exc).__name__,
            notes=notes,
        )

    redirect_chain = [u for _, u in hops]
    redirected = bool(redirect_chain) or (final_url != url)
    login_walled = any(is_login_wall_url(u) for u in redirect_chain) or (redirected and is_login_wall_url(final_url))
    if not redirected and is_login_wall_url(final_url):
        notes.append("Original URL path matches a login/account segment without redirecting; verify manually if access-restricted.")

    # Reject non-HTML content types cleanly
    if content_type and not any(tok in content_type for tok in ("text/html", "application/xhtml", "text/plain")):
        noindex_det, page_nofol = evaluate_robots_directives([], x_robots_headers)
        return VerificationResult(
            url=url,
            final_url=final_url,
            redirected=redirected,
            redirect_chain=redirect_chain,
            http_status=status,
            status_category="non_html",
            truncated=truncated,
            login_walled=login_walled,
            page_nofollow=page_nofol,
            noindex_detected=noindex_det,
            x_robots_tags=x_robots_headers,
            error=f"Non-HTML Content-Type: {content_type.split(';', 1)[0]}",
            notes=notes,
        )

    try:
        html_text = raw_bytes.decode(charset, errors="replace")
    except LookupError:
        notes.append(f"Unknown response charset {charset!r}; fell back to utf-8.")
        html_text = raw_bytes.decode("utf-8", errors="replace")

    if status in BLOCKED_HTTP_STATUSES or looks_like_anti_bot_challenge(html_text):
        noindex_det, page_nofol = evaluate_robots_directives([], x_robots_headers)
        return VerificationResult(
            url=url,
            final_url=final_url,
            redirected=redirected,
            redirect_chain=redirect_chain,
            http_status=status,
            status_category="blocked",
            truncated=truncated,
            login_walled=login_walled,
            page_nofollow=page_nofol,
            noindex_detected=noindex_det,
            x_robots_tags=x_robots_headers,
            error="Blocked or anti-bot challenge page detected",
            notes=notes,
        )

    parser = ListingHTMLParser()
    parser.feed(html_text)
    parser.close()

    noindex_detected, page_nofollow = evaluate_robots_directives(parser.meta_robots, x_robots_headers)
    meta_robots_flat = [f"{name}:{content}" for name, content in parser.meta_robots]

    base_url = final_url
    if parser.base_href:
        try:
            candidate_base = urljoin(final_url, parser.base_href)
            if (urlparse(candidate_base).scheme or "").lower() in ALLOWED_SCHEMES:
                base_url = candidate_base
        except ValueError:
            pass

    matched_rels: list[str] = []
    for href, rel_tokens in parser.anchors:
        try:
            resolved_href = urljoin(base_url, href)
            parsed_href = urlparse(resolved_href)
        except ValueError:
            continue
        if (parsed_href.scheme or "").lower() not in ALLOWED_SCHEMES:
            continue
        if host_matches_target(parsed_href.hostname or "", target_domain):
            matched_rels.append(classify_anchor_rel(rel_tokens, page_nofollow))

    target_link_found = len(matched_rels) > 0
    observed_rel: str | None = None
    all_links_dofollow = False
    if target_link_found:
        unique_rels = list(dict.fromkeys(matched_rels))
        all_links_dofollow = (not page_nofollow) and all(r == "dofollow" for r in unique_rels)
        if not page_nofollow and "dofollow" in unique_rels:
            observed_rel = "dofollow"
        else:
            observed_rel = unique_rels[0]
        if len(unique_rels) > 1:
            notes.append(
                f"Multiple links to target with mixed rel values ({', '.join(unique_rels)}); "
                f"observed_rel reports best link, all_links_dofollow={all_links_dofollow}."
            )
    else:
        unique_rels = []

    live = status == 200 and not login_walled and target_link_found
    indexable = live and not noindex_detected
    status_category = "login_walled" if login_walled else "ok"

    return VerificationResult(
        url=url,
        final_url=final_url,
        redirected=redirected,
        redirect_chain=redirect_chain,
        http_status=status,
        status_category=status_category,
        truncated=truncated,
        login_walled=login_walled,
        target_link_found=target_link_found,
        matched_link_count=len(matched_rels),
        observed_rel=observed_rel,
        all_links_dofollow=all_links_dofollow,
        matched_rels=unique_rels,
        page_nofollow=page_nofollow,
        noindex_detected=noindex_detected,
        meta_robots=meta_robots_flat,
        x_robots_tags=x_robots_headers,
        live=live,
        indexable=indexable,
        notes=notes,
    )


def collect_urls(cli_urls: Iterable[str], urls_file: str | None) -> list[str]:
    collected: list[str] = []
    seen: set[str] = set()

    def add(raw: str) -> None:
        u = raw.strip()
        if not u or u.startswith("#"):
            return
        if u not in seen:
            seen.add(u)
            collected.append(u)

    for u in cli_urls:
        add(u)

    if urls_file:
        path = Path(urls_file)
        if not path.is_file():
            raise CliUsageError(f"--urls-file not found: {urls_file}")
        for line in path.read_text(encoding="utf-8").splitlines():
            add(line)

    if not collected:
        raise CliUsageError("Provide at least one --url or a non-empty --urls-file")
    return collected


def format_table(results: list[VerificationResult]) -> str:
    lines = ["STATUS | INDEXABLE | REL | HTTP | CATEGORY | URL"]
    lines.append("-" * 78)
    for r in results:
        st = "PASS" if r.indexable else "FAIL"
        rel = r.observed_rel or "-"
        code = str(r.http_status) if r.http_status is not None else "-"
        suffix = f" ({r.error})" if r.error else ""
        lines.append(f"{st:6} | {str(r.indexable):9} | {rel:10} | {code:4} | {r.status_category:12} | {r.url}{suffix}")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = StrictArgumentParser(
        prog="verify_listing.py",
        description="Verify unauthenticated directory listing reachability, target backlink rel, and noindex/none directives.",
    )
    parser.add_argument(
        "--target",
        required=True,
        help="Your product domain or URL to look for on the listing page (e.g. yourproduct.com).",
    )
    parser.add_argument(
        "--url",
        action="append",
        default=[],
        help="Public directory listing URL to verify (repeatable).",
    )
    parser.add_argument(
        "--urls-file",
        help="Text file containing listing URLs (one per line; blank lines and # comments ignored).",
    )
    parser.add_argument(
        "--timeout",
        type=int,
        default=15,
        help="HTTP timeout in seconds (1-60, default: 15).",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        dest="as_json",
        help="Emit structured JSON output to stdout.",
    )

    args = parser.parse_args(argv)
    if args.timeout < 1 or args.timeout > 60:
        sys.stderr.write("verify_listing.py: error: --timeout must be between 1 and 60 seconds\n")
        return 1

    try:
        target_domain = normalize_target_domain(args.target)
        urls = collect_urls(args.url, args.urls_file)
    except CliUsageError as exc:
        sys.stderr.write(f"verify_listing.py: error: {exc}\n")
        return 1

    results = [verify_url(u, target_domain, timeout=args.timeout) for u in urls]
    if args.as_json:
        print(json.dumps([asdict(r) for r in results], indent=2))
    else:
        print(format_table(results))

    return 0 if all(r.live and r.indexable for r in results) else 2


if __name__ == "__main__":
    raise SystemExit(main())
