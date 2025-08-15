#!/usr/bin/env python3
import re
import glob

HREF_ABS_RE = re.compile(r'href=["\']https?://texpo\.asia(/[^"\']*)["\']', re.IGNORECASE)
SRC_ABS_RE = re.compile(r'src=["\']https?://texpo\.asia(/[^"\']*)["\']', re.IGNORECASE)

# Исключим мета-теги canonical и og:url
META_CANONICAL_RE = re.compile(r'<link[^>]+rel=["\']canonical["\'][^>]*>', re.IGNORECASE)
META_OGURL_RE = re.compile(r'<meta[^>]+property=["\']og:url["\'][^>]*>', re.IGNORECASE)


def process(content: str) -> str:
    # Вырежем временно canonical и og:url, чтобы не трогать
    placeholders = {}

    def keep(match):
        key = f"__KEEP_{len(placeholders)}__"
        placeholders[key] = match.group(0)
        return key

    content = META_CANONICAL_RE.sub(keep, content)
    content = META_OGURL_RE.sub(keep, content)

    content = HREF_ABS_RE.sub(lambda m: f'href="{m.group(1)}"', content)
    content = SRC_ABS_RE.sub(lambda m: f'src="{m.group(1)}"', content)

    # Вернем мета-теги
    for key, val in placeholders.items():
        content = content.replace(key, val)

    return content


def main():
    changed = 0
    for html in glob.glob('*.html'):
        with open(html, 'r', encoding='utf-8') as f:
            orig = f.read()
        mod = process(orig)
        if mod != orig:
            with open(html, 'w', encoding='utf-8') as f:
                f.write(mod)
            changed += 1
            print(f'✅ Ссылки обновлены: {html}')
    print(f'Готово. Изменено файлов: {changed}')

if __name__ == '__main__':
    main() 