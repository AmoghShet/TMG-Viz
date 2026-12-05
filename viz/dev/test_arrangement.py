"""The editor's edit operations on a temporary copy of the test's own arrangement (dev/fixtures/arrangement.toml, the
seven-stretch arrangement the checks are written for; the song's file is only checked to be untouched): assign, split, join,
drag (snapped and free), hand-over toggle, undo and redo, settings and note dropped on a look change and restored by
undo, the note kept on the left half of a split; then through the editor's own handlers (hidden window, saving to
another temporary copy): split while paused puts the playhead on the new boundary so the next key acts on the right
half, a click on a boundary without moving changes nothing, and a drag ends where the button came up. Layers: add and
remove, strength up and down with its limits, third refused, base changed to a layer's look, split, undo and redo, and the
keys shift+1-4 and [ ]. Hand-overs with fade_in / fade_out: written and read in time order, kept by every edit except
split (whose new boundary gets neither), the build-up / swap / leave windows and strengths of a real Timeline on the
fixture (the squeezed build-up and leave, three stretches in one picture, a look shared by two stretches, the same look
with other settings, no fades = the looks as before), the refusals (a fade on the first stretch, below 0, no room), the
editor refusing an edit with no room and keeping the fades through its edits, and its strip showing a build-up.
The file on disk is checked after each.  usage: dev/test_arrangement.py"""
import copy
import shutil
import sys
import tempfile
import tomllib
from pathlib import Path
import numpy as np

VIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(VIZ))
import arrangement as A
import params as P

settings = P.load_settings(VIZ / 'timeline.toml')
looks = settings['looks']
song = P.ROOT / settings['files']['arrangement']
song_before = song.read_bytes()
real = VIZ / 'dev/fixtures/arrangement.toml'
before = real.read_bytes()
tmp = Path(tempfile.mkdtemp()) / 'song.toml'
shutil.copy2(real, tmp)
h = A.History(A.load(tmp, looks), tmp, looks)
hits = np.load(P.ROOT / settings['files']['features'])['hits_t']
snap = lambda t: float(hits[np.argmin(np.abs(hits - t))])
n_ok = 0


def disk():
    return tomllib.loads(tmp.read_text())


def check(name, cond):
    global n_ok
    if not cond:
        raise SystemExit(f'FAIL: {name}')
    if disk() != h.a:
        raise SystemExit(f'FAIL: {name}: the file on disk differs from the arrangement in memory')
    n_ok += 1
    print(f'ok  {name}')


st = lambda: h.a['stretch']
n0 = len(st())
# assign: a stretch without settings
note1 = st()[1]['note']
h.apply(A.assign(h.a, 50.0, 'v3')[0])
check('assign 50 s -> v3, its note dropped', st()[1]['look'] == 'v3' and disk()['stretch'][1]['look'] == 'v3' and 'note' not in st()[1])
# assigning the look it already has does nothing
check('assign the same look: no change', not h.apply(A.assign(h.a, 50.0, 'v3')[0]) and len(h.undo_stack) == 1)
# assign drops the stretch's own settings, undo restores them
new, dropped = A.assign(h.a, 100.0, 'v2')
h.apply(new)
check('assign 100 s (lift, has set) -> v2 drops set and note', st()[2]['look'] == 'v2' and 'set' not in st()[2]
      and 'note' not in st()[2] and dropped['set'] == {'drive.kick': 1.0, 'drive.flash': 3.0, 'light.exposure': 0.13}
      and dropped['note'].startswith('lift'))
h.undo()
check('undo restores look v1, its set and its note', st()[2]['look'] == 'v1' and st()[2]['set']['drive.kick'] == 1.0
      and st()[2]['note'].startswith('lift'))
h.redo()
check('redo drops it again', st()[2]['look'] == 'v2' and 'set' not in st()[2])
h.undo()
# split, snapped to a hit
ts = snap(30.0)
h.apply(A.split(h.a, ts))
check(f'split at 30 s snaps to the hit {ts:.3f} s, new hand-over 0.6 s, look kept, note on the left half only',
      len(st()) == n0 + 1 and st()[1]['start'] == ts and st()[1]['crossover'] == 0.6 and st()[1]['look'] == st()[0]['look']
      and 'note' in st()[0] and 'note' not in st()[1])
