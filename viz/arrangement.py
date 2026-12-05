"""The song's arrangement: which look plays from when, and the fade to black at the end. It lives in its own file
(files.arrangement in timeline.toml, viz/song.toml), which the section editor rewrites whole after every edit and which
render.py reads for the whole-song timeline.

A stretch: start (s), look (a name under [looks]: the base, at full strength), the hand-over into it (s, in time order:
fade_in = its looks build up inside the picture before it, absent = 0; crossover = the two pictures then mix, ending on
its first pulse, 0 = a hard cut; fade_out = the looks of the stretch before it then leave its picture, absent = 0; the
rules are in timeline.py), set (settings of its base look that differ in this stretch), layers (up to two other looks
drawn into the same light, look name -> strength, 0 < s <= 1, with their settings as in timeline.toml), note.
The edit operations here are pure: each returns a new arrangement and never touches the one it was given."""
import copy
import json
import tomllib
from pathlib import Path

MIX = 0.6          # the hand-over a new boundary gets, and what X toggles to (most existing hand-overs)
MIN_LENGTH = 0.2   # no stretch shorter than this (s)
LAYER = 0.35       # the strength a new layer gets
STEP = 0.05        # strength step, and the faintest a layer can be
MAX_LAYERS = 2
FADES = ('fade_in', 'fade_out')


def load(path, looks):
    with open(path, 'rb') as fh:
        a = tomllib.load(fh)
    validate(a, looks)
    return a


def validate(a, looks):
    if set(a) != {'fade', 'stretch'}:
        raise ValueError(f'arrangement needs exactly fade and [[stretch]], has {sorted(a)}')
    st = a['stretch']
    if not st or st[0]['start'] != 0.0:
        raise ValueError('the first stretch must start at 0')
    if any(st[0].get(k, 0) != 0 for k in FADES):
        raise ValueError('the first stretch has no hand-over: no fade_in or fade_out')
    for s in st:
        if not {'start', 'look', 'crossover'} <= set(s) <= {'start', 'look', 'crossover', *FADES, 'set', 'layers', 'note'}:
            raise ValueError(f'stretch at {s.get("start")} s: fields are start, look, fade_in, crossover, fade_out, set, '
                             f'layers, note')
        layers = s.get('layers', {})
        if len(layers) > MAX_LAYERS:
            raise ValueError(f'stretch at {s["start"]} s: at most {MAX_LAYERS} layers')
        for k, v in layers.items():
            if k not in looks or k == s['look']:
                raise ValueError(f'stretch at {s["start"]} s: layer {k!r} must be another look')
            if not 0 < v <= 1:
                raise ValueError(f'stretch at {s["start"]} s: layer {k} strength must be above 0 and at most 1')
        if s['look'] not in looks:
            raise ValueError(f'stretch at {s["start"]} s: unknown look {s["look"]!r}')
        for k in ('crossover', *FADES):
            if s.get(k, 0) < 0:
                raise ValueError(f'stretch at {s["start"]} s: {k} must be >= 0')
    if any(b['start'] - a_['start'] < MIN_LENGTH - 1e-9 for a_, b in zip(st, st[1:])):
        raise ValueError(f'stretches must be in time order and at least {MIN_LENGTH} s long')
    f = a['fade']
    if len(f) != 2 or not f[0] < f[1]:
        raise ValueError('fade = [start, end] with start < end')


def _value(v):
    if isinstance(v, bool):
        return 'true' if v else 'false'
    if isinstance(v, (int, float)):
        return repr(float(v)) if isinstance(v, float) else str(v)
    if isinstance(v, str):
        return json.dumps(v)
    if isinstance(v, list):
        return '[' + ', '.join(_value(x) for x in v) + ']'
    raise TypeError(f'cannot write {v!r} to the arrangement file')


def dumps(a):
    out = ['# The song\'s arrangement: which look plays where. The section editor (python viz/editor.py) rewrites this',
           '# file whole after every edit; render.py reads it for the whole-song timeline ([look] active = "timeline").',
           '# The hand-over into a stretch, in seconds and time order (fade_in and fade_out absent = 0):',
           '#   fade_in    its looks build up inside the picture before it, ending where the crossover starts;',
           '#   crossover  the picture then changes over to it, ending on its first pulse (0 = a hard cut);',
           '#   fade_out   the looks of the stretch before it then leave its picture (sooner if the next hand-over starts first).',
           '# set: settings of the stretch\'s look that differ here (dropped when the stretch changes look).',
           '',
           f'fade = {_value(a["fade"])}           # the song fades to black over this time, whatever is showing',
           '']
    for s in a['stretch']:
        out += ['[[stretch]]', f'start = {_value(float(s["start"]))}', f'look = {_value(s["look"])}']
        out += [f'fade_in = {_value(float(s["fade_in"]))}'] if 'fade_in' in s else []
        out.append(f'crossover = {_value(float(s["crossover"]))}')
        out += [f'fade_out = {_value(float(s["fade_out"]))}'] if 'fade_out' in s else []
        if s.get('set'):
            out.append('set = { ' + ', '.join(f'{json.dumps(k)} = {_value(v)}' for k, v in s['set'].items()) + ' }')
        if s.get('layers'):
            out.append('layers = { ' + ', '.join(f'{json.dumps(k)} = {_value(float(v))}' for k, v in s['layers'].items()) + ' }')
        if s.get('note'):
            out.append(f'note = {_value(s["note"])}')
        out.append('')
    return '\n'.join(out)


