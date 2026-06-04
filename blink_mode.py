import sys, time, threading, datetime, csv, math, collections, difflib, json, re
import cv2, mediapipe as mp, numpy as np, pyttsx3

from PyQt5.QtWidgets import (
    QApplication, QWidget, QLabel, QTextEdit, QPushButton,
    QHBoxLayout, QVBoxLayout, QMessageBox, QSlider, QCheckBox,
    QFrame, QFileDialog, QGroupBox, QGridLayout, QTabWidget,
    QTableWidget, QTableWidgetItem, QHeaderView, QSizePolicy,
    QProgressBar, QSpinBox, QDoubleSpinBox, QComboBox, QSplitter,
    QScrollArea, QListWidget, QListWidgetItem
)
from PyQt5.QtGui  import (
    QImage, QPixmap, QTextCursor, QFont, QColor, QPalette,
    QPainter, QBrush, QPen, QLinearGradient, QRadialGradient,
    QFontDatabase, QIcon, QKeySequence
)
from PyQt5.QtCore import (
    QTimer, Qt, QPropertyAnimation, QEasingCurve,
    pyqtSignal, QObject, QRect, QPointF, QRectF, QSize,
    QThread
)

# ─────────────────────────────────────────────────────────────────
#  MORSE DICTIONARY  (bi-directional)
# ─────────────────────────────────────────────────────────────────
MORSE: dict[str, str] = {
    ".-":"A","-...":"B","-.-.":"C","-..":"D",".":"E","..-.":"F",
    "--.":"G","....":"H","..":"I",".---":"J","-.-":"K",".-..":"L",
    "--":"M","-.":"N","---":"O",".--.":"P","--.-":"Q",".-.":"R",
    "...":"S","-":"T","..-":"U","...-":"V",".--":"W","-..-":"X",
    "-.--":"Y","--..":"Z","-----":"0",".----":"1","..---":"2",
    "...--":"3","....-":"4",".....":"5","-....":"6","--...":"7",
    "---..":"8","----.":"9"
}
CHAR_TO_MORSE = {v: k for k, v in MORSE.items()}

# ─────────────────────────────────────────────────────────────────
#  COLOUR PALETTE
# ─────────────────────────────────────────────────────────────────
C = dict(
    bg="#0d0d1a", panel="#111827", border="#1e3a5f",
    accent="#0ea5e9", red="#ef4444", green="#10b981",
    amber="#f59e0b", purple="#8b5cf6", text="#f1f5f9",
    dim="#64748b", card="#161f2e", teal="#14b8a6",
    pink="#ec4899", orange="#f97316",
)

# ─────────────────────────────────────────────────────────────────
#  QSS
# ─────────────────────────────────────────────────────────────────
QSS = f"""
* {{ font-family:'Segoe UI','Inter','SF Pro Display',Arial,sans-serif; }}
QWidget {{ background:{C['bg']}; color:{C['text']}; font-size:13px; }}
QGroupBox {{
    border:1px solid {C['border']}; border-radius:10px;
    margin-top:10px; padding-top:6px; font-weight:600;
    font-size:12px; color:{C['accent']};
}}
QGroupBox::title {{
    subcontrol-origin:margin; left:12px; top:-1px;
    padding:0 6px; background:{C['bg']};
}}
QTextEdit {{
    background:{C['panel']}; border:1px solid {C['border']};
    border-radius:8px; color:{C['text']}; font-size:14px;
    padding:6px; selection-background-color:{C['accent']};
}}
QPushButton {{
    background:{C['border']}; color:{C['text']}; border:none;
    border-radius:7px; padding:8px 16px; font-weight:600; font-size:13px;
}}
QPushButton:hover  {{ background:{C['accent']}; color:#fff; }}
QPushButton:pressed{{ background:#0284c7; }}
QPushButton#speak  {{
    background:qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 #7c3aed,stop:1 #4f46e5);
    font-size:14px; padding:10px 20px;
}}
QPushButton#speak:hover {{
    background:qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 #8b5cf6,stop:1 #6366f1);
}}
QPushButton#danger {{ background:#7f1d1d; }}
QPushButton#danger:hover {{ background:{C['red']}; }}
QPushButton#export {{ background:#064e3b; }}
QPushButton#export:hover {{ background:{C['green']}; color:#000; }}
QPushButton#calib  {{ background:#1e1b4b; }}
QPushButton#calib:hover  {{ background:{C['purple']}; }}
QPushButton#nlp    {{ background:#134e4a; }}
QPushButton#nlp:hover    {{ background:{C['teal']}; color:#000; }}
QSlider::groove:horizontal {{
    height:6px; background:{C['panel']};
    border-radius:3px; border:1px solid {C['border']};
}}
QSlider::handle:horizontal {{
    background:{C['accent']}; width:16px; height:16px;
    margin:-5px 0; border-radius:8px; border:2px solid {C['bg']};
}}
QSlider::sub-page:horizontal {{
    background:qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 {C['accent']},stop:1 {C['green']});
    border-radius:3px;
}}
QCheckBox::indicator {{
    width:18px; height:18px; border:2px solid {C['border']};
    border-radius:5px; background:{C['panel']};
}}
QCheckBox::indicator:checked {{ background:{C['accent']}; border-color:{C['accent']}; }}
QTabWidget::pane  {{ border:1px solid {C['border']}; border-radius:8px; }}
QTabBar::tab {{
    background:{C['panel']}; color:{C['dim']}; padding:8px 18px;
    border-radius:6px 6px 0 0; margin-right:2px; font-weight:600;
}}
QTabBar::tab:selected {{ background:{C['border']}; color:{C['text']}; }}
QTabBar::tab:hover     {{ background:{C['border']}; color:{C['text']}; }}
QTableWidget {{
    background:{C['panel']}; gridline-color:{C['border']};
    border:none; alternate-background-color:{C['card']};
}}
QTableWidget::item {{ padding:4px 8px; }}
QHeaderView::section {{
    background:{C['border']}; color:{C['text']};
    padding:6px 8px; font-weight:600; border:none;
    border-right:1px solid {C['bg']};
}}
QScrollBar:vertical {{
    background:{C['panel']}; width:8px; border-radius:4px;
}}
QScrollBar::handle:vertical {{
    background:{C['border']}; border-radius:4px; min-height:20px;
}}
QFrame#sep {{ background:{C['border']}; max-height:1px; }}
QLabel#h1 {{ font-size:22px; font-weight:700; color:{C['accent']}; letter-spacing:2px; }}
QLabel#h2 {{ font-size:11px; color:{C['dim']}; }}
QLabel#badge {{
    font-size:11px; font-weight:700; padding:3px 10px; border-radius:10px;
}}
QListWidget {{
    background:{C['panel']}; border:1px solid {C['border']};
    border-radius:8px; color:{C['text']}; font-size:13px;
}}
QListWidget::item:hover {{ background:{C['card']}; }}
QListWidget::item:selected {{ background:{C['border']}; }}
"""

# ─────────────────────────────────────────────────────────────────
#  SOUND ENGINE  — ADSR sine waves
# ─────────────────────────────────────────────────────────────────
_SD_AVAILABLE = False
try:
    import sounddevice as sd
    _SD_AVAILABLE = True
except ImportError:
    pass

def _adsr(samples, sr, a=0.01, d=0.05, s_lv=0.7, r=0.05):
    env = np.ones(samples, dtype=np.float32)
    a_s, d_s, r_s = int(a*sr), int(d*sr), int(r*sr)
    total = a_s + d_s + r_s
    if total > samples:
        sc = samples / total
        a_s, d_s, r_s = int(a_s*sc), int(d_s*sc), int(r_s*sc)
    if a_s > 0: env[:a_s] = np.linspace(0, 1, a_s)
    if d_s > 0: env[a_s:a_s+d_s] = np.linspace(1, s_lv, d_s)
    if r_s > 0: env[samples-r_s:] = np.linspace(s_lv, 0, r_s)
    return env

def _tone(freq, ms, vol=0.28, a=0.01, d=0.04, s_lv=0.75, r=0.06):
    if not _SD_AVAILABLE: return
    sr = 22050; n = int(sr*ms/1000)
    t = np.linspace(0, ms/1000, n, False)
    wave = (np.sin(2*np.pi*freq*t)
           + 0.18*np.sin(2*np.pi*freq*2*t)
           + 0.06*np.sin(2*np.pi*freq*3*t)).astype(np.float32)
    wave *= _adsr(n, sr, a, d, s_lv, r) * vol
    threading.Thread(target=lambda: sd.play(wave, sr, blocking=False) if _SD_AVAILABLE else None, daemon=True).start()

def snd_dot():       _tone(1050, 55,  vol=0.25, a=0.005, r=0.03)
def snd_dash():      _tone(680,  180, vol=0.28, a=0.01,  r=0.06)
def snd_letter():    _tone(1380, 35,  vol=0.18, a=0.003, r=0.02)
def snd_word():
    _tone(480, 90, vol=0.22)
    threading.Timer(0.1, lambda: _tone(600, 90, vol=0.18)).start()
def snd_error():     _tone(220,  280, vol=0.30, a=0.02,  r=0.12)
def snd_backspace():
    _tone(900, 40, vol=0.2, r=0.02)
    threading.Timer(0.06, lambda: _tone(700, 40, vol=0.2)).start()
    threading.Timer(0.12, lambda: _tone(500, 60, vol=0.2)).start()
def snd_ready():     _tone(880, 60, vol=0.18, r=0.04)
def snd_mode_switch(): _tone(1200, 80, vol=0.2); threading.Timer(0.1, lambda: _tone(900, 80, vol=0.2)).start()

