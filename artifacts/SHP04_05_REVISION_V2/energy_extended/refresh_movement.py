"""Re-export just the movement sheets after adjusting their 16-frame cycle."""
from generate_energy import Stage,OUT,W,H,N,Image
for n in range(1,16):
    s=Stage(n);p=OUT/f'A{n:02}'
    full=Image.new('RGBA',(4*W,4*H));small=Image.new('RGBA',(2*W,2*H))
    for f in range(N):
        im=s.frame('movement',f/N)
        full.paste(im,((f%4)*W,(f//4)*H))
        small.paste(im.resize((W//2,H//2),Image.Resampling.LANCZOS),((f%4)*(W//2),(f//4)*(H//2)))
    full.save(p/'movement.png',compress_level=4)
    small.save(p/'movement_mobile.png',compress_level=4)
    print(f'A{n:02} Bewegung exportiert',flush=True)