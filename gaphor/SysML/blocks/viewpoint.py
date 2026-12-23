from gaphor.core.modeling.properties import attribute
from gaphor.diagram.presentation import (
    Classified,
    ElementPresentation,
)
from gaphor.diagram.shapes import (
    Box,
    CssNode,
    Text,
    draw_border,
    draw_top_separator,
)
from gaphor.diagram.support import represents
from gaphor.SysML.sysml import Viewpoint
from gaphor.UML.classes.klass import operation_watches, operations_compartment
from gaphor.UML.classes.stereotype import stereotype_compartments, stereotype_watches
from gaphor.UML.compartments import name_compartment


@represents(Viewpoint)
class ViewpointItem(Classified, ElementPresentation[Viewpoint]):
    def __init__(self, diagram, id=None):
        super().__init__(diagram, id)

        self.watch("show_stereotypes", self.update_shapes).watch(
            "show_operations", self.update_shapes
        ).watch("subject[UML:NamedElement].name").watch(
            "subject[UML:NamedElement].namespace.name"
        ).watch("subject[UML:Classifier].isAbstract", self.update_shapes).watch(
            "subject[Viewpoint].purpose", self.update_shapes
        ).watch("subject[Viewpoint].language", self.update_shapes).watch(
            "subject[Viewpoint].presentation_", self.update_shapes
        )
        operation_watches(self, "Viewpoint")
        stereotype_watches(self)

    show_stereotypes: attribute[int] = attribute("show_stereotypes", int)

    show_operations: attribute[int] = attribute("show_operations", int, default=False)

    def update_shapes(self, event=None):
        self.shape = Box(
            name_compartment(self, lambda: [self.diagram.gettext("viewpoint")]),
            *viewpoint_compartment(self),
            *(
                self.show_operations
                and self.subject
                and [operations_compartment(self.subject)]
                or []
            ),
            *(self.show_stereotypes and stereotype_compartments(self.subject) or []),
            draw=draw_border,
        )


def viewpoint_compartment(item):
    """The viewpoint properties that have a value, as SysML shows them."""
    subject = item.subject
    if not subject:
        return []

    slots = [
        f'{name} = "{value}"'
        for name, value in (
            ("purpose", subject.purpose),
            ("language", subject.language),
            ("presentation", subject.presentation_),
        )
        if value
    ]
    if not slots:
        return []

    return [
        CssNode(
            "compartment",
            subject,
            Box(
                CssNode(
                    "heading",
                    subject,
                    Text(text=lambda: f"«{item.diagram.gettext('viewpoint')}»"),
                ),
                *(CssNode("slot", None, Text(text=slot)) for slot in slots),
                draw=draw_top_separator,
            ),
        )
    ]
