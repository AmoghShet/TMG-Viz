"""Every-frame study of option C's centre flares: C minus A isolates the flare (same smoke underneath)."""
import subprocess, sys, json, numpy as np
from scipy import ndimage as ndi
from PIL import Image, ImageDraw
snap, ctoml, cclip, aclip, outdir = sys.argv[1:6]
sys.path.insert(0, snap)
import params as P
pr = P.Params(P.load_settings(ctoml))
cfg = pr.look['drive']; n = len(pr.pulses.t)
fire = np.random.default_rng(pr.look['flame']['seed'] + 2000).uniform(0, 1, n) < cfg['centre_rate']
T0, T1, FPS = 44.0, 54.0, 30
inwin = (pr.pulses.t >= T0 - 0.05) & (pr.pulses.t < T1)
pt, ps, pf = pr.pulses.t[inwin], pr.pulses.s[inwin], fire[inwin]
W, H = 540, 960
def frames(p):
    raw = subprocess.run(['ffmpeg','-v','error','-i',p,'-vf',f'scale={W}:{H}:flags=area','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True,check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
C, A = frames(cclip), frames(aclip)
N = len(C)
lum = lambda f: (f.astype(np.float32) @ np.array([0.2126, 0.7152, 0.0722], np.float32)) / 255
LC, LA = lum(C), lum(A)
D = np.clip(LC - LA, 0, None)
E = np.array([ndi.gaussian_filter(d, 2).clip(0.03, None).sum() - 0.03*W*H for d in D]) / (W*H)   # flare light, compression noise floored out
cy, cx = (H - 1)/2, (W - 1)/2
yy, xx = np.mgrid[0:H, 0:W]
rows = []
for i, (t, s, f) in enumerate(zip(pt, ps, pf)):
    k0 = int(np.ceil((t - T0)*FPS - 0.5)); k0 = max(k0, 0)
    nxt = [u for u in pt[i+1:][pf[i+1:]]]
    kend = min(N, k0 + 12, int((nxt[0] - T0)*FPS) if nxt else N)
    if kend <= k0: continue
    seg = E[k0:kend]; kp = k0 + int(np.argmax(seg)); pk = float(E[kp])
    r = dict(t=float(t), strength=float(s), fired=bool(f), frame=kp, light=pk)
    if f and pk > 2e-4:
        b = ndi.gaussian_filter(D[kp], 5); py, px = np.unravel_index(np.argmax(b), b.shape)
        r.update(dx=(px - cx)/H, dy=(cy - py)/H, off=float(np.hypot(px - cx, py - cy)/H))
        white = C[kp].min(-1) > 217
        lab, _ = ndi.label(white); l = lab[py, px]
        if l == 0:
            near = ndi.maximum_filter(lab, 9)[py, px]; l = near
        if l:
            comp = lab == l
            r['white_area'] = float(comp.mean())
            r['ball_radius'] = float(ndi.distance_transform_edt(comp).max()/H)
            ys, xs = np.where(comp); r['arm_w'] = float((xs.max() - xs.min() + 1)/W); r['arm_h'] = float((ys.max() - ys.min() + 1)/H)
        else:
            r.update(white_area=0.0, ball_radius=0.0, arm_w=0.0, arm_h=0.0)
        # shape of the lit matter itself around the hot spot (arms excluded by a tight window)
        win = (np.hypot(xx - px, yy - py) < 0.06*H)
        w = D[kp]*win; m = w.sum()
        mx, my = (w*xx).sum()/m, (w*yy).sum()/m
        cov = np.array([[(w*(xx - mx)**2).sum(), (w*(xx - mx)*(yy - my)).sum()], [(w*(xx - mx)*(yy - my)).sum(), (w*(yy - my)**2).sum()]])/m
        ev = np.linalg.eigvalsh(cov); r['elong'] = float(np.sqrt(ev[1]/max(ev[0], 1e-9)))
        # how long it is visible, and whether the hot spot moves
        life = [k for k in range(k0, kend) if E[k] > max(0.25*pk, 2e-4)]
        r['life'] = len(life)
        pos = [np.unravel_index(np.argmax(ndi.gaussian_filter(D[k], 5)), (H, W)) for k in life]
        r['drift'] = float(np.hypot(pos[-1][1] - pos[0][1], pos[-1][0] - pos[0][0])/H) if len(pos) > 1 else 0.0
        # was that spot the thickest smoke near the crossing in A on the same frame?
        reach = np.hypot(xx - cx, yy - cy) < 0.2*H
        a = ndi.gaussian_filter(LA[kp], 5)*reach; ay, ax = np.unravel_index(np.argmax(a), a.shape)
        r['to_A_brightest'] = float(np.hypot(px - ax, py - ay)/H)
        r['A_rank'] = float((a[reach] < ndi.gaussian_filter(LA[kp], 5)[py, px]).mean())
    rows.append(r)
json.dump(rows, open(f'{outdir}/c_flares.json', 'w'), indent=1)
fired = [r for r in rows if r['fired']]; vis = [r for r in fired if 'off' in r]
print(f'pulses in the 10 s: {len(rows)}; chosen to fire the centre: {len(fired)}; left a visible flare: {len(vis)}')
print('light on pulses NOT chosen (max):', round(max([r["light"] for r in rows if not r["fired"]] or [0]), 6))
print('\n frame  time   pulse   flare    offset from crossing        white   ball    arms(w x h)   shape  life  moves  dist to   brighter than')
print('               strngth light   right    up     total       area    radius  of frame      elong  frms  while  A peak    % of centre smoke')
for r in vis:
    print(f" {r['frame']:4d}  {r['t']:6.2f}  {r['strength']:.2f}   {r['light']*1e3:6.2f}  {r['dx']:+.3f}  {r['dy']:+.3f}  {r['off']:.3f}      {r['white_area']*100:5.2f}%  {r['ball_radius']:.3f}   {r['arm_w']:.2f} x {r['arm_h']:.2f}   {r['elong']:.2f}   {r['life']:2d}    {r['drift']:.3f}  {r['to_A_brightest']:.3f}     {r['A_rank']*100:3.0f}")
invis = [r for r in fired if 'off' not in r]
print('\nchosen pulses that left nothing visible:', [(r['frame'], round(r['strength'], 2)) for r in invis])
v = lambda k: np.array([r[k] for r in vis])
print('\noffset from the crossing (frame heights): min %.3f median %.3f max %.3f; in frame widths: median %.2f max %.2f' % (v('off').min(), np.median(v('off')), v('off').max(), np.median(v('off'))/0.5625, v('off').max()/0.5625))
print('flares more than 0.02 frame heights off the crossing: %d of %d' % ((v('off') > 0.02).sum(), len(vis)))
print('side: right %d left %d | up %d down %d' % ((v('dx') > 0.01).sum(), (v('dx') < -0.01).sum(), (v('dy') > 0.01).sum(), (v('dy') < -0.01).sum()))
print('flare light: largest / smallest = %.0fx; / median = %.1fx' % (v('light').max()/v('light').min(), v('light').max()/np.median(v('light'))))
print('does pulse strength predict flare light? r = %.2f (all chosen pulses: r = %.2f)' % (np.corrcoef(v('strength'), v('light'))[0, 1], np.corrcoef([r['strength'] for r in fired], [r['light'] for r in fired])[0, 1]))
fr = v('frame'); print('gaps between visible flares (frames):', np.diff(fr).tolist(), '-> seconds min %.2f max %.2f' % (np.diff(fr).min()/30, np.diff(fr).max()/30))
print('life (frames): min %d median %.0f max %d' % (v('life').min(), np.median(v('life')), v('life').max()))
print('frames of the 300 with any flare light:', int((E > 2e-4).sum()), '(%.0f%%)' % ((E > 2e-4).mean()*100))
# sheet: every visible flare, 6 consecutive frames, central crop, ticks mark the frame's centre lines
ch = 420; y0 = (H - ch)//2; tw, th = W//2, ch//2
sheet = Image.new('RGB', (tw*6 + 150, th*len(vis)), (12, 12, 12)); dr = ImageDraw.Draw(sheet)
for j, r in enumerate(vis):
    dr.text((4, j*th + 6), f"f{r['frame']}  {r['t']:.2f}s\noff {r['off']:.3f} H\n({r['dx']:+.3f}, {r['dy']:+.3f})\nlight {r['light']*1e3:.2f}\nlife {r['life']}", fill=(235, 215, 140))
    for q, k in enumerate(range(r['frame'] - 1, r['frame'] + 5)):
        k = min(max(k, 0), N - 1)
        im = Image.fromarray(C[k][y0:y0 + ch]).resize((tw, th), Image.LANCZOS); d2 = ImageDraw.Draw(im)
        for (a, b) in (((tw//2, 0), (tw//2, 5)), ((tw//2, th - 6), (tw//2, th - 1)), ((0, th//2), (5, th//2)), ((tw - 6, th//2), (tw - 1, th//2))): d2.line([a, b], fill=(255, 200, 60))
        sheet.paste(im, (150 + q*tw, j*th))
sheet.save(f'{outdir}/C_every_flare_6_consecutive_frames.jpg', quality=88)
# map: where each flare landed relative to the crossing
M = 520; sc = M/0.3
mp = Image.new('RGB', (M, M), (10, 10, 14)); d = ImageDraw.Draw(mp)
d.line([(M//2, 0), (M//2, M)], fill=(90, 90, 110)); d.line([(0, M//2), (M, M//2)], fill=(90, 90, 110))
rr = 0.1*sc; d.ellipse([M/2 - rr, M/2 - rr, M/2 + rr, M/2 + rr], outline=(60, 60, 80))
for r in vis:
    x, y = M/2 + r['dx']*sc, M/2 - r['dy']*sc; rad = 4 + 26*np.sqrt(r['light']/v('light').max())
    d.ellipse([x - rad, y - rad, x + rad, y + rad], outline=(255, 255, 255)); d.text((x + rad + 2, y - 5), f"f{r['frame']}", fill=(235, 215, 140))
d.text((6, 6), 'where each flare landed; circle size = flare light; ring = 0.1 frame heights', fill=(200, 200, 200))
mp.save(f'{outdir}/C_flare_positions.png')