# ══════════════════════════════════════════════════════════════════
#  CONTRIBUTION 1 — ADAPTIVE BLINK CLASSIFIER
#  Personalized EAR threshold via online EMA + fatigue tracking
# ══════════════════════════════════════════════════════════════════
class AdaptiveBlinkClassifier:
    """
    Online adaptive classifier for blink detection.
    Maintains separate EMA for open-eye and closed-eye EAR distributions.
    Detects fatigue by tracking drift in the open-eye baseline.
    Computes a confidence score for each classification decision.
    """
    HISTORY_LEN = 120   # frames (~4s at 30fps)
    IBI_WINDOW  = 10    # inter-blink intervals to track

    def __init__(self, initial_threshold: float = 0.035):
        self.threshold    = initial_threshold
        self._open_ema    = initial_threshold * 2.2   # estimated open EAR
        self._closed_ema  = initial_threshold * 0.6   # estimated closed EAR
        self._alpha_slow  = 0.005   # EMA learning rate for baseline
        self._alpha_fast  = 0.05    # EMA learning rate for fast adaptation
        self._ear_buffer  = collections.deque(maxlen=self.HISTORY_LEN)
        self._blink_times = collections.deque(maxlen=self.IBI_WINDOW)
        self._dur_buffer  = collections.deque(maxlen=20)   # blink durations
        self._fatigue_score = 0.0   # 0..1

        # Per-session stats
        self.total_blinks   = 0
        self.dot_count      = 0
        self.dash_count     = 0
        self.adaptation_log = []    # (timestamp, threshold) pairs for paper

    def update_ear(self, ear: float, is_open: bool):
        """Feed a new EAR sample; update the adaptive model."""
        self._ear_buffer.append((time.time(), ear))
        if is_open:
            self._open_ema = (1 - self._alpha_slow) * self._open_ema + self._alpha_slow * ear
        else:
            self._closed_ema = (1 - self._alpha_fast) * self._closed_ema + self._alpha_fast * ear

        # Recompute midpoint threshold
        new_thr = (self._open_ema + self._closed_ema) / 2.0
        # Smooth threshold change to avoid instability
        self.threshold = 0.92 * self.threshold + 0.08 * new_thr

    def classify_blink(self, dur_ms: float, dot_max_ms: int) -> tuple[str, float]:
        """
        Classify a completed blink as dot or dash.
        Returns (symbol, confidence).
        Confidence = how far the duration is from the dot/dash boundary.
        """
        self._dur_buffer.append(dur_ms)
        self._blink_times.append(time.time())
        self.total_blinks += 1

        if dur_ms <= dot_max_ms:
            self.dot_count += 1
            # Confidence: 1.0 if dur=0, 0.5 at boundary
            conf = 1.0 - (dur_ms / dot_max_ms) * 0.5
            return '.', round(conf, 3)
        else:
            self.dash_count += 1
            # Confidence: 0.5 at boundary, grows with duration
            conf = min(0.5 + (dur_ms - dot_max_ms) / dot_max_ms * 0.3, 0.95)
            return '-', round(conf, 3)

    def compute_fatigue(self) -> float:
        """
        Fatigue score 0..1 based on:
        - Trend in open-eye EAR (drooping eyes → lower EAR → fatigue)
        - Increasing inter-blink intervals (cognitive load)
        """
        if len(self._ear_buffer) < 30:
            return 0.0
        # Rolling min of recent open-eye EARs vs baseline
        recent = [e for _, e in list(self._ear_buffer)[-60:]]
        if not recent:
            return 0.0
        recent_mean = np.mean(recent)
        drift = max(0.0, (self._open_ema - recent_mean) / max(self._open_ema, 1e-6))
        self._fatigue_score = 0.8 * self._fatigue_score + 0.2 * min(drift * 5, 1.0)
        return self._fatigue_score

    def get_ibi_stats(self) -> dict:
        """Return inter-blink interval statistics."""
        if len(self._blink_times) < 2:
            return {"mean_ibi": 0, "std_ibi": 0}
        ibis = np.diff(list(self._blink_times))
        return {"mean_ibi": float(np.mean(ibis)), "std_ibi": float(np.std(ibis))}

    def adapt_from_calibration(self, open_mean: float, closed_mean: float):
        """Hard-reset EMA from calibration data."""
        self._open_ema   = open_mean
        self._closed_ema = closed_mean
        self.threshold   = (open_mean + closed_mean) / 2.0
        self.adaptation_log.append((datetime.datetime.now().isoformat(), self.threshold))

# ══════════════════════════════════════════════════════════════════
#  CONTRIBUTION 2 — NLP ERROR CORRECTION + PREDICTION ENGINE
# ══════════════════════════════════════════════════════════════════
class NLPEngine:
    """
    Lightweight NLP layer for Morse error correction and word prediction.

    Components:
    1. Edit-distance Morse correction: unknown Morse → closest valid pattern
    2. Character n-gram model built from common English words
    3. Word prefix completion: top-N candidates given typed prefix
    """

    # Common English words for n-gram training + word completion
    WORD_CORPUS = (
        "the be to of and a in that have it for not on with he as you do at "
        "this but his by from they we say her she or an will my one all would "
        "there their what so up out if about who get which go me when make can "
        "like time no just him know take people into year your good some could "
        "them see other than then now look only come its over think also back "
        "after use two how our work first well way even new want because any "
        "these give day most us hello help yes no please thank stop start end "
        "open close send call message emergency water food hospital doctor need "
        "pain yes okay great done next back home yes no more help please"
    ).split()

    def __init__(self):
        self._bigrams:  dict[str, dict[str, int]] = collections.defaultdict(lambda: collections.defaultdict(int))
        self._trigrams: dict[str, dict[str, int]] = collections.defaultdict(lambda: collections.defaultdict(int))
        self._word_trie: dict = {}
        self._train()

    def _train(self):
        """Build n-gram model from corpus."""
        for word in self.WORD_CORPUS:
            word = word.upper()
            # Word trie for prefix completion
            node = self._word_trie
            for ch in word:
                node = node.setdefault(ch, {})
            node['$'] = word  # terminal

            # Character bigrams + trigrams
            padded = "^" + word + "$"
            for i in range(len(padded) - 1):
                self._bigrams[padded[i]][padded[i+1]] += 1
            for i in range(len(padded) - 2):
                ctx = padded[i:i+2]
                self._trigrams[ctx][padded[i+2]] += 1

    def correct_morse(self, morse: str) -> tuple[str | None, str, float]:
        """
        If morse is unknown, find closest valid Morse code by edit distance.
        Returns (corrected_letter, corrected_morse, confidence).
        """
        if morse in MORSE:
            return MORSE[morse], morse, 1.0

        best_morse, best_letter, best_score = None, None, 0.0
        for valid_morse, letter in MORSE.items():
            # Normalised edit similarity
            sim = difflib.SequenceMatcher(None, morse, valid_morse).ratio()
            if sim > best_score:
                best_score, best_morse, best_letter = sim, valid_morse, letter

        if best_score > 0.5:
            return best_letter, best_morse, round(best_score, 3)
        return None, morse, 0.0

    def predict_words(self, prefix: str, n: int = 3) -> list[str]:
        """Return top-N word completions for a given prefix."""
        prefix = prefix.upper()
        node = self._word_trie
        for ch in prefix:
            if ch not in node:
                return []
            node = node[ch]

        # BFS to collect all completions
        results = []
        queue = collections.deque([node])
        while queue and len(results) < n * 5:
            cur = queue.popleft()
            if '$' in cur:
                results.append(cur['$'])
            for k, v in cur.items():
                if k != '$':
                    queue.append(v)

        # Prefer shorter words; sort by length
        results.sort(key=len)
        return results[:n]

    def next_char_probs(self, context: str, top_n: int = 3) -> list[tuple[str, float]]:
        """Predict probable next characters given context (last 2 chars)."""
        context = context.upper()
        if len(context) >= 2:
            ctx2 = context[-2:]
            dist = self._trigrams.get(ctx2, {})
        elif len(context) == 1:
            dist = self._bigrams.get(context[-1], {})
        else:
            return []

        total = sum(dist.values()) or 1
        sorted_chars = sorted(dist.items(), key=lambda x: x[1], reverse=True)[:top_n]
        return [(ch, cnt/total) for ch, cnt in sorted_chars if ch not in ('$', '^')]

    def word_error_rate(self, reference: str, hypothesis: str) -> float:
        """Compute Word Error Rate for evaluation."""
        ref_words  = reference.upper().split()
        hyp_words  = hypothesis.upper().split()
        if not ref_words:
            return 0.0
        # Dynamic programming edit distance on word lists
        r, h = len(ref_words), len(hyp_words)
        dp = [[0]*(h+1) for _ in range(r+1)]
        for i in range(r+1): dp[i][0] = i
        for j in range(h+1): dp[0][j] = j
        for i in range(1, r+1):
            for j in range(1, h+1):
                if ref_words[i-1] == hyp_words[j-1]:
                    dp[i][j] = dp[i-1][j-1]
                else:
                    dp[i][j] = 1 + min(dp[i-1][j], dp[i][j-1], dp[i-1][j-1])
        return dp[r][h] / max(r, 1)

# ══════════════════════════════════════════════════════════════════
#  CONTRIBUTION 3 — MULTI-MODAL INPUT FUSION
# ══════════════════════════════════════════════════════════════════
class ModalityManager:
    """
    Manages confidence-based switching between input modalities:
      BLINK (primary) → KEYBOARD (fallback) → VOICE (tertiary)

    Confidence model:
    - Blink confidence = rolling average of per-blink classification confidence
    - Falls below LOW_THRESH → switch to KEYBOARD
    - Falls below VERY_LOW   → prompt for VOICE
    """
    MODES      = ["BLINK", "KEYBOARD", "VOICE"]
    LOW_THRESH = 0.55
    HIGH_THRESH= 0.72

    def __init__(self):
        self._mode          = "BLINK"
        self._conf_buffer   = collections.deque(maxlen=10)
        self._avg_conf      = 1.0
        self.mode_log: list[dict] = []   # for paper

    @property
    def current_mode(self) -> str:
        return self._mode

    def push_confidence(self, conf: float) -> str | None:
        """
        Feed a confidence score. Returns new mode name if a switch occurred,
        else None.
        """
        self._conf_buffer.append(conf)
        self._avg_conf = float(np.mean(self._conf_buffer))

        old = self._mode
        if self._avg_conf < self.LOW_THRESH and self._mode == "BLINK":
            self._mode = "KEYBOARD"
        elif self._avg_conf >= self.HIGH_THRESH and self._mode == "KEYBOARD":
            self._mode = "BLINK"

        if self._mode != old:
            self.mode_log.append({
                "ts": datetime.datetime.now().isoformat(),
                "from": old, "to": self._mode, "conf": self._avg_conf
            })
            return self._mode
        return None

    def force_mode(self, mode: str):
        if mode in self.MODES:
            self._mode = mode

    @property
    def avg_confidence(self) -> float:
        return self._avg_conf

