# Google Play on a rooted Hisense Touch

How Google Play sign-in was made to work on one Hisense Touch (HITV205N, the e-ink music player). Google check-in, which kept failing before, now succeeds, including after a reboot. Chrome and YouTube Music work.

**In short:** the Touch has no modem, but reports its IMEI as an empty string instead of "none". Google check-in rejects that, so the device gets no GSF ID and cannot sign in. A small LSPosed module, **NoImei**, turns the empty string into `null` inside Google Play services only. It never makes up an IMEI.

## Tested setup

| | |
|---|---|
| Device | Hisense Touch HITV205N, Android 11 (SDK 30), arm64, no modem |
| Root | Unlocked bootloader, Magisk 27.0 |
| Google apps | LiteGapps Core v3.9, arm64, Android 11 (already installed as a Magisk module) |
| Framework | LSPosed v1.9.2 (7024), Zygisk build |
| Play services | 26.45.31 |

Tested on one device. Back up first: a bad Zygisk module can stop the phone booting. If that happens, try Magisk safe mode (hold Volume Down while booting). If adb root is reachable, run `adb shell su -c 'touch /data/adb/modules/zygisk_lsposed/disable'` and reboot.

## Do you have this problem?

- Play sign-in fails, or a GSF ID app says it cannot get the ID.
- The log shows the rejected check-in:

```sh
adb shell 'logcat -c; su -c "am broadcast -a android.server.checkin.CHECKIN_NOW -p com.google.android.gms"; sleep 40; logcat -d | grep Checkin'
```

```
invalid hardware identifier: "" is not a valid IMEI (expect 15 decimal digits)
```

If your log has a different error, this module will probably not help.

## Fix

You need USB debugging on, and root granted to **Shell** in Magisk.

**1. Disable the setup wizards.** Google's one crash-looped during sign-in (`SecurityException: WifiService: Permission denied`). The Pixel one was disabled as well.

```sh
adb shell su -c 'pm disable com.google.android.setupwizard'
adb shell su -c 'pm disable com.google.android.pixel.setupwizard'
```

**2. Turn on Zygisk** in Magisk's settings.

**3. Take Google Play services off the Magisk DenyList.** Zygisk modules cannot load into apps on the list, so it must stay off. Save the old list first:

```sh
adb shell su -c 'magisk --denylist ls' > denylist-backup.txt
adb shell su -c 'magisk --denylist rm com.google.android.gms'
```

**4. Install LSPosed.** Get the [v1.9.2 Zygisk zip](https://github.com/LSPosed/LSPosed/releases/download/v1.9.2/LSPosed-v1.9.2-7024-zygisk-release.zip) and flash it in Magisk → Modules. SHA-256 of the file used:

```
0ebc6bcb465d1c4b44b7220ab5f0252e6b4eb7fe43da74650476d2798bb29622
```

**5. Install NoImei**, then reboot.

```sh
sha256sum -c SHA256SUMS
adb install NoImei.apk
adb reboot
```

**6. Enable it.** Open LSPosed from its notification, or with the command below. Go to Modules → NoImei, turn on **Enable module**, and tick only **Google Play services**.

```sh
adb shell su -c 'am start -c org.lsposed.manager.LAUNCH_MANAGER com.android.shell/.BugreportWarningActivity'
```

**7. Restart Play services and check in again.**

```sh
adb shell 'su -c "am force-stop com.google.android.gms"; sleep 8; logcat -c; su -c "am broadcast -a android.server.checkin.CHECKIN_NOW -p com.google.android.gms"; sleep 45; logcat -d | grep Checkin'
adb shell su -c 'cat /data/adb/lspd/log/modules_*.log' | grep NoImei
```

Expected:

```
Checkin Succeeded: https://android.googleapis.com/checkin
Checkin Operation finished with result: SUCCESS
NoImei: empty getImei -> null in com.google.android.gms
```

**8. Sign in to Play.** If it says the device is not Play Protect certified, get the GSF ID with an app, register it at <https://www.google.com/android/uncertified>, and reboot. (Whether this step was needed here was not checked.)

## Notes

- **Play services update:** 24.06 was updated to 26.45 before the fix. The update alone did not help, and whether the module works with the older version was not tested.
- **Chrome:** version 158 was installed from Aurora Store, before Play worked.
- **LSPosed says "Partially activated" / "SEPolicy is not loaded properly".** NoImei worked anyway.
- **Play Integrity:** turning Zygisk on also made the already installed Play Integrity Fix v17.3 load. Integrity checks and banking apps were not tested.
- **Gboard:** if Hisense's own keyboard appears in password fields, turn off Settings → System & Updates → Languages & input → **Safe inputmethod**.

## What did not work

Each was tried for the empty-IMEI error, then undone:

- Revoking `READ_PHONE_STATE` from Play services
- Denying it `READ_PRIVILEGED_PHONE_STATE` in the privapp permission XML
- Turning off its `enable_lowest_imei` flag
- Clearing or deleting `persist.radio.multisim.config`
- An overlay setting `config_mobile_data_capable` to false
- Disabling, killing or restarting `com.android.phone`

## Build it yourself

`module/build.sh` (needs a JDK, `aapt`, `openssl`, `python3`, `curl`, and the phone on adb) writes `module/build/out/NoImei.apk`. It makes a new signing key each time, so uninstall the old one first: `adb uninstall local.noimei`.

The hook is in [Hook.java](module/src/local/noimei/Hook.java).

## Undo

Disable NoImei in LSPosed, `adb uninstall local.noimei`, remove LSPosed in Magisk, add back what was in `denylist-backup.txt`, and run `pm enable` on the two setup wizards. Play sign-in will likely break again.
