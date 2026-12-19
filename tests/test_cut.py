import sys,tempfile,unittest
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/"skills/video-director-cn/scripts"))
import cut

class CutTest(unittest.TestCase):
    def test_example(self):
        data=cut.read_shots(root/"example/shots.csv")
        self.assertEqual([r["end"] for r in data],[120,300,450])
        self.assertIn("00:00:10,000 --> 00:00:15,000",cut.subtitles(data))
        for r in data: self.assertTrue(cut.asset(root/"example",r["asset"]).is_file())
    def test_invalid(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/"in.csv"
            for start in ["1.9","2.1","NaN","-1","inf"]:
                p.write_text(",".join(cut.FIELDS)+f"\n0,2,hi,book,01.png,photo\n{start},3,,read,02.png,photo\n",encoding="utf8")
                with self.assertRaises(ValueError): cut.read_shots(p)
            (Path(td)/"shots").mkdir()
            (Path(td)/"other.jpg").touch()
            with self.assertRaises(ValueError):cut.asset(Path(td)/"shots","../other.jpg")
    def test_silent_shot(self):
        s=cut.subtitles([{"start":0,"end":30,"caption":""},{"start":30,"end":60,"caption":"好"}])
        self.assertTrue(s.startswith("1\n00:00:01,000"))
        self.assertEqual(cut.stamp(108001),"01:00:00,033")

if __name__=="__main__": unittest.main()