# split free (exactly there)
h.apply(A.split(h.a, 31.234))
check('split free at 31.234 s', st()[2]['start'] == 31.234 and len(st()) == n0 + 2)
# drag a boundary, snapped and free, held inside its neighbours
h.apply(A.move_boundary(h.a, 2, snap(35.0)))
check('drag boundary to 35 s, snapped', st()[2]['start'] == snap(35.0))
h.apply(A.move_boundary(h.a, 2, 36.5))
check('drag boundary to 36.5 s, free', st()[2]['start'] == 36.5)
h.apply(A.move_boundary(h.a, 2, 0.0))
check('drag cannot pass the boundary before', st()[2]['start'] == st()[1]['start'] + A.MIN_LENGTH)
h.apply(A.move_boundary(h.a, 2, 999.0))
check('drag cannot pass the boundary after', st()[2]['start'] == st()[3]['start'] - A.MIN_LENGTH)
# join: the stretch at the playhead joins the one before
h.apply(A.merge(h.a, st()[2]['start'] + 0.1))
check('join removes the boundary at the start of the stretch', len(st()) == n0 + 1)
# hand-over toggle
x0 = st()[1]['crossover']
h.apply(A.toggle_handover(h.a, 33.0))
check('hand-over: mix -> cut', x0 == 0.6 and st()[1]['crossover'] == 0.0)
h.apply(A.toggle_handover(h.a, 33.0))
check('hand-over: cut -> mix', st()[1]['crossover'] == 0.6)
# undo everything, then redo everything
k = len(h.undo_stack)
while h.undo():
    pass
check('undo all: the file equals the original', tmp.read_bytes() == before and h.a == tomllib.loads(before.decode()))
for _ in range(k):
    h.redo()
check('redo all: back to the last state', len(st()) == n0 + 1 and st()[1]['crossover'] == 0.6)
# refusals
for name, op in (('split too close to a boundary', lambda: A.split(h.a, st()[1]['start'] + 0.05)),
                 ('join at the first stretch', lambda: A.merge(h.a, 1.0)),
                 ('hand-over into the first stretch', lambda: A.toggle_handover(h.a, 1.0))):
    try:
        op()
        raise SystemExit(f'FAIL: {name} was allowed')
    except ValueError:
        check(f'refused: {name}', True)
while h.undo():
    pass
check('undo all restores the first assign\'s note too', st()[1]['note'] == note1)

# --- layers --------------------------------------------------------------------------------------------------------
at = 100.0                                  # the lift stretch (V1 with its own settings)
L = lambda: st()[A.index_at(h.a, at)].get('layers', {})
h.apply(A.toggle_layer(h.a, at, 'v3'))
check('layer: add V3 at 35%', L() == {'v3': 0.35} and disk()['stretch'][A.index_at(h.a, at)]['layers'] == {'v3': 0.35})
check('layer: its own look does nothing', not h.apply(A.toggle_layer(h.a, at, 'v1')))
for _ in range(20):
    h.apply(A.layer_strength(h.a, at, 'v3', A.STEP))
check('layer: strength up stops at 100%', L() == {'v3': 1.0})
for _ in range(30):
    h.apply(A.layer_strength(h.a, at, 'v3', -A.STEP))
check('layer: strength down stops at 5%', L() == {'v3': 0.05})
h.apply(A.layer_strength(h.a, at, 'v3', 0.3))
h.apply(A.toggle_layer(h.a, at, 'v4'))
check('layer: a second layer (V4)', L() == {'v3': 0.35, 'v4': 0.35} and A.label(st()[A.index_at(h.a, at)]) == 'V1 + V3 35% + V4 35%')
try:
    A.toggle_layer(h.a, at, 'v2')
    raise SystemExit('FAIL: a third layer was allowed')
except ValueError:
    check('layer: a third is refused', True)
