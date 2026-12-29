# builds the Karim voice project over WAAPI (HTTP 8090): sounds, events, bank
import sys, os, json
sys.path.insert(0, r"C:\Users\maxim\Documents\Anno 1800\mods\[Addon] Return to the Orient\.misc_data\tools\wwise_audio")
from waapi import call
from sel import SEL, LANGS

K = os.path.dirname(os.path.abspath(__file__))
MIX = "\\Actor-Mixer Hierarchy\\Default Work Unit\\Voice Mixxer"
EVT = "\\Events\\Default Work Unit"
BNK = "\\SoundBanks\\Default Work Unit"
BANK = "Natoncy_Orient_Karim"

def children(path):
    r = call("ak.wwise.core.object.get", {"from": {"path": [path]}, "transform": [{"select": ["children"]}]},
             {"return": ["id", "name", "type", "path"]})
    if "return" not in r:
        print("GET FAILED", path, r); sys.exit(1)
    return r["return"]

print(call("ak.wwise.core.getInfo").get("version", {}).get("displayName"))
for p in (MIX, EVT, BNK):
    for c in children(p):
        r = call("ak.wwise.core.object.delete", {"object": c["id"]})
        print("deleted", c["path"], r)

for wl, l in LANGS:
    imports = [{"audioFile": os.path.join(K, "wav", wl, f"karim_{i}.wav"),
                "objectPath": MIX + f"\\<Sound Voice>karim_{i}"} for i, m in SEL]
    r = call("ak.wwise.core.audio.import", {"importOperation": "useExisting",
                                             "default": {"importLanguage": wl}, "imports": imports})
    print("import", wl, "ERR" if "ERROR" in r else len(r.get("objects", [])), str(r)[:300] if "ERROR" in r else "")

snd = {c["name"]: c["id"] for c in children(MIX)}
print("sounds", len(snd))
for i, m in SEL:
    r = call("ak.wwise.core.object.create", {
        "parent": EVT, "type": "Event", "name": f"Play_karim_{i}", "onNameConflict": "replace",
        "children": [{"type": "Action", "name": "", "@ActionType": 1, "@Target": snd[f"karim_{i}"]}]})
    if "id" not in r:
        print("EVENT FAILED", i, r)
r = call("ak.wwise.core.object.create", {"parent": BNK, "type": "SoundBank", "name": BANK, "onNameConflict": "replace"})
print("bank", r)
r = call("ak.wwise.core.soundbank.setInclusions", {"soundbank": BNK + "\\" + BANK, "operation": "replace",
         "inclusions": [{"object": EVT, "filter": ["events", "structures", "media"]}]})
print("inclusions", r)
print("events", len(children(EVT)), "banks", [c["name"] for c in children(BNK)])
print("save", call("ak.wwise.core.project.save"))
