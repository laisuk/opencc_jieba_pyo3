import unittest

from opencc_jieba_pyo3 import OpenCC, Token
from opencc_jieba_pyo3.opencc_jieba_pyo3 import OpenCC as NativeOpenCC


class TestTokenize(unittest.TestCase):
    def test_exact_offsets(self):
        cc = OpenCC()
        text = "𠀀\0\r\n"
        expected = [Token(0, 1, 0, 4), Token(1, 2, 4, 5), Token(2, 4, 5, 7)]
        for mode in ("DEFAULT", "SeArCh"):
            for hmm in (False, True):
                with self.subTest(mode=mode, hmm=hmm):
                    tokens = cc.tokenize(text, mode, hmm)
                    self.assertEqual(tokens, expected)
                    self.assertEqual(cc.tokenize("", mode, hmm), [])
                    self.assertTrue(all(type(t) is Token for t in tokens))
                    self.assertEqual([text[t.start:t.end] for t in tokens],
                                     ["𠀀", "\0", "\r\n"])
        raw = NativeOpenCC().tokenize(text)
        self.assertEqual(raw, expected)
        self.assertTrue(all(type(t) is tuple for t in raw))
        with self.assertRaises(AttributeError):
            setattr(expected[0], "start", 2)
        for mode in ("full", "cut", "", " default"):
            with self.assertRaises(ValueError):
                cc.tokenize("", mode)

    def test_search_order_and_overlap(self):
        cc = OpenCC()
        for hmm in (False, True):
            self.assertEqual(cc.tokenize("清华大学", "default", hmm),
                             [Token(0, 4, 0, 12)])
            self.assertEqual(cc.tokenize("清华大学", "search", hmm), [
                Token(0, 2, 0, 6), Token(1, 3, 3, 9),
                Token(2, 4, 6, 12), Token(0, 4, 0, 12),
            ])

    def test_offsets_and_dispatch_boundaries(self):
        cc = OpenCC()
        cc.load_user_dict_entries([{"word": "甲-乙", "freq": 100000, "tag": "nz"}])
        sample = "南京市长江大桥與軟體，甲-乙 WES-5.4.5 C++ C# foo_bar api-v2 Rust-1.75.0\r\n𠀀🙂\t!"
        for size in (len(sample.encode("utf-8")), 16383, 16384, 16385):
            text = sample * (size // len(sample.encode("utf-8")))
            text += "x" * (size - len(text.encode("utf-8")))
            encoded = text.encode("utf-8")
            self.assertEqual(len(encoded), size)
            offsets = [0]
            for char in text:
                offsets.append(offsets[-1] + len(char.encode("utf-8")))
            for mode in ("default", "search"):
                for hmm in (False, True):
                    with self.subTest(size=size, mode=mode, hmm=hmm):
                        tokens = cc.tokenize(text, mode, hmm)
                        words = [text[t.start:t.end] for t in tokens]
                        legacy = (cc.jieba_cut(text, hmm) if mode == "default"
                                  else cc.jieba_cut_for_search(text, hmm))
                        self.assertEqual(words, legacy)
                        self.assertIn("甲-乙", words)
                        for token, word in zip(tokens, words):
                            self.assertEqual(token.byte_start, offsets[token.start])
                            self.assertEqual(token.byte_end, offsets[token.end])
                            self.assertEqual(encoded[token.byte_start:token.byte_end].decode("utf-8"), word)
                        self.assertEqual(any(b.start < a.end for a, b in zip(tokens, tokens[1:])),
                                         mode == "search")
                        if mode == "default":
                            self.assertEqual("".join(words), text)
                            self.assertEqual(tokens[0].start, 0)
                            self.assertEqual(tokens[-1].end, len(text))
                            self.assertTrue(all(a.end == b.start for a, b in zip(tokens, tokens[1:])))


if __name__ == "__main__":
    unittest.main()
