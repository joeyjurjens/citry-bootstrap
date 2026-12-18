import pytest
from citry import Citry, Component

import citry_bootstrap

STYLESHEET = "https://cdn.example.com/slide-image.css"
SCRIPT = "https://cdn.example.com/slide-image.js"

CAROUSEL = """
<c-bs-carousel>
  <c-bs-carousel-item c-active="True"><c-slide-image /></c-bs-carousel-item>
  <c-bs-carousel-item><c-slide-image /></c-bs-carousel-item>
</c-bs-carousel>
"""

TABS = """
<c-bs-tabs>
  <c-bs-tab title="One" c-active="True"><c-slide-image /></c-bs-tab>
  <c-bs-tab title="Two"><c-slide-image /></c-bs-tab>
</c-bs-tabs>
"""


@pytest.fixture
def engine():
    app = Citry(autodiscover=False)
    citry_bootstrap.install(app)

    class SlideImage(Component):
        citry = app
        name = "slide-image"

        class Dependencies:
            css = [STYLESHEET]
            js = [SCRIPT]

        template = """
            <img class="slide-image" src="x.png" alt="">
        """

    return app


def collected(html):
    return [line for line in html.splitlines() if STYLESHEET in line or SCRIPT in line]


@pytest.mark.parametrize("source, wrapper", [(CAROUSEL, "carousel-inner"), (TABS, "tab-content")])
def test_the_markup_of_the_slot_has_no_asset_tags(engine, source, wrapper):
    render = engine.render_template(source)
    html = render.serialize(deps_strategy="ignore")

    assert wrapper in html
    assert html.count('class="slide-image"') == 2
    assert "<link" not in html
    assert "<script" not in html


@pytest.mark.parametrize("source", [CAROUSEL, TABS])
def test_the_dependencies_of_the_slot_reach_the_page(engine, source):
    html = engine.render_template(source).serialize(deps_strategy="simple", deps_position="append")

    assert html.count(STYLESHEET) == 1
    assert html.count(SCRIPT) == 1
    first_asset = min(html.index(STYLESHEET), html.index(SCRIPT))
    assert html.rindex('class="slide-image"') < first_asset


@pytest.mark.parametrize("source", [CAROUSEL, TABS])
def test_the_dependencies_are_the_same_as_without_the_wrapper(engine, source):
    plain = engine.render_template("<c-slide-image />").serialize(
        deps_strategy="simple", deps_position="append"
    )
    wrapped = engine.render_template(source).serialize(
        deps_strategy="simple", deps_position="append"
    )

    assert collected(wrapped) == collected(plain)
