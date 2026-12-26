"""bake or check without an open Blender: blender -b --factory-startup -P headless.py -- <work> <this folder> bake|poke|holes|outside"""
import sys,runpy,json,time
W=sys.argv[sys.argv.index('--')+1]; T=sys.argv[sys.argv.index('--')+2]; sys.path.insert(0,T); g=runpy.run_path(T+'/bake.py')
mode=sys.argv[sys.argv.index('--')+3]
if mode=='bake': g['setup'](W); g['bake'](W)
else:
    g['setup'](W,full=True)
    if mode=='poke': b,n=g['poking'](); print('POKING',len(b),n,b[:12])
    if mode=='holes': b,n=g['holes'](); print('HOLES',len(b),n,b[:6])
    if mode=='outside': b,n=g['outside'](); print('OUTSIDE',len(b),n,b[:12])
