# Google Play on a rooted Hisense Touch

The Hisense Touch has no modem and reports an empty IMEI. Google rejects it, so Play sign-in fails and there is no GSF ID:

```
Checkin failed: invalid hardware identifier: "" is not a valid IMEI (expect 15 decimal digits)
```

**NoImei** is a small LSPosed module that reports "no IMEI" instead of an empty one, inside Google Play services only. It does not create a fake IMEI.

Tested on: HITV205N, Android 11, Magisk 27.0, LiteGapps Core v3.9 (arm64), LSPosed v1.9.2, Play services 26.45.

## Requirements

- Magisk root and USB debugging, with root granted to **Shell** in Magisk
- LiteGapps already installed
- A backup. If the phone stops booting, try Magisk safe mode (hold Volume Down while booting)

## Install

1. Disable the setup wizards. Google's crash-loops and breaks sign-in.

   ```sh
   adb shell su -c 'pm disable com.google.android.setupwizard'
   adb shell su -c 'pm disable com.google.android.pixel.setupwizard'
   ```

2. Turn on **Zygisk** in Magisk settings.

3. Remove Google Play services from the Magisk DenyList, and keep it off.

   ```sh
   adb shell su -c 'magisk --denylist rm com.google.android.gms'
   ```

4. Flash [LSPosed v1.9.2 (Zygisk)](https://github.com/LSPosed/LSPosed/releases/download/v1.9.2/LSPosed-v1.9.2-7024-zygisk-release.zip) in Magisk → Modules.

5. Install NoImei and reboot.

   ```sh
   adb install NoImei.apk
   adb reboot
   ```

6. Open LSPosed from its notification → Modules → NoImei. Enable it and tick only **Google Play services**. Reboot again.

7. Sign in to Google Play. If it says the device is not certified, register its GSF ID at <https://www.google.com/android/uncertified> and reboot.

LSPosed may show "Partially activated". NoImei still works.

## Check

```sh
adb shell 'logcat -c; su -c "am broadcast -a android.server.checkin.CHECKIN_NOW -p com.google.android.gms"; sleep 40; logcat -d | grep Checkin'
```

You should see `Checkin Succeeded`.

## Undo

```sh
adb uninstall local.noimei
adb shell su -c 'pm enable com.google.android.setupwizard'
adb shell su -c 'pm enable com.google.android.pixel.setupwizard'
```

Then remove LSPosed in Magisk and restore your Zygisk and DenyList settings.

## Build

`module/build.sh` needs a JDK, `aapt`, `openssl`, `python3`, `curl` and the phone on adb. Each build uses a new signing key, so uninstall the old APK first.
