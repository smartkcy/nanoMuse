"""校验私有源码快照，只恢复允许的 iOS 源码目录与构建配置脚本。"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path, PurePosixPath
import shutil
import sys
import tarfile


def main() -> None:
    """归档内容全部通过白名单与哈希校验后，才替换隔离构建工作区。"""
    archive = Path(sys.argv[1])
    expected = sys.argv[2]
    if hashlib.sha256(archive.read_bytes()).hexdigest() != expected:
        raise ValueError("源码快照 SHA256 不匹配")
    root = Path(__file__).resolve().parents[2]
    ios = root / "android/src/ios"
    allowed = "scripts/private-clients/prepare.py"
    with tarfile.open(archive, "r:gz") as bundle:
        manifest = json.load(bundle.extractfile("ios-source-manifest.json"))
        if manifest["credentials_embedded"] or manifest["certificate_included"]:
            raise ValueError("快照不能包含凭据或签名证书")
        members = {item.name: item for item in bundle.getmembers()}
        for name, item in members.items():
            path = PurePosixPath(name)
            if path.is_absolute() or ".." in path.parts or not item.isfile():
                raise ValueError("快照包含非法成员")
            if name == "ios-source-manifest.json":
                continue
            if not name.startswith("android/src/ios/") and name != allowed:
                raise ValueError("快照超出允许的源码范围")
            if name not in manifest["files"]:
                raise ValueError("成员未列入清单")
            data = bundle.extractfile(item).read()
            if hashlib.sha256(data).hexdigest() != manifest["files"][name]["sha256"]:
                raise ValueError("源码文件校验失败")
        if set(manifest["files"]) != set(members) - {"ios-source-manifest.json"}:
            raise ValueError("快照文件不完整")
        # 清空的范围固定为当前 CI 工作区的 iOS 源码，避免保留已删除的旧组件。
        if ios.resolve().parent != (root / "android/src").resolve():
            raise ValueError("工作区路径不符")
        shutil.rmtree(ios)
        for name in manifest["files"]:
            destination = root / name
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes(bundle.extractfile(members[name]).read())
            destination.chmod(manifest["files"][name]["mode"])
    target = root / "build/ios-source-manifest.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print("IOS_LOCAL_SOURCE_VERIFIED", manifest["file_count"], expected)


if __name__ == "__main__":
    main()
