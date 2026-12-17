import json, os, wave, sys
import numpy as np, sherpa_onnx
R=os.path.dirname(os.path.abspath(__file__)); P='/home/user/yazan/tools/tts/kokoro-en-v0_19'
N=json.load(open(f'{R}/narration.json')); sid=int(sys.argv[1]) if len(sys.argv)>1 else N['sid']
tts=sherpa_onnx.OfflineTts(sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(kokoro=sherpa_onnx.OfflineTtsKokoroModelConfig(model=f'{P}/model.onnx',voices=f'{P}/voices.bin',tokens=f'{P}/tokens.txt',data_dir=f'{P}/espeak-ng-data'),num_threads=4)))
d={}
for L in N['lines']:
    g=tts.generate(L['tts'],sid=sid,speed=L['speed']); sr=g.sample_rate; a=np.array(g.samples,dtype=np.float32)
    env=np.convolve(np.abs(a),np.ones(240)/240,'same'); i=np.where(env>0.012)[0]; a=a[max(0,i[0]-int(.03*sr)):i[-1]+int(.05*sr)]
    with wave.open(f'{R}/vo/{L["id"]}.wav','wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(a,-1,1)*32767).astype(np.int16).tobytes())
    d[L['id']]=round(len(a)/sr,2)
json.dump(d,open(f'{R}/vo/durations.json','w')); print(d)
for L in N['lines']: print(L['id'], L['t'], '->', round(L['t']+d[L['id']],2))
