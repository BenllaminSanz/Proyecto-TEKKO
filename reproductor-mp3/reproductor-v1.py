#!/usr/bin/python3
"""Reproductor MP3 v2 TEKKO ONE: SDL2/SDL2_mixer via ctypes."""
from __future__ import annotations
import ctypes, glob, os, random, re, subprocess, sys, time, unicodedata
from pathlib import Path

SDL_INIT_TIMER=1; SDL_INIT_AUDIO=0x10; SDL_INIT_VIDEO=0x20; SDL_INIT_JOYSTICK=0x200; SDL_INIT_GAMECONTROLLER=0x2000; SDL_INIT_EVENTS=0x4000
SDL_WINDOW_FULLSCREEN_DESKTOP=0x1001; SDL_RENDERER_SOFTWARE=1; SDL_QUIT=0x100; SDL_KEYDOWN=0x300; SDL_CONTROLLERBUTTONDOWN=0x651
SDL_JOYAXISMOTION=0x600; SDL_JOYHATMOTION=0x602; SDL_JOYBUTTONDOWN=0x605
SDL_HAT_UP=1; SDL_HAT_RIGHT=2; SDL_HAT_DOWN=4; SDL_HAT_LEFT=8
MIX_INIT_MP3=8; AUDIO_S16SYS=0x8010
DPAD_BUTTONS={13:-1,14:1}
VOLUME_BUTTONS={15:-5,16:5}
RAW_ACTIONS={0:"A",1:"B",2:"X",3:"Y",4:"L1",5:"R1",6:"START",13:"DPAD_UP",14:"DPAD_DOWN",15:"VOLUME_DOWN",16:"VOLUME_UP"}

class SDLVersion(ctypes.Structure):
    _fields_=[("major",ctypes.c_uint8),("minor",ctypes.c_uint8),("patch",ctypes.c_uint8)]
class SDLRect(ctypes.Structure):
    _fields_=[("x",ctypes.c_int),("y",ctypes.c_int),("w",ctypes.c_int),("h",ctypes.c_int)]
class ControllerButton(ctypes.Structure):
    _fields_=[("type",ctypes.c_uint32),("timestamp",ctypes.c_uint32),("which",ctypes.c_int32),("button",ctypes.c_uint8),("state",ctypes.c_uint8),("padding1",ctypes.c_uint8),("padding2",ctypes.c_uint8)]
class JoyButton(ctypes.Structure):
    _fields_=[("type",ctypes.c_uint32),("timestamp",ctypes.c_uint32),("which",ctypes.c_int32),("button",ctypes.c_uint8),("state",ctypes.c_uint8),("padding1",ctypes.c_uint8),("padding2",ctypes.c_uint8)]
class JoyHat(ctypes.Structure):
    _fields_=[("type",ctypes.c_uint32),("timestamp",ctypes.c_uint32),("which",ctypes.c_int32),("hat",ctypes.c_uint8),("value",ctypes.c_uint8),("padding1",ctypes.c_uint8),("padding2",ctypes.c_uint8)]
class JoyAxis(ctypes.Structure):
    _fields_=[("type",ctypes.c_uint32),("timestamp",ctypes.c_uint32),("which",ctypes.c_int32),("axis",ctypes.c_uint8),("padding1",ctypes.c_uint8),("padding2",ctypes.c_uint8),("padding3",ctypes.c_uint8),("value",ctypes.c_int16)]
class SDLEvent(ctypes.Union):
    _fields_=[("type",ctypes.c_uint32),("cbutton",ControllerButton),("jbutton",JoyButton),("jhat",JoyHat),("jaxis",JoyAxis),("padding",ctypes.c_uint8*56)]

