package brightness.app;

import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import android.util.Log;

public class BrightnessReceiver extends BroadcastReceiver {
    @Override public void onReceive(Context c, Intent i) {
        int level = i.getIntExtra("level", -1);
        if (level < 0) {
            String s = i.getStringExtra("level");
            try { level = Integer.parseInt(s.trim()); } catch (Exception e) { level = -1; }
        }
        if (level < 0) { Log.w("Brightness", "missing/invalid 'level' extra"); return; }
        int r = Brightness.set(c, level);
        Log.i("Brightness", r < 0 ? "WRITE_SETTINGS not granted" : "set brightness " + r);
    }
}
