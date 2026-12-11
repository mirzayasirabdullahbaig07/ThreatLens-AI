import unittest
from analyzers import url
from scoring import risk

class UrlTests(unittest.TestCase):
    def test_risky(self):
        _, f = url.inspect(url.normalize("http://user@192.168.1.5/login"))
        self.assertEqual(risk.assess(f)[1], "High Risk")
    def test_plain(self):
        self.assertEqual(url.inspect(url.normalize("example.com"))[1], [])
    def test_invalid(self):
        for bad in ("ftp://a.com", "hello", "http://a.com:99999"):
            with self.assertRaises(ValueError):
                url.normalize(bad)
    def test_ssrf_blocked(self):
        for u in ("http://127.0.0.1/", "http://169.254.169.254/", "http://[::1]/"):
            self.assertIn("Blocked", url.trace_redirects(u)[1])

if __name__ == "__main__":
    unittest.main()
