"""Read-only bridge readiness probe."""
import socket,json,sys,os
with socket.create_connection(("127.0.0.1",int(sys.argv[1]) if len(sys.argv)>1 else 19522),timeout=5) as conn:
    conn.sendall(b'{"op":"ping"}\n')
    reply=json.loads(conn.makefile("rb").readline(4096))
print(reply)
expected=dict(ok=True, engine="TAUDRIVE_V2_SPLIT", m05_loaded=True, m11_loaded=True)
if len(sys.argv)>2:
    expected["profile"]="Tactical" if os.getenv("TAUDRIVE_TACTICAL")=="1" else sys.argv[2]
if os.getenv("TAUDRIVE_TRACE_RGB")=="1":expected["rgb_trace"]=True
if reply != expected:
    raise SystemExit("Bridge failed readiness check")
