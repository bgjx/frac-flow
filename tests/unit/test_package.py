import re
from pathlib import Path

import fracflow


def test_version_is_available():
    assert fracflow.__version__
    assert re.match(r"^\d+\.\d+", fracflow.__version__) or fracflow.__version__ == (
        "0+unknown"
    )


def test_package_is_typed():
    assert (Path(fracflow.__file__).parent / "py.typed").is_file()
