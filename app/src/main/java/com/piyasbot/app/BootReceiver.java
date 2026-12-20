package com.piyasbot.app;

import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import androidx.core.content.ContextCompat;

public class BootReceiver extends BroadcastReceiver {
    @Override
    public void onReceive(Context context, Intent intent) {
        if (intent == null) return;
        String action = intent.getAction();
        if (Intent.ACTION_BOOT_COMPLETED.equals(action) || Intent.ACTION_MY_PACKAGE_REPLACED.equals(action)) {
            SharedPreferences prefs = context.getSharedPreferences(BotForegroundService.PREFS_NAME, Context.MODE_PRIVATE);
            boolean enabled = prefs.getBoolean(BotForegroundService.KEY_BG_ENABLED, false);
            if (enabled) {
                Intent svc = new Intent(context, BotForegroundService.class);
                try {
                    ContextCompat.startForegroundService(context, svc);
                } catch (Exception ignored) {}
            }
        }
    }
}
