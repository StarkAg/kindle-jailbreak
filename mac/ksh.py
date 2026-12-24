#!/usr/bin/env python3
# Run one command on the Kindle over USB-telnet, print clean output.
# Usage: python3 ksh.py 'command string'
import socket, sys, re, time, uuid

HOST, PORT = "192.168.15.244", 23
cmd = sys.argv[1] if len(sys.argv) > 1 else "id"
tok = uuid.uuid4().hex
BEGIN = "B_" + tok + "_B"
END   = "E_" + tok + "_E"
IAC = 255

def filt(data, out):
    """strip telnet IAC sequences, append plain bytes to out, return refusal replies"""
    i = 0; reply = bytearray()
    while i < len(data):
        b = data[i]
        if b == IAC and i + 2 < len(data):
            c, opt = data[i+1], data[i+2]
            if c == 253: reply += bytes([IAC,252,opt])   # DO  -> WONT
            elif c == 251: reply += bytes([IAC,254,opt])  # WILL-> DONT
            i += 3
        elif b == IAC and i+1 < len(data) and data[i+1] == IAC:
            out.append(IAC); i += 2
        else:
            out.append(b); i += 1
    return reply

def drain(s, secs=0.4):
    end = time.time()+secs; s.setblocking(False)
    while time.time() < end:
        try:
            ch = s.recv(4096)
            if not ch: break
            r = filt(ch, bytearray())
            if r: s.sendall(r)
        except (BlockingIOError, OSError):
            time.sleep(0.03)
    s.setblocking(True); s.settimeout(10)

s = socket.create_connection((HOST, PORT), timeout=8); s.settimeout(10)
drain(s, 0.5)
s.sendall(b"stty -echo 2>/dev/null; export PS1=''\n")
drain(s, 0.4)

block = (f"printf '{BEGIN}\\n'\n" + cmd + f"\nprintf '{END}%s\\n' \"$?\"\n")
s.sendall(block.encode())

buf = bytearray(); deadline = time.time()+25
endpat = re.compile((END + r"(\d+)").encode())
rc = None
while time.time() < deadline:
    try: ch = s.recv(4096)
    except socket.timeout: break
    if not ch: break
    r = filt(ch, buf)
    if r: s.sendall(r)
    m = endpat.search(buf)
    if m: rc = int(m.group(1)); break
s.close()

text = buf.decode("utf-8","replace").replace("\r\n","\n")
bi = text.find(BEGIN); ei = text.find(END)
if bi != -1 and ei != -1 and ei > bi:
    body = text[bi+len(BEGIN):ei].strip("\n")
else:
    body = text  # fallback: show raw
sys.stdout.write(body + ("\n" if body and not body.endswith("\n") else ""))
sys.stderr.write(f"[rc={rc}]\n")
