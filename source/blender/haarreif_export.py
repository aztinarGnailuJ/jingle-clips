
import bpy, bmesh, math, os, zipfile, io, json, uuid, re
from mathutils import Matrix, Vector
TEMPLATE = os.path.expanduser("~/Downloads/elfen_haarreif_farbwechsel-3farben.3mf")
OUTDIR = os.path.expanduser("~/Downloads/Haarreif_Module")
HEX = dict(basis="#8a8a8a", kraft="#c58f55", rot="#c8202a", schwarz="#1e1e1e", weiss="#f2f2f2", gold="#e0b030",
           gelb="#ffe066", braun="#7a4a25", haut="#efc6a8", rosa="#e39a90", gruen="#2e8b3e", hellgruen="#7cc576",
           blau="#3a78c8", hellblau="#bfe3f5", transparent="#d8f0ff", orange="#f08a24", grau="#5a5a5a", silber="#c8c8c8")
def _tmpl():
    with zipfile.ZipFile(TEMPLATE) as z:
        ps = json.loads(z.read("Metadata/project_settings.config"))
        app = re.search(r'<metadata name="Application">([^<]+)', z.read("3D/3dmodel.model").decode()).group(1)
    return ps, app
def matkey(o):
    return (o.data.materials[0].name[4:] if o.data.materials and o.data.materials[0] else "basis")
def _rgb(h): return tuple(int(h[i:i+2], 16) for i in (1, 3, 5))
def _vol(me):
    bm = bmesh.new(); bm.from_mesh(me); v = abs(bm.calc_volume()); bm.free(); return v
def palette(objs):
    vol = {}
    for o in objs: vol[matkey(o)] = vol.get(matkey(o), 0) + _vol(o.data)
    main = max((k for k in vol if k != "basis"), key=lambda k: vol[k], default="basis")
    mp = {k: k for k in vol}
    if "basis" in vol and main != "basis": mp["basis"] = main
    def tot(k): return sum(vol[j] for j in vol if mp[j] == k)
    keep = sorted({mp[k] for k in vol}, key=lambda k: -tot(k))
    while len(keep) > 4:
        drop = keep.pop()
        tgt = min(keep, key=lambda k: sum((a - b)**2 for a, b in zip(_rgb(HEX[k]), _rgb(HEX[drop]))))
        for j in mp:
            if mp[j] == drop: mp[j] = tgt
    return mp, keep
def _mesh_from(objs, Mf):
    bm = bmesh.new()
    for o in objs:
        t = bmesh.new(); t.from_mesh(o.data); t.transform(Mf @ o.matrix_world)
        me = bpy.data.meshes.new("_t"); t.to_mesh(me); t.free(); bm.from_mesh(me); bpy.data.meshes.remove(me)
    me = bpy.data.meshes.new("_grp"); bm.to_mesh(me); bm.free(); return me
def build_parts(objs, Mf):
    """Mf: Welt -> Exportrahmen. Liefert [(farbe, mesh)] ohne Überlappung, höchste Reliefs gewinnen."""
    mp, keep = palette(objs)
    groups = {}
    for o in objs: groups.setdefault(mp[matkey(o)], []).append(o)
    prio = {}
    for k, obs in groups.items():
        w = [(_vol(o.data), max((Mf @ o.matrix_world @ Vector(c)).z for c in o.bound_box)) for o in obs]
        tv = sum(a for a, _ in w) or 1; prio[k] = sum(a*b for a, b in w) / tv
    order = sorted(groups, key=lambda k: -prio[k])
    tmp = []
    for k in order:
        ob = bpy.data.objects.new("_exp_" + k, _mesh_from(groups[k], Mf)); bpy.context.scene.collection.objects.link(ob); tmp.append((k, ob))
    bpy.context.view_layer.update()
    out = []
    for i, (k, ob) in enumerate(tmp):
        for _, hi in tmp[:i]:
            md = ob.modifiers.new("d", 'BOOLEAN'); md.operation = 'DIFFERENCE'; md.solver = 'EXACT'; md.object = hi
            md.use_self = True; md.use_hole_tolerant = True
        if i == 0:
            md = ob.modifiers.new("u", 'BOOLEAN'); md.operation = 'UNION'; md.solver = 'EXACT'; md.use_self = True
            dummy = bpy.data.objects.new("_dummy", bpy.data.meshes.new("_dm")); bpy.context.scene.collection.objects.link(dummy); md.object = dummy
        bpy.context.view_layer.update()
        me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        if len(me.polygons): out.append((k, me))
        else: bpy.data.meshes.remove(me)
    for _, ob in tmp:
        m0 = ob.data; bpy.data.objects.remove(ob, do_unlink=True); bpy.data.meshes.remove(m0)
    d = bpy.data.objects.get("_dummy")
    if d: m0 = d.data; bpy.data.objects.remove(d, do_unlink=True); bpy.data.meshes.remove(m0)
    order_keep = [k for k in keep if any(k == a for a, _ in out)]
    return out, order_keep
