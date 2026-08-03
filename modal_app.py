import ctypes
import glob
import io
import os
import modal


def _load_cuda_libs():
    """Dynamically load CUDA/cuBLAS/cuDNN libraries from nvidia pip packages."""
    for pkg in ["nvidia.cublas", "nvidia.cudnn", "nvidia.cuda_runtime", "nvidia.cuda_nvrtc"]:
        try:
            mod = __import__(pkg, fromlist=["lib"])
            if hasattr(mod, "__path__"):
                lib_dir = os.path.join(mod.__path__[0], "lib")
                if os.path.exists(lib_dir):
                    os.environ["LD_LIBRARY_PATH"] = lib_dir + ":" + os.environ.get("LD_LIBRARY_PATH", "")
                    for so in sorted(glob.glob(os.path.join(lib_dir, "*.so*"))):
                        try:
                            ctypes.CDLL(so, mode=ctypes.RTLD_GLOBAL)
                        except Exception:
                            pass
        except Exception:
            pass


image = (
    modal.Image.debian_slim(python_version="3.13")
    .apt_install("ffmpeg")
    .pip_install(
        "faster-whisper",
        "torchaudio",
        "nvidia-cublas-cu12",
        "nvidia-cudnn-cu12",
        "nvidia-cuda-runtime-cu12",
        "nvidia-cuda-nvrtc-cu12",
    )
)

app = modal.App("voice-notes-transcriber", image=image)


@app.cls(
    gpu="T4",
    scaledown_window=300,
)
class Transcriber:
    @modal.enter()
    def load_model(self):
        _load_cuda_libs()
        from faster_whisper import WhisperModel

        self.model = WhisperModel("large-v3-turbo", device="cuda", compute_type="float16")

    @modal.method()
    def transcribe(self, audio_bytes: bytes) -> str:
        """Transcribe raw audio WAV bytes and return text."""
        audio_stream = io.BytesIO(audio_bytes)
        segments, _ = self.model.transcribe(audio_stream, beam_size=5)
        text = " ".join([segment.text.strip() for segment in segments])
        return text.strip()


@app.function(gpu="T4")
def transcribe(audio_bytes: bytes) -> str:
    transcriber = Transcriber()
    return transcriber.transcribe.remote(audio_bytes)
