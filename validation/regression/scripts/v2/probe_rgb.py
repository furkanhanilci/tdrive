import glob,numpy as np,socket,json,cv2
s=socket.socket(socket.AF_UNIX,socket.SOCK_STREAM)
s.connect('outputs/v2/vision/detector.sock')
stream=s.makefile('rb')
for k in ['lead','cut','clear','visible']:
    paths=glob.glob('outputs/v2/fused2/'+k+'*/*.npz')
    if not paths:continue
    a=np.load(paths[0])['rgb']
    for w in (384,216,144,96):
        h=int(w*9/32)
        crop=a[108-h:108+h,192-w//2:192+w//2]
        for gamma in (1,2.2):
            b=cv2.cvtColor(cv2.resize(np.uint8(255*(crop/255.)**gamma),(384,216)),cv2.COLOR_RGB2BGRA)
            s.sendall(b'\x01'+b.tobytes())
            d=json.loads(stream.readline())['boxes'][0]
            print(k,w,gamma,[[round(v,2) for v in z] for z in d[:2]])
