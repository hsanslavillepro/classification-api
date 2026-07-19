from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
OPENAPI_FILE = ROOT / "openapi.yaml"
GENERATED_DIR = ROOT / "app" / "src" / "generated"


def main() -> None:
    if GENERATED_DIR.exists():
        shutil.rmtree(GENERATED_DIR)

    openapi_generator = Path(sys.executable).parent / "openapi-generator-cli"

    with tempfile.TemporaryDirectory() as tmp_dir:
        output_dir = Path(tmp_dir)
        subprocess.run(
            [
                str(openapi_generator),
                "generate",
                "-g",
                "python-fastapi",
                "-i",
                str(OPENAPI_FILE),
                "-o",
                str(output_dir),
                "--additional-properties=packageName=generated,sourceFolder=src",
            ],
            cwd=ROOT,
            check=True,
        )
        shutil.copytree(output_dir / "src" / "generated", GENERATED_DIR)

    bridge_file = GENERATED_DIR / "impl" / "default_controller.py"
    bridge_file.write_text(
        '"""Bridge generated router discovery to handwritten controllers."""\n\n'
        "from controllers.default_controller import DefaultController  # noqa: F401\n"
    )


if __name__ == "__main__":
    main()
