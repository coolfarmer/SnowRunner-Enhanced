"""Keep the diff lock through neutral: run the real setter bytes behind the filter."""
from copy import deepcopy
import json
from pathlib import Path
import sys
import unittest
from native_host import NativeDevice

ROOT = Path(__file__).resolve().parents[1]
PROFILE = json.loads((ROOT / 'src/diff-lock-profile.json').read_text())
sys.path.insert(0, str(ROOT / 'src'))
from compatibility import compile_signatures, find_matches, resolve_profile, IncompatibleError

FIXTURE = r'''
const base = Memory.alloc(Process.pageSize);
Memory.protect(base, Process.pageSize, 'rwx');
// ShiftGear stand-in: return the requested gear. The setter is the reference code.
base.add(16).writeByteArray([0x89, 0xd0, 0xc3]);
base.add(64).writeByteArray(REFERENCE.guards[0].hex.match(/../g).map(x => parseInt(x, 16)));
const vehicle = Memory.alloc(0x100), transmission = Memory.alloc(0x100);
vehicle.add(0x68).writePointer(transmission);
transmission.add(0x30).writePointer(vehicle);
const replaced = {}, events = [];
const intercept = {
    replace(p, cb) { if (failReplace) throw Error('Rejected hook'); replaced[p.sub(base).toInt32()] = cb; events.push('replace:' + p.sub(base).toInt32()); },
    revert(p) { delete replaced[p.sub(base).toInt32()]; events.push('revert:' + p.sub(base).toInt32()); },
    flush() {}
};
let now = 1000, failReplace = false;
const api = (function(Process, Interceptor) {
    VEHICLE_SOURCE
    DIFF_LOCK_SOURCE
    return {makeVehicleReverse, makeVehicleDiffLock};
})({mainModule: {base}}, intercept);
const reverse = api.makeVehicleReverse({shiftGearRva: 16, guards: [{name: 'shift_gear', rva: 16, hex: '89d0c3'}]});
const profile = {...REFERENCE, setDiffLockRva: 64, guards: [{...REFERENCE.guards[0], rva: 64}]};
let lock = null;
function call(offset, ret, args, ...values) {
    const target = replaced[offset] || base.add(offset);
    return new NativeFunction(target, ret, args)(...values);
}
rpc.exports = {
    create(mutate) {
        if (mutate) base.add(64 + 15).writeU8(0x4b);
        lock = api.makeVehicleDiffLock(profile, reverse, () => now);
        return true;
    },
    setup(state) {
        vehicle.add(0xe8).writeS32(state.mode ?? 0);
        transmission.add(0x3c).writeU8(state.auto ?? 0);
        transmission.add(0x4a).writeU8(state.lock ?? 0);
        transmission.add(0x70).writeS32(state.gear ?? 2);
        transmission.add(0x74).writeS32(state.gear2 ?? state.gear ?? 2);
    },
    advance(ms) { now += ms; },
    shift(gear) { return call(16, 'uint8', ['pointer', 'int'], vehicle, gear); },
    setter(on) { call(64, 'void', ['pointer', 'uint8'], vehicle, on); return transmission.add(0x4a).readU8(); },
    keep(value) { lock.set(value); },
    reverse(value) { reverse.set(value); },
    fail() { failReplace = true; },
    state() {
        return {lock: lock?.status(), reverse: reverse.status(), events,
            hooked: Object.keys(replaced).map(Number).sort((a, b) => a - b)};
    }
};
'''


