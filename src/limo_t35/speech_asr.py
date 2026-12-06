"""Local ASR worker interface and WAV validation for the cockpit."""
import base64
import io
import json
import os
from pathlib import Path
import select
import subprocess
import threading
import wave

SAMPLE_RATE = 16000
MAX_SECONDS = 15
MAX_AUDIO_BODY = 680000
REQUIRED_MODEL_FILES = tuple(
    f'openvino_{name}.{extension}'
    for name in ('encoder_model', 'decoder_model', 'tokenizer', 'detokenizer')
    for extension in ('xml', 'bin')
)


# transcribe 驗證 WAV 容器與取樣規格後，取出 16 kHz 單聲道的 16-bit PCM。
def audio_frames(wav_bytes):
    try:
        with wave.open(io.BytesIO(wav_bytes), 'rb') as recording:
            count = recording.getnframes()
            if (recording.getframerate(), recording.getnchannels(), recording.getsampwidth()) != (SAMPLE_RATE, 1, 2):
                raise ValueError('錄音需為 16 kHz 單聲道 PCM。')
            if not 0 < count <= SAMPLE_RATE * MAX_SECONDS:
                raise ValueError('錄音長度需在 15 秒以內。')
            frames = recording.readframes(count)
            if len(frames) != count * 2:
                raise ValueError('錄音資料不完整。')
            return frames
    except (wave.Error, EOFError) as error:
        raise ValueError('錄音格式無法辨識。') from error


class SpeechBusy(Exception):
    pass


# HTTP handler 透過此物件呼叫獨立的 Breeze ASR Python 程序。
class SpeechRecognizer:
    def __init__(self, python, model, device='GPU', timeout=90):
        self.python = Path(python)
        self.model = Path(model)
        self.device = device
        self.timeout = timeout
        self.lock = threading.Lock()
        self.process = None

    @property
    def available(self):
        return self.python.is_file() and all((self.model / name).is_file() for name in REQUIRED_MODEL_FILES)

    # 轉錄端點傳 WAV bytes 和可辨識的地名，回傳辨識文字及建議。
    def transcribe(self, wav_bytes, names):
        frames = audio_frames(wav_bytes)
        return self._request({'pcm': base64.b64encode(frames).decode('ascii'), 'names': names})

    # 喚醒或手動錄音前載入模型，回覆就緒後才開始收指令。
    def warmup(self):
        return self._request({'warmup': True})

    # warmup 與 transcribe 共用 JSON Lines 傳輸，鎖避免兩筆請求交錯讀取。
    def _request(self, payload):
        if not self.available:
            raise ConnectionError('語音模型尚未安裝或匯出，請先使用文字輸入。')
        if not self.lock.acquire(blocking=False):
            raise SpeechBusy('正在處理另一段錄音，請稍後再試。')
        try:
            if self.process is None or self.process.poll() is not None:
                self.stop()
                self.process = subprocess.Popen(
                    [str(self.python), str(Path(__file__).with_name('speech_worker.py')),
                     str(self.model), self.device], env={**os.environ, 'OMP_NUM_THREADS': '2', 'OPENBLAS_NUM_THREADS': '1'}, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                )
            command = json.dumps(payload).encode()
            self.process.stdin.write(command + b'\n')
            self.process.stdin.flush()
            ready, _, _ = select.select([self.process.stdout], [], [], self.timeout)
            if not ready:
                self.stop()
                raise TimeoutError('本機語音辨識逾時。')
            result = json.loads(self.process.stdout.readline())
            if 'error' in result:
                raise ValueError(result['error'])
            return result
        except (BrokenPipeError, json.JSONDecodeError) as error:
            self.stop()
            raise ConnectionError('本機語音辨識程序已停止。') from error
        finally:
            self.lock.release()

    def stop(self):
        if self.process is not None:
            self.process.terminate()
            try:
                self.process.wait(timeout=2)
            except subprocess.TimeoutExpired:
                self.process.kill()
                self.process.wait()
            self.process.stdin.close()
            self.process.stdout.close()
            self.process = None

    # main 關機時先取得傳輸鎖，再停止 ASR 子程序。
    def close(self):
        with self.lock:
            self.stop()
