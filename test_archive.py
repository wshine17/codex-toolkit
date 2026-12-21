import unittest, tempfile, time, os
from pathlib import Path
import archive as a
from maintenance import candidates

class Test(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name).resolve()

    def test_versions(self):
        dest=a.folder(self.root,['dir'])
        src=self.root/'demo.txt'
        src.write_text('abc')
        h=a.validate(src,False)
        self.assertEqual(a.copy_one(src,dest,h)[0],'已复制')
        self.assertEqual(a.copy_one(src,dest,h)[0],'已有')
        src.write_text('changed')
        self.assertEqual(a.copy_one(src,dest,a.digest(src))[1].name,'demo_v02.txt')
        self.assertEqual((dest/src.name).read_text(),'abc')

    def test_exclusions(self):
        for name in ('简历.docx','verification.jpg','.env','data.zip','app.py','行程.pdf'):
            f=self.root/name
            f.write_text('xyz')
            with self.assertRaises(ValueError): a.validate(f,False)
        f=self.root/'sample.md'
        f.write_text('-----BEGIN PRIVATE KEY-----\n')
        with self.assertRaises(ValueError): a.validate(f,False)
        link=self.root/'alias.txt'
        link.symlink_to(f)
        with self.assertRaises(ValueError): a.validate(link,False)
        with self.assertRaises(ValueError): a.folder(self.root,['..'])

    def test_cache(self):
        c=self.root/'2026-01-01/project/work/swift-cache'
        c.mkdir(parents=True)
        (c/'notes.txt').touch()
        (c/'demo.pcm').touch()
        self.assertFalse(list(candidates(self.root,time.time())))
        self.assertEqual(list(candidates(self.root,time.time()+15*86400)),[c/'demo.pcm'])
        (c/'link').symlink_to(c/'notes.txt')
        self.assertFalse(list(candidates(self.root,time.time()+15*86400)))