class DiffLockTests(unittest.TestCase):
    def setUp(self):
        self.device = NativeDevice()
        self.pid = self.device.spawn(None)
        source = (FIXTURE.replace('VEHICLE_SOURCE', (ROOT / 'src/vehicle.js').read_text())
                  .replace('DIFF_LOCK_SOURCE', (ROOT / 'src/diff_lock.js').read_text()))
        self.script = self.device.create_script('const REFERENCE=' + json.dumps(PROFILE) + ';\n' + source)
        self.script.load()
        self.api = self.script.exports_sync

    def tearDown(self):
        self.script.unload()
        self.device.kill(self.pid)

    def test_default_off_installs_nothing(self):
        self.api.create(False)
        self.assertEqual(self.api.state()['hooked'], [])
        self.api.setup(dict(lock=1, gear=0))
        self.assertEqual(self.api.shift(0), 0)
        self.assertEqual(self.api.setter(0), 0)

    def test_refuses_only_the_neutral_switch_off(self):
        self.api.create(False)
        self.api.keep(True)
        self.assertEqual(self.api.state()['hooked'], [16, 64])
        self.api.setup(dict(lock=1, gear=2))
        self.assertEqual(self.api.shift(0), 0)
        self.api.advance(10)
        self.assertEqual(self.api.setter(0), 1)
        # Shifting out of neutral: the request is a gear, the truck still reads N.
        self.api.setup(dict(lock=1, gear=0, gear2=0))
        self.assertEqual(self.api.shift(3), 3)
        self.api.advance(150)
        self.assertEqual(self.api.setter(0), 1)
        status = self.api.state()['lock']
        self.assertEqual((status['neutralShifts'], status['kept'], status['unknown']), (2, 2, 0))

    def test_player_switch_off_and_late_requests_reach_the_game(self):
        self.api.create(False)
        self.api.keep(True)
        self.api.setup(dict(lock=0, gear=2))
        self.assertEqual(self.api.setter(1), 1)
        self.assertEqual(self.api.setter(0), 0)
        self.api.setup(dict(lock=1, gear=2))
        self.api.shift(0)
        self.api.advance(151)
        self.assertEqual(self.api.setter(0), 0)
        self.api.setup(dict(lock=1, gear=2))
        self.api.shift(4)
        self.assertEqual(self.api.setter(0), 0)
        self.assertEqual(self.api.state()['lock']['kept'], 0)

    def test_game_diff_modes_are_unchanged(self):
        self.api.create(False)
        self.api.keep(True)
        for mode in (1, 2):
            with self.subTest(mode=mode):
                self.api.setup(dict(mode=mode, lock=1, gear=2))
                self.api.shift(0)
                self.assertEqual(self.api.setter(0), 1)
                self.api.setup(dict(mode=mode, lock=0, gear=2))
                self.assertEqual(self.api.setter(1), 0)
        self.assertEqual(self.api.state()['lock']['kept'], 0)

    def test_disabling_restores_both_functions_and_shares_shift_gear(self):
        self.api.create(False)
        self.api.keep(True)
        self.api.keep(False)
        self.assertEqual(self.api.state()['hooked'], [])
        self.api.reverse(False)
        self.api.keep(True)
        self.api.keep(False)
        state = self.api.state()
        # The reverse option still owns ShiftGear after the observer leaves.
        self.assertEqual(state['hooked'], [16])
        self.assertFalse(state['reverse']['automaticReverse'])
        self.assertIsNone(state['reverse']['fault'])
        self.api.reverse(True)
        self.assertEqual(self.api.state()['hooked'], [])

    def test_blocked_auto_reverse_is_not_a_neutral_shift(self):
        self.api.create(False)
        self.api.reverse(False)
        self.api.keep(True)
        self.api.setup(dict(auto=1, lock=1, gear=1))
        self.assertEqual(self.api.shift(-1), 0)
        self.assertEqual(self.api.state()['reverse']['blocked'], 1)
        self.assertEqual(self.api.state()['lock']['neutralShifts'], 0)

    def test_changed_setter_is_rejected(self):
        with self.assertRaisesRegex(Exception, 'Unsupported SetDiffLock function'):
            self.api.create(True)

    def test_failed_hook_reports_a_fault_and_leaves_no_observer(self):
        self.api.create(False)
        self.api.fail()
        with self.assertRaisesRegex(Exception, 'Rejected hook'):
            self.api.keep(True)
        state = self.api.state()
        self.assertEqual(state['hooked'], [])
        self.assertIn('Rejected hook', state['lock']['fault'])


class DiffLockSignatureTests(unittest.TestCase):
    def setUp(self):
        self.signatures = compile_signatures(PROFILE)

    def image(self, start, code):
        return [(start, b'\xcc' * 64 + code + b'\xcc' * 64)]

    def resolve(self, segments):
        matches = {s['name']: find_matches(s, segments, lambda *_: b'') for s in self.signatures}
        sections = [{'rva': segments[0][0], 'size': len(segments[0][1]), 'readable': True, 'executable': True}]
        return resolve_profile(PROFILE, self.signatures, matches, sections)

    def test_guard_keeps_every_offset_exact(self):
        self.assertTrue(all(self.signatures[0]['mask']))

    def test_relocated_setter_is_found(self):
        code = bytes.fromhex(PROFILE['guards'][0]['hex'])
        resolved, details = self.resolve(self.image(0x200000, code))
        self.assertEqual(resolved['setDiffLockRva'], 0x200040)
        self.assertEqual(details['relocatedGuards'], 1)

    def test_changed_or_duplicate_setter_disables_the_option(self):
        code = bytes.fromhex(PROFILE['guards'][0]['hex'])
        changed = bytearray(code)
        changed[15] = 0x4b  # different lock field
        for segments in (self.image(0x200000, bytes(changed)),
                         self.image(0x200000, code + b'\xcc' * 8 + code)):
            with self.subTest(size=len(segments[0][1])):
                with self.assertRaises(IncompatibleError):
                    self.resolve(segments)


if __name__ == '__main__':
    unittest.main()
