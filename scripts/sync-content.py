"""Synchronize repository Markdown pages with the Wiki.js REST API."""

import json
import os
import re
import unicodedata
from http.cookiejar import CookieJar
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import HTTPCookieProcessor, Request, build_opener, urlopen

import markdown

CONTENT = Path('/app/contenido')
ORIGIN = os.environ.get('WIKI_BASE_URL', 'http://wiki:3000')
client = build_opener(HTTPCookieProcessor(CookieJar()))


def api(path, method='GET', payload=None):
    request = Request(
        f'{ORIGIN}/_api/{path}',
        data=json.dumps(payload).encode() if payload is not None else None,
        headers={'Origin': ORIGIN, 'Content-Type': 'application/json'},
        method=method,
    )
    with client.open(request, timeout=30) as response:
        return json.load(response)


def enable_public_read():
    guests = next(group for group in api('groups/') if group['name'] == 'Guests')
    path = f"groups/{guests['id']}"
    rules = api(path)['rules']

    # Only replace the standard installation rule; preserve later custom permissions.
    if len(rules) == 1:
        rule = rules[0]
        if (
            rule['name'] == 'Default Rule'
            and rule['mode'] == 'DENY'
            and rule['match'] == 'START'
            and rule['path'] == ''
            and not any(rule[key] for key in ('tags', 'locales', 'sites'))
            and set(rule['roles']) == {'read:pages', 'read:assets', 'read:comments', 'write:comments'}
        ):
            api(path, 'PUT', {
                'rules': [{**rule, 'mode': 'ALLOW', 'roles': ['read:pages', 'read:assets']}]
            })
            print('Lectura pública habilitada para invitados.')


def slug(name):
    ascii_name = unicodedata.normalize('NFKD', name).encode('ascii', 'ignore').decode()
    result = re.sub(r'[^a-z0-9]+', '-', ascii_name.lower()).strip('-')
    if not result or len(result.encode()) > 255:
        raise ValueError(f'Nombre de página no válido: {name}')
    return result


def page_path(file):
    relative = file.relative_to(CONTENT)
    parts = list(relative.parts[:-1])
    if relative.stem.casefold() != 'readme':
        parts.append(relative.stem)
    return '/'.join(slug(part) for part in parts) or 'home'


def read_pages():
    pages = {}
    files = sorted(CONTENT.rglob('*.md'))
    if not files:
        raise ValueError('No hay archivos Markdown en contenido/.')
    for file in files:
        path = page_path(file)
        if path in pages:
            raise ValueError(f'Dos archivos Markdown tienen la misma ruta: {path}')

        source = file.read_text(encoding='utf-8').strip()
        heading, _, remaining = source.partition('\n')
        if heading.startswith('# '):
            title = heading[2:].strip()
            body = remaining.strip()
        else:
            title = file.parent.name if file.stem.casefold() == 'readme' else file.stem
            body = source
        if not title or not body:
            raise ValueError(f'La página necesita título y contenido: {file}')
        body += '\n'
        pages[path] = {
            'title': title,
            'content': body,
            'render': markdown.markdown(body, extensions=['tables', 'fenced_code', 'sane_lists']),
            'publishState': 'published',
        }
    return pages


def sync_page(base, locale, path, fields):
    query = urlencode({'prefix': path, 'locale': locale, 'limit': 20})
    candidates = api(f'{base}/pages/suggest-path?{query}')['results']
    existing = next((p for p in candidates if p['path'] == path), None)

    if existing is None:
        saved = api(f'{base}/pages', 'POST', {
            'path': path,
            'locale': locale,
            'editor': 'markdown',
            **fields,
        })
        action = 'Creada'
    else:
        page_id = existing['id']
        current = api(f'{base}/pages/{page_id}?withContent=true')
        if all(current.get(key) == fields[key] for key in ('title', 'content', 'publishState')):
            print(f'Sin cambios: /{path}')
            return
        saved = api(f'{base}/pages/{page_id}', 'PATCH', fields)
        action = 'Actualizada'

    if not saved.get('ok') or saved['page']['path'] != path:
        raise RuntimeError(f'La API no confirmó la página /{path}.')
    with urlopen(f"{ORIGIN}/_api/{base}/pages/{saved['page']['id']}", timeout=30) as response:
        public_page = json.load(response)
        if public_page.get('title') != fields['title']:
            raise RuntimeError(f'No se pudo verificar públicamente /{path}.')
    print(f'{action}: /{path}')


def main():
    pages = read_pages()
    site = api('sites/current')
    base = f"sites/{site['id']}"
    locale = site['locales']['primary']
    strategies = api(f'{base}/auth/strategies?visibleOnly=true')
    login = api(f'{base}/auth/login', 'PUT', {
        'strategyId': strategies[0]['id'],
        'username': os.environ['WIKI_ADMIN_EMAIL'],
        'password': os.environ['WIKI_ADMIN_PASSWORD'],
    })
    if not login.get('ok'):
        raise RuntimeError('No se pudo iniciar sesión para sincronizar las páginas.')

    enable_public_read()
    for path, fields in pages.items():
        sync_page(base, locale, path, fields)


if __name__ == '__main__':
    main()
