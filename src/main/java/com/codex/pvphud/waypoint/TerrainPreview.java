package com.codex.pvphud.waypoint;

import com.codex.pvphud.render.RenderBudget;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.material.MapColor;

/** Bounded surface map: only loaded client chunks, time-sliced, double-buffered. */
public final class TerrainPreview {
    private static final int MAX=64, CELLS=MAX*MAX, DISPLAY=48;
    private static int[] current=new int[CELLS], pending=new int[CELLS];
    private static final int[] heights=new int[CELLS], projected=new int[DISPLAY*DISPLAY];
    private static final BlockPos.MutableBlockPos POS=new BlockPos.MutableBlockPos();
    private static Object world;
    private static int cursor, scanSize, currentSize, scanRange, currentRange, idleTicks;
    private static boolean ready, scanning, scanNorth, currentNorth;
    private static double ox,oz,extent,completeX,completeZ,completeExtent;
    private static int displaySize, generation, drawnGeneration=-1;
    private static double drawnX,drawnZ,drawnYaw;
    public static long samples;
    private TerrainPreview(){}
    private static void reset(Object next) {
        world=next;ready=false;scanning=false;cursor=0;idleTicks=0;samples=0;drawnGeneration=-1;
    }
    public static void tick(Minecraft mc, boolean enabled){
        if(!enabled || mc.level==null || mc.player==null){
            if(world!=null)reset(null);
            return;
        }
        if(world!=mc.level)reset(mc.level);
        var manager=WaypointManager.getInstance();
        int range=manager.mapRange();
        boolean north=manager.northUp(), light=RenderBudget.maximum()||RenderBudget.memoryPressure();
        int resolution=light?32:64;
        double px=mc.player.getX(),pz=mc.player.getZ();
        if(scanning&&(scanRange!=range||scanNorth!=north||scanSize!=resolution))scanning=false;
        if(!scanning){
            double cell=range*2.0/resolution;
            if(ready&&currentRange==range&&currentNorth==north&&currentSize==resolution
                &&Math.hypot(px-completeX,pz-completeZ)<Math.max(1,cell*2)&&++idleTicks<60)return;
            scanSize=resolution;scanRange=range;scanNorth=north;cursor=0;idleTicks=0;scanning=true;
            extent=range*(north?1.18:1.55);
            // Snap the sample grid so small moves do not churn terrain data.
            double step=2*extent/scanSize;
            ox=Math.floor(px/step)*step;oz=Math.floor(pz/step)*step;
        }
        int count=scanSize*scanSize, limit=Math.min(count,cursor+(light?48:160));
        long until=System.nanoTime()+(light?450_000L:900_000L);
        int start=cursor;
        while(cursor<limit&&(cursor-start<4||System.nanoTime()<until)){
            int i=cursor++;samples++;
            int wx=(int)Math.floor(ox+((i%scanSize+.5)/scanSize*2-1)*extent);
            int wz=(int)Math.floor(oz+((i/scanSize+.5)/scanSize*2-1)*extent);
            POS.set(wx,0,wz);pending[i]=0;heights[i]=0;
            if(!mc.level.hasChunkAt(POS)) continue;
            int y=mc.level.getHeight(Heightmap.Types.WORLD_SURFACE,wx,wz)-1;
            POS.set(wx,y,wz);heights[i]=y;
            pending[i]=mc.level.getBlockState(POS).getMapColor(mc.level,POS).calculateARGBColor(MapColor.Brightness.NORMAL);
        }
        if(cursor==count){
            // Hillshading uses measured neighboring surface heights. Missing columns stay blank.
            for(int i=0;i<count;i++){
                int n=i-scanSize,w=i-1;
                boolean hn=n>=0&&(pending[n]>>>24)!=0,hw=i%scanSize>0&&(pending[w]>>>24)!=0;
                pending[i]=TerrainPalette.shade(pending[i],heights[i],hn?heights[n]:0,hw?heights[w]:0,hn,hw);
            }
            int[] old=current;current=pending;pending=old;
            completeX=ox;completeZ=oz;completeExtent=extent;currentRange=scanRange;currentNorth=scanNorth;currentSize=scanSize;
            ready=true;scanning=false;generation++;
        }
    }
    private static void project(Minecraft mc,int range,boolean north,int grid){
        double px=mc.player.getX(),pz=mc.player.getZ(),yaw=north?0:mc.player.getYRot();
        if(drawnGeneration==generation&&displaySize==grid&&Math.hypot(px-drawnX,pz-drawnZ)<Math.max(.5,range/(double)grid*.65)
            &&Math.abs(Math.IEEEremainder(yaw-drawnYaw,360))<2)return;
        double angle=Math.toRadians(yaw),cos=Math.cos(angle),sin=Math.sin(angle);
        for(int y=0;y<grid;y++)for(int x=0;x<grid;x++){
            double dx=((x+.5)/grid*2-1)*range,dz=((y+.5)/grid*2-1)*range;
            double wx=px+(north?dx:-dx*cos+dz*sin),wz=pz+(north?dz:-dx*sin-dz*cos);
            int sx=(int)Math.floor((wx-completeX+completeExtent)/(2*completeExtent)*currentSize);
            int sz=(int)Math.floor((wz-completeZ+completeExtent)/(2*completeExtent)*currentSize);
            projected[y*grid+x]=(sx<0||sz<0||sx>=currentSize||sz>=currentSize)?0:current[sz*currentSize+sx];
        }
        drawnGeneration=generation;drawnX=px;drawnZ=pz;drawnYaw=yaw;displaySize=grid;
    }
    public static void render(GuiGraphicsExtractor c,Minecraft mc,int left,int top,int size){
        var m=WaypointManager.getInstance();
        if(!ready||mc.player==null||world!=mc.level||currentRange!=m.mapRange()||currentNorth!=m.northUp())return;
        int grid=(RenderBudget.maximum()||RenderBudget.memoryPressure())?24:DISPLAY;
        project(mc,m.mapRange(),m.northUp(),grid);
        for(int y=0;y<grid;y++){
            for(int x=0;x<grid;){
                int color=projected[y*grid+x],end=x+1;
                while(end<grid&&projected[y*grid+end]==color)end++;
                if((color>>>24)!=0)c.fill(left+x*size/grid,top+y*size/grid,left+end*size/grid,top+(y+1)*size/grid,color);
                x=end;
            }
        }
    }
}
