# Makes the Orient music bank follow the game's own Wwise states instead of trigger-posted Play/Stop events.
#
#   python music_state_patch.py <shipped 626769978.bnk> <reference BackgroundMusic.bnk> <out.bnk>
#
# The music project (Z:\Wwise\RttOMusic) is not in the repo, so the 11 tracks can't be regenerated. Instead:
#   - project .misc_data/data/sound/wwise/Anno1800_wwise_Project_5music holds only the structure
#       SFX Mixxer > Orient_Music_Screen (switch container on state group ST_screen: in_game, in_pause,
#       in_camera_sequence, in_questbook) > Orient_Music_Region (switch container on ST_region: Natoncy_Orient)
#       > Background Music (empty stand-in with the shipped container's ShortID)
#     and the events. ST_screen / ST_region and their states are named like the game's, so their IDs (FNV-1 of
#     the lowercase name) are the ones the engine sets through MetaSoundConfig 9899005.
#   - this script takes the sounds, the Random Container, the mixer and the media of the shipped bank and puts
#     the two switch containers, the actions and the events of the reference bank around them.
# Result: Play_Background_Music is posted once; Wwise then plays the music only while the local player is in
# the Orient and in the game view, and silences it on the world map, in menus, newspapers and loading screens.
import struct, sys

T = {2: "Sound", 3: "Action", 4: "Event", 5: "RanSeqCntr", 6: "SwitchCntr", 7: "ActorMixer", 14: "Attenuation"}

def chunks(d):
    o = 0
    while o < len(d):
        tag, size = d[o:o + 4], struct.unpack_from("<I", d, o + 4)[0]
        yield tag, d[o + 8:o + 8 + size]
        o += 8 + size

def hirc(d):
    for tag, body in chunks(d):
        if tag == b"HIRC":
            n = struct.unpack_from("<I", body, 0)[0]
            q = 4
            for _ in range(n):
                t = body[q]
                sz = struct.unpack_from("<I", body, q + 1)[0]
                oid = struct.unpack_from("<I", body, q + 5)[0]
                yield t, oid, bytearray(body[q:q + 5 + sz])
                q += 5 + sz
            assert q == len(body), "HIRC size mismatch"

def u32(v):
    return struct.pack("<I", v)

def main(shipped_path, ref_path, out_path):
    shipped = open(shipped_path, "rb").read()
    ref = open(ref_path, "rb").read()
    s_objs = list(hirc(shipped))
    r_objs = list(hirc(ref))

    def one(objs, typ):
        x = [o for o in objs if o[0] == typ]
        assert len(x) == 1, (T[typ], len(x))
        return x[0]

    if any(o[0] == 6 for o in s_objs):
        sys.exit("shipped bank already has switch containers: patch the original bank, not a patched one")

    _, rc_id, rc = one(s_objs, 5)
    _, mix_id, mix = one(s_objs, 7)
    _, r_rc_id, r_rc = one(r_objs, 5)
    _, r_mix_id, r_mix = one(r_objs, 7)
    assert rc_id == r_rc_id, "reference Random Container must carry the shipped ShortID"
    assert mix_id == r_mix_id, "reference mixer must carry the shipped ShortID"
    switches = [o for o in r_objs if o[0] == 6]
    assert len(switches) == 2
    # reference order is child first: inner (parent = outer), outer (parent = mixer)
    inner, outer = switches
    PARENT = 9 + 7                      # object header (type, size, id) + fx/attachment/bus bytes of NodeBaseParams
    assert inner[2][PARENT:PARENT + 4] == u32(outer[1])
    assert outer[2][PARENT:PARENT + 4] == u32(mix_id)
    assert r_rc[PARENT:PARENT + 4] == u32(inner[1])

    # Random Container: mixer -> inner switch container
    assert rc[PARENT:PARENT + 4] == u32(mix_id)
    rc[PARENT:PARENT + 4] = u32(inner[1])
    # mixer: its only child is now the outer switch container
    assert mix[-8:] == u32(1) + u32(rc_id) and r_mix[-8:] == u32(1) + u32(outer[1])
    mix[-4:] = u32(outer[1])

    out = [o[2] for o in s_objs if o[0] == 2]                 # 11 sounds, untouched
    out += [rc, inner[2], outer[2], mix]
    tail = [o for o in r_objs if o[0] in (3, 4)]              # actions + events as generated
    for t, oid, raw in tail:
        if t == 3:
            assert raw[11:15] == u32(outer[1]), "action must target the outer switch container"
    assert sorted(o[1] for o in tail if o[0] == 4) == sorted(o[1] for o in s_objs if o[0] == 4), "event IDs changed"
    out += [o[2] for o in tail]

    ids = [struct.unpack_from("<I", o, 5)[0] for o in out]
    assert len(ids) == len(set(ids)), "duplicate object id"
    body = u32(len(out)) + b"".join(bytes(o) for o in out)

    res = b""
    for tag, cb in chunks(shipped):
        if tag == b"HIRC":
            cb = body
        res += tag + u32(len(cb)) + cb
    open(out_path, "wb").write(res)
    print("objects %d -> %d, HIRC %d bytes, bank %d -> %d bytes" % (len(s_objs), len(out), len(body), len(shipped), len(res)))
    print("outer switch container %d (ST_screen), inner %d (ST_region), music %d" % (outer[1], inner[1], rc_id))

if __name__ == "__main__":
    main(*sys.argv[1:4])
