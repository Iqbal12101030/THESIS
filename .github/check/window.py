import ctypes,subprocess,sys,threading,time
from ctypes import wintypes
sys.path.insert(0,'.')
from src.cem2d_python import gui
def note(k,v): print(f'::notice title={k}::{v}',flush=True)
u=ctypes.windll.user32
def close(title,wait):
    end=time.time()+wait
    while time.time()<end:
        h=u.FindWindowW(None,title)
        if h:
            r=wintypes.RECT();u.GetWindowRect(h,ctypes.byref(r));time.sleep(1.5);u.PostMessageW(h,0x10,0,0);return (r.left,r.top,r.right,r.bottom)
        time.sleep(.2)
res={}
t=threading.Thread(target=lambda:res.update(r=close('Elevation grid',20)));t.start()
p=gui.file_dialog('dem');t.join();

app=gui.App();main=threading.Thread(target=app.serve);main.start()
seen=[];h=app._handler
t0=time.time();gui.open_window(app.url)
while not app._viewers and time.time()-t0<60:time.sleep(.1)

app.session.load({'dem_path':str(gui.EXAMPLES/'DEM_Example.txt.gz')});app.session.run({'days':'10'})
time.sleep(12)
from PIL import ImageGrab
ImageGrab.grab().save('shot.png')
import base64,io
for q in (60,45,30,20):
    b=io.BytesIO();ImageGrab.grab().convert('RGB').resize((768,576)).save(b,'JPEG',quality=q);z=base64.b64encode(b.getvalue()).decode()
    if len(z)<7*3900: break
for i in range(0,min(len(z),7*3900),3900): note(f'img{i//3900}',z[i:i+3900])
note('run',f'{app.session.phase} day {app.session.frame["counter"]} viewers={app._viewers}')
close('BCEM',10);t0=time.time();main.join(20)
note('closed',f'app stopped={not main.is_alive()} after {time.time()-t0:.1f}s')
gui.os._exit(0 if not main.is_alive() and app._last_seen and res['r'] else 1)
