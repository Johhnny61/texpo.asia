#!/usr/bin/env python3
import re
import glob

# Соответствие id страниц → новые имена js файлов
ID_TO_NAME = {
    '68764873': 'index',
    '62564271': 'main-2025',
    '62728207': 'expo25',
    '62731015': 'forum25',
    '72045069': 'exhibition',
    '72046041': 'forum',
    '72201079': 'for-participants',
    '72207081': 'for-visitors',
    '64646001': 'sellers',
    '72023891': 'about-us',
    '72025003': 'news',
    '72043565': 'faq',
    '72044467': 'contacts',
    '72195361': 'texpo-tour',
    '72209619': 'privacy',
    '72209917': 'offer',
    '62701903': 'footer',
}

# Регекс для поиска блок-скриптов: js/tilda-blocks-pageNNNN.min.js и опционального query
BLOCK_JS_RE = re.compile(r'(src=["\"])js/(tilda-blocks-page(\d+)\.min\.js)(\?[^"\"]*)?(["\"])', re.IGNORECASE)

# Регекс для тега скрипта той же ссылки, чтобы заменить async на defer только у него
SCRIPT_TAG_RE = re.compile(r'<script\s+([^>]*?)src=["\"]/??js/(tilda-blocks-page(\d+)\.min\.js)(\?[^"\"]*)?["\"]([^>]*)>', re.IGNORECASE)


def process_html(content: str) -> str:
    # 1) Заменяем пути на новые имена файлов
    def replace_src(m):
        prefix_attr = m.group(1)  # src=" или src='
        full_filename = m.group(2)  # tilda-blocks-pageNNN.min.js
        page_id = m.group(3)
        query = m.group(4) or ''
        suffix_quote = m.group(5)
        new_name = ID_TO_NAME.get(page_id)
        if not new_name:
            return m.group(0)
        return f'{prefix_attr}js/tilda-blocks-{new_name}.min.js{suffix_quote}'

    content = BLOCK_JS_RE.sub(replace_src, content)

    # 2) Меняем async на defer для скриптов tilda-blocks (на всякий случай, и с новыми именами тоже)
    def convert_async_to_defer(match: re.Match) -> str:
        tag = match.group(0)
        # Удаляем async, если есть, и добавляем defer (не дублируем defer)
        tag = re.sub(r'\sasync(?![\w-])', '', tag, flags=re.IGNORECASE)
        if re.search(r'\sdefer(?![\w-])', tag, flags=re.IGNORECASE) is None:
            # Вставим defer перед закрывающим '>'
            tag = tag[:-1] + ' defer>'
        return tag

    content = SCRIPT_TAG_RE.sub(convert_async_to_defer, content)

    # 3) Также обработаем уже переименованные варианты (tilda-blocks-*.min.js)
    def convert_async_to_defer_generic(tag_match: re.Match) -> str:
        tag = tag_match.group(0)
        if 'tilda-blocks-' in tag:
            tag = re.sub(r'\sasync(?![\w-])', '', tag, flags=re.IGNORECASE)
            if re.search(r'\sdefer(?![\w-])', tag, flags=re.IGNORECASE) is None:
                tag = tag[:-1] + ' defer>'
        return tag

    content = re.sub(r'<script\s+[^>]*src=["\"][^"\"]*tilda-blocks-[^"\"]*\.js[^>]*>', convert_async_to_defer_generic, content, flags=re.IGNORECASE)

    return content


def main():
    updated = 0
    for html_file in glob.glob('*.html'):
        with open(html_file, 'r', encoding='utf-8') as f:
            orig = f.read()
        mod = process_html(orig)
        if mod != orig:
            with open(html_file, 'w', encoding='utf-8') as f:
                f.write(mod)
            updated += 1
            print(f'✅ Обновлено: {html_file}')
    print(f'Готово. Файлов изменено: {updated}')

if __name__ == '__main__':
    main() 