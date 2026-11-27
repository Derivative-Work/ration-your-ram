"""The new box and its UPS, as depicted in S28 (user, Nov 27: "Also render S28. Show a depiction of the box next to the
band of probes, and use real power data from one of the runs").

From the user's video of the machine (footage/new_box_2026-10-15/20261015_185043.mp4) and the makers' product photos
they sent as reference (footage/reference_2026-11-27/, kept out of git and off screen):
  - the case: a black mid-tower with walnut trim round the front and along the glass side's top and rear edges, a
    ribbed mesh front and a tinted glass side; inside, a twin-tower air cooler with two beige-framed brown fans, RGB
    memory glowing beside it, the long black graphics card under them with its 12V-2x6 cable, a rear exhaust fan and
    the PSU shroud;
  - the UPS: a black tower with three round buttons on top and an LCD at the top of its face: the on-line plug icon,
    a five-step LOAD wedge, a battery gauge, and three seven-segment digits labelled LOAD ... W or IN ... V.
No maker's name, logo or model text appears on either (the brief keeps real names to the end card). Sizes are real
(metres); every number on the LCD comes from a run's ups.csv (scripts/ups_log.py), keyed per frame by the shot.
"""
import math

import bpy
import numpy as np
from mathutils import Vector

import ryr_kit as R
import ryr_band as B

K = R.K


def _mat(name, color, rough=0.5, metal=0.0, coat=0.0):
    return R.principled(name, color, rough, metal, coat=coat)


def _emit(name, color, strength):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs["Color"].default_value = R.lin(color)
    e.inputs["Strength"].default_value = strength
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(e.outputs[0], o.inputs[0])
    return m


def _glass(name, tint="#15181c", alpha=0.16, spec=0.35):
    m = R.principled(name, tint, 0.08, spec=spec)
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Alpha"].default_value = alpha
    return m


def _fins(name):
    """Aluminium fin stack: horizontal plates, drawn as bright bands with dark gaps (a wave texture along Z)."""
    m = R.principled(name, "#9da2a8", 0.40, 0.6)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    w = nt.nodes.new("ShaderNodeTexWave")
    w.wave_type = "BANDS"
    w.bands_direction = "Z"
    w.inputs["Scale"].default_value = 30.0      # 60 shimmered as the camera moved
    nt.links.new(tc.outputs["Object"], w.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = R.lin("#5f6368")
    ramp.color_ramp.elements[1].color = R.lin("#a9aeb4")
    ramp.color_ramp.elements[0].position = 0.30
    ramp.color_ramp.elements[1].position = 0.70
    nt.links.new(w.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    return m


def _pcb(name):
    """A dark board with faint traces: a fine brick pattern, low contrast."""
    m = R.principled(name, "#26292d", 0.5, 0.1)
    nt = m.node_tree
    tc = nt.nodes.new("ShaderNodeTexCoord")
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.inputs["Scale"].default_value = 160.0
    br.inputs["Color1"].default_value = R.lin("#24272b")
    br.inputs["Color2"].default_value = R.lin("#2a2e33")
    br.inputs["Mortar"].default_value = R.lin("#3c444c")
    br.inputs["Mortar Size"].default_value = 0.004
    nt.links.new(tc.outputs["Object"], br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], nt.nodes["Principled BSDF"].inputs["Base Color"])
    return m


def _grooved(name, light, dark):
    """Heatsink metal: gunmetal with machined grooves (bands along Z)."""
    m = R.principled(name, light, 0.35, 0.8)
    nt = m.node_tree
    tc = nt.nodes.new("ShaderNodeTexCoord")
    w = nt.nodes.new("ShaderNodeTexWave")
    w.wave_type = "BANDS"
    w.bands_direction = "Z"
    w.inputs["Scale"].default_value = 70.0
    nt.links.new(tc.outputs["Object"], w.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = R.lin(dark)
    ramp.color_ramp.elements[1].color = R.lin(light)
    nt.links.new(w.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], nt.nodes["Principled BSDF"].inputs["Base Color"])
    return m


def _perf(name, face="#141414", hole="#030303", rough=0.7):
    """A perforated panel: a fine grid of dark holes (brick texture, the mortar as the metal)."""
    m = R.principled(name, face, rough, 0.3)
    nt = m.node_tree
    tc = nt.nodes.new("ShaderNodeTexCoord")
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.inputs["Scale"].default_value = 110.0
    br.inputs["Color1"].default_value = R.lin(hole)
    br.inputs["Color2"].default_value = R.lin(hole)
    br.inputs["Mortar"].default_value = R.lin(face)
    br.inputs["Mortar Size"].default_value = 0.03
    nt.links.new(tc.outputs["Object"], br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], nt.nodes["Principled BSDF"].inputs["Base Color"])
    return m


