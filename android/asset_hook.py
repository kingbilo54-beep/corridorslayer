"""Expose the APK path and instrument the p4a bootstrap before Gradle signs it."""
from pathlib import Path


def before_apk_assemble(toolchain):
    activity = Path("src/main/java/org/kivy/android/PythonActivity.java")
    source = activity.read_text(encoding="utf-8")
    marker = 'SDLActivity.nativeSetenv("ANDROID_PRIVATE", mFilesDirectory);'
    if source.count(marker) != 1:
        raise RuntimeError("Unexpected SDL2 bootstrap")
    if "CS_ANDROID_APK" not in source:
        source = source.replace(marker, marker + '''
            SDLActivity.nativeSetenv("CS_ANDROID_APK", mActivity.getApplicationInfo().sourceDir);
            SDLActivity.nativeSetenv("CS_ANDROID_UNPACK_MS",
                    Long.toString(android.os.SystemClock.elapsedRealtime() - csBoot));''')
        declaration = "public static PythonActivity mActivity = null;"
        if source.count(declaration) != 1:
            raise RuntimeError("Missing SDL2 activity")
        source = source.replace(declaration, declaration + '''
    private static final long csBoot = android.os.SystemClock.elapsedRealtime();''')
        activity.write_text(source, encoding="utf-8")
    gradle = Path("build.gradle")
    source = gradle.read_text(encoding="utf-8")
    if 'noCompress "bgpack"' not in source:
        marker = 'noCompress "tflite"'
        if marker not in source:
            raise RuntimeError("Unexpected Gradle packaging")
        gradle.write_text(source.replace(marker, marker + '\n        noCompress "bgpack", "png", "jpg"'),
                          encoding="utf-8")
