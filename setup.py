"""Build hook that bundles data/ and schemas/ into wheels for installed CLI use."""

import shutil
from pathlib import Path

from setuptools import setup
from setuptools.command.build_py import build_py

ROOT = Path(__file__).resolve().parent
PACKAGE_ROOT = ROOT.parent if (ROOT.parent / "data" / "catalog").is_dir() else ROOT


class BuildPyWithData(build_py):
    def run(self) -> None:
        super().run()
        bundle = Path(self.build_lib) / "nist_mapping_hub" / "_bundle"
        for name in ("data", "schemas"):
            target = bundle / name
            if target.exists():
                shutil.rmtree(target)
            shutil.copytree(PACKAGE_ROOT / name, target)


setup(cmdclass={"build_py": BuildPyWithData})
