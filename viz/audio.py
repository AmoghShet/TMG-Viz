"""The song's sound for the live window and the section editor, played in its own process. A Python audio callback in the
picture's process waits on the interpreter lock while frames render, so the sound starves and the clock slows (measured:
0.19x real time with frames rendering back to back, 0.6x in the editor at 30 fps; in its own process: 1.000x). The
audio process writes, for each buffer, which song time is heard at which moment (shared monotonic clock); the picture
reads the clock from that."""
import math
import multiprocessing as mp
import threading
import time

ANCHOR_T, ANCHOR_M, ANCHOR_SEQ, PLAYING, READY = range(5)


def _player(path, commands, state):
    import sounddevice as sd
    import soundfile as sf
    data, sr = sf.read(path, dtype='float32', always_2d=True)
    lock = threading.Lock()
    s = {'pos': 0, 'playing': False, 'seq': 0}

    def callback(out, frames, time_info, status):
        with lock:
            if not s['playing']:
                out.fill(0)
                return
            chunk = data[s['pos']:s['pos'] + frames]
            out[:len(chunk)] = chunk
            out[len(chunk):] = 0
            heard = time.monotonic() + (time_info.outputBufferDacTime - stream.time)
            with state.get_lock():
                state[ANCHOR_T], state[ANCHOR_M], state[ANCHOR_SEQ] = s['pos'] / sr, heard, s['seq']
                s['pos'] += len(chunk)
                if s['pos'] >= len(data):
                    s['playing'] = False
                    state[PLAYING] = 0.0

    stream = sd.OutputStream(samplerate=sr, channels=data.shape[1], dtype='float32', latency='low', callback=callback)
    stream.start()
    state[READY] = len(data) / sr
    while True:
        cmd, t, seq = commands.get()
        if cmd == 'quit':
            break
        with lock:
            s['pos'] = int(min(max(t, 0.0), len(data) / sr - 0.01) * sr)
            s['playing'] = cmd == 'play'
            s['seq'] = seq
    stream.stop()
    stream.close()


class Audio:
    """play/pause, seek and the song clock; the sound itself runs in a child process."""

    def __init__(self, path):
        ctx = mp.get_context('spawn')
        self.state = ctx.Array('d', 5)
        self.commands = ctx.Queue()
        self.proc = ctx.Process(target=_player, args=(path, self.commands, self.state), daemon=True)
        self.proc.start()
        t0 = time.monotonic()
        while self.state[READY] == 0.0:
            if not self.proc.is_alive() or time.monotonic() - t0 > 20:
                raise RuntimeError('the audio process did not start')
            time.sleep(0.01)
        self.duration = self.state[READY]
        self.seq, self.base_t, self.base_m = 0, 0.0, time.monotonic()

    @property
    def playing(self):
        return self.state[PLAYING] == 1.0

    def now(self):
        with self.state.get_lock():
            t, m, seq, playing = self.state[ANCHOR_T], self.state[ANCHOR_M], self.state[ANCHOR_SEQ], self.state[PLAYING]
        if playing != 1.0:
            return self.base_t
        if seq == self.seq and not math.isnan(m):
            return t + (time.monotonic() - m)
        return self.base_t + (time.monotonic() - self.base_m)

    def _send(self, cmd, t):
        self.seq += 1
        self.base_t = min(max(t, 0.0), self.duration - 0.01)
        self.base_m = time.monotonic()
        with self.state.get_lock():
            self.state[PLAYING] = 1.0 if cmd == 'play' else 0.0
        self.commands.put((cmd, self.base_t, self.seq))

    def seek(self, t):
        self._send('play' if self.playing else 'pause', t)

    def toggle(self):
        t = self.now()
        self._send('pause' if self.playing else 'play', t)

    def close(self):
        self.commands.put(('quit', 0.0, 0))
        self.proc.join(timeout=5)
