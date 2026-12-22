package com.codex.pvphud;

import net.minecraft.client.Minecraft;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.EntityHitResult;
import java.util.HashMap;
import java.util.Map;
import java.util.UUID;

public final class PvpStats {
    private static final PvpStats INSTANCE = new PvpStats();
    private LivingEntity pendingTarget;
    private LivingEntity comboTarget;
    private LivingEntity observedPlayer;
    private double pendingReach;
    private int pendingHurtTime;
    private int pendingTicks;
    private boolean attackWasDown;
    private int combo, bestCombo, attempts, observedHits, ownPops;
    private float prevHealth=-1, damageTaken;
    private double lastReach;
    private long lastHitAt;
    private final Map<UUID, Integer> totemPops = new java.util.LinkedHashMap<>();

    private PvpStats() {}

    public static PvpStats getInstance() {
        return INSTANCE;
    }

    public void tick(Minecraft client) {
        if (client.player == null || client.level == null) {
            reset();
            return;
        }
        if (observedPlayer != client.player) { reset(); observedPlayer = client.player; }
        float health=client.player.getHealth(); if(prevHealth>=0&&health<prevHealth)damageTaken+=prevHealth-health;prevHealth=health;
        boolean attackDown = client.screen == null && client.options.keyAttack.isDown();
        if (attackDown && !attackWasDown && client.hitResult instanceof EntityHitResult hit
                && hit.getEntity() instanceof LivingEntity living && living != client.player) {
            attempts++;
            pendingTarget = living;
            pendingHurtTime = living.hurtTime;
            pendingTicks = 6;
            pendingReach = client.player.getEyePosition().distanceTo(hit.getLocation());
        }
        attackWasDown = attackDown;

        if (pendingTarget != null) {
            if (pendingTarget.hurtTime > pendingHurtTime) {
                if (comboTarget != pendingTarget) combo = 0;
                comboTarget = pendingTarget;
                lastReach = pendingReach;
                combo++; observedHits++; bestCombo=Math.max(bestCombo,combo);
                lastHitAt = System.currentTimeMillis();
                pendingTarget = null;
            } else if (--pendingTicks <= 0 || pendingTarget.isRemoved()) {
                combo = 0;
                pendingTarget = null;
            }
        }
        if (combo > 0 && System.currentTimeMillis() - lastHitAt > 3_000L) combo = 0;

    }

    public int attempts(){return attempts;}
    public int observedHits(){return observedHits;}
    public int bestCombo(){return bestCombo;}
    public int ownPops(){return ownPops;}
    public float damageTaken(){return damageTaken;}
    public int combo() { return combo; }
    public double lastReach() { return lastReach; }
    public int totemPops(UUID player) { return totemPops.getOrDefault(player, 0); }
    public void recordTotemPop(Entity entity) {
        var mc=Minecraft.getInstance();
        if(mc.level==null||entity.level()!=mc.level || !(entity instanceof Player player))return;
        if(mc.player==player){ownPops++;return;}
        if(totemPops.size()>=256&&!totemPops.containsKey(player.getUUID()))totemPops.remove(totemPops.keySet().iterator().next());
        totemPops.merge(player.getUUID(), 1, Integer::sum);
    }

    private void reset() {
        pendingTarget = null;
        comboTarget = null;
        observedPlayer = null;
        pendingReach = 0;
        pendingTicks = 0;
        attackWasDown = false;
        combo = 0;
        lastReach = 0;
        bestCombo=attempts=observedHits=ownPops=0; prevHealth=-1; damageTaken=0;
        totemPops.clear();
    }
}
