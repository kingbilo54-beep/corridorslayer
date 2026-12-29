"""Rendering for V2 actions and independent effects; no gameplay writes."""
from champion_presentation import frame
from champion_assets import load_sheets
from math import atan2, degrees, hypot
import pygame


def draw_v2(screen, actions, runtime, ship, transform, scale):
    def draw(key, clip, t, pos, size, loop=False, opacity=1.):
        spec = load_sheets(key).get(clip)
        if spec is None:
            return
        image = frame(key, clip, t, max(8,int(size*scale)), loop=loop)
        if image is None:
            return
        if opacity < 1:
            image = image.copy()
            image.set_alpha(max(0,min(255,int(255*opacity))))
        x,y = transform(*pos)
        screen.blit(image,(int(x-image.get_width()*spec.anchor[0]),
                           int(y-image.get_height()*spec.anchor[1])))
    sx,sy = ship
    offsets={"ingenieur":(-35,-34), "lyra":(0,-54), "nova":(24,-43),
             "kuroi":(-20,-30), "lunara":(-43,-14), "solaris":(18,-12)}
    def beam(key, clip, t, start, end):
        image=frame(key,clip,t,128,loop=True)
        if image is None:
            return
        x1,y1=transform(*start); x2,y2=transform(*end)
        length=hypot(x2-x1,y2-y1)
        if length < 1:
            return
        image=pygame.transform.smoothscale(image,(max(1,int(length)),max(2,int(24*scale))))
        image=pygame.transform.rotate(image,-degrees(atan2(y2-y1,x2-x1)))
        screen.blit(image,image.get_rect(center=((x1+x2)/2,(y1+y2)/2)))
    for a in actions:
        if not hasattr(a,"spec"):
            continue
        key,t,kind = a.key,a.age,a.spec["kind"]
        target = a.target
        tx,ty = (target.x,target.y) if target is not None else (sx+100,sy)
        if t < .3:
            draw(key,"summon_effect",t,(sx-20,sy-22),95)
        ox,oy=offsets.get(key,(-25,-30))
        pos=(sx+ox,sy+oy)
        clip,local = "ability",t
        if key=="nova":
            if t<1.5: clip,local="ascend",t
            elif t<3.5: clip,local="airborne_attack",t-1.5
            else: clip,local="descend",t-3.5
        elif key=="kuroi":
            if t<1.5: clip,local="ascend",t
            elif t<2.5: clip,local="dash_forward",t-1.5
            elif t<4.5: clip,local="attack_combo",t-2.5
            elif t<5.833333: clip,local="finishing_strike",t-4.5
            elif t<6.833333: clip,local="dash_return",t-5.833333
            else: clip,local="descend",t-6.833333
            approach=max(0.,min(1.,t-1.5, (6.833333-t)))
            pos=(pos[0]+(tx-22-pos[0])*approach,pos[1]+(ty-25-pos[1])*approach)
            if 2.5<=t<4.5: draw(key,"slash_effect",t-2.5,(tx-12,ty),75,True)
            if 4.5<=t<5.833333: draw(key,"execution_effect",t-4.5,(tx-12,ty),85)
        elif key=="lunara":
            clip={"crescent":"lunar_crescent_cast","eclipse":"eclipse_cast","moonfall":"moonfall_cast"}[kind]
        elif key=="solaris":
            clip={"solar":"solar_judgment_cast","radiance":"divine_radiance_cast","arsenal":"heavens_arsenal_cast"}[kind]
        body_duration=a.spec["duration"]
        fade=min(1., max(0.,(body_duration-t)/.22))
        if t < body_duration:
            draw(key,clip,local,pos,90,opacity=fade)
        if key=="ingenieur":
            draw(key,"repair_drone",t,(sx+20,sy-23),35,True)
            draw(key,"repair_beam",t,(sx+8,sy-10),42,True)
        elif key=="lyra":
            draw(key,"critical_buff",t,(sx,sy),64,True)
        elif kind=="eclipse":
            draw(key,"eclipse_sphere",t,pos,44,True)
        elif kind=="moonfall":
            draw(key,"moonfall_circle",t,(tx,ty),85,True)
            for when,_ in a.spec["events"]:
                if 0 < when-t <= .25:
                    p=1-(when-t)/.25
                    draw(key,"moonfall_projectile",t,(tx,ty-80*(1-p)),38,True)
        elif kind=="solar":
            draw(key,"solar_sphere_charge",t,pos,45,True)
        elif kind=="radiance":
            draw(key,"divine_radiance_rings",t,pos,55,True)
        elif kind=="arsenal":
            draw(key,"heavens_arsenal_formation",t,pos,65,True)
    clips={"plasma":"attack_projectile","crescent":"lunar_crescent_projectile",
           "eclipse":"eclipse_sphere","solar":"solar_sphere_projectile",
           "arsenal":"celestial_spear_projectile"}
    for shot in runtime.shots:
        draw(shot.key,clips[shot.kind],shot.age,shot.pos,38,True)
    for key,clip,pos,t,end in runtime.effects:
        if clip=="divine_radiance_beam":
            ox,oy=offsets["solaris"]
            beam(key,clip,t,(sx+ox,sy+oy),pos)
        else:
            draw(key,clip,t,pos,70,opacity=min(1.,(end-t)/.2))
    if runtime.crit_until>runtime.clock:
        draw("lyra","critical_buff",runtime.clock,(sx,sy),64,True)
        target=runtime.crit_target
        if target is not None and target.hp>0:
            draw("lyra","targeting_overlay",runtime.clock,(target.x,target.y),70,True)
            draw("lyra","targeting_pulse",runtime.clock,(target.x,target.y),60,True)
    if runtime.kuroi_bonus_until>runtime.clock:
        draw("kuroi","aura_effect",runtime.clock,(sx,sy),55,True)
