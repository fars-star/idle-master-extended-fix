"""Offline checks for a clean checkout. Does not launch Windows programs."""
from hashlib import sha256
from pathlib import Path, PurePosixPath, PureWindowsPath
from xml.etree import ElementTree
from zipfile import ZipFile

root = Path(__file__).resolve().parent
launcher = (root / "START.cmd").read_text(encoding="ascii")
idle = "packages/IdleMasterExtended-1.10.0-R2-win-x86.zip"
idle_dir = "IdleMasterExtended-1.10.0-RU/"


def check(ok, why):
    if not ok:
        raise ValueError(why)


def main():
    path = root / idle
    digest = sha256(path.read_bytes()).hexdigest()
    sums = (root / "SHA256SUMS").read_text(encoding="ascii").splitlines()
    check(sums == [f"{digest}  {idle}"], "Unexpected archive or checksum")
    check(f"$sha='{digest}'" in launcher, "Launcher hash mismatch")
    check(f"'{PureWindowsPath(idle)}'" in launcher,
          "Launcher ZIP path mismatch")
    check(f"'IdleMasterExtended\\1.10.0-r2-{digest[:8]}'" in launcher,
          "Launcher installation path mismatch")
    with ZipFile(path) as z:
        names = z.namelist()
        check(z.testzip() is None, idle)
        check(len({n.casefold() for n in names}) == len(names), "Duplicate ZIP path")
        for n in names:
            check(n.startswith(idle_dir) and "\\" not in n and ":" not in n and
                  ".." not in PurePosixPath(n).parts, "Unsafe ZIP path")
            check(not n.lower().endswith(("user.config", ".log", ".mafile", ".db")), n)
        print("OK", idle, len(names), "entries")

        def read(name):
            return z.read(idle_dir + name)

        config = ElementTree.fromstring(read("IdleMasterExtended.exe.config"))
        settings = {s.attrib["name"]: s.findtext("value") for s in config.iter("setting")}
        for key in ("steamLogin", "sessionid", "steamLoginSecure", "steamparental",
                    "steamRememberLogin", "myProfileURL", "steamMachineAuth"):
            check(key in settings and not settings[key], "Account fields must be blank")
        for key, value in {"language": "Russian", "fastMode": "True",
                           "OneThenMany": "False", "OnlyOneGameIdle": "False"}.items():
            check(settings[key] == value, key)
        for row in read("Source/SHA256SUMS.txt").decode().splitlines():
            digest, name = row.split("  ", 1)
            check(sha256(read(name)).hexdigest() == digest, name)
        for file in ("cover.diff", "reproduce.py", "tests.py"):
            check(read("Source/Helper/" + file) == (root / "fix" / file).read_bytes(), file)
        for file in ("frmMain.cs", "IdleMasterExtended.csproj"):
            check(read("Source/IdleMasterExtended/" + file) == (root / "fix/gui" / file).read_bytes(), file)
        check(read("Source/GuiFix/changes.diff") == (root / "fix/gui/changes.diff").read_bytes(), "GUI diff")
        check(read("LICENSE.txt") == (root / "LICENSE").read_bytes(), "GPL license")
        check(b"2014 Waybury" in read("Source/Notices/Open-Iconic-LICENSE.txt"), "Icon license")
        gui = read("IdleMasterExtended.exe")
        check(read("steam-idle.exe") in gui and read("steam_api.dll") in gui, "embedded helper and Steam API")
        check(b"RestartAfterSettingsChange" in gui and b"IsCurrentRun" in gui, "missing run guards")
        for value in ("header_292x136.jpg", "load pic, for id"):
            check(value.encode("utf-16le") not in gui.replace(read("steam-idle.exe"), b""), "obsolete image URL in GUI")
        check(sha256(gui).hexdigest() in read("Source/Provenance.txt").decode("utf-8-sig"), "GUI checksum")
        helper = read("steam-idle.exe")
        check(sha256(helper).hexdigest() in read("Source/Provenance.txt").decode("utf-8-sig"),
              "Helper checksum")
    print("OK launcher, settings, GUI, helper, checksums and sources")


if __name__ == "__main__":
    main()
