#!/usr/bin/env python3
import os, random, string, subprocess, sys, zlib, json

ROOT = os.path.dirname(os.path.abspath(__file__))          # .../ll-padr-livive-net/evals
REPO = os.path.dirname(ROOT)                                # .../ll-padr-livive-net
PACT_REPO = os.environ.get('PACT_REPO', os.path.join(REPO, '..', 'll-pact-livive-net'))
NSC = os.environ.get('NSC_BIN', os.path.join(PACT_REPO, 'codec', 'nsc', 'target', 'release', 'nsc'))
OUT = os.path.join(ROOT, 'out')
FIX = os.path.join(REPO, 'fixtures')
os.makedirs(FIX, exist_ok=True)
os.makedirs(OUT, exist_ok=True)

if not os.path.exists(NSC):
    sys.exit(
        f'NSC binary not found: {NSC}\n'
        f'Build it (cd {PACT_REPO}/codec/nsc && cargo build --release) or set NSC_BIN.'
    )

random.seed(42)
alpha = string.ascii_letters + string.digits + ' \n\t{}[],:\"-_./'

def make_random_text(n):
    # JSON-ish random text with some repetition
    chunks = []
    words = [''.join(random.choice(string.ascii_lowercase) for _ in range(random.randint(3,10))) for _ in range(200)]
    while len(''.join(chunks)) < n:
        if random.random() < 0.3:
            chunks.append(random.choice(words))
        else:
            chunks.append(random.choice(alpha))
        if random.random() < 0.1:
            chunks.append(random.choice(words) + ' ')
    s=''.join(chunks)[:n]
    return s.encode('utf-8')

sizes = [1024, 10*1024, 100*1024]
# also include the real JSON
real = os.path.join(REPO, 'examples', 'commit_event', 'commit_event.min.json')

def run_case(name, data):
    inp = os.path.join(FIX, name)
    open(inp,'wb').write(data)
    case_out = os.path.join(OUT, name)
    os.makedirs(case_out, exist_ok=True)
    # run nsc
    p = subprocess.run([NSC, inp, case_out], capture_output=True, text=True)
    res = {'name':name,'input_bytes':len(data),'rc':p.returncode}
    # parse output
    for line in p.stdout.splitlines():
        if '=' in line:
            k,v=line.split('=',1)
            res[k.strip()]=v.strip()
    # checks
    dec_path = os.path.join(case_out, name + '.nsc2.decoded.json')
    if os.path.exists(dec_path):
        dec=open(dec_path,'rb').read()
        res['nsc2_roundtrip']= (dec==data)
    defl_path = os.path.join(case_out, name + '.deflate')
    if os.path.exists(defl_path):
        raw=open(defl_path,'rb').read()
        try:
            d=zlib.decompress(raw,-15)
            res['deflate_valid']=True
            res['deflate_roundtrip']=(d==data)
        except Exception as e:
            res['deflate_valid']=False
            res['deflate_error']=str(e)
    zip_path = os.path.join(case_out, name + '.nsc3.zip')
    sys_zip = os.path.join(case_out, name + '.system.zip')
    if os.path.exists(zip_path):
        res['nsc3_zip_bytes']=os.path.getsize(zip_path)
        t=subprocess.run(['unzip','-t',zip_path], capture_output=True, text=True)
        p2=subprocess.run(['unzip','-p',zip_path], capture_output=True)
        res['unzip_test_ok']= (t.returncode==0)
        res['unzip_byte_equal']= (p2.returncode==0 and p2.stdout==data)
    if os.path.exists(sys_zip):
        res['system_zip_bytes']=os.path.getsize(sys_zip)
    if 'nsc3_zip_bytes' in res and 'system_zip_bytes' in res:
        res['zip_delta_bytes']=res['nsc3_zip_bytes']-res['system_zip_bytes']
        res['zip_delta_pct']=round((res['zip_delta_bytes']/res['system_zip_bytes'])*100,2)
    return res

results=[]
for sz in sizes:
    results.append(run_case(f'random_{sz}.txt', make_random_text(sz)))
# real
if os.path.exists(real):
    results.append(run_case('commit_event.min.json', open(real,'rb').read()))
else:
    print('NOTE: real input not found at', real, file=sys.stderr)

# print table
print(json.dumps(results, indent=2))
