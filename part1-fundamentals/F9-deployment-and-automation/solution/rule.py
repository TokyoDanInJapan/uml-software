"""Solution for module F9, part 2."""


def problems(model):
    """Return one line of text for each artifact that manifests no component."""
    return [f"{a.name} manifests no component"
            for a in model.of_kind("artifact")
            if not any(model.get(x.dst, "component") for x in model.rels(src=a.name, stereotype="manifest"))]
