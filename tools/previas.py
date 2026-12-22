"""Cria as prévias mudas de 6 segundos dos vídeos da capa em assets/img/videos/ e o rosto do colunista. Precisa de ffmpeg e Pillow."""
import json, pathlib, subprocess, time
from PIL import Image

RAIZ = pathlib.Path(__file__).resolve().parent.parent
IMG = RAIZ / 'assets' / 'img'
notas = json.loads((RAIZ / 'dados' / 'notas.json').read_text(encoding='utf-8'))
notas.sort(key=lambda n: n['data'], reverse=True)

if not (IMG / 'ney-rosto.webp').exists():
    im = Image.open(IMG / 'ney.webp').convert('RGBA')
    fundo = Image.new('RGBA', im.size, (245, 245, 248, 255))
    fundo.alpha_composite(im)
    fundo.convert('RGB').crop((365, 10, 615, 260)).resize((192, 192), Image.LANCZOS).save(IMG / 'ney-rosto.webp', quality=86)

for n in [n for n in notas if n.get('video')][:10]:
    alvo = IMG / 'videos' / f"{n['id']}.mp4"
    if alvo.exists():
        continue
    r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', '1', '-t', '6', '-i', n['video'], '-an', '-vf', 'scale=360:-2,fps=24', '-c:v', 'libx264',
                        '-crf', '30', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', str(alvo)], capture_output=True, text=True)
    print(n['id'], alvo.stat().st_size // 1024 if alvo.exists() else r.stderr[-200:], flush=True)
    time.sleep(2)
