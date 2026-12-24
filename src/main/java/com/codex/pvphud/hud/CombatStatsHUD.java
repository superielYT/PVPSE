package com.codex.pvphud.hud;
import com.codex.pvphud.PvpStats;
import com.codex.pvphud.theme.Theme;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.Items;
import java.util.Locale;
public final class CombatStatsHUD extends HudElement {
    private final String kind;
    private final Component heading;
    private Component valueText=Component.empty(), comboText=Component.empty();
    private java.lang.ref.WeakReference<Object> playerRef=new java.lang.ref.WeakReference<>(null);
    private int lastTick=Integer.MIN_VALUE;
    public CombatStatsHUD(String id,String name,int x,int y){super(id,name,x,y,false);kind=id;heading=Component.literal(name.toUpperCase(Locale.ROOT));}
    public int width(Minecraft mc){return 142;}
    public int height(Minecraft mc){return kind.equals("combat_stats")?54:36;}
    protected void renderElement(GuiGraphicsExtractor c,Minecraft mc,Theme t,boolean editor,float alpha){
        if(mc.player==null)return;
        var s=PvpStats.getInstance();
        HudStyles.card(c,t,width(mc),height(mc),alpha);
        c.text(mc.font,heading,7,6,t.mutedText());
        if(playerRef.get()!=mc.player || lastTick!=mc.player.tickCount || editor){
        if(playerRef.get()!=mc.player)playerRef=new java.lang.ref.WeakReference<>(mc.player);
        lastTick=mc.player.tickCount;
        String value=switch(kind){
           case "totem_counter" -> InventoryHUD.cachedTotems(mc.player)+" carried | "+s.ownPops()+" used";
           case "damage_indicator" -> String.format(Locale.ROOT,"%.1f HP lost this life",s.damageTaken());
           case "cooldown_hud" -> "Attack "+Math.round(mc.player.getAttackStrengthScale(0)*100)+"%";
           default -> "Observed hits: "+s.observedHits()+"/"+s.attempts();
        };
        valueText=Component.literal(mc.font.plainSubstrByWidth(value,128));
        if(kind.equals("combat_stats"))comboText=Component.literal("Best combo: "+s.bestCombo()+" (est.)");
        }
        c.text(mc.font,valueText,7,19,t.text());
        if(kind.equals("combat_stats"))c.text(mc.font,comboText,7,34,t.accent());
    }
}