# Hár kúni 1 Reel jasap Instagram ga qoyadı. Isletiw: python autopost.py
import os, sys, json, time, shutil, subprocess, requests
os.chdir(os.path.dirname(os.path.abspath(__file__)))
API = 'v25.0'
UID = os.environ['IG_USER_ID']; TOKEN = os.environ['IG_TOKEN']
H = {'Authorization': 'Bearer ' + TOKEN}

names = [n.strip() for n in open('names.txt', encoding='utf-8') if n.strip()]
state = json.load(open('state.json')) if os.path.exists('state.json') else {'i': 0}
i = state['i']
if i >= len(names):
    sys.exit('Hámme atlar qoyıldı.')
name = names[i]
print('Búgin:', name)

subprocess.run([sys.executable, 'render_perizat.py', name, 'silent.mp4'], check=True)
if os.path.exists('1002072113.mp4'):
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', 'silent.mp4', '-i', '1002072113.mp4', '-map', '0:v', '-map', '1:a',
                    '-t', '22', '-af', 'afade=t=in:st=0:d=0.5,afade=t=out:st=20.3:d=1.7', '-c:v', 'copy', '-c:a', 'aac',
                    'today.mp4'], check=True)
else:
    shutil.copy('silent.mp4', 'today.mp4')

# 1) container jasaw (resumable)
r = requests.post(f'https://graph.instagram.com/{API}/{UID}/media', headers=H,
                  data={'media_type': 'REELS', 'upload_type': 'resumable', 'caption': f'Sen ushın {name} 🌹'})
r.raise_for_status(); cid = r.json()['id']
# 2) videoni júklew
size = os.path.getsize('today.mp4')
with open('today.mp4', 'rb') as f:
    u = requests.post(f'https://rupload.facebook.com/ig-api-upload/{API}/{cid}',
                      headers={'Authorization': 'OAuth ' + TOKEN, 'offset': '0', 'file_size': str(size)}, data=f)
u.raise_for_status()
# 3) tayın bolǵanın kútiw
for _ in range(60):
    s = requests.get(f'https://graph.instagram.com/{API}/{cid}', params={'fields': 'status_code', 'access_token': TOKEN}).json()
    print(s)
    if s.get('status_code') == 'FINISHED': break
    if s.get('status_code') == 'ERROR': sys.exit('Instagram qate berdi: ' + str(s))
    time.sleep(10)
# 4) járiyalaw
p = requests.post(f'https://graph.instagram.com/{API}/{UID}/media_publish', headers=H, data={'creation_id': cid})
p.raise_for_status()
state['i'] = i + 1
json.dump(state, open('state.json', 'w'))
print('Qoyıldı:', name, p.json())
