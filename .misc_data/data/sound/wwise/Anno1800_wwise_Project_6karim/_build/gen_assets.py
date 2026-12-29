# generates all Karim voice asset XML + subtitles. Idempotent: re-running replaces its own output.
import os, re, json, sys
import xml.etree.ElementTree as ET
from sel import SEL, POOLS, TRIGGERS
from texts import T, LANG_FILES

K = os.path.dirname(os.path.abspath(__file__))
R = r"C:\Users\maxim\Documents\Anno 1800\mods\[Addon] Return to the Orient"
INC = os.path.join(R, r"data\config\export\main\asset\assets_includes")
BANKDIR = os.path.join(R, r"data\sound\generatedsoundbanks\windows")
BANK_ID = 1403272298
G_BANK = 1404008300
G_AUDIO = 1404008301       # +n
G_TEXT = 1404008331        # +n
G_POOL = 1404008361        # +n
G_PAMSY = 1404008203
NL = "\r\n"
MOOD = {i: m for i, m in SEL}
for i in ("7026650", "7026651", "7026652"):
    MOOD[i] = "Neutral"    # regretful, not angry
ids = [i for i, m in SEL]
assert len(ids) == 30 and len(set(ids)) == 30 and set(ids) == set(T)
A = {i: G_AUDIO + n for n, i in enumerate(ids)}
AT = {i: G_TEXT + n for n, i in enumerate(ids)}
PG = {name: G_POOL + n for n, (name, _) in enumerate(POOLS)}
assert max(PG.values()) <= 1404008399

def write(path, text):
    text = text.replace("\r\n", "\n").replace("\n", NL)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w", encoding="utf-8", newline="").write(text)
    print("wrote", os.path.relpath(path, R))

def esc(s): return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

# ---- bank json: event ids + durations
LJ = {"German": "de_de", "English": "en_us", "French": "fr_fr", "Russian": "ru_ru"}
ev = {}
for L, d in LJ.items():
    j = json.load(open(os.path.join(BANKDIR, d, f"{BANK_ID}.json"), encoding="utf-8-sig"))
    sb = j["SoundBanksInfo"]["SoundBanks"][0]
    assert sb["Id"] == str(BANK_ID), sb["Id"]
    for e in sb["IncludedEvents"]:
        ev.setdefault(e["Name"], {"id": e["Id"]})[L] = (round(float(e["DurationMin"]) * 1000), round(float(e["DurationMax"]) * 1000))
        assert ev[e["Name"]]["id"] == e["Id"]
assert len(ev) == 30

# ---- soundbank
write(os.path.join(INC, r"audio\voices\soundbanks\assets_soundbank_karim.xml"), f"""<ModOps>

  <ModOp Type="addNextSibling" GUID="234859">
    <Asset>
      <Template>SoundBank</Template>
      <Values>
        <Standard>
          <GUID>{G_BANK}</GUID>
          <Name>BNK_VO_Natoncy_Orient_Karim</Name>
          <IconFilename>test_data/graphics/wwise_icons/soundbank.png</IconFilename>
        </Standard>
        <SoundBank>
          <SoundBankLocalized>1</SoundBankLocalized>
        </SoundBank>
        <WwiseStandard>
          <WwiseID>{BANK_ID}</WwiseID>
        </WwiseStandard>
      </Values>
    </Asset>
  </ModOp>

  <ModOp Type="add" GUID="5000001,5000000,160001,114327" Path="/Values/RequiredSoundBanks/SoundBanks">
    <Item>
      <Bank>{G_BANK}</Bank>
    </Item>
  </ModOp>

  <ModOp Type="add" GUID="133700001" Path="/Values/RequiredSoundBanks/SoundBanks" Condition="@133700001">
    <Item>
      <Bank>{G_BANK}</Bank>
    </Item>
  </ModOp>

</ModOps>""")

# ---- audio
s = "<ModOps>\n\n  <!-- Karim (Anno 1404 caravanserai keeper), 30 lines, bank %d (asset %d) -->\n  <ModOp Type=\"addNextSibling\" GUID=\"204954\">\n" % (BANK_ID, G_BANK)
for i in ids:
    e = ev[f"Play_karim_{i}"]
    s += f"""    <Asset>
      <Template>Audio</Template>
      <Values>
        <Standard>
          <GUID>{A[i]}</GUID>
          <Name>Play_karim_{i}</Name>
        </Standard>
        <Audio>
          <DurationLanguageArray>
"""
    for L in ("German", "English", "French", "Russian"):
        s += f"            <{L}>\n              <DurationMinimum>{e[L][0]}</DurationMinimum>\n              <DurationMaximum>{e[L][1]}</DurationMaximum>\n            </{L}>\n"
    s += f"""          </DurationLanguageArray>
        </Audio>
        <WwiseStandard>
          <WwiseID>{e['id']}</WwiseID>
        </WwiseStandard>
      </Values>
    </Asset>
"""
s += "  </ModOp>\n\n</ModOps>"
write(os.path.join(INC, r"audio\voices\audio\assets_audio_karim.xml"), s)

