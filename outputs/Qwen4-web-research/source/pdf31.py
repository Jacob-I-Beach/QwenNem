"""Short-lived text extractor for public PDF documents. No rendering, OCR or attachment extraction."""
import json,sys,os,io
from pathlib import Path
def cap():
    limit=480*1024*1024
    if os.name=='nt':
        import ctypes as ct
        from ctypes import wintypes as w
        class Basic(ct.Structure):
            _fields_=[('process_time',ct.c_int64),('job_time',ct.c_int64),('flags',w.DWORD),
              ('working_min',ct.c_size_t),('working_max',ct.c_size_t),('active',w.DWORD),
              ('affinity',ct.c_size_t),('priority',w.DWORD),('scheduling',w.DWORD)]
        class Extended(ct.Structure):
            _fields_=[('base',Basic),('io',ct.c_uint64*6),('per_process',ct.c_size_t),('total',ct.c_size_t),('peak_p',ct.c_size_t),('peak_j',ct.c_size_t)]
        k=ct.WinDLL('kernel32',use_last_error=True)
        k.CreateJobObjectW.argtypes=[ct.c_void_p,w.LPCWSTR];k.CreateJobObjectW.restype=w.HANDLE
        k.SetInformationJobObject.argtypes=[w.HANDLE,ct.c_int,ct.c_void_p,w.DWORD]
        k.AssignProcessToJobObject.argtypes=[w.HANDLE,w.HANDLE]
        k.GetCurrentProcess.restype=w.HANDLE
        job=k.CreateJobObjectW(None,None)
        b=Extended();b.base.flags=0x100;b.per_process=limit
        if not job or not k.SetInformationJobObject(job,9,ct.byref(b),ct.sizeof(b))or not k.AssignProcessToJobObject(job,k.GetCurrentProcess()):
            raise OSError('no memory bound')
    else:
        import resource
        resource.setrlimit(resource.RLIMIT_AS,(limit,limit))
def main():
    cap()
    sys.path.insert(0,str(Path(__file__).resolve().parent/'packages'))
    from pypdf import PdfReader
    raw=sys.stdin.buffer.read(4_000_001)
    if not raw.startswith(b'%PDF-')or len(raw)>4_000_000:raise ValueError
    p=PdfReader(io.BytesIO(raw),strict=False)
    if p.is_encrypted:return dict(error='encrypted_pdf')
    count=len(p.pages);pages=[];total=0
    if count>120:return dict(error='pdf_page_limit')
    for n in range(count):
        t=(p.pages[n].extract_text()or'').strip();total+=len(t)
        if total>1_800_000:return dict(error='pdf_text_limit')
        pages.append(t)
    return dict(pages=pages)
if __name__=='__main__':
    try:r=main()
    except (Exception,MemoryError):r=dict(error='pdf_unreadable')
    sys.stdout.buffer.write(json.dumps(r,ensure_ascii=True).encode())
