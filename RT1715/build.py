#!/usr/bin/env python3
"""Build the extracted DOS sequence using JWasm and Open Watcom's wlink.

Without --project, the original effects are reused from checked-in binaries.
With --project, host tools convert SCAD/images/text and rebuild DOS credits.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


def expand(path):
    """Flatten DOS includes, resolving their case on case-sensitive hosts too."""
    source = path.read_text(encoding="cp437")

    def include(match):
        child = path.parent
        for part in match[1].replace("\\", "/").split("/"):
            if part == "..":
                child = child.parent
            else:
                child = next(p for p in child.iterdir() if p.name.upper() == part.upper())
        return expand(child)

    return re.sub(r"^\s*include\s+([^\s;]+).*$", include, source, flags=re.M | re.I)


def masm_source(custom=False, robotron=False):
    """Translate the few TASM dialect differences without changing algorithms."""
    source = expand(ROOT / "MAIN/U2.ASM")
    source = re.sub(r"^\s*LOCALS\s*$", "", source, flags=re.M | re.I)
    if robotron:
        source=source.replace('partexecute PROC NEAR',
            expand(HERE/'PMEXEC.INC')+'\npartexecute PROC NEAR')
        # Service 11: an atomic music-position/retrace snapshot for a DPMI
        # client. No real-mode callback ever points into protected-mode code.
        source=source.replace('service9 LABEL WORD',
            '        dw OFFSET rt_snapshot_11\nservice9 LABEL WORD')
        source=source.replace('dis_oldint dd   ?',"""rt_pm_ticks dw 0
rt_snapshot_11 PROC NEAR
        pushf
        cli
        push es
        mov es,cs:stmikseg
        mov ax,es:_np_ord
        shl ax,6
        or ax,es:_np_row
        mov dx,cs:rt_pm_ticks
        mov cx,1715h
        pop es
        popf
        ret
rt_snapshot_11 ENDP

