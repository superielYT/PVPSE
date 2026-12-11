package com.codex.pvphud;

import net.minecraft.client.Minecraft;

/** Reversible cap used only while the game window is unfocused. */
final class BackgroundFpsLimiter {
    private Integer previous, applied;
    void tick(Minecraft client,HudConfig config) {
        boolean limit=config.backgroundFpsLimit&&!client.isWindowActive();
        if(limit&&previous==null){
            previous=client.options.framerateLimit().get();
            applied=Math.min(previous,config.backgroundFps);
            client.options.framerateLimit().set(applied);
        }
        else if(!limit&&previous!=null){
            // Restore only if the value is still exactly the one PVPSE applied.
            // A value changed by the player or another mod always wins.
            if(client.options.framerateLimit().get().equals(applied))client.options.framerateLimit().set(previous);
            previous=null;applied=null;
        }
    }
    void restore(Minecraft client){
        if(previous!=null&&client.options.framerateLimit().get().equals(applied))client.options.framerateLimit().set(previous);
        previous=null;applied=null;
    }
}
