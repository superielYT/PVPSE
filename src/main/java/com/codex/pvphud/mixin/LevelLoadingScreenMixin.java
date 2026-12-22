package com.codex.pvphud.mixin;
import com.codex.pvphud.gui.MenuBranding;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.screens.LevelLoadingScreen;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
@Mixin(LevelLoadingScreen.class)
abstract class LevelLoadingScreenMixin {
    @Inject(method="extractRenderState",at=@At("TAIL"))
    private void pvpse$brand(GuiGraphicsExtractor c,int mx,int my,float delta,CallbackInfo ci){MenuBranding.loading(c);}
}