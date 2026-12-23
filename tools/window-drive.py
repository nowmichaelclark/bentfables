#!/usr/bin/env python3
"""Drives the real app window with no screen, and takes pictures of it.

It opens a scene in `target/release/bent app` under Xvfb (1320 x 820),
sends the mouse and the keys, and saves pictures of the window. Use it to
see a new control before Mikey does. `src/app/window_tests.rs` checks the
words and the files; this shows how it looks. Give it a copy of a scene if
a step saves.

Setup in the cloud: `apt-get install -y libxkbcommon-x11-0 libgl1-mesa-dri`
and `pip install python-xlib` in a venv. ImageMagick (`import`) and Xvfb
are there.

  python window-drive.py SCENE STEP ...

Steps, in window pixels: click:X,Y  drag:X,Y,X2,Y2  wheel:X,Y,N (N below
0 is down)  key:NAME (space, Home, s)  wait:SECONDS  shot:FILE.png
"""
import sys,time,subprocess,os
from Xlib import display,X,XK
from Xlib.ext import xtest
sc,steps=sys.argv[1],sys.argv[2:]
xv=subprocess.Popen(['Xvfb',':77','-screen','0','1320x820x24'],stderr=subprocess.DEVNULL); time.sleep(1.5)
env=dict(os.environ,DISPLAY=':77',LIBGL_ALWAYS_SOFTWARE='1')
app=subprocess.Popen(['target/release/bent','app',sc],env=env); time.sleep(5)
d=display.Display(':77'); r=d.screen().root
for w in r.query_tree().children:
    if w.get_geometry().width>500: w.configure(x=0,y=0,width=1320,height=820); w.set_input_focus(X.RevertToParent,X.CurrentTime)
d.sync(); time.sleep(1.5)
def mv(x,y): xtest.fake_input(d,X.MotionNotify,x=int(x),y=int(y)); d.sync(); time.sleep(.12)
def bt(e,b=1): xtest.fake_input(d,e,b); d.sync(); time.sleep(.12)
for s in steps:
    k,_,a=s.partition(':')
    if k=='wait': time.sleep(float(a))
    elif k=='shot': subprocess.run(['import','-window','root',a],env=env)
    elif k=='key':
        c=d.keysym_to_keycode(XK.string_to_keysym(a)); xtest.fake_input(d,X.KeyPress,c); d.sync(); time.sleep(.08); xtest.fake_input(d,X.KeyRelease,c); d.sync(); time.sleep(.4)
    else:
        v=[float(q) for q in a.split(',')]
        mv(*v[:2])
        if k=='click': bt(X.ButtonPress); bt(X.ButtonRelease)
        if k=='wheel':
            for _ in range(int(abs(v[2]))): bt(X.ButtonPress,4 if v[2]>0 else 5); bt(X.ButtonRelease,4 if v[2]>0 else 5)
        if k=='drag':
            bt(X.ButtonPress)
            for i in range(1,9): mv(v[0]+(v[2]-v[0])*i/8,v[1]+(v[3]-v[1])*i/8)
            time.sleep(.3); bt(X.ButtonRelease)
        time.sleep(.6)
app.terminate(); xv.terminate()
