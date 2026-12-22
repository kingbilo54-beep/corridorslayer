"""Create visual contact sheets of the V3 runtime body frames.

Combat-renderer GIFs are produced by capture_boss_v3_motion.py and
capture_boss_v3_sequences.py. These sheets complement them at pose level.
"""
import os
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
os.environ.setdefault("SDL_VIDEODRIVER","dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT","1")
import pygame
from PIL import Image,ImageDraw
import boss_v3_art as art


def main():
    out=ROOT/"artifacts"/"boss_v3_quality"
    out.mkdir(parents=True,exist_ok=True)
    bosses=list(art._index())
    for label,key in (("locomotion","locomotion"),("breathing","idle"),("death","death")):
        for group in range(4):
            count=9 if label=="death" else 8
            canvas=Image.new("RGB",(count*204,6*166),(14,18,27))
            draw=ImageDraw.Draw(canvas)
            for row,boss in enumerate(bosses[group*3:group*3+3]):
                for phase in (1,2):
                    line=row*2+phase-1
                    frames=art.body_frames(boss,f"phase{phase}/{key}",250)
                    draw.text((8,line*166+4),f"{boss} phase {phase}",fill="white")
                    for i,frame in enumerate(frames):
                        im=Image.frombytes("RGBA",frame.get_size(),pygame.image.tobytes(frame,"RGBA"))
                        im.thumbnail((194,140),Image.Resampling.LANCZOS)
                        canvas.paste(im,(i*204+(204-im.width)//2,line*166+22+(140-im.height)//2),im)
            canvas.save(out/f"{label}_review_{group+1}.jpg",quality=92)
    for group in range(3):
        canvas=Image.new("RGB",(2020,4*154),(14,18,27))
        draw=ImageDraw.Draw(canvas)
        for row,boss in enumerate(bosses[group*4:group*4+4]):
            frames=art.body_frames(boss,"transition/transformation",250)
            draw.text((8,row*154+4),boss,fill="white")
            for i,frame in enumerate(frames):
                im=Image.frombytes("RGBA",frame.get_size(),pygame.image.tobytes(frame,"RGBA"))
                im.thumbnail((196,129),Image.Resampling.LANCZOS)
                canvas.paste(im,(i*202+(202-im.width)//2,row*154+23+(129-im.height)//2),im)
        canvas.save(out/f"transformation_review_{group+1}.jpg",quality=92)
    print("Runtime pose contacts written",flush=True)


if __name__=="__main__":
    main()
