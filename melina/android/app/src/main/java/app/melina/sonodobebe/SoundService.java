package app.melina.sonodobebe;

import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.app.Service;
import android.content.Intent;
import android.content.pm.ServiceInfo;
import android.os.IBinder;
import android.os.PowerManager;
import androidx.core.app.NotificationCompat;
import androidx.core.app.ServiceCompat;

public class SoundService extends Service {

    static final String EXTRA_TITLE = "title";
    private static final String ACTION_STOP = "app.melina.sonodobebe.STOP_SOUND";
    private static final String CHANNEL = "melina-sons";
    private static final int NOTIFICATION_ID = 2001;
    private static final long MAX_AWAKE_MS = 14 * 60 * 60 * 1000L;

    private PowerManager.WakeLock wakeLock;

    @Override
    public int onStartCommand(Intent intent, int flags, int startId) {
        if (intent != null && ACTION_STOP.equals(intent.getAction())) {
            MelinaSoundPlugin.requestStop();
            stopSelf();
            return START_NOT_STICKY;
        }

        String title = intent == null ? "" : intent.getStringExtra(EXTRA_TITLE);
        ServiceCompat.startForeground(this, NOTIFICATION_ID, notification(title), ServiceInfo.FOREGROUND_SERVICE_TYPE_MEDIA_PLAYBACK);

        if (wakeLock == null) {
            wakeLock = getSystemService(PowerManager.class).newWakeLock(PowerManager.PARTIAL_WAKE_LOCK, "melina:sons");
            wakeLock.setReferenceCounted(false);
        }
        wakeLock.acquire(MAX_AWAKE_MS);
        return START_NOT_STICKY;
    }

    private Notification notification(String title) {
        NotificationChannel channel = new NotificationChannel(CHANNEL, "Sons para dormir", NotificationManager.IMPORTANCE_LOW);
        getSystemService(NotificationManager.class).createNotificationChannel(channel);

        PendingIntent open = PendingIntent.getActivity(this, 0, new Intent(this, MainActivity.class), PendingIntent.FLAG_IMMUTABLE);
        PendingIntent stop = PendingIntent.getService(
            this,
            1,
            new Intent(this, SoundService.class).setAction(ACTION_STOP),
            PendingIntent.FLAG_IMMUTABLE
        );
        return new NotificationCompat.Builder(this, CHANNEL)
            .setSmallIcon(R.drawable.ic_stat_melina)
            .setContentTitle(title)
            .setContentText("Tocando para dormir")
            .setContentIntent(open)
            .setOngoing(true)
            .addAction(0, "Parar", stop)
            .build();
    }

    @Override
    public void onTaskRemoved(Intent rootIntent) {
        stopSelf();
    }

    @Override
    public void onDestroy() {
        if (wakeLock != null && wakeLock.isHeld()) wakeLock.release();
        super.onDestroy();
    }

    @Override
    public IBinder onBind(Intent intent) {
        return null;
    }
}
