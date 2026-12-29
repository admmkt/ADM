package app.melina.sonodobebe;

import android.content.Context;
import android.content.Intent;
import androidx.core.content.ContextCompat;
import com.getcapacitor.JSObject;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;
import java.lang.ref.WeakReference;

/** O som é gerado no WebView; aqui só se liga e desliga o serviço que mantém o app vivo com a tela apagada. */
@CapacitorPlugin(name = "MelinaSound")
public class MelinaSoundPlugin extends Plugin {

    private static WeakReference<MelinaSoundPlugin> current = new WeakReference<>(null);

    @Override
    public void load() {
        current = new WeakReference<>(this);
    }

    @PluginMethod
    public void start(PluginCall call) {
        Context context = getContext();
        Intent intent = new Intent(context, SoundService.class).putExtra(SoundService.EXTRA_TITLE, call.getString("title", ""));
        try {
            ContextCompat.startForegroundService(context, intent);
            call.resolve();
        } catch (RuntimeException e) {
            call.reject("Não foi possível manter o som em segundo plano", e);
        }
    }

    @PluginMethod
    public void stop(PluginCall call) {
        getContext().stopService(new Intent(getContext(), SoundService.class));
        call.resolve();
    }

    @Override
    protected void handleOnDestroy() {
        // sem a tela do app não existe mais som para manter
        getContext().stopService(new Intent(getContext(), SoundService.class));
        super.handleOnDestroy();
    }

    static void requestStop() {
        MelinaSoundPlugin plugin = current.get();
        if (plugin != null) plugin.notifyListeners("stopRequested", new JSObject());
    }
}
