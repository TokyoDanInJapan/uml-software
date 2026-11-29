"""Exercise for module F9, part 2. Write a rule for deployment diagrams."""


def problems(model):
    """Return one line of text for each artifact that manifests no component.

    For example: "ReportImage manifests no component"
    """
    # TODO 5: use model.of_kind("artifact") and model.rels(src=..., stereotype="manifest").
    # The target of the relationship must be a component: model.get(name, "component")
    return []
