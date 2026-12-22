package com.codex.pvphud.mixin;
import com.codex.pvphud.render.RenderBudget;
import net.minecraft.client.renderer.entity.EntityRenderDispatcher;
import net.minecraft.client.renderer.culling.Frustum;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.item.ItemEntity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;
@Mixin(EntityRenderDispatcher.class)
abstract class EntityBudgetMixin {
    @Inject(method="shouldRender",at=@At("HEAD"),cancellable=true)
    private void pvpse$distance(Entity e,Frustum frustum,double x,double y,double z,CallbackInfoReturnable<Boolean> ci){
        if(RenderBudget.maximum() && e instanceof ItemEntity && e.distanceToSqr(x,y,z)>48*48) {RenderBudget.countEntity();ci.setReturnValue(false);}
    }
}