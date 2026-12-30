"""Check a single embedded base color GLB in a background Blender session."""
import argparse
import json
from math import cos, sin, radians
from pathlib import Path
import sys

import bpy
from mathutils import Vector, geometry
from mathutils.bvhtree import BVHTree
import numpy as np


def array(data, key, width, dtype=np.float32):
    flat = np.empty(len(data)*width, dtype=dtype)
    data.foreach_get(key, flat)
    return flat.reshape(-1, width)


def mesh_data(name):
    # A separate factory-default process is required. Never open or save a project.
    if not bpy.app.background or bpy.data.filepath:
        raise ValueError("Use Blender -b --factory-startup in a new process")
    if name.suffix.lower() != ".glb" or not name.is_file():
        raise ValueError("Expected an existing self-contained .glb")
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(name), import_pack_images=True, merge_vertices=False)
    models = [ob for ob in bpy.data.objects if ob not in before and ob.type == 'MESH']
    if len(models) != 1:
        raise ValueError("This check expects one mesh")
    ob = models[0]
    mesh = ob.data
    mesh.calc_loop_triangles()
    verts = array(mesh.vertices, "co", 3).astype(float)
    mat = np.array(ob.matrix_world)
    coords = verts @ mat[:3, :3].T + mat[:3, 3]
    faces = array(mesh.loop_triangles, "vertices", 3, np.int32)
    if len(faces) == 0 or not np.isfinite(coords).all():
        raise ValueError("Empty or nonfinite geometry")
    return mesh, coords, faces


def pixels_uv(mesh):
    if not mesh.uv_layers.active or len(mesh.materials) != 1:
        raise ValueError("Need one material and an active UV set")
    mat = mesh.materials[0]
    if not mat or not mat.node_tree:
        raise ValueError("Missing material node tree")
    bsdf = next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if not bsdf or not bsdf.inputs['Base Color'].is_linked:
        raise ValueError("No connected base-color image")
    tex = bsdf.inputs["Base Color"].links[0].from_node
    if tex.type != "TEX_IMAGE" or not tex.image:
        raise ValueError("Expected a direct image texture input")
    img = tex.image
    w, h = img.size
    if not w or not h:
        raise ValueError("Image is missing")
    data = np.empty(w*h*4, dtype=np.float32)
    img.pixels.foreach_get(data)
    loops = array(mesh.loop_triangles, "loops", 3, np.int32)
    uv = array(mesh.uv_layers.active.data, "uv", 2)[loops].astype(float)
    if not np.isfinite(uv).all():
        raise ValueError("UV contains nonfinite values")
    return data.reshape(h,w,4)[:,:,:3], uv


def lookup(pixels, uv):
    h, w = pixels.shape[:2]
    x, y = np.multiply(uv, [w, h]).astype(int).T
    linear = np.clip(pixels[y.clip(0,h-1),x.clip(0,w-1)],0,1)
    return np.where(linear < .0031308, linear*12.92, 1.055*np.power(linear,1/2.4)-.055)



