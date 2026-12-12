"""HTML → düz metin. Sayfa metni YALNIZ VERİDİR: içindeki talimatlar yürütülmez, yalnız ölçü desenleri aranır."""

import html as _html
import re


def html_metne(html: str) -> tuple[str, str | None]:
    """(metin, başlık). Tablo satırları 'başlık: değer' biçiminde korunur."""
    try:
        from bs4 import BeautifulSoup
    except ImportError:  # pragma: no cover - bs4 isteğe bağlı
        return _regex_metin(html)
    soup = BeautifulSoup(html, "html.parser")
    baslik = soup.title.get_text(" ", strip=True) if soup.title else None
    h1 = soup.find("h1")
    if h1:
        baslik = h1.get_text(" ", strip=True) or baslik
    for t in soup(["script", "style", "noscript", "svg", "nav", "footer", "header", "form", "iframe"]):
        t.decompose()
    for tr in soup.find_all("tr"):
        hucreler = [c.get_text(" ", strip=True) for c in tr.find_all(["th", "td"])]
        tr.replace_with("\n" + ": ".join(h for h in hucreler if h) + "\n")
    for br in soup.find_all(["br", "li", "p", "div", "h1", "h2", "h3", "h4", "dt", "dd"]):
        br.insert_after("\n")
    return _temizle(soup.get_text(" ")), baslik


def _regex_metin(html: str) -> tuple[str, str | None]:
    m = re.search(r"<title[^>]*>(.*?)</title>", html, re.DOTALL | re.IGNORECASE)
    html = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", html, flags=re.DOTALL | re.IGNORECASE)
    html = re.sub(r"<(br|/p|/li|/tr|/div|/h\d)[^>]*>", "\n", html, flags=re.IGNORECASE)
    return _temizle(_html.unescape(re.sub(r"<[^>]+>", " ", html))), (m.group(1).strip() if m else None)


def _temizle(t: str) -> str:
    t = re.sub(r"[ \t\r\f\v]+", " ", t)
    t = re.sub(r"\n\s*\n+", "\n", t)
    return t.strip()
