# ==========================================================
# FILE: scripts/generate_ibeam_model.py
# PURPOSE: Generate I-beam shell model with hollow rectangular flanges and flange stiffeners
# AUTHOR: AxSK & Dr. Sunday
# REVISED: Hollow flanges + shell-based stiffeners
# ==========================================================

import os
import sys
import json
import tempfile
from ansys.mapdl.core import launch_mapdl


def load_design_config(filename):
    with open(filename, 'r') as f:
        return json.load(f)


def create_hollow_flange(mapdl, origin, fw, fh, L, direction="top"):
    ox, oy = origin
    kp = lambda i, x, y, z: mapdl.k("", x, y, z)
    kps = []
    for dz in [0, L]:
        kps.extend([
            kp(1, ox, oy, dz),
            kp(2, ox + fw, oy, dz),
            kp(3, ox + fw, oy - fh, dz),
            kp(4, ox, oy - fh, dz)
        ])
    a1 = mapdl.a(kps[0], kps[1], kps[5], kps[4])
    a2 = mapdl.a(kps[1], kps[2], kps[6], kps[5])
    a3 = mapdl.a(kps[2], kps[3], kps[7], kps[6])
    a4 = mapdl.a(kps[3], kps[0], kps[4], kps[7])
    tag = "TOP_FLANGE" if direction == "top" else "BOT_FLANGE"
    mapdl.asel("NONE")
    for a in [a1, a2, a3, a4]:
        mapdl.asel("A", "AREA", "", a)
    mapdl.cm(tag, "AREA")
    mapdl.allsel()
    return tag


def create_web(mapdl, fw, tw, h, L):
    x1 = (fw - tw) / 2
    x2 = (fw + tw) / 2
    k1 = mapdl.k("", x1, 0, 0)
    k2 = mapdl.k("", x2, 0, 0)
    k3 = mapdl.k("", x2, h, 0)
    k4 = mapdl.k("", x1, h, 0)
    k5 = mapdl.k("", x1, 0, L)
    k6 = mapdl.k("", x2, 0, L)
    k7 = mapdl.k("", x2, h, L)
    k8 = mapdl.k("", x1, h, L)
    area = mapdl.a(k4, k3, k7, k8)
    mapdl.asel("S", "AREA", "", area)
    mapdl.cm("WEB", "AREA")
    mapdl.allsel()


def create_flange_stiffeners(mapdl, geo):
    if "stiffeners" not in geo or not geo["stiffeners"].get("enabled", False):
        print("🟡 Stiffeners disabled, skipping.")
        return
    sw = geo["stiffeners"]["width"]
    sl = geo["stiffeners"]["length"]
    fw = geo["flange_width"]
    L = geo["beam_length"]
    wh = geo["web_height"]
    fh = geo["flange_thickness"]
    top_y = wh
    for x in [fw * 0.25, fw * 0.75]:
        k1 = mapdl.k("", x, top_y, 0)
        k2 = mapdl.k("", x + sw, top_y, 0)
        k3 = mapdl.k("", x + sw, top_y, sl)
        k4 = mapdl.k("", x, top_y, sl)
        mapdl.a(k1, k2, k3, k4)
    for x in [fw * 0.25, fw * 0.75]:
        k1 = mapdl.k("", x, 0, L - sl)
        k2 = mapdl.k("", x + sw, 0, L - sl)
        k3 = mapdl.k("", x + sw, 0, L)
        k4 = mapdl.k("", x, 0, L)
        mapdl.a(k1, k2, k3, k4)
    mapdl.asel("S", "AREA")
    mapdl.cm("STIFFENERS", "AREA")
    mapdl.allsel()


def main():
    print("📐 Generating I-beam geometry with flange stiffeners...")
    filename = input("Enter I-beam config filename (e.g., design_ibeam.json): ").strip()
    try:
        config = load_design_config(filename)
        geo = config["geometry"]
        print(f"✅ Config loaded: {filename}")
    except Exception as e:
        print(f"❌ Failed to load config: {e}")
        sys.exit(1)
    run_dir = os.path.join(tempfile.gettempdir(), "ansys_build")
    os.makedirs(run_dir, exist_ok=True)
    mapdl = None
    try:
        mapdl = launch_mapdl(run_location=run_dir, override=True, additional_switches='-smp')
        print("✅ MAPDL session started.")
        mapdl.clear()
        mapdl.prep7()
        create_hollow_flange(mapdl, origin=(0, geo["web_height"]), fw=geo["flange_width"], fh=geo["flange_thickness"], L=geo["beam_length"], direction="top")
        create_hollow_flange(mapdl, origin=(0, geo["flange_thickness"]), fw=geo["flange_width"], fh=geo["flange_thickness"], L=geo["beam_length"], direction="bot")
        create_web(mapdl, fw=geo["flange_width"], tw=geo["web_thickness"], h=geo["web_height"], L=geo["beam_length"])
        create_flange_stiffeners(mapdl, geo)
        mapdl.cm("FULL_MODEL", "AREA")
        print("🔖 Component 'FULL_MODEL' created.")
        db_path = os.path.join(run_dir, "geometry_model.db")
        mapdl.save(db_path)
        print(f"💾 Geometry saved to: {db_path}")
        plot_path = os.path.join(run_dir, "geometry_preview.png")
        mapdl.aplot(savefig=plot_path, show_lines=True, show_bounds=True, cpos="iso")
        print(f"📸 Geometry plot saved to: {plot_path}")
    except Exception as e:
        print(f"❌ MAPDL error: {e}")
    finally:
        if mapdl:
            mapdl.finish()
            mapdl.exit()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n❌ Operation cancelled by user.")