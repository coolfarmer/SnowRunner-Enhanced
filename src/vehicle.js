'use strict';

// ShiftGear semantics and transmission layout: github.com/dazza-bo/SR-NoAutoReverse.
// One replacement owns ShiftGear. It is installed while automatic reverse is
// off, or while another Vehicle option observes the shift requests that pass.
function makeVehicleReverse(profile) {
    const shift = Process.mainModule.base.add(profile.shiftGearRva);
    const guard = profile.guards[0].hex;
    function verify() {
        const bytes = new Uint8Array(shift.readByteArray(guard.length / 2));
        if (!bytes.every((value, i) => value === parseInt(guard.slice(i*2,i*2+2),16)))
            throw Error('Unsupported ShiftGear function');
    }
    verify();
    const counts = {blocked:0, manual:0, returnedToAuto:0, unknown:0};
    const original = new NativeFunction(shift, 'uint8', ['pointer','int']);
    let enabled = true, observer = null, replaced = false, fault = null;

    const filter = new NativeCallback((vehicle, gear) => {
        if (gear === -1 && !enabled) {
            try {
                const transmission = vehicle.add(0x68).readPointer();
                if (transmission.add(0x30).readPointer().equals(vehicle)) {
                    const auto = transmission.add(0x3c).readU8();
                    if (auto === 1) {
                        if (transmission.add(0x70).readS32() !== -1) {
                            counts.blocked++;
                            return 0;
                        }
                        counts.returnedToAuto++;
                        gear = 1;
                    } else if (auto === 0) counts.manual++;
                    else counts.unknown++;
                } else counts.unknown++;
            } catch (_) { counts.unknown++; }
        }
        // Observers only see requests that reach the game; they cannot change them.
        if (observer) { try { observer(vehicle, gear); } catch (_) {} }
        return original(vehicle, gear);
    }, 'uint8', ['pointer','int']);
    // The original bytes are verified before each installation. While the
    // replacement is installed they belong to the interceptor and are not reread.
    function sync(nextEnabled, nextObserver) {
        if (fault) throw Error(fault);
        const wanted = !nextEnabled || nextObserver !== null;
        try {
            if (wanted && !replaced) { verify(); Interceptor.replace(shift, filter); }
            else if (!wanted && replaced) Interceptor.revert(shift);
            Interceptor.flush();
        } catch (error) {
            fault = String(error);
            throw error;
        }
        replaced = wanted; enabled = nextEnabled; observer = nextObserver;
    }
    return {
        set(value) {
            if (fault) throw Error(fault);
            if (enabled !== value) sync(value, observer);
        },
        observe(callback) { sync(enabled, callback || null); },
        status() { return {automaticReverse:enabled, ...counts, fault}; }
    };
}