# ══════════════════════════════════════════════════════════════════
#  CONTRIBUTION 4 — REAL-TIME EVALUATION ENGINE
# ══════════════════════════════════════════════════════════════════
class EvaluationEngine:
    """
    Tracks all metrics required for paper acceptance:
    - Character-level accuracy
    - Word Error Rate (WER)
    - Latency per blink decision (ms)
    - Blink SNR (signal-to-noise in EAR)
    - Adaptation improvement (threshold stability over time)
    """
    def __init__(self):
        self._latencies:    list[float] = []
        self._char_correct: int = 0
        self._char_total:   int = 0
        self._errors:       int = 0
        self._corrections:  int = 0
        self._session_start = time.time()
        self._timeline:     list[dict] = []   # for analytics chart
        self._ear_open:     list[float] = []
        self._ear_closed:   list[float] = []

    def record_blink(self, latency_ms: float, ear_at_peak: float, is_blink: bool):
        self._latencies.append(latency_ms)
        if is_blink:
            self._ear_closed.append(ear_at_peak)
        else:
            self._ear_open.append(ear_at_peak)

    def record_letter(self, correct: bool, was_corrected: bool = False):
        self._char_total += 1
        if correct:
            self._char_correct += 1
        else:
            self._errors += 1
        if was_corrected:
            self._corrections += 1
        self._snapshot()

    def _snapshot(self):
        self._timeline.append({
            "t":       time.time() - self._session_start,
            "acc":     self.char_accuracy,
            "lat":     self.mean_latency,
            "errors":  self._errors,
        })

    @property
    def char_accuracy(self) -> float:
        return (self._char_correct / max(self._char_total, 1)) * 100

    @property
    def mean_latency(self) -> float:
        return float(np.mean(self._latencies)) if self._latencies else 0.0

    @property
    def p95_latency(self) -> float:
        return float(np.percentile(self._latencies, 95)) if self._latencies else 0.0

    @property
    def blink_snr_db(self) -> float:
        """Signal-to-noise ratio of blink EAR signal."""
        if len(self._ear_open) < 3 or len(self._ear_closed) < 3:
            return 0.0
        signal  = abs(np.mean(self._ear_open) - np.mean(self._ear_closed))
        noise   = (np.std(self._ear_open) + np.std(self._ear_closed)) / 2 + 1e-9
        return float(20 * np.log10(signal / noise))

    def summary(self) -> dict:
        return {
            "char_accuracy_%":   round(self.char_accuracy, 2),
            "mean_latency_ms":   round(self.mean_latency, 2),
            "p95_latency_ms":    round(self.p95_latency, 2),
            "blink_snr_db":      round(self.blink_snr_db, 2),
            "total_chars":       self._char_total,
            "errors":            self._errors,
            "nlp_corrections":   self._corrections,
            "session_s":         round(time.time() - self._session_start, 1),
        }

# ─────────────────────────────────────────────────────────────────
#  UI WIDGETS (reused / enhanced from v2)
# ─────────────────────────────────────────────────────────────────
class PulseRing(QWidget):
    def __init__(self, size=56, parent=None):
        super().__init__(parent)
        self.setFixedSize(size, size)
        self._sz = size; self._state = "idle"; self._pulse = 0.0; self._phase = 0.0
        self._anim = QTimer(self); self._anim.timeout.connect(self._tick); self._anim.start(16)
        self._ring_w = 4

    def set_state(self, s):
        if s != self._state:
            self._state = s
            if s == "blink": self._pulse = 1.0
            self.update()

    def _tick(self):
        self._phase = (self._phase + 0.04) % (2*math.pi)
        if self._pulse > 0: self._pulse = max(0.0, self._pulse - 0.045)
        self.update()

    def paintEvent(self, _):
        p = QPainter(self); p.setRenderHint(QPainter.Antialiasing)
        cx = cy = self._sz / 2; r = self._sz / 2 - self._ring_w - 2
        p.setBrush(QBrush(QColor(C['panel']))); p.setPen(Qt.NoPen)
        p.drawEllipse(QRectF(cx-r-self._ring_w, cy-r-self._ring_w, (r+self._ring_w)*2, (r+self._ring_w)*2))
        base = {"blink": QColor(C['red']), "open": QColor(C['green'])}.get(self._state, QColor(C['accent']))
        glow = QColor(base); glow.setAlpha(int(80 + 60*math.sin(self._phase)))
        if self._pulse > 0:
            pc = QColor(base); pc.setAlpha(int(180*self._pulse))
            p.setPen(QPen(pc, 2)); p.setBrush(Qt.NoBrush)
            p.drawEllipse(QPointF(cx, cy), r + 10*(1-self._pulse), r + 10*(1-self._pulse))
        p.setPen(QPen(base, self._ring_w)); p.setBrush(QBrush(glow))
        p.drawEllipse(QPointF(cx, cy), r, r)
        p.setPen(QPen(QColor(C['text']), 2))
        p.setFont(QFont("Segoe UI", int(self._sz*0.28), QFont.Bold))
        sym = "—" if self._state=="idle" else ("✕" if self._state=="blink" else "○")
        p.drawText(QRectF(0, 0, self._sz, self._sz), Qt.AlignCenter, sym)
        p.end()


