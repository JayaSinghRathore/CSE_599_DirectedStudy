#!/usr/bin/env python3
"""Build the ns-3.19 Profile F simulator without Waf (Python 2 is not needed).

Reads each module's wscript with a small stand-in for Waf's `bld` object,
copies public headers into build/ns3/, writes generated config and
module headers, compiles the sources with make-style incremental rules and
links one static binary at build/scratch/network-load-balance.

Usage (from the repository root):
    python3 tools/manual_build.py [-j N]
"""
import argparse, os, re, shutil, subprocess, sys, types
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build"
MODULES = ["core", "network", "bridge", "mpi", "internet", "config-store",
           "tools", "stats", "point-to-point", "applications"]


class Obj(types.SimpleNamespace):
    def __getattr__(self, k):  # tolerate unused attributes
        return None


class Env(dict):
    def __getitem__(self, k):
        return self.get(k, False)


ENV = Env(INT64X64_USE_128=True, ENABLE_THREADING=True, ENABLE_REAL_TIME=False,
          ENABLE_GSL=False, ENABLE_EXAMPLES=False, ENABLE_MPI=False,
          SQLITE_STATS=False, ENABLE_GTK2=False, ENABLE_LIBXML2=False,
          NSC_ENABLED=False)


class Bld:
    def __init__(self):
        self.env = ENV
        self.mods, self.headers = {}, {}
        self.cur = None

    def create_ns3_module(self, name, deps=(), **kw):
        o = Obj(name=name, deps=list(deps), source=[], uselib=[], use=[])
        self.mods[name] = o
        self.cur = name
        return o

    def create_ns3_module_test_library(self, name):
        return Obj(source=[], use=[])

    def __call__(self, features=None, **kw):
        o = Obj(module=None, source=[])
        if features == "ns3header":
            self.headers.setdefault(self.cur, []).append(o)
        return o

    def recurse(self, *a, **k):
        pass

    def ns3_python_bindings(self):
        return None

    def add_subdirs(self, *a):
        pass

    def install_files(self, *a, **k):
        pass


def load_module(bld, m):
    path = ROOT / "src" / m / "wscript"
    code = path.read_text(encoding="latin-1")
    code = code.expandtabs(8)
    code = code[code.index("\ndef build(bld)"):]
    nxt = re.search(r"\n(def |class )", code[1:])
    if nxt:
        code = code[:nxt.start() + 1]
    code = code.replace("print ", "pass #")
    g = {"Options": Obj(options=Obj(), platform="linux"), "sys": sys, "os": os,
         "Utils": Obj(), "wutils": Obj(APPNAME="ns", VERSION="3.19"), "Logs": Obj(), "Task": Obj(), "TaskGen": Obj()}
    exec(compile(code, str(path), "exec"), g)
    g["build"](bld)
    mod = bld.mods[m]
    src = [str(ROOT / "src" / m / s) for s in mod.source if s.endswith(".cc")]
    hdr = []
    for h in bld.headers.get(m, []):
        hdr += [str(ROOT / "src" / m / s) for s in h.source]
    return mod.deps, src, hdr


def write_if_changed(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists() or path.read_text() != text:
        path.write_text(text)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("-j", type=int, default=os.cpu_count() or 2)
    ap.add_argument("--cxx", default=os.environ.get("CXX", "g++"))
    args = ap.parse_args()

    bld = Bld()
    sources, inc = [], BUILD / "ns3"
    inc.mkdir(parents=True, exist_ok=True)
    for m in MODULES:
        deps, src, hdr = load_module(bld, m)
        sources += src
        names = []
        for h in hdr:
            dst = inc / Path(h).name
            if not dst.exists() or dst.read_bytes() != Path(h).read_bytes():
                shutil.copyfile(h, dst)
            names.append(Path(h).name)
        guard = "NS3_MODULE_" + m.upper().replace("-", "_")
        body = "".join(f'#include "{n}"\n' for n in names)
        write_if_changed(inc / f"{m}-module.h",
                         f"#ifndef {guard}\n#define {guard}\n{body}#endif\n")
    write_if_changed(inc / "core-config.h",
        "#ifndef NS3_CORE_CONFIG_H\n#define NS3_CORE_CONFIG_H\n"
        "#define HAVE___UINT128_T\n#define INT64X64_USE_128 1\n"
        "#define HAVE_STDINT_H\n#define HAVE_INTTYPES_H\n#define HAVE_SYS_TYPES_H\n"
        "#define HAVE_SYS_STAT_H\n#define HAVE_DIRENT_H\n#define HAVE_STDLIB_H\n"
        "#define HAVE_SIGNAL_H\n#define HAVE_PTHREAD_H 1\n#endif\n")
    write_if_changed(inc / "config-store-config.h", "")
    write_if_changed(inc / "stats-config.h", "")

    sources.append(str(ROOT / "scratch" / "network-load-balance.cc"))
    flags = ["-O3", "-std=gnu++11", "-fpermissive", "-w",
             "-DNDEBUG", "-pthread", f"-I{BUILD}",
             f"-I{ROOT / 'scratch'}"] + os.environ.get("CXXFLAGS_EXTRA", "").split()
    objdir = BUILD / "obj"
    objdir.mkdir(exist_ok=True)

    def compile_one(src):
        rel = Path(src).relative_to(ROOT)
        obj = objdir / (str(rel).replace("/", "__") + ".o")
        dep = obj.with_suffix(".d")
        if obj.exists() and dep.exists():
            deps = dep.read_text().replace("\\\n", " ").split(":", 1)[1].split()
            t = obj.stat().st_mtime
            if all(Path(d).exists() and Path(d).stat().st_mtime <= t for d in deps):
                return obj, None
        cmd = [args.cxx, *flags, "-MMD", "-MF", str(dep), "-c", src, "-o", str(obj)]
        r = subprocess.run(cmd, capture_output=True, text=True)
        return obj, (r.stderr if r.returncode else None) or None

    with ThreadPoolExecutor(args.j) as ex:
        results = list(ex.map(compile_one, sources))
    errs = [(o, e) for o, e in results if e]
    for o, e in errs:
        print(f"--- FAILED {o.name}\n{e[:4000]}", file=sys.stderr)
    if errs:
        sys.exit(1)
    out = BUILD / "scratch" / "network-load-balance"
    out.parent.mkdir(exist_ok=True)
    objs = [str(o) for o, _ in results]
    subprocess.run([args.cxx, "-O3", "-pthread", *objs, "-o", str(out), "-lrt"], check=True)
    print(f"built {out} from {len(objs)} objects")


if __name__ == "__main__":
    main()
