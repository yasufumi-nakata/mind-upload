"""Public URLs and output paths shared by the generator and site checks."""


def page_url(key, lang):
    prefix = '/ja/' if lang == 'ja' else '/'
    if key == 'index':
        return prefix
    if key.endswith('/index'):
        return prefix + key[:-5]
    return prefix + key + '.html'


def page_file(key, lang):
    prefix = 'ja/' if lang == 'ja' else ''
    return prefix + key + '.html'
