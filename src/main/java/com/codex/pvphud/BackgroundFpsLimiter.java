package com.codex.pvphud;

import net.minecraft.client.Minecraft;

/** Reversible cap used only while the game window is unfocused. */
final class BackgroundFpsLimiter {
    private Integer previous;
    void tick(Minecraft client,HudConfig config) {
        boolean limit=config.backgroundFpsLimit&&!client.isWindowActive();
        if(limit&&previous==null){previous=client.options.framerateLimit().get();client.options.framerateLimit().set(Math.min(previous,config.backgroundFps));}
        else if(!limit&&previous!=null){if(client.options.framerateLimit().get()<=config.backgroundFps)client.options.framerateLimit().set(previous);previous=null;}
    }
    void restore(Minecraft client){if(previous!=null)client.options.framerateLimit().set(previous);previous=null;}
}
