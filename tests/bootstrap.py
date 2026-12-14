"""Run the real bootstrap against host service shims and the actual payload."""
from pathlib import Path
import sys,hashlib,os,shutil,subprocess,tempfile,lzma
ROOT=Path(__file__).resolve().parents[1]
work=Path(sys.argv[1])
(work/'switch.h').write_text(r'''
#pragma once
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <openssl/sha.h>
typedef int Result;typedef uint64_t u64;typedef struct {int unused;} PadState;
#define SHA256_HASH_SIZE 32
typedef SHA256_CTX Sha256Context;
#define sha256ContextCreate(x) SHA256_Init(x)
#define sha256ContextUpdate(x,p,n) SHA256_Update(x,p,n)
#define sha256ContextGetHash(x,p) SHA256_Final(p,x)
#define R_FAILED(x) ((x)!=0)
enum {HidNpadStyleSet_NpadStandard=1,HidNpadButton_B=1,HidNpadButton_Plus=2};
static void consoleInit(void *p){(void)p;}
static void consoleExit(void *p){(void)p;}
static void consoleUpdate(void *p){(void)p;}
static void padConfigureInput(int n,int s){(void)n;(void)s;}
static void padInitializeDefault(PadState *p){(void)p;}
static void padUpdate(PadState *p){(void)p;}
static int padGetButtonsDown(PadState *p){(void)p;return 1;}
static bool appletMainLoop(void){return false;}
bool envHasNextLoad(void);Result romfsInit(void);void romfsExit(void);
Result fsdevCommitDevice(const char *);Result envSetNextLoad(const char *,const char *);
''')
(work/'probe.c').write_text(r'''
#include <assert.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include "switch.h"
bool envHasNextLoad(void){return getenv("NO_NEXT_LOAD")==NULL;}
Result romfsInit(void){return getenv("NO_ROMFS")?1:0;}
void romfsExit(void){}
Result fsdevCommitDevice(const char *p){assert(!strcmp(p,"sdmc"));return 0;}
Result envSetNextLoad(const char *path,const char *args){
 assert(!strcmp(path,"sdmc:/switch/angrybirdas_nx/cache/runtime.nro")&&!strcmp(path,args));
 FILE *f=fopen("handoff.txt","w");assert(f);fputs(path,f);fclose(f);return getenv("REJECT_HANDOFF")?1:0;
}
#define main bootstrap_main
#include "loader.c"
#undef main
int main(int argc,char **argv){return bootstrap_main(argc,argv);}
''')
binary=work/'probe'
subprocess.run(['cc','-std=gnu11','-O1','-g','-Wall','-Wextra','-Werror','-Wno-deprecated-declarations',
 '-I'+str(work),'-I'+str(ROOT/'bootstrap'),'-I'+str(work),str(work/'probe.c'),'-lcrypto','-I'+os.environ['DEVKITPRO']+'/portlibs/switch/include','-l:liblzma.so.5','-o',str(binary)],check=True)
worker=(work/'worker.nro').read_bytes()
payload=(work/'packed/runtime.xz').read_bytes()
def run(folder,success=True,**extra):
    (folder/'handoff.txt').unlink(missing_ok=True)
    result=subprocess.run([str(binary)],cwd=folder,capture_output=True,text=True,env=dict(os.environ,**extra))
    assert (result.returncode==0)==success,result.stdout+result.stderr
    if success:assert(folder/'handoff.txt').read_text().endswith('/cache/runtime.nro')
    return result.stdout
with tempfile.TemporaryDirectory(prefix='angrybirdas-bootstrap-')as directory:
    folder=Path(directory);root=folder/'sdmc:/switch/angrybirdas_nx';root.mkdir(parents=True)
    game=root/'game.apk';game.write_bytes(b'user APK sentinel')
    (root/'saves').mkdir();(root/'saves/progress').write_bytes(b'keep save')
    romfs=folder/'romfs:';romfs.mkdir();(romfs/'runtime.xz').write_bytes(payload)
    cache=root/'cache/runtime.nro'
    run(folder);assert cache.read_bytes()==worker
    stamp=cache.stat().st_mtime_ns
    run(folder,NO_ROMFS='1');assert cache.stat().st_mtime_ns==stamp # validated cache is reused
    cache.write_bytes(b'corrupt cache');run(folder);assert cache.read_bytes()==worker
    cache.write_bytes(b'previous version')
    (romfs/'runtime.xz').write_bytes(payload[:-20]);run(folder,False)
    assert cache.read_bytes()==b'previous version'and not(root/'cache/runtime.nro.tmp').exists()
    (romfs/'runtime.xz').write_bytes(payload+b'trailing');run(folder,False)
    changed=bytearray(worker);changed[0x100]^=1
    (romfs/'runtime.xz').write_bytes(lzma.compress(changed,preset=1));run(folder,False) # correct size, wrong SHA
    (romfs/'runtime.xz').write_bytes(lzma.compress(worker+b'excess',preset=1));run(folder,False)
    assert cache.read_bytes()==b'previous version'
    (romfs/'runtime.xz').write_bytes(payload)
    run(folder,False,NO_NEXT_LOAD='1');assert not(folder/'handoff.txt').exists()
    game.unlink();run(folder,False);game.write_bytes(b'user APK sentinel')
    run(folder,False,REJECT_HANDOFF='1')
    assert cache.read_bytes()==worker and game.read_bytes()==b'user APK sentinel'
    assert(root/'saves/progress').read_bytes()==b'keep save'
print('Actual bootstrap first launch, cached launch, corrupt/stale recovery, truncated/trailing/oversize payloads, SHA rejection, missing APK/loader, handoff and save preservation PASS')
