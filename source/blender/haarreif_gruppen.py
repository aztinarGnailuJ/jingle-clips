
import bpy, bmesh, math, os, zipfile, io, json, uuid, re
from mathutils import Matrix, Vector
exec(bpy.data.texts["haarreif_lib.py"].as_string(), globals())
exec(bpy.data.texts["haarreif_export.py"].as_string(), globals())
OUT = os.path.expanduser("~/Downloads/Haarreif_Druckgruppen")
LV = {0: ZP, 1: 0.8, 2: ZR, 3: 2.0}           # Oberkanten der Stufen (Bett = ZB = -3) -> 3,2 / 3,8 / 4,4 mm
HOLE_TOL = True
SOCKNAMES = ("Steckfuss", "Schiebehuelse")
SKIPNAMES = ("Ring",)
KEEPNAMES = ("Zapfen",)   # Noppen bleiben massgenau   # Ringe -> Bindfaden; Zapfen auf dem Banner entfallen
def _nearest(c, pal):
    return min(pal, key=lambda k: sum((a - b)**2 for a, b in zip(_rgb(HEX[k]), _rgb(HEX[c]))))
def _add(bm, t):
    me = bpy.data.meshes.new("_t"); t.to_mesh(me); bm.from_mesh(me); bpy.data.meshes.remove(me)
