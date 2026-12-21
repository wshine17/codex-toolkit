"""Explicit, append-only delivery copies for macOS Google Drive."""
import argparse, hashlib, os, re, shutil, time, zipfile, sys
from pathlib import Path

ROOT = Path.home()/'Documents/Codex'
CONFIG = ROOT/'.archive-account'
TYPES = set('pdf docx xlsx pptx odt ods odp csv tsv txt md html svg jpg jpeg png webp gif tiff tif heic mp4 mov wav mp3 m4a webm'.split())
BLOCK = re.compile(r'简历|面试|申请表|行程|旅行|住宿|预订|体检|账单|病历|网络诊断|wifi|network-|IMG_\d|登录|验证码|密钥|凭据|口令|密码|护照|身份证|login|authenticat|password|secret|token|verification|credential|cookie|private.key|id_rsa|\.pem\b|\.env\b|node_modules|\.app\b|\.git\b',re.I)
KEY = re.compile(rb'-----BEGIN [A-Z ]*PRIVATE KEY-----(?!\x00)|(?-i:\b(?:gh[pousr]_|github_pat_|sk-|AIza|AKIA))[a-zA-Z0-9_-]{16,}|\b(?:password|api[_-]?key|access[_-]?token)\s*[:=]\s*["\x27]?[^\s"\x27]{6,}',re.I)
DATE = re.compile(r'20\d\d-\d\d-\d\d')

def digest(p,check=False):
    h=hashlib.sha256()
    prev=b''
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024), b''):
            if check and KEY.search(prev+b):
                raise ValueError('疑似凭据，已跳过')
            prev=b[-256:]
            h.update(b)
    return h.hexdigest()

def check_zip(p):
    with zipfile.ZipFile(p) as z:
        if sum(i.file_size for i in z.infolist())>512*1024**2:
            raise ValueError('压缩内容过大')
        for i in z.infolist():
            if i.flag_bits&1 or '..' in Path(i.filename).parts or i.filename.startswith('/') or BLOCK.search(i.filename.replace('.app/','/')) or i.filename.lower().endswith(('.zip','.p12','.key','.pfx','.kdbx')):
                raise ValueError('压缩内容需检查')
            with z.open(i) as f:
                prev=b''
                for b in iter(lambda:f.read(1024*1024),b''):
                    if KEY.search(prev+b): raise ValueError('压缩内容疑似有凭据')
                    prev=b[-256:]

def validate(p,reviewed):
    if not p.is_file() or p.resolve()!=p or not p.stat().st_size or p.stat().st_nlink!=1:
        raise ValueError('仅接受非空普通文件，不接受链接')
    ext=p.suffix.lower()[1:]
    if BLOCK.search(str(p)) or any(x.startswith('.') and x!='.codex-output' for x in p.parts):
        raise ValueError('路径需检查')
    if ext not in TYPES and not (reviewed and ext=='zip'):
        raise ValueError('文件类型不在范围内')
    if ext in ('zip','docx','xlsx','pptx','odt','ods','odp'): check_zip(p)
    return digest(p,True)

def folder(base,parts):
    if not base.is_dir() or base.resolve()!=base: raise ValueError('指定云盘未挂载或目录异常')
    for s in parts:
        if not s or s.startswith('.') or '/' in s or BLOCK.search(s) or len(s.encode())>200: raise ValueError('目录名不合适')
        base=base/s
        base.mkdir(exist_ok=True)
        if base.is_symlink() or not base.is_dir(): raise ValueError('目标不是普通目录')
    return base

def copy_one(src,dest,h):
    for i in range(1,10000):
        target=dest/(src.name if i==1 else f'{src.stem}_v{i:02d}{src.suffix}')
        try:
            with target.open('xb') as out,src.open('rb') as inp:
                shutil.copyfileobj(inp,out,1024*1024)
        except FileExistsError:
            if target.is_symlink() or not target.is_file(): raise ValueError('目标冲突')
            if digest(target)==h: return '已有',target
            continue
        if digest(target)!=h or digest(src)!=h: raise ValueError('副本校验失败，请核对文件')
        return '已复制',target
    raise ValueError('版本过多')

def run():
    ap=argparse.ArgumentParser()
    ap.add_argument('--history',action='store_true')
    ap.add_argument('--reviewed-zip',action='store_true')
    ap.add_argument('--project',required=True)
    ap.add_argument('--date',default=time.strftime('%Y-%m-%d'))
    ap.add_argument('--apply',action='store_true')
    ap.add_argument('files',nargs='+',type=Path)
    a=ap.parse_args()
    if not DATE.fullmatch(a.date): ap.error('日期格式 YYYY-MM-DD')
    account=CONFIG.read_text().strip()
    if not re.fullmatch(r'[\w.+-]+@[\w.-]+',account): ap.error('请检查账号')
    base=Path.home()/'Library/CloudStorage'/('GoogleDrive-'+account)/'我的云端硬盘/Codex'/('90 已结项归档' if a.history else '04 交付成品')
    failed=False
    for p in a.files:
        try:
            p=Path(os.path.abspath(p))
            h=validate(p,a.reviewed_zip)
            if a.apply:
                dest=folder(base,[a.date,a.project])
                status,target=copy_one(p,dest,h)
                print(status,target.relative_to(base.parent),h[:12],flush=True)
            else: print('预览',p.name,h[:12])
        except Exception as exc:
            failed=True
            print('未完成',p.name,exc,file=sys.stderr)
    return int(failed)

if __name__=='__main__': sys.exit(run())
