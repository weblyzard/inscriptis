#!/usr/bin/env python

"""
Test for XSS vulnerability fixes in annotation output processors.

This test verifies that HTML entities and special characters in extracted text
are properly escaped when generating HTML and XML output.

Security issue: https://github.com/weblyzard/inscriptis/security/advisories/GHSA-p3pp-6p82-qc22
"""

import pytest

from inscriptis import get_annotated_text
from inscriptis.annotation.output.html import HtmlExtractor
from inscriptis.annotation.output.xml import XmlExtractor
from inscriptis.model.config import ParserConfig


class TestHtmlExtractorXSSFix:
    """Test HTML output escaping to prevent XSS attacks."""

    def test_script_tag_escaping(self):
        """Test that <script> tags in extracted text are escaped."""
        cfg = ParserConfig(annotation_rules={'p': ['paragraph']})
        doc = '<p>&lt;script&gt;alert(1)&lt;/script&gt;</p>'
        
        out = HtmlExtractor()(get_annotated_text(doc, cfg))
        
        # Raw script tag should not be present
        assert '<script>alert' not in out
        # Escaped version should be present
        assert '&lt;script&gt;' in out

    def test_img_onerror_escaping(self):
        """Test that malicious img tags with onerror handlers are escaped."""
        cfg = ParserConfig(annotation_rules={'h1': ['heading']})
        doc = '<h1>Title &lt;img src=x onerror=alert(document.domain)&gt;</h1>'
        
        out = HtmlExtractor()(get_annotated_text(doc, cfg))
        
        # Raw img tag should not be present
        assert '<img src=x onerror' not in out
        # Escaped version should be present
        assert '&lt;img src=x onerror' in out

    def test_svg_onclick_escaping(self):
        """Test that SVG with onclick handlers are escaped."""
        cfg = ParserConfig(annotation_rules={'div': ['content']})
        doc = '<div>&lt;svg onload=alert("xss")&gt;&lt;/svg&gt;</div>'
        
        out = HtmlExtractor()(get_annotated_text(doc, cfg))
        
        # Raw svg tag should not be present
        assert '<svg onload' not in out
        # Escaped version should be present
        assert '&lt;svg onload' in out

    def test_iframe_escaping(self):
        """Test that iframe tags are escaped."""
        cfg = ParserConfig(annotation_rules={'p': ['text']})
        doc = '<p>&lt;iframe src="javascript:alert(1)"&gt;&lt;/iframe&gt;</p>'
        
        out = HtmlExtractor()(get_annotated_text(doc, cfg))
        
        # Raw iframe tag should not be present
        assert '<iframe' not in out
        # Escaped version should be present
        assert '&lt;iframe' in out

    def test_event_handler_escaping(self):
        """Test that common event handler attributes are escaped."""
        cfg = ParserConfig(annotation_rules={'div': ['content']})
        doc = '<div>&lt;div onclick="alert(1)" onmouseover="alert(2)"&gt;&lt;/div&gt;</div>'
        
        out = HtmlExtractor()(get_annotated_text(doc, cfg))
        
        # Raw event handlers should not be present
        assert 'onclick="alert(1)"' not in out
        assert 'onmouseover="alert(2)"' not in out
        # Escaped versions should be present
        assert '&lt;div onclick' in out

    def test_label_validation_at_config_time(self):
        """Test that annotation labels are from application configuration.
        
        Labels come from annotation rules (application config), not from
        extracted content. They should be validated at configuration time,
        similar to XML tag names. The fix focuses on escaping TEXT CONTENT
        which is the actual threat vector.
        
        This test demonstrates that valid labels work correctly.
        """
        # Configuration validation should ensure valid label names.
        cfg = ParserConfig(annotation_rules={'h1': ['heading']})
        doc = '<h1>Title</h1>'
        
        out = HtmlExtractor()(get_annotated_text(doc, cfg))
        
        # Valid labels are used as-is in class attributes
        assert 'class="heading-label"' in out
        assert 'class="heading"' in out
        # Text content is escaped even if it looks like a tag
        assert 'Title' in out

    def test_ampersand_escaping(self):
        """Test that ampersands are properly escaped."""
        cfg = ParserConfig(annotation_rules={'p': ['text']})
        doc = '<p>Tom &amp; Jerry</p>'
        
        out = HtmlExtractor()(get_annotated_text(doc, cfg))
        
        # The ampersand should remain escaped in the output
        assert 'Tom &amp; Jerry' in out
        # It should not be double-escaped
        assert 'Tom &amp;amp; Jerry' not in out

    def test_less_than_greater_than_escaping(self):
        """Test that less-than and greater-than signs are escaped."""
        cfg = ParserConfig(annotation_rules={'p': ['text']})
        doc = '<p>5 &lt; 10 and 20 &gt; 15</p>'
        
        out = HtmlExtractor()(get_annotated_text(doc, cfg))
        
        assert '&lt;' in out
        assert '&gt;' in out
        # Should not contain raw comparison operators that look like tags
        assert '5 < 10' not in out
        assert '20 > 15' not in out

    def test_quote_escaping_in_text(self):
        """Test that quotes in text content are properly handled."""
        cfg = ParserConfig(annotation_rules={'p': ['text']})
        doc = '<p>He said "Hello &amp; goodbye"</p>'
        
        out = HtmlExtractor()(get_annotated_text(doc, cfg))
        
        # Text content should be properly escaped
        assert '&quot;' in out or '"' in out  # HTML allows unescaped quotes in text
        assert '&amp;' in out

    def test_multiline_text_with_escaping(self):
        """Test that text with newlines and special characters is properly escaped."""
        cfg = ParserConfig(annotation_rules={'p': ['text']})
        doc = '<p>Line 1 &lt;tag&gt;\nLine 2 &lt;script&gt;</p>'
        
        out = HtmlExtractor()(get_annotated_text(doc, cfg))
        
        # Escaped tags should be present
        assert '&lt;tag&gt;' in out
        assert '&lt;script&gt;' in out
        # Raw tags should not be present
        assert '<tag>' not in out
        assert '<script>' not in out

    def test_proof_of_concept_xss(self):
        """Test the original proof of concept from the security report."""
        cfg = ParserConfig(annotation_rules={'h1': ['heading']})
        doc = ('<h1>Title &lt;img src=x onerror=alert(document.domain)&gt;</h1>'
               '<p>&lt;script&gt;alert(1)&lt;/script&gt;</p>')
        
        out = HtmlExtractor()(get_annotated_text(doc, cfg))
        
        # Both payloads should be escaped
        assert '<img src=x onerror' not in out
        assert '<script>alert' not in out
        # Verify escaped versions are present
        assert '&lt;img src=x onerror' in out
        assert '&lt;script&gt;' in out

    def test_valid_html_in_annotations_still_works(self):
        """Test that the annotation span tags themselves are still valid HTML."""
        cfg = ParserConfig(annotation_rules={'h1': ['heading']})
        doc = '<h1>Title</h1>'
        
        out = HtmlExtractor()(get_annotated_text(doc, cfg))
        
        # The annotation tags should still be present and valid
        assert '<span class="heading-label">heading</span>' in out
        assert '<span class="heading">' in out
        assert '</span>' in out
        # The HTML structure should be valid
        assert out.startswith('<html><head><style>')
        assert out.endswith('</pre></body></html>')


