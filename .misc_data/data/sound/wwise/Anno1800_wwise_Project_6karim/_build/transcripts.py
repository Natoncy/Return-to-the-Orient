import os, re, json, sys
root = r'D:\anno_data\1404\data\loca'
dirs = {
    'eng': [r'eng\speech\caravanserai'],
    'ger': [r'ger\speech\caravan leader'],
    'fra': [r'fra\speech\caravanserai'],
    'rus': [r'rus\speech\caravan leader', r'rus\speech\karim'],
}
ids = {}
for l, ds in dirs.items():
    for d in ds:
        for f in os.listdir(os.path.join(root, d)):
            if f.endswith('.mp3'):
                ids.setdefault(f[:-4], {})[l] = os.path.join(root, d, f)

def read(p, lang):
    b = open(p, 'rb').read()
    if b[:2] in (b'\xff\xfe', b'\xfe\xff'):
        return b.decode('utf-16')
    try:
        if lang != 'rus':
            return b.decode('cp1252')
        return b.decode('cp1251')
    except Exception:
        return b.decode('latin1')

texts = {}
for l in dirs:
    td = os.path.join(root, l, 'txt')
    for f in os.listdir(td):
        if not f.endswith('.txt'):
            continue
        t = read(os.path.join(td, f), l)
        for m in re.finditer(r'^\s*(\d{6,7})\s*=\s*(.*?)\s*$', t, re.M):
            if m.group(1) in ids:
                texts.setdefault(m.group(1), {})[l] = (m.group(2), f)
out = {}
for i in sorted(ids, key=int):
    out[i] = {'files': ids[i], 'text': {l: v[0] for l, v in texts.get(i, {}).items()}, 'src': texts.get(i, {}).get('eng', ('', ''))[1]}
json.dump(out, open(os.path.join(os.path.dirname(__file__), 'lines.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for i, v in out.items():
    print(i, ''.join(l[0] if l in v['files'] else '-' for l in ('eng', 'ger', 'fra', 'rus')), v['src'], '|', v['text'].get('eng', '?'))