GLYPHS={"A":(14,17,17,31,17,17,17),"B":(30,17,17,30,17,17,30),"C":(14,17,16,16,16,17,14),"D":(30,17,17,17,17,17,30),"E":(31,16,16,30,16,16,31),"F":(31,16,16,30,16,16,16),"G":(14,17,16,23,17,17,15),"H":(17,17,17,31,17,17,17),"I":(14,4,4,4,4,4,14),"J":(7,2,2,2,18,18,12),"K":(17,18,20,24,20,18,17),"L":(16,16,16,16,16,16,31),"M":(17,27,21,21,17,17,17),"N":(17,25,25,21,19,19,17),"O":(14,17,17,17,17,17,14),"P":(30,17,17,30,16,16,16),"Q":(14,17,17,17,21,18,13),"R":(30,17,17,30,20,18,17),"S":(15,16,16,14,1,1,30),"T":(31,4,4,4,4,4,4),"U":(17,17,17,17,17,17,14),"V":(17,17,17,17,17,10,4),"W":(17,17,17,21,21,21,10),"X":(17,17,10,4,10,17,17),"Y":(17,17,10,4,4,4,4),"Z":(31,1,2,4,8,16,31),"0":(14,17,19,21,25,17,14),"1":(4,12,4,4,4,4,14),"2":(14,17,1,2,4,8,31),"3":(30,1,1,14,1,1,30),"4":(2,6,10,18,31,2,2),"5":(31,16,16,30,1,1,30),"6":(14,16,16,30,17,17,14),"7":(31,1,2,4,8,8,8),"8":(14,17,17,14,17,17,14),"9":(14,17,17,15,1,1,14)," ":(0,0,0,0,0,0,0),".":(0,0,0,0,0,12,12),",":(0,0,0,0,4,4,8),"-":(0,0,0,31,0,0,0),"_":(0,0,0,0,0,0,31),":":(0,12,12,0,12,12,0),"/":(1,2,2,4,8,8,16),"(":(2,4,8,8,8,4,2),")":(8,4,2,2,2,4,8),"?":(14,17,1,2,4,0,4),"'":(4,4,2,0,0,0,0)}

def log(message): print(f"[reproductor-v1] {message}",file=sys.stderr,flush=True)
def clean_title(text):
    text=Path(text).stem
    text=re.sub(r"\s*\(MP3[_ -]?\d{2,3}K\)","",text,flags=re.IGNORECASE)
    text=re.sub(r"\s*\[(?:MP3[_ -]?)?\d{2,3}K\]","",text,flags=re.IGNORECASE)
    text=re.sub(r"\s*\(OFFICIAL (?:AUDIO|VIDEO)\)","",text,flags=re.IGNORECASE)
    text=re.sub(r"\s+"," ",text).strip(" -_")
    return text or "SIN NOMBRE"
def display(text):
    text=unicodedata.normalize("NFKD",text).encode("ascii","ignore").decode("ascii").upper()
    return "".join(c if c in GLYPHS else "?" for c in text) or "(SIN NOMBRE)"
def read_master_percent():
    try:
        result=subprocess.run(["amixer","-c","0","sget","Master"],capture_output=True,text=True,timeout=2,check=True)
        match=re.search(r"\[(\d{1,3})%\]",result.stdout)
        return int(match.group(1)) if match else None
    except (OSError,subprocess.SubprocessError,ValueError): return None
