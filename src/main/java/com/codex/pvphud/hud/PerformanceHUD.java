package com.codex.pvphud.hud;
import com.codex.pvphud.FrameMonitor;
import com.codex.pvphud.render.RenderBudget;
import com.codex.pvphud.theme.Theme;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.network.chat.Component;
public final class PerformanceHUD extends HudElement {
    private long refreshed;private Component title=Component.literal("Performance"),detail=Component.empty(),bottom=Component.empty(),counts=Component.empty();
    public PerformanceHUD(){super("performance_details","Performance Details",8,310,false);}
    public int width(Minecraft mc){return 176;}
    public int height(Minecraft mc){return 58;}
    protected void renderElement(GuiGraphicsExtractor c,Minecraft mc,Theme t,boolean editor,float alpha){
        long now=System.nanoTime();if(now-refreshed>500_000_000L){refreshed=now;var s=FrameMonitor.stats();
            title=Component.literal(RenderBudget.modeLabel()+" | "+Math.round(s.fps())+" FPS");
            detail=Component.literal("1% low "+Math.round(s.lowOnePercent())+" | view "+mc.options.renderDistance().get());
            bottom=Component.literal("Sim "+mc.options.simulationDistance().get()+" | FX "+RenderBudget.adaptiveLevel()+(RenderBudget.memoryPressure()?" | HEAP":""));counts=Component.literal("Cull "+RenderBudget.culledEntities()+" | FX "+RenderBudget.culledParticles());
        }
        HudStyles.card(c,t,width(mc),height(mc),alpha);HudStyles.label(c,mc,title,6,5,t.text());HudStyles.label(c,mc,detail,6,17,t.mutedText());HudStyles.label(c,mc,bottom,6,29,t.mutedText());HudStyles.label(c,mc,counts,6,42,t.mutedText());
    }
}