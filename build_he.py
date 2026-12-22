#!/usr/bin/env python3
"""Собирает viewer-he.html — просмотрщик на иврите (без редактора).

Запуск: python3 build_he.py
Интерфейс берётся из viewer-he.template.html, а показ и открытие файлов —
из index.html (куски между метками // @viewer и // @end).
"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).parent
CYRILLIC = '[А-Яа-яЁё]'

# Сообщения об ошибках и загрузке: как в index.html -> на иврите
MESSAGES = [
    ('В файле нет слайдов', 'אין שקופיות בקובץ'),
    ("'Презентация'", "'מצגת'"),
    ('это не файл PPTX', 'זה לא קובץ PPTX'),
    ('это не файл PowerPoint', 'זה לא קובץ PowerPoint'),
    ('чтобы открыть PDF, нужен интернет (или скачайте из NotebookLM вариант PPTX)',
     'לפתיחת PDF נדרש אינטרנט (או הורידו מ-NotebookLM גרסת PPTX)'),
    ('библиотека для чтения PDF скачалась с ошибкой', 'הספרייה לקריאת PDF הורדה עם שגיאה'),
    ('Загружаю PDF: страница ${n} из ${pdf.numPages}…', 'טוען PDF: עמוד ${n} מתוך ${pdf.numPages}…'),
]


def main():
    app = (ROOT / 'index.html').read_text(encoding='utf-8')
    page = (ROOT / 'viewer-he.template.html').read_text(encoding='utf-8')

    blocks = re.findall(r'^// @viewer\n(.*?)^// @end\n', app, flags=re.S | re.M)
    if len(blocks) != 6:
        sys.exit(f'В index.html ожидалось 6 кусков для просмотрщика, найдено {len(blocks)}')
    # Названия эффектов в списках редактора просмотрщику не нужны — остаются только ключи
    blocks = [re.sub(rf"'[^'\n]*{CYRILLIC}[^'\n]*'", "''", b) if b.startswith('const FONTS') else b for b in blocks]
    shared = '\n'.join(blocks)

    missing = []
    for source, target in MESSAGES:
        if source not in shared:
            missing.append(source)
        shared = shared.replace(source, target)
    if 'const RTL = false;' not in shared:
        missing.append('const RTL = false;')
    shared = shared.replace('const RTL = false;', 'const RTL = true;')

    css = '\n'.join(line for line in app.splitlines() if re.match(r'  \.(stage|el)\b', line))
    html = page.replace('/*SLIDE_CSS*/', css).replace('/*SHARED*/', shared)

    # В коде (не в комментариях) не должно остаться русского
    code = re.sub(r'^\s*/\*.*?\*/', '', html, flags=re.S | re.M)
    code = re.sub(r'(^|\s)//\s.*$', '', code, flags=re.M)
    left = [line.strip() for line in code.splitlines() if re.search(CYRILLIC, line)]

    if missing or left:
        for text in missing:
            print('Нет в index.html:', text, file=sys.stderr)
        for line in left:
            print('Не переведено:', line, file=sys.stderr)
        sys.exit(1)
    (ROOT / 'viewer-he.html').write_text(html, encoding='utf-8')
    print('Готово: viewer-he.html')


if __name__ == '__main__':
    main()
