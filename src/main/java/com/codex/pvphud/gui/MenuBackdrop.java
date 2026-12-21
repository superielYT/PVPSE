package com.codex.pvphud.gui;
import com.codex.pvphud.render.ColorUtil;
import com.codex.pvphud.render.RoundedRenderer;
import com.codex.pvphud.theme.Theme;
import net.minecraft.client.gui.GuiGraphicsExtractor;
public final class MenuBackdrop {
 private MenuBackdrop() {}
 public static void draw(GuiGraphicsExtractor c,int width,int height,Theme theme){
  for(int y=0;y<height;y+=4)c.fill(0,y,width,Math.min(height,y+4),ColorUtil.lerp(theme.background(),0xFF070B12,.35F*y/Math.max(1,height)));
  RoundedRenderer.fill(c,width-170,-100,240,240,110,ColorUtil.withAlpha(theme.accent(),8));
  RoundedRenderer.fill(c,width-140,-80,180,180,85,ColorUtil.withAlpha(theme.accentSecondary(),6));
  c.fill(0,0,width,1,ColorUtil.withAlpha(theme.accent(),28));
 }
 /** Intentionally bounded: three soft layers, only on the Home card. */
 public static final class PointerGlow {
  private float x,y,opacity;
  private long last;
  public void draw(GuiGraphicsExtractor c,int left,int top,int width,int height,int mx,int my,Theme theme) {
   if(com.codex.pvphud.render.RenderBudget.lightweight()||com.codex.pvphud.render.RenderBudget.reducedAnimations()){opacity=0;last=0;return;}
   long now=System.nanoTime();float dt=last==0?1F/60F:Math.clamp((now-last)/1_000_000_000F,0F,.05F);last=now;
   boolean active=mx>=left&&mx<left+width&&my>=top&&my<top+height;
   float t=(float)(1-Math.exp(-dt*12));
   if(active&&opacity<.01F){x=mx;y=my;}
   if(active){x+=(mx-x)*t;y+=(my-y)*t;}
   opacity+=((active?1F:0F)-opacity)*t;
   if(opacity<.02F)return;
   c.enableScissor(left+5,top+5,left+width-5,top+height-5);
   for(int radius:new int[]{32,23,14})RoundedRenderer.fill(c,Math.round(x)-radius,Math.round(y)-radius,radius*2,radius*2,radius,
    ColorUtil.withAlpha(radius==32?theme.accentSecondary():theme.accent(),Math.round(opacity*(radius==32?8:radius==23?11:15))));
   c.disableScissor();
  }
 }
}
