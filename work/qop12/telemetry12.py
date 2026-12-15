"""Read-only Windows NVML and process sampling in the isolated workload. Never request performance-counter access or change clocks."""
from base12 import *
import ctypes as ct,threading,psutil,statistics,shutil
class Util(ct.Structure):_fields_=[('gpu',ct.c_uint),('memory',ct.c_uint)]
class Mem(ct.Structure):_fields_=[('total',ct.c_ulonglong),('free',ct.c_ulonglong),('used',ct.c_ulonglong)]
class Sensor:
    def __init__(self):
        self.lib=ct.WinDLL(str(Path(os.environ['SystemRoot'])/'System32/nvml.dll'))
        if self.lib.nvmlInit_v2():raise RuntimeError('NVML unavailable')
        self.dev=ct.c_void_p()
        if self.lib.nvmlDeviceGetHandleByIndex_v2(0,ct.byref(self.dev)):raise RuntimeError('Device unavailable')
        name=ct.create_string_buffer(96)
        if self.lib.nvmlDeviceGetName(self.dev,name,len(name)) or b'RTX 4060' not in name.value:raise RuntimeError('Not the intended GPU')
    def get(self,op,*args):
        try:
            value=ct.c_uint()
            if getattr(self.lib,'nvmlDeviceGet'+op)(self.dev,*args,ct.byref(value))==0:return value.value
        except (AttributeError,OSError):pass
    def poll(self):
        ans={}
        for k,op,params in [('watts','PowerUsage',()),('temperature_c','Temperature',(0,)),('sm_mhz','ClockInfo',(1,)),('tx_kbs','PcieThroughput',(0,)),('rx_kbs','PcieThroughput',(1,))]:
            val=self.get(op,*params)
            if val is not None:ans[k]=val/1000 if k=='watts'else val
        x=Util()
        if not self.lib.nvmlDeviceGetUtilizationRates(self.dev,ct.byref(x)):ans.update(gpu_pct=x.gpu,memory_busy_pct=x.memory)
        mem=Mem()
        if not self.lib.nvmlDeviceGetMemoryInfo(self.dev,ct.byref(mem)):ans.update(used_mib=round(mem.used/2**20,1),free_mib=round(mem.free/2**20,1))
        return ans
    def close(self):self.lib.nvmlShutdown()
class Samples:
    def __init__(self,sensor,pid):
        self.sensor=sensor;self.p=psutil.Process(pid);self.rows=[];self.stop=threading.Event();self.t=None;self.start=0.
    def one(self):
        row=self.sensor.poll()
        with self.p.oneshot():
            cpu=self.p.cpu_times()
            m=self.p.memory_info()
            row.update(rss_mib=round(m.rss/2**20,2),cpu_seconds=cpu.user+cpu.system,host_avail_mib=round(psutil.virtual_memory().available/2**20,1),process_faults=getattr(m,'num_page_faults',0),process_read=self.p.io_counters().read_bytes)
        row['s']=round(time.monotonic()-self.start,5)
        self.rows.append(row)
    def watch(self):
        while not self.stop.wait(.2):self.one()
    def __enter__(self):
        self.start=time.monotonic();self.one()
        self.t=threading.Thread(target=self.watch,daemon=True);self.t.start()
        return self
    def __exit__(self,*a):
        self.stop.set();self.t.join(2);self.one()
def summary(rows):
    if not rows:return None
    start,end=rows[0],rows[-1]
    result=dict(n=len(rows),elapsed=round(end['s']-start['s'],4))
    if result['elapsed']<=0:return None
    for key in ['cpu_seconds','process_faults','process_read']:
        result[key]=round(end[key]-start[key],4)
    result['cpu_core_equiv']=round(result['cpu_seconds']/result['elapsed'],2)
    for key in ['watts','temperature_c','sm_mhz','gpu_pct','memory_busy_pct','free_mib','used_mib','host_avail_mib','rss_mib','tx_kbs','rx_kbs']:
        v=[z[key]for z in rows if key in z]
        if v:result[key]=[min(v),round(statistics.median(v),2),max(v)]
    return result
if __name__=='__main__':
    s=Sensor()
    try:print(s.poll())
    finally:s.close()