def audit(coords, faces, pixels, uv, control):
    tri = coords[faces]
    area = .5*np.linalg.norm(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]),axis=1)
    if area.sum() < 1e-10:
        raise ValueError("No measurable mesh surface")
    if control:
        # Flatten enough UV triangles to cover at least 10% of the surface.
        uv = uv.copy()
        cut = int(np.searchsorted(area.cumsum(), area.sum()*.10)) + 1
        uv[:cut] = 0
    ab = uv[:,1]-uv[:,0]
    ac = uv[:,2]-uv[:,0]
    uv_area = .5*np.abs(ab[:,0]*ac[:,1]-ab[:,1]*ac[:,0])
    inside = ((uv>=-1e-5)&(uv<=1.00001)).all(axis=(1,2))
    live = (uv_area>1e-12) & inside
    coverage = float(area[live].sum()/area.sum())
    # Weld IDs only for matching. The original mesh is not edited.
    span = max(float(np.ptp(coords,axis=0).max()),1e-8)
    _, ids = np.unique(np.rint(coords/span*1e6).astype(np.int64),axis=0,return_inverse=True)
    ids = ids.reshape(-1)[faces]
    pairs = np.stack((ids, np.roll(ids,-1,axis=1)),axis=-1).reshape(-1,2)
    swapped = pairs[:,0] > pairs[:,1]
    tokens = pairs.min(1).astype(np.int64)*(int(ids.max())+1)+pairs.max(1)
    order = np.argsort(tokens,kind="stable")
    _, first, counts = np.unique(tokens[order], return_index=True, return_counts=True)
    slots = first[counts==2]
    left, right = order[slots], order[slots+1]
    # Only edges shared by two good triangles can supply two sides.
    keep = live[left//3] & live[right//3] & (pairs[left,0]!=pairs[left,1])
    left, right = left[keep],right[keep]

    def ends(idx):
        face, e = idx//3, idx%3
        return uv[face,(e+swapped[idx].astype(int))%3], uv[face,(e+(~swapped[idx]).astype(int))%3]

    a,b = ends(left)
    c,d = ends(right)
    seam = np.maximum(np.linalg.norm(a-c,axis=1),np.linalg.norm(b-d,axis=1))>1e-5
    left, right = left[seam], right[seam]
    h, w = pixels.shape[:2]

    def sample(edge):
        p,q = ends(edge)
        midpoint = (p+q)*.5
        to_inside = uv[edge//3,(edge%3+2)%3]-midpoint
        dist = np.maximum(np.linalg.norm(to_inside*[w,h],axis=1),1e-9)
        # Move at most 20% toward the opposite corner. Tiny triangles share texels.
        at = midpoint+to_inside*np.minimum(1.5/dist,.20)[:,None]
        return lookup(pixels,at)

    rgb0,rgb1 = sample(left),sample(right)
    jump = np.abs(rgb0-rgb1).mean(axis=1)
    # A warm-brown heuristic. Contrast across a brass buckle and its border can be intentional.
    def warm(rgb):
        red,green,blue = rgb.T
        return (red>green*1.20)&(green>blue*1.04)&(red>.14)&(red<.81)

    both = warm(rgb0)&warm(rgb1)
    hot = np.flatnonzero(both)
    ranked = hot[np.argsort(-jump[hot])][:8]
    midpoints = (tri[left[ranked]//3,left[ranked]%3]+tri[left[ranked]//3,(left[ranked]%3+1)%3])*.5
    return {
        "ok":coverage>=.995 and len(left)>0,
        "test":"valid-uv-surface",
        "min_fraction":.995,
        "valid_surface_fraction":coverage,
        "zero_uv_triangles":int(np.count_nonzero(uv_area<=1e-12)),
        "outside_tile_triangles":int((~inside).sum()),
        "paired_uv_cuts":len(left),
        "brown_pairs":int(both.sum()),
        "brown_p95_rgb_delta":float(np.percentile(jump[both],95)) if both.any() else None,
        "largest_brown_deltas":[{"position":pt.tolist(), "rgb_delta":float(jump[index])} for pt,index in zip(midpoints,ranked)],
    }



def main():
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser()
    parser.add_argument("--file",type=Path,default=root/"examples/textured.glb")
    parser.add_argument("--original", type=Path,default=root/"examples/white.glb")
    parser.add_argument("--control",action="store_true")
    parser.add_argument("--out",type=Path)
    argv = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    args = parser.parse_args(argv)
    _, raw, raw_faces = mesh_data(args.original.resolve())
    mesh, coords, faces = mesh_data(args.file.resolve())
    pixels, uv = pixels_uv(mesh)
    result = audit(coords,faces,pixels,uv,args.control)
    result["control"] = args.control
    result["triangles_before"] = len(raw_faces)
    result["triangles_after"] = len(faces)
    result["before_size"] = np.ptp(raw,axis=0).tolist()
    result["after_size"] = np.ptp(coords,axis=0).tolist()
    result["base_color_pixels"] = list(pixels.shape[1::-1])
    if args.out:
        with args.out.open("x",encoding="utf-8") as dest:
            json.dump(result,dest,ensure_ascii=False,indent=2,allow_nan=False)
            dest.write("\n")
    print("CHECK",json.dumps({k:v for k,v in result.items() if k not in ("columns","largest_brown_deltas")},allow_nan=False))
    if not result["ok"]:
        raise RuntimeError("The check rejected this asset. A deliberate --control should fail.")


if __name__ == "__main__":
    main()
