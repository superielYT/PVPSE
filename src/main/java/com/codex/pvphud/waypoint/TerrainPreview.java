package com.codex.pvphud.waypoint;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.levelgen.Heightmap;
import com.codex.pvphud.render.RenderBudget;
/** Bounded, client-loaded surface preview. Never requests a chunk or tracks entities. */
public final class TerrainPreview {
    private static final int SIZE=16, COUNT=SIZE*SIZE;
    private static int[] current=new int[COUNT], pending=new int[COUNT];
    private static Object world;
    private static int cursor,range,completeRange;
    private static boolean north,completeNorth,ready;
    private static int idleTicks;
    public static long samples;
    private static boolean matches(Minecraft mc,int r,boolean n){return ready&&completeRange==r&&completeNorth==n&&Math.hypot(mc.player.getX()-completeX,mc.player.getZ()-completeZ)<Math.max(1,r/32.0)&&(n||Math.abs(Math.IEEEremainder(mc.player.getYRot()-completeYaw,360))<6);}
    private static double ox,oz,yaw,completeX,completeZ,completeYaw;
    private static final BlockPos.MutableBlockPos POS=new BlockPos.MutableBlockPos();
    private TerrainPreview(){}
    public static void tick(Minecraft mc,boolean enabled){
        if(!enabled || mc.level==null || mc.player==null){world=null;ready=false;cursor=0;idleTicks=0;samples=0;return;}
        var m=WaypointManager.getInstance();
        if(world!=mc.level){world=mc.level;ready=false;cursor=0;idleTicks=0;samples=0;}
        if(cursor==0&&matches(mc,m.mapRange(),m.northUp())&&++idleTicks<20)return;
        if(cursor==0 || range!=m.mapRange() || north!=m.northUp()){
            cursor=0;idleTicks=0;range=m.mapRange();north=m.northUp();ox=mc.player.getX();oz=mc.player.getZ();yaw=mc.player.getYRot();
        }
        double angle=Math.toRadians(yaw),cos=Math.cos(angle),sin=Math.sin(angle);
        int limit=Math.min(COUNT,cursor+(RenderBudget.maximum()||RenderBudget.memoryPressure()?16:32));
        while(cursor<limit){
            int i=cursor++;samples++;
            double x=((i%SIZE+.5)/SIZE*2-1)*range,z=((i/SIZE+.5)/SIZE*2-1)*range;
            int wx=(int)Math.floor(ox+(north?x:-x*cos+z*sin)),wz=(int)Math.floor(oz+(north?z:-x*sin-z*cos));
            POS.set(wx,0,wz);pending[i]=0;
            if(!mc.level.hasChunkAt(POS)) continue;
            int y=mc.level.getHeight(Heightmap.Types.WORLD_SURFACE,wx,wz)-1;
            POS.set(wx,y,wz);
            pending[i]=mc.level.getBlockState(POS).getMapColor(mc.level,POS).calculateARGBColor(net.minecraft.world.level.material.MapColor.Brightness.NORMAL);
        }
        if(cursor==COUNT){int[] old=current;current=pending;pending=old;cursor=0;ready=true;completeX=ox;completeZ=oz;completeYaw=yaw;completeRange=range;completeNorth=north;}
    }
    public static void render(GuiGraphicsExtractor c,Minecraft mc,int left,int top,int size){
        var m=WaypointManager.getInstance();
        if(!ready||mc.player==null||world!=mc.level||completeRange!=m.mapRange()||completeNorth!=m.northUp()
            ||Math.hypot(mc.player.getX()-completeX,mc.player.getZ()-completeZ)>completeRange/8.0
            ||(!completeNorth&&Math.abs(Math.IEEEremainder(mc.player.getYRot()-completeYaw,360))>22.5))return;
        for(int y=0;y<SIZE;y++){for(int x=0;x<SIZE;){int color=current[y*SIZE+x],end=x+1;while(end<SIZE&&current[y*SIZE+end]==color)end++;if((color>>>24)!=0)c.fill(left+x*size/SIZE,top+y*size/SIZE,left+end*size/SIZE,top+(y+1)*size/SIZE,0xFF000000|((color&0x00FEFEFE)>>>1));x=end;}}
    }
}