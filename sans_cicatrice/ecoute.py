# relit le mixage pour verifier que chaque phrase s'entend
import librosa,sys
from faster_whisper import WhisperModel
m=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=4)
for f in sys.argv[1:]:
    y=librosa.load(f,sr=16000)[0]; print(f)
    for a,b in((0,9.4),(9.5,18),(17.7,24.4),(24.3,33.3),(33.2,41.4),(42.8,51),(51,57.6),(57.6,62.2),(66,71.2),(71.4,78.9),(95,97.6),(101,107.4),(107.3,117)):
        s,_=m.transcribe(y[int(a*16000):int(b*16000)],language='fr',beam_size=2,condition_on_previous_text=False); print(f'{a:5.1f}',' / '.join(x.text.strip() for x in s),flush=True)
