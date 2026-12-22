from PIL import Image
from make_previews import *
for n in (11,15):
    m,frames,body=load_stage(n)
    bb=body.getchannel('A').getbbox()
    for seq in frames.values():
        for fx in seq:
            b=full_fx(m,fx).getchannel('A').getbbox()
            if b:bb=(min(bb[0],b[0]),min(bb[1],b[1]),max(bb[2],b[2]),max(bb[3],b[3]))
    bb=(max(0,bb[0]-8),max(0,bb[1]-8),min(body.width,bb[2]+8),min(body.height,bb[3]+8))
    board=Image.new('RGB',(1250,525),BG)
    for row,profile in enumerate(PROFILES):
        for col,f in enumerate((0,4,8,12,15)):
            im=full_fx(m,frames[profile][f]);im.alpha_composite(body);im=im.crop(bb)
            im.thumbnail((238,140),Image.Resampling.LANCZOS)
            board.paste(dark(im),(col*250+(250-im.width)//2,row*175+27))
            title(board,(col*250+8,row*175+5),f'A{n:02} {profile} · {f}')
    board.save(VIS/f'pruef_frames_A{n:02}.png')
# A fixed-size battle review at the peak of the one-shot impulse.
pairs=('R01_A02','R04_A05','R08_A08','R10_A11','R12_A15')
board=Image.new('RGB',(810,198*len(pairs)),BG)
for row,pair in enumerate(pairs):
    with Image.open(VIS/f'kampf_{pair}.gif') as gif:
        gif.seek(16)
        board.paste(gif.convert('RGB'),(0,row*198))
board.save(VIS/'pruef_kampf.png')