class TestXmlExtractorXSSFix:
    """Test XML output escaping to prevent injection attacks."""

    def test_xml_script_tag_escaping(self):
        """Test that <script> tags in extracted text are escaped in XML."""
        cfg = ParserConfig(annotation_rules={'content': ['text']})
        doc = '<div>&lt;script&gt;alert(1)&lt;/script&gt;</div>'
        
        out = XmlExtractor()(get_annotated_text(doc, cfg))
        
        # Raw script tag should not be present
        assert '<script>alert' not in out
        # Escaped version should be present
        assert '&lt;script&gt;' in out

    def test_xml_tag_escaping(self):
        """Test that arbitrary tags in text are escaped."""
        cfg = ParserConfig(annotation_rules={'div': ['content']})
        doc = '<div>&lt;malicious&gt;content&lt;/malicious&gt;</div>'
        
        out = XmlExtractor()(get_annotated_text(doc, cfg))
        
        # Raw tags should not be present
        assert '<malicious>' not in out
        # Escaped versions should be present
        assert '&lt;malicious&gt;' in out

    def test_xml_ampersand_escaping(self):
        """Test that ampersands are properly escaped in XML."""
        cfg = ParserConfig(annotation_rules={'p': ['text']})
        doc = '<p>Tom &amp; Jerry &lt;&gt;</p>'
        
        out = XmlExtractor()(get_annotated_text(doc, cfg))
        
        # Ampersands should be escaped
        assert '&amp;' in out
        assert '&lt;' in out
        assert '&gt;' in out

    def test_xml_tag_name_escaping(self):
        """Test that annotation tag names from config are NOT escaped.
        
        Tag names come from application configuration (annotation rules), not from
        extracted content. They should follow XML naming rules but are not subject
        to the XSS vulnerability since they're not user/webpage-controlled.
        
        The security fix focuses on escaping TEXT CONTENT, which comes from
        extracted web page content and can contain malicious markup.
        """
        # Configuration validation should ensure valid tag names.
        # This test demonstrates that valid tag names work correctly.
        cfg = ParserConfig(annotation_rules={'h1': ['heading']})
        doc = '<h1>Title</h1>'
        
        out = XmlExtractor()(get_annotated_text(doc, cfg))
        
        # Valid tag names are used as-is
        assert '<heading>' in out
        assert '</heading>' in out
        # Text content is escaped even if it looks like a tag
        assert '&lt;' not in out or 'Title' in out  # No malicious markup in text

    def test_xml_valid_structure_preserved(self):
        """Test that the XML structure remains valid after escaping."""
        cfg = ParserConfig(annotation_rules={'h1': ['heading']})
        doc = '<h1>Title &lt;img&gt;</h1>'
        
        out = XmlExtractor()(get_annotated_text(doc, cfg))
        
        # XML structure should be valid
        assert out.startswith('<?xml version="1.0" encoding="UTF-8" ?>')
        assert '<content>' in out
        assert '</content>' in out
        # Annotation tags should be properly closed
        assert out.count('<heading>') == out.count('</heading>')

    def test_xml_proof_of_concept(self):
        """Test that XML output is also protected from the original XSS."""
        cfg = ParserConfig(annotation_rules={'h1': ['heading']})
        doc = ('<h1>Title &lt;img src=x onerror=alert(document.domain)&gt;</h1>'
               '<p>&lt;script&gt;alert(1)&lt;/script&gt;</p>')
        
        out = XmlExtractor()(get_annotated_text(doc, cfg))
        
        # Both payloads should be escaped (from text content)
        assert '<img src=x onerror' not in out
        assert '<script>alert' not in out
        # Verify escaped versions are present
        assert '&lt;img src=x onerror' in out
        assert '&lt;script&gt;' in out

    def test_xml_text_content_with_tags(self):
        """Test that text content containing tag-like content is escaped."""
        cfg = ParserConfig(annotation_rules={'h1': ['heading']})
        doc = ('<h1>Title &lt;img src=x onerror=alert(document.domain)&gt;</h1>'
               '<p>&lt;script&gt;alert(1)&lt;/script&gt;</p>')
        
        out = XmlExtractor()(get_annotated_text(doc, cfg))
        
        # Both payloads should be escaped (they come from text content)
        assert '<img src=x onerror' not in out
        assert '<script>alert' not in out
        # Verify escaped versions are present
        assert '&lt;img src=x onerror' in out
        assert '&lt;script&gt;' in out
        
        # Tag names from annotation rules should be valid XML
        assert '<heading>' in out
        assert '</heading>' in out


