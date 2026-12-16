package com.codex.pvphud.mixin;

import com.codex.pvphud.PvpHudClient;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.MultiPlayerGameMode;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Items;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

/** Shorten the normal retry delay only after the actual hand successfully uses XP. */
@Mixin(Minecraft.class)
abstract class FastXpMixin {
    @Shadow private int rightClickDelay;
    @Redirect(method="startUseItem",at=@At(value="INVOKE",target="Lnet/minecraft/client/multiplayer/MultiPlayerGameMode;useItem(Lnet/minecraft/world/entity/player/Player;Lnet/minecraft/world/InteractionHand;)Lnet/minecraft/world/InteractionResult;"))
    private InteractionResult pvpse$xp(MultiPlayerGameMode mode,Player player,InteractionHand hand){
        boolean xp=player.getItemInHand(hand).is(Items.EXPERIENCE_BOTTLE);
        InteractionResult result=mode.useItem(player,hand);
        var mc=(Minecraft)(Object)this;var mod=PvpHudClient.getInstance();
        if(xp && result.consumesAction() && mod!=null && mod.fastXpEnabled() && mc.screen==null
                && mc.options.keyUse.isDown() && !player.isSpectator())
            rightClickDelay=Math.min(rightClickDelay,mod.xpUseInterval());
        return result;
    }
}