def save(a, path, looks):
    validate(a, looks)
    text = dumps(a)
    if tomllib.loads(text) != a:
        raise ValueError('the arrangement does not survive writing; refusing to save')
    tmp = Path(path).with_suffix('.tmp')
    tmp.write_text(text)
    tmp.replace(path)


def index_at(a, t):
    """The stretch playing at time t (by start; hand-overs mix just before a start)."""
    return max(i for i, s in enumerate(a['stretch']) if s['start'] <= t or i == 0)


def assign(a, t, look):
    """The stretch at t becomes `look`. Its set and note belong to the old look and are dropped.
    Returns (new, {'set': ..., 'note': ...} for what was dropped)."""
    b = copy.deepcopy(a)
    s = b['stretch'][index_at(b, t)]
    if s['look'] == look:
        return b, {}
    dropped = {k: s.pop(k) for k in ('set', 'note') if k in s}
    s['look'] = look
    if look in s.get('layers', {}):
        dropped['layer'] = {look: s['layers'].pop(look)}
        if not s['layers']:
            del s['layers']
    return b, dropped


def split(a, t):
    """A new boundary at t: both halves keep the look and set; the note stays on the left half only (it described the
    stretch before the split); the new hand-over is a MIX, with no fade_in or fade_out."""
    b = copy.deepcopy(a)
    i = index_at(b, t)
    st = b['stretch']
    end = st[i + 1]['start'] if i + 1 < len(st) else float('inf')
    if t - st[i]['start'] < MIN_LENGTH or end - t < MIN_LENGTH:
        raise ValueError(f'a split must leave both halves at least {MIN_LENGTH} s long')
    new = copy.deepcopy(st[i])
    new['start'], new['crossover'] = float(t), MIX
    for k in ('note', *FADES):
        new.pop(k, None)
    st.insert(i + 1, new)
    return b


def toggle_layer(a, t, look):
    """Add `look` as a layer of the stretch at t (at LAYER strength), or remove it if it is one. Nothing for its own look."""
    b = copy.deepcopy(a)
    s = b['stretch'][index_at(b, t)]
    if look == s['look']:
        return b
    layers = s.setdefault('layers', {})
    if look in layers:
        del layers[look]
    elif len(layers) >= MAX_LAYERS:
        raise ValueError(f'a stretch takes at most {MAX_LAYERS} layers')
    else:
        layers[look] = LAYER
    if not layers:
        del s['layers']
    return b


def layer_strength(a, t, look, delta):
    """Change the strength of layer `look` of the stretch at t by delta, kept within STEP ... 1."""
    b = copy.deepcopy(a)
    layers = b['stretch'][index_at(b, t)].get('layers', {})
    if look not in layers:
        raise ValueError(f'{look} is not a layer here')
    layers[look] = round(min(max(layers[look] + delta, STEP), 1.0), 2)
    return b


def label(s):
    """How a stretch reads: its base, and its layers with their strengths."""
    return ' + '.join([s['look'].upper()] + [f'{k.upper()} {round(v * 100)}%' for k, v in s.get('layers', {}).items()])


def merge(a, t):
    """Remove the boundary at the start of the stretch at t: it joins the stretch before (which keeps its look)."""
    b = copy.deepcopy(a)
    i = index_at(b, t)
    if i == 0:
        raise ValueError('the first stretch has no boundary at its start')
    del b['stretch'][i]
    return b


def move_boundary(a, i, t):
    """Move the start of stretch i (i > 0) to t, kept MIN_LENGTH inside its neighbours."""
    b = copy.deepcopy(a)
    st = b['stretch']
    if not 0 < i < len(st):
        raise ValueError('only boundaries between stretches move')
    lo = st[i - 1]['start'] + MIN_LENGTH
    hi = st[i + 1]['start'] - MIN_LENGTH if i + 1 < len(st) else float('inf')
    st[i]['start'] = float(min(max(t, lo), hi))
    return b


def toggle_handover(a, t):
    """The hand-over into the stretch at t: hard cut <-> MIX."""
    b = copy.deepcopy(a)
    i = index_at(b, t)
    if i == 0:
        raise ValueError('the first stretch has no hand-over')
    s = b['stretch'][i]
    s['crossover'] = MIX if s['crossover'] == 0 else 0.0
    return b


class History:
    """The arrangement being edited, with undo and redo. Every change is written to `path` at once (path None: never)."""

    def __init__(self, a, path, looks):
        self.a, self.path, self.looks = a, path, looks
        self.undo_stack, self.redo_stack = [], []

    def apply(self, new):
        validate(new, self.looks)
        if new == self.a:
            return False
        self.undo_stack.append(self.a)
        self.redo_stack.clear()
        self._set(new)
        return True

    def undo(self):
        if not self.undo_stack:
            return False
        self.redo_stack.append(self.a)
        self._set(self.undo_stack.pop())
        return True

    def redo(self):
        if not self.redo_stack:
            return False
        self.undo_stack.append(self.a)
        self._set(self.redo_stack.pop())
        return True

    def _set(self, a):
        self.a = a
        if self.path is not None:
            save(a, self.path, self.looks)
