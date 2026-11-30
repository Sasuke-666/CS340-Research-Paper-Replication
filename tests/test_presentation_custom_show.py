"""Keep the complete editable deck while selecting a native six-slide live show."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from xml.etree import ElementTree as ET
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import export_presentation as presentation

P = presentation.PRES
RID = '{' + presentation.DOCREL + '}id'


class CustomShowTests(unittest.TestCase):
    def setUp(self):
        with ZipFile(ROOT / 'presentation/SLIDE_LAYOUT.pptx') as base:
            self.source = base.read('ppt/presentation.xml')
            self.properties = base.read('ppt/presProps.xml')

    def test_native_selection_resolves_six_slides_and_keeps_original_fourteen(self):
        source = ET.fromstring(self.source)
        changed, properties = presentation.custom_show_parts(self.source, self.properties)
        result = ET.fromstring(changed)
        self.assertEqual([dict(node.attrib) for node in source.find(P + 'sldIdLst')],
                         [dict(node.attrib) for node in result.find(P + 'sldIdLst')])
        self.assertEqual(len(result.find(P + 'sldIdLst')), 14)
        show = result.find(P + 'custShowLst/' + P + 'custShow')
        reference = ET.fromstring(properties).find(P + 'showPr/' + P + 'custShow')
        self.assertEqual(reference.get('id'), show.get('id'))
        ids = [node.get(RID) for node in result.find(P + 'sldIdLst')]
        self.assertEqual([ids.index(node.get(RID)) + 1 for node in show.find(P + 'sldLst')],
                         [1, 3, 5, 10, 11, 14])
        self.assertIsNone(ET.fromstring(properties).find(P + 'showPr/' + P + 'sldAll'))

    def test_export_and_pdf_copy_keep_editable_parts_and_every_page(self):
        with TemporaryDirectory() as temp:
            pptx, preview = Path(temp) / 'live.pptx', Path(temp) / 'all.pptx'
            presentation.export_pptx(pptx, 'a' * 40)
            presentation.all_slides_preview(pptx, preview)
            with ZipFile(pptx) as live, ZipFile(preview) as full, ZipFile(
                    ROOT / 'presentation/SLIDE_LAYOUT.pptx') as base:
                self.assertEqual(set(live.namelist()), set(base.namelist()))
                self.assertEqual(set(full.namelist()), set(live.namelist()))
                for name in live.namelist():
                    if name != 'ppt/presProps.xml':
                        self.assertEqual(full.read(name), live.read(name), name)
                    if name.startswith(('ppt/embeddings/', 'ppt/slides/charts/',
                                        'ppt/slideMasters/', 'ppt/slideLayouts/', 'ppt/theme/')):
                        self.assertEqual(live.read(name), base.read(name), name)
                properties = ET.fromstring(full.read('ppt/presProps.xml'))
                self.assertIsNotNone(properties.find(P + 'showPr/' + P + 'sldAll'))
                self.assertIsNone(properties.find(P + 'showPr/' + P + 'custShow'))

    def test_preserves_other_custom_shows_and_schema_order_without_duplicates(self):
        root = ET.fromstring(self.source)
        existing = ET.SubElement(root, P + 'custShowLst')
        other = ET.SubElement(existing, P + 'custShow', id='5', name='Other show')
        ET.SubElement(other, P + 'sldLst')
        before = ET.tostring(other)
        ET.SubElement(root, P + 'defaultTextStyle')
        changed, properties = presentation.custom_show_parts(ET.tostring(root), self.properties)
        changed, properties = presentation.custom_show_parts(changed, properties)
        root, properties = ET.fromstring(changed), ET.fromstring(properties)
        shows = root.find(P + 'custShowLst')
        self.assertEqual(len(shows), 2)
        self.assertEqual(ET.tostring(shows[0]), before)
        self.assertEqual(shows[1].get('id'), '6')
        self.assertLess(list(root).index(shows), list(root).index(root.find(P + 'defaultTextStyle')))
        self.assertEqual(len(properties.findall(P + 'showPr')), 1)
        self.assertLess(list(properties).index(properties.find(P + 'showPr')),
                        list(properties).index(properties.find(P + 'extLst')))

    def test_rejects_out_of_range_duplicate_and_missing_relationships(self):
        for numbers in ((), (0,), (15,), (1, 1)):
            with self.subTest(numbers=numbers), self.assertRaises(ValueError):
                presentation.custom_show_parts(self.source, self.properties, numbers)
        root = ET.fromstring(self.source)
        del root.find(P + 'sldIdLst')[0].attrib[RID]
        with self.assertRaises(ValueError):
            presentation.custom_show_parts(ET.tostring(root), self.properties)


if __name__ == '__main__':
    unittest.main()
