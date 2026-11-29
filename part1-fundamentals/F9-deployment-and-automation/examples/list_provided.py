"""Print each component of the F5 example, with the interfaces that it provides.

Usage, from the repository root:

    python part1-fundamentals/F9-deployment-and-automation/examples/list_provided.py FILE...
"""

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3] / "tools"))
from umlmodel import Model  # noqa: E402

model = Model().load(*(pathlib.Path(p) for p in sys.argv[1:]))
for component in model.of_kind("component"):
    print(f"{component.name}: {', '.join(sorted(model.provided(component.name))) or 'none'}")
