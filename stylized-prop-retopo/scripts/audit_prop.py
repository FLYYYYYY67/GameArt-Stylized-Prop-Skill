"""Read-only Blender mesh comparison. One JSON record on stdout, no file writes."""
import argparse
import collections
import json
import math
import sys
import bpy


def counts(mesh):
    return dict(vertices=len(mesh.vertices), faces=len(mesh.polygons),
                quads=sum(p.loop_total == 4 for p in mesh.polygons),
                ngons=sum(p.loop_total > 4 for p in mesh.polygons),
                triangles=sum(p.loop_total - 2 for p in mesh.polygons))


def check(obj, dg, threshold):
    ev = obj.evaluated_get(dg)
    mesh = ev.data
    pts = [ev.matrix_world @ v.co for v in mesh.vertices]
    mesh.calc_loop_triangles()
    zero = thin = 0
    for tri in mesh.loop_triangles:
        a, b, c = (pts[i] for i in tri.vertices)
        area2 = (b - a).cross(c - a).length
        if not area2:
            zero += 1
        elif max((a-b).length_squared, (b-c).length_squared, (c-a).length_squared) / area2 > threshold:
            thin += 1
    uses = collections.Counter(k for face in mesh.polygons for k in face.edge_keys)
    return dict(cage=counts(obj.data), evaluated=counts(mesh),
                loose_edges=sum(uses[e.key] == 0 for e in mesh.edges),
                boundary_edges=sum(n == 1 for n in uses.values()),
                overused_edges=sum(n > 2 for n in uses.values()),
                zero_area_triangles=zero, thin_triangles=thin, uv_layers=len(mesh.uv_layers),
                triangulation=[m.quad_method for m in obj.modifiers
                               if m.type == 'TRIANGULATE' and m.show_viewport],
                render_stack_differs=any(m.show_viewport != m.show_render or
                    (m.type == 'SUBSURF' and m.levels != m.render_levels) for m in obj.modifiers))


def main(args):
    parser = argparse.ArgumentParser()
    parser.add_argument('--collection', help='Include nested collections')
    parser.add_argument('--max-tris', type=int)
    parser.add_argument('--thin-ratio', type=float, default=12.0)
    parser.add_argument('--before', help='Previous JSON report, same object names and scope')
    cfg = parser.parse_args(args)
    if cfg.max_tris is not None and cfg.max_tris <= 0:
        parser.error('max-tris must be positive')
    if not math.isfinite(cfg.thin_ratio) or cfg.thin_ratio <= 0:
        parser.error('thin-ratio must be positive and finite')
    scene = bpy.context.scene
    group = scene.collection if not cfg.collection else bpy.data.collections[cfg.collection]
    dg = bpy.context.evaluated_depsgraph_get()
    objs = sorted((o for o in group.all_objects if o.type == 'MESH'), key=lambda o:o.name)
    if not objs:
        parser.error('no meshes')
    if any(o.name not in bpy.context.view_layer.objects for o in objs):
        parser.error('some meshes are excluded from the active view layer')
    rows = {o.name: check(o, dg, cfg.thin_ratio) for o in objs}
    def total(key):
        return sum(r[key]['triangles'] for r in rows.values())
    t = total('evaluated')
    result = dict(schema=1, collection=cfg.collection, thin_ratio=cfg.thin_ratio,
                  objects=rows, cage_triangles=total('cage'), evaluated_triangles=t,
                  limit=cfg.max_tris, remaining=None if cfg.max_tris is None else cfg.max_tris-t)
    if cfg.before:
        with open(cfg.before, encoding='utf-8-sig') as fp:
            old = json.load(fp)
        if old.get('schema') != 1 or old.get('collection') != cfg.collection:
            parser.error('report version or collection scope mismatch')
        def tris(d, k):
            return d[k]['evaluated']['triangles'] if k in d else 0
        prev = old['objects']
        changes = {k: tris(rows, k)-tris(prev, k) for k in sorted(set(prev)|set(rows))}
        result['changes'] = {k:v for k,v in changes.items() if v}
        result['added'] = sorted(set(rows)-set(prev))
        result['removed'] = sorted(set(prev)-set(rows))
        result['saved'] = -sum(min(v, 0) for v in changes.values())
        result['spent'] = sum(max(v, 0) for v in changes.values())
        result['net'] = sum(changes.values())
    print('PROP_AUDIT ' + json.dumps(result, ensure_ascii=True, allow_nan=False))


if __name__ == '__main__':
    main(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
