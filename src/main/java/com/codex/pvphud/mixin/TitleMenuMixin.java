package com.codex.pvphud.mixin;
import com.codex.pvphud.gui.MenuBranding;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.screens.TitleScreen;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
@Mixin(TitleScreen.class)
abstract class TitleMenuMixin {
    @Inject(method="extractBackground",at=@At("HEAD"),cancellable=true)
    private void pvpse$background(GuiGraphicsExtractor c,int mx,int my,float delta,CallbackInfo ci){
        if(MenuBranding.enabled()){MenuBranding.title(c);ci.cancel();}
    }
}