import io, unittest, zipfile
from analyzers import document

def docx(rels):
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w") as z:
        z.writestr("word/document.xml", "<w:document/>")
        z.writestr("word/_rels/settings.xml.rels", rels)
    return b.getvalue()

class DocumentTests(unittest.TestCase):
    def test_remote_template(self):
        d = document.analyze("a.docx", docx('<Relationships><Relationship Type="x/attachedTemplate" '
                             'Target="http://192.168.0.9/t.dotm" TargetMode="External"/></Relationships>'))
        self.assertEqual({f["title"] for f in d["findings"]}, {"External content reference", "Risky embedded link"})
    def test_clean(self):
        self.assertEqual(document.analyze("a.docx", docx("<Relationships/>"))["findings"], [])
    def test_rejects(self):
        for data in (b"", b"MZ-not-a-document", b"PK\x03\x04broken"):
            with self.assertRaises(ValueError):
                document.analyze("a.docx", data)

if __name__ == "__main__":
    unittest.main()
