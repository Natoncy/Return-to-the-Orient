# adds VolumeOffset + lip-sync markers to every AudioFileSource of the Karim project .wwu
import re, json, os, uuid, statistics as st
K = os.path.dirname(os.path.abspath(__file__))
WWU = r"C:\Users\maxim\Documents\Anno 1800\mods\[Addon] Return to the Orient\.misc_data\data\sound\wwise\Anno1800_wwise_Project_6karim\Actor-Mixer Hierarchy\Default Work Unit.wwu"
LANG_OFF = {"en_us": 2.0, "de_de": 7.0, "fr_fr": 2.0, "ru_ru": 2.0}

def lang(p): return re.search(r'[\\/](en_us|de_de|fr_fr|ru_ru)[\\/]', p).group(1)
nomad = json.load(open(os.path.join(K, 'd_nomad.json')))
karim = json.load(open(os.path.join(K, 'd_karim.json')))
med = {l: st.median([d['rms'] for p, d in nomad.items() if lang(p) == l]) for l in LANG_OFF}
info = {(lang(p), os.path.basename(p)[:-4]): d for p, d in karim.items()}

raw = open(WWU, 'rb').read()
nl = b'\r\n' if b'\r\n' in raw else b'\n'
t = raw.decode('utf-8').replace('\r\n', '\n')
assert 'MarkerInputMode' not in t, 'already patched'
report = {}

def patch(m):
    ind, name, body = m.group(1), m.group(2), m.group(3)
    l = re.search(r'<Language>(\w+)</Language>', body).group(1)
    d = info[(l, name)]
    off = LANG_OFF[l] + (med[l] - d['rms'])
    hi = 7.0
    if off > hi:  # a whispered take: go further as long as the peak stays below -1 dBFS
        hi = max(7.0, min(12.0, -1.0 - d['peak']))
    off = round(max(0.0, min(hi, off)) * 2) / 2
    report[(l, name)] = off
    offs = ('%g' % off)
    i1 = ind + '\t'
    props = (f'{i1}<PropertyList>\n{i1}\t<Property Name="MarkerInputMode" Type="int16" Value="2"/>\n'
             f'{i1}\t<Property Name="VolumeOffset" Type="Real64">\n{i1}\t\t<ValueList>\n{i1}\t\t\t<Value>{offs}</Value>\n'
             f'{i1}\t\t</ValueList>\n{i1}\t</Property>\n{i1}</PropertyList>\n')
    marks = f'{i1}<PluginInnerObjectList>\n{i1}\t<List Name="Markers">\n'
    for label, time in d['markers']:
        g = '{' + str(uuid.uuid4()).upper() + '}'
        marks += (f'{i1}\t\t<PluginInnerObject Name="" ID="{g}" PluginName="Marker" CompanyID="0" PluginID="993">\n'
                  f'{i1}\t\t\t<PropertyList>\n{i1}\t\t\t\t<Property Name="Label" Type="string" Value="{label}"/>\n'
                  f'{i1}\t\t\t\t<Property Name="Time" Type="Real64" Value="{"%g" % time}"/>\n'
                  f'{i1}\t\t\t</PropertyList>\n{i1}\t\t</PluginInnerObject>\n')
    marks += f'{i1}\t</List>\n{i1}</PluginInnerObjectList>\n'
    assert body.lstrip().startswith('<Language>'), body[:80]
    return f'{ind}<AudioFileSource Name="{name}" ID="{m.group(4)}">\n{props}{body}{marks}{ind}</AudioFileSource>'

t2, n = re.subn(r'(\t+)<AudioFileSource Name="([^"]+)" ID="([^"]+)">\n(.*?)\1</AudioFileSource>',
                lambda m: patch(type('M', (), {'group': lambda s, i: {1: m.group(1), 2: m.group(2), 3: m.group(4), 4: m.group(3)}[i]})()),
                t, flags=re.S)
print('sources patched', n)
open(WWU, 'wb').write(t2.replace('\n', nl.decode()).encode('utf-8'))
json.dump({f'{l}/{n}': v for (l, n), v in report.items()}, open(os.path.join(K, 'offsets.json'), 'w'), indent=1)
import collections
for l in LANG_OFF:
    print(l, 'nomad median', round(med[l], 2), sorted(collections.Counter(v for (ll, n), v in report.items() if ll == l).items()))
