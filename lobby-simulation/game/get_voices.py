"""Downloads the two free Kazakh speech models (about 6 GB of traffic, about 4 GB stay on the disk)."""
import shutil, subprocess, sys
from pathlib import Path
from huggingface_hub import hf_hub_download, snapshot_download

HERE = Path(__file__).resolve().parent
SAFE = ["*.json", "*.txt", "*.jinja", "*.safetensors", "*.yaml", "*.model"]  # plain data only, nothing that can carry a program


def main():
    OUT = HERE / "models" / "stt_kk"
    if not (OUT / "model.bin").exists() or not (OUT / "tokenizer.json").exists():
        print("Kazakh speech recognition...", flush=True)
        src = snapshot_download("abilmansplus/whisper-turbo-ksc2", allow_patterns=SAFE)
        shutil.rmtree(OUT, ignore_errors=True)
        OUT.parent.mkdir(exist_ok=True)
        subprocess.run([sys.executable, "-m", "ctranslate2.converters.transformers", "--model", src, "--output_dir", str(OUT), "--quantization", "int8"], check=True)
        for f in ("tokenizer.json", "preprocessor_config.json"):
            shutil.copy(hf_hub_download("openai/whisper-large-v3-turbo", f), OUT / f)
    print("Voices...", flush=True)
    snapshot_download("k2-fsa/OmniVoice", allow_patterns=SAFE)
    print("Everything is ready.")


if __name__ == "__main__":
    main()
