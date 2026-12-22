#!/usr/bin/env python3
"""鳌山湾 · 离线合并原件。用法为 python3 restore.py 或 python3 restore.py 07.5。"""
import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
# 版本、文件名、总字节数、分卷数、原始文件 SHA-256
FILES = [
    ["06","鳌山湾_季节性浮台聚落06.3dm",38460170,6,"8b5591f4b74c8d206b5dfd54011470c29eac11000c04493838e5f3b3979a7b21"],
    ["07","鳌山湾_套膜与连续天幕07.3dm",45379552,7,"6acff2173ba79523fbfcde040de0f74c7658022cd56403fa3902881ea980d5e2"],
    ["07.1","鳌山湾_套膜与连续天幕07.1.3dm",49336805,8,"54243ce3a179f70504fbe6dc8fb5b39e0b9f3c7caf8a420b5c264de8f3658c77"],
    ["07.2","鳌山湾_水下浮力与能源系统07.2.pdf",17048719,3,"c76d3088e3b7dd6fb426baa36e659becec1a4f1e5555e212e1f910a5d1f16a8b"],
    ["07.3","鳌山湾_轻量浮舱与分批搭建07.3.pdf",13048965,2,"457af6ea0082df720af2a4f3512828a08a0543d85b4182168b8a8f70769e4065"],
    ["07.4","鳌山湾_整舱入水与浮台配平07.4.pdf",16704977,3,"a84870b5ecd7a3a1072d52759288fbe3801b81b60a9711f09d8c484c88311621"],
    ["07.5","鳌山湾_配平与机电详图07.5.pdf",17168485,3,"049969a4df1cf125edbeca197389725c69f487c8f019d9a5c99b407381ca44e4"],
    ["07.5","鳌山湾_聚落浮舱与机电管网07.5.3dm",79643021,12,"e3e3bc7b0043af22152d6fa8222358461bf0c7178271eccbbe0207a008f0e011"]
]


def restore(record):
    version, name, size, count, expected = record
    dest = ROOT / version / name
    if dest.exists():
        if dest.stat().st_size == size and hashlib.sha256(dest.read_bytes()).hexdigest() == expected:
            print("原件已经存在，校验通过", name)
            return
        raise ValueError("存在同名文件，校验不一致。请先保存好原有文件。")
    folder = dest.with_name(name + ".parts")
    data = bytearray()
    for i in range(1, count + 1):
        data.extend((folder / (name + ".%03d" % i)).read_bytes())
    if len(data) != size or hashlib.sha256(data).hexdigest() != expected:
        raise ValueError("校验失败。请检查分卷是否完整。")
    with dest.open("xb") as fp:
        fp.write(data)
    print("合并并校验通过", name)


def main():
    versions = set(sys.argv[1:])
    invalid = versions - {r[0] for r in FILES}
    if invalid:
        print("以下版本无分卷", ", ".join(sorted(invalid)))
        return 2
    failures = 0
    for row in FILES:
        if not versions or row[0] in versions:
            try:
                restore(row)
            except (OSError, ValueError) as exc:
                print(row[1], str(exc), file=sys.stderr)
                failures += 1
    return int(failures != 0)


if __name__ == "__main__":
    sys.exit(main())
