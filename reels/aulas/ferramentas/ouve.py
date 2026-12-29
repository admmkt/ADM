import sys,sherpa_onnx,soundfile as sf
import os;d=os.environ['TRAB']+'/asr/sherpa-onnx-whisper-small/small-';r=sherpa_onnx.OfflineRecognizer.from_whisper(encoder=d+'encoder.int8.onnx',decoder=d+'decoder.int8.onnx',tokens=d+'tokens.txt',language='pt',num_threads=2)
for f in sys.argv[1:]:
    a,sr=sf.read(f,dtype='float32');s=r.create_stream();s.accept_waveform(sr,a);r.decode_stream(s);print(f,s.result.text)
