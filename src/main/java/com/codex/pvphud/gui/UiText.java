package com.codex.pvphud.gui;
import net.minecraft.client.resources.language.I18n;
import net.minecraft.network.chat.Component;
import java.util.Locale;
/** Localized original UI labels. Unknown text and user profile names remain untouched. */
public final class UiText {
    private UiText(){}
    private static final java.util.Map<String,String> KEYS=new java.util.LinkedHashMap<>();
    private static String key(String source){String old=KEYS.get(source);if(old!=null)return old;String k="pvpse.ui."+source.toLowerCase(Locale.ROOT).replaceAll("[^a-z0-9]+","_").replaceAll("^_|_$","");if(KEYS.size()>=256)KEYS.remove(KEYS.keySet().iterator().next());KEYS.put(source,k);return k;}
    public static String text(String source){
        String k=key(source);
        if(I18n.exists(k))return I18n.get(k);
        int colon=source.indexOf(": ");
        if(colon>0){
            String prefix=source.substring(0,colon),suffix=source.substring(colon+2),pk=key(prefix);
            if(I18n.exists(pk))return I18n.get(pk)+": "+(suffix.equals("ON")||suffix.equals("OFF")?text(suffix):suffix);
        }
        return source;
    }
    public static Component component(String source){return Component.literal(text(source));}
}