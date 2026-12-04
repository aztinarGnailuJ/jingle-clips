
import bpy, bmesh, math
from mathutils import Vector, Matrix
from mathutils.geometry import tessellate_polygon
ZB, ZP, ZR, ZT = -3.0, 0.2, 1.4, 3.0
SPIEL = 0.20   # Steckfuß-Spiel pro Seite (Testdruck: 0,20 passt)          # Bett, Platte, Relief, Steckfuß-Oberkante
ROOT = "Haarreif_Bibliothek"
COLS = dict(basis="#8a8a8a", kraft="#c58f55", rot="#c8202a", schwarz="#1e1e1e", weiss="#f2f2f2", gold="#e0b030",
            gelb="#ffe066", braun="#7a4a25", haut="#efc6a8", rosa="#e39a90", gruen="#2e8b3e", hellgruen="#7cc576",
            blau="#3a78c8", hellblau="#bfe3f5", transparent="#d8f0ff", orange="#f08a24", grau="#5a5a5a", silber="#c8c8c8")
def srgb(h):
    h = h.lstrip("#"); return tuple(((int(h[i:i+2],16)/255+0.055)/1.055)**2.4 for i in (0,2,4)) + (1,)
def mat(k):
    m = bpy.data.materials.get("Mod_"+k)
    if not m:
        m = bpy.data.materials.new("Mod_"+k); m.use_nodes = True
        b = m.node_tree.nodes.get("Principled BSDF"); b.inputs["Base Color"].default_value = srgb(COLS[k])
        b.inputs["Roughness"].default_value = 0.5
        if k == "transparent":
            b.inputs["Alpha"].default_value = 0.45; m.blend_method = 'BLEND' if hasattr(m, "blend_method") else None
        m.diffuse_color = srgb(COLS[k])
    return m
def root():
    r = bpy.data.collections.get(ROOT)
    if not r:
        r = bpy.data.collections.new(ROOT); bpy.context.scene.collection.children.link(r)
    return r
def circ(c, r, n=40): return [(c[0]+r*math.cos(2*math.pi*i/n), c[1]+r*math.sin(2*math.pi*i/n)) for i in range(n)]
def rotp(pts, a, o=(0,0)):
    ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
    return [(o[0]+(x-o[0])*ca-(y-o[1])*sa, o[1]+(x-o[0])*sa+(y-o[1])*ca) for x, y in pts]
def trp(pts, dx, dy): return [(x+dx, y+dy) for x, y in pts]
def area(p): return 0.5*sum(p[i][0]*p[(i+1)%len(p)][1]-p[(i+1)%len(p)][0]*p[i][1] for i in range(len(p)))
def cap_pts(p1, p2, r, n=10):
    dx, dy = p2[0]-p1[0], p2[1]-p1[1]; L = math.hypot(dx, dy)
    if L < 1e-6: return circ(p1, r, 2*n)
    a = math.atan2(dy, dx); pts = []
    for i in range(n+1):
        t = a - math.pi/2 + math.pi*i/n; pts.append((p2[0]+r*math.cos(t), p2[1]+r*math.sin(t)))
    for i in range(n+1):
        t = a + math.pi/2 + math.pi*i/n; pts.append((p1[0]+r*math.cos(t), p1[1]+r*math.sin(t)))
    return pts
