"""Low-level shape edits on an open python-pptx Presentation."""
from __future__ import annotations

from pptx.util import Pt

from slideproof.units import Rect


def set_frame(prs, slide_id: int, shape_id: int, frame: Rect) -> None:
    """Set a shape's frame (EMU). Raises KeyError if the shape is not found."""
    slide = prs.slides.get(slide_id)
    if slide is None:
        raise KeyError(f"slide {slide_id}")
    for shape in slide.shapes:
        if shape.shape_id == shape_id:
            shape.left, shape.top = int(frame.x), int(frame.y)
            shape.width, shape.height = int(frame.w), int(frame.h)
            return
    raise KeyError(f"s{slide_id}-sh{shape_id}")


def set_font(prs, slide_id: int, shape_id: int, font: str | None,
             from_font: str | None) -> None:
    """Set the typeface of the runs in a shape that use from_font; font None removes it so the
    theme font applies. Runs in any other font (symbols, the main font) are left alone, as are
    size, bold and italic. Raises KeyError if the shape is not found."""
    slide = prs.slides.get(slide_id)
    if slide is None:
        raise KeyError(f"slide {slide_id}")
    for shape in slide.shapes:
        if shape.shape_id == shape_id:
            if not shape.has_text_frame:
                raise KeyError(f"s{slide_id}-sh{shape_id}")
            for para in shape.text_frame.paragraphs:
                for run in para.runs:
                    if run.font.name == from_font:
                        run.font.name = font   # None removes a:latin
            return
    raise KeyError(f"s{slide_id}-sh{shape_id}")


def set_paragraph_sizes(prs, slide_id: int, shape_id: int, sizes: list[float]) -> None:
    """Set every run in paragraph i of a shape to sizes[i] points. Raises KeyError if the shape
    is not found."""
    slide = prs.slides.get(slide_id)
    if slide is None:
        raise KeyError(f"slide {slide_id}")
    for shape in slide.shapes:
        if shape.shape_id == shape_id:
            if not shape.has_text_frame:
                raise KeyError(f"s{slide_id}-sh{shape_id}")
            paras = list(shape.text_frame.paragraphs)
            if len(paras) != len(sizes):
                raise KeyError(f"s{slide_id}-sh{shape_id}: {len(paras)} paragraphs, "
                               f"{len(sizes)} sizes")
            for para, size in zip(paras, sizes):
                for run in para.runs:
                    run.font.size = Pt(size)
            return
    raise KeyError(f"s{slide_id}-sh{shape_id}")


def delete_shape(prs, slide_id: int, shape_id: int) -> None:
    """Remove a shape from a slide. Raises KeyError if the shape is not found."""
    slide = prs.slides.get(slide_id)
    if slide is None:
        raise KeyError(f"slide {slide_id}")
    for shape in slide.shapes:
        if shape.shape_id == shape_id:
            el = shape._element
            el.getparent().remove(el)
            return
    raise KeyError(f"s{slide_id}-sh{shape_id}")
