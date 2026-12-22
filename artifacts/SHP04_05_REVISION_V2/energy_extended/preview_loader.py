"""Preview adapter for future integration; the productive renderer is unchanged."""
from pathlib import Path
from functools import lru_cache
import json
import pygame
from modular_ship_renderer import SurfaceCache

ROOT=Path(__file__).resolve().parent/'sheets'
class EnergyLoader:
    """Load only the selected stage/profile; cap decoded and transformed surfaces."""
    def __init__(self, mobile=False, raw_budget=24*1024**2, frame_budget=24*1024**2, raw_cache=None, frame_cache=None):
        self.mobile=mobile
        self.owns_raw=raw_cache is None
        self.owns_frames=frame_cache is None
        self.raw=raw_cache if raw_cache is not None else SurfaceCache(raw_budget)
        self.frames=frame_cache if frame_cache is not None else SurfaceCache(frame_budget)

    @staticmethod
    @lru_cache(maxsize=15)
    def metadata(stage):
        if not 1<=stage<=15:raise ValueError('stage must be 1..15')
        return json.loads((ROOT/f'A{stage:02}'/'metadata.json').read_text(encoding='utf-8'))

    def frame(self,stage,profile,age_s,scale=1.0):
        m=self.metadata(stage)
        if profile not in m['profiles']:raise ValueError('unknown profile')
        if age_s<0 or scale<=0:return None
        index=int(age_s*m['fps'])
        if m['profiles'][profile]['playback']=='once':
            if index>=m['frames']:return None
        else:index%=m['frames']
        key=("energy_extended",stage,profile,index,self.mobile,round(scale,4))
        def create():
            name=m['profiles'][profile]['mobile_sheet' if self.mobile else 'sheet']
            path=ROOT/f'A{stage:02}'/name
            sheet=self.raw.get(str(path),lambda:pygame.image.load(str(path)))
            w,h=m['mobile']['frame_px'] if self.mobile else m['frame_px']
            rect=pygame.Rect((index%m['columns'])*w,(index//m['columns'])*h,w,h)
            image=sheet.subsurface(rect).copy()
            if scale!=1:
                image=pygame.transform.smoothscale(image,(max(1,round(w*scale)),max(1,round(h*scale))))
            return image
        image=self.frames.get(key,create)
        # Position in the unchanged V2 body canvas, expressed in source pixels.
        return image,tuple(m['origin_in_v2_px']),tuple(tuple(p) for p in m['nozzles_in_frame_px'])

    def clear(self):
        for cache,owned in ((self.raw,self.owns_raw),(self.frames,self.owns_frames)):
            if owned:
                cache.clear()
                continue
            for key in list(cache.entries):
                ours=(isinstance(key,tuple) and key and key[0]=='energy_extended')
                ours=ours or (isinstance(key,str) and Path(key).is_relative_to(ROOT))
                if ours:
                    _,size=cache.entries.pop(key)
                    cache.bytes-=size

    def info(self):
        return {'raw':self.raw.info(),'frames':self.frames.info()}