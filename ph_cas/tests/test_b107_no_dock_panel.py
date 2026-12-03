"""B107: the far-left icons (the dock) no longer lay a panel of names over the sidebar (LDG-262)."""

import os

from frappe.tests import IntegrationTestCase

PUBLIC = os.path.join(os.path.dirname(os.path.dirname(__file__)), "public")


def _read(*parts):
    with open(os.path.join(PUBLIC, *parts)) as f:
        return f.read()


class TestB107NoDockPanel(IntegrationTestCase):
    def test_no_dock_panel_styles(self):
        css = _read("css", "sentire.css")
        self.assertNotIn("sl-dock-peek", css)
        # nothing widens the dock's tiles or hides the framework's tooltips on dock hover
        self.assertNotIn(".dock:is(:hover", css)
        self.assertNotIn("es-tooltip { display: none", css)

    def test_no_dock_panel_script(self):
        js = _read("js", "branding.js")
        self.assertNotIn("sl-dock-peek", js)
        self.assertNotIn("setup_dock_peek", js)
        # the hover sidebar for the folded rail (B106) is kept
        self.assertIn("setup_rail_peek", js)