def write_3mf(name, parts, keep, path):
    ps, app = _tmpl()
    ext = {k: i + 1 for i, k in enumerate(keep)}
    cols = [HEX[k].upper() for k in keep] + ps["filament_colour"][len(keep):4]
    ps["filament_colour"] = cols[:len(ps["filament_colour"])]
    allv = [v.co for _, me in parts for v in me.vertices]
    cx = (min(v.x for v in allv) + max(v.x for v in allv)) / 2; cy = (min(v.y for v in allv) + max(v.y for v in allv)) / 2
    zmin = min(v.z for v in allv); h = max(v.z for v in allv) - zmin
    U = lambda: str(uuid.uuid4())
    om = io.StringIO()
    om.write('<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" requiredextensions="p">\n <metadata name="BambuStudio:3mfVersion">1</metadata>\n <resources>\n')
    for i, (k, me) in enumerate(parts, start=1):
        bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm, faces=bm.faces); bm.verts.ensure_lookup_table()
        om.write(f'  <object id="{i}" p:UUID="{U()}" type="model">\n   <mesh>\n    <vertices>\n')
        for v in bm.verts: om.write(f'     <vertex x="{v.co.x - cx:.4f}" y="{v.co.y - cy:.4f}" z="{v.co.z - zmin - h/2:.4f}"/>\n')
        om.write('    </vertices>\n    <triangles>\n')
        for f in bm.faces: om.write('     <triangle v1="%d" v2="%d" v3="%d"/>\n' % tuple(v.index for v in f.verts))
        om.write('    </triangles>\n   </mesh>\n  </object>\n'); bm.free()
    om.write(' </resources>\n <build/>\n</model>\n')
    K = len(parts); oid = K + 1
    comps = "".join(f'    <component p:path="/3D/Objects/object_1.model" objectid="{i}" p:UUID="{U()}" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>\n' for i in range(1, K + 1))
    main = ('<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" requiredextensions="p">\n'
            f' <metadata name="Application">{app}</metadata>\n <metadata name="BambuStudio:3mfVersion">1</metadata>\n <metadata name="Title">{name}</metadata>\n'
            f' <resources>\n  <object id="{oid}" p:UUID="{U()}" type="model">\n   <components>\n{comps}   </components>\n  </object>\n </resources>\n'
            f' <build p:UUID="{U()}">\n  <item objectid="{oid}" p:UUID="{U()}" transform="1 0 0 0 1 0 0 0 1 128 128 {h/2:.4f}" printable="1"/>\n </build>\n</model>\n')
    partsx = "".join(f'    <part id="{i}" subtype="normal_part">\n      <metadata key="name" value="{k}"/>\n      <metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>\n      <metadata key="extruder" value="{ext[k]}"/>\n    </part>\n'
                     for i, (k, _) in enumerate(parts, start=1))
    ms = ('<?xml version="1.0" encoding="UTF-8"?>\n<config>\n'
          f'  <object id="{oid}">\n    <metadata key="name" value="{name}"/>\n    <metadata key="extruder" value="{ext[parts[0][0]]}"/>\n{partsx}  </object>\n'
          '  <plate>\n    <metadata key="plater_id" value="1"/>\n    <metadata key="plater_name" value=""/>\n    <metadata key="locked" value="false"/>\n'
          f'    <model_instance>\n      <metadata key="object_id" value="{oid}"/>\n      <metadata key="instance_id" value="0"/>\n      <metadata key="identify_id" value="1"/>\n    </model_instance>\n  </plate>\n'
          f'  <assemble>\n   <assemble_item object_id="{oid}" instance_id="0" transform="1 0 0 0 1 0 0 0 1 128 128 {h/2:.4f}" offset="0 0 0" />\n  </assemble>\n</config>\n')
    ct = ('<?xml version="1.0" encoding="UTF-8"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">\n'
          ' <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>\n'
          ' <Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>\n'
          ' <Default Extension="png" ContentType="image/png"/>\n</Types>\n')
    rels = ('<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n'
            ' <Relationship Target="/3D/3dmodel.model" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n</Relationships>\n')
    mrels = ('<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n'
             ' <Relationship Target="/3D/Objects/object_1.model" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n</Relationships>\n')
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", ct); z.writestr("_rels/.rels", rels)
        z.writestr("3D/3dmodel.model", main); z.writestr("3D/_rels/3dmodel.model.rels", mrels)
        z.writestr("3D/Objects/object_1.model", om.getvalue())
        z.writestr("Metadata/model_settings.config", ms)
        z.writestr("Metadata/project_settings.config", json.dumps(ps, indent=4))
    for _, me in parts: bpy.data.meshes.remove(me)
    return dict(datei=os.path.basename(path), farben=keep, teile=K, hoehe=round(h, 2))
def export_module(coll_name, out_name, Mframe=None, pre=Matrix()):
    c = bpy.data.collections[coll_name]
    objs = [o for o in c.objects if o.type == 'MESH']
    if Mframe is None: Mframe = [o for o in c.objects if o.type == 'EMPTY'][0].matrix_world
    Mf = pre @ Mframe.inverted()
    parts, keep = build_parts(objs, Mf)
    return write_3mf(out_name, parts, keep, os.path.join(OUTDIR, out_name + ".3mf"))
