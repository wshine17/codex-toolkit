"""Inspect isolated, regenerable Codex work caches. No cloud access."""
import argparse
import re
import time
from pathlib import Path

ROOT = Path.home() / 'Documents/Codex'
PATTERNS = {
    'swift-cache': r'(?:[A-Z0-9]+/)?[\w.-]+\.(?:pcm|swiftmodule)|modules.timestamp',
    'fontcache': r'[a-f0-9]{32}-[a-z0-9]+\.cache-\d+',
    '__pycache__': r'[\w.-]+\.cpython-\d+(?:\.opt-\d+)?\.pyc',
}

def candidates(root, now):
    cutoff = now - 14 * 86400
    for date in root.iterdir():
        if not re.fullmatch(r'20\d\d-\d\d-\d\d',date.name) or date.is_symlink() or not date.is_dir():
            continue
        for project in date.iterdir():
            work = project/'work'
            if not work.is_dir() or work.resolve()!=work or (project/'.git').exists() or (work/'.git').exists():
                continue
            for name,pattern in PATTERNS.items():
                cache=work/name
                if cache.is_symlink() or not cache.is_dir() or cache.stat().st_mtime>=cutoff:
                    continue
                entries=list(cache.rglob('*'))
                if any(p.is_symlink() or p.lstat().st_mtime>=cutoff for p in entries):
                    continue
                for p in entries:
                    if not re.fullmatch(pattern,str(p.relative_to(cache))) or not p.is_file() or p.stat().st_nlink!=1:
                        continue
                    if name=='__pycache__' and not (work/(p.name.split('.cpython-')[0]+'.py')).is_file():
                        continue
                    yield p

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--clean',action='store_true')
    args=ap.parse_args()
    now=time.time()
    items=[(p,p.stat()) for p in candidates(ROOT,now)]
    total=count=0
    for p,st in items:
        if args.clean:
            if p.resolve()!=p or p.stat()!=st or p.stat().st_nlink!=1:
                raise RuntimeError('文件发生变化，停止清理')
            p.unlink()
        count+=1
        total+=st.st_size
    print('已清理' if args.clean else '可清理',count,'个缓存文件，',total,'字节')

if __name__=='__main__':
    main()