new, dropped = A.assign(h.a, at, 'v3')
h.apply(new)
check('layer: base changed to V3 removes the V3 layer, V4 stays', st()[A.index_at(h.a, at)]['look'] == 'v3'
      and L() == {'v4': 0.35} and dropped['layer'] == {'v3': 0.35})
h.undo()
check('layer: undo brings back V1 with both layers and its settings', st()[A.index_at(h.a, at)]['look'] == 'v1'
      and L() == {'v3': 0.35, 'v4': 0.35} and 'set' in st()[A.index_at(h.a, at)])
n_before = len(st())
h.apply(A.split(h.a, snap(105.0)))
i2 = A.index_at(h.a, snap(105.0))
check('layer: split copies the layers to both halves', len(st()) == n_before + 1
      and st()[i2]['layers'] == st()[i2 - 1]['layers'] == {'v3': 0.35, 'v4': 0.35})
h.undo()
h.apply(A.toggle_layer(h.a, at, 'v3'))
check('layer: remove V3', L() == {'v4': 0.35})
h.apply(A.toggle_layer(h.a, at, 'v4'))
check('layer: remove the last layer leaves no layers field', 'layers' not in st()[A.index_at(h.a, at)])
h.undo()
h.redo()
check('layer: undo and redo of a removal', 'layers' not in st()[A.index_at(h.a, at)])
while h.undo():
    pass
check('layer: undo all, the file equals the original again', tmp.read_bytes() == before)

# --- hand-overs with fade_in / fade_out -------------------------------------------------------------------------------
import moderngl
from timeline import Timeline, smoothstep
fx = A.load(real, looks)
text = A.dumps(fx)
lines = text.splitlines()
k1 = lines.index('start = 44.0')
check('fades: written in time order (fade_in, crossover, fade_out) and read back the same',
      tomllib.loads(text) == fx and lines[k1 + 2:k1 + 5] == ['fade_in = 14.545', 'crossover = 0.6', 'fade_out = 5.455']
      and 'fade_in' not in fx['stretch'][5] and 'fade_in' not in lines[lines.index('start = 167.42666666666668') + 2])
fades = lambda s_: {k: s_[k] for k in A.FADES if k in s_}
h.apply(A.assign(h.a, 50.0, 'v3')[0])
h.apply(A.toggle_handover(h.a, 50.0))
h.apply(A.toggle_layer(h.a, 50.0, 'v2'))
h.apply(A.move_boundary(h.a, 1, 45.0))
check('fades: assign, hand-over toggle, layer and drag keep them', fades(st()[1]) == {'fade_in': 14.545, 'fade_out': 5.455}
      and st()[1]['crossover'] == 0.0 and st()[1]['start'] == 45.0)
h.apply(A.split(h.a, 60.0))
check('fades: split leaves them on the left half and gives the new boundary neither',
      fades(st()[1]) == {'fade_in': 14.545, 'fade_out': 5.455} and fades(st()[2]) == {} and st()[2]['crossover'] == A.MIX)
while h.undo():
    pass
check('fades: undo all, the file equals the original again', tmp.read_bytes() == before)
for name, bad in (('fade_in on the first stretch', lambda b: b['stretch'][0].update(fade_in=1.0)),
                  ('fade_out on the first stretch', lambda b: b['stretch'][0].update(fade_out=1.0)),
                  ('fade_out below 0', lambda b: b['stretch'][2].update(fade_out=-0.1)),
                  ('an unknown field', lambda b: b['stretch'][2].update(fade=1.0))):
    b = copy.deepcopy(fx)
    bad(b)
    try:
        A.validate(b, looks)
        raise SystemExit(f'FAIL: {name} was allowed')
    except ValueError:
        check(f'fades refused: {name}', True)
b = copy.deepcopy(fx)
b['stretch'][0]['fade_in'] = 0.0
A.validate(b, looks)
check('fades: 0 on the first stretch is allowed (= absent)', True)

