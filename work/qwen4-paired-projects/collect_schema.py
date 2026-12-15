"""Read native tool declarations with an inert loopback responder, outside measured turns."""
from http.server import ThreadingHTTPServer
from pathlib import Path
import tempfile
import threading
import time
import uuid
from cases import HERE,case
from services import SPECS
from trial import Gateway,Native,send,put

class Catalog(Gateway):
    def setup_reply(self,request):
        for tool in request.get("tools",[]):
            self.server.specs[tool["function"]["name"]]=tool
        super().setup_reply(request)

if __name__=="__main__":
    server=ThreadingHTTPServer(("127.0.0.1",0),Catalog)
    server.phase="setup";server.specs={};server.spec=case("atlas-desk-1")
    server.spec["services"]=[name for name in SPECS if name!="ask_operator"]
    threading.Thread(target=server.serve_forever,daemon=True).start()
    try:
        with tempfile.TemporaryDirectory(dir=HERE,prefix="owned-schema-") as temp:
            f=Native(Path(temp),server,server.spec)
            try:
                f.start();sid=str(uuid.uuid4());c,b=f.api("/standalone/sessions","POST",{"sessionId":sid});assert c==200
                workspace=Path(b["projectlessOutputDirectory"]).resolve();assert workspace.is_relative_to(f.convs.resolve())
                (f.store/"active-root.txt").write_text(str(workspace),encoding="utf8")
                _,timeout=send(f,sid,b["clientId"],"Reply OK.",time.monotonic()+40);assert not timeout
                assert {"mcp__project__ask_operator","mcp__project__write_range","read_file","edit"}<=set(server.specs)
                put(HERE/"native-schemas.json",server.specs);print(len(server.specs),"tool declarations from the native runtime")
            finally:f.stop();f.log.close()
    finally:server.shutdown();server.server_close()
