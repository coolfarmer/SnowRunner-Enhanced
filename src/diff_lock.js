'use strict';

// Keep the diff lock through neutral. Ported from No Auto Reverse 1.6
// (github.com/trashbag88/snowrunner-no-auto-reverse, MIT).
//
// A few milliseconds after a shift into, within or out of neutral, the gearbox
// calls Vehicle::SetDiffLock(false). Only that request is refused. Every other
// call, including the player's own diff lock button, reaches the original
// setter. The guard fixes the offsets used here: diff mode at vehicle+0xE8
// (0 = switchable), transmission at vehicle+0x68, lock flag at transmission+0x4A.
// The AUTO gearbox clears the flag directly when it picks a gear; that game
// rule is left alone.
const DIFF_LOCK_NEUTRAL_WINDOW_MS = 150;

function makeVehicleDiffLock(profile, reverse, clock = () => Date.now()) {
    const setter = Process.mainModule.base.add(profile.setDiffLockRva);
    const guard = profile.guards[0].hex;
    function verify() {
        const bytes = new Uint8Array(setter.readByteArray(guard.length / 2));
        if (!bytes.every((value, i) => value === parseInt(guard.slice(i*2,i*2+2),16)))
            throw Error('Unsupported SetDiffLock function');
    }
    verify();
    const counts = {neutralShifts:0, kept:0, unknown:0};
    const original = new NativeFunction(setter, 'void', ['pointer','uint8']);
    let neutralAt = null, enabled = false, fault = null;

    // Called by the ShiftGear owner for every request that reaches the game.
    function observeShift(vehicle, gear) {
        const transmission = vehicle.add(0x68).readPointer();
        if (gear === 0 || transmission.add(0x70).readS32() === 0 || transmission.add(0x74).readS32() === 0) {
            neutralAt = clock();
            counts.neutralShifts++;
        }
    }
    const replacement = new NativeCallback((vehicle, on) => {
        if (on === 0 && neutralAt !== null && clock() - neutralAt <= DIFF_LOCK_NEUTRAL_WINDOW_MS) {
            try {
                if (vehicle.add(0xe8).readS32() === 0 && vehicle.add(0x68).readPointer().add(0x4a).readU8() === 1) {
                    counts.kept++;
                    return;
                }
            } catch (_) { counts.unknown++; }
        }
        original(vehicle, on);
    }, 'void', ['pointer','uint8']);

    function set(value) {
        if (fault) throw Error(fault);
        if (enabled === value) return;
        try {
            if (value) {
                verify();
                Interceptor.replace(setter, replacement);
                Interceptor.flush();
                reverse.observe(observeShift);
            } else {
                reverse.observe(null);
                Interceptor.revert(setter);
                Interceptor.flush();
                neutralAt = null;
            }
            enabled = value;
        } catch (error) {
            fault = String(error);
            try { reverse.observe(null); } catch (_) {}
            try { Interceptor.revert(setter); Interceptor.flush(); } catch (_) {}
            throw error;
        }
    }
    return {
        set,
        status() { return {keepDiffLock:enabled, ...counts, fault}; }
    };
}
