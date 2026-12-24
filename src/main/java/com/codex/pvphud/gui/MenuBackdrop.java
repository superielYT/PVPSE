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
 /** Original block-world adventure vignette. No world access, textures or per-frame allocations. */
 public static int adventureWidth(int width,int height,int quality){
  return quality>0&&width>=175&&height>=48?Math.min(104,width/3):0;
 }
 public static void adventure(GuiGraphicsExtractor c,int x,int y,int width,int height,Theme theme){
  int quality=com.codex.pvphud.render.RenderBudget.menuQuality();
  int w=adventureWidth(width,height,quality);if(w==0)return;
  int l=x+width-w-5,r=x+width-5,t=y+5,b=y+height-5;
  var mod=com.codex.pvphud.PvpHudClient.getInstance();
  boolean motion=quality==2&&(mod==null||mod.menuMotionEnabled());
  int bob=motion?(int)Math.round(Math.sin((System.nanoTime()%3_000_000_000L)/3_000_000_000D*Math.PI*2)*2):0;
  c.enableScissor(l,t,r,b);
  c.fill(l,t,r,b,ColorUtil.lerp(theme.background(),0xFF21424A,.55F));
  c.fill(l,t+(b-t)/2,r,b,ColorUtil.lerp(theme.background(),0xFF815845,.42F));
  int sunX=r-23,sunY=t+5;
  c.fill(sunX,sunY,sunX+11,sunY+11,ColorUtil.lerp(theme.accent(),0xFFFFE6A1,.5F));
  int cell=Math.max(5,w/8);
  for(int i=0;i<8;i++){
   int sx=l+i*cell,ex=i==7?r:Math.min(r,sx+cell);
   int top=b-11-((i*5+3)%4)*3;
   c.fill(sx,top,ex,b,0xFF243F36);
   c.fill(sx,top,ex,top+3,0xFF64885C);
   if(quality==2&&ex-sx>=5)c.fill(sx+2,top+5,sx+4,Math.min(b,top+7),0xFF456548);
  }
  for(int i=0;i<2;i++){
   int tx=i==0?l+11:r-12,ty=b-15;
   c.fill(tx,ty-10,tx+3,ty+1,0xFF584435);
   c.fill(tx-4,ty-14,tx+7,ty-8,0xFF456E53);
   c.fill(tx-2,ty-18,tx+5,ty-13,0xFF709B66);
  }
  // Ember: a small original flame creature, intentionally composed of a few pixel blocks.
  int cx=l+w/2,cy=t+Math.max(14,(b-t)/2)-2+bob;
  c.fill(cx-9,cy-7,cx+9,cy+8,0xFF5B282C);
  c.fill(cx-7,cy-9,cx+7,cy+7,0xFFF05328);
  c.fill(cx-3,cy-14,cx+2,cy-5,0xFFFF9A39);
  c.fill(cx+1,cy-17,cx+4,cy-8,0xFFFF9A39);
  c.fill(cx-5,cy-5,cx+5,cy+5,0xFFFFD063);
  c.fill(cx-4,cy-2,cx-2,cy+1,0xFF2B1D35);
  c.fill(cx+2,cy-2,cx+4,cy+1,0xFF2B1D35);
  c.fill(cx-1,cy+2,cx+1,cy+3,0xFF5B282C);
  c.fill(cx-4,cy+6,cx+4,cy+10,0xFF503569);
  c.fill(cx-1,cy+7,cx+1,cy+9,0xFF7BF5E8);
  if(quality==2){c.fill(cx+13,cy-11,cx+15,cy-9,0xFFFBB65D);c.fill(cx-14,cy+2,cx-12,cy+4,0xFFFB9855);}
  c.disableScissor();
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
