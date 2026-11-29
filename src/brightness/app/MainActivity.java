package brightness.app;

import android.app.Activity;
import android.content.Intent;
import android.net.Uri;
import android.os.Bundle;
import android.provider.Settings;
import android.text.InputType;
import android.view.Gravity;
import android.view.View;
import android.widget.Button;
import android.widget.EditText;
import android.widget.LinearLayout;
import android.widget.SeekBar;
import android.widget.TextView;

public class MainActivity extends Activity {
    private TextView status;
    private EditText input;
    private SeekBar bar;

    @Override protected void onCreate(Bundle b) {
        super.onCreate(b);
        int pad = (int) (24 * getResources().getDisplayMetrics().density);
        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setPadding(pad, pad, pad, pad);

        TextView title = new TextView(this);
        title.setText("Screen brightness (0–255)");
        title.setTextSize(20);
        root.addView(title);

        input = new EditText(this);
        input.setInputType(InputType.TYPE_CLASS_NUMBER);
        input.setHint("e.g. 120");
        root.addView(input);

        Button set = new Button(this);
        set.setText("Set");
        set.setOnClickListener(new View.OnClickListener() { public void onClick(View v) {
            try { apply(Integer.parseInt(input.getText().toString().trim())); }
            catch (NumberFormatException e) { status.setText("Enter a number 0–255"); }
        }});
        root.addView(set);

        bar = new SeekBar(this);
        bar.setMax(255);
        bar.setOnSeekBarChangeListener(new SeekBar.OnSeekBarChangeListener() {
            public void onProgressChanged(SeekBar s, int p, boolean user) { if (user) apply(p); }
            public void onStartTrackingTouch(SeekBar s) {}
            public void onStopTrackingTouch(SeekBar s) {}
        });
        root.addView(bar);

        Button perm = new Button(this);
        perm.setText("Grant 'Modify system settings'");
        perm.setOnClickListener(new View.OnClickListener() { public void onClick(View v) { requestPermission(); }});
        root.addView(perm);

        status = new TextView(this);
        status.setGravity(Gravity.START);
        status.setPadding(0, pad / 2, 0, 0);
        root.addView(status);

        // targetSdk 35+ forces edge-to-edge: wrap so system bars don't cover the UI
        LinearLayout outer = new LinearLayout(this);
        outer.setFitsSystemWindows(true);
        outer.addView(root, new LinearLayout.LayoutParams(-1, -1));
        setContentView(outer);
    }

    @Override protected void onResume() {
        super.onResume();
        int cur = Brightness.get(this);
        if (cur >= 0) { bar.setProgress(Math.min(cur, 255)); input.setText(String.valueOf(cur)); }
        status.setText(Brightness.canWrite(this)
                ? "Permission OK. Current: " + cur
                : "Permission needed — tap the Grant button.");
    }

    private void apply(int level) {
        int r = Brightness.set(this, level);
        if (r < 0) { status.setText("Permission needed — tap the Grant button."); requestPermission(); return; }
        bar.setProgress(r);
        status.setText("Brightness set to " + r);
    }

    private void requestPermission() {
        startActivity(new Intent(Settings.ACTION_MANAGE_WRITE_SETTINGS,
                Uri.parse("package:" + getPackageName())));
    }
}
