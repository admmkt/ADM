package app.melina.sonodobebe;

import android.os.Bundle;
import androidx.activity.EdgeToEdge;
import com.getcapacitor.BridgeActivity;

public class MainActivity extends BridgeActivity {

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        registerPlugin(MelinaSoundPlugin.class); // precisa vir antes do super
        super.onCreate(savedInstanceState);
        EdgeToEdge.enable(this);
    }
}
