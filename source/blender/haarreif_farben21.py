
import zipfile, os, re, json, glob
ORDER = ["gruen","rot","weiss","gold","schwarz","braun","kraft","gelb","orange","haut","rosa"]
LABEL = dict(gruen="Grün", rot="Rot", weiss="Weiß", gold="Gold", schwarz="Schwarz", braun="Braun", kraft="Packpapier", gelb="Gelb", orange="Orange", haut="Haut", rosa="Rosa")
FROMLABEL = {v: k for k, v in LABEL.items()}
GID = {c: i + 1 for i, c in enumerate(ORDER)}
def ps21():
    ps = json.loads(bpy.data.texts["vorlage21.json"].as_string())
    fc = list(ps["filament_colour"])
    for i, c in enumerate(ORDER): fc[i] = HEX[c].upper()
    ps["filament_colour"] = fc
    ps["enable_prime_tower"] = "0"
    return ps
def plate_label(cols):
    seq = []
    for c in cols:
        if c not in seq: seq.append(c)
    return " → ".join(f"{GID[c]} {LABEL[c]}" for c in seq)
def remap_file(path, plate_pals):
    """plate_pals: {plate_id: {lokaler_slot: farbe}} oder None -> aus plater_name lesen"""
    zin = zipfile.ZipFile(path); files = {n: zin.read(n) for n in zin.namelist()}; zin.close()
    ms = files["Metadata/model_settings.config"].decode()
    cg = files.get("Metadata/custom_gcode_per_layer.xml", b"").decode()
    plates = re.findall(r'<plate>.*?</plate>', ms, re.S)
    obj_ext = {}; info = []
    for pb in plates:
        pid = int(re.search(r'plater_id" value="(\d+)', pb).group(1))
        pname = re.search(r'plater_name" value="([^"]*)', pb).group(1)
        if plate_pals and pid in plate_pals: loc = plate_pals[pid]
        else:
            loc = {int(n): FROMLABEL[w] for n, w in re.findall(r'(\d+) ([^\s·:,()+/]+)', pname.split(":", 1)[-1]) if w in FROMLABEL}
        # Wechsel dieser Platte
        m = re.search(r'<plate>\s*<plate_info id="%d"/>(.*?)</plate>' % pid, cg, re.S)
        used = [loc[1]]
        if m:
            for e in re.findall(r'extruder="(\d+)"', m.group(1)): used.append(loc[int(e)])
        for oid in re.findall(r'object_id" value="(\d+)', pb): obj_ext[oid] = GID[loc[1]]
        head = pname.split(":", 1)[0] if ":" in pname else pname
        extra = re.search(r'(\([^)]*\))\s*$', pname)
        newname = f"{head}: {plate_label(used)}" + (f" {extra.group(1)}" if extra else "")
        ms = ms.replace(f'plater_name" value="{pname}"', f'plater_name" value="{newname}"', 1)
        info.append((pid, newname, loc, [GID[c] for c in used]))
        if m:
            def sub(mm, loc=loc):
                c = loc[int(mm.group(1))]
                return f'extruder="{GID[c]}" color="{HEX[c].upper()}"'
            newblk = re.sub(r'extruder="(\d+)" color="[^"]*"', sub, m.group(1))
            cg = cg.replace(m.group(0), m.group(0).replace(m.group(1), newblk), 1)
    def objsub(mm):
        oid = mm.group(1); body = mm.group(2)
        body = re.sub(r'(<metadata key="extruder" value=")\d+(")', lambda q: q.group(1) + str(obj_ext.get(oid, 1)) + q.group(2), body, count=1)
        return f'<object id="{oid}">{body}</object>'
    ms = re.sub(r'<object id="(\d+)">(.*?)</object>', objsub, ms, flags=re.S)
    files["Metadata/model_settings.config"] = ms.encode()
    if cg: files["Metadata/custom_gcode_per_layer.xml"] = cg.encode()
    files["Metadata/project_settings.config"] = json.dumps(ps21(), indent=4).encode()
    mm = files["3D/3dmodel.model"].decode()
    mm = re.sub(r'<metadata name="Application">[^<]*<', '<metadata name="Application">BambuStudio-02.09.01.70<', mm)
    files["3D/3dmodel.model"] = mm.encode()
    tmp = path + ".tmp"
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as z:
        for n, b in files.items(): z.writestr(n, b)
    os.replace(tmp, path)
    return info
