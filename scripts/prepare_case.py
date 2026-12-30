"""Repack this one GLB without its unused tangent channel. Refuse other files."""
import argparse
from pathlib import Path
import struct
import json
from hashlib import sha256

parser = argparse.ArgumentParser()
parser.add_argument("original", type=Path)
parser.add_argument("new", type=Path)
args = parser.parse_args()
raw = args.original.read_bytes()
if sha256(raw).hexdigest() != "6ca65e61da6a8cbb71f5d693d5f4b8f532b2c812c6503485c51255cef8bfe215":
    raise ValueError("This repacker is specific to the original leather case in the first release.")
size = struct.unpack_from("<I", raw, 12)[0]
doc = json.loads(raw[20:20+size])
mesh = doc["meshes"][0]["primitives"][0]
vertices = doc["bufferViews"][1]
data = raw[28+size:]
start = vertices["byteLength"]
# Keep positions, normals and UV coordinates from the start of each record.
compact = b"".join(data[i:i+32] for i in range(0, start, 48))
removed = start - len(compact)
del mesh["attributes"]["TANGENT"]
del doc["accessors"][3]
mesh["indices"] -= 1
for index in [0, 2]:
    doc["bufferViews"][index]["byteOffset"] -= removed
vertices.update(byteStride=32, byteLength=len(compact))
doc["buffers"][0]["byteLength"] -= removed
payload = compact + data[start:]
meta = json.dumps(doc, separators=(",", ":")).encode("ascii")
meta += b" " * (-len(meta) % 4)
header = struct.pack("<4sIII4s", b"glTF", 2, 28+len(meta)+len(payload), len(meta), b"JSON")
with args.new.open("xb") as stream:
    stream.write(header + meta + struct.pack("<II", len(payload), 0x004e4942) + payload)