def fan(name, size, parent, loc, axis="Y", frame_col="#d8c8a8", blade_col="#7b5a45", hub_col="#6a4c3a", blades=7):
    """A square case fan: frame with a round throat, a hub and swept blades on a rotor empty that spins about the
    fan's axis (local Y). Returns (frame object, rotor empty)."""
    root = R.empty(f"{name}", loc, parent)
    if axis == "X":
        root.rotation_euler = (0, 0, math.pi / 2)
    elif axis == "Z":
        root.rotation_euler = (math.pi / 2, 0, 0)
    fm = _mat(f"{name}.frame", frame_col, 0.6)
    d = size * 0.18
    # the frame: a square plate round a circular throat, as thick as the fan
    N, ri = 64, size * 0.47
    ring = []
    for i in range(N):
        a = 2 * math.pi * i / N
        c, sn = math.cos(a), math.sin(a)
        k = (size / 2) / max(abs(c), abs(sn))
        ring.append(((ri * c, ri * sn), (k * c, k * sn)))
    verts = []
    for yy in (-d / 2, d / 2):
        for (ix, iz), (ox, oz) in ring:
            verts += [(ix, yy, iz), (ox, yy, oz)]
    faces = []
    for i in range(N):
        j = (i + 1) % N
        a0, a1, b0, b1 = 2 * i, 2 * i + 1, 2 * j, 2 * j + 1          # front (y = -d/2): inner, outer
        c0, c1, e0, e1 = a0 + 2 * N, a1 + 2 * N, b0 + 2 * N, b1 + 2 * N
        faces += [(a0, b0, b1, a1), (c0, c1, e1, e0), (a0, c0, e0, b0), (a1, b1, e1, c1)]
    fr = R.mesh(f"{name}.frame", verts, faces, fm, parent=root)
    for p in fr.data.polygons:
        p.use_smooth = False
    rotor = R.empty(f"{name}.rotor", (0, 0, 0), root)
    hub = B.cyl(f"{name}.hub", size * 0.17, d * 0.8, (0, 0, 0), _mat(f"{name}.hubm", hub_col, 0.5), rotor,
                rot=(math.pi / 2, 0, 0), verts=32)
    bm = _mat(f"{name}.blade", blade_col, 0.55)
    for i in range(blades):
        a = 2 * math.pi * i / blades
        bl = R.box(f"{name}.blade{i}", (size * 0.30, d * 0.10, size * 0.15), (0, 0, 0), bm, rotor)
        bl.location = (math.cos(a) * size * 0.30, 0, math.sin(a) * size * 0.30)
        bl.rotation_euler = (0, -a, 0)
        bl.rotation_euler.rotate_axis("X", 0.45)
    return root, rotor


def spin(rotor, omega, axis=1):
    """Key a rotor's angle from a per-frame speed (revolutions per frame), integrated."""
    ang = np.cumsum(np.asarray(omega) * 2 * math.pi)
    B.key_array(rotor, "rotation_euler", ang, index=axis)


# ---------------------------------------------------------------- the case