class EARGauge(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(36, 160)
        self._ear = 0.0; self._threshold = 0.035; self._max_ear = 0.10
        QTimer(self, timeout=self.update, interval=40).start()

    def set_ear(self, ear): self._ear = ear
    def set_threshold(self, t): self._threshold = t; self.update()

    def paintEvent(self, _):
        p = QPainter(self); p.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height(); pad = 4
        p.setBrush(QBrush(QColor(C['panel']))); p.setPen(QPen(QColor(C['border']), 1))
        p.drawRoundedRect(0, 0, w, h, 6, 6)
        ratio = min(self._ear/self._max_ear, 1.0); bar_h = int((h-pad*2)*ratio); bar_y = h-pad-bar_h
        bar_col = QColor(C['red']) if self._ear < self._threshold else QColor(C['green'])
        grad = QLinearGradient(0, bar_y+bar_h, 0, bar_y)
        grad.setColorAt(0, bar_col.darker(150)); grad.setColorAt(1, bar_col)
        p.setBrush(QBrush(grad)); p.setPen(Qt.NoPen)
        p.drawRoundedRect(pad, bar_y, w-pad*2, bar_h, 3, 3)
        thr_y = int(h-pad-(h-pad*2)*(self._threshold/self._max_ear))
        p.setPen(QPen(QColor(C['amber']), 2, Qt.DashLine)); p.drawLine(0, thr_y, w, thr_y)
        p.setPen(QPen(QColor(C['text']), 1)); p.setFont(QFont("Segoe UI", 8))
        p.drawText(QRectF(0, h-16, w, 14), Qt.AlignCenter, f"{self._ear:.3f}")
        p.end()


class GapTimerArc(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(64, 64); self._progress = 0.0; self._active = False
        QTimer(self, timeout=self.update, interval=40).start()

    def set_progress(self, p, active): self._progress = p; self._active = active

    def paintEvent(self, _):
        p = QPainter(self); p.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height(); m = 6
        p.setPen(QPen(QColor(C['border']), 3)); p.setBrush(Qt.NoBrush)
        p.drawEllipse(m, m, w-m*2, h-m*2)
        if self._active and self._progress > 0:
            col = QColor(C['amber']) if self._progress < 0.8 else QColor(C['green'])
            p.setPen(QPen(col, 4, Qt.SolidLine, Qt.RoundCap))
            p.drawArc(m, m, w-m*2, h-m*2, 90*16, -int(self._progress*360*16))
        p.setPen(QPen(QColor(C['text']), 1)); p.setFont(QFont("Segoe UI", 9))
        p.drawText(QRectF(0, 0, w, h), Qt.AlignCenter,
                   f"{self._progress*100:.0f}%" if self._active else "—")
        p.end()


class MorseSymbolDisplay(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(52); self._morse = ""
        self._anim_timer = QTimer(self); self._anim_timer.timeout.connect(self.update)
        self._anim_timer.start(40); self._phase = 0.0

    def set_morse(self, m): self._morse = m; self.update()

    def paintEvent(self, _):
        p = QPainter(self); p.setRenderHint(QPainter.Antialiasing)
        self._phase = (self._phase + 0.05) % (2*math.pi)
        w, h = self.width(), self.height()
        p.fillRect(0, 0, w, h, QColor(C['panel']))
        if not self._morse: p.end(); return
        dot_r=9; dash_w=28; dash_h=10; gap=8; x=16; cy=h//2
        for i, sym in enumerate(self._morse):
            age = max(0, len(self._morse)-1-i); scale = max(0.6, 1.0-age*0.06)
            alpha = max(80, 255-age*40)
            col = QColor(C['accent'] if sym=='.' else C['green'])
            col.setAlpha(alpha); p.setBrush(QBrush(col)); p.setPen(Qt.NoPen)
            if sym == '.':
                sr = dot_r*scale
                p.drawEllipse(QPointF(x+sr, cy), sr, sr); x += sr*2+gap
            else:
                sw, sh = dash_w*scale, dash_h*scale
                p.drawRoundedRect(QRectF(x, cy-sh/2, sw, sh), sh/2, sh/2); x += sw+gap
        p.end()


# ─────────────────────────────────────────────────────────────────
#  CALIBRATION  (enhanced — stores open/closed EAR for classifier)
# ─────────────────────────────────────────────────────────────────
class CalibrationWindow(QWidget):
    calibration_done = pyqtSignal(float, float, float)

    PHASES = [
        ("👁 Open Eyes",  "Look at camera with eyes WIDE open.\nRelax — don't stare.",  2.5, "open"),
        ("😌 Close Eyes", "Close eyes GENTLY, as if blinking.",                           2.5, "closed"),
        ("👁 Open Again", "Open eyes again — verifying baseline.",                         1.5, "open2"),
    ]

    def __init__(self, cap, face_mesh, parent=None):
        super().__init__(parent)
        self.cap = cap; self.face_mesh = face_mesh
        self.setWindowTitle("Adaptive Calibration Wizard")
        self.setFixedSize(540, 500); self.setStyleSheet(QSS)
        self.phase_idx = 0
        self.buckets = {"open": [], "closed": [], "open2": []}
        self.phase_start = 0.0; self.running = False

        title = QLabel("Adaptive Calibration"); title.setObjectName("h1"); title.setAlignment(Qt.AlignCenter)
        self.instr = QLabel(); self.instr.setAlignment(Qt.AlignCenter); self.instr.setWordWrap(True)
        self.instr.setStyleSheet(f"font-size:15px; color:{C['text']}; padding:6px;")
        self.video_lbl = QLabel(); self.video_lbl.setFixedSize(520, 260)
        self.video_lbl.setAlignment(Qt.AlignCenter)
        self.video_lbl.setStyleSheet("background:#000; border-radius:8px;")
        self.progress = QProgressBar(); self.progress.setTextVisible(False); self.progress.setFixedHeight(8)
        self.phase_lbl = QLabel(""); self.phase_lbl.setAlignment(Qt.AlignCenter)
        self.phase_lbl.setStyleSheet(f"color:{C['dim']}; font-size:11px;")
        self.start_btn = QPushButton("▶ Start Calibration"); self.start_btn.setObjectName("calib")
        self.start_btn.clicked.connect(self._start)

        lay = QVBoxLayout(self); lay.setContentsMargins(10, 10, 10, 10); lay.setSpacing(8)
        for w in [title, self.instr]: lay.addWidget(w)
        lay.addWidget(self.video_lbl, alignment=Qt.AlignHCenter)
        for w in [self.progress, self.phase_lbl, self.start_btn]: lay.addWidget(w)
        self._update_instr()
        self.frame_timer = QTimer(); self.frame_timer.timeout.connect(self._frame); self.frame_timer.start(30)

    def _update_instr(self):
        n, d, _, _ = self.PHASES[self.phase_idx]
        self.instr.setText(f"<b>{n}</b><br>{d}")

    def _start(self):
        self.start_btn.setEnabled(False); self.running = True
        self.phase_idx = 0; self.buckets = {"open": [], "closed": [], "open2": []}
        self.phase_start = time.time(); self._update_instr()

    def _get_ear(self, frame):
        res = self.face_mesh.process(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
        if not res.multi_face_landmarks: return None
        fl = res.multi_face_landmarks[0].landmark
        try:
            r = abs(fl[159].y - fl[145].y); l = abs(fl[386].y - fl[374].y)
            return (r + l) / 2
        except: return None

    def _frame(self):
        ret, frame = self.cap.read()
        if not ret: return
        frame = cv2.flip(frame, 1)
        ear = self._get_ear(frame)
        if ear is not None:
            cv2.putText(frame, f"EAR: {ear:.4f}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (100, 220, 255), 2)
        if self.running:
            nm, _, dur, key = self.PHASES[self.phase_idx]
            elapsed = time.time() - self.phase_start
            frac = min(elapsed/dur, 1.0)
            self.progress.setValue(int(frac*100))
            self.phase_lbl.setText(f"Phase {self.phase_idx+1}/{len(self.PHASES)}: {nm}  —  {dur-elapsed:.1f}s")
            if ear is not None: self.buckets[key].append(ear)
            col = (80, 220, 120) if "open" in key else (80, 120, 220)
            cv2.rectangle(frame, (0, 0), (frame.shape[1], 8), col, -1)
            if elapsed >= dur:
                self.phase_idx += 1
                if self.phase_idx >= len(self.PHASES):
                    self.running = False; self._finish()
                else:
                    self.phase_start = time.time(); self._update_instr()
        h, w, ch = frame.shape
        qimg = QImage(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB).data, w, h, ch*w, QImage.Format_RGB888)
        self.video_lbl.setPixmap(QPixmap.fromImage(qimg).scaled(520, 260, Qt.KeepAspectRatio, Qt.SmoothTransformation))

    def _finish(self):
        open_vals = self.buckets["open"] + self.buckets["open2"]
        closed_vals = self.buckets["closed"]
        if not open_vals or not closed_vals:
            self.instr.setText("❌ Calibration failed. Try again."); self.start_btn.setEnabled(True); return
        open_mean = float(np.mean(open_vals)); closed_mean = float(np.mean(closed_vals))
        thr = (open_mean + closed_mean) / 2.0
        self.instr.setText(
            f"<b style='color:{C['green']}'>✅ Calibration Complete!</b><br>"
            f"Open EAR: <b>{open_mean:.4f}</b>   Closed EAR: <b>{closed_mean:.4f}</b><br>"
            f"Adaptive threshold: <b style='color:{C['amber']}'>{thr:.4f}</b>")
        self.progress.setValue(100)
        self.calibration_done.emit(thr, open_mean, closed_mean)
        QTimer.singleShot(2500, self.close)


# ─────────────────────────────────────────────────────────────────
#  SESSION EVENT
# ─────────────────────────────────────────────────────────────────
class Event:
    __slots__ = ("ts","kind","morse","result","duration_ms","confidence","corrected","mode")
    def __init__(self, kind, morse="", result="", duration_ms=0.0, confidence=1.0, corrected=False, mode="BLINK"):
        self.ts=datetime.datetime.now(); self.kind=kind; self.morse=morse
        self.result=result; self.duration_ms=duration_ms
        self.confidence=confidence; self.corrected=corrected; self.mode=mode


# ─────────────────────────────────────────────────────────────────
#  STATS PANEL
# ─────────────────────────────────────────────────────────────────
class StatsPanel(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._start = time.time()
        self._counts = collections.defaultdict(int)
        grid = QGridLayout(self); grid.setSpacing(6)
        self._labels = {}
        defs = [
            ("⏱ Session","time","00:00"),("👁 Blinks","blinks","0"),
            ("🔤 Letters","letters","0"),("💬 Words","words","0"),
            ("❌ Errors","errors","0"),("🎯 Accuracy","accuracy","—"),
            ("⚡ Latency","latency","—"),("🧠 NLP Fixes","corrections","0"),
        ]
        for i,(lbl,key,default) in enumerate(defs):
            r,c = divmod(i, 2)
            n = QLabel(lbl); n.setStyleSheet(f"color:{C['dim']};font-size:11px;")
            v = QLabel(default); v.setStyleSheet(f"font-size:15px;font-weight:700;color:{C['text']};")
            v.setAlignment(Qt.AlignCenter)
            card = QFrame(); card.setStyleSheet(f"background:{C['card']};border-radius:8px;padding:4px;")
            cl = QVBoxLayout(card); cl.setContentsMargins(8,6,8,6); cl.setSpacing(2)
            cl.addWidget(n, alignment=Qt.AlignCenter); cl.addWidget(v, alignment=Qt.AlignCenter)
            grid.addWidget(card, r, c); self._labels[key] = v
        t = QTimer(self); t.timeout.connect(self._tick); t.start(1000)

    def _tick(self):
        e = int(time.time()-self._start); m,s = divmod(e, 60)
        self._labels["time"].setText(f"{m:02d}:{s:02d}")
        total = self._counts["letters"]+self._counts["errors"]
        self._labels["accuracy"].setText(f"{100*self._counts['letters']/total:.0f}%" if total else "—")

    def record(self, kind, latency_ms=None, corrections=0):
        self._counts[kind] += 1
        if kind in ("dot","dash"): self._counts["blinks"] += 1
        self._labels["blinks"].setText(str(self._counts["blinks"]))
        self._labels["letters"].setText(str(self._counts["letters"]))
        self._labels["words"].setText(str(self._counts["words"]))
        self._labels["errors"].setText(str(self._counts["errors"]))
        self._counts["corrections"] += corrections
        self._labels["corrections"].setText(str(self._counts["corrections"]))
        if latency_ms is not None:
            self._labels["latency"].setText(f"{latency_ms:.0f}ms")

    def reset(self):
        self._start = time.time(); self._counts.clear()
        for k,lbl in self._labels.items():
            lbl.setText("0" if k!="time" else "00:00")


# ─────────────────────────────────────────────────────────────────
#  HISTORY TAB
# ─────────────────────────────────────────────────────────────────
class HistoryTab(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.events: list[Event] = []
        self.table = QTableWidget(0, 7)
        self.table.setHorizontalHeaderLabels(
            ["Time","Event","Morse","Result","Duration","Confidence","Mode"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setAlternatingRowColors(True)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.verticalHeader().setVisible(False)
        self.table.setShowGrid(False)
        ex_txt = QPushButton("📄 Export TXT"); ex_txt.setObjectName("export")
        ex_csv = QPushButton("📊 Export CSV"); ex_csv.setObjectName("export")
        cl_btn = QPushButton("🗑 Clear");      cl_btn.setObjectName("danger")
        ex_txt.clicked.connect(self._export_txt)
        ex_csv.clicked.connect(self._export_csv)
        cl_btn.clicked.connect(self.clear)
        btn_row = QHBoxLayout()
        for b in [ex_txt, ex_csv]: btn_row.addWidget(b)
        btn_row.addStretch(); btn_row.addWidget(cl_btn)
        lay = QVBoxLayout(self); lay.addWidget(self.table); lay.addLayout(btn_row)

    def add_event(self, ev: Event):
        self.events.append(ev)
        r = self.table.rowCount(); self.table.insertRow(r)
        col_map = {"dot":C['accent'],"dash":C['green'],"letter":C['text'],
                   "word":C['amber'],"error":C['red'],"backspace":C['purple'],
                   "correction":C['teal']}
        col = col_map.get(ev.kind, C['text'])
        cells = [
            ev.ts.strftime("%H:%M:%S.%f")[:-3], ev.kind.upper(),
            ev.morse or "—", ev.result or "—",
            f"{ev.duration_ms:.0f}ms" if ev.duration_ms else "—",
            f"{ev.confidence:.2f}", ev.mode,
        ]
        for ci, txt in enumerate(cells):
            item = QTableWidgetItem(txt); item.setForeground(QColor(col))
            self.table.setItem(r, ci, item)
        self.table.scrollToBottom()

    def _export_txt(self):
        if not self.events: return
        path, _ = QFileDialog.getSaveFileName(self, "Export Log",
            f"aimcs_log_{datetime.date.today()}.txt", "Text Files (*.txt)")
        if not path: return
        with open(path, "w", encoding="utf-8") as f:
            f.write("AIMCS — Adaptive Intelligent Morse Communication System\n")
            f.write(f"Exported: {datetime.datetime.now()}\n{'='*70}\n\n")
            for ev in self.events:
                f.write(f"[{ev.ts.strftime('%H:%M:%S.%f')[:-3]}] {ev.kind.upper():12} "
                        f"{ev.morse:8} {ev.result:4} {ev.duration_ms:.0f}ms "
                        f"conf={ev.confidence:.2f} mode={ev.mode} "
                        f"{'[CORRECTED]' if ev.corrected else ''}\n")
        QMessageBox.information(self, "Exported", f"Saved to:\n{path}")

    def _export_csv(self):
        if not self.events: return
        path, _ = QFileDialog.getSaveFileName(self, "Export CSV",
            f"aimcs_{datetime.date.today()}.csv", "CSV Files (*.csv)")
        if not path: return
        with open(path, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["timestamp","event","morse","result","duration_ms","confidence","mode","corrected"])
            for ev in self.events:
                w.writerow([ev.ts.isoformat(timespec="milliseconds"), ev.kind,
                            ev.morse, ev.result, f"{ev.duration_ms:.1f}",
                            f"{ev.confidence:.3f}", ev.mode, ev.corrected])
        QMessageBox.information(self, "Exported", f"CSV saved to:\n{path}")

    def clear(self): self.events.clear(); self.table.setRowCount(0)


# ─────────────────────────────────────────────────────────────────
#  ANALYTICS TAB  (paper evaluation charts — plain Qt painting)
# ─────────────────────────────────────────────────────────────────
class AnalyticsWidget(QWidget):
    """
    Mini chart panel: accuracy over time + latency histogram.
    Pure QPainter — no matplotlib dependency.
    """
    def __init__(self, eval_engine: EvaluationEngine, parent=None):
        super().__init__(parent)
        self._eval = eval_engine
        self._timer = QTimer(self); self._timer.timeout.connect(self.update); self._timer.start(2000)

    def paintEvent(self, _):
        p = QPainter(self); p.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()
        p.fillRect(0, 0, w, h, QColor(C['panel']))

        timeline = self._eval._timeline
        latencies = self._eval._latencies
        summary   = self._eval.summary()

        # ── Summary text block ──────────────────────────────────
        p.setPen(QPen(QColor(C['accent']))); p.setFont(QFont("Segoe UI", 13, QFont.Bold))
        p.drawText(QRectF(12, 8, w-24, 24), Qt.AlignLeft, "Real-Time Evaluation Metrics")

        stats = [
            ("Character Accuracy", f"{summary['char_accuracy_%']:.1f}%"),
            ("Mean Latency",       f"{summary['mean_latency_ms']:.1f} ms"),
            ("P95 Latency",        f"{summary['p95_latency_ms']:.1f} ms"),
            ("Blink SNR",          f"{summary['blink_snr_db']:.1f} dB"),
            ("NLP Corrections",    str(summary['nlp_corrections'])),
            ("Total Chars",        str(summary['total_chars'])),
        ]
        p.setFont(QFont("Segoe UI", 11))
        for i, (lbl, val) in enumerate(stats):
            y = 38 + i * 22
            p.setPen(QPen(QColor(C['dim']))); p.drawText(QRectF(12, y, 180, 20), Qt.AlignLeft, lbl)
            p.setPen(QPen(QColor(C['text']))); p.drawText(QRectF(200, y, 120, 20), Qt.AlignLeft, val)

        # ── Accuracy chart ──────────────────────────────────────
        cx, cy_chart, cw, ch_chart = 12, 180, w-24, 120
        if len(timeline) >= 2:
            p.setPen(QPen(QColor(C['border']))); p.setBrush(Qt.NoBrush)
            p.drawRect(cx, cy_chart, cw, ch_chart)
            p.setPen(QPen(QColor(C['dim']))); p.setFont(QFont("Segoe UI", 9))
            p.drawText(QRectF(cx, cy_chart-18, cw, 16), Qt.AlignLeft, "Character Accuracy Over Session")

            pts = timeline[-80:]
            max_t = max(pt["t"] for pt in pts) or 1
            prev = None
            p.setPen(QPen(QColor(C['green']), 2))
            for pt in pts:
                x_ = cx + int(pt["t"]/max_t * cw)
                y_ = cy_chart + ch_chart - int(pt["acc"]/100 * ch_chart)
                if prev: p.drawLine(prev[0], prev[1], x_, y_)
                prev = (x_, y_)

        # ── Latency histogram ───────────────────────────────────
        hx, hy, hw, hh = 12, 330, w-24, 100
        if len(latencies) >= 3:
            p.setPen(QPen(QColor(C['dim']))); p.setFont(QFont("Segoe UI", 9))
            p.drawText(QRectF(hx, hy-18, hw, 16), Qt.AlignLeft, "Latency Distribution (ms)")
            p.setPen(QPen(QColor(C['border']))); p.setBrush(Qt.NoBrush)
            p.drawRect(hx, hy, hw, hh)
            bins = 20
            arr = np.array(latencies)
            mn, mx = arr.min(), arr.max()
            if mx > mn:
                bin_edges = np.linspace(mn, mx, bins+1)
                counts, _ = np.histogram(arr, bins=bin_edges)
                max_c = max(counts) or 1
                bw = hw // bins
                for i, c in enumerate(counts):
                    bx = hx + i*bw; bh2 = int(c/max_c * hh)
                    p.setBrush(QBrush(QColor(C['accent'])))
                    p.setPen(Qt.NoPen)
                    p.drawRect(bx+1, hy+hh-bh2, bw-2, bh2)

        p.end()


# ─────────────────────────────────────────────────────────────────
#  NLP PANEL  — word prediction + correction display
# ─────────────────────────────────────────────────────────────────
class NLPPanel(QWidget):
    word_selected = pyqtSignal(str)

    def __init__(self, nlp: NLPEngine, parent=None):
        super().__init__(parent)
        self._nlp = nlp

        grp = QGroupBox("🧠 NLP Prediction & Correction")
        inner = QVBoxLayout(grp)

        self._pred_list = QListWidget()
        self._pred_list.setFixedHeight(100)
        self._pred_list.itemDoubleClicked.connect(self._on_select)
        inner.addWidget(QLabel("Word Completions (double-click to insert):"))
        inner.addWidget(self._pred_list)

        self._corr_lbl = QLabel("Last correction: —")
        self._corr_lbl.setStyleSheet(f"color:{C['teal']};font-size:11px;")
        inner.addWidget(self._corr_lbl)

        self._conf_bar = QProgressBar()
        self._conf_bar.setRange(0, 100); self._conf_bar.setValue(0)
        self._conf_bar.setFixedHeight(6); self._conf_bar.setTextVisible(False)
        inner.addWidget(QLabel("Blink Confidence:"))
        inner.addWidget(self._conf_bar)

        lay = QVBoxLayout(self); lay.setContentsMargins(0, 0, 0, 0)
        lay.addWidget(grp)

    def update_predictions(self, prefix: str):
        self._pred_list.clear()
        if not prefix: return
        words = self._nlp.predict_words(prefix, n=4)
        for w in words:
            item = QListWidgetItem(w)
            item.setForeground(QColor(C['teal']))
            self._pred_list.addItem(item)

    def show_correction(self, original_morse: str, corrected_letter: str, corrected_morse: str, conf: float):
        self._corr_lbl.setText(
            f"Corrected: <b>{original_morse}</b> → <b>{corrected_morse}</b> ({corrected_letter}) "
            f"[conf={conf:.2f}]")

    def set_confidence(self, conf: float):
        self._conf_bar.setValue(int(conf * 100))
        color = C['green'] if conf > 0.7 else C['amber'] if conf > 0.5 else C['red']
        self._conf_bar.setStyleSheet(
            f"QProgressBar::chunk {{ background:{color}; border-radius:3px; }}")

    def _on_select(self, item):
        self.word_selected.emit(item.text())


# ─────────────────────────────────────────────────────────────────
#  MODALITY INDICATOR
# ─────────────────────────────────────────────────────────────────
class ModalityBadge(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(40)
        self._mode = "BLINK"; self._conf = 1.0
        QTimer(self, timeout=self.update, interval=200).start()

    def set_mode(self, mode, conf=1.0):
        self._mode = mode; self._conf = conf; self.update()

    def paintEvent(self, _):
        p = QPainter(self); p.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()
        p.fillRect(0, 0, w, h, QColor(C['panel']))
        color_map = {"BLINK": C['green'], "KEYBOARD": C['amber'], "VOICE": C['purple']}
        col = QColor(color_map.get(self._mode, C['dim']))
        icon_map  = {"BLINK": "👁", "KEYBOARD": "⌨", "VOICE": "🎤"}
        icon = icon_map.get(self._mode, "?")

        # Badge
        p.setBrush(QBrush(col.darker(180))); p.setPen(QPen(col, 1))
        p.drawRoundedRect(QRectF(4, 6, w-8, h-12), 8, 8)
        p.setPen(QPen(QColor(C['text']))); p.setFont(QFont("Segoe UI", 12, QFont.Bold))
        p.drawText(QRectF(4, 4, w-8, h-8), Qt.AlignCenter,
                   f"{icon}  {self._mode}  [{self._conf:.0%}]")
        p.end()


# ═══════════════════════════════════════════════════════════════════
#  MAIN APPLICATION
# ═══════════════════════════════════════════════════════════════════
class AIMCS(QWidget):
    """
    Adaptive Intelligent Morse Communication System — Main Window.
    Integrates all 4 novel contributions into one application.
    """
    def __init__(self):
        super().__init__()
        self.setWindowTitle("AIMCS — Adaptive Intelligent Morse Communication System  v3.0")
        self.setMinimumSize(1400, 820)
        self.setStyleSheet(QSS)

        # ── Core engine instances ──────────────────────────────
        self.adaptive_clf  = AdaptiveBlinkClassifier()
        self.nlp_engine    = NLPEngine()
        self.modality_mgr  = ModalityManager()
        self.eval_engine   = EvaluationEngine()

        # ── Detection parameters ──────────────────────────────
        self.dot_max_ms:   int   = 350
        self.letter_gap:   float = 1.5
        self.word_gap:     float = 3.2
        self.sound_enabled: bool = True
        self.nlp_correction_on: bool = True
        self.keyboard_mode_active: bool = False

        # ── Morse state machine ──────────────────────────────
        self.blink_start:       float | None = None
        self.current_morse:     str   = ""
        self.current_word:      str   = ""
        self.decoded_text:      str   = ""
        self.last_blink_time:   float = time.time()
        self.letter_committed:  bool  = False
        self.word_committed:    bool  = False
        self.rapid_blinks:      list[float] = []
        self._last_ear:         float = 0.0
        self._blink_decision_t: float = 0.0  # for latency measurement

        # ── Keyboard fallback morse state ──────────────────────
        # Space bar = dot, Enter = dash (in keyboard mode)
        self._kb_morse:    str = ""
        self._kb_last_key: float = 0.0

        # ── Camera ────────────────────────────────────────────
        self.cap = cv2.VideoCapture(0)
        if not self.cap.isOpened():
            QMessageBox.critical(self, "Camera Error", "Cannot access webcam.")
            sys.exit(1)
        self.face_mesh = mp.solutions.face_mesh.FaceMesh(
            static_image_mode=False, max_num_faces=1,
            refine_landmarks=True,
            min_detection_confidence=0.5, min_tracking_confidence=0.5)

        # ── TTS ───────────────────────────────────────────────
        try:
            self.tts = pyttsx3.init(); self.tts.setProperty("rate", 145)
        except: self.tts = None

        self._build_ui()

        self.video_timer = QTimer(self)
        self.video_timer.timeout.connect(self._loop)
        self.video_timer.start(30)

        # Fatigue check every 5 s
        self.fatigue_timer = QTimer(self)
        self.fatigue_timer.timeout.connect(self._check_fatigue)
        self.fatigue_timer.start(5000)

    # ═══════════════════════════════════════════════════════════
    #  UI CONSTRUCTION
    # ═══════════════════════════════════════════════════════════
    def _build_ui(self):
        root = QVBoxLayout(self); root.setContentsMargins(12, 8, 12, 8); root.setSpacing(8)

        # Top bar
        topbar = QHBoxLayout()
        lbl_title = QLabel("AIMCS"); lbl_title.setObjectName("h1")
        lbl_sub = QLabel("Adaptive Intelligent Morse Communication System")
        lbl_sub.setObjectName("h2"); lbl_sub.setAlignment(Qt.AlignBottom)
        self.pulse_ring = PulseRing(52)
        self.status_lbl = QLabel("READY"); self.status_lbl.setObjectName("badge")
        self.status_lbl.setStyleSheet(
            f"color:{C['green']};background:{C['card']};border:1px solid {C['green']};"
            "border-radius:10px;padding:3px 10px;font-weight:700;")
        self.modality_badge = ModalityBadge(); self.modality_badge.setFixedWidth(180)
        topbar.addWidget(self.pulse_ring); topbar.addSpacing(8)
        topbar.addWidget(lbl_title); topbar.addSpacing(10); topbar.addWidget(lbl_sub)
        topbar.addStretch()
        topbar.addWidget(self.modality_badge); topbar.addSpacing(12)
        topbar.addWidget(self.status_lbl)
        root.addLayout(topbar)

        sep = QFrame(); sep.setObjectName("sep"); sep.setFrameShape(QFrame.HLine)
        root.addWidget(sep)

        # Main columns
        cols = QHBoxLayout(); cols.setSpacing(12)

        # ── LEFT ──
        left = QVBoxLayout(); left.setSpacing(8)
        video_row = QHBoxLayout()
        self.video_lbl = QLabel(); self.video_lbl.setFixedSize(620, 390)
        self.video_lbl.setStyleSheet(f"background:#000;border-radius:10px;border:1px solid {C['border']};")
        self.ear_gauge = EARGauge()
        video_row.addWidget(self.video_lbl); video_row.addWidget(self.ear_gauge, alignment=Qt.AlignVCenter)
        left.addLayout(video_row)

        grp_morse = QGroupBox("Current Morse Symbol")
        gm_lay = QHBoxLayout(grp_morse)
        self.morse_display = MorseSymbolDisplay(); self.gap_arc = GapTimerArc()
        gm_lay.addWidget(self.morse_display); gm_lay.addWidget(self.gap_arc)
        left.addWidget(grp_morse)

        grp_log = QGroupBox("Morse → Letter Stream")
        gl_lay = QVBoxLayout(grp_log)
        self.morse_stream = QTextEdit(); self.morse_stream.setReadOnly(True)
        self.morse_stream.setFixedHeight(80)
        self.morse_stream.setFont(QFont("Cascadia Code,Consolas,Courier New", 12))
        self.morse_stream.setStyleSheet(f"color:{C['green']};font-size:12px;")
        gl_lay.addWidget(self.morse_stream)
        left.addWidget(grp_log)

        # NLP Panel (left side, below stream)
        self.nlp_panel = NLPPanel(self.nlp_engine)
        self.nlp_panel.word_selected.connect(self._insert_word)
        left.addWidget(self.nlp_panel)

        cols.addLayout(left, 38)

        # ── CENTER ──
        center = QVBoxLayout(); center.setSpacing(8)

        grp_out = QGroupBox("📝 Decoded Text")
        go_lay = QVBoxLayout(grp_out)
        self.output_text = QTextEdit(); self.output_text.setFont(QFont("Segoe UI", 18))
        self.output_text.setMinimumHeight(110)
        go_lay.addWidget(self.output_text)

        # Ground truth input for WER eval
        gt_row = QHBoxLayout()
        gt_row.addWidget(QLabel("Ground Truth (for WER):"))
        self.gt_input = QTextEdit(); self.gt_input.setFixedHeight(40)
        self.gt_input.setFont(QFont("Segoe UI", 12))
        gt_row.addWidget(self.gt_input)
        wer_btn = QPushButton("📊 Compute WER"); wer_btn.setObjectName("nlp"); wer_btn.clicked.connect(self._compute_wer)
        gt_row.addWidget(wer_btn)
        go_lay.addLayout(gt_row)

        btn_row = QHBoxLayout()
        self.speak_btn = QPushButton("🔊 Speak"); self.speak_btn.setObjectName("speak"); self.speak_btn.clicked.connect(self._speak)
        self.clear_btn = QPushButton("🗑 Clear");  self.clear_btn.setObjectName("danger"); self.clear_btn.clicked.connect(self._clear)
        for b in [self.speak_btn, self.clear_btn]: btn_row.addWidget(b)
        go_lay.addLayout(btn_row)
        center.addWidget(grp_out)

        # Settings
        tabs_settings = QTabWidget()

        # -- Settings Tab --
        settings_w = QWidget()
        s_main = QVBoxLayout(settings_w)
        s_main.setSpacing(10)
        s_main.setContentsMargins(6, 6, 6, 6)

        # ── helper: make one labeled slider row ──────────────────────────────
        def make_slider_row(label_text, hint_text, sl_min, sl_max, sl_val,
                            val_label_text, callback):
            grp = QGroupBox(label_text)
            grp.setStyleSheet(f"""
                QGroupBox {{
                    border:1px solid {C['border']}; border-radius:8px;
                    margin-top:8px; padding-top:4px;
                    font-weight:600; font-size:12px; color:{C['accent']};
                }}
                QGroupBox::title {{
                    subcontrol-origin:margin; left:10px; top:-1px;
                    padding:0 5px; background:{C['bg']};
                }}
            """)
            inner = QVBoxLayout(grp)
            inner.setContentsMargins(8, 6, 8, 8)
            inner.setSpacing(4)

            hint = QLabel(hint_text)
            hint.setStyleSheet(f"color:{C['dim']}; font-size:11px;")
            hint.setWordWrap(True)
            inner.addWidget(hint)

            row_lay = QHBoxLayout()
            sl = QSlider(Qt.Horizontal)
            sl.setRange(sl_min, sl_max)
            sl.setValue(sl_val)
            lbl = QLabel(val_label_text)
            lbl.setFixedWidth(70)
            lbl.setAlignment(Qt.AlignCenter)
            lbl.setStyleSheet(
                f"background:{C['card']}; border:1px solid {C['border']};"
                f"border-radius:6px; color:{C['text']}; font-weight:700; padding:2px 4px;")
            sl.valueChanged.connect(callback)
            row_lay.addWidget(sl)
            row_lay.addWidget(lbl)
            inner.addLayout(row_lay)
            return grp, sl, lbl

        # ── 1. EAR Threshold ─────────────────────────────────────────────────
        thr_grp, self.thr_slider, self.thr_lbl = make_slider_row(
            "👁  EAR Blink Threshold",
            "Controls how far your eye must close to register a blink.\n"
            "Lower = more sensitive  |  Higher = less sensitive\n"
            "Typical range: 0.020 – 0.050  |  Default: 0.035",
            5, 100,
            int(self.adaptive_clf.threshold * 1000),
            f"{self.adaptive_clf.threshold:.3f}",
            self._on_thr
        )

        self.adaptive_cb = QCheckBox("🔁  Auto-adjust threshold (Adaptive Mode)")
        self.adaptive_cb.setChecked(False)
        self.adaptive_cb.setStyleSheet(f"color:{C['amber']}; font-weight:600; font-size:12px;")
        self.adaptive_cb.setToolTip(
            "When ON: threshold adjusts itself automatically while you blink.\n"
            "The slider will be locked — the system controls it.\n\n"
            "When OFF: threshold stays exactly where you set it.\n"
            "You have full manual control.")

        def _on_adaptive_toggle(state):
            is_on = bool(state)
            self.thr_slider.setEnabled(not is_on)
            if is_on:
                self.thr_lbl.setStyleSheet(
                    f"background:{C['card']}; border:1px solid {C['amber']};"
                    f"border-radius:6px; color:{C['amber']}; font-weight:700; padding:2px 4px;")
                # Seed EMA from current manual value so auto-adjust starts smoothly
                t = self.adaptive_clf.threshold
                self.adaptive_clf._open_ema   = t * 2.0
                self.adaptive_clf._closed_ema = t * 0.5
            else:
                self.thr_lbl.setStyleSheet(
                    f"background:{C['card']}; border:1px solid {C['border']};"
                    f"border-radius:6px; color:{C['text']}; font-weight:700; padding:2px 4px;")
        self.adaptive_cb.stateChanged.connect(_on_adaptive_toggle)
        self.thr_slider.setEnabled(True)   # manual by default

        thr_grp.layout().addWidget(self.adaptive_cb)
        calib_btn = QPushButton("🔬  Run Calibration Wizard")
        calib_btn.setObjectName("calib")
        calib_btn.setToolTip("Opens guided calibration — sets threshold automatically for your eyes.")
        calib_btn.clicked.connect(self._calibrate)
        thr_grp.layout().addWidget(calib_btn)
        s_main.addWidget(thr_grp)

        # ── 2. Dot / Dash timing ─────────────────────────────────────────────
        dot_grp, self.dot_slider, self.dot_lbl = make_slider_row(
            "● / ▬  Dot vs Dash Duration",
            "Blinks shorter than this = DOT  |  Longer = DASH\n"
            "Increase if your dashes keep registering as dots.\n"
            "Range: 100 ms – 600 ms  |  Default: 350 ms",
            100, 600,
            self.dot_max_ms,
            f"{self.dot_max_ms} ms",
            self._on_dot
        )
        s_main.addWidget(dot_grp)

        # ── 3. Letter gap ────────────────────────────────────────────────────
        lgap_grp, self.lgap_slider, self.lgap_lbl = make_slider_row(
            "⏱  Letter Commit Gap",
            "Pause between blinks that commits the current Morse pattern as a letter.\n"
            "Increase if letters commit before you finish typing them.\n"
            "Range: 0.5 s – 4.0 s  |  Default: 1.5 s",
            5, 40,
            int(self.letter_gap * 10),
            f"{self.letter_gap:.1f} s",
            self._on_lgap
        )
        s_main.addWidget(lgap_grp)

        # ── 4. Word gap ──────────────────────────────────────────────────────
        wgap_grp, self.wgap_slider, self.wgap_lbl = make_slider_row(
            "⏸  Word Space Gap",
            "Longer pause that inserts a space between words.\n"
            "Must be greater than the Letter Commit Gap above.\n"
            "Range: 1.5 s – 8.0 s  |  Default: 3.2 s",
            15, 80,
            int(self.word_gap * 10),
            f"{self.word_gap:.1f} s",
            self._on_wgap
        )
        s_main.addWidget(wgap_grp)

        # ── 5. Toggles ───────────────────────────────────────────────────────
        tog_grp = QGroupBox("🔧  Options")
        tog_grp.setStyleSheet(f"""
            QGroupBox {{
                border:1px solid {C['border']}; border-radius:8px;
                margin-top:8px; padding-top:4px;
                font-weight:600; font-size:12px; color:{C['accent']};
            }}
            QGroupBox::title {{
                subcontrol-origin:margin; left:10px; top:-1px;
                padding:0 5px; background:{C['bg']};
            }}
        """)
        tog_inner = QVBoxLayout(tog_grp)
        tog_inner.setContentsMargins(8, 6, 8, 8)

        self.snd_cb = QCheckBox("🔊  Sound feedback (dot / dash / letter sounds)")
        self.snd_cb.setChecked(True)
        self.snd_cb.stateChanged.connect(lambda v: setattr(self, 'sound_enabled', bool(v)))

        self.nlp_cb = QCheckBox("🧠  NLP auto-correction (fixes unrecognised Morse patterns)")
        self.nlp_cb.setChecked(True)
        self.nlp_cb.stateChanged.connect(lambda v: setattr(self, 'nlp_correction_on', bool(v)))

        for cb in [self.snd_cb, self.nlp_cb]:
            cb.setStyleSheet(f"color:{C['text']}; font-size:12px; padding:2px 0;")
            tog_inner.addWidget(cb)

        s_main.addWidget(tog_grp)

        # ── 6. Input Modality ────────────────────────────────────────────────
        mode_grp = QGroupBox("🖐  Input Modality")
        mode_grp.setStyleSheet(f"""
            QGroupBox {{
                border:1px solid {C['border']}; border-radius:8px;
                margin-top:8px; padding-top:4px;
                font-weight:600; font-size:12px; color:{C['accent']};
            }}
            QGroupBox::title {{
                subcontrol-origin:margin; left:10px; top:-1px;
                padding:0 5px; background:{C['bg']};
            }}
        """)
        mode_lay = QHBoxLayout(mode_grp)
        mode_lay.setContentsMargins(8, 8, 8, 8)
        self.blink_btn = QPushButton("👁  Blink"); self.blink_btn.setObjectName("calib")
        self.kb_btn    = QPushButton("⌨  Keyboard"); self.kb_btn.setObjectName("nlp")
        self.voice_btn = QPushButton("🎤  Voice TTS"); self.voice_btn.setObjectName("speak")
        self.blink_btn.clicked.connect(lambda: self._force_mode("BLINK"))
        self.kb_btn.clicked.connect(lambda: self._force_mode("KEYBOARD"))
        self.voice_btn.clicked.connect(self._voice_input)
        for b in [self.blink_btn, self.kb_btn, self.voice_btn]:
            mode_lay.addWidget(b)
        s_main.addWidget(mode_grp)

        s_main.addStretch()
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(settings_w)
        scroll.setStyleSheet(f"QScrollArea {{ border: none; background: {C['bg']}; }}")
        tabs_settings.addTab(scroll, "⚙️ Settings")

        # -- Keyboard Mode Tab --
        kb_w = QWidget(); kb_lay = QVBoxLayout(kb_w)
        kb_lay.addWidget(QLabel(
            "Keyboard Fallback Mode\n"
            "SPACE = dot (.)    ENTER = dash (-)\n"
            "TAB = commit letter     BACKSPACE = delete\n"
            "ESC = switch back to blink mode"
        ))
        self.kb_display = QLabel("Morse: —"); self.kb_display.setAlignment(Qt.AlignCenter)
        self.kb_display.setStyleSheet(f"font-size:20px;color:{C['amber']};font-weight:700;")
        kb_lay.addWidget(self.kb_display)
        self.kb_focus_btn = QPushButton("⌨ Activate Keyboard Input"); self.kb_focus_btn.setObjectName("nlp")
        self.kb_focus_btn.setCheckable(True)
        self.kb_focus_btn.clicked.connect(self._toggle_keyboard_mode)
        kb_lay.addWidget(self.kb_focus_btn); kb_lay.addStretch()
        tabs_settings.addTab(kb_w, "⌨ Keyboard")

        # -- Reference Tab --
        ref_w = QWidget(); ref_lay = QVBoxLayout(ref_w)
        ref_txt = QTextEdit(); ref_txt.setReadOnly(True)
        ref_txt.setFont(QFont("Cascadia Code,Consolas,Courier New", 11))
        ref_txt.setPlainText(self._build_ref())
        ref_lay.addWidget(ref_txt)
        tabs_settings.addTab(ref_w, "📖 Reference")

        center.addWidget(tabs_settings)

        # Stats
        self.stats_panel = StatsPanel()
        center.addWidget(self.stats_panel)
        cols.addLayout(center, 34)

        # ── RIGHT ──
        right = QVBoxLayout(); right.setSpacing(8)
        tabs_right = QTabWidget()

        # History
        self.history_tab = HistoryTab()
        tabs_right.addTab(self.history_tab, "📋 History")

        # Analytics
        self.analytics_w = AnalyticsWidget(self.eval_engine)
        tabs_right.addTab(self.analytics_w, "📊 Analytics")

        # Plain log
        log_w = QWidget(); log_lay = QVBoxLayout(log_w)
        self.plain_log = QTextEdit(); self.plain_log.setReadOnly(True)
        self.plain_log.setFont(QFont("Cascadia Code,Consolas,Courier New", 10))
        self.plain_log.setStyleSheet(f"color:{C['dim']};")
        log_lay.addWidget(self.plain_log)
        tabs_right.addTab(log_w, "📜 Log")

        right.addWidget(tabs_right)
        cols.addLayout(right, 28)
        root.addLayout(cols)

    # ═══════════════════════════════════════════════════════════
    #  MAIN CAMERA LOOP
    # ═══════════════════════════════════════════════════════════
    def _loop(self):
        ret, frame = self.cap.read()
        if not ret: return
        frame = cv2.flip(frame, 1)
        now = time.time()

        # ── Only run eye tracking in BLINK mode ──────────────
        if self.modality_mgr.current_mode != "BLINK":
            self._show_frame(frame)
            return

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        res = self.face_mesh.process(rgb)
        eye_closed = False
        ear = 0.0

        if res.multi_face_landmarks:
            fl = res.multi_face_landmarks[0].landmark
            try:
                r_ear = abs(fl[159].y - fl[145].y)
                l_ear = abs(fl[386].y - fl[374].y)
                ear = (r_ear + l_ear) / 2
            except: ear = 0.0
            self._last_ear = ear
            self.ear_gauge.set_ear(ear)

            thr = self.adaptive_clf.threshold
            eye_closed = ear < thr

            # Adaptive learning — only runs when checkbox is ON
            if self.adaptive_cb.isChecked():
                self.adaptive_clf.update_ear(ear, not eye_closed)
                new_thr = self.adaptive_clf.threshold
                # Update slider display (slider is locked/disabled when adaptive is ON)
                self.thr_slider.blockSignals(True)
                self.thr_slider.setValue(int(new_thr * 1000))
                self.thr_slider.blockSignals(False)
                self.thr_lbl.setText(f"{new_thr:.3f} AUTO")
                self.ear_gauge.set_threshold(new_thr)
            else:
                # Manual mode — threshold is whatever the slider is set to; seed EMA so
                # switching adaptive ON later starts from the user's chosen value
                manual_thr = self.adaptive_clf.threshold
                self.adaptive_clf._open_ema   = max(manual_thr * 2.0, manual_thr + 0.01)
                self.adaptive_clf._closed_ema = min(manual_thr * 0.5, manual_thr - 0.005)

            # Draw landmarks
            mp.solutions.drawing_utils.draw_landmarks(
                frame, res.multi_face_landmarks[0],
                mp.solutions.face_mesh.FACEMESH_LEFT_EYE,
                landmark_drawing_spec=mp.solutions.drawing_utils.DrawingSpec(
                    color=(80, 220, 120), thickness=1, circle_radius=1))
            mp.solutions.drawing_utils.draw_landmarks(
                frame, res.multi_face_landmarks[0],
                mp.solutions.face_mesh.FACEMESH_RIGHT_EYE,
                landmark_drawing_spec=mp.solutions.drawing_utils.DrawingSpec(
                    color=(80, 220, 120), thickness=1, circle_radius=1))

            # EAR overlay
            col = (80, 80, 220) if eye_closed else (80, 220, 120)
            cv2.putText(frame, f"EAR:{ear:.4f}  thr:{thr:.4f}",
                        (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, col, 2)
            fatigue = self.adaptive_clf.compute_fatigue()
            cv2.putText(frame, f"Fatigue:{fatigue:.2f}  Conf:{self.modality_mgr.avg_confidence:.2f}",
                        (10, 56), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (200, 180, 80), 1)

        # ── Blink state machine ───────────────────────────────
        if eye_closed:
            if self.blink_start is None:
                self.blink_start = now
                self._blink_decision_t = now
            self.letter_committed = False
            self.word_committed   = False
            self.pulse_ring.set_state("blink")
        else:
            if self.blink_start is not None:
                dur_ms = (now - self.blink_start) * 1000
                latency_ms = (now - self._blink_decision_t) * 1000
                self.blink_start = None
                self.last_blink_time = now

                # Adaptive classification
                symbol, conf = self.adaptive_clf.classify_blink(dur_ms, self.dot_max_ms)
                self.current_morse += symbol
                self.eval_engine.record_blink(latency_ms, ear, True)

                # Confidence-based modality switching
                switch = self.modality_mgr.push_confidence(conf)
                if switch:
                    self._plain_log(f"MODALITY SWITCH → {switch} (conf={conf:.2f})")
                    snd_mode_switch()
                    self.modality_badge.set_mode(switch, self.modality_mgr.avg_confidence)

                self.nlp_panel.set_confidence(conf)

                ev = Event(
                    "dot" if symbol=='.' else "dash",
                    morse=symbol, duration_ms=dur_ms,
                    confidence=conf, mode=self.modality_mgr.current_mode
                )
                self.history_tab.add_event(ev)
                self.stats_panel.record(ev.kind, latency_ms=latency_ms)
                if self.sound_enabled: (snd_dot if symbol=='.' else snd_dash)()

                # Triple-blink backspace
                self.rapid_blinks = [t for t in self.rapid_blinks if now-t < 1.2]
                self.rapid_blinks.append(now)
                if len(self.rapid_blinks) >= 3 and dur_ms < 220:
                    self._backspace(); self.rapid_blinks.clear()
                    self.current_morse = ""; self.morse_display.set_morse(""); return

                self.morse_display.set_morse(self.current_morse)

        if not eye_closed:
            self.pulse_ring.set_state("open" if res.multi_face_landmarks else "idle")

        # Gap arc
        gap = now - self.last_blink_time
        if self.current_morse and not self.letter_committed:
            self.gap_arc.set_progress(min(gap/self.letter_gap, 1.0), True)
        else:
            self.gap_arc.set_progress(0.0, False)

        # Commit letter
        if gap > self.letter_gap and self.current_morse and not self.letter_committed:
            self.letter_committed = True
            self._commit_letter()

        # Commit word
        if gap > self.word_gap and self.current_word and not self.word_committed:
            self.word_committed = True
            self._commit_word()

        # Status badge
        if eye_closed:
            dur_so_far = (now - (self.blink_start or now)) * 1000
            txt = "● DOT" if dur_so_far < self.dot_max_ms else "▬ DASH"
            col = f"color:{C['red']};background:{C['card']};border:1px solid {C['red']};"
        elif self.current_morse and gap < self.letter_gap:
            txt = f"⌛ {self.letter_gap-gap:.1f}s"
            col = f"color:{C['amber']};background:{C['card']};border:1px solid {C['amber']};"
        else:
            txt = "✅ READY"
            col = f"color:{C['green']};background:{C['card']};border:1px solid {C['green']};"
        self.status_lbl.setText(txt)
        self.status_lbl.setStyleSheet(col + "border-radius:10px;padding:3px 10px;font-weight:700;")

        self._show_frame(frame)

    def _show_frame(self, frame):
        h, w, ch = frame.shape
        qimg = QImage(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB).data, w, h, ch*w, QImage.Format_RGB888)
        self.video_lbl.setPixmap(
            QPixmap.fromImage(qimg).scaled(620, 390, Qt.KeepAspectRatio, Qt.SmoothTransformation))

    # ═══════════════════════════════════════════════════════════
    #  MORSE LOGIC  — with NLP layer
    # ═══════════════════════════════════════════════════════════
    def _commit_letter(self):
        morse = self.current_morse
        letter = MORSE.get(morse)
        corrected = False

        if letter is None and self.nlp_correction_on:
            # NLP Error Correction
            corr_letter, corr_morse, corr_conf = self.nlp_engine.correct_morse(morse)
            if corr_letter:
                letter = corr_letter
                corrected = True
                self.nlp_panel.show_correction(morse, corr_letter, corr_morse, corr_conf)
                self._plain_log(f"NLP CORRECT {morse} → {corr_morse} ({corr_letter}) conf={corr_conf:.2f}")
                ev = Event("correction", morse=morse, result=corr_letter, confidence=corr_conf,
                           corrected=True, mode=self.modality_mgr.current_mode)
                self.history_tab.add_event(ev)
                self.stats_panel.record("corrections", corrections=1)

        if letter is None:
            if self.sound_enabled: snd_error()
            ev = Event("error", morse=morse, result="?", mode=self.modality_mgr.current_mode)
            self.history_tab.add_event(ev); self.stats_panel.record("error")
            self.eval_engine.record_letter(False)
            self._plain_log(f"[ERROR] Unknown morse: {morse}")
        else:
            self.current_word  += letter
            self.decoded_text  += letter
            self.output_text.setPlainText(self.decoded_text)
            if self.sound_enabled: snd_letter()
            entry = f"{'[NLP]' if corrected else '     '} {morse:8} →  {letter}"
            self.morse_stream.append(entry); self.morse_stream.moveCursor(QTextCursor.End)
            ev = Event("letter", morse=morse, result=letter, corrected=corrected,
                       mode=self.modality_mgr.current_mode)
            self.history_tab.add_event(ev); self.stats_panel.record("letter")
            self.eval_engine.record_letter(True, corrected)
            self._plain_log(f"LETTER  {morse} → {letter}{'  [NLP corrected]' if corrected else ''}")

            # NLP word predictions
            self.nlp_panel.update_predictions(self.current_word)

        self.current_morse = ""
        self.morse_display.set_morse("")

    def _commit_word(self):
        word = self.current_word
        self.decoded_text += " "; self.current_word = ""
        self.output_text.setPlainText(self.decoded_text)
        if self.sound_enabled: snd_word()
        ev = Event("word", result=word, mode=self.modality_mgr.current_mode)
        self.history_tab.add_event(ev); self.stats_panel.record("word")
        self.nlp_panel.update_predictions("")
        self._plain_log(f"WORD    '{word}'")

    def _backspace(self):
        if self.decoded_text:
            removed = self.decoded_text[-1]
            self.decoded_text = self.decoded_text[:-1]
            if self.current_word: self.current_word = self.current_word[:-1]
            self.output_text.setPlainText(self.decoded_text)
            if self.sound_enabled: snd_backspace()
            ev = Event("backspace", result=removed)
            self.history_tab.add_event(ev)
            self._plain_log(f"BACKSPACE removed '{removed}'")

    def _insert_word(self, word: str):
        """Called when user double-clicks an NLP prediction."""
        # Replace current word with prediction
        if self.current_word:
            # Remove partial word from decoded text
            self.decoded_text = self.decoded_text[:-len(self.current_word)]
        self.decoded_text += word + " "
        self.current_word = ""
        self.output_text.setPlainText(self.decoded_text)
        self.nlp_panel.update_predictions("")
        self._plain_log(f"NLP INSERT '{word}'")

    # ═══════════════════════════════════════════════════════════
    #  KEYBOARD FALLBACK MODE  (Contribution 3)
    # ═══════════════════════════════════════════════════════════
    def _toggle_keyboard_mode(self, checked):
        if checked:
            self._force_mode("KEYBOARD")
            self.kb_focus_btn.setText("✅ Keyboard Active (click to deactivate)")
        else:
            self._force_mode("BLINK")
            self.kb_focus_btn.setText("⌨ Activate Keyboard Input")
            self._kb_morse = ""
            self.kb_display.setText("Morse: —")

    def _force_mode(self, mode):
        self.modality_mgr.force_mode(mode)
        self.modality_badge.set_mode(mode, self.modality_mgr.avg_confidence)
        self._plain_log(f"MODE forced → {mode}")
        snd_mode_switch()

    def keyPressEvent(self, event):
        """Handle keyboard fallback input."""
        if self.modality_mgr.current_mode != "KEYBOARD":
            super().keyPressEvent(event); return

        key = event.key()
        now = time.time()

        if key == Qt.Key_Space:
            self._kb_morse += '.'; self._kb_last_key = now
            self.kb_display.setText(f"Morse: {self._kb_morse}")
            if self.sound_enabled: snd_dot()

        elif key == Qt.Key_Return:
            self._kb_morse += '-'; self._kb_last_key = now
            self.kb_display.setText(f"Morse: {self._kb_morse}")
            if self.sound_enabled: snd_dash()

        elif key == Qt.Key_Tab:
            if self._kb_morse:
                self.current_morse = self._kb_morse
                self._commit_letter()
                self._kb_morse = ""
                self.kb_display.setText("Morse: —")
                # Check word gap
                self.last_blink_time = now

        elif key == Qt.Key_Backspace:
            if self._kb_morse:
                self._kb_morse = self._kb_morse[:-1]
                self.kb_display.setText(f"Morse: {self._kb_morse or '—'}")
            else:
                self._backspace()

        elif key == Qt.Key_Escape:
            self._force_mode("BLINK")
            self.kb_focus_btn.setChecked(False)
            self.kb_focus_btn.setText("⌨ Activate Keyboard Input")

        else:
            super().keyPressEvent(event)

    # ═══════════════════════════════════════════════════════════
    #  VOICE / TTS INPUT  (Contribution 3, tertiary)
    # ═══════════════════════════════════════════════════════════
    def _voice_input(self):
        """Speak the decoded text and also attempt voice-to-morse for TTS feedback."""
        txt = self.output_text.toPlainText().strip()
        if not txt:
            QMessageBox.information(self, "Voice", "No text to speak.")
            return
        self._force_mode("VOICE")
        def _run():
            try:
                if self.tts:
                    self.tts.say(txt); self.tts.runAndWait()
            except: pass
        threading.Thread(target=_run, daemon=True).start()
        QTimer.singleShot(2000, lambda: self._force_mode("BLINK"))

    # ═══════════════════════════════════════════════════════════
    #  CONTROLS
    # ═══════════════════════════════════════════════════════════
    def _speak(self):
        txt = self.output_text.toPlainText().strip()
        if not txt: return
        def _r():
            try:
                if self.tts: self.tts.say(txt); self.tts.runAndWait()
            except: pass
        threading.Thread(target=_r, daemon=True).start()

    def _clear(self):
        self.decoded_text = ""; self.current_word = ""; self.current_morse = ""
        self.output_text.clear(); self.morse_stream.clear()
        self.morse_display.set_morse(""); self.stats_panel.reset()
        self.nlp_panel.update_predictions("")
        self._plain_log("─── Cleared ───")

    def _calibrate(self):
        self.video_timer.stop()
        self.calib = CalibrationWindow(self.cap, self.face_mesh)
        self.calib.calibration_done.connect(self._apply_calib)
        self.calib.show()
        self.calib.destroyed.connect(lambda: self.video_timer.start(30))

    def _apply_calib(self, threshold: float, open_mean: float, closed_mean: float):
        self.adaptive_clf.adapt_from_calibration(open_mean, closed_mean)
        self.thr_slider.setValue(int(threshold * 1000))
        self.thr_lbl.setText(f"{threshold:.3f}")
        self.ear_gauge.set_threshold(threshold)
        self._plain_log(f"CALIBRATED  thr={threshold:.4f}  open={open_mean:.4f}  closed={closed_mean:.4f}")
        snd_ready()
        self.video_timer.start(30)

    def _compute_wer(self):
        ref = self.gt_input.toPlainText().strip()
        hyp = self.output_text.toPlainText().strip()
        if not ref:
            QMessageBox.information(self, "WER", "Enter ground truth text first."); return
        wer = self.nlp_engine.word_error_rate(ref, hyp)
        summary = self.eval_engine.summary()
        msg = (f"Evaluation Results\n{'─'*40}\n"
               f"Word Error Rate (WER):      {wer:.3f}  ({wer*100:.1f}%)\n"
               f"Character Accuracy:         {summary['char_accuracy_%']:.1f}%\n"
               f"Mean Latency:               {summary['mean_latency_ms']:.1f} ms\n"
               f"P95 Latency:                {summary['p95_latency_ms']:.1f} ms\n"
               f"Blink SNR:                  {summary['blink_snr_db']:.1f} dB\n"
               f"NLP Corrections:            {summary['nlp_corrections']}\n"
               f"Total Characters:           {summary['total_chars']}\n"
               f"Session Duration:           {summary['session_s']:.0f}s")
        QMessageBox.information(self, "Evaluation Metrics", msg)
        self._plain_log(f"WER={wer:.3f}  {msg.splitlines()[2]}")

    def _check_fatigue(self):
        f = self.adaptive_clf.compute_fatigue()
        if f > 0.65:
            self._plain_log(f"⚠ FATIGUE ALERT: score={f:.2f}  Consider a rest.")

    # ═══════════════════════════════════════════════════════════
    #  SLIDER CALLBACKS
    # ═══════════════════════════════════════════════════════════
    def _on_thr(self, v):
        self.adaptive_clf.threshold = v / 1000.0
        self.thr_lbl.setText(f"{self.adaptive_clf.threshold:.3f}")
        self.ear_gauge.set_threshold(self.adaptive_clf.threshold)

    def _on_dot(self, v):
        self.dot_max_ms = v; self.dot_lbl.setText(f"{v} ms")

    def _on_lgap(self, v):
        self.letter_gap = v / 10.0; self.lgap_lbl.setText(f"{self.letter_gap:.1f} s")

    def _on_wgap(self, v):
        self.word_gap = v / 10.0; self.wgap_lbl.setText(f"{self.word_gap:.1f} s")

    # ═══════════════════════════════════════════════════════════
    #  HELPERS
    # ═══════════════════════════════════════════════════════════
    def _plain_log(self, msg):
        ts = datetime.datetime.now().strftime("%H:%M:%S.%f")[:-3]
        self.plain_log.append(f"[{ts}]  {msg}")
        self.plain_log.moveCursor(QTextCursor.End)

    def _build_ref(self):
        lines = ["─ Letters ──────────────"]
        for k, v in list(MORSE.items())[:26]: lines.append(f"  {v}   {k}")
        lines += ["", "─ Numbers ──────────────"]
        for k, v in list(MORSE.items())[26:]: lines.append(f"  {v}   {k}")
        lines += [
            "", "─ Gestures ──────────────",
            "  3× fast blink    = ⌫ Backspace",
            f"  >{self.letter_gap:.1f}s silence  = commit letter",
            f"  >{self.word_gap:.1f}s silence  = space",
            "", "─ Keyboard Mode ─────────",
            "  SPACE  = dot (.)",
            "  ENTER  = dash (-)",
            "  TAB    = commit letter",
            "  ESC    = back to blink",
            "", "─ NLP ───────────────────",
            "  Unknown Morse → auto-corrected",
            "  Word completions in NLP panel",
            "  Double-click prediction to insert",
        ]
        return "\n".join(lines)

    def closeEvent(self, event):
        self.video_timer.stop(); self.cap.release(); event.accept()


# ─────────────────────────────────────────────────────────────────
#  ENTRY POINT
# ─────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    win = AIMCS()
    win.show()
    snd_ready()
    sys.exit(app.exec_())