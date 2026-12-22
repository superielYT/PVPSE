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
    public CombatStatsHUD(String id,String name,int x,int y){super(id,name,x,y,false);kind=id;}
    public int width(Minecraft mc){return 142;}
    public int height(Minecraft mc){return kind.equals("combat_stats")?54:36;}
    protected void renderElement(GuiGraphicsExtractor c,Minecraft mc,Theme t,boolean editor,float alpha){
        if(mc.player==null)return;
        var s=PvpStats.getInstance();
        HudStyles.card(c,t,width(mc),height(mc),alpha);
        c.text(mc.font,Component.literal(name().toUpperCase(Locale.ROOT)),7,6,t.mutedText());
        String value=switch(kind){
           case "totem_counter" -> InventoryHUD.countCarried(mc.player,Items.TOTEM_OF_UNDYING)+" carried | "+s.ownPops()+" used";
           case "damage_indicator" -> String.format(Locale.ROOT,"%.1f HP lost this life",s.damageTaken());
           case "cooldown_hud" -> "Attack "+Math.round(mc.player.getAttackStrengthScale(0)*100)+"%";
           default -> "Observed hits: "+s.observedHits()+"/"+s.attempts();
        };
        c.text(mc.font,Component.literal(mc.font.plainSubstrByWidth(value,128)),7,19,t.text());
        if(kind.equals("combat_stats"))c.text(mc.font,Component.literal("Best combo: "+s.bestCombo()+" (est.)"),7,34,t.accent());
    }
}