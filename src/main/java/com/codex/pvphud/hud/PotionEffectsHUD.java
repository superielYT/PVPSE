package com.codex.pvphud.hud;
import com.codex.pvphud.theme.Theme;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.network.chat.Component;
import java.util.Locale;
public final class PotionEffectsHUD extends HudElement {
    public PotionEffectsHUD(){super("potion_effects","Potion Effects",220,200,false);}
    public int width(Minecraft mc){return 150;}
    public int height(Minecraft mc){return 86;}
    protected void renderElement(GuiGraphicsExtractor c,Minecraft mc,Theme t,boolean editor,float alpha){
        if(mc.player==null)return;
        HudStyles.card(c,t,width(mc),height(mc),alpha);
        c.text(mc.font,Component.literal("POTION EFFECTS"),7,6,t.mutedText());
        int y=19,count=0;
        for(var effect:mc.player.getActiveEffects()){
            if(count>=4)break;
            int seconds=Math.max(0,(effect.getDuration()+19)/20);
            String time=effect.isInfiniteDuration()?"∞":String.format(Locale.ROOT,"%d:%02d",seconds/60,seconds%60);
            String name=effect.getEffect().value().getDisplayName().getString()+" "+(effect.getAmplifier()+1);
            c.text(mc.font,Component.literal(mc.font.plainSubstrByWidth(name,98)),7,y,t.text());
            c.text(mc.font,Component.literal(time),width(mc)-7-mc.font.width(time),y,effect.isInfiniteDuration()||seconds>10?t.accent():0xFFFF7878);
            y+=13;count++;
        }
        if(count==0)c.text(mc.font,Component.literal("No active effects"),7,y,t.mutedText());
        if(mc.player.getActiveEffects().size()>4)c.text(mc.font,Component.literal("+"+(mc.player.getActiveEffects().size()-4)+" more"),7,71,t.mutedText());
    }
}