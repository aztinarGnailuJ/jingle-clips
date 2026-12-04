# module_mesh2: Kerben an allen Zapfen, Klebeflaeche+Schlitz nur an 'glue'
def _silhouette(t, z0, z1):
    """Prisma aus der Bodenflaeche: fuellt nicht durchgehende Taschen, Durchgangsloecher bleiben."""
    nb = bmesh.new(); vm = {}
    for f in t.faces:
        if all(abs(v.co.z - z0) < 1e-3 for v in f.verts):
            vs = []
            for v in f.verts:
                if v not in vm: vm[v] = nb.verts.new((v.co.x, v.co.y, z0))
                vs.append(vm[v])
            try: nb.faces.new(vs)
            except ValueError: pass
    t.free()
    bmesh.ops.remove_doubles(nb, verts=nb.verts, dist=1e-4)
    r = bmesh.ops.extrude_face_region(nb, geom=nb.faces[:])
    for v in [e for e in r["geom"] if isinstance(e, bmesh.types.BMVert)]: v.co.z = z1
    bmesh.ops.recalc_face_normals(nb, faces=nb.faces)
    return nb
def module_mesh2(coll_name, frame, poses, pal, remap, glue=None, extra=()):
    glue = poses if glue is None else glue
    c = bpy.data.collections[coll_name]
    objs = [o for o in c.objects if o.type == 'MESH' and not any(s in o.name for s in SOCKNAMES + SKIPNAMES)]
    Mf = frame.inverted()
    # Schneidkörper (im Exportrahmen)
    cut_boxes = []
    for (px, py, pa) in poses:
        P = Matrix.Translation((px, py, 0)) @ Matrix.Rotation(math.radians(pa), 4, 'Z')
        boxes = [(0, 3.0, 10.0, 8.1, -20, 20)] + ([(0, 9.05, 6.4, 4.1, ZB - 1, ZB + 2.6)] if (px, py, pa) in glue else [])
        for (cx, cy, w, h, z0, z1) in boxes:
            cut_boxes.append((P, cx, cy, w, h, z0, z1))
    cutters = []
    for (P, cx, cy, w, h, z0, z1) in cut_boxes:
        t = _prism_bm(_box_pts(cx, cy, w, h), z0, z1); t.transform(P)
        cm = bpy.data.meshes.new("_c"); t.to_mesh(cm); t.free()
        co = bpy.data.objects.new("_c", cm); bpy.context.scene.collection.objects.link(co); cutters.append(co)
    for (pts, z0, z1) in extra:
        t = _prism_bm(pts, z0, z1)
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
        if lvl == 0 and abs(zmin - ZB) < 1e-3:
            t = _silhouette(t, ZB, max(v.co.z for v in t.verts))   # alte Steckfuss-Taschen schliessen
        pieces.append(t)
    for (px, py, pa) in glue:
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
