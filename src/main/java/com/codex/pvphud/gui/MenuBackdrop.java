package com.codex.pvphud.gui;
import com.codex.pvphud.render.ColorUtil;
import com.codex.pvphud.render.RoundedRenderer;
import com.codex.pvphud.theme.Theme;
import net.minecraft.client.gui.GuiGraphicsExtractor;
public final class MenuBackdrop {
 private MenuBackdrop() {}
 public static void draw(GuiGraphicsExtractor c,int width,int height,Theme theme){
  int step=Math.max(4,(height+23)/24);
  for(int y=0;y<height;y+=step)c.fill(0,y,width,Math.min(height,y+step),ColorUtil.lerp(theme.background(),0xFF070B12,.35F*y/Math.max(1,height)));
  int quality=com.codex.pvphud.render.RenderBudget.menuQuality();
  var mod=com.codex.pvphud.PvpHudClient.getInstance();
  boolean motion=quality>0&&(mod==null||mod.menuMotionEnabled());
  double time=(System.nanoTime()%20_000_000_000L)/20_000_000_000D*Math.PI*2;
  int dx=motion?(int)(Math.sin(time)*30):0,dy=motion?(int)(Math.cos(time)*16):0;
  int intensity=(theme.glow()>>>24); if(quality>0) RoundedRenderer.fill(c,width-170+dx,-100+dy,240,240,110,ColorUtil.withAlpha(theme.accent(),intensity*8/102));
  if(quality==2) RoundedRenderer.fill(c,width-140-dx,-80+dy,180,180,85,ColorUtil.withAlpha(theme.accentSecondary(),intensity*6/102));
  c.fill(0,0,width,1,ColorUtil.withAlpha(theme.accent(),28));
 }
 /** Intentionally bounded: three soft layers, only on the Home card. */
 public static final class PointerGlow {
  private float x,y,opacity,trailX,trailY;
  private static final int[] RADII={32,23,14};
  private long last;
  public void draw(GuiGraphicsExtractor c,int left,int top,int width,int height,int mx,int my,Theme theme) {
   int quality=com.codex.pvphud.render.RenderBudget.menuQuality();var mod=com.codex.pvphud.PvpHudClient.getInstance();
   if(quality==0||width<=10||height<=10||(mod!=null&&!mod.menuMotionEnabled())){opacity=0;last=0;return;}
   long now=System.nanoTime();float dt=last==0?1F/60F:Math.clamp((now-last)/1_000_000_000F,0F,.05F);last=now;
   boolean active=mx>=left&&mx<left+width&&my>=top&&my<top+height;
   float t=(float)(1-Math.exp(-dt*12));
   if(active&&opacity<.01F){x=mx;y=my;trailX=x;trailY=y;}
   if(active){x+=(mx-x)*t;y+=(my-y)*t;}
   float trail=(float)(1-Math.exp(-dt*5));trailX+=(x-trailX)*trail;trailY+=(y-trailY)*trail;
   opacity+=((active?1F:0F)-opacity)*t;
   if(opacity<.02F)return;
   c.enableScissor(left+5,top+5,left+width-5,top+height-5);
   if(quality==2&&mod!=null&&mod.menuTrailsEnabled()){
    RoundedRenderer.fill(c,Math.round(trailX)-24,Math.round(trailY)-24,48,48,24,ColorUtil.withAlpha(theme.accentSecondary(),Math.round(opacity*16)));
    RoundedRenderer.fill(c,Math.round((trailX+x)/2)-18,Math.round((trailY+y)/2)-18,36,36,18,ColorUtil.withAlpha(theme.accent(),Math.round(opacity*12)));
   }
   for(int radius:RADII)if(quality==2||radius==23)RoundedRenderer.fill(c,Math.round(x)-radius,Math.round(y)-radius,radius*2,radius*2,radius,
    ColorUtil.withAlpha(radius==32?theme.accentSecondary():theme.accent(),Math.min(255,Math.round(opacity*(radius==32?8:radius==23?11:15)*(theme.glow()>>>24)/102F))));
   c.disableScissor();
  }
 }
}