tl = Timeline(settings, fx, moderngl.create_standalone_context(require=410), 64, 36, 1.0)
key = lambda i: tl.keys[i]
lk = lambda i, t: {k: (1.0 if v is None else v) for k, _, v in tl.looks_at(i, t)}
near = lambda x, y: x.keys() == y.keys() and all(abs(x[k] - y[k]) < 1e-9 for k in x)
ok = True
for i in range(1, len(fx['stretch'])):
    e = fx['stretch'][i]
    want_b = (max(tl.from_t[i] - e['fade_in'], tl.land[i - 1]), tl.from_t[i]) if 'fade_in' in e else None
    want_l = (tl.land[i], min(e['fade_out'], tl.from_t[i + 1] - tl.land[i]) if i + 1 < len(tl.entries) else e['fade_out']) \
        if 'fade_out' in e else None
    ok &= tl.build[i] == want_b and tl.leave[i] == want_l
check('fades: build-up = max(S - fade_in, landing before) .. S and leave = L .. min(L + fade_out, next S) on every '
      'hand-over, none where absent', ok and tl.build[5] is None and tl.leave[5] is None)
b0, b1 = tl.build[1]
check(f'fades: build-up into 44 s ({b0:.2f}-{b1:.2f} s) not squeezed, V1 at smoothstep strength in the V4 picture',
      abs((b1 - b0) - 14.545) < 1e-9 and lk(0, b0) == {key(0): 1.0} and near(lk(0, (b0 + b1) / 2), {key(0): 1.0, key(1): 0.5})
      and abs(lk(0, b0 + 0.25 * (b1 - b0))[key(1)] - smoothstep(0.25)) < 1e-12)
mid = (tl.from_t[1] + tl.land[1]) / 2
check('fades: in the swap both pictures hold both looks at full', lk(0, mid) == {key(0): 1.0, key(1): 1.0}
      and lk(1, mid) == {key(1): 1.0, key(0): 1.0} and len(tl.sections_at(mid)) == 2)
l0, d = tl.leave[1]
check(f'fades: leave after 44 s ({l0:.2f}-{l0 + d:.2f} s): V4 at 1 - smoothstep, gone at its end',
      abs(d - 5.455) < 1e-12 and near(lk(1, l0 + d / 2), {key(1): 1.0, key(0): 0.5}) and lk(1, l0 + d) == {key(1): 1.0})
check('fades: the same look with other settings is another look and is drawn (V1 into V1 with its own settings)',
      key(1) != key(2) and key(2) in lk(1, (tl.build[2][0] + tl.build[2][1]) / 2))
check(f'fades: squeezed leave after 124 s ends where the cut into 127.5 s starts ({tl.leave[3][0] + tl.leave[3][1]:.3f} s)',
      tl.leave[3][1] < 5.455 and abs(tl.leave[3][0] + tl.leave[3][1] - tl.from_t[4]) < 1e-9 and tl.from_t[4] == 127.5)
check(f'fades: squeezed build-up into 127.5 s takes the whole stretch before it (from its landing {tl.land[3]:.3f} s)',
      tl.build[4] == (tl.land[3], 127.5))
t3 = tl.land[3] + 0.5 * tl.leave[3][1]
check(f'fades: at {t3:.2f} s the V4 picture holds three stretches\' looks (V1 leaving, V2 arriving), nothing else',
      tl.sections_at(t3) == [(3, 1.0)] and set(lk(3, t3)) == {key(3), key(2), key(4)}
      and tl.keys_at(t3) == {key(3), key(2), key(4)})
v3 = ('v3', '{}')
l0, d = tl.leave[6]
check('fades: V3 is the stretch before\'s base and a 35% layer after: leaving, it takes the larger strength, never below 35%',
      key(5) == v3 and abs(lk(6, l0 + 0.2 * d)[v3] - (1 - smoothstep(0.2))) < 1e-9 and lk(6, l0 + 0.9 * d)[v3] == 0.35
      and lk(6, l0 + d)[v3] == 0.35)
bb = tl.build[6]
check('fades: arriving, V4 builds up in the V3 picture, its V3 layer is not added to V3 itself',
      near(lk(5, (bb[0] + bb[1]) / 2), {v3: 1.0, key(6): 0.5}))
t5 = (tl.land[5] + tl.build[6][0]) / 2
check('fades: no fades: the looks drawn are the stretch\'s own, as before', tl.looks_at(5, t5) == tl.looks_of(5)
      and tl.build[5] is None)
