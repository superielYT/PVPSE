package com.codex.pvphud;

import com.mojang.blaze3d.platform.InputConstants;
import net.fabricmc.fabric.api.client.keymapping.v1.KeyMappingHelper;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import org.lwjgl.glfw.GLFW;

/** Legit toggles that only hold vanilla sprint/sneak state. */
final class MovementToggles {
    private final KeyMapping sprint, sneak;
    private boolean sprinting, sneaking, injectedSprint, injectedSneak;
    MovementToggles(KeyMapping.Category category) {
        sprint = register("key.pvp_hud_client.toggle_sprint", GLFW.GLFW_KEY_U, category);
        sneak = register("key.pvp_hud_client.toggle_sneak", GLFW.GLFW_KEY_J, category);
    }
    void tick(Minecraft client, HudConfig config) {
        if (client.player == null) { reset(client); return; }
        while (sprint.consumeClick()) if (config.toggleSprintEnabled) { sprinting=!sprinting; message(client,"Toggle Sprint",sprinting); }
        while (sneak.consumeClick()) if (config.toggleSneakEnabled) { sneaking=!sneaking; message(client,"Toggle Sneak",sneaking); }
        if (!config.toggleSprintEnabled) sprinting=false;
        if (!config.toggleSneakEnabled) sneaking=false;
        if (client.screen==null && sprinting && client.options.keyUp.isDown() && !client.options.keyShift.isDown()
                && client.player.getFoodData().getFoodLevel()>6) {
            client.player.setSprinting(true);
            injectedSprint=true;
        } else if (injectedSprint) {
            // Release only sprint state that PVPSE injected. Never cancel vanilla sprinting
            // (including double-W sprint) while the toggle is inactive.
            client.player.setSprinting(false);
            injectedSprint=false;
        }
        if (client.screen==null && sneaking) {
            if (!client.options.keyShift.isDown()) { client.options.keyShift.setDown(true); injectedSneak=true; }
        } else if (injectedSneak) { client.options.keyShift.setDown(false); injectedSneak=false; }
    }
    void reset(Minecraft client) {
        sprinting=false; sneaking=false;
        if (injectedSprint && client.player != null) client.player.setSprinting(false);
        injectedSprint=false;
        if (injectedSneak) client.options.keyShift.setDown(false);
        injectedSneak=false;
    }
    private static KeyMapping register(String key,int code,KeyMapping.Category category) {
        return KeyMappingHelper.registerKeyMapping(new KeyMapping(key,InputConstants.Type.KEYSYM,code,category));
    }
    private static void message(Minecraft client,String name,boolean enabled) {
        client.player.sendOverlayMessage(net.minecraft.network.chat.Component.literal(name+" "+(enabled?"ON":"OFF")));
    }
}
