package local.noimei;
import de.robv.android.xposed.*;
import de.robv.android.xposed.callbacks.XC_LoadPackage;
/** Empty device identifier -> null (none), inside Google Play services only. Never supplies a value. */
public class Hook implements IXposedHookLoadPackage {
  private static final String[] M = {"getImei","getDeviceId","getMeid"};
  public void handleLoadPackage(final XC_LoadPackage.LoadPackageParam p) throws Throwable {
    if (!"com.google.android.gms".equals(p.packageName)) return;
    Class c = Class.forName("android.telephony.TelephonyManager", false, p.classLoader);
    for (String m : M) XposedBridge.hookAllMethods(c, m, new XC_MethodHook() {
      protected void afterHookedMethod(MethodHookParam q) {
        Object r = q.getResult();
        if (r instanceof String && ((String) r).isEmpty()) {
          q.setResult(null);
          XposedBridge.log("NoImei: empty " + q.method.getName() + " -> null in " + p.processName);
        }
      }
    });
    XposedBridge.log("NoImei: active in " + p.processName);
  }
}
