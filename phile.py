"""Share one file (under 10 MB) directly between computers using libp2p."""
import hashlib
import socket
import sys
from pathlib import Path

import multiaddr
import trio
from libp2p import new_host
from libp2p.peer.peerinfo import info_from_p2p_addr

PROTOCOL = "/phile-share/1.0.0"
MAX_SIZE = 10 * 1024 * 1024  # 10 MB


def my_ip() -> str:
    """Find this computer's address on the local network."""
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        try:
            s.connect(("8.8.8.8", 80))  # sends nothing, only picks a network card
            return s.getsockname()[0]
        except OSError:
            return "127.0.0.1"


async def share(filename: str):
    path = Path(filename)
    data = path.read_bytes()
    if len(data) >= MAX_SIZE:
        sys.exit("File must be under 10 MB")
    file_id = hashlib.sha256(data).hexdigest()

    async def send_file(stream):
        try:
            wanted = b""
            while len(wanted) < 64:
                wanted += await stream.read(64 - len(wanted))
            if wanted.decode() == file_id:  # only people with the link
                name = path.name.encode()
                await stream.write(len(name).to_bytes(2, "big") + name + data)
                print("Sending file to a peer")
        except Exception as error:
            print("Request failed:", error)
        finally:
            await stream.close()

    host = new_host(enable_upnp=True)  # ask the router to open a port
    async with host.run(listen_addrs=[multiaddr.Multiaddr("/ip4/0.0.0.0/tcp/0")]):
        host.set_stream_handler(PROTOCOL, send_file)
        port = host.get_addrs()[0].value_for_protocol("tcp")
        public_ip = host.upnp.get_external_ip() if host.upnp else None
        if public_ip:
            print("Router found. This link should also work from other networks.")
        else:
            print("Router did not give a public address. Same Wi-Fi only.")
        print("Send this link to your friend, and keep this window open:")
        print(f"/ip4/{public_ip or my_ip()}/tcp/{port}/p2p/{host.get_id()}#{file_id}", flush=True)
        await trio.sleep_forever()


async def get(link: str):
    address, file_id = link.split("#")
    peer = info_from_p2p_addr(multiaddr.Multiaddr(address))
    host = new_host()
    async with host.run(listen_addrs=[]):
        await host.connect(peer)
        stream = await host.new_stream(peer.peer_id, [PROTOCOL])
        await stream.write(file_id.encode())

        reply = b""
        try:
            while len(reply) <= MAX_SIZE + 300:
                chunk = await stream.read(65536)
                if not chunk:
                    break
                reply += chunk
        except Exception:
            pass  # the sender closed the stream; the hash check follows
        await stream.close()

    length = int.from_bytes(reply[:2], "big")
    name = Path(reply[2:2 + length].decode() or "file").name
    data = reply[2 + length:]
    if hashlib.sha256(data).hexdigest() != file_id:
        sys.exit("Download failed. Check the link and try again.")
    target = Path(f"received_{name}")
    if target.exists():
        sys.exit(f"{target} already exists. Rename it first.")
    target.write_bytes(data)
    print("Saved as", target)


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] in ("share", "get"):
        trio.run(share if sys.argv[1] == "share" else get, sys.argv[2])
    else:
        print("Usage:\n  python share.py share FILE\n  python share.py get LINK")