def pc_case(name, loc, rot_z):
    """The new box: 0.48 m tall, 0.235 m wide, 0.47 m deep. Local: front to -Y, glass side to -X, floor at z 0.
    Returns its parts for the shot to animate: fans (rotors), the RGB bars' material, the glow light."""
    H, W, D = 0.480, 0.235, 0.470
    root = R.empty(name, loc, rot=(0, 0, rot_z))
    black = _mat(f"{name}.black", "#141414", 0.45, 0.6)
    satin = _mat(f"{name}.satin", "#1b1b1c", 0.6, 0.3)
    walnut = R.wood(f"{name}.walnut", "#7a4a2b", "#4a2a16", 14.0, 0.45, 0.3)
    wt = 0.016
    # shell: right side, back, top, bottom
    # (no two surfaces share a plane: user, Nov 27, "some z-fighting/flicker inside the case")
    R.box(f"{name}.right", (0.004, D - 0.004, H), (W / 2 - 0.002, -0.002, H / 2), black, root)
    R.box(f"{name}.back", (W, 0.004, H), (0, D / 2 - 0.002, H / 2), black, root)
    R.box(f"{name}.top", (W, D, 0.004), (0, 0, H - 0.0025), satin, root)
    R.box(f"{name}.bottom", (W, D, 0.004), (0, 0, 0.012), black, root)
    for sx in (-1, 1):
        for sy in (-1, 1):
            B.cyl(f"{name}.foot{sx}{sy}", 0.012, 0.010, (sx * (W / 2 - 0.03), sy * (D / 2 - 0.05), 0.005), black, root)
    # front: ribbed mesh inside a walnut frame
    R.box(f"{name}.mesh", (W - 2 * wt, 0.004, H - 2 * wt), (0, -D / 2 + 0.006, H / 2), _mat(f"{name}.dark", "#090909", 0.8), root)
    ribs = 13
    for i in range(ribs):
        x = -W / 2 + wt + (W - 2 * wt) * (i + 0.5) / ribs
        R.box(f"{name}.rib{i}", (0.006, 0.006, H - 2 * wt - 0.01), (x, -D / 2 + 0.002, H / 2), satin, root, bevel=0.001)
    for sx in (-1, 1):
        R.box(f"{name}.wood_v{sx}", (wt, 0.022, H), (sx * (W / 2 - wt / 2), -D / 2 + 0.008, H / 2), walnut, root, bevel=0.002)
    for sz, z in ((1, H - wt / 2), (-1, wt / 2 + 0.010)):
        R.box(f"{name}.wood_h{sz}", (W - 2 * wt, 0.021, wt), (0, -D / 2 + 0.0085, z), walnut, root, bevel=0.002)
    # glass side (-X), framed in walnut along its top and rear edges, black bezel below
    R.box(f"{name}.glass", (0.004, D - 0.03, H - 0.04), (-W / 2 + 0.002, 0.005, H / 2 + 0.004), _glass(f"{name}.glass"), root)
    R.box(f"{name}.wood_top", (0.014, D - 0.019, wt), (-W / 2 + 0.003, 0.0095, H - wt / 2), walnut, root, bevel=0.002)
    R.box(f"{name}.wood_rear", (0.014, 0.016, H - wt), (-W / 2 + 0.003, D / 2 - 0.008, (H - wt) / 2), walnut, root, bevel=0.002)
    R.box(f"{name}.bezel", (0.006, D, 0.024), (-W / 2 + 0.003, 0, 0.024), black, root)

    # inside, on the motherboard tray (the right wall): an ATX board, 244 mm front to back and 305 mm tall, its rear
    # I/O at the back top. P(u, v, h): u from the board's back edge forward, v from its top edge down, h out of the
    # board toward the glass.
    xc, yb, zt = W / 2 - 0.0135, D / 2 - 0.022, H - 0.028

    def P(u, v, h=0.0):
        return (xc - h, yb - u, zt - v)

    def part(nm, u0, u1, v0, v1, h, mat, h0=0.0, bevel=0.0):
        return R.box(f"{name}.{nm}", (h, u1 - u0, v1 - v0), P((u0 + u1) / 2, (v0 + v1) / 2, h0 + h / 2), mat, root, bevel=bevel)

    pcb = _pcb(f"{name}.pcb")
    gun = _grooved(f"{name}.gun", "#3a3d42", "#202226")
    plastic = _mat(f"{name}.plastic", "#0d0d0e", 0.5)
    steel = _mat(f"{name}.steel", "#b9bdc2", 0.3, 1.0)
    rubber = _mat(f"{name}.rubber", "#090909", 0.9)
    part("pcb", 0.0, 0.244, 0.0, 0.305, 0.0016, pcb, h0=-0.0016)
    part("io", 0.0, 0.042, 0.012, 0.165, 0.030, gun, bevel=0.003)                    # I/O shroud
    part("io.line", 0.030, 0.034, 0.020, 0.150, 0.0008, steel, h0=0.030)
    part("vrm", 0.042, 0.140, 0.008, 0.034, 0.022, gun, bevel=0.002)                  # VRM heatsink over the socket
    part("eps", 0.012, 0.030, 0.002, 0.010, 0.012, plastic)                           # 8-pin CPU power
    B.tube(f"{name}.eps.cable", [P(0.021, 0.006, 0.012), P(0.021, -0.004, 0.016), P(0.024, -0.020, 0.004)], 0.0035,
           _mat(f"{name}.sleeve", "#141414", 0.85), root)
    for i in range(10):                                                              # capacitors beside the VRM
        c = B.cyl(f"{name}.cap{i}", 0.0022, 0.006, P(0.050 + i * 0.009, 0.041, 0.003), _mat(f"{name}.capm", "#26282b", 0.3, 0.7),
                  root, rot=(0, math.pi / 2, 0), verts=12)
    part("socket", 0.055, 0.110, 0.055, 0.110, 0.004, _mat(f"{name}.sock", "#2c2e31", 0.5, 0.4))
    # four DIMM slots in front of the socket, sticks in the second and fourth (as boards are filled for two sticks)
    rgb = bpy.data.materials.new(f"{name}.rgb")
    rgb.use_nodes = True
    nt = rgb.node_tree
    nt.nodes.clear()
    hsv = nt.nodes.new("ShaderNodeCombineColor")
    hsv.mode = "HSV"
    hsv.inputs[1].default_value = 0.75
    hsv.inputs[2].default_value = 1.0
    em = nt.nodes.new("ShaderNodeEmission")
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(hsv.outputs[0], em.inputs["Color"])
    nt.links.new(em.outputs[0], out.inputs[0])
    sm = _mat(f"{name}.ramm", "#111214", 0.4, 0.6)
    slotm = (_mat(f"{name}.slotg", "#4a4c50", 0.5), plastic)
    for k, u in enumerate((0.163, 0.171, 0.179, 0.187)):
        part(f"dimm{k}", u - 0.003, u + 0.003, 0.018, 0.158, 0.008, slotm[k % 2])
        for v in (0.016, 0.160):
            part(f"dimm{k}.latch{v}", u - 0.0035, u + 0.0035, v - 0.003, v + 0.003, 0.011, slotm[k % 2])
        if k in (1, 3):
            part(f"ram{k}", u - 0.0034, u + 0.0034, 0.021, 0.155, 0.044, sm, h0=0.006, bevel=0.0008)
            part(f"ramled{k}", u - 0.0035, u + 0.0035, 0.023, 0.153, 0.006, rgb, h0=0.050)
    part("atx", 0.230, 0.243, 0.115, 0.175, 0.012, plastic)                           # 24-pin
    B.tube(f"{name}.atx.cable", [P(0.236, 0.145, 0.012), P(0.252, 0.145, 0.020), P(0.266, 0.150, 0.010),
                                  P(0.268, 0.160, -0.002)], 0.0055, _mat(f"{name}.sleeve2", "#141414", 0.85), root)
    for k, v in enumerate((0.07, 0.15, 0.24)):                                       # tray grommets
        R.box(f"{name}.grommet{k}", (0.003, 0.016, 0.070), P(0.268, v, -0.006), rubber, root, bevel=0.002)
    for k, v in enumerate((0.200, 0.212, 0.224, 0.236)):                              # SATA ports
        part(f"sata{k}", 0.232, 0.243, v, v + 0.007, 0.008, plastic)
    for k, (v, steel_) in enumerate(((0.175, True), (0.236, False), (0.277, True))):  # expansion slots
        part(f"pcie{k}", 0.035, 0.124, v - 0.0038, v + 0.0038, 0.011, steel if steel_ else plastic)
    part("m2", 0.040, 0.120, 0.250, 0.266, 0.004, gun)
    part("chipset", 0.165, 0.225, 0.245, 0.290, 0.010, gun, bevel=0.002)
    part("chipset.line", 0.168, 0.222, 0.266, 0.268, 0.0008, steel, h0=0.010)
    for k in range(6):                                                                # headers along the bottom edge
        part(f"hdr{k}", 0.020 + k * 0.034, 0.034 + k * 0.034, 0.293, 0.300, 0.007, plastic)
    # the PSU shroud, perforated on top
    R.box(f"{name}.shroud", (W - 0.01, D - 0.01, 0.095), (0, 0, 0.062), _perf(f"{name}.shroudm"), root)
    # slot covers on the back wall, the card's bracket over the first four
    for k in range(7):
        z = zt - 0.175 - k * 0.0203
        m = steel if k < 4 else black
        R.box(f"{name}.slotcover{k}", (0.112, 0.002, 0.016), (xc - 0.065, D / 2 - 0.005, z), m, root)
    # graphics card in the first slot: long black shroud, fins and a white light strip on its glass side, the backplate
    # on top with its 12V-2x6 cable, three fans underneath
    gpu = R.empty(f"{name}.gpu", (xc - 0.072, yb - 0.010 - 0.335 / 2 + 0.010, zt - 0.175 - 0.036 - 0.004), root)
    gm = _mat(f"{name}.gpum", "#121314", 0.4, 0.5)
    R.box(f"{name}.gpu.body", (0.140, 0.335, 0.064), (0, 0, -0.004), gm, gpu, bevel=0.004)
    R.box(f"{name}.gpu.plate", (0.140, 0.335, 0.004), (0, 0, 0.030), _perf(f"{name}.gpu.platem", "#2a2b2d", "#111111", 0.7), gpu)
    R.box(f"{name}.gpu.fins", (0.004, 0.284, 0.040), (-0.071, 0.0, -0.008), _fins(f"{name}.gpu.finm"), gpu)
    for k, y in enumerate((-0.15, 0.15)):
        R.box(f"{name}.gpu.cap{k}", (0.006, 0.012, 0.064), (-0.069, y, -0.004), _mat(f"{name}.gpu.capm", "#26272a", 0.4, 0.6), gpu)
    R.box(f"{name}.gpu.strip", (0.003, 0.240, 0.004), (-0.072, 0.0, 0.020), _emit(f"{name}.gpu.led", "#e8eef8", 3.0), gpu)
    R.box(f"{name}.gpu.plug", (0.014, 0.020, 0.008), (-0.035, -0.06, 0.035), plastic, gpu)
    gpu_fans = []
    for i, y in enumerate((-0.105, 0.0, 0.105)):
        _, rot = fan(f"{name}.gpu.fan{i}", 0.095, gpu, (0, y, -0.040), axis="Z", frame_col="#151515",
                     blade_col="#1e1e1f", hub_col="#2a2a2a", blades=9)
        gpu_fans.append(rot)
    B.tube(f"{name}.cable", [(-0.035, -0.06, 0.038), (-0.035, -0.09, 0.070), (-0.010, -0.13, 0.060), (0.03, -0.16, 0.030),
                             (0.06, -0.17, -0.02)], 0.006, _mat(f"{name}.cablem", "#0c0c0c", 0.8), gpu)
    # the twin-tower cooler on the socket: a nickel base, heat pipes up into two fin stacks held clear of the I/O
    # shroud and memory, and two beige-framed brown fans
    cool = R.empty(f"{name}.cooler", P(0.080, 0.085, 0.095), root)
    R.box(f"{name}.cooler.base", (0.012, 0.040, 0.040), (0.089, 0.0, 0.0), _mat(f"{name}.nickel", "#c9ccd0", 0.25, 1.0), cool)
    fins = _fins(f"{name}.finm")
    pipe = _mat(f"{name}.pipem", "#cfd2d6", 0.25, 1.0)
    for k, y in enumerate((-0.030, 0.045)):
        R.box(f"{name}.tower{k}", (0.120, 0.045, 0.150), (0, y, 0), fins, cool)
        for j in range(4):
            yy = y - 0.012 + j * 0.008
            B.tube(f"{name}.pipe{k}{j}", [(0.085, yy * 0.4, 0.0), (0.070, yy, -0.02), (0.068, yy, 0.081), (-0.05, yy, 0.081)],
                   0.003, pipe, cool)
    cpu_fans = []
    for k, y in enumerate((-0.068, 0.006)):
        _, rot = fan(f"{name}.cfan{k}", 0.140, cool, (0.0, y, -0.004))
        cpu_fans.append(rot)
    # the rear exhaust, and two intakes behind the front mesh
    _, rear = fan(f"{name}.rear", 0.120, root, (-0.005, D / 2 - 0.020, 0.365), frame_col="#151515",
                  blade_col="#1c1c1d", hub_col="#222222")
    intakes = []
    for k, z in enumerate((0.20, 0.355)):
        _, rot = fan(f"{name}.intake{k}", 0.140, root, (0.0, -D / 2 + 0.028, z), frame_col="#151515",
                     blade_col="#1c1c1d", hub_col="#222222")
        intakes.append(rot)
    # the glass's printed black border
    for k, (dy, dz, sy, sz) in enumerate(((0, (H - 0.04) / 2 - 0.006, D - 0.03, 0.012), (0, -(H - 0.04) / 2 + 0.006, D - 0.03, 0.012),
                                          ((D - 0.03) / 2 - 0.006, 0, 0.012, H - 0.04), (-(D - 0.03) / 2 + 0.006, 0, 0.012, H - 0.04))):
        R.box(f"{name}.print{k}", (0.0008, sy, sz), (-W / 2 + 0.006, 0.005 + dy, H / 2 + 0.004 + dz), black, root)
    glow = bpy.data.lights.new(f"{name}.glow", "POINT")
    glow.shadow_soft_size = 0.05
    gl = bpy.data.objects.new(f"{name}.glow", glow)
    R.link(gl)
    gl.parent = root
    gl.location = P(0.175, 0.09, 0.070)
    # a soft light inside the glass, on the board, so its parts read (the shot keys it with the power)
    inner = bpy.data.lights.new(f"{name}.inner", "AREA")
    inner.shape, inner.size, inner.size_y = "RECTANGLE", 0.30, 0.20
    inner.color = R.lin("#dfe6ff")[:3]
    il = bpy.data.objects.new(f"{name}.inner", inner)
    R.link(il)
    il.parent = root
    il.location = (-W / 2 + 0.012, 0.03, 0.30)
    il.rotation_euler = (0, -math.pi / 2, 0)
    return {"root": root, "fans": cpu_fans + [rear] + intakes, "gpu_fans": gpu_fans, "rgb": (hsv, em), "glow": glow,
            "inner": inner}