# no room: stretch 127.5 s moved to 124.2 s with a 1-bar swap starts its hand-over before 124 s has landed
for want in A.FADES:
    c = copy.deepcopy(fx)
    c['stretch'][4].update(start=124.2, crossover=1.818)
    for k in A.FADES:
        c['stretch'][3].pop(k, None)
        c['stretch'][4].pop(k, None)
    c['stretch'][4 if want == 'fade_in' else 3][want] = 14.545 if want == 'fade_in' else 5.455
    entries_before = tl.entries
    try:
        tl.set_arrangement(c)
        raise SystemExit(f'FAIL: {want} without room was allowed')
    except ValueError as err:
        check(f'fades refused by the timeline: {want} with no room ({err}); the arrangement before stays set',
              want in str(err) and tl.entries is entries_before)
no_room = c
tl.set_arrangement(fx)

# --- through the editor's own handlers, saving to another temporary copy ---------------------------------------------
import glfw
import editor as E
tmp2 = tmp.with_name('song_editor.toml')
shutil.copy2(real, tmp2)
ed = E.Editor(54.0, visible=False, save=True, arrangement_path=tmp2, backup=False)
h = ed.history
tmp = tmp2
left_before = dict(st()[1])
ed.on_key(ed.window, glfw.KEY_S, 0, glfw.PRESS, 0)
b = [e['start'] for e in st()]
new_b = snap(54.0)
check(f'editor: S paused at 54.000 s splits at the hit {new_b:.3f} s and puts the playhead on it',
      new_b in b and ed.now() == new_b)
ed.on_key(ed.window, glfw.KEY_3, 0, glfw.PRESS, 0)
i = b.index(new_b)
check('editor: then 3 changes the part from the split on (right half), not the part before',
      st()[i]['look'] == 'v3' and st()[i - 1]['look'] == left_before['look'] and st()[i - 1].get('note') == left_before.get('note'))
w, hh = glfw.get_window_size(ed.window)
# a press on a boundary and a release in place (a little off the line, within the grab distance, with a jitter of less
# than the drag threshold) changes nothing, even where snapping that spot would land on a different time
E.glfw.get_key = lambda win, k: glfw.RELEASE
k = next(k for k in range(1, len(st())) if snap(ed.t_of(ed.x_of(st()[k]['start'], w) + 2, w)) != st()[k]['start'])
pos = [ed.x_of(st()[k]['start'], w) + 2, hh - 40]
E.glfw.get_cursor_pos = lambda win: tuple(pos)
start_k, undo_n, file_before = st()[k]['start'], len(h.undo_stack), tmp.read_bytes()
ed.on_mouse(ed.window, glfw.MOUSE_BUTTON_LEFT, glfw.PRESS, 0)
pos[0] += 1.5
ed.on_move(ed.window, pos[0], pos[1])
ed.on_mouse(ed.window, glfw.MOUSE_BUTTON_LEFT, glfw.RELEASE, 0)
check(f'editor: a click on the boundary at {start_k:.3f} s (snapping that spot would give {snap(ed.t_of(pos[0] - 1.5, w)):.3f} s) '
      f'leaves it alone: no edit, no undo entry, file unchanged',
      st()[k]['start'] == start_k and len(h.undo_stack) == undo_n and tmp.read_bytes() == file_before
      and ed.timeline.entries[k]['start'] == start_k)
j = i + 1                                   # the next boundary (87.5 s), dragged
x0 = ed.x_of(st()[j]['start'], w)
pos = [x0 + 1, hh - 40]
E.glfw.get_cursor_pos = lambda win: tuple(pos)
E.glfw.get_key = lambda win, k: glfw.RELEASE
ed.on_mouse(ed.window, glfw.MOUSE_BUTTON_LEFT, glfw.PRESS, 0)
ed.on_move(ed.window, ed.x_of(95.0, w), pos[1])
pos[0] = ed.x_of(100.0, w)                   # the button comes up here, with no move event at this spot
ed.on_mouse(ed.window, glfw.MOUSE_BUTTON_LEFT, glfw.RELEASE, 0)
check(f'editor: a drag ends where the button came up ({snap(100.0):.3f} s, snapped), not at the last move (95 s)',
      abs(st()[j]['start'] - snap(ed.t_of(pos[0], w))) < 1e-9 and abs(st()[j]['start'] - 95.0) > 1.0)
