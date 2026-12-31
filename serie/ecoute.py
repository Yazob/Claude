# relit le mixage pour verifier que chaque phrase s'entend
import librosa,sys
from faster_whisper import WhisperModel
m=WhisperModel('small',device='cpu',compute_type='int8')
for f in sys.argv[1:]:
    y=librosa.load(f,sr=16000)[0]; print(f)
    for a,b in((0,9.2),(9,16),(15.8,21.8),(21.8,30.3),(39.8,46.5),(52.5,54.4),(57.5,62.7),(62.7,66.4),(66.4,75)):
        s,_=m.transcribe(y[int(a*16000):int(b*16000)],language='fr',beam_size=2); print(f'{a:5.1f}',' / '.join(x.text.strip() for x in s))
