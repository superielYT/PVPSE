package com.codex.pvphud.mixin;
import com.codex.pvphud.render.RenderBudget;
import net.minecraft.client.Minecraft;
import net.minecraft.client.particle.Particle;
import net.minecraft.client.particle.ParticleEngine;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;
@Mixin(ParticleEngine.class)
abstract class ParticleBudgetMixin {
    @Inject(method="createParticle",at=@At("HEAD"),cancellable=true)
    private void pvpse$ambient(ParticleOptions options,double x,double y,double z,double vx,double vy,double vz,CallbackInfoReturnable<Particle> ci){
        var mc=Minecraft.getInstance();
        if(mc.player==null || (!RenderBudget.maximum() && RenderBudget.adaptiveLevel()==0))return;
        var type=options.getType();
        if((type==ParticleTypes.ASH || type==ParticleTypes.WHITE_ASH || type==ParticleTypes.MYCELIUM || type==ParticleTypes.SPORE_BLOSSOM_AIR) && RenderBudget.skipAmbient(mc.player.distanceToSqr(x,y,z))){RenderBudget.countParticle();ci.setReturnValue(null);}
    }
}