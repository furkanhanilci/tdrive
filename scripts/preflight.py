"""Check exact tree contents including nested Office XML. Never print secrets."""
from pathlib import Path
import io, subprocess, sys, zipfile, re
badpath=re.compile(r'(^|/)(\.env[^/]*|\.aws|id_rsa|\.ssh|\.venv|venv|conda|CarlaUE4|__pycache__|node_modules)(/|$)|\.(pt|ckpt|pth|engine|onnx|safetensors|bin|gguf|pem|key|so|pkl|exe|sock|pyc|zip)$',re.I)
secret=re.compile(rb'-----BEGIN (?:RSA |OPENSSH |EC )?PRIVATE KEY|gh[pousr]_[a-zA-Z0-9]{32,}|github_pat_\w{40,}|hf_[a-zA-Z0-9]{30,}|(?:AKIA|ASIA)[A-Z0-9]{16}|sk-(?:proj-)?[a-zA-Z0-9_-]{32,}|://[\w.%+-]{1,70}:[^@\s/<>\(\)]{3,80}@|(?i:\b(?:[a-z_]*api_key|access_token|password|passwd|client_secret)\s*["\x27]?\s*[=:]\s*["\x27][a-zA-Z0-9_./+!@-]{8,})')
def check(data,name):
    if len(data)>50_000_000 or badpath.search(name) or data.startswith((b'\x7fELF',b'MZ\x90\x00')) or secret.search(data):return False
    if data.startswith(b'%PDF'):
        text=subprocess.run(['pdftotext','-','-'],input=data,capture_output=True,check=True).stdout
        if secret.search(text):return False
    if data.startswith(b'PK\x03\x04'):
        if not name.endswith(('.docx','.xlsx')):return False
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            return all(x.file_size<=50_000_000 and check(z.read(x),x.filename) for x in z.infolist())
    return True
def scan(tree):
    files=subprocess.check_output(['git','ls-tree','-rz',tree]).split(b'\0')[:-1]
    p=subprocess.Popen(['git','cat-file','--batch'],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
    bad=largest=0
    for file in files:
        meta,name=file.split(b'\t',1); mode,kind,sha=meta.split()
        if mode not in (b'100644',b'100755') or kind!=b'blob':raise ValueError(name)
        p.stdin.write(sha+b'\n');p.stdin.flush()
        size=int(p.stdout.readline().split()[-1]);largest=max(largest,size)
        data=p.stdout.read(size); assert p.stdout.read(1)==b'\n'
        if not check(data,name.decode()):
            print('BLOCKED',name.decode());bad+=1
    p.stdin.close();assert p.wait()==0
    print(tree,len(files),'files, largest',largest,'bytes, blocked',bad)
    if not files or bad:raise SystemExit(1)
if __name__=='__main__':
    for tree in sys.argv[1:] or [subprocess.check_output(['git','write-tree']).decode().strip()]:scan(tree)