# ---------------------------------------------------------------- the UPS and its LCD

SEG = {"a": ((0, 1), (1, 1)), "b": ((1, 1), (1, 0.5)), "c": ((1, 0.5), (1, 0)), "d": ((0, 0), (1, 0)),
       "e": ((0, 0.5), (0, 0)), "f": ((0, 1), (0, 0.5)), "g": ((0, 0.5), (1, 0.5))}
DIGITS = {0: "abcdef", 1: "bc", 2: "abged", 3: "abgcd", 4: "fgbc", 5: "afgcd", 6: "afgedc", 7: "abc", 8: "abcdefg",
          9: "abcdfg"}


def _quad(name, x0, z0, x1, z1, mat, parent, y=0.0):
    return R.mesh(name, [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], [(0, 1, 2, 3)], mat, parent=parent)


def _segment(name, p0, p1, t, mat, parent, y):
    """A seven-segment bar from p0 to p1 (x, z), pointed at both ends."""
    a, b = Vector((p0[0], 0, p0[1])), Vector((p1[0], 0, p1[1]))
    d = (b - a).normalized()
    nrm = Vector((-d.z, 0, d.x)) * (t / 2)
    a2, b2 = a + d * (t * 0.7), b - d * (t * 0.7)
    v = [a + d * (t * 0.15), a2 + nrm, b2 + nrm, b - d * (t * 0.15), b2 - nrm, a2 - nrm]
    return R.mesh(name, [(p.x, y, p.z) for p in v], [(0, 1, 2, 3, 4, 5)], mat, parent=parent)


