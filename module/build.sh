#!/bin/sh
# Build NoImei.apk. Needs: JDK, aapt, openssl, python3, curl, and (first run) the phone on adb.
set -e
cd "$(dirname "$0")"
B=build; rm -rf $B/stubcls $B/cls $B/dex $B/out; mkdir -p $B/stubcls $B/cls $B/dex $B/out
[ -f $B/r8.jar ] || curl -fsSL -o $B/r8.jar https://dl.google.com/android/maven2/com/android/tools/r8/8.5.35/r8-8.5.35.jar
echo "4733945987ee0a840fafc34080b135259e01678412e07212b23f706334290294  $B/r8.jar" | sha256sum -c -
[ -f $B/framework-res.apk ] || adb pull /system/framework/framework-res.apk $B/
javac --release 8 -nowarn -d $B/stubcls $(find stub -name '*.java')
javac --release 8 -nowarn -cp $B/stubcls -d $B/cls src/local/noimei/Hook.java
java -cp $B/r8.jar com.android.tools.r8.D8 --release --min-api 28 --no-desugaring --classpath $B/stubcls --output $B/dex $(find $B/cls -name '*.class')
aapt package -f -M AndroidManifest.xml -S res -A assets -I $B/framework-res.apk -F $B/out/u.apk
(cd $B/dex && aapt add ../out/u.apk classes.dex)
python3 -I sign.py $B/out/u.apk $B/out/NoImei.apk $B/out
echo "Built $(pwd)/$B/out/NoImei.apk"