def _prism_bm(pts, z0, z1):
    bm = bmesh.new(); lo = [bm.verts.new((x, y, z0)) for x, y in pts]; hi = [bm.verts.new((x, y, z1)) for x, y in pts]
    n = len(pts); bm.faces.new(lo[::-1]); bm.faces.new(hi)
    for i in range(n): bm.faces.new((lo[i], lo[(i+1)%n], hi[(i+1)%n], hi[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return bm
def _box_pts(cx, cy, w, h): return [(cx-w/2, cy-h/2), (cx+w/2, cy-h/2), (cx+w/2, cy+h/2), (cx-w/2, cy+h/2)]
def module_mesh(coll_name, frame, poses, pal, remap):
    c = bpy.data.collections[coll_name]
    objs = [o for o in c.objects if o.type == 'MESH' and not any(s in o.name for s in SOCKNAMES + SKIPNAMES)]
    Mf = frame.inverted()
    # Schneidkörper (im Exportrahmen)
    cut_boxes = []
    for (px, py, pa) in poses:
        P = Matrix.Translation((px, py, 0)) @ Matrix.Rotation(math.radians(pa), 4, 'Z')
        for (cx, cy, w, h, z0, z1) in ((0, 3.0, 10.0, 8.1, -20, 20), (0, 9.05, 6.4, 4.1, ZB - 1, ZB + 2.6)):
            cut_boxes.append((P, cx, cy, w, h, z0, z1))
    cutters = []
    for (P, cx, cy, w, h, z0, z1) in cut_boxes:
        t = _prism_bm(_box_pts(cx, cy, w, h), z0, z1); t.transform(P)
        cm = bpy.data.meshes.new("_c"); t.to_mesh(cm); t.free()
        co = bpy.data.objects.new("_c", cm); bpy.context.scene.collection.objects.link(co); cutters.append(co)
    def cbox(co):
        vs = [v.co for v in co.data.vertices]; return (min(v.x for v in vs), max(v.x for v in vs), min(v.y for v in vs), max(v.y for v in vs))
    cbb = [cbox(co) for co in cutters]
    pieces = []
    for o in objs:
        col = remap.get(matkey(o), matkey(o))
        if col not in pal: col = _nearest(col, pal)
        lvl = pal.index(col)
        t = bmesh.new(); t.from_mesh(o.data); t.transform(Mf @ o.matrix_world)
        if any(k in o.name for k in KEEPNAMES): pieces.append(t); continue
        zs = [v.co.z for v in t.verts]; zmax, zmin = max(zs), min(zs)
        if lvl == 0 and zmin >= ZP - 1e-3: t.free(); continue
        for v in t.verts:
            if lvl > 0 and abs(v.co.z - zmax) < 1e-3: v.co.z = LV[lvl]      # Oberseite auf die Farbstufe
            elif v.co.z > ZP + 1e-3: v.co.z = ZP
        pieces.append(t)
    for (px, py, pa) in poses:
        P = Matrix.Translation((px, py, 0)) @ Matrix.Rotation(math.radians(pa), 4, 'Z')
        t = _prism_bm(_box_pts(0, 9.9, 11.0, 5.7), ZB, ZP); t.transform(P); pieces.append(t)
    bm_all = bmesh.new()
    for t in pieces:
        xs = [v.co.x for v in t.verts]; ys = [v.co.y for v in t.verts]
        hit = [co for co, (a, b, c_, d) in zip(cutters, cbb) if min(xs) < b and max(xs) > a and min(ys) < d and max(ys) > c_]
        if hit:
            me = bpy.data.meshes.new("_p"); t.to_mesh(me); ob = bpy.data.objects.new("_p", me); bpy.context.scene.collection.objects.link(ob)
            for i, co in enumerate(hit):
                md = ob.modifiers.new(f"c{i}", 'BOOLEAN'); md.operation = 'DIFFERENCE'; md.solver = 'EXACT'; md.object = co
            bpy.context.view_layer.update()
            res = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
            bm_all.from_mesh(res); bpy.data.meshes.remove(res)
            bpy.data.objects.remove(ob, do_unlink=True); bpy.data.meshes.remove(me)
        else:
            _add(bm_all, t)
        t.free()
    for co in cutters: m0 = co.data; bpy.data.objects.remove(co, do_unlink=True); bpy.data.meshes.remove(m0)
    out = bpy.data.meshes.new("_mod"); bm_all.to_mesh(out); bm_all.free(); return out
def base_mesh():
    """Klemmbasis: Steckfuß (Spiel 0,20) + Zunge zum Einkleben."""
    bm = bmesh.new()
    _add(bm, _prism_bm(_box_pts(0, 3.675, 9.6, 6.65), ZB, ZT)); _add(bm, _prism_bm(_box_pts(0, 8.8, 6.0, 4.4), ZB, ZB + 2.4))
    me = bpy.data.meshes.new("_b"); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new("_b", me); bpy.context.scene.collection.objects.link(ob)
    t = _prism_bm(_box_pts(0, 2.45, 6.7, 5.9), -2.06, 2.06); cm = bpy.data.meshes.new("_c"); t.to_mesh(cm); t.free()
    co = bpy.data.objects.new("_c", cm); bpy.context.scene.collection.objects.link(co); bpy.context.view_layer.update()
    md = ob.modifiers.new("p", 'BOOLEAN'); md.operation = 'DIFFERENCE'; md.solver = 'EXACT'; md.object = co
    bpy.context.view_layer.update()
    res = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    for o in (co, ob): m0 = o.data; bpy.data.objects.remove(o, do_unlink=True); bpy.data.meshes.remove(m0)
    return res
def pack(meshes, W=240, gap=6):
    items = []
    for nm, me in meshes:
        xs = [v.co.x for v in me.vertices]; ys = [v.co.y for v in me.vertices]
        items.append([nm, me, min(xs), max(xs), min(ys), max(ys)])
    items.sort(key=lambda it: -(it[5] - it[4]))
    x = y = 0; rowh = 0; placed = []; plates = [[]]
    for it in items:
        w, h = it[3] - it[2], it[5] - it[4]
        if x + w > W: x = 0; y += rowh + gap; rowh = 0
        if y + h > W: plates.append([]); x = y = 0; rowh = 0
        plates[-1].append((it[0], it[1], x - it[2], y - it[4])); x += w + gap; rowh = max(rowh, h)
    return plates
def write_plate(path, title, placed, colors, changes):
    ps, app = _tmpl(); lh = float(ps.get("layer_height", 0.2))
    fc = list(ps["filament_colour"]); n = len(fc)
    for i, c in enumerate(colors[:n]): fc[i] = HEX[c].upper()
    ps["filament_colour"] = fc
    U = lambda: str(uuid.uuid4())
    om = io.StringIO()
    om.write('<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" requiredextensions="p">\n <metadata name="BambuStudio:3mfVersion">1</metadata>\n <resources>\n')
    allx = [v.co.x + dx for _, me, dx, dy in placed for v in me.vertices]; ally = [v.co.y + dy for _, me, dx, dy in placed for v in me.vertices]
    ox = 128 - (min(allx) + max(allx))/2; oy = 128 - (min(ally) + max(ally))/2
    comps, items, mset, inst, asm = [], [], [], [], []
    K = len(placed)
    for i, (nm, me, dx, dy) in enumerate(placed, start=1):
        bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm, faces=bm.faces); bm.verts.ensure_lookup_table()
        xs = [v.co.x for v in bm.verts]; ys = [v.co.y for v in bm.verts]
        cx, cy = (min(xs) + max(xs))/2, (min(ys) + max(ys))/2; zmin = min(v.co.z for v in bm.verts); h = max(v.co.z for v in bm.verts) - zmin
        om.write(f'  <object id="{i}" p:UUID="{U()}" type="model">\n   <mesh>\n    <vertices>\n')
        for v in bm.verts: om.write(f'     <vertex x="{v.co.x - cx:.4f}" y="{v.co.y - cy:.4f}" z="{v.co.z - zmin - h/2:.4f}"/>\n')
        om.write('    </vertices>\n    <triangles>\n')
        for f in bm.faces: om.write('     <triangle v1="%d" v2="%d" v3="%d"/>\n' % tuple(v.index for v in f.verts))
        om.write('    </triangles>\n   </mesh>\n  </object>\n'); bm.free()
        wid = K + i; tx, ty = cx + dx + ox, cy + dy + oy; tr = f"1 0 0 0 1 0 0 0 1 {tx:.4f} {ty:.4f} {h/2:.4f}"
        comps.append(f'  <object id="{wid}" p:UUID="{U()}" type="model">\n   <components>\n    <component p:path="/3D/Objects/object_1.model" objectid="{i}" p:UUID="{U()}" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>\n   </components>\n  </object>\n')
        items.append(f'  <item objectid="{wid}" p:UUID="{U()}" transform="{tr}" printable="1"/>\n')
        mset.append(f'  <object id="{wid}">\n    <metadata key="name" value="{nm}"/>\n    <metadata key="extruder" value="1"/>\n    <part id="{i}" subtype="normal_part">\n      <metadata key="name" value="{nm}"/>\n      <metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>\n    </part>\n  </object>\n')
        inst.append(f'    <model_instance>\n      <metadata key="object_id" value="{wid}"/>\n      <metadata key="instance_id" value="0"/>\n      <metadata key="identify_id" value="{i}"/>\n    </model_instance>\n')
        asm.append(f'   <assemble_item object_id="{wid}" instance_id="0" transform="{tr}" offset="0 0 0" />\n')
    om.write(' </resources>\n <build/>\n</model>\n')
    main = ('<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" requiredextensions="p">\n'
            f' <metadata name="Application">{app}</metadata>\n <metadata name="BambuStudio:3mfVersion">1</metadata>\n <metadata name="Title">{title}</metadata>\n <resources>\n' + "".join(comps) +
            f' </resources>\n <build p:UUID="{U()}">\n' + "".join(items) + ' </build>\n</model>\n')
    ms = ('<?xml version="1.0" encoding="UTF-8"?>\n<config>\n' + "".join(mset) +
          '  <plate>\n    <metadata key="plater_id" value="1"/>\n    <metadata key="plater_name" value="' + title + '"/>\n    <metadata key="locked" value="false"/>\n' + "".join(inst) + '  </plate>\n'
          '  <assemble>\n' + "".join(asm) + '  </assemble>\n</config>\n')
    cg = '<?xml version="1.0" encoding="utf-8"?>\n<custom_gcodes_per_layer>\n<plate>\n<plate_info id="1"/>\n'
    for z_start, ext in changes:
        cg += f'<layer top_z="{z_start + lh:.4f}" type="2" extruder="{ext}" color="{fc[ext-1]}" extra="" gcode="tool_change"/>\n'
    cg += '<mode value="MultiAsSingle"/>\n</plate>\n</custom_gcodes_per_layer>\n'
    ct = ('<?xml version="1.0" encoding="UTF-8"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">\n <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>\n <Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>\n <Default Extension="png" ContentType="image/png"/>\n</Types>\n')
    rels = '<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n <Relationship Target="/3D/3dmodel.model" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n</Relationships>\n'
    mrels = '<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n <Relationship Target="/3D/Objects/object_1.model" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n</Relationships>\n'
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", ct); z.writestr("_rels/.rels", rels); z.writestr("3D/3dmodel.model", main)
        z.writestr("3D/_rels/3dmodel.model.rels", mrels); z.writestr("3D/Objects/object_1.model", om.getvalue())
        z.writestr("Metadata/model_settings.config", ms); z.writestr("Metadata/project_settings.config", json.dumps(ps, indent=4))
        if changes: z.writestr("Metadata/custom_gcode_per_layer.xml", cg)

def write_multi(path, title, plates, proj_cols):
    """plates: [(name, placed[(nm, mesh, dx, dy)], changes[(z, ext)])]"""
    ps, app = _tmpl(); lh = float(ps.get("layer_height", 0.2))
    fc = list(ps["filament_colour"])
    for i, c in enumerate(proj_cols[:len(fc)]): fc[i] = HEX[c].upper()
    ps["filament_colour"] = fc
    U = lambda: str(uuid.uuid4())
    n = len(plates); cols = math.ceil(math.sqrt(n) - 1e-9); stride = 256 * 1.2
    om = io.StringIO()
    om.write('<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" requiredextensions="p">\n <metadata name="BambuStudio:3mfVersion">1</metadata>\n <resources>\n')
    total = sum(len(p[1]) for p in plates); oid = 0
    comps, items, mset, plates_x, asm, cg = [], [], [], [], [], []
    for pi, (pname, placed, changes) in enumerate(plates):
        px = (pi % cols) * stride; py = -(pi // cols) * stride
        allx = [v.co.x + dx for _, me, dx, dy in placed for v in me.vertices]; ally = [v.co.y + dy for _, me, dx, dy in placed for v in me.vertices]
        ox = px + 128 - (min(allx) + max(allx))/2; oy = py + 128 - (min(ally) + max(ally))/2
        inst = []
        for (nm, me, dx, dy) in placed:
            oid += 1
            bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm, faces=bm.faces); bm.verts.ensure_lookup_table()
            xs = [v.co.x for v in bm.verts]; ys = [v.co.y for v in bm.verts]
            cx, cy = (min(xs) + max(xs))/2, (min(ys) + max(ys))/2; zmin = min(v.co.z for v in bm.verts); h = max(v.co.z for v in bm.verts) - zmin
            om.write(f'  <object id="{oid}" p:UUID="{U()}" type="model">\n   <mesh>\n    <vertices>\n')
            for v in bm.verts: om.write(f'     <vertex x="{v.co.x - cx:.4f}" y="{v.co.y - cy:.4f}" z="{v.co.z - zmin - h/2:.4f}"/>\n')
            om.write('    </vertices>\n    <triangles>\n')
            for f in bm.faces: om.write('     <triangle v1="%d" v2="%d" v3="%d"/>\n' % tuple(v.index for v in f.verts))
            om.write('    </triangles>\n   </mesh>\n  </object>\n'); bm.free()
            wid = total + oid; tr = f"1 0 0 0 1 0 0 0 1 {cx + dx + ox:.4f} {cy + dy + oy:.4f} {h/2:.4f}"
            comps.append(f'  <object id="{wid}" p:UUID="{U()}" type="model">\n   <components>\n    <component p:path="/3D/Objects/object_1.model" objectid="{oid}" p:UUID="{U()}" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>\n   </components>\n  </object>\n')
            items.append(f'  <item objectid="{wid}" p:UUID="{U()}" transform="{tr}" printable="1"/>\n')
            mset.append(f'  <object id="{wid}">\n    <metadata key="name" value="{nm}"/>\n    <metadata key="extruder" value="1"/>\n    <part id="{oid}" subtype="normal_part">\n      <metadata key="name" value="{nm}"/>\n      <metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>\n    </part>\n  </object>\n')
            inst.append(f'    <model_instance>\n      <metadata key="object_id" value="{wid}"/>\n      <metadata key="instance_id" value="0"/>\n      <metadata key="identify_id" value="{oid}"/>\n    </model_instance>\n')
            asm.append(f'   <assemble_item object_id="{wid}" instance_id="0" transform="{tr}" offset="0 0 0" />\n')
        plates_x.append(f'  <plate>\n    <metadata key="plater_id" value="{pi + 1}"/>\n    <metadata key="plater_name" value="{pname}"/>\n    <metadata key="locked" value="false"/>\n' + "".join(inst) + '  </plate>\n')
        if changes:
            cg.append(f'<plate>\n<plate_info id="{pi + 1}"/>\n' + "".join(f'<layer top_z="{z + lh:.4f}" type="2" extruder="{e}" color="{fc[e-1]}" extra="" gcode="tool_change"/>\n' for z, e in changes) + '<mode value="MultiAsSingle"/>\n</plate>\n')
    om.write(' </resources>\n <build/>\n</model>\n')
    main = ('<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" requiredextensions="p">\n'
            f' <metadata name="Application">{app}</metadata>\n <metadata name="BambuStudio:3mfVersion">1</metadata>\n <metadata name="Title">{title}</metadata>\n <resources>\n' + "".join(comps) +
            f' </resources>\n <build p:UUID="{U()}">\n' + "".join(items) + ' </build>\n</model>\n')
    ms = '<?xml version="1.0" encoding="UTF-8"?>\n<config>\n' + "".join(mset) + "".join(plates_x) + '  <assemble>\n' + "".join(asm) + '  </assemble>\n</config>\n'
    ct = ('<?xml version="1.0" encoding="UTF-8"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">\n <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>\n <Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>\n <Default Extension="png" ContentType="image/png"/>\n</Types>\n')
    rels = '<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n <Relationship Target="/3D/3dmodel.model" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n</Relationships>\n'
    mrels = '<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n <Relationship Target="/3D/Objects/object_1.model" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n</Relationships>\n'
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", ct); z.writestr("_rels/.rels", rels); z.writestr("3D/3dmodel.model", main)
        z.writestr("3D/_rels/3dmodel.model.rels", mrels); z.writestr("3D/Objects/object_1.model", om.getvalue())
        z.writestr("Metadata/model_settings.config", ms); z.writestr("Metadata/project_settings.config", json.dumps(ps, indent=4))
        if cg: z.writestr("Metadata/custom_gcode_per_layer.xml", '<?xml version="1.0" encoding="utf-8"?>\n<custom_gcodes_per_layer>\n' + "".join(cg) + '</custom_gcodes_per_layer>\n')
