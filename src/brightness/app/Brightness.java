package brightness.app;

import android.content.ContentResolver;
import android.content.Context;
import android.provider.Settings;

final class Brightness {
    static boolean canWrite(Context c) { return Settings.System.canWrite(c); }

    static int get(Context c) {
        try { return Settings.System.getInt(c.getContentResolver(), Settings.System.SCREEN_BRIGHTNESS); }
        catch (Settings.SettingNotFoundException e) { return -1; }
    }

    /** Returns the value actually set, or -1 if permission is missing. */
    static int set(Context c, int level) {
        if (!canWrite(c)) return -1;
        int v = Math.max(0, Math.min(255, level));
        ContentResolver cr = c.getContentResolver();
        Settings.System.putInt(cr, Settings.System.SCREEN_BRIGHTNESS_MODE,
                Settings.System.SCREEN_BRIGHTNESS_MODE_MANUAL);
        Settings.System.putInt(cr, Settings.System.SCREEN_BRIGHTNESS, v);
        return v;
    }
}