def set_master_percent(value):
    value=max(5,min(80,(int(value)//5)*5))
    try:
        subprocess.run(["amixer","-c","0","sset","Master",f"{value}%"],capture_output=True,text=True,timeout=2,check=True)
        actual=read_master_percent()
        if actual is None: log(f"ERROR volume readback unavailable after set {value}%"); return None
        log(f"volume set requested={value}% readback={actual}%")
        return actual
    except (OSError,subprocess.SubprocessError) as exc:
        log(f"ERROR changing volume to {value}%: {exc}"); return None
def snapshot_volume():
    try:
        result=subprocess.run(["amixer","-c","0","sget","Master"],capture_output=True,text=True,timeout=2,check=True)
        match=re.search(r"\[(\d{1,3})%\]",result.stdout)
        return int(match.group(1)) if match else None
    except (OSError,subprocess.SubprocessError,ValueError): return None
def restore_volume(value):
    if value is None: log("WARN no saved Master percentage; skip restore"); return
    try:
        subprocess.run(["amixer","-c","0","sset","Master",f"{value}%"],capture_output=True,text=True,timeout=2,check=True)
        actual=snapshot_volume(); log(f"Master restore requested={value}% readback={actual}%")
        if actual!=value: log("ERROR Master restore readback differs")
    except (OSError,subprocess.SubprocessError) as exc: log(f"ERROR restoring Master: {exc}")
def error(sdl):
    raw=sdl.SDL_GetError(); return raw.decode("utf-8","replace") if raw else "sin error SDL"
def load_library(label,names,patterns):
    paths=[]
    for base in ("/usr/lib","/lib","/usr/lib/arm-linux-gnueabihf","/lib/arm-linux-gnueabihf"):
        for name in names:
            p=os.path.join(base,name)
            if os.path.exists(p) and p not in paths: paths.append(p)
    for pattern in patterns:
        for p in sorted(glob.glob(pattern)):
            if p not in paths: paths.append(p)
    failures=[]
    for p in paths:
        try: return ctypes.CDLL(p),p
        except OSError as exc: failures.append(f"{p}: {exc}")
    raise RuntimeError(f"No se pudo cargar {label}: {failures or paths}")
def bind_sdl(s):
    s.SDL_Init.argtypes=[ctypes.c_uint32]; s.SDL_Init.restype=ctypes.c_int; s.SDL_GetError.restype=ctypes.c_char_p
    s.SDL_ClearError.argtypes=[]; s.SDL_GetCurrentVideoDriver.restype=ctypes.c_char_p; s.SDL_GetCurrentAudioDriver.restype=ctypes.c_char_p
    s.SDL_GetVersion.argtypes=[ctypes.POINTER(SDLVersion)]; s.SDL_CreateWindow.argtypes=[ctypes.c_char_p,ctypes.c_int,ctypes.c_int,ctypes.c_int,ctypes.c_int,ctypes.c_uint32]; s.SDL_CreateWindow.restype=ctypes.c_void_p
    s.SDL_DestroyWindow.argtypes=[ctypes.c_void_p]; s.SDL_CreateRenderer.argtypes=[ctypes.c_void_p,ctypes.c_int,ctypes.c_uint32]; s.SDL_CreateRenderer.restype=ctypes.c_void_p; s.SDL_DestroyRenderer.argtypes=[ctypes.c_void_p]
    s.SDL_GetRendererOutputSize.argtypes=[ctypes.c_void_p,ctypes.POINTER(ctypes.c_int),ctypes.POINTER(ctypes.c_int)]; s.SDL_SetRenderDrawColor.argtypes=[ctypes.c_void_p,ctypes.c_uint8,ctypes.c_uint8,ctypes.c_uint8,ctypes.c_uint8]
    s.SDL_RenderClear.argtypes=[ctypes.c_void_p]; s.SDL_RenderFillRect.argtypes=[ctypes.c_void_p,ctypes.POINTER(SDLRect)]; s.SDL_RenderPresent.argtypes=[ctypes.c_void_p]
    s.SDL_PollEvent.argtypes=[ctypes.POINTER(SDLEvent)]; s.SDL_PollEvent.restype=ctypes.c_int; s.SDL_FlushEvents.argtypes=[ctypes.c_uint32,ctypes.c_uint32]; s.SDL_Delay.argtypes=[ctypes.c_uint32]
    s.SDL_NumJoysticks.restype=ctypes.c_int; s.SDL_IsGameController.argtypes=[ctypes.c_int]; s.SDL_IsGameController.restype=ctypes.c_int; s.SDL_JoystickNameForIndex.argtypes=[ctypes.c_int]; s.SDL_JoystickNameForIndex.restype=ctypes.c_char_p
    s.SDL_JoystickOpen.argtypes=[ctypes.c_int]; s.SDL_JoystickOpen.restype=ctypes.c_void_p; s.SDL_JoystickClose.argtypes=[ctypes.c_void_p]
    s.SDL_JoystickNumButtons.argtypes=[ctypes.c_void_p]; s.SDL_JoystickNumButtons.restype=ctypes.c_int; s.SDL_JoystickNumAxes.argtypes=[ctypes.c_void_p]; s.SDL_JoystickNumAxes.restype=ctypes.c_int; s.SDL_JoystickNumHats.argtypes=[ctypes.c_void_p]; s.SDL_JoystickNumHats.restype=ctypes.c_int
    s.SDL_JoystickUpdate.argtypes=[]; s.SDL_JoystickGetButton.argtypes=[ctypes.c_void_p,ctypes.c_int]; s.SDL_JoystickGetButton.restype=ctypes.c_uint8; s.SDL_JoystickGetAxis.argtypes=[ctypes.c_void_p,ctypes.c_int]; s.SDL_JoystickGetAxis.restype=ctypes.c_int16; s.SDL_JoystickGetHat.argtypes=[ctypes.c_void_p,ctypes.c_int]; s.SDL_JoystickGetHat.restype=ctypes.c_uint8; s.SDL_Quit.argtypes=[]
def bind_mixer(m):
    m.Mix_Init.argtypes=[ctypes.c_int]; m.Mix_Init.restype=ctypes.c_int; m.Mix_Quit.argtypes=[]; m.Mix_OpenAudio.argtypes=[ctypes.c_int,ctypes.c_uint16,ctypes.c_int,ctypes.c_int]; m.Mix_OpenAudio.restype=ctypes.c_int
    m.Mix_LoadMUS.argtypes=[ctypes.c_char_p]; m.Mix_LoadMUS.restype=ctypes.c_void_p; m.Mix_PlayMusic.argtypes=[ctypes.c_void_p,ctypes.c_int]; m.Mix_PlayMusic.restype=ctypes.c_int
    m.Mix_PlayingMusic.restype=ctypes.c_int; m.Mix_PausedMusic.restype=ctypes.c_int; m.Mix_PauseMusic.argtypes=[]; m.Mix_ResumeMusic.argtypes=[]; m.Mix_HaltMusic.argtypes=[]; m.Mix_FreeMusic.argtypes=[ctypes.c_void_p]; m.Mix_CloseAudio.argtypes=[]; m.Mix_VolumeMusic.argtypes=[ctypes.c_int]; m.Mix_VolumeMusic.restype=ctypes.c_int; m.Mix_Linked_Version.restype=ctypes.POINTER(SDLVersion)
def tracks_in(root):
    files=sorted((p for p in root.rglob("*") if p.is_file() and p.suffix.lower()==".mp3"),key=lambda p:str(p.relative_to(root)).casefold())
    tracks=[]
    for path in files:
        if path.stat().st_size==0: log(f"WARN skipping empty MP3 file: {path}")
        else: tracks.append(path)
    return tracks
def draw_text(s,r,text,x,y,scale,right):
    for char in text:
        for row,bits in enumerate(GLYPHS.get(char,GLYPHS["?"])):
            for col in range(5):
                if bits & (1 << (4-col)):
                    px=x+col*scale
                    if px+scale>0 and px<right: s.SDL_RenderFillRect(r,ctypes.byref(SDLRect(px,y+row*scale,scale,scale)))
        x+=6*scale
def fit(s,r,text,x,y,maxw,maxh,right):
    if maxw<6 or maxh<7: return
    scale=max(1,min(4,maxw//max(6,len(text)*6),maxh//7)); text=text[:max(1,maxw//(6*scale))]; draw_text(s,r,text,x,y,scale,right)
def render(s,r,tracks,selected,current,state,width,height,scroll,volume,shuffle):
    width=width or 640; height=height or 480
    s.SDL_SetRenderDrawColor(r,14,20,29,255); s.SDL_RenderClear(r)
    s.SDL_SetRenderDrawColor(r,84,190,164,255); draw_text(s,r,"MUSICA / MP3",24,17,3,width)
    s.SDL_SetRenderDrawColor(r,228,235,240,255); title=display(clean_title(tracks[current].name)) if current is not None else "SELECCIONA UNA PISTA"; fit(s,r,title,24,51,width-48,30,width)
    s.SDL_SetRenderDrawColor(r,145,166,181,255); draw_text(s,r,f"{current+1 if current is not None else 0} / {len(tracks)}",24,83,2,width)
    status=f"{state}  VOL {volume if volume is not None else '--'}%  {'SHUFFLE' if shuffle else 'CONTINUO'}"; draw_text(s,r,status,max(24,width-len(status)*12-24),83,2,width)
    top,row,bottom=112,25,height-37; visible=max(1,(bottom-top)//row); first=max(0,min(max(0,selected-visible//2),max(0,len(tracks)-visible)))
    for line,index in enumerate(range(first,min(len(tracks),first+visible))):
        y=top+line*row
        if index==selected: s.SDL_SetRenderDrawColor(r,49,75,93,255); s.SDL_RenderFillRect(r,ctypes.byref(SDLRect(16,y-3,width-32,row)))
        if index==current: s.SDL_SetRenderDrawColor(r,96,222,162,255)
        else: s.SDL_SetRenderDrawColor(r,225,231,236,255)
        fit(s,r,("> " if index==current else "  ")+display(clean_title(tracks[index].name)),27,y,width-52,row-4,width-20)
    s.SDL_SetRenderDrawColor(r,174,188,198,255); fit(s,r,"DPAD/EJE LISTA  IZQ/DER VOLUMEN  A PAUSA  L/R PISTA  X SHUFFLE  B SALIR",14,height-24,width-28,18,width-8); s.SDL_RenderPresent(r)

def run(root):
    s,sp=load_library("SDL2",("libSDL2-2.0.so","libSDL2.so"),("/usr/lib/libSDL2*.so*","/lib/libSDL2*.so*")); m,mp=load_library("SDL2_mixer",("libSDL2_mixer-2.0.so","libSDL2_mixer.so"),("/usr/lib/libSDL2_mixer*.so*","/usr/lib/*/libSDL2_mixer*.so*","/lib/libSDL2_mixer*.so*"))
    log(f"SDL2={sp} SDL2_mixer={mp}"); bind_sdl(s); bind_mixer(m)
    playlist=tracks_in(root)
    if not playlist: raise RuntimeError(f"No hay MP3 bajo {root}")
    log(f"playlist root={root} total={len(playlist)}")
    for i,p in enumerate(playlist): log(f"playlist[{i}]={p}")
    flags=SDL_INIT_TIMER|SDL_INIT_AUDIO|SDL_INIT_VIDEO|SDL_INIT_JOYSTICK|SDL_INIT_GAMECONTROLLER|SDL_INIT_EVENTS
    if s.SDL_Init(flags)!=0: raise RuntimeError(f"SDL_Init: {error(s)}")
    window=renderer=joystick=music=None; mixer_open=mixer_init=False; exit_reason="normal"; initial_master=None
    try:
        version=SDLVersion(); s.SDL_GetVersion(ctypes.byref(version)); log(f"SDL version={version.major}.{version.minor}.{version.patch}")
        for i in range(s.SDL_NumJoysticks()):
            n=s.SDL_JoystickNameForIndex(i); name=n.decode("utf-8","replace") if n else "?"; log(f"joystick[{i}]={name!r} game_controller={bool(s.SDL_IsGameController(i))}")
            if joystick is None: joystick=s.SDL_JoystickOpen(i)
        if not joystick: log("WARN raw joystick unavailable")
        codecs=m.Mix_Init(MIX_INIT_MP3); mixer_init=True; log(f"Mix_Init=0x{codecs:x}")
        if (codecs & MIX_INIT_MP3)==0: raise RuntimeError(f"MP3 decoder missing: {error(s)}")
        if m.Mix_OpenAudio(44100,AUDIO_S16SYS,2,4096)!=0: raise RuntimeError(f"Mix_OpenAudio: {error(s)}")
        mixer_open=True; drv=s.SDL_GetCurrentAudioDriver(); log(f"audio_driver={drv.decode() if drv else 'none'}")
        old_volume=m.Mix_VolumeMusic(128); log(f"Mix_VolumeMusic=128 previous={old_volume}")
        window=s.SDL_CreateWindow(b"Reproductor MP3 TEKKO",0x1FFF0000,0x1FFF0000,640,480,SDL_WINDOW_FULLSCREEN_DESKTOP)
        if not window: raise RuntimeError(f"SDL_CreateWindow: {error(s)}")
        renderer=s.SDL_CreateRenderer(window,-1,SDL_RENDERER_SOFTWARE)
        if not renderer: raise RuntimeError(f"SDL_CreateRenderer: {error(s)}")
        w,h=ctypes.c_int(),ctypes.c_int(); s.SDL_GetRendererOutputSize(renderer,ctypes.byref(w),ctypes.byref(h)); vd=s.SDL_GetCurrentVideoDriver(); log(f"window={w.value}x{h.value} video={vd.decode() if vd else 'none'}")
        s.SDL_Delay(350); s.SDL_FlushEvents(SDL_QUIT,SDL_CONTROLLERBUTTONDOWN)
        selected=0; current=None; music=None; state="STOP"; track_started=0.0; shuffle=False
        initial_master=snapshot_volume(); volume=initial_master
        log(f"initial Master volume={volume}% saved_for_restore={initial_master}%" if volume is not None else "WARN Master volume unavailable")
        bcount=s.SDL_JoystickNumButtons(joystick) if joystick else 0; acount=s.SDL_JoystickNumAxes(joystick) if joystick else 0; hcount=s.SDL_JoystickNumHats(joystick) if joystick else 0
        log(f"raw counts buttons={bcount} axes={acount} hats={hcount}"); oldb={}; oldh={}; olda={}; last_dpad_nav=0.0; last_axis_nav=0.0
        if joystick:
            s.SDL_JoystickUpdate(); oldb={i:int(s.SDL_JoystickGetButton(joystick,i)) for i in range(bcount)}; oldh={i:int(s.SDL_JoystickGetHat(joystick,i)) for i in range(hcount)}
            for i in range(acount):
                v=int(s.SDL_JoystickGetAxis(joystick,i)); olda[i]=-1 if v < -16000 else 1 if v > 16000 else 0
                if olda[i]: log(f"initial axis index={i} value={v}")
            for i,v in oldh.items():
                if v: log(f"initial hat index={i} value=0x{v:02x}")
        def play(index):
            nonlocal music,current,selected,state,track_started
            index%=len(playlist); selected=index
            if music: m.Mix_HaltMusic(); m.Mix_FreeMusic(music); music=None
            s.SDL_ClearError(); music=m.Mix_LoadMUS(os.fsencode(str(playlist[index]))); ptr=ctypes.cast(music,ctypes.c_void_p).value if music else 0; log(f"Mix_LoadMUS index={index} ptr={ptr or 0} error=[{error(s)}]")
            if not music: current=None; state="ERROR"; return False
            s.SDL_ClearError(); rc=m.Mix_PlayMusic(music,0); log(f"Mix_PlayMusic index={index} rc={rc} error=[{error(s)}]")
            if rc!=0: current=None; state="ERROR"; return False
            current=index; state="PLAY"; track_started=time.monotonic(); log(f"playing index={index} path={playlist[index]}"); return True
        def skip(direction):
            base=current if current is not None else selected
            if shuffle and direction>=0 and len(playlist)>1:
                candidates=[i for i in range(len(playlist)) if i!=base]; random.shuffle(candidates)
            else:
                step=1 if direction>=0 else -1
                candidates=[(base+step*offset)%len(playlist) for offset in range(1,len(playlist)+1)]
            for candidate in candidates:
                if play(candidate): return
            log("ERROR all candidate tracks failed")
        def toggle():
            nonlocal state
            if current is None or selected!=current: play(selected)
            elif m.Mix_PausedMusic(): m.Mix_ResumeMusic(); state="PLAY"; log("A resume")
            else: m.Mix_PauseMusic(); state="PAUSE"; log("A pause")
        def set_volume(delta):
            nonlocal volume
            if volume is None: volume=read_master_percent()
            if volume is None: log("ERROR cannot read Master; volume unchanged"); return
            if volume<5 or volume>80:
                volume=max(5,min(80,(volume//5)*5))
                actual=set_master_percent(volume)
                if actual is None: return
                volume=actual
            new_value=max(5,min(80,volume+delta))
            if new_value==volume: log(f"volume limit reached={volume}%"); return
            actual=set_master_percent(new_value)
            if actual is not None: volume=actual
        def button_action(i):
            nonlocal done,exit_reason,shuffle
            action=RAW_ACTIONS.get(i)
            log(f"raw button index={i} action={action or 'UNMAPPED'}")
            if i==0: toggle()
            elif i in (1,6): exit_reason="raw_stop"; done=True
            elif i==2: shuffle=not shuffle; log(f"shuffle={'ON' if shuffle else 'OFF'}")
            elif i==3: log("Y button reserved")
            elif i==4: skip(-1)
            elif i==5: skip(1)
            elif i in DPAD_BUTTONS: navigate(DPAD_BUTTONS[i],"dpad_button")
            elif i in VOLUME_BUTTONS: set_volume(VOLUME_BUTTONS[i])
        def controller_action(button):
            nonlocal done,exit_reason,shuffle
            log(f"controller button index={button}")
            if button==0: toggle()
            elif button in (1,6): exit_reason="controller_stop"; done=True
            elif button in (9,10): skip(-1 if button==9 else 1)
            elif button==2: shuffle=not shuffle; log(f"shuffle={'ON' if shuffle else 'OFF'}")
            elif button==11: navigate(-1,"controller_dpad_up")
            elif button==12: navigate(1,"controller_dpad_down")
            elif button==13: set_volume(-5)
            elif button==14: set_volume(5)
            else: log(f"controller button index={button} action=UNMAPPED")
        def hat_action(value):
            if value&SDL_HAT_UP: navigate(-1,"hat_up")
            elif value&SDL_HAT_DOWN: navigate(1,"hat_down")
            if value&SDL_HAT_LEFT: set_volume(-5)
            elif value&SDL_HAT_RIGHT: set_volume(5)
        def navigate(delta,source):
            nonlocal selected,last_dpad_nav,last_axis_nav
            now=time.monotonic()
            if source.startswith("axis"):
                if now-last_axis_nav<0.18: return
                last_axis_nav=now
            elif source.startswith("controller"):
                pass
            else:
                if now-last_dpad_nav<0.18: return
                last_dpad_nav=now
            selected=(selected+delta)%len(playlist)
            log(f"navigate source={source} selected={selected}")
        # Start the first selection immediately: audio doesn't depend on mapping.
        play(selected)
        event=SDLEvent(); last_poll=last_draw=0.0; done=False
        log("ready v2: raw button 13=up 14=down 15=volume-down 16=volume-up; X shuffle; B/Start exit")
        while not done:
            while s.SDL_PollEvent(ctypes.byref(event)):
                if event.type==SDL_QUIT: done=True; break
                if event.type==SDL_KEYDOWN: log("keyboard event ignored; B/Start exits")
                elif event.type==SDL_JOYBUTTONDOWN: log(f"event button index={event.jbutton.button}; raw polling handles action")
                elif event.type==SDL_CONTROLLERBUTTONDOWN:
                    controller_action(int(event.cbutton.button))
                    if done: break
                elif event.type==SDL_JOYHATMOTION:
                    log(f"event hat index={event.jhat.hat} value=0x{event.jhat.value:02x}")
                    hat_action(int(event.jhat.value))
                elif event.type==SDL_JOYAXISMOTION: log(f"event axis index={event.jaxis.axis} value={event.jaxis.value}")
            now=time.monotonic()
            if joystick and now-last_poll>=0.035:
                s.SDL_JoystickUpdate()
                for i in range(hcount):
                    v=int(s.SDL_JoystickGetHat(joystick,i)); old=oldh.get(i,0)
                    if v!=old:
                        log(f"raw hat index={i} value=0x{v:02x}")
                        hat_action(v & ~old)
                        oldh[i]=v
                for i in range(acount):
                    v=int(s.SDL_JoystickGetAxis(joystick,i)); direction=-1 if v < -16000 else 1 if v > 16000 else 0; old=olda.get(i,0)
                    if direction!=old:
                        log(f"raw axis index={i} value={v} direction={direction}")
                        if direction and direction!=old and i==1:
                            if direction==-1: navigate(-1,"axis_1_up")
                            else: navigate(1,"axis_1_down")
                        olda[i]=direction
                for i in range(bcount):
                    down=int(s.SDL_JoystickGetButton(joystick,i)); old=oldb.get(i,0)
                    if down and not old: button_action(i)
                    oldb[i]=down
                    if done: break
                last_poll=now
            if current is not None and state=="PLAY" and now-track_started>0.5 and not m.Mix_PlayingMusic(): log(f"track finished index={current}; auto-next"); skip(1)
            if now-last_draw>=0.1:
                scroll=max(0,selected-6); render(s,renderer,playlist,selected,current,state,w.value or 640,h.value or 480,scroll,volume,shuffle); last_draw=now
            if not done: s.SDL_Delay(10)
    finally:
        if mixer_open: m.Mix_HaltMusic()
        if music: m.Mix_FreeMusic(music)
        if mixer_open: m.Mix_CloseAudio()
        restore_volume(initial_master)
        if mixer_init: m.Mix_Quit()
        if joystick: s.SDL_JoystickClose(joystick)
        if renderer: s.SDL_DestroyRenderer(renderer)
        if window: s.SDL_DestroyWindow(window)
        s.SDL_Quit(); log(f"cleanup reason={exit_reason}")
    return 0

def main():
    root=Path(sys.argv[1]) if len(sys.argv)>1 else Path("/storage/roms/music")
    if len(sys.argv)>2 or not root.is_dir():
        print("Uso: reproductor-v1.py [/storage/roms/music]",file=sys.stderr); return 2
    try: return run(root)
    except Exception as exc: log(f"FATAL {type(exc).__name__}: {exc}"); return 1
if __name__=="__main__": raise SystemExit(main())
