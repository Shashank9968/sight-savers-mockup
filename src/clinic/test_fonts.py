"""Tests for fonts.py. Run: python -m pytest src/clinic/test_fonts.py (or python src/clinic/test_fonts.py)."""
import pytest

import fonts


def test_named_heading_font_becomes_variable():
    assert fonts.tokenise('.a{font:500 21px Fraunces,serif}') == '.a{font:500 21px var(--serif)}'
    assert fonts.tokenise('.a{font-family:Fraunces,serif!important}') == '.a{font-family:var(--serif)!important}'


def test_named_arabic_font_becomes_variable():
    css = '.a{font-family:"IBM Plex Sans Arabic",Tahoma,sans-serif !important}'
    assert fonts.tokenise(css) == '.a{font-family:var(--ar) !important}'


def test_literal_fallbacks_inside_var_are_dropped():
    assert fonts.tokenise(".a{font:600 15px var(--sans,'Instrument Sans',sans-serif)}") == '.a{font:600 15px var(--sans)}'
    assert fonts.tokenise('.a{font-family:var(--disp,Georgia,serif)}') == '.a{font-family:var(--disp)}'


def test_named_text_font_before_body_variable_is_dropped():
    assert fonts.tokenise(".a{font:500 15px/1.3 'Instrument Sans',var(--body)}") == '.a{font:500 15px/1.3 var(--body)}'


def test_root_font_definitions_removed_other_variables_kept():
    css = ':root{--serif:"Source Serif 4",Georgia,serif;--ink:#111}'
    assert fonts.tokenise(css) == ':root{--ink:#111}'
    assert fonts.tokenise(':root{--disp:"Fraunces",Georgia,serif}') == ''


def test_arabic_override_outside_root_is_kept():
    css = 'html[lang=ar] body,.ar{--disp:var(--ar)}'
    assert fonts.tokenise(css) == css


def test_font_faces_for_replaced_fonts_dropped_arabic_kept():
    plex = "@font-face{font-family:'IBM Plex Sans Arabic';src:url(fonts/b2.woff2)}"
    old = '@font-face{font-family:"Inter Tight";src:url(fonts/inter-tight-400.woff2)}'
    assert fonts.tokenise(old + plex + '.a{color:red}') == plex + '.a{color:red}'


def test_check_rejects_named_font_and_ignores_comments_and_faces():
    fonts.check('/* Georgia is the fallback */ .a{font-family:var(--serif)}', 'x.css')
    fonts.check("@font-face{font-family:'IBM Plex Sans Arabic';src:url(a.woff2)}", 'x.css')
    with pytest.raises(ValueError, match='x.css:2'):
        fonts.check('.a{color:red}\n.b{font-family:Georgia}', 'x.css')


if __name__ == '__main__':
    raise SystemExit(pytest.main([__file__, '-q']))
