import unittest
import xml.etree.ElementTree as ET

import build_repo as b

RAW = "https://raw.githubusercontent.com/macsatcom/Lyrion_FM_Radio/main/repo.xml"
REL = "https://github.com/macsatcom/Lyrion_MQTT/releases/latest/download/repo.xml"


def repo(*plugins):
    body = "".join(
        f'<plugin name="{n}" version="{v}"><url>https://github.com/macsatcom/{r}/x.zip</url>'
        f'<title lang="DA">æøå</title></plugin>'
        for n, v, r in plugins
    )
    return f'<?xml version="1.0"?><extensions><plugins>{body}</plugins></extensions>'


class ParseSources(unittest.TestCase):
    def test_ignores_blank_and_comments(self):
        self.assertEqual(b.parse_sources(f"# hi\n\n {RAW} \n# x\n{REL}\n"), [RAW, REL])


class RepoKey(unittest.TestCase):
    def test_raw_and_release_urls(self):
        self.assertEqual(b.repo_key(RAW), "macsatcom/lyrion_fm_radio")
        self.assertEqual(b.repo_key(REL), "macsatcom/lyrion_mqtt")


class Merge(unittest.TestCase):
    def test_combines_sorted_and_keeps_content(self):
        results = {
            RAW: b.extract_plugins(repo(("FMRadio", "1.06", "Lyrion_FM_Radio"))),
            REL: b.extract_plugins(repo(("LyrionMQTT", "0.1.2", "Lyrion_MQTT"))),
        }
        plugins, warnings = b.merge(results, [])
        self.assertEqual([p.get("name") for p in plugins], ["FMRadio", "LyrionMQTT"])
        self.assertEqual(warnings, [])
        out = b.render(plugins)
        ET.fromstring(out.encode())
        self.assertIn("æøå", out)

    def test_failed_source_falls_back_to_previous(self):
        previous = b.extract_plugins(repo(("LyrionMQTT", "0.1.1", "Lyrion_MQTT"),
                                          ("FMRadio", "1.00", "Lyrion_FM_Radio")))
        results = {
            RAW: b.extract_plugins(repo(("FMRadio", "1.06", "Lyrion_FM_Radio"))),
            REL: None,
        }
        plugins, warnings = b.merge(results, previous)
        self.assertEqual({p.get("name"): p.get("version") for p in plugins},
                         {"FMRadio": "1.06", "LyrionMQTT": "0.1.1"})
        self.assertEqual(len(warnings), 1)

    def test_duplicate_name_keeps_highest_version(self):
        results = {
            RAW: b.extract_plugins(repo(("X", "1.9", "Lyrion_FM_Radio"))),
            REL: b.extract_plugins(repo(("X", "1.10", "Lyrion_MQTT"))),
        }
        plugins, _ = b.merge(results, [])
        self.assertEqual([p.get("version") for p in plugins], ["1.10"])


class ShaCheck(unittest.TestCase):
    def test_flags_placeholder_sha(self):
        import hashlib
        good = hashlib.sha1(b"zip").hexdigest()
        xml = ('<extensions><plugins>'
               f'<plugin name="Good" version="1"><url>u</url><sha>{good}</sha></plugin>'
               '<plugin name="Bad" version="1"><url>u</url><sha>0000000000000000000000000000000000000000</sha></plugin>'
               '</plugins></extensions>')
        self.assertEqual(b.sha_mismatches(b.extract_plugins(xml), lambda url: b"zip"), ["Bad"])


class Render(unittest.TestCase):
    def test_stable_output(self):
        p = b.extract_plugins(repo(("A", "1", "r")))
        self.assertEqual(b.render(p), b.render(p))


if __name__ == "__main__":
    unittest.main()
