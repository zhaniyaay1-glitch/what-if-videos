# vosk-browser 0.0.8 with one small change: the worker tells how much of the model has arrived
import re,base64
s=open('/home/user/work/vk/npm/package/dist/vosk.js').read(); m=re.search(r"createBase64WorkerFactory\('([A-Za-z0-9+/=]+)'",s); w=base64.b64decode(m.group(1)).decode('utf8'); a="bytesWritten=bytesWritten+value.length;"; assert w.count(a)==1
w=w.replace(a,a+'self.postMessage({event:"progress",percent:length?Math.round(100*bytesWritten/length):0});'); s=s[:m.start(1)]+base64.b64encode(w.encode('utf8')).decode()+s[m.end(1):]
open('/home/user/work/game/web/lib/vosk.js','w').write('/* vosk-browser 0.0.8, Apache License 2.0, https://github.com/ccoreilly/vosk-browser - changed: the worker reports the download progress */\n'+s); print(len(s))
