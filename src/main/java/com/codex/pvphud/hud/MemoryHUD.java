package com.codex.pvphud.hud;
import com.codex.pvphud.theme.Theme;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.network.chat.Component;
public final class MemoryHUD extends HudElement {
    private long refreshed;private int percent;private Component label=Component.literal("JVM heap");
    public MemoryHUD(){super("memory","JVM Memory",8,362,false);}
    public int width(Minecraft mc){return 134;}
    public int height(Minecraft mc){return 34;}
    protected void renderElement(GuiGraphicsExtractor c,Minecraft mc,Theme t,boolean editor,float alpha){
        long now=System.nanoTime();if(now-refreshed>1_000_000_000L){refreshed=now;Runtime r=Runtime.getRuntime();long used=r.totalMemory()-r.freeMemory(),max=r.maxMemory();percent=(int)Math.clamp(used*100.0/Math.max(1,max),0,100);label=Component.literal("Heap "+used/1048576+" / "+max/1048576+" MB");}
        HudStyles.card(c,t,width(mc),height(mc),alpha);HudStyles.label(c,mc,label,6,5,t.text());c.fill(6,23,128,27,t.panelHeader());c.fill(6,23,6+122*percent/100,27,percent>=85?t.danger():t.accent());
    }
}