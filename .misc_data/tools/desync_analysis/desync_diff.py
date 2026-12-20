#!/usr/bin/env python3
"""Vergleicht zwei Anno-1800-Desync-Reports (report.bin) von Host und Client.

Aufruf:  python3 desync_diff.py host_report.bin client_report.bin [--all] [--context N]

Zeigt, wo die Sim-Traces der beiden Peers abweichen (mit Einfuegungen/Loeschungen),
mit der Quellzeile (z. B. propertycommandqueue.cpp(317)) und den Werten.
"""
import re, sys, argparse, struct

HDR = re.compile(r'^([A-Za-z0-9_]+\.cpp\(\d+\))\s+(\S.*?):\s*\W?$')

def tlv_texts(path):
    """Liest die Textsaetze (Typ 0x8001 = Quellzeile, 0x8002 = Meldung) aus dem Report.
    Die 256-Byte-Bloecke (Typ 0x8003: Callstack/Adressen) werden ignoriert, weil sie
    auf jedem Rechner anders aussehen (ASLR, Wine/Windows) und nichts mit dem Sim-Zustand zu tun haben."""
    data = open(path, 'rb').read()
    out, o, n = [], 0, len(data)
    while o + 8 <= n:
        ln, tp = struct.unpack_from('<II', data, o)
        if tp in (0x8001, 0x8002) and 1 <= ln < 600 and o + 8 + ln <= n:
            raw = data[o + 8:o + 8 + ln]
            if all(32 <= c < 127 or c in (0, 9, 10, 13) for c in raw):
                out.append((tp, raw.rstrip(b'\x00').decode('latin1').replace('\r', '').strip()))
                o += 8 + ln
                continue
        o += 1
    return out

def records(path):
    """Liste von (gt, header, text)."""
    recs, cur, gt = [], None, None
    for tp, s in tlv_texts(path):
        if tp == 0x8001:
            m = HDR.match(s) or re.match(r'^(\S+)\s*(.*)$', s)
            cur = [(m.group(1) + ' ' + m.group(2)).strip(), []]
            recs.append((gt, cur))
        elif cur is not None:
            cur[1].append(s)
            g = re.match(r'^GT (\d+)$', s)
            if g:
                gt = int(g.group(1))
    return [(g, h, ' | '.join(t).strip()) for g, (h, t) in recs]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('host'); ap.add_argument('client')
    ap.add_argument('--all', action='store_true', help='alle Abweichungen statt nur der ersten')
    ap.add_argument('--context', type=int, default=3)
    ap.add_argument('--after', type=int, default=8, help='Eintraege nach der Abweichung')
    a = ap.parse_args()

    A, B = records(a.host), records(a.client)
    print(f'Host: {len(A)} Eintraege, Client: {len(B)} Eintraege')
    ga = sorted({g for g, _, _ in A if g}); gb = sorted({g for g, _, _ in B if g})
    print(f'GT Host {ga[:1]}..{ga[-1:]}  GT Client {gb[:1]}..{gb[-1:]}')

    # an gemeinsamem ersten GT ausrichten
    common = sorted(set(ga) & set(gb))
    if not common:
        print('Kein gemeinsamer Tick - Reports stammen nicht vom selben Desync.'); return
    first = common[0]
    A = [r for r in A if r[0] is None or r[0] >= first]
    B = [r for r in B if r[0] is None or r[0] >= first]

    import difflib
    ka = [(r[1], r[2]) for r in A]
    kb = [(r[1], r[2]) for r in B]
    sm = difflib.SequenceMatcher(None, ka, kb, autojunk=False)
    hunks = [op for op in sm.get_opcodes() if op[0] != 'equal']
    if not hunks:
        print('\nKeine Abweichung im Trace - der Unterschied liegt vor dem aufgezeichneten Fenster.')
        return
    limit = len(hunks) if a.all else 1
    print(f'\n{len(hunks)} abweichende Bereiche gefunden, zeige {limit}.')
    for tag, i1, i2, j1, j2 in hunks[:limit]:
        gt = (A[i1][0] if i1 < len(A) else None)
        print(f'\n=== {tag.upper()}: Host-Eintraege {i1}-{i2}, Client-Eintraege {j1}-{j2} (GT {gt})')
        for k in range(max(0, i1 - a.context), i1):
            print('   gleich :', A[k][1].split("::")[-1][:45], '|', A[k][2][:140])
        for k in range(i1, i2):
            print('   NUR HOST  :', A[k][1], '|', A[k][2][:200])
        for k in range(j1, j2):
            print('   NUR CLIENT:', B[k][1], '|', B[k][2][:200])
        print('   --- danach (Host) ---')
        for k in range(i2, min(len(A), i2 + a.after)):
            print('   ', A[k][1].split("::")[-1][:45], '|', A[k][2][:140])
        print('   --- danach (Client) ---')
        for k in range(j2, min(len(B), j2 + a.after)):
            print('   ', B[k][1].split("::")[-1][:45], '|', B[k][2][:140])

if __name__ == '__main__':
    main()
