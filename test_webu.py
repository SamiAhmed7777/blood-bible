import hashlib
import json
import unittest
from pathlib import Path

from import_webu import validate, native_map

class Webu(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(Path("data/webu.json").read_bytes())
        cls.lengths = json.loads(Path("data/books.json").read_bytes())["lengths"]

    def test_complete(self):
        validate(self.data, self.lengths)
        self.assertEqual(len(self.data["verses"]), 31103)
        self.assertTrue(Path("lib.blood").read_text().endswith(native_map(self.lengths)))

    def test_content(self):
        for file, digest in [
            ("webu", "b0a258a0fd4b47fea717a81afd64d650d5b7a3227742f539b0f3fbce38b8e6a9"),
            ("books", "2ba9381357b7303dd9f11cf5afffe28eae87027fbec6e050453af158a4ecbe9e")
        ]:
            self.assertEqual(hashlib.sha256(Path(f"data/{file}.json").read_bytes()).hexdigest(), digest)

    def test_damage(self):
        rows = self.data["verses"]
        for i in (0, 15000, len(rows)-1, next(j for j,v in enumerate(rows) if not v["text"])):
            for replacement in ([], [rows[i]]*2, [rows[i-1]],
                                [dict(rows[i],text=" ")]):
                with self.subTest(position=i, length=len(replacement)):
                    with self.assertRaises(ValueError):
                        validate(dict(verses=rows[:i]+replacement+rows[i+1:]), self.lengths)

if __name__ == "__main__":
    unittest.main()
