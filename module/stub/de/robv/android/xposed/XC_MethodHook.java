package de.robv.android.xposed;
public abstract class XC_MethodHook { protected void afterHookedMethod(MethodHookParam p) throws Throwable {}
 public static class MethodHookParam { public java.lang.reflect.Member method; public Object getResult(){return null;} public void setResult(Object o){} } }
