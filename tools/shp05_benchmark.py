"""Measure the actual shipyard and combat draw paths in an isolated profile."""
import argparse
import ctypes
import json
import os
from pathlib import Path
import statistics
import sys
import tempfile
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))

def memory():
    if os.name=='nt':
        from ctypes import wintypes
        class Counters(ctypes.Structure):
            _fields_=[('cb',wintypes.DWORD),('faults',wintypes.DWORD),
              *[(k,ctypes.c_size_t) for k in ('peak_ws','ws','peak_paged','paged','peak_nonpaged','nonpaged','pagefile','peak_pagefile','private')]]
        c=Counters();c.cb=ctypes.sizeof(c)
        handle=ctypes.windll.kernel32.GetCurrentProcess
        handle.restype=wintypes.HANDLE
        get_info=ctypes.windll.psapi.GetProcessMemoryInfo
        get_info.argtypes=[wintypes.HANDLE,ctypes.c_void_p,wintypes.DWORD]
        if get_info(handle(),ctypes.byref(c),c.cb):
            return {'working_set':int(c.ws),'private_bytes':int(c.private),'peak_working_set':int(c.peak_ws)}
    try:
        import resource
        return {'max_rss_platform_units':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
    except ImportError:return {}

def stats(values):
    v=sorted(values)
    return {'samples':len(v),'median_ms':round(statistics.median(v),3),
            'p95_ms':round(v[min(len(v)-1,int((len(v)-1)*.95))],3),'max_ms':round(max(v),3)}

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--label',required=True);ap.add_argument('--output',type=Path,required=True)
    ap.add_argument('--frames',type=int,default=12);ap.add_argument('--cycles',type=int,default=3);ap.add_argument('--captures',action='store_true');args=ap.parse_args()
    os.environ.setdefault('SDL_VIDEODRIVER','dummy');os.environ.setdefault('SDL_AUDIODRIVER','dummy')
    with tempfile.TemporaryDirectory(prefix='cs_shp05_bench_',ignore_cleanup_errors=True) as tmp:
        os.environ['CS_DATA_DIR']=tmp
        import pygame
        import ui_kit, main as game_module
        pygame.init();pygame.display.set_mode((960,540));ui_kit.set_screen(960,540)
        screen=ui_kit.begin_frame();game_module.SCREEN=screen
        game=game_module.Game();game.idle_mode=False
        game._werft_stage=pygame.Rect(45,65,620,370)
        start_memory=memory();switches=[];samples={'yard':[],'combat':[]};cycle_memory=[]
        args.output.parent.mkdir(parents=True,exist_ok=True)
        captures=args.output.parent/('captures_'+args.label)
        if args.captures:captures.mkdir(exist_ok=True)
        for cycle in range(args.cycles):
            for h in range(1,13):
                t=time.perf_counter();game.modules.cosmetic_hull=h;game.fortress.set_level(h)
                game.modules.get('kanonen').level=min(15,1+(h-1)*14//11)
                game.modules.get('antrieb').level=min(15,1+(h-1)*14//11)
                game._weapon_runtime_mounts=[]
                switches.append((time.perf_counter()-t)*1000)
                for mode in ('yard','combat'):
                    for i in range(args.frames):
                        game.elapsed=i/12;screen.fill((22,28,40))
                        t=time.perf_counter()
                        if mode=='yard':
                            rect=game._werft_ship_rect(game._werft_stage)
                            game._draw_werft_ship(rect,rect)
                        else:game._draw_world(game.pve,1.0,0,0)
                        samples[mode].append((time.perf_counter()-t)*1000)
                        if args.captures and cycle==0 and h in (1,8,11,12) and (i==0 or (mode=='combat' and i<8)):
                            pygame.image.save(screen,str(captures/f'{mode}_R{h:02d}_{i:02d}.png'))
            cycle_memory.append(memory())
        result={'label':args.label,'pygame':pygame.version.ver,'python':sys.version.split()[0],
                'resolution':[960,540],'frames_per_hull_per_mode':args.frames,'cycles':args.cycles,
                'initial_memory':start_memory,'cycle_memory':cycle_memory,'hull_switch':stats(switches),
                'draw':{k:stats(v) for k,v in samples.items()},'scope':'Actual Pygame draw methods, isolated data, empty combat; includes first-use cache misses.'}
        args.output.write_text(json.dumps(result,indent=2),encoding='utf-8');print(json.dumps(result,indent=2))
        pygame.quit()
        import logging
        logging.shutdown()
if __name__=='__main__':main()