def arcp(c, R, a0, a1, n=24): return [(c[0]+R*math.cos(math.radians(a0+(a1-a0)*i/n)), c[1]+R*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]
def star_pts(c, ro, ri, k=5, rot=90):
    return [(c[0]+(ro if i%2==0 else ri)*math.cos(math.radians(rot+180/k*i)), c[1]+(ro if i%2==0 else ri)*math.sin(math.radians(rot+180/k*i))) for i in range(2*k)]
SLOTS = {}
def slot(i, cols=7, dx=72, dy=80, x0=-216, y0=-150):
    return Matrix.Translation((x0 + (i % cols)*dx, y0 - (i // cols)*dy, 0))

class Mod:
    def __init__(self, name, M):
        r = root(); cn = "Modul_" + name
        old = bpy.data.collections.get(cn)
        if old:
            for o in list(old.objects): bpy.data.objects.remove(o, do_unlink=True)
            bpy.data.collections.remove(old)
        self.coll = bpy.data.collections.new(cn); r.children.link(self.coll)
        self.e = bpy.data.objects.new(name, None); self.e.empty_display_type = 'ARROWS'; self.e.empty_display_size = 6
        self.coll.objects.link(self.e); self.e.matrix_world = M; self.name = name; self.n = 0
        bpy.context.view_layer.update()
    def _obj(self, me, nm, m):
        self.n += 1
        o = bpy.data.objects.new(f"{self.name}_{nm or self.n:}", me); self.coll.objects.link(o)
        o.parent = self.e; o.matrix_parent_inverse = Matrix(); me.materials.clear(); me.materials.append(mat(m)); return o
    def prism(self, rings, z0, z1, m="basis", nm=None):
        rings = [list(r) for r in rings]
        if area(rings[0]) < 0: rings[0] = rings[0][::-1]
        bm = bmesh.new(); lo = []; hi = []
        for r in rings:
            lo.append([bm.verts.new((x, y, z0)) for x, y in r]); hi.append([bm.verts.new((x, y, z1)) for x, y in r])
        fl = [v for r in lo for v in r]; fh = [v for r in hi for v in r]
        for a, b, c in tessellate_polygon([[Vector((x, y, 0)) for x, y in r] for r in rings]):
            for tri in ((fh[a], fh[b], fh[c]), (fl[c], fl[b], fl[a])):
                try: bm.faces.new(tri)
                except ValueError: pass
        for l, h in zip(lo, hi):
            k = len(l)
            for i in range(k):
                try: bm.faces.new((l[i], l[(i+1)%k], h[(i+1)%k], h[i]))
                except ValueError: pass
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        me = bpy.data.meshes.new("m"); bm.to_mesh(me); bm.free(); return self._obj(me, nm, m)
    def poly(self, pts, z0=ZB, z1=ZP, m="basis", holes=(), nm=None): return self.prism([pts]+[list(h) for h in holes], z0, z1, m, nm)
    def rect(self, cx, cy, w, h, z0=ZB, z1=ZP, m="basis", a=0, nm=None):
        return self.poly(rotp([(cx-w/2,cy-h/2),(cx+w/2,cy-h/2),(cx+w/2,cy+h/2),(cx-w/2,cy+h/2)], a, (cx,cy)), z0, z1, m, nm=nm)
    def circle(self, c, r, z0=ZB, z1=ZP, m="basis", n=40, nm=None): return self.poly(circ(c, r, n), z0, z1, m, nm=nm)
    def ring(self, c, ro, ri, z0=ZB, z1=ZP, m="basis", nm=None): return self.prism([circ(c, ro, 48), circ(c, ri, 48)[::-1]], z0, z1, m, nm)
    def cap(self, p1, p2, r, z0=ZB, z1=ZP, m="basis", nm=None): return self.poly(cap_pts(p1, p2, r), z0, z1, m, nm=nm)
    def path(self, pts, r, z0=ZB, z1=ZP, m="basis", nm=None): return [self.cap(pts[i], pts[i+1], r, z0, z1, m, nm) for i in range(len(pts)-1)]
    def text(self, s, x, y, size, z0=ZP, z1=ZR, m="schwarz", a=0, nm=None, bold=True):
        cu = bpy.data.curves.new("txt", 'FONT'); cu.body = s; cu.size = size; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
        cu.extrude = (z1-z0)/2; cu.space_character = 1.05
        if bold: cu.offset = 0.08
        t = bpy.data.objects.new("txt", cu); bpy.context.scene.collection.objects.link(t); bpy.context.view_layer.update()
        me = bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        bpy.data.objects.remove(t, do_unlink=True); bpy.data.curves.remove(cu)
        o = self._obj(me, nm or "Text", m); o.matrix_basis = Matrix.Translation((x, y, (z0+z1)/2)) @ Matrix.Rotation(math.radians(a), 4, 'Z'); return o
    def cut(self, objs, shape, c, size=None, r=None, h=None, axis='Z', a=0):
        bm = bmesh.new()
        if shape == "box": bmesh.ops.create_cube(bm, size=1.0); S = Matrix.Diagonal((*size, 1))
        else: bmesh.ops.create_cone(bm, cap_ends=True, segments=40, radius1=r, radius2=r, depth=h); S = Matrix()
        me = bpy.data.meshes.new("cut"); bm.to_mesh(me); bm.free()
        cu = bpy.data.objects.new("cut", me); bpy.context.scene.collection.objects.link(cu)
        R = {'Z': Matrix(), 'X': Matrix.Rotation(math.pi/2, 4, 'Y'), 'Y': Matrix.Rotation(math.pi/2, 4, 'X')}[axis]
        cu.matrix_world = self.e.matrix_world @ Matrix.Translation(c) @ Matrix.Rotation(math.radians(a), 4, 'Z') @ R @ S
        bpy.context.view_layer.update()
        for o in (objs if isinstance(objs, (list, tuple)) else [objs]):
            md = o.modifiers.new("cut", 'BOOLEAN'); md.operation = 'DIFFERENCE'; md.solver = 'EXACT'; md.object = cu
            bpy.context.view_layer.update()
            nm_ = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
            mt = o.data.materials[0]; old = o.data; o.modifiers.clear(); o.data = nm_
            nm_.materials.clear(); nm_.materials.append(mt); bpy.data.meshes.remove(old)
        bpy.data.objects.remove(cu, do_unlink=True); bpy.data.meshes.remove(me)
    # --- Schnittstellen ---
    def socket(self):
        b = self.rect(0, 3.675, 9.6, 6.65, ZB, ZT, "basis", nm="Steckfuss")
        self.cut(b, "box", (0, 2.45, 0), size=(6.7, 5.9, 4.12)); return b
    def tab_out(self, x, y, a=0):
        bc = rotp([(0, -2)], a)[0]; tc = rotp([(0, 1.8)], a)[0]
        self.rect(x+bc[0], y+bc[1], 10, 4, ZB, ZT, "basis", a=a, nm="Zapfenblock")
        self.rect(x+tc[0], y+tc[1], 6.3, 3.6, -1.86, 1.86, "basis", a=a, nm="Zapfen")
    def sleeve(self, W=3.1, L=9.0):
        tw = 3.75; o = self.rect(0, 0, L, tw + 2.4, ZB, ZT, "basis", nm="Schiebehuelse")
        self.cut(o, "box", (0, 0, 0), size=(L + 2, tw, 4.12)); return tw/2 + 1.2
    def bearing(self, c, ro, m):
        """Drehlager: fester Nabenpilz + bewegliches Ringlager (am Stück druckbar)."""
        self.circle(c, 3.2, ZB, -1.9, "basis", nm="Nabe_unten"); self.circle(c, 2.0, -1.9, 0.4, "basis", nm="Nabe_Hals")
        self.circle(c, 3.2, 0.4, 1.4, "basis", nm="Nabe_Kappe")
        self.ring(c, ro, 3.6, ZB, -1.6, m, nm="Lager_unten"); self.ring(c, ro, 2.4, -1.6, 0.1, m, nm="Lager_oben")
