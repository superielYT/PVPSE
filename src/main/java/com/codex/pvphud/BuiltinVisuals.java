package com.codex.pvphud;

import java.util.ArrayList;
import net.fabricmc.fabric.api.resource.v1.ResourceLoader;
import net.fabricmc.fabric.api.resource.v1.pack.PackActivationType;
import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.client.Minecraft;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;

/** Optional assets share Minecraft's normal selection, ordering and saved preferences. */
public final class BuiltinVisuals {
    public static final String PACK_ID="pvp_hud_client:ignite";
    private BuiltinVisuals(){}
    static void register(){
        var mod=FabricLoader.getInstance().getModContainer("pvp_hud_client").orElseThrow();
        if(!ResourceLoader.registerBuiltinPack(Identifier.fromNamespaceAndPath("pvp_hud_client","ignite"),mod,
                Component.literal("PVPSE Ignite 32x Smooth"),PackActivationType.DEFAULT_ENABLED))
            throw new IllegalStateException("Bundled PVPSE Ignite pack is missing");
    }
    public static boolean isIgnite(String id){
        return PACK_ID.equals(id)||id.matches("file/PVPSE-Ignite-(16|32)x(?:-[0-9]+(?:\\.[0-9]+){1,2})?(?:\\.zip)?");
    }
    public static boolean enabled(Minecraft mc){return mc.getResourcePackRepository().getSelectedIds().stream().anyMatch(BuiltinVisuals::isIgnite);}
    public static void setEnabled(Minecraft mc,boolean enabled){
        var repository=mc.getResourcePackRepository();
        if(enabled&&repository.getPack(PACK_ID)==null)throw new IllegalStateException("Bundled Ignite pack not discovered");
        var selected=new ArrayList<>(repository.getSelectedIds());
        selected.removeIf(BuiltinVisuals::isIgnite);
        if(enabled)selected.add(PACK_ID);
        repository.setSelected(selected);
        mc.options.updateResourcePacks(repository);
    }
}
