// Scoped activity tracing for a locally launched, isolated RustingStrata benchmark.
// Standard CUPTI activity API. No prompt bytes, memory contents, or device identifiers are collected.
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <cupti.h>
#include <stdint.h>
#include <malloc.h>
#include <cstdio>
#include <cstring>
#include <string>
#include <unordered_map>
#include <vector>
#include <mutex>
#include <atomic>

struct Row { uint64_t start, end, bytes; uint32_t name, stream; };
static_assert(sizeof(Row)==32);
struct Capture {
    std::mutex mutex;
    std::unordered_map<std::string,uint32_t> table;
    FILE *events=nullptr;
    FILE *names=nullptr;
    std::atomic<int> active{0};
    uint64_t drops=0, invalid=0, records=0;
};
static Capture *lab=nullptr;
static CUptiResult problem=CUPTI_SUCCESS;
static void logcode(const char *tag,CUptiResult code){
    const char *msg="";cuptiGetResultString(code,&msg);
    FILE *out=fopen("profile-status.txt","a");
    if(out){fprintf(out,"%s %d %s\n",tag,(int)code,msg?msg:"");fclose(out);}
}
static void CUPTIAPI provide(uint8_t **buffer,size_t *size,size_t *count){
    *size=4*1024*1024;*count=0;*buffer=(uint8_t*)_aligned_malloc(*size,16);
    if(!*buffer)*size=0;
}
static void CUPTIAPI completed(CUcontext ctx,uint32_t stream,uint8_t *buffer,size_t size,size_t valid){
    size_t dropped=0; cuptiActivityGetNumDroppedRecords(ctx,stream,&dropped);
    if(lab && lab->active.load()){
        std::lock_guard<std::mutex> hold(lab->mutex);
        if(lab->events){
            lab->drops+=dropped;
            std::vector<Row> rows;rows.reserve(8192);
            CUpti_Activity *a=nullptr; CUptiResult code;
            while((code=cuptiActivityGetNextRecord(buffer,valid,&a))==CUPTI_SUCCESS){
                uint64_t begin=0,end=0,bytes=0;
                const char *name=nullptr;uint32_t sid=0;
                if(a->kind==CUPTI_ACTIVITY_KIND_CONCURRENT_KERNEL || a->kind==CUPTI_ACTIVITY_KIND_KERNEL){
                    auto k=(CUpti_ActivityKernel10*)a;
                    begin=k->start; end=k->end; sid=k->streamId;name=k->name;
                } else if(a->kind==CUPTI_ACTIVITY_KIND_MEMCPY){
                    auto k=(CUpti_ActivityMemcpy6*)a; begin=k->start;end=k->end;sid=k->streamId;bytes=k->bytes;
                    switch(k->copyKind){
                        case CUPTI_ACTIVITY_MEMCPY_KIND_HTOD:name="copy:host-device";break;
                        case CUPTI_ACTIVITY_MEMCPY_KIND_DTOH:name="copy:device-host";break;
                        case CUPTI_ACTIVITY_MEMCPY_KIND_DTOD:name="copy:device-device";break;
                        default:name="copy:other";break;
                    }
                } else if(a->kind==CUPTI_ACTIVITY_KIND_MEMSET){
                    auto k=(CUpti_ActivityMemset4*)a;begin=k->start;end=k->end;sid=k->streamId;bytes=k->bytes;name="memset";
                } else continue;
                if(!name||begin==0||end<begin){lab->invalid++;continue;}
                auto it=lab->table.find(name);
                if(it==lab->table.end()){
                    uint32_t id=(uint32_t)lab->table.size();
                    it=lab->table.emplace(name,id).first;
                    fprintf(lab->names,"%u\t%s\n",id,name);
                }
                rows.push_back(Row{begin,end,bytes,it->second,sid});
            }
            if(code!=CUPTI_ERROR_MAX_LIMIT_REACHED && valid){lab->invalid++;logcode("buffer cursor",code);}
            if(!rows.empty()){
                auto n=fwrite(rows.data(),sizeof(Row),rows.size(),lab->events);
                lab->records+=n;if(n!=rows.size())lab->invalid++;
            }
        }
    }
    _aligned_free(buffer);
}
static void acknowledge(unsigned id,unsigned state,int error,uint64_t stamp){
    FILE *f=fopen("activity.part","w");
    if(!f)return;
    fprintf(f,"%u %u %d %llu %llu %llu %llu\n",id,state,error,
        (unsigned long long)stamp,(unsigned long long)lab->records,(unsigned long long)lab->drops,(unsigned long long)lab->invalid);
    fclose(f);
    MoveFileExA("activity.part","activity.done",MOVEFILE_REPLACE_EXISTING);
}
static DWORD WINAPI control(void *){
    unsigned lastId=0;int lastOp=0;
    for(;;){
        Sleep(25);
        FILE *f=fopen("activity.control","r");if(!f)continue;
        unsigned id=0,op=0;int n=fscanf(f,"%u %u",&id,&op);fclose(f);
        if(n!=2||id<1||id>512||op<1||op>3|| (lastId==id&&lastOp==(int)op))continue;
        lastId=id;lastOp=op;
        if(problem!=CUPTI_SUCCESS){acknowledge(id,op,(int)problem,0);continue;}
        if(op==3){
            uint64_t stamp=0; auto st=cuptiGetTimestamp(&stamp);
            std::lock_guard<std::mutex> hold(lab->mutex);acknowledge(id,op,(int)st,stamp);
            continue;
        }
        auto result=cuptiActivityFlushAll(0);
        uint64_t stamp=0;cuptiGetTimestamp(&stamp);
        std::lock_guard<std::mutex> hold(lab->mutex);
        if(op==1){
            if(lab->events){acknowledge(id,op,-2,0);continue;}
            char file[80];sprintf(file,"session-%03u.bin",id);lab->events=fopen(file,"wb");
            sprintf(file,"session-%03u.tsv",id);lab->names=fopen(file,"w");
            if(!lab->events||!lab->names){acknowledge(id,op,-3,0);continue;}
            lab->table.clear();lab->records=lab->invalid=lab->drops=0;
            lab->active.store(1);
        } else {
            lab->active.store(0);
            if(lab->events)fclose(lab->events);
            if(lab->names)fclose(lab->names);
            lab->events=nullptr;lab->names=nullptr;
        }
        acknowledge(id,op,(int)result,stamp);
    }
}
extern "C" __declspec(dllexport) int InitializeInjection(){
    if(lab)return 1;
    lab=new Capture;
    auto r=cuptiActivityRegisterCallbacks(provide,completed);
    logcode("callbacks",r);
    if(r!=CUPTI_SUCCESS)problem=r;
    for(auto kind:{CUPTI_ACTIVITY_KIND_CONCURRENT_KERNEL,CUPTI_ACTIVITY_KIND_MEMCPY,CUPTI_ACTIVITY_KIND_MEMSET}){
        r=cuptiActivityEnable(kind);logcode("trace",r);
        if(r!=CUPTI_SUCCESS)problem=r;
    }
    HANDLE worker=CreateThread(nullptr,0,control,nullptr,0,nullptr);
    if(worker)CloseHandle(worker);
    return 1;
}
