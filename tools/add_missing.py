"""Append the names semver was missing to libc's x86_64 uClibc module."""
import json, pathlib, re
root = pathlib.Path(__file__).resolve().parent.parent
d = json.load(open(root / "target/gen/probe.json"))
src = root / "libc-repo/src/unix"
texts = [f.read_text() for f in sorted(src.rglob("*.rs"))]
# only defined in kernel headers, which the probe does not include
kernel = {"AT_MINSIGSTKSZ": 51, "EM_OPENRISC": 92, "MADV_SOFT_OFFLINE": 101, "MAP_SYNC": 0x80000}
for n, v in kernel.items():
    d["values"][n] = str(v)
    d["types"][n] = next(m[1] for t in texts if (m := re.search(rf"pub const {n}: ([\w:]+) =", t)))
def lit(n, v):
    v = int(v)
    flags = n.startswith(("O_", "B", "MAP_", "SA_", "SFD_", "EFD_", "EPOLL_", "SOCK_"))
    return str(v) if v < 0 or not flags else (f"0o{v:o}" if n.startswith(("O_", "B")) else f"0x{v:x}")
consts = "".join(f"pub const {n}: {d['types'][n]} = {lit(n, v)};\n"
                 for n, v in sorted(d["values"].items()) if n in d["types"])

gnu = (src / "linux_like/linux/gnu/b64/x86_64/mod.rs").read_text()
def struct(name):
    return re.search(rf"\n    pub struct {name} \{{\n.*?\n    \}}\n", gnu, re.S)[0]
regs = struct("user_regs_struct").replace("c_ulonglong", "c_ulong")
user = struct("user").replace("c_ulonglong", "c_ulong").replace("c_longlong", "c_long")
user = re.sub(r'        #\[cfg\(target_pointer_width = "32"\)\]\n        __pad\d: Padding<u32>,\n', "", user)
ucontext = struct("ucontext_t").replace("        __ssp: [c_ulonglong; 4],\n", "")
structs = "".join(struct(n) for n in ("_libc_fpxreg", "_libc_xmmreg", "_libc_fpstate", "user_fpregs_struct", "mcontext_t"))

p = src / "linux_like/linux/uclibc/x86_64/mod.rs"
s = p.read_text()
assert "greg_t" not in s
s = s.replace("s! {\n", "s! {" + structs + regs + user + ucontext + "\n", 1)
s += f"""
pub type greg_t = i64;

s_no_extra_traits! {{
    #[repr(align(16))]
    pub struct max_align_t {{
        priv_: [f64; 4],
    }}
}}

// values read from the uClibc-ng 1.0.60 and linux 7.3.9 headers
{consts}
extern "C" {{
    pub fn ioperm(from: c_ulong, num: c_ulong, turn_on: c_int) -> c_int;
    pub fn iopl(level: c_int) -> c_int;
}}
"""
p.write_text(s)
print("added constants:", consts.count("\n"))