pos[0] = ed.x_of(st()[j]['start'], w)
ed.on_mouse(ed.window, glfw.MOUSE_BUTTON_LEFT, glfw.PRESS, 0)
pos[0] = ed.x_of(101.234, w)
ed.on_mouse(ed.window, glfw.MOUSE_BUTTON_LEFT, glfw.RELEASE, glfw.MOD_ALT)
check(f'editor: an Option drag ends exactly where the button came up ({ed.t_of(pos[0], w):.3f} s)',
      abs(st()[j]['start'] - ed.t_of(pos[0], w)) < 1e-9)
# layers through the handlers: shift+3 adds V3 under the playhead, ] makes it stronger, the title says so
ed.seek(110.0)
ed.on_key(ed.window, glfw.KEY_3, 0, glfw.PRESS, glfw.MOD_SHIFT)
ed.on_key(ed.window, glfw.KEY_RIGHT_BRACKET, 0, glfw.PRESS, 0)
s100 = st()[A.index_at(h.a, 110.0)]
check(f'editor: shift+3 then ] gives {A.label(s100)}; title: {ed.title(110.0, False, 0)[:60]}...',
      s100['layers'] == {'v3': 0.4} and 'V1 + V3 40%' in ed.title(110.0, False, 0))
ed.on_key(ed.window, glfw.KEY_1, 0, glfw.PRESS, glfw.MOD_SHIFT)
check('editor: shift+1 on a V1 stretch does nothing', st()[A.index_at(h.a, 110.0)]['layers'] == {'v3': 0.4})
on_disk = disk()['stretch']
i44, i54, i101 = (A.index_at(h.a, t) for t in (44.1, 54.1, 101.3))
check('editor: the file keeps the fades through its edits; the split\'s new boundary has none',
      fades(on_disk[i44]) == fades(on_disk[i101]) == {'fade_in': 14.545, 'fade_out': 5.455} and fades(on_disk[i54]) == {}
      and on_disk[i101]['start'] == 101.234)
i124 = A.index_at(h.a, 124.1)
bad = copy.deepcopy(h.a)
bad['stretch'][i124 + 1].update(start=124.2, crossover=1.818)
file_before, undo_n, entries_before = tmp.read_bytes(), len(h.undo_stack), ed.timeline.entries
refused = not ed.edit(lambda a_: bad)
check(f'editor: an edit leaving no room for a fade is refused, unsaved ("{ed.message}")',
      refused and 'no room' in ed.message and tmp.read_bytes() == file_before and len(h.undo_stack) == undo_n
      and ed.timeline.entries is entries_before)
b0, b1 = ed.timeline.build[i44]
x, y = int(ed.x_of(b0 + 0.9 * (b1 - b0), 1200)), E.ROWS[1] - 2
with_fades = np.array(ed.draw_strip(1200, 1.0), float)[y, x]
plain = copy.deepcopy(h.a)
for e_ in plain['stretch']:
    for k_ in A.FADES:
        e_.pop(k_, None)
ed.timeline.set_arrangement(plain)
without = np.array(ed.draw_strip(1200, 1.0), float)[y, x]
ed.changed()
v1c = np.array(E.COLORS['v1'], float)
check(f'editor: the strip shows the build-up into 44 s in V1\'s colour (pixel {with_fades.astype(int).tolist()} against '
      f'{without.astype(int).tolist()} without fades, V1 = {v1c.astype(int).tolist()})',
      np.abs(with_fades - v1c).sum() < np.abs(without - v1c).sum() - 60)
glfw.terminate()
if real.read_bytes() != before or song.read_bytes() != song_before:
    raise SystemExit('FAIL: the fixture or the song\'s arrangement file changed')
print(f'{n_ok} checks passed on {tmp}; the fixture and the song\'s arrangement file are untouched')