# ---- audio text
def at_name(i): return f"AudioText Play_karim_{i}: {T[i][0]}"
s = "<ModOps>\n\n  <ModOp Type=\"addNextSibling\" GUID=\"204954\">\n"
for i in ids:
    s += f"""    <Asset>
      <Template>AudioText</Template>
      <Values>
        <Standard>
          <GUID>{AT[i]}</GUID>
          <Name>{esc(at_name(i))}</Name>
        </Standard>
        <Text />
        <AudioText>
          <AudioAsset>{A[i]}</AudioAsset>
          <SpeechAudioType>PaMSy</SpeechAudioType>
          <Mood>{MOOD[i]}</Mood>
        </AudioText>
      </Values>
    </Asset>
"""
s += "  </ModOp>\n\n</ModOps>"
write(os.path.join(INC, r"audio\voices\audio_text\assets_audio_text_karim.xml"), s)

# ---- text pools
s = "<ModOps>\n\n  <ModOp Type=\"addNextSibling\" GUID=\"204954\">\n"
for name, pids in POOLS:
    s += f"""    <Asset>
      <Template>TextPool</Template>
      <Values>
        <Standard>
          <GUID>{PG[name]}</GUID>
          <Name>TextPool_Orient_Karim_{name}</Name>
        </Standard>
        <TextPool />
        <PreConditionList>
          <Condition>
            <IsBaseAutoCreateAsset>1</IsBaseAutoCreateAsset>
            <Values>
              <Condition />
              <ConditionAlwaysTrue />
            </Values>
          </Condition>
        </PreConditionList>
        <AudioTextPool>
          <AudioTextList>
"""
    for i in pids:
        s += f"            <Item>\n              <AudioText>{AT[i]}</AudioText>\n            </Item>\n"
    s += "          </AudioTextList>\n        </AudioTextPool>\n      </Values>\n    </Asset>\n"
s += "  </ModOp>\n\n</ModOps>"
write(os.path.join(INC, r"audio\voices\text_pools\assets_text_pool_karim.xml"), s)

# ---- PaMSy asset: every trigger/item of the generic third-party template 126, voiced ones get a pool
base = ET.parse(os.path.join(K, "..", "va", "126.xml")).getroot()
mt = base.find("Values/ParticipantMessages/MessageTriggers")
EXTRA = {  # per (trigger, index): extra child lines between VectorElement and Notification
    ("ClickKontor", 0): ["<DisabledForGameType />", "<CooldownTime>900000</CooldownTime>"],
    ("ActiveTradeConfirmation", 0): ["<CooldownTime>1800000</CooldownTime>"],
    ("OpenActiveTradeMenu", 0): ["<CooldownTime>1800000</CooldownTime>"],
}
used = set()
I = "    "
s = f"""<ModOps>

    <!-- Karim, the Orient harbour master (Anno 1404 caravanserai keeper): voiced reactions of profile PaMSy {G_PAMSY}.
         Structure = vanilla 3rd-party PaMSy children of 126 (Inuit 239 / Military Islander 292). -->
    <ModOp Type="addNextSibling" GUID="147">
        <Asset>
            <BaseAssetGUID>126</BaseAssetGUID>
            <Values>
                <Standard>
                    <GUID>{G_PAMSY}</GUID>
                    <Name>PaMSy_3rdParty_Karim_Orient</Name>
                </Standard>
                <ParticipantMessages>
                    <MessageTriggers>
"""
for trig in mt:
    s += f"{I*6}<{trig.tag}>\n{I*7}<Reactions>\n"
    for k, it in enumerate(trig.findall("Reactions/Item")):
        pool = TRIGGERS.get(trig.tag, {}).get(k)
        side = it.find("Notification/Values/SideNotification") is not None
        s += f"{I*8}<Item>\n{I*9}<VectorElement>\n{I*10}<InheritedIndex>{k}</InheritedIndex>\n"
        if pool:
            used.add((trig.tag, k))
            s += (f"{I*10}<InheritanceMapV2>\n{I*11}<Entry>\n{I*12}<TemplateName>PaMSy_Base</TemplateName>\n"
                  f"{I*12}<Index>{k}</Index>\n{I*11}</Entry>\n{I*10}</InheritanceMapV2>\n")
        s += f"{I*9}</VectorElement>\n"
        if pool:
            for x in EXTRA.get((trig.tag, k), []):
                s += f"{I*9}{x}\n"
        s += (f"{I*9}<Notification>\n{I*10}<IsBaseAutoCreateAsset>1</IsBaseAutoCreateAsset>\n{I*10}<Values>\n"
              f"{I*11}<{'SideNotification' if side else 'CharacterNotification'} />\n{I*11}<BaseNotification />\n")
        if pool:
            s += f"{I*11}<NotificationSubtitle>\n{I*12}<Subtitle>{PG[pool]}</Subtitle>\n{I*11}</NotificationSubtitle>\n"
        else:
            s += f"{I*11}<NotificationSubtitle />\n"
        s += f"{I*10}</Values>\n{I*9}</Notification>\n{I*8}</Item>\n"
    s += f"{I*7}</Reactions>\n{I*6}</{trig.tag}>\n"