def _text(name, body, size, loc, mat, parent, align="LEFT"):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = body
    cu.size = size
    cu.align_x = align
    o = bpy.data.objects.new(name, cu)
    R.link(o)
    o.data.materials.append(mat)
    o.parent = parent
    o.location = loc
    o.rotation_euler = (math.pi / 2, 0, 0)
    return o


def ups(name, loc, rot_z):
    """The UPS: 0.100 m wide, 0.257 m tall, 0.375 m deep; front to -Y. Returns the LCD's switchable parts."""
    W, H, D = 0.100, 0.257, 0.375
    root = R.empty(name, loc, rot=(0, 0, rot_z))
    gloss = _mat(f"{name}.gloss", "#121212", 0.18, 0.0, coat=0.8)
    matte = _mat(f"{name}.matte", "#191919", 0.6)
    R.box(f"{name}.body", (W, D, H), (0, 0, H / 2), matte, root, bevel=0.006)
    R.box(f"{name}.face", (W * 0.62, 0.006, H - 0.02), (0, -D / 2 - 0.002, H / 2), gloss, root, bevel=0.002)
    R.box(f"{name}.top", (W - 0.01, 0.10, 0.004), (0, -D / 2 + 0.06, H + 0.001), gloss, root)
    for i, x in enumerate((-0.022, 0.0, 0.022)):
        B.cyl(f"{name}.button{i}", 0.0075, 0.006, (x, -D / 2 + 0.018, H + 0.002), _mat(f"{name}.btn", "#222222", 0.35, coat=0.5), root)
    for i in range(16):        # the vent along the side, as on the real one
        R.box(f"{name}.vent{i}", (0.002, 0.006, 0.050), (-W / 2 - 0.0005, D / 2 - 0.05 - i * 0.011, 0.045), _mat(f"{name}.ventm", "#0a0a0a", 0.9), root)
    # the LCD, at the top of the face. It departs from the real one in one way (user, Nov 27: "deviate from the UPS'
    # actual display and put the voltage below the power"): a second line under the load shows the input voltage at
    # the same moment, and the screen is taller to hold it. The real display shows one or the other.
    lcd = R.empty(f"{name}.lcd", (0, -D / 2 - 0.0055, H - 0.052), root)
    LW, z_top, z_bot = 0.050, 0.036, -0.054
    _quad(f"{name}.lcd.bg", -LW / 2, z_bot, LW / 2, z_top, _emit(f"{name}.lcd.bgm", "#070b12", 0.6), lcd, y=0.0)
    R.box(f"{name}.lcd.cover", (LW + 0.004, 0.0015, z_top - z_bot + 0.004), (0, -0.0025, (z_top + z_bot) / 2),
          _glass(f"{name}.lcd.glass", "#0b0f14", 0.12), lcd)
    lit = _emit(f"{name}.lcd.lit", "#d6eaff", 7.0)
    ghost = _emit(f"{name}.lcd.ghost", "#1b2a3a", 0.5)
    y = -0.0007           # the lit layer; the ghosts at half that, the cover glass 1 mm in front
    # the plug icon and ON LINE
    _quad(f"{name}.plug", -0.021, 0.022, -0.014, 0.028, lit, lcd, y)
    for k, z in enumerate((0.0235, 0.0265)):
        _quad(f"{name}.prong{k}", -0.014, z - 0.0005, -0.0105, z + 0.0005, lit, lcd, y)
    _quad(f"{name}.cord", -0.0245, 0.0245, -0.021, 0.0255, lit, lcd, y)
    _text(f"{name}.online", "ON LINE", 0.0034, (-0.0175, y, 0.0165), lit, lcd, "CENTER")
    # LOAD wedge: five steps, taller to the right; battery: five equal cells
    load_bars = []
    for i in range(5):
        x0 = -0.004 + i * 0.0050
        _quad(f"{name}.loadg{i}", x0, 0.022, x0 + 0.0044, 0.0235 + i * 0.0012, ghost, lcd, y * 0.5)
        load_bars.append(_quad(f"{name}.load{i}", x0, 0.022, x0 + 0.0044, 0.0235 + i * 0.0012, lit, lcd, y))
    _text(f"{name}.loadlabel", "LOAD", 0.0030, (-0.004, y, 0.0172), lit, lcd)
    for i in range(5):
        x0 = -0.004 + i * 0.0048
        _quad(f"{name}.bat{i}", x0, 0.0085, x0 + 0.0042, 0.0135, lit, lcd, y)
    _quad(f"{name}.batnub", 0.0203, 0.0100, 0.0218, 0.0120, lit, lcd, y)
    _quad(f"{name}.rule", -0.023, 0.0045, 0.023, 0.0052, lit, lcd, y)
    _quad(f"{name}.spk", -0.021, -0.0035, -0.0185, -0.0005, lit, lcd, y)
    R.mesh(f"{name}.spkcone", [(-0.0185, y, -0.0035), (-0.0155, y, -0.0055), (-0.0155, y, 0.0015), (-0.0185, y, -0.0005)],
           [(0, 1, 2, 3)], lit, parent=lcd)
    # the load, LOAD ... W: three digits 11.8 mm apart, each 7.2 mm wide, about 3 mm between them (user, Nov 27: "the
    # digits are blending together"; they were 0.2 mm apart)
    _text(f"{name}.mode_load", "LOAD", 0.0029, (-0.0232, y, -0.0205), lit, lcd)
    _text(f"{name}.unit_w", "W", 0.0036, (0.0196, y, -0.0285), lit, lcd)
    watts = _digit_row(f"{name}.d", (-0.0150, -0.0032, 0.0086), -0.0285, 0.0072, 0.0185, 0.0015, 0.0015, lit, ghost, lcd, y)
    # the voltage below it, IN ... V, smaller, its right end under the load's
    _text(f"{name}.mode_in", "IN", 0.0030, (-0.0232, y, -0.0445), lit, lcd)
    _text(f"{name}.unit_v", "V", 0.0030, (0.0196, y, -0.0475), lit, lcd)
    volts = _digit_row(f"{name}.v", (-0.0051, 0.0031, 0.0113), -0.0475, 0.0050, 0.0125, 0.0011, 0.0010, lit, ghost, lcd, y)
    return {"root": root, "lcd": lcd, "watts": watts, "volts": volts, "load_bars": load_bars}


