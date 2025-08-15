#!/usr/bin/env python3
import re
import glob

SCRIPT_TAG_TILDA = re.compile(r'<script\s+([^>]*?)src=["\"]/??js/(tilda-[^"\']+?\.js)([^>]*)>', re.IGNORECASE)

EXCLUDE = (
    'jquery-1.10.2.min.js',  # оставляем как есть
    'tilda-polyfill-1.0.min.js',  # nomodule
)

def process(content: str) -> str:
    def repl(m):
        before = m.group(1)
        filename = m.group(2)
        after = m.group(3)
        # Пропускаем исключения
        if any(filename.endswith(x) for x in EXCLUDE):
            return m.group(0)
        tag = f'<script {before}src="js/{filename}"{after}>'
        # Удаляем async
        tag = re.sub(r'\sasync(?![\w-])', '', tag, flags=re.IGNORECASE)
        # Добавляем defer, если отсутствует
        if re.search(r'\sdefer(?![\w-])', tag, flags=re.IGNORECASE) is None:
            tag = tag[:-1] + ' defer>'
        return tag

    return SCRIPT_TAG_TILDA.sub(repl, content)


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
            print(f'✅ Обновлены теги script: {html}')
    print(f'Готово. Изменено файлов: {changed}')

if __name__ == '__main__':
    main() 