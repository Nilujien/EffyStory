import sys,glob,subprocess,os,imageio_ffmpeg; from PIL import Image
F=imageio_ffmpeg.get_ffmpeg_exe(); D='./fr/'; O='../media/'; os.makedirs(O,exist_ok=True)
for k in sys.argv[1:]:
    fs=sorted(glob.glob(D+k+'_[0-9]*.png')); T=D+'c'+k; os.makedirs(T,exist_ok=True); [os.remove(x) for x in glob.glob(T+'/*')]
    bg=Image.open(D+k+'_bg.png').convert('RGBA') if k!='5' else None; im=[]
    for f in fs: a=Image.open(f).convert('RGBA'); im.append((Image.alpha_composite(bg,a) if bg else a).convert('RGB'))
    seq=im if k=='5' else im+im[-2:0:-1]; n=len(seq); dur=6 if k=='5' else 5
    ext=seq[-2:]+seq+seq[:3]; r=n/dur
    for i,x in enumerate(ext): x.save(f'{T}/{i:03d}.png')
    im[0].save(O+k+'.jpg',quality=86,optimize=True,progressive=True)
    subprocess.run([F,'-y','-loglevel','error','-framerate',str(r),'-i',T+'/%03d.png','-vf',f'minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,trim=start={2/r}:end={2/r+dur},setpts=PTS-STARTPTS','-c:v','libx264','-crf','23','-preset','slow','-pix_fmt','yuv420p','-movflags','+faststart','-an',O+k+'.mp4'],check=True)
    print(k,n,os.path.getsize(O+k+'.mp4')>>10,'Ko')
