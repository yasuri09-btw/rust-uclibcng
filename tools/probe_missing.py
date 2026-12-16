"""Sort semver's missing names: integer values from the uClibc headers, the type
libc gives them elsewhere, and whatever is left over."""
import re, subprocess, pathlib, json
root = pathlib.Path(__file__).resolve().parent.parent
gen = root / "target/gen"
gcc = root / "toolchain/own/bin/x86_64-linux-uclibc-gcc"
names = (root / "target/semver-missing.txt").read_text().split()
headers = ("elf.h errno.h fcntl.h poll.h sched.h signal.h stddef.h stdio.h dlfcn.h termios.h unistd.h "
           "sys/epoll.h sys/eventfd.h sys/io.h sys/ioctl.h sys/mman.h sys/reg.h sys/signalfd.h "
           "sys/socket.h sys/syscall.h sys/ucontext.h sys/user.h").split()
pre = "#define _GNU_SOURCE\n" + "".join(f"#include <{h}>\n" for h in headers)
todo, absent = list(names), []
while True:
    src = pre + "int main(void){\n" + "".join(
        f'printf("{n} %lld\\n",(long long)({n})); /*@{n}*/\n' for n in todo) + "return 0;}\n"
    (gen / "v.c").write_text(src)
    r = subprocess.run([gcc, "-static", "-fmax-errors=0", gen / "v.c", "-o", gen / "v"], capture_output=True, text=True)
    if r.returncode == 0:
        break
    lines = src.splitlines()
    bad = {m[1] for n in re.findall(r"v\.c:(\d+):\d+: error", r.stderr)
           if (m := re.search(r"/\*@(\w+)\*/", lines[int(n) - 1]))}
    if not bad:
        raise SystemExit(r.stderr[:3000])
    absent += sorted(bad)
    todo = [n for n in todo if n not in bad]
values = dict(l.split() for l in subprocess.run([gen / "v"], capture_output=True, text=True, check=True).stdout.splitlines())

src_dir = root / "libc-repo/src/unix"
order = ["linux_like/linux/uclibc/arm/mod.rs", "linux_like/linux/gnu/b64/x86_64/mod.rs", "linux_like/linux/gnu/b64/mod.rs",
         "linux_like/linux/gnu/mod.rs", "linux_like/linux/mod.rs", "linux_like/linux/arch/generic/mod.rs",
         "linux_like/mod.rs", "mod.rs", "linux_like/linux_l4re_shared.rs"]
files = [src_dir / f for f in order] + sorted((src_dir / "linux_like").rglob("*.rs"))
texts = [f.read_text() for f in files]
types, untyped = {}, []
for n in values:
    for t in texts:
        if m := re.search(rf"pub const {n}: ([\w:]+) =", t):
            types[n] = m[1]
            break
    else:
        untyped.append(n)
json.dump({"values": values, "types": types, "absent": absent}, open(gen / "probe.json", "w"), indent=1)
print(f"values {len(values)}  typed {len(types)}")
print("no type found:", untyped)
print("not an integer in these headers:", len(absent), " ".join(absent))