s += f"""{I*5}</MessageTriggers>
                </ParticipantMessages>
            </Values>
        </Asset>
    </ModOp>

</ModOps>"""
want = {(t, k) for t, d in TRIGGERS.items() for k in d}
assert used == want, want - used
write(os.path.join(INC, r"profiles\assets_pamsy_karim.xml"), s)

# ---- index files
def add_include(path, line, after):
    t = open(path, encoding="utf-8", newline="").read()
    if line in t:
        return
    assert after in t, (path, after)
    nl = "\r\n" if "\r\n" in t else "\n"
    ind = re.search(r"([ \t]*)" + re.escape(after), t).group(1)
    t = t.replace(after, after + nl + ind + line, 1)
    open(path, "w", encoding="utf-8", newline="").write(t)
    print("include added", os.path.relpath(path, R))
add_include(os.path.join(INC, r"audio\voices\soundbanks\assets__index.xml"), '<Include File="assets_soundbank_karim.xml" />', '<Include File="assets_soundbank_intro.xml" />')
add_include(os.path.join(INC, r"audio\voices\audio\assets__index.xml"), '<Include File="assets_audio_karim.xml" />', '<Include File="assets_audio_intro.xml" />')
at_idx = os.path.join(INC, r"audio\voices\audio_text\assets__index.xml")
tp_idx = os.path.join(INC, r"audio\voices\text_pools\assets__index.xml")
def last_include(p): return re.findall(r'<Include File="[^"]+" />', open(p, encoding="utf-8").read())[-1]
add_include(at_idx, '<Include File="assets_audio_text_karim.xml" />', last_include(at_idx))
add_include(tp_idx, '<Include File="assets_text_pool_karim.xml" />', last_include(tp_idx))
add_include(os.path.join(INC, r"profiles\assets__index.xml"), '<Include File="assets_pamsy_karim.xml" />', '<Include File="assets_pamsy_envoys.xml" />')

# ---- Orient region bank list (hand-written)
p = os.path.join(INC, "assets_region.xml")
t = open(p, encoding="utf-8", newline="").read()
if f"<Bank>{G_BANK}</Bank>" not in t:
    m = re.search(r"([ \t]*)<Item>(\r?\n)[ \t]*<Bank>1404009600</Bank>\r?\n[ \t]*</Item>\r?\n", t)
    assert m, "intro bank entry not found in assets_region.xml"
    block = m.group(0).replace("1404009600", str(G_BANK))
    t = t[:m.end()] + block + t[m.end():]
    open(p, "w", encoding="utf-8", newline="").write(t)
    print("region bank list updated")

# ---- subtitles
for n, lf in enumerate(LANG_FILES):
    p = os.path.join(R, r"data\config\gui", f"texts_{lf}.xml")
    t = open(p, encoding="utf-8", newline="").read()
    nl = "\r\n" if "\r\n" in t else "\n"
    # drop a previous run
    t = re.sub(r"    <Text>\r?\n      <GUID>(14040083[3-6]\d)</GUID>.*?    </Text>\r?\n", "", t, flags=re.S)
    block = ""
    for i in ids:
        block += (f"    <Text>{nl}      <GUID>{AT[i]}</GUID>{nl}      <!-- AudioText | {esc(at_name(i))} | {esc(T[i][0])} -->{nl}"
                  f"      <Text>{esc(T[i][n])}</Text>{nl}    </Text>{nl}")
    assert "--" not in "".join(at_name(i) + T[i][0] for i in ids)
    pos = None
    for m in re.finditer(r"    <Text>\r?\n      <GUID>(\d+)</GUID>", t):
        if int(m.group(1)) > max(AT.values()):
            pos = m.start(); break
    assert pos is not None
    t = t[:pos] + block + t[pos:]
    open(p, "w", encoding="utf-8", newline="").write(t)
    ET.fromstring(t.encode("utf-8"))
    print("texts", lf, "ok, inserted before", re.search(r"<GUID>(\d+)</GUID>", t[pos + len(block):]).group(1))
json.dump({"audio": A, "audiotext": AT, "pools": PG}, open(os.path.join(K, "guids.json"), "w"), indent=1)