dis_oldint dd   ?""")
        source=source.replace('inc\tcs:copperframecount',
                              'inc cs:rt_pm_ticks\n\tinc\tcs:copperframecount')
    source = source.replace("@@fjmp:\tdb", "@@fjmp LABEL BYTE\n\tdb")
    # Stray non-ASCII characters before STI in the released COPPER.ASM.
    source = source.replace("åå\tsti", "\tsti")
    source = source.replace("call\tcs:[si]", "call\tword ptr cs:[si]")
    # TASM allows global entry labels inside PROCs. Preserve those while
    # explicitly scoping @@ labels (JWasm otherwise hides the entry labels).
    lines = ["OPTION NOSCOPED", "RT1715=1"]
    if robotron:
        lines.append("RT_ROBOTRON=1")
    if custom:
        lines.append("RT_CUSTOM_CREDITS=1")
    scope = "global"
    for line in source.splitlines():
        proc = re.match(r"(\w+)\s+PROC\b", line, re.I)
        if proc:
            scope = proc[1]
        line = re.sub(r"@@(\w+)", lambda m: "local_" + scope + "_" + m[1], line)
        lines.append(line)
        if re.match(r"\w+\s+ENDP\b", line, re.I):
            scope = "global"
    return "\n".join(lines) + "\n"


def watcom_host_directory():
    hosts = {("Linux", "x86_64"): "binl64", ("Linux", "i686"): "binl",
             ("Darwin", "arm64"): "armo64", ("Darwin", "x86_64"): "bino64"}
    host = hosts.get((platform.system(), platform.machine()))
    if host is None:
        raise SystemExit("Unsupported Open Watcom build host")
    return host


def tool(value):
    found = shutil.which(value)
    # Reuse the native toolchain in a sibling msdos checkout when available.
    host = {("Darwin", "arm64"): "macos-arm64",
            ("Linux", "x86_64"): "linux-x64"}.get((platform.system(), platform.machine()))
    if not found and host and value in ("jwasm", "wlink", "wcc"):
        base = ROOT.parent / "msdos"
        candidate = (base / "jwasm" / host / value if value == "jwasm"
                     else base / "watcom/bin" / host / value)
        if candidate.is_file() and os.access(candidate, os.X_OK):
            found = str(candidate)
    if not found:
        raise SystemExit(f"Tool not found: {value}. Select its path with the corresponding build option.")
    return str(Path(found).resolve())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jwasm", default=os.environ.get("JWASM", "jwasm"))
    parser.add_argument("--wlink", default=os.environ.get("WLINK", "wlink"))
    parser.add_argument("--project", type=Path, help="OpenSCAD/image/ASCII asset manifest")
    parser.add_argument("--openscad", default=os.environ.get("OPENSCAD", "openscad"))
    parser.add_argument("--wcc", default=os.environ.get("WCC", "wcc"))
    parser.add_argument("--watcom-root", type=Path, default=os.environ.get("WATCOM"),
                        help="Watcom installation with h/ and lib286/dos/")
    parser.add_argument("--renderer",choices=("protected","real"),default="protected",
                        help="Robotron renderer: flat 32-bit DOS or legacy real mode")
    parser.add_argument("--watcom32-root",type=Path,default=os.environ.get("WATCOM32"),
                        help="Native Open Watcom distribution with wcc386 and lib386")
    parser.add_argument("--robotron", type=Path, nargs="?",
                        const=ROOT.parent/"3d-models/models/robotron-1715m",
                        help="Build Robotron fly-through from canonical model exports")
    parser.add_argument("--presentation",type=Path,help="Robotron presentation manifest (sources, motion, materials and cards)")
    parser.add_argument("--review",action="store_true",help="After building, run headlessly and generate the review reel")
    args = parser.parse_args()
    if args.presentation and not args.robotron:
        from presentation import load
        _,args.robotron,_=load(args.presentation)
    if args.robotron and args.project:
        parser.error("Choose --robotron or --project")
    if args.robotron:
        from chapters import require_buildable
        require_buildable()
    assembler, linker = tool(args.jwasm), tool(args.wlink)
    build = HERE / "build"
    dos = build / "dos"
    dos.mkdir(parents=True, exist_ok=True)
    (HERE / "capture").mkdir(exist_ok=True)
    if args.robotron:
        from robotron import prepare as prepare_robotron
        args.project = prepare_robotron(args.robotron, build, args.openscad,args.presentation)
    if args.project:
        from prepare import load_project
        load_project(args.project.resolve())
    (build / "RT1715.ASM").write_text(masm_source(bool(args.project), bool(args.robotron)), encoding="cp437")
    subprocess.run([assembler, "-q", "-Cp", "-omf", "-FoRT1715.OBJ", "RT1715.ASM"],
                   cwd=build, check=True)
    shutil.copyfile(ROOT / "MAIN/STMIK.300", build / "STMIK.OBJ")
    subprocess.run([linker, "format", "dos", "option", "quiet", "option",
                    "map=RT1715.MAP", "name", "dos/RT1715.EXE", "file",
                    "RT1715.OBJ", "file", "STMIK.OBJ"], cwd=build, check=True)

    # Use the runtime assets that accompany the released demo, rather than
    # potentially different intermediate files in VISU/C/SCENE.
    assets = ["STARTMUS.EXE", "U2E.EXE", "ENDLOGO.EXE", "CRED.EXE",
              "U2E.00M", "U2E.0AA", "U2E.0AB"]
    assets += [f"U2E.{n:03}" for n in range(1, 43)]
    manifest = []
    for name in assets:
        original = ROOT / "MAIN/DATA" / name
        shutil.copyfile(original, dos / name)
        manifest.append({"file": name, "source": str(original.relative_to(ROOT)),
                         "sha256": hashlib.sha256(original.read_bytes()).hexdigest()})

    if args.robotron:
        from renderer import build_renderer
        compiler=tool(args.wcc)
        watcom=(args.watcom_root or Path(compiler).parents[2]).resolve()
        if args.renderer=="protected":
            from pm_renderer import build_renderer as build_protected
            build_protected(build,assembler,linker,args.watcom32_root)
        else:
            build_renderer(build,compiler,assembler,linker,watcom)
        for entry in manifest:
            if entry['file']=='U2E.EXE':
                entry['source']=('Host-built 32-bit renderer (RT1715/pm_renderer.py)' if args.renderer=='protected' else 'Host-built VISU renderer (RT1715/renderer.py)')
                entry['sha256']=hashlib.sha256((dos/'U2E.EXE').read_bytes()).hexdigest()

    # STARTMUS loads module 0 through a little-endian offset in REALITY.FC.
    # Both slots point to the same module: MUSIC1 is not needed by this cut.
    music = (ROOT / "MAIN/MUSIC0.S3M").read_bytes()
    from music import module_archive
    (dos / "REALITY.FC").write_bytes(module_archive(music))
    manifest.append({"file": "REALITY.FC", "source": "MAIN/MUSIC0.S3M",
                     "module_sha256": hashlib.sha256(music).hexdigest(),
                     "module_offset": 16, "start_order": 18})
    # These are generated files owned by this build, not source assets.
    for old in [dos / "CRED.IDX", dos / "CRED.LOG", dos / "CRED.SYN", dos / "CRED.CUE", dos / "CRED.TIM", dos / "FLIGHT.LOG", *dos.glob("CARD??.CRD")]:
        old.unlink(missing_ok=True)
    if args.project:
        from prepare import prepare
        compiler = tool(args.wcc)
        watcom = args.watcom_root or Path(compiler).parents[2]
        watcom = watcom.resolve()
        if not (watcom / "h/stdio.h").is_file() or not (watcom / "lib286/dos/clibl.lib").is_file():
            raise SystemExit("Set --watcom-root to an installation containing h/ and lib286/dos/")
        report = prepare(args.project, build, dos, args.openscad)
        subprocess.run([compiler, "-zq", "-bt=dos", "-ml", "-3", "-os", "-s",
                        f"-i={watcom / 'h'}", "-fo=CRED.OBJ", str(HERE / "credits.c")],
                       cwd=build, check=True)
        subprocess.run([linker, "format", "dos", "option", "quiet", "option", "stack=4096",
                        "option", "map=CRED.MAP", "name", "dos/CRED.EXE", "file", "CRED.OBJ",
                        "libpath", str(watcom / "lib286/dos"),
                        "libpath", str(watcom / "lib286")], cwd=build, check=True)
        if args.robotron:
            from robotron import install
            install(build, dos)
            (dos/"CRED.SYN").write_text("28 0\n")
            known={entry['file'] for entry in manifest}
            for asset in sorted((build/'robotron').glob('U2E.*')):
                if asset.name not in known:
                    manifest.append({'file':asset.name,'source':'RT1715/robotron.py',
                                     'sha256':hashlib.sha256((dos/asset.name).read_bytes()).hexdigest()})
        for item in manifest:
            path = dos / item["file"]
            if "sha256" in item and hashlib.sha256(path.read_bytes()).hexdigest() != item["sha256"]:
                item["original_sha256"] = item.pop("sha256")
                item["sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
                item["source"] = "RT1715/credits.c" if path.suffix == ".EXE" else str(args.project)
        for name in ["CRED.IDX", *(["CRED.CUE","CRED.TIM"] if args.robotron else []), *[card["file"] for card in report["credits"]]]:
            manifest.append({"file":name,"source":str(args.project),
                             "sha256":hashlib.sha256((dos/name).read_bytes()).hexdigest()})
    if args.robotron and args.renderer=='protected':
        from route_cache import build as bake_route
        bake_route(dos)
        manifest.append({'file':'U2E.VIS','source':'RT1715/route_cache.py',
                         'sha256':hashlib.sha256((dos/'U2E.VIS').read_bytes()).hexdigest()})
        from bake import bake as bake_drawing
        bake_drawing(dos)
        manifest.append({'file':'U2E.BKC','source':'Native host drawing bake (RT1715/bake.py)',
                         'sha256':hashlib.sha256((dos/'U2E.BKC').read_bytes()).hexdigest()})
    else:
        (dos/'U2E.VIS').unlink(missing_ok=True)
    (build / "assets.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(f"Built {dos / 'RT1715.EXE'} ({'custom assets' if args.project else 'original assets'} + MUSIC0)")

    if args.review:
        subprocess.run([sys.executable,str(HERE/"run.py")],check=True)


if __name__ == "__main__":
    main()
