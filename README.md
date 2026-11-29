# Brightness

A small Android app that sets the system screen brightness to an exact number (**0–255**). You can use the app's screen, or a broadcast from Tasker, adb or a shell.

- Works on Android 6.0 (API 23) through Android 17 (targetSdk 37); verified on Android 17.
- Built without Android Studio, Gradle or the Android SDK manager. It uses Ubuntu's packaged tools, so it builds on arm64 Linux (e.g. Ubuntu in PRoot on a phone).

## Usage

1. Install `Brightness.apk`.
2. Open **Brightness** and tap **Grant 'Modify system settings'**, then turn the toggle on. You only do this once.
3. Enter a number from 0 to 255 and tap **Set**, or drag the slider.

Setting a value switches auto-brightness off, so the system doesn't override it.

### From Tasker, adb or a shell

```bash
am broadcast -n brightness.app/.BrightnessReceiver -a brightness.SET --ei level 120
```
`level` may be an int (`--ei`) or a string (`--es`). Values are clamped to 0–255. Use the explicit `-n` component: Android doesn't deliver implicit broadcasts to manifest receivers.

## Building

### Toolchain (Ubuntu, one time)

```bash
apt-get install -y default-jdk-headless aapt dalvik-exchange zipalign apksigner android-sdk-platform-23
apt-get install -y python3-pil   # only to regenerate the icon
```

### Build

```bash
./build.sh                                   # → Brightness.apk
KEYSTORE=/path/to/debug.keystore ./build.sh  # use a key stored somewhere else
```

Steps: `aapt` (resources) → `javac --release 8` against API 23 `android.jar` → `dalvik-exchange` (dex) → `zipalign` → `apksigner`.

### Signing key

The keystore is **not in the repo** (`*.keystore` is git-ignored). `build.sh` reads it from `/sdcard/Download/debug.keystore` by default and stops if it's missing. Always sign with the same key, or the phone won't install new builds as updates.

To create a new key (only if the old one is lost; you must uninstall the app first):
```bash
keytool -genkeypair -keystore debug.keystore -storepass android -keypass android \
  -alias debug -keyalg RSA -keysize 2048 -validity 10000 -dname "CN=Debug"
```

### Installing from PRoot

```bash
cp Brightness.apk /sdcard/Download/
```
Then open it from a file manager on the phone. Bump `versionCode` in `AndroidManifest.xml` for each release you install over an existing one.

## Project layout

```
AndroidManifest.xml          package brightness.app, WRITE_SETTINGS, minSdk 23 / targetSdk 37
src/brightness/app/
  MainActivity.java          UI built in code: number box, Set, slider, permission button
  Brightness.java            read/set Settings.System.SCREEN_BRIGHTNESS (+ manual mode)
  BrightnessReceiver.java    handles the brightness.SET broadcast
res/                         app name + launcher icon (adaptive + legacy PNGs)
tools/make_icon.py           regenerates the icons in res/ (pass a path to also save a preview)
build.sh                     build script
```

## Development notes

- **Compiled against API 23, targets API 37.** API 23 is the newest `android.jar` in Ubuntu's packages. targetSdk is set high so modern Android doesn't flag the app as too old. Only call APIs that exist in API 23 (for example, `android:roundIcon` doesn't exist there).
- **No lambdas or method references.** dx rejects `invokedynamic` below API 26, so use anonymous inner classes.
- targetSdk 35+ is edge-to-edge, so the root layout uses `setFitsSystemWindows(true)`.
- Java only: no Kotlin or AndroidX.
- Brightness range is 0–255 on most phones. Since Android 9 the brightness curve isn't linear, so 128 doesn't look like exactly half.
