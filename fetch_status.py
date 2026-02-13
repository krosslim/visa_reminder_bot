import asyncio
import re
from html import unescape
from typing import Tuple

import aiohttp


async def fetch_vms_status(
    url: str,
    timeout_sec: float = 20.0,
) -> Tuple[str, str] | None:

    try:
        timeout = aiohttp.ClientTimeout(total=timeout_sec)
        headers = {
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/144.0.0.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7",
            "Accept-Language": "ru-RU,ru;q=0.9,en-US;q=0.8,en;q=0.7",
        }

        async with aiohttp.ClientSession(timeout=timeout, headers=headers) as session:
            async with session.get(url, allow_redirects=True) as resp:
                resp.raise_for_status()
                html = await resp.text(errors="replace")

        html = unescape(html)

        m_head = re.search(
            r'<span[^>]*\bid=["\']headtext["\'][^>]*>\s*(.*?)\s*</span>',
            html,
            flags=re.IGNORECASE | re.DOTALL,
        )
        if not m_head:
            return None
        head_text = re.sub(r"<[^>]+>", "", m_head.group(1)).strip()
        if not head_text:
            return None

        after = html[m_head.end() :]

        m_status = re.search(
            r"<center>\s*(.*?)\s*<center>",
            after,
            flags=re.IGNORECASE | re.DOTALL,
        )
        if not m_status:
            m_status = re.search(
                r"<center>\s*(.*?)\s*</center>",
                after,
                flags=re.IGNORECASE | re.DOTALL,
            )
            if not m_status:
                return None

        status_text = re.sub(r"<[^>]+>", "", m_status.group(1)).strip()
        if not status_text:
            return None

        return head_text, status_text

    except Exception:
        return None
