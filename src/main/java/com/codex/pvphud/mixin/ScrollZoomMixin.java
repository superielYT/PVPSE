package com.codex.pvphud.mixin;
import com.codex.pvphud.PvpHudClient;
import net.minecraft.client.Minecraft;
import net.minecraft.client.MouseHandler;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
@Mixin(MouseHandler.class)
abstract class ScrollZoomMixin {
    @Inject(method="onScroll",at=@At("HEAD"),cancellable=true)
    private void pvpse$zoom(long window,double x,double y,CallbackInfo ci){
        var client=PvpHudClient.getInstance();
        if(client!=null && client.scrollZoom(Minecraft.getInstance(),y)) ci.cancel();
    }
}