package com.codex.pvphud;

import java.util.ArrayList;
import java.util.List;
import net.fabricmc.fabric.api.client.rendering.v1.level.LevelRenderContext;
import net.fabricmc.fabric.api.client.rendering.v1.level.LevelRenderEvents;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.ShapeRenderer;
import net.minecraft.client.renderer.rendertype.RenderTypes;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.phys.shapes.Shapes;

/** Local visual prediction only; never changes aim, velocity, packets or hit results. */
final class ProjectileTrajectoryRenderer {
    private static volatile Frame frame=new Frame(Vec3.ZERO,List.of());
    private static boolean registered;
    private record Frame(Vec3 camera,List<Vec3> points){}
    private ProjectileTrajectoryRenderer(){}

    static void register(){
        if(registered)return;registered=true;
        LevelRenderEvents.END_EXTRACTION.register(context->extract());
        LevelRenderEvents.END_MAIN.register(ProjectileTrajectoryRenderer::render);
    }

    private static void extract(){
        var mod=PvpHudClient.getInstance();var mc=Minecraft.getInstance();
        frame=new Frame(Vec3.ZERO,List.of());
        if(mod==null||!mod.projectileTrajectoryEnabled()||mc.player==null||mc.level==null||mc.screen!=null)return;
        var held=mc.player.isUsingItem()?mc.player.getUseItem():mc.player.getMainHandItem();double speed,gravity;
        if(held.is(Items.ENDER_PEARL)){speed=1.5;gravity=.03;}
        else if(held.is(Items.BOW)&&mc.player.isUsingItem()){
            float power=net.minecraft.world.item.BowItem.getPowerForTime(mc.player.getTicksUsingItem());
            if(power<.1F)return;speed=power*3;gravity=.05;
        }
        else if(held.is(Items.CROSSBOW)){
            var charged=held.get(net.minecraft.core.component.DataComponents.CHARGED_PROJECTILES);
            if(charged==null||charged.isEmpty()||charged.contains(Items.FIREWORK_ROCKET))return;
            speed=3.15;gravity=.05;
        }
        else return;
        Vec3 position=mc.player.getEyePosition().add(mc.player.getViewVector(1).scale(.35));
        Vec3 motion=mc.player.getDeltaMovement();
        Vec3 velocity=mc.player.getViewVector(1).scale(speed).add(motion.x,mc.player.onGround()?0:motion.y,motion.z);
        var points=new ArrayList<Vec3>();points.add(position);
        for(int tick=0;tick<80;tick++){
            Vec3 next=position.add(velocity);
            var hit=mc.level.clip(new ClipContext(position,next,ClipContext.Block.COLLIDER,ClipContext.Fluid.NONE,mc.player));
            if(hit.getType()!=HitResult.Type.MISS){points.add(hit.getLocation());break;}
            position=next;velocity=velocity.scale(.99).add(0,-gravity,0);
            if(tick%2==0)points.add(position);
        }
        frame=new Frame(mc.gameRenderer.getMainCamera().position(),List.copyOf(points));
    }

    private static void render(LevelRenderContext context){
        Frame current=frame;if(current.points().isEmpty())return;
        context.poseStack().pushPose();
        try{
            Vec3 camera=current.camera();context.poseStack().translate(-camera.x,-camera.y,-camera.z);
            var buffer=context.bufferSource().getBuffer(RenderTypes.lines());
            for(int i=0;i<current.points().size();i++){
                Vec3 p=current.points().get(i);double r=i==current.points().size()-1?.055:.025;
                int color=i==current.points().size()-1?0xFFFFB454:0xCC82D8FF;
                ShapeRenderer.renderShape(context.poseStack(),buffer,Shapes.create(new AABB(p.x-r,p.y-r,p.z-r,p.x+r,p.y+r,p.z+r)),0,0,0,color,1.5F);
            }
            context.bufferSource().endBatch(RenderTypes.lines());
        }finally{context.poseStack().popPose();}
    }
}
