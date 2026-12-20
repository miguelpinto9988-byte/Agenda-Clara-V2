package pe.agendaclara.app;

import android.app.Activity;
import android.content.Intent;
import android.content.SharedPreferences;
import android.os.Bundle;

/** Debug/emulator only: synthesizes presentation state without opening any chat transport. */
public final class WhatsAppLinkUiProbe extends Activity {
    @Override public void onCreate(Bundle state){
        super.onCreate(state);
        String scenario=getIntent().getStringExtra("scenario");
        if(scenario==null)scenario="";
        long now=System.currentTimeMillis();
        SharedPreferences.Editor p=Prefs.get(this).edit()
            .putBoolean("wa_linked","resume".equals(scenario)).putBoolean("wa_connected",false)
            .putBoolean("wa_reading",false).putBoolean("wa_relink_required","relink".equals(scenario))
            .remove("wa_review_days").remove("wa_pair_requested").remove("wa_pair_expires").remove("wa_pair_code").remove("wa_status");
        if("expired".equals(scenario)||"code".equals(scenario)||"short_code".equals(scenario))
            p.putString("wa_pair_code","ABCD-1234")
                .putLong("wa_pair_expires",now+("expired".equals(scenario)?-5_000L:("short_code".equals(scenario)?18_000L:110_000L)));
        p.commit();
        Intent i=new Intent(this,MainActivity.class).setAction("connections").putExtra("tab",0);
        startActivity(i);finish();
    }
}
