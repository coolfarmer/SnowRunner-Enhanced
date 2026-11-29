import json
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
HOST = ROOT/'build/native/settings-host.exe'


@unittest.skipUnless(HOST.exists(), 'Build native host first')
class NativeSettingsTests(unittest.TestCase):
    def test_restart_roundtrip_default_reset_and_invalid_data(self):
        with tempfile.TemporaryDirectory(dir=ROOT/'build/tmp') as folder:
            path = Path(folder)/'SnowRunnerEnhanced.settings.json'
            def run(value=None):
                args = [str(HOST), folder+'\\']
                if value is not None:
                    args.append(json.dumps(value))
                return json.loads(subprocess.check_output(args, text=True))
            self.assertEqual(run()['value'], 50)
            self.assertEqual(run()['panning'], 50)
            self.assertFalse(run()['truckStorageSearch'])
            for value in [0,75,100,50]:
                self.assertEqual(run(dict(schemaVersion=1,zoomSensitivity=value))['saved'], 1)
                self.assertEqual(run()['value'], value)
                self.assertEqual(run()['panning'], 50)
                self.assertFalse(run()['truckStorageSearch'])
            # Upgrade an existing preview.18 file without changing its zoom.
            path.write_text('{"schemaVersion":1,"zoomSensitivity":75}')
            self.assertEqual((run()['value'], run()['panning']), (75, 50))
            for zoom, panning in [(75,0),(100,25),(0,100),(50,50)]:
                self.assertEqual(run(dict(schemaVersion=2,zoomSensitivity=zoom,panningSensitivity=panning))['saved'], 1)
                self.assertEqual((run()['value'], run()['panning']), (zoom, panning))
                self.assertEqual(json.loads(path.read_text())['schemaVersion'], 7)
                self.assertFalse(run()['keepNorthUp'])
                self.assertFalse(run()['truckStorageSearch'])
            for locked in [True, False]:
                self.assertEqual(run(dict(schemaVersion=3, zoomSensitivity=75, panningSensitivity=25, keepNorthUp=locked))['saved'], 1)
                self.assertEqual(run()['keepNorthUp'], locked)
                self.assertFalse(run()['truckStorageSearch'])
            self.assertTrue(run()['automaticReverse'])
            for reverse in (False, True, False):
                self.assertEqual(run(dict(schemaVersion=4, zoomSensitivity=75, panningSensitivity=25, keepNorthUp=True, automaticReverse=reverse))['saved'], 1)
                self.assertEqual(run()['automaticReverse'], reverse)
                self.assertTrue(run()['keepNorthUp'])
            self.assertFalse(run()['truckStorageSearch'])
            for search in (False, True, False):
                data = dict(schemaVersion=5, zoomSensitivity=75, panningSensitivity=25,
                            keepNorthUp=True, automaticReverse=False, truckStorageSearch=search)
                self.assertEqual(run(data)['saved'], 1)
                current = run()
                self.assertEqual(current['truckStorageSearch'], search)
                self.assertFalse(current['automaticReverse'])
                self.assertEqual((current['value'], current['panning']), (75,25))
                self.assertTrue(current['keepNorthUp'])
            self.assertFalse(run()['freezeGameTime'])
            data = dict(schemaVersion=6, zoomSensitivity=75, panningSensitivity=25,
                        keepNorthUp=True, automaticReverse=False, truckStorageSearch=True, freezeGameTime=True)
            self.assertEqual(run(data)['saved'], 1)
            self.assertTrue(run()['freezeGameTime'])
            self.assertTrue(run()['truckStorageSearch'])
            before = path.read_bytes()
            for invalid in (None, 1, 'true'):
                data['freezeGameTime'] = invalid
                self.assertEqual(run(data)['saved'], 0)
                self.assertEqual(path.read_bytes(), before)
            data['freezeGameTime'] = True
            self.assertFalse(run()['keepDiffLock'])
            diff = dict(data, schemaVersion=7, keepDiffLock=True)
            self.assertEqual(run(diff)['saved'], 1)
            self.assertTrue(run()['keepDiffLock'])
            self.assertTrue(run()['freezeGameTime'])
            self.assertEqual(json.loads(path.read_text())['keepDiffLock'], True)
            before = path.read_bytes()
            for invalid in (None, 1, 'true'):
                diff['keepDiffLock'] = invalid
                self.assertEqual(run(diff)['saved'], 0)
                self.assertEqual(path.read_bytes(), before)
            # A schema-6 file predates the option and turns it off.
            self.assertEqual(run(data)['saved'], 1)
            self.assertFalse(run()['keepDiffLock'])
            before = path.read_bytes()
            for invalid in (None, 1, 'true'):
                data['truckStorageSearch'] = invalid
                self.assertEqual(run(data)['saved'], 0)
                self.assertEqual(path.read_bytes(), before)
            for value in [-1,101,1.5,'75',True,None]:
                self.assertEqual(run(dict(schemaVersion=1,zoomSensitivity=value))['saved'], 0)
                self.assertEqual(run(dict(schemaVersion=2,zoomSensitivity=75,panningSensitivity=value))['saved'], 0)
                self.assertEqual(path.read_bytes(), before)
            for invalid in [1,'true',None]:
                self.assertEqual(run(dict(schemaVersion=3,zoomSensitivity=75,panningSensitivity=50,keepNorthUp=invalid))['saved'], 0)
                self.assertEqual(path.read_bytes(), before)
            for data in ['broken', '{}', '[]', '{"schemaVersion":2,"zoomSensitivity":75}',
                         '{"schemaVersion":1,"zoomSensitivity":75,"extra":1}', 'x'*2048]:
                path.write_text(data)
                state = run()
                self.assertEqual(state['value'], 50)
                self.assertEqual(state['panning'], 50)
                self.assertEqual(state['state'], 'invalid-file')
                self.assertFalse(state['truckStorageSearch'])

    def test_failed_replace_preserves_existing_destination(self):
        with tempfile.TemporaryDirectory(dir=ROOT/'build/tmp') as folder:
            path = Path(folder)/'SnowRunnerEnhanced.settings.json'
            path.mkdir()
            result = json.loads(subprocess.check_output([str(HOST), folder+'\\',
                '{"schemaVersion":1,"zoomSensitivity":75}'], text=True))
            self.assertEqual(result['saved'], 0)
            self.assertEqual(result['state'], 'write-error')
            self.assertTrue(path.is_dir())
            self.assertFalse((Path(folder)/'SnowRunnerEnhanced.settings.tmp').exists())


if __name__ == '__main__':
    unittest.main()
