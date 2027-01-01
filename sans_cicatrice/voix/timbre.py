# ressemblance de timbre (0-1) avec une voix de reference : timbre.py ref.wav prises...
import sys,os,torch,librosa,numpy as np,warnings; warnings.filterwarnings('ignore')
from chatterbox.models.voice_encoder import VoiceEncoder
from huggingface_hub import hf_hub_download
v=VoiceEncoder(); v.load_state_dict(torch.load(hf_hub_download('ResembleAI/chatterbox','ve.pt'),map_location='cpu')); v.eval(); torch.set_num_threads(1)
w=[librosa.load(f,sr=16000)[0] for f in sys.argv[1:]]; e=v.embeds_from_wavs(w,sample_rate=16000); e=e/np.linalg.norm(e,axis=1,keepdims=True)
print(' '.join(f'{os.path.basename(f)[:-4]}:{float(e[0]@x):.2f}' for f,x in zip(sys.argv[2:],e[1:])))
