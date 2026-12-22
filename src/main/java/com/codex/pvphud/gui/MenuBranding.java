package com.codex.pvphud.gui;
import com.codex.pvphud.PvpHudClient;
import com.codex.pvphud.render.RenderBudget;
import com.codex.pvphud.render.RoundedRenderer;
import com.codex.pvphud.render.ColorUtil;
import com.codex.pvphud.theme.ThemeManager;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.network.chat.Component;
/** The underlying Mojang loading progress and title navigation remain unchanged. */
public final class MenuBranding {
    private MenuBranding(){}
    public static boolean enabled(){var mod=PvpHudClient.getInstance();return mod!=null&&mod.customMenusEnabled();}
    public static void title(GuiGraphicsExtractor c){
        if(!enabled())return;
        var theme=ThemeManager.getInstance().getTheme();
        MenuBackdrop.draw(c,c.guiWidth(),c.guiHeight(),theme);
        if(c.guiWidth()>250&&c.guiHeight()>180){
            int x=c.guiWidth()/2-102,y=c.guiHeight()/4+30;
            RoundedRenderer.fill(c,x,y,204,120,14,ColorUtil.withAlpha(theme.panel(),180));
        }
    }
    public static void loading(GuiGraphicsExtractor c){
        if(!enabled()||c.guiWidth()<160||c.guiHeight()<100)return;
        var mc=Minecraft.getInstance();if(mc==null||mc.font==null)return;
        var t=ThemeManager.getInstance().getTheme();
        int w=142,x=c.guiWidth()-w-8,y=8;
        RoundedRenderer.fill(c,x,y,w,31,9,t.panel());
        c.text(mc.font,Component.literal("PVPSE / OVERDRIVE"),x+8,y+6,t.text());
        boolean animate=!RenderBudget.reducedAnimations()&&!RenderBudget.lightweight();
        int phase=animate?(int)((System.nanoTime()/25_000_000L)%112):0;
        c.fill(x+8,y+20,x+w-8,y+23,t.panelHeader());
        c.fill(x+8+phase,y+20,x+22+phase,y+23,t.accent());
    }
}