#!/usr/bin/env python3
"""
QuantPlan Upload v0.1.0 - PyPI upload script.

Usage:
    python upload_quantplan.py

Environment variables required:
    PYPI_TOKEN  - your PyPI API token (start with "pypi-")

Author: Samir Baladi
Version: 0.1.0
"""

import hashlib
import os
import glob
import sys

import requests


PACKAGE_NAME = "quantplan"
VERSION = "0.1.0"
REPO_URL = "https://github.com/gitdeeper16/QuantPlan"
SUMMARY = ("QuantPlan: Migration Decision Stability under Joint Temporal " "and Operational Uncertainty")
KEYWORDS = ("post-quantum cryptography, migration decisions, Mosca margin, " "decision stability, uncertainty quantification, Kendall tau")


def main() -> int:
    token = "pypi-AgEIcHlwaS5vcmcCJDQyNzY1ZmRhLTgwZDktNDdmNi1hNjBjLTQwNGI5Nzk0MjYyMAACKlszLCJlZjQ3ZDllOS04YmU5LTQ2OWMtYWQ0OC0wODRhZTg4YzZjMTUiXQAABiCtxNa5SreFguAjHupw9gMat116A5BG90x4z7Qos0dTRg"
    if not token:
        print("ERROR: PYPI_TOKEN environment variable not set.")
        return 1

    print("=" * 60)
    print(f"QuantPlan v{VERSION} Upload - PyPI")
    print("=" * 60)

    with open("README.md", "r", encoding="utf-8") as f:
        readme = f.read()
    print(f"README.md: {len(readme)} chars")

    wheel_files = glob.glob("dist/*.whl")
    tar_files = glob.glob("dist/*.tar.gz")

    if not wheel_files and not tar_files:
        print("No distribution files found. Building package...")
        rc = os.system("python -m build")
        if rc != 0:
            print("Build failed.")
            return 1
        wheel_files = glob.glob("dist/*.whl")
        tar_files = glob.glob("dist/*.tar.gz")

    if not wheel_files and not tar_files:
        print("No distribution files found after build.")
        return 1

    print("Files found:")
    for f in wheel_files + tar_files:
        print(f"  - {os.path.basename(f)}")

    for filepath in wheel_files + tar_files:
        filename = os.path.basename(filepath)
        print(f"Uploading: {filename}")

        if filename.endswith(".tar.gz"):
            filetype = "sdist"
            pyversion = "source"
        else:
            filetype = "bdist_wheel"
            pyversion = "py3"

        with open(filepath, "rb") as f:
            content = f.read()
        md5_hash = hashlib.md5(content).hexdigest()
        sha256_hash = hashlib.sha256(content).hexdigest()

        data = {
            ":action": "file_upload",
            "metadata_version": "2.1",
            "name": PACKAGE_NAME,
            "version": VERSION,
            "filetype": filetype,
            "pyversion": pyversion,
            "md5_digest": md5_hash,
            "sha256_digest": sha256_hash,
            "description": readme,
            "description_content_type": "text/markdown",
            "author": "Samir Baladi",
            "author_email": "gitdeeper@gmail.com",
            "license": "MIT",
            "summary": SUMMARY,
            "home_page": REPO_URL,
            "requires_python": ">=3.10",
            "keywords": KEYWORDS,
        }

        with open(filepath, "rb") as f:
            response = requests.post(
                "https://upload.pypi.org/legacy/",
                files={"content": (filename, f, "application/octet-stream")},
                data=data,
                auth=("__token__", token),
                timeout=60,
                headers={"User-Agent": f"QuantPlan-Uploader/{VERSION}"},
            )

        print(f"  Status: {response.status_code}")
        if response.status_code == 200:
            print("  Success.")
        else:
            print(f"  Error: {response.text[:200]}")
            return 1

    print("=" * 60)
    print(f"Done. https://pypi.org/project/{PACKAGE_NAME}/{VERSION}/")
    print("=" * 60)
    return 0


if __name__ == "__main__":
    sys.exit(main())