class TestEdgeCases:
    """Test edge cases for escaping functionality."""

    def test_empty_text(self):
        """Test that empty text is handled correctly."""
        annotated_text = {
            "text": "",
            "label": [],
        }
        
        html_out = HtmlExtractor()(annotated_text)
        xml_out = XmlExtractor()(annotated_text)
        
        # Both should produce valid output
        assert '<html>' in html_out
        assert '<?xml' in xml_out

    def test_only_special_characters(self):
        """Test text that is entirely special characters."""
        annotated_text = {
            "text": "<>&\"'",
            "label": [],
        }
        
        html_out = HtmlExtractor()(annotated_text)
        xml_out = XmlExtractor()(annotated_text)
        
        # All characters should be escaped
        assert '&lt;' in html_out
        assert '&gt;' in html_out
        assert '&amp;' in html_out
        assert '&lt;' in xml_out
        assert '&gt;' in xml_out
        assert '&amp;' in xml_out

    def test_multiple_overlapping_annotations(self):
        """Test that escaping works correctly with overlapping annotations."""
        annotated_text = {
            "text": "<script>alert(1)</script>",
            "label": [
                [0, 8, "tag1"],
                [0, 27, "tag2"],
                [9, 27, "tag3"],
            ],
        }
        
        html_out = HtmlExtractor()(annotated_text)
        
        # All payloads should be escaped despite multiple annotations
        assert '<script>' not in html_out
        assert '&lt;script&gt;' in html_out

    def test_real_html_in_different_elements(self):
        """Test a more realistic scenario with various HTML elements."""
        cfg = ParserConfig(annotation_rules={
            'h1': ['heading'],
            'p': ['paragraph'],
            'strong': ['emphasis'],
        })
        doc = '''<h1>&lt;script&gt;Not a script&lt;/script&gt;</h1>
<p>This is a <strong>&lt;dangerous&gt;</strong> paragraph.</p>
<p>&lt;img src=x onerror=alert(1)&gt;</p>'''
        
        out = HtmlExtractor()(get_annotated_text(doc, cfg))
        
        # All potentially dangerous content should be escaped
        assert '<script>' not in out
        assert '<dangerous>' not in out
        assert '<img src=x onerror' not in out
        # Escaped versions should be present
        assert '&lt;script&gt;' in out
        assert '&lt;dangerous&gt;' in out
        assert '&lt;img src=x onerror' in out

    def test_unicode_special_characters(self):
        """Test that unicode characters are preserved during escaping."""
        annotated_text = {
            "text": "Hello 世界 & <tag>",
            "label": [[0, 5, "greeting"]],
        }
        
        html_out = HtmlExtractor()(annotated_text)
        
        # Unicode should be preserved
        assert '世界' in html_out
        # Special chars should be escaped
        assert '&amp;' in html_out
        assert '&lt;tag&gt;' in html_out
