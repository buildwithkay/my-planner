"""Build the planner page from the template and the person's answers.

Usage: python3 fill.py <config.json> <out folder>
Writes <out folder>/index.html. The photos (<f>.jpg and <f>-s.jpg) must sit in the same folder
when the page is published. See SKILL.md for every field of config.json."""
import json, os, sys

here = os.path.dirname(os.path.abspath(__file__))
cfg = json.load(open(sys.argv[1], encoding='utf-8'))
out = sys.argv[2]

need = ['name', 'year', 'start', 'areas', 'split', 'words', 'backgrounds']
miss = [k for k in need if k not in cfg]
assert not miss, f'config.json is missing {miss}'
for k in ['where', 'ahead', 'done', 'noun', 'nouns', 'week', 'move']:
    assert k in cfg['words'], f'words.{k} is missing'
assert 1 <= len(cfg['areas']) <= 3 and 50 <= cfg['split'] <= 95
bg = cfg['backgrounds']
assert len(bg) >= 3, 'use at least 3 backgrounds'
for b in bg:
    for k in ['n', 'hi', 'f', 'line', 'by', 'u', 'j', 'a', 'sky', 'base', 'z', 'x', 'y']:
        assert k in b, f'background {b.get("n")} is missing {k}'
    for suffix in ['.jpg', '-s.jpg']:
        p = os.path.join(out, b['f'] + suffix)
        if not os.path.exists(p):
            print('warning: photo not in the out folder yet:', p)

settings = {k: cfg[k] for k in ['name', 'year', 'start', 'areas', 'split', 'words']}
settings['knitting'] = bool(cfg.get('knitting'))
settings['calendar'] = bool(cfg.get('calendar'))
settings['hide'] = cfg.get('hide', [])
settings['habits'] = cfg.get('habits', [])

title = cfg.get('title') or f"My {cfg['year']} planner"
search = cfg.get('search') or (f"A personal planner for {cfg['year']} with a new photo behind the page each day: "
                               "three priorities, the calendar, habits, the week, and a second page for goals, books and a vision board.")
esc = lambda t: t.replace('&', '&amp;').replace('<', '&lt;').replace('"', '&quot;')
js = lambda v: json.dumps(v, ensure_ascii=False).replace('</', '<\\/')

t = open(os.path.join(here, '..', 'assets', 'template.html'), encoding='utf-8').read()
t = t.replace('__TITLE__', esc(title)).replace('__SEARCH__', esc(search))
t = t.replace('__CONFIG__', js(settings)).replace('__BACKGROUNDS__', js(bg))
os.makedirs(out, exist_ok=True)
open(os.path.join(out, 'index.html'), 'w', encoding='utf-8').write(t)
print('wrote', os.path.join(out, 'index.html'), len(t), 'characters,', len(bg), 'backgrounds')
