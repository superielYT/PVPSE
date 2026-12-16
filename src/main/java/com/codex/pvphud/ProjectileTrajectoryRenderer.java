package com.codex.pvphud;

import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.lang.ref.WeakReference;
import net.fabricmc.fabric.api.client.rendering.v1.level.LevelRenderContext;
import net.fabricmc.fabric.api.client.rendering.v1.level.LevelRenderEvents;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.renderer.rendertype.RenderTypes;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.tags.FluidTags;
import net.minecraft.tags.ItemTags;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.MaceItem;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;

/** Cached local block-impact prediction. No aim, reach, velocity or packets are changed. */
final class ProjectileTrajectoryRenderer {
    private record Prediction(List<Vec3> points,List<Vec3> ring,boolean hit,int charge,double distance,double seconds,String label,int color) {}
    private record Frame(Vec3 camera,Prediction prediction,int stride) {}
    private static final Prediction EMPTY=new Prediction(List.of(),List.of(),false,0,0,0,"",0);
    private static volatile Frame frame=new Frame(Vec3.ZERO,EMPTY,2);
    private static Prediction cached=EMPTY;
    private static WeakReference<Object> player=new WeakReference<>(null),world=new WeakReference<>(null);
    private static int lastTick=Integer.MIN_VALUE;
    private static long simulations;
    private static boolean registered;
    record PreviewStats(boolean active,boolean landed,int points,int charge,double distance,double seconds,long simulations,int stride){}
    static PreviewStats stats(){var p=frame.prediction();return new PreviewStats(!p.points().isEmpty(),p.hit(),p.points().size(),p.charge(),p.distance(),p.seconds(),simulations,frame.stride());}
    static int stride(int detail){return 1<<Math.clamp(detail,0,2);}
    private ProjectileTrajectoryRenderer(){}
    static void register(){
        if(registered)return;registered=true;
        LevelRenderEvents.END_EXTRACTION.register(context->extract());
        LevelRenderEvents.END_MAIN.register(ProjectileTrajectoryRenderer::render);
    }
    static void extract(){
        var mc=Minecraft.getInstance();var mod=PvpHudClient.getInstance();
        if(mod==null||!mod.projectileTrajectoryEnabled()||mc.player==null||mc.level==null||mc.screen!=null||mc.player.isSpectator()){
            cached=EMPTY;frame=new Frame(Vec3.ZERO,EMPTY,2);lastTick=Integer.MIN_VALUE;return;
        }
        if(player.get()!=mc.player||world.get()!=mc.level){
            player=new WeakReference<>(mc.player);world=new WeakReference<>(mc.level);lastTick=Integer.MIN_VALUE;cached=EMPTY;
        }
        if(lastTick!=mc.player.tickCount){lastTick=mc.player.tickCount;cached=predict(mc);}
        int detail=mod.trajectoryDetail();
        if(com.codex.pvphud.render.RenderBudget.maximum()||com.codex.pvphud.render.RenderBudget.adaptiveLevel()>0)detail=2;
        frame=new Frame(mc.gameRenderer.getMainCamera().position(),cached,stride(detail));
    }
    private static Prediction predict(Minecraft mc){
        var held=mc.player.isUsingItem()?mc.player.getUseItem():mc.player.getMainHandItem();
        if(!mc.player.isUsingItem() && !held.is(Items.ENDER_PEARL)
                && (held.isEmpty()||held.is(ItemTags.SWORDS)||held.getItem() instanceof MaceItem)
                && mc.player.getOffhandItem().is(Items.ENDER_PEARL))held=mc.player.getOffhandItem();
        double speed,gravity,waterDrag;int charge=0,color;String name;
        if(held.is(Items.ENDER_PEARL)){speed=1.5;gravity=.03;waterDrag=.8;name="Pearl";color=0xCC82D8FF;}
        else if(held.is(Items.BOW)&&mc.player.isUsingItem()){
            float power=net.minecraft.world.item.BowItem.getPowerForTime(mc.player.getTicksUsingItem());
            if(power<.1F)return EMPTY;speed=power*3;gravity=.05;waterDrag=.6;charge=Math.round(power*100);
            name="Bow "+charge+"%";color=charge>=100?0xDD62D99B:0xDDFFD65A;
        }else if(held.is(Items.CROSSBOW)){
            var loaded=held.get(net.minecraft.core.component.DataComponents.CHARGED_PROJECTILES);
            if(loaded==null||loaded.isEmpty()||loaded.contains(Items.FIREWORK_ROCKET))return EMPTY;
            speed=3.15;gravity=.05;waterDrag=.6;name="Crossbow";color=0xCC82D8FF;charge=100;
        }else return EMPTY;
        simulations++;
        Vec3 origin=mc.player.getEyePosition().add(0,-.1,0),position=origin;
        Vec3 motion=mc.player.getDeltaMovement();
        Vec3 velocity=mc.player.getViewVector(1).scale(speed).add(motion.x,mc.player.onGround()?0:motion.y,motion.z);
        var points=new ArrayList<Vec3>();points.add(origin);var ring=new ArrayList<Vec3>();boolean hitBlock=false;
        double seconds=0;
        for(int tick=0;tick<160;tick++){
            Vec3 next=position.add(velocity);
            if(!mc.level.hasChunkAt(BlockPos.containing(next)))break;
            var hit=mc.level.clip(new ClipContext(position,next,ClipContext.Block.COLLIDER,ClipContext.Fluid.NONE,mc.player));
            if(hit.getType()==HitResult.Type.BLOCK){
                double fraction=position.distanceTo(hit.getLocation())/Math.max(.0001,position.distanceTo(next));
                position=hit.getLocation();points.add(position);seconds=(tick+fraction)/20;
                buildRing(ring,position,hit.getDirection());hitBlock=true;break;
            }
            points.add(next);seconds=(tick+1)/20.0;
            double drag=mc.level.getFluidState(BlockPos.containing(position)).is(FluidTags.WATER)?waterDrag:.99;
            velocity=velocity.scale(drag).add(0,-gravity,0);position=next;
            if(position.y<mc.level.getMinY()-16)break;
        }
        if(points.size()<2)return EMPTY;
        double distance=origin.distanceTo(position);
        String label=hitBlock?String.format(Locale.ROOT,"%s | block ~%.1fm | ~%.1fs",name,distance,seconds):name+" | no block hit in preview range";
        return new Prediction(List.copyOf(points),List.copyOf(ring),hitBlock,charge,distance,seconds,label,color);
    }
    private static void buildRing(List<Vec3> ring,Vec3 impact,Direction face){
        Vec3 n=new Vec3(face.getStepX(),face.getStepY(),face.getStepZ()),center=impact.add(n.scale(.015));
        Vec3 u=face.getAxis()==Direction.Axis.X?new Vec3(0,0,1):new Vec3(1,0,0);
        Vec3 v=face.getAxis()==Direction.Axis.Y?new Vec3(0,0,1):new Vec3(0,1,0);
        for(int i=0;i<24;i++){double a=i*Math.PI/12;ring.add(center.add(u.scale(Math.cos(a)*.23)).add(v.scale(Math.sin(a)*.23)));}
    }
    private static void render(LevelRenderContext context){
        Frame current=frame;var p=current.prediction();if(p.points().isEmpty())return;
        context.poseStack().pushPose();
        try{
            var vertices=context.bufferSource().getBuffer(RenderTypes.lines());
            int last=p.points().size()-1;
            for(int i=0;i<last;i+=current.stride())line(context,vertices,current.camera(),p.points().get(i),p.points().get(Math.min(last,i+current.stride())),p.color(),1.7F);
            int step=current.stride()>1?2:1;
            for(int i=0;i<p.ring().size();i+=step)line(context,vertices,current.camera(),p.ring().get(i),p.ring().get((i+step)%p.ring().size()),0xFFFFD65A,2);
            if(!p.ring().isEmpty()){
                line(context,vertices,current.camera(),p.ring().get(0),p.ring().get(12),0xBBFFD65A,1);
                line(context,vertices,current.camera(),p.ring().get(6),p.ring().get(18),0xBBFFD65A,1);
            }
            context.bufferSource().endBatch(RenderTypes.lines());
        }finally{context.poseStack().popPose();}
    }
    private static void line(LevelRenderContext c,com.mojang.blaze3d.vertex.VertexConsumer out,Vec3 camera,Vec3 a,Vec3 b,int color,float width){
        double dx=b.x-a.x,dy=b.y-a.y,dz=b.z-a.z,length=Math.sqrt(dx*dx+dy*dy+dz*dz);if(length<.00001)return;
        var pose=c.poseStack().last();float nx=(float)(dx/length),ny=(float)(dy/length),nz=(float)(dz/length);
        out.addVertex(pose,(float)(a.x-camera.x),(float)(a.y-camera.y),(float)(a.z-camera.z)).setColor(color).setNormal(pose,nx,ny,nz).setLineWidth(width);
        out.addVertex(pose,(float)(b.x-camera.x),(float)(b.y-camera.y),(float)(b.z-camera.z)).setColor(color).setNormal(pose,nx,ny,nz).setLineWidth(width);
    }
    static void hud(GuiGraphicsExtractor c,Minecraft mc){
        var mod=PvpHudClient.getInstance();var p=frame.prediction();
        if(mod==null||!mod.projectileTrajectoryEnabled()||!mod.trajectoryDetailsEnabled()||mc.screen!=null||FrameMonitor.active()||p.points().isEmpty())return;
        String label=mc.font.plainSubstrByWidth(p.label(),Math.min(260,c.guiWidth()-24));
        int x=(c.guiWidth()-mc.font.width(label))/2,y=c.guiHeight()-78;
        c.fill(x-4,y-3,x+mc.font.width(label)+4,y+11,0xA010151D);c.text(mc.font,label,x,y,0xFFE7F1FA,true);
    }
}