def _digit_row(prefix, xs, z0, dw, dh, t, sl, lit, ghost, parent, y):
    """Three seven-segment digits from x positions xs, baseline z0: each segment a lit bar over a faint ghost."""
    row = []
    for k, x0 in enumerate(xs):
        segs = {}
        for s, (p0, p1) in SEG.items():
            q0 = (x0 + p0[0] * dw + p0[1] * sl, z0 + p0[1] * dh)      # sl: the top leans right
            q1 = (x0 + p1[0] * dw + p1[1] * sl, z0 + p1[1] * dh)
            _segment(f"{prefix}{k}{s}.ghost", q0, q1, t, ghost, parent, y * 0.5)
            segs[s] = _segment(f"{prefix}{k}{s}", q0, q1, t, lit, parent, y)
        row.append(segs)
    return row


def key_lcd(u, readings):
    """readings[f] = (watts, volts, load_pct): key what the LCD shows on each frame (hide_render, held)."""
    def keyvis(o, vis):
        last = None
        for f, v in enumerate(vis):
            if v != last:
                o.hide_render = not v
                o.keyframe_insert("hide_render", frame=f)
                last = v
        o.hide_viewport = False

    def key_row(row, values):
        for k in range(3):
            for s, o in row[k].items():
                vis = []
                for v in values:
                    ch = f"{int(round(v)):>3d}"[k]
                    vis.append(ch != " " and s in DIGITS[int(ch)])
                keyvis(o, vis)
    for i, o in enumerate(u["load_bars"]):
        keyvis(o, [r[2] is not None and r[2] > 0 and i < max(1, math.ceil(r[2] / 20 - 1e-9)) for r in readings])
    key_row(u["watts"], [r[0] for r in readings])
    key_row(u["volts"], [r[1] for r in readings])
    return len(readings)


# ---------------------------------------------------------------- the memory's RGB: the default rainbow cycle

RGB_CYCLE_S = 4.0     # one trip round the colour wheel. The user, Nov 27: "the RAM RGB cycles through all of the colors (I
                      # never figured out how to turn it off or change it from the default...)". Their video's 9 s of the
                      # glow stays blue-violet, so the real cycle is slower; 4 s lets it read in shots of 2-4 s.


def rgb_hues(n, t0, fps=24, cycle_s=RGB_CYCLE_S):
    """The memory's hue (0-1) on each of n frames of a shot starting at song time t0: one clock for the whole song, so
    the colour carries on from shot to shot."""
    return [((t0 + f / fps) / cycle_s) % 1.0 for f in range(n)]


def hue_rgb(h, s=0.75, v=1.0):
    import colorsys
    return colorsys.hsv_to_rgb(h, s, v)


def key_rgb(box, hues, strength, glow_w):
    """Key the memory's light bars round the wheel, and the case's glow light with them."""
    hsv, em = box["rgb"]
    nt = hsv.id_data
    B.key_array(nt, f'nodes["{hsv.name}"].inputs[0].default_value', hues)
    B.key_array(nt, f'nodes["{em.name}"].inputs[1].default_value', strength)
    g = box["glow"]
    for f, h in enumerate(hues):
        g.color = hue_rgb(h)
        g.keyframe_insert("color", frame=f)
    B.key_array(g, "energy", glow_w)
