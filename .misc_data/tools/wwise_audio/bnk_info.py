import struct, sys, collections
p = sys.argv[1]
d = open(p, "rb").read()
o = 0
names = {1:"Settings",2:"Sound",3:"Action",4:"Event",5:"RanSeqCntr",6:"SwitchCntr",7:"ActorMixer",8:"Bus",9:"LayerCntr",10:"MusicSegment",11:"MusicTrack",12:"MusicSwitch",13:"MusicRanSeq",14:"Attenuation",18:"FxShareSet",19:"FxCustom",20:"AuxBus"}
while o < len(d):
    tag, size = d[o:o+4], struct.unpack_from("<I", d, o+4)[0]
    print(tag, size)
    if tag == b"BKHD":
        print("  version", struct.unpack_from("<I", d, o+8)[0], "bank id", struct.unpack_from("<I", d, o+12)[0])
    if tag == b"HIRC":
        n = struct.unpack_from("<I", d, o+8)[0]; q = o+12
        cnt = collections.Counter()
        for i in range(n):
            t = d[q]; sz = struct.unpack_from("<I", d, q+1)[0]; oid = struct.unpack_from("<I", d, q+5)[0]
            body = d[q+9:q+5+sz]
            cnt[names.get(t, t)] += 1
            if t == 5:
                npl = None
                # walk back: playlist (u16 n + n*8), children (u32 n + n*4), 24 bytes params
                for n_ in range(1, 400):
                    pl = len(body) - (2 + n_*8)
                    ch = pl - (4 + n_*4)
                    if ch >= 24 and struct.unpack_from("<H", body, pl)[0] == n_ and struct.unpack_from("<I", body, ch)[0] == n_:
                        npl = n_; break
                print("  RanSeq id", oid, "size", sz, "children", npl)
                if npl:
                    prm = body[ch-24:ch]
                    loop, lmin, lmax = struct.unpack_from("<HHH", prm, 0)
                    tt, tmin, tmax = struct.unpack_from("<fff", prm, 6)
                    avoid, tmode, rmode, mode, bits = struct.unpack_from("<HBBBB", prm, 18)
                    print("   loopCount", loop, "(0=infinite,1=once)", "transitionTime", tt, "avoidRepeat", avoid, "transitionMode", tmode, "randomMode", rmode, "(0=normal,1=shuffle)", "mode", mode, "(0=random,1=sequence)", "bits", bin(bits), "[b0 weight, b1 resetAtEachPlay, b2 restartBackward, b3 continuous, b4 global]")
                    print("   playlist", [struct.unpack_from("<Ii", body, pl+2+k*8) for k in range(npl)][:4], "...")
            if t == 4:
                na = body[0]
                print("  Event", oid, "actions", [struct.unpack_from("<I", body, 1+4*k)[0] for k in range(na)])
            if t == 3:
                at = struct.unpack_from("<H", body, 0)[0]; tgt = struct.unpack_from("<I", body, 2)[0]
                print("  Action", oid, "type", hex(at), "target", tgt, "rest", body[6:40].hex())
            if t == 7:
                print("  ActorMixer", oid, "size", sz)
            if t == 2 and cnt["Sound"] <= 2:
                plugin, stream = struct.unpack_from("<IB", body, 0)
                print("  Sound", oid, "plugin", hex(plugin), "streamType", stream, "(0=in bank,1/2=streamed)")
            q += 5 + sz
        print("  HIRC counts", dict(cnt))
    o += 8 + size
