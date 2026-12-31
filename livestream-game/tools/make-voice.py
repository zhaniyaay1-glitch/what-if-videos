"""Generates public/voice/*.mp3 with the open Qwen3-TTS model (Apache 2.0), on this computer.
Usage: node tools/lines.mjs > lines.json && python make-voice.py MODEL_DIR lines.json OUT_DIR [part/of]"""
import json, os, subprocess, sys, tempfile
import soundfile as sf, torch
from qwen_tts import Qwen3TTSModel

model_dir, lines, out = sys.argv[1:4]
part, of = map(int, (sys.argv[4] if len(sys.argv) > 4 else '1/1').split('/'))
VOICE = {
    'D': ('Serena', 'Тёплый, спокойный голос диспетчера, говорит негромко и ласково.'),
    'T': ('Aiden', 'Живой молодой парень, говорит бодро и просто.'),
    'K': ('Ryan', 'Спокойный мужчина, говорит честно и немного смущённо.'),
    'A': ('Ono_Anna', 'Маленькая весёлая девочка.'),
    'S': ('Dylan', 'Взрослый мужчина, говорит торопливо и взволнованно.'),
    'O': ('Vivian', 'Пожилая энергичная соседка, говорит громко и с возмущением.'),
    'L': ('Uncle_Fu', 'Старый добрый лифтёр, говорит хрипло и медленно.'),
}
torch.manual_seed(7)
tts = Qwen3TTSModel.from_pretrained(model_dir, device_map='cpu', dtype=torch.bfloat16)
for i, l in enumerate(json.load(open(lines, encoding='utf8'))):
    target = os.path.join(out, l['id'] + '.mp3')
    if i % of != part - 1 or os.path.exists(target):
        continue
    speaker, mood = VOICE[l['who']]
    wav, sr = tts.generate_custom_voice(text=l['say'], language='Russian', speaker=speaker, instruct=mood)
    with tempfile.NamedTemporaryFile(suffix='.wav') as t:
        sf.write(t.name, wav[0], sr)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', t.name, '-af', 'loudnorm=I=-16:TP=-1.5', '-ar', '44100',
                        '-ac', '1', '-b:a', '64k', target], check=True)
    print(l['id'], round(len(wav[0]) / sr, 1), flush=True)
