"""Build the local profile's Web Shell from the installed Qwen Desktop runtime.

The native app supports QWEN_DESKTOP_RUNTIME_DIR. Stock assets are read-only
hardlinks on this drive. Replaced assets get new files, never in-place writes.
"""
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import sys
import tempfile

HERE = Path(__file__).resolve().parent
CACHE = HERE.parents[2] / "work/qwen4-media/desktop-runtimes"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def once(text, old, new, component):
    if text.count(old) != 1:
        raise ValueError(f"The installed {component} has a different integration point.")
    return text.replace(old, new, 1)


def linked_copy(src, dst):
    try:
        os.link(src, dst)
    except OSError:
        shutil.copy2(src, dst)


def prepare_runtime(source=None, cache=None):
    source = Path(source or Path(os.environ["LOCALAPPDATA"]) / "Qwen Code Desktop/runtime/qwen-code").resolve()
    cache = Path(cache or CACHE).resolve()
    cache.mkdir(parents=True, exist_ok=True)
    shell = Path("lib/web-shell")
    chunks = Path("lib/chunks")
    manifest = (source / "manifest.json").read_bytes()
    index = (source / shell / "index.html").read_text(encoding="utf-8")
    match = re.search(r'<script type="module"[^>]* src="/assets/(index-[\w-]+\.js)"', index)
    if not match:
        raise ValueError("Could not locate the installed Desktop composer.")
    media = (HERE / "desktop-media.mjs").read_bytes()
    client = (HERE / "native-video-client.mjs").read_bytes()
    config_path = Path(os.environ["LOCALAPPDATA"]) / "LocalQwenDesktop/host/phone.json"
    phone_config = json.loads(config_path.read_text(encoding="utf-8-sig")) if config_path.is_file() else {}
    phone_origin = f"http://{phone_config['address']}:{int(phone_config['shell_port'])}" if phone_config.get("enabled") else ""
    client = client.replace(b'"__CONFIGURED_QWEN_PHONE_ORIGIN__"', json.dumps(phone_origin).encode())
    client_name = "native-video-client-" + sha(client)[:12] + ".mjs"
    media = media.replace(b"./native-video-client.mjs", ("./" + client_name).encode())
    native_library = HERE.parent / "runtime/native-video"
    versions = (native_library / "wheels.json").read_bytes()
    native_worker = (HERE / "native_video.py").read_bytes()
    native_name = "native-video-" + sha(native_worker)[:12] + ".py"
    route = (HERE / "native-video-route.mjs").read_text(encoding="utf-8")
    route = route.replace("__PROJECT_PYTHON__", json.dumps(sys.executable))
    route = route.replace("__VIDEO_LIBRARY__", json.dumps(str(native_library)))
    route = route.replace("__VIDEO_WORKER_FILE__", json.dumps("./" + native_name)).encode()
    route_name = "local-video-route-" + sha(route)[:12] + ".mjs"
    phone = (HERE / "desktop-phone.mjs").read_text(encoding="utf-8")
    phone = phone.replace("__HOST_PYTHON__",json.dumps(sys.executable)).replace("__HOST_HELPER__",json.dumps(str(HERE/"qwen_host.py")))
    phone = phone.replace("__HOST_PROFILES__",json.dumps([str(HERE.parent/"state/qwen-desktop-profile"),
                        str(HERE.parents[1]/"Qwen4-weight-transfer/desktop-profile")])).encode()
    phone_name = "local-phone-" + sha(phone)[:12] + ".mjs"
    video_worker = (HERE / "software-video.mjs").read_bytes()
    decoder_root = HERE.parent / "runtime/video-decoder"
    decoder_manifest = (decoder_root / "manifest.json").read_bytes()
    codec_dir = "video-decoder-" + sha(decoder_manifest)[:12]
    video_worker = video_worker.replace(b"./video-decoder/", ("./" + codec_dir + "/").encode())
    video_name = "software-video-" + sha(video_worker)[:12] + ".mjs"
    media = media.replace(b"./software-video.mjs", ("./" + video_name).encode())
    evidence = (HERE / "web-evidence.mjs").read_bytes()
    windows_delete = (HERE / "standalone-windows.mjs").read_bytes()
    windows_name = "local-folder-release-" + sha(windows_delete)[:12] + ".mjs"
    file_reply = (HERE / "file-answer.mjs").read_bytes()
    reply_name = "local-file-answer-" + sha(file_reply)[:12] + ".mjs"
    key = sha(b"\0".join((manifest, index.encode(), Path(__file__).read_bytes(), media, evidence, route, versions, phone, windows_delete, file_reply)))[:18]
    target = cache / key
    if (target / "local-profile.json").is_file():
        return target

    ui_path = shell / "assets" / match[1]
    ui = (source / ui_path).read_text(encoding="utf-8")
    media_name = "desktop-media-" + sha(media)[:12] + ".mjs"
    ui = once(ui, "const lo=d.useRef(ie);lo.current=ie;const ar=",
              "const lo=d.useRef(ie);lo.current=ie;"
              "d.useEffect(()=>{checkLocalVideoConnection(ie)},[ie?.client,ie?.baseUrl]);const ar=",
              "composers' authenticated workspace")
    ui = once(ui, "},Kt=await e8n(Se.imageCandidates,",
              "};Se=await prepareLocalDesktopMedia(Se,_t.isCancelled,Gt,{container:Ge.current,workspace:()=>lo.current});"
              "if(Gs.current!==Ue)return;const Kt=await e8n(Se.imageCandidates,", "composer")
    # Preserve clip identity in the native IMAGE lane, including new-chat
    # upload and existing-session paths. File-lane uploads render document icons.
    for before, after in (
        ("a(u?{data:u,media_type:e.mediaType}:void 0)",
         "a(u?{data:u,media_type:e.mediaType,...e.localVideo?{localVideo:e.localVideo}:{}}:void 0)"),
        ('({data:t.data,mimeType:t.media_type||"image/*"})',
         '({data:t.data,mimeType:t.media_type||"image/*",localVideoName:t.localVideo?.name})'),
        ("k.uploadAttachment({data:mr.data,mimeType:mr.media_type},",
         "k.uploadAttachment({data:mr.data,mimeType:mr.media_type,localVideoName:mr.localVideo?.name},"),
        ("uje(gt),gje(gt.mimeType),", "uje(gt),gt.localVideoName||gje(gt.mimeType),"),
        ("uje(te),gje(de),", "uje(te),te.localVideoName||gje(de),"),
        ("children:Dt.pastedImages.map((ht,ys)=>{const lr=",
         "children:Dt.pastedImages.map((ht,ys)=>{if(ht.localVideo)return renderLocalVideo(i,Dt,ht,ys,pr,g);const lr="),
    ):
        ui = once(ui, before, after, "native video preview")
    for variable in ("Mn", "It", "Lt"):
        old = f'data:{variable}.data,mimeType:{variable}.mimeType||{variable}.mediaType||{variable}.media_type||"image/*"'
        ui = once(ui, old, old + f',localVideoName:{variable}.localVideoName||{variable}.localVideo?.name', "image transfer metadata")
    # Use the same reference-token representation as ordinary named attachments.
    # The submitted-prompt declaration still contains the user's original wording.
    ui = once(ui, "Rqe(X,de.map((We,bt)=>Sfe(Ie[bt]?.attachmentId??We.name)))",
              "Rqe(X,[...tt.flatMap((im,ix)=>im.localVideoName?[Sfe(Ce[ix].attachmentId)]:[]),"
              "...de.map((We,bt)=>Sfe(Ie[bt]?.attachmentId??We.name))])", "sample-time references")
    ui = f'import {{prepareDesktopMedia as prepareLocalDesktopMedia}} from "./{media_name}";\n' + ui
    ui = f'import {{localVideoCard as renderLocalVideo,checkComposerVideoConnection as checkLocalVideoConnection}} from "./{client_name}";\n' + ui
    ui_name = "index-local-" + sha(ui.encode())[:16] + ".js"
    index = once(index, match[1], ui_name, "Web Shell entry")

    csp_path = chunks / "chunk-IHZDC6ED.js"
    csp = (source / csp_path).read_text(encoding="utf-8")
    csp = once(csp, '"media-src \u0027self\u0027 data:"', '"media-src \u0027self\u0027 data: blob:"', "media policy")

    fetch_path = chunks / "chunk-X6N7BIG3.js"
    fetch = (source / fetch_path).read_text(encoding="utf-8")
    evidence_name = "local-web-evidence-" + sha(evidence)[:12] + ".mjs"
    fetch = f'import {{accessBarrier,extractionInstruction,verifiedExtract}} from "./{evidence_name}";\n' + fetch
    fetch = once(fetch, 'const fallbackPrompt=' + chr(96) + 'The user requested the following:',
                 'if(accessBarrier(entry.content))return {...fields,llmContent:header+"\\nAccess barrier. No source evidence was retrieved.",'
                 'returnDisplay:displaySummary+elapsedSuffix()+" — access barrier",persistedOutputFiles};'
                 'const fallbackPrompt=' + chr(96) + 'Passages needed for this question:', "WebFetch input")
    fetch = once(fetch, "Please use the following content to answer the user's request.",
                 "Select exact excerpts from the following fetched page.", "WebFetch extraction")
    fetch = once(fetch, 'systemInstruction:"Extract and summarize the requested information from the provided web content. '
                 'Be concise and accurate. Respond only with the requested information."',
                 "systemInstruction:extractionInstruction", "WebFetch helper")
    fetch = once(fetch, 'resultText=(result.text||"").trim()', 'resultText=verifiedExtract(entry.content,result.text,entry.finalUrl)',
                 "WebFetch result")

    server_path = chunks / "server-5U2UANFG.js"
    server = (source / server_path).read_text(encoding="utf-8")
    stage = "this.options.workspace.stageStandaloneDirectory(sessionId,paths.identity)"
    server = once(server, "await " + stage, "await stageWhenReleased(()=>" + stage + ")", "standalone folder staging")
    generic_error = 'const mapped=serviceError("standalone_session_operation_failed",sessionId);'
    server = once(server, generic_error,
                  'if(windowsFolderInUse(error3))return{sessionId,code:"session_storage_busy",'
                  'message:"Windows could not move this chat folder. Close anything using the folder and try deleting the chat again. '
                  'If it persists, check folder permissions."};' + generic_error, "standalone storage errors")
    server = f'import {{stageWhenReleased,windowsFolderInUse}} from "./{windows_name}";\n' + server
    server = once(server, "registerCapabilitiesRoutes(app,{",
                  'mountLocalVideo(app,mutate({strict:true}),req=>listenerIdentityOf(req).kind==="primary",'
                  'req=>privatePhoneRequest(req,listenerIdentityOf(req).kind));'
                  "registerCapabilitiesRoutes(app,{", "authenticated video intake")
    server = once(server, "registerRemoteAccessRoutes(app,{service:remoteAccessService,",
                  "enableConfiguredPhone(remoteAccessService);registerRemoteAccessRoutes(app,{service:remoteAccessService,",
                  "native private phone listener")
    server = f'import {{enableConfiguredPhone,privatePhoneRequest}} from "./{phone_name}";\n' + server
    server = f'import {{mountLocalVideo}} from "./{route_name}";\n' + server
    acp_path = chunks / "acpAgent-37DHXZTG.js"
    acp = (source / acp_path).read_text(encoding="utf-8")
    hook_reason = "const hookStop=toolRun.hookStopReason;"
    acp = once(acp, hook_reason, hook_reason + 'const fileValue=verifiedFileReply(toolRun.parts,hookStop);'
               'if(typeof hookStop==="string"&&hookStop.startsWith("local-file-receipt/")&&'
               '(fileValue===void 0||goalTurn||channelTurn||hasChannelDelivery))return false;', "incomplete file lookup")
    normal_notice = "if(hookStop!==void 0){try{await this.messageEmitter.emitStopHookNotice(hookStop)}"
    acp = once(acp, normal_notice,
               'if(fileValue!==void 0){'
               'const delivered={role:"model",parts:[{text:fileValue}]};'
               'this.#getCurrentChat().addHistory(delivered);'
               'this.config.getChatRecordingService()?.recordAssistantTurn({model:this.config.getModel(),message:delivered.parts});'
               'await this.messageEmitter.emitAgentMessage(fileValue);return true}' + normal_notice,
               "verified file completion")
    acp = f'import {{verifiedFileReply}} from "./{reply_name}";\n' + acp
    memory_path = chunks / "chunk-ALAG6GOF.js"
    memory_rules = (source / memory_path).read_text(encoding="utf-8")
    anchor = '"- If nothing durable should be saved, make no file changes."'
    if memory_rules.count(anchor) != 2:
        raise ValueError("The installed memory extraction prompts have changed.")
    memory_rules = memory_rules.replace(anchor, anchor + ',"- A one-off opinion or visual assessment supplies no new durable personal fact. '
        'Omit estimates, inferred personal attributes, unconfirmed comparisons, and assistant speculation. '
        'Preserve the provenance and uncertainty of any fact the user explicitly confirms for memory."')
    replacements = {shell / "index.html": index.encode(), shell / "assets" / ui_name: ui.encode(),
                    shell / "assets" / media_name: media, csp_path: csp.encode(), fetch_path: fetch.encode(),
                    shell / "assets" / video_name: video_worker,
                    shell / "assets" / client_name: client, server_path: server.encode(),
                    chunks / route_name: route, chunks / native_name: native_worker, chunks / evidence_name: evidence,
                    chunks / phone_name: phone, chunks / windows_name: windows_delete,
                    chunks / reply_name: file_reply, acp_path: acp.encode(),
                    memory_path: memory_rules.encode()}
    with tempfile.TemporaryDirectory(prefix="building-", dir=cache) as temp:
        stage = Path(temp).resolve() / "runtime"
        stage.relative_to(cache)
        target.relative_to(cache)

        def skip(folder, names):
            relative = Path(folder).relative_to(source)
            return {name for name in names if relative / name in replacements}

        shutil.copytree(source, stage, copy_function=linked_copy, ignore=skip)
        for relative, data in replacements.items():
            with (stage / relative).open("xb") as out:
                out.write(data)
        codec_assets = json.loads(decoder_manifest)["assets"]
        for relative, checksum in codec_assets.items():
            src = (decoder_root / relative).resolve()
            src.relative_to(decoder_root.resolve())
            with src.open("rb") as handle:
                if hashlib.file_digest(handle, "sha256").hexdigest() != checksum:
                    raise ValueError("Local video decoder integrity check failed: " + relative)
            dst = stage / shell / "assets" / codec_dir / relative
            dst.parent.mkdir(parents=True, exist_ok=True)
            linked_copy(src, dst)
        receipt = {"desktopVersion": json.loads(manifest)["desktopVersion"], "composer": ui_name,
                   "media": media_name, "softwareVideo": video_name, "videoCodecs": codec_dir,
                   "nativeVideoClient": client_name, "nativeVideoRoute": route_name, "nativeVideoWorker": native_name,
                   "webFetch": str(fetch_path), "build": key}
        (stage / "local-profile.json").write_text(json.dumps(receipt, indent=2), encoding="utf-8")
        try:
            stage.rename(target)
        except OSError:
            if not (target / "local-profile.json").is_file():
                raise
    return target


if __name__ == "__main__":
    print(prepare_runtime())
