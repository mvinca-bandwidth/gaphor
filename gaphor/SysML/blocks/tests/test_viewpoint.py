"""Test viewpoints."""

import pytest

from gaphor import UML
from gaphor.core.modeling import StyleSheet
from gaphor.core.modeling.diagram import StyledItem
from gaphor.core.styling import FontWeight, WhiteSpace
from gaphor.diagram.drop import drop
from gaphor.SysML.blocks.blockstoolbox import blocks
from gaphor.SysML.blocks.viewpoint import ViewpointItem
from gaphor.SysML.sysml import Viewpoint
from gaphor.SysML.toolbox import sysml_element_types
from gaphor.UML.recipes import (
    add_slot,
    apply_stereotype,
    remove_stereotype,
    set_slot_value,
)


def stereotype_text(item):
    return item.shape.children[0].child.children[0].child.text()


def compartments(item):
    return [
        [node.child.text() for node in compartment.child.children]
        for compartment in item.shape.children[1:]
    ]


def style_nodes(node):
    for child in node.children():
        yield child
        yield from style_nodes(child)


def test_viewpoint_item_shows_viewpoint_keyword(create):
    item = create(ViewpointItem, Viewpoint)

    assert stereotype_text(item) == "«viewpoint»"


def test_viewpoint_keeps_track_of_its_items(create):
    item = create(ViewpointItem, Viewpoint)

    assert item.subject.presentation == [item]


def test_viewpoint_tool_creates_a_viewpoint_in_the_diagram_package(
    diagram, element_factory
):
    package = element_factory.create(UML.Package)
    diagram.element = package
    tool = next(tool for tool in blocks.tools if tool.id == "toolbox-viewpoint")

    item = tool.item_factory(diagram)

    assert isinstance(item, ViewpointItem)
    assert isinstance(item.subject, Viewpoint)
    assert item.subject.name == "New Viewpoint"
    assert item.subject.package is package


def test_viewpoint_can_be_created_from_the_model_browser():
    assert Viewpoint in [info.element_type for info in sysml_element_types]


def test_drop_viewpoint_on_diagram(diagram, element_factory):
    viewpoint = element_factory.create(Viewpoint)

    item = drop(viewpoint, diagram, 0, 0)

    assert isinstance(item, ViewpointItem)
    assert item.subject is viewpoint


def test_viewpoint_item_name_is_bold(create, element_factory):
    style_sheet = element_factory.create(StyleSheet)
    item = create(ViewpointItem, Viewpoint)

    name = next(n for n in style_nodes(StyledItem(item)) if n.name() == "name")

    assert style_sheet.compute_style(name)["font-weight"] == FontWeight.BOLD


def test_viewpoint_item_without_properties_has_no_compartments(create):
    item = create(ViewpointItem, Viewpoint)

    assert compartments(item) == []


def test_viewpoint_item_shows_properties(create):
    item = create(ViewpointItem, Viewpoint)

    item.subject.purpose = "Address security concerns"
    item.subject.language = "SysML"
    item.subject.presentation_ = "Slides"

    assert compartments(item) == [
        [
            "«viewpoint»",
            'purpose = "Address security concerns"',
            'language = "SysML"',
            'presentation = "Slides"',
        ]
    ]


@pytest.mark.parametrize(
    "attribute,text",
    [
        ("purpose", 'purpose = "text"'),
        ("language", 'language = "text"'),
        ("presentation_", 'presentation = "text"'),
    ],
)
def test_viewpoint_item_shows_only_properties_with_a_value(create, attribute, text):
    item = create(ViewpointItem, Viewpoint)

    setattr(item.subject, attribute, "text")

    assert compartments(item) == [["«viewpoint»", text]]

    setattr(item.subject, attribute, "")

    assert compartments(item) == []


def test_viewpoint_item_wraps_property_text(create, element_factory):
    style_sheet = element_factory.create(StyleSheet)
    item = create(ViewpointItem, Viewpoint)
    item.subject.purpose = "Address security concerns"

    slot = next(n for n in style_nodes(StyledItem(item)) if n.name() == "slot")

    assert style_sheet.compute_style(slot)["white-space"] == WhiteSpace.NORMAL


def test_viewpoint_item_shows_operations_on_request(create, element_factory):
    item = create(ViewpointItem, Viewpoint)
    operation = element_factory.create(UML.Operation)
    operation.name = "View"
    item.subject.ownedOperation = operation

    assert compartments(item) == []

    item.show_operations = True

    assert compartments(item) == [["+ View()"]]

    operation.name = "Create"

    assert compartments(item) == [["+ Create()"]]


def test_viewpoint_item_shows_properties_above_operations(create, element_factory):
    item = create(ViewpointItem, Viewpoint)
    item.show_operations = True
    item.subject.purpose = "Address security concerns"

    item.subject.ownedOperation = element_factory.create(UML.Operation)

    assert [len(compartment) for compartment in compartments(item)] == [2, 1]


def test_viewpoint_item_shows_applied_stereotype(create, element_factory):
    item = create(ViewpointItem, Viewpoint)
    stereotype = element_factory.create(UML.Stereotype)
    stereotype.name = "Reviewed"
    reviewer = element_factory.create(UML.Property)
    reviewer.name = "reviewer"
    stereotype.ownedAttribute = reviewer

    instance = apply_stereotype(item.subject, stereotype)
    set_slot_value(add_slot(instance, reviewer), "QA")

    assert stereotype_text(item) == "«viewpoint, reviewed»"
    assert compartments(item) == []

    item.show_stereotypes = True

    assert compartments(item) == [["Reviewed", 'reviewer = "QA"']]

    remove_stereotype(item.subject, stereotype)

    assert stereotype_text(item) == "«viewpoint»"
    assert compartments(item) == []


def test_viewpoint_item_persistence(create, element_factory, saver, loader):
    item = create(ViewpointItem, Viewpoint)
    item.subject.name = "Security"
    item.subject.purpose = "Address security concerns"
    item.subject.language = "SysML"
    item.subject.presentation_ = "Slides"
    item.show_operations = True

    loader(saver())

    (new_item,) = element_factory.select(ViewpointItem)
    (new_viewpoint,) = element_factory.select(Viewpoint)
    assert new_item.subject is new_viewpoint
    assert new_viewpoint.presentation == [new_item]
    assert new_item.show_operations
    assert new_viewpoint.name == "Security"
    assert new_viewpoint.purpose == "Address security concerns"
    assert new_viewpoint.language == "SysML"
    assert new_viewpoint.presentation_ == "Slides"
