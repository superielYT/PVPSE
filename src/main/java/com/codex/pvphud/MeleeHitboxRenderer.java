package com.codex.pvphud;

import com.codex.pvphud.hud.FeatureModule;
import com.codex.pvphud.hud.HudManager;
import net.fabricmc.fabric.api.client.rendering.v1.level.LevelRenderContext;
import net.fabricmc.fabric.api.client.rendering.v1.level.LevelRenderEvents;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.ShapeRenderer;
import net.minecraft.client.renderer.rendertype.RenderTypes;
import net.minecraft.tags.ItemTags;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.MaceItem;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.EntityHitResult;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.phys.shapes.Shapes;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;

/** Snapshots actual bounds during extraction; drawing never reads live entities. */
public final class MeleeHitboxRenderer {
    private static boolean registered;
    private static HudManager hudManager;
    private static HudConfig config;
    private static final Frame EMPTY = new Frame(Vec3.ZERO, List.of());
    private static volatile Frame frame = EMPTY;
    private record Outline(AABB box, int color, float width) {}
    private record Frame(Vec3 camera, List<Outline> outlines) {}
    private MeleeHitboxRenderer() {}
    static int outlineCount() { return frame.outlines().size(); }

    public static void register(HudManager manager, HudConfig settings) {
        hudManager = manager; config = settings;
        if (registered) return;
        registered = true;
        LevelRenderEvents.END_EXTRACTION.register(context -> extract());
        LevelRenderEvents.END_MAIN.register(MeleeHitboxRenderer::render);
    }

    private static void extract() {
        frame = EMPTY;
        Minecraft client = Minecraft.getInstance();
        if (hudManager == null || config == null || client.player == null || client.level == null
                || !config.enabled || client.options.hideGui || client.screen != null
                || client.player.isSpectator()
                || (config.hideOnDebug && client.getDebugOverlay().showDebugScreen())) return;
        Vec3 eye = client.player.getEyePosition();
        float tick = client.getDeltaTracker().getGameTimeDeltaPartialTick(false);
        var outlines = new ArrayList<Outline>();
        if (config.hitColor) {
            int hitColor = (Math.round(config.hitColorOpacity * 2.55F) << 24) | 0xFF3650;
            for (Entity target : client.level.getEntities(client.player, client.player.getBoundingBox().inflate(12),
                    entity -> entity instanceof LivingEntity living && entity != client.player
                            && living.isAlive() && living.hurtTime > 0 && client.player.hasLineOfSight(entity))) {
                Vec3 smooth = target.getPosition(tick);
                outlines.add(new Outline(target.getBoundingBox().move(smooth.x-target.getX(), smooth.y-target.getY(),
                        smooth.z-target.getZ()).inflate(.018), hitColor, 2.5F));
            }
        }
        FeatureModule module = hudManager.feature(FeatureModule.Type.MELEE_HITBOXES).orElse(null);
        if (module == null || !module.enabled()) {
            frame = new Frame(client.gameRenderer.getMainCamera().position(), List.copyOf(outlines));
            return;
        }
        var held = client.player.getMainHandItem();
        boolean mace = held.getItem() instanceof MaceItem;
        if (!(mace && config.hitboxMace) && !(held.is(ItemTags.SWORDS) && config.hitboxSwords)) return;
        double range = module.value();
        Entity selected = selectedTarget(client, range);
        List<Entity> targets = config.hitboxTargetOnly
                ? (selected == null ? List.of() : List.of(selected))
                : client.level.getEntities(client.player, client.player.getBoundingBox().inflate(range),
                    entity -> eligible(entity, client, eye, range)).stream()
                    .sorted(Comparator.comparingDouble(entity -> distanceSquared(eye, entity.getBoundingBox())))
                    .limit(32).toList();
        for (Entity target : targets) {
            if (!eligible(target, client, eye, range)) continue;
            Vec3 smooth = target.getPosition(tick);
            AABB box = target.getBoundingBox().move(smooth.x - target.getX(),
                    smooth.y - target.getY(), smooth.z - target.getZ()).inflate(.008);
            int color = (Math.round(config.hitboxBackgroundOpacity * 2.55F) << 24) | 0x94BEDD;
            if (target == selected) {
                color = 0xFF46E0A0;
                if (config.hitboxStateColors) {
                    boolean ready = client.player.getAttackStrengthScale(tick) >= 0.95F;
                    color = !ready ? 0xFFFFB454
                            : mace && client.player.fallDistance > 1.5 ? 0xFFD89CFF : 0xFF46E0A0;
                }
            }
            outlines.add(new Outline(box, color, target == selected ? config.hitboxLineWidth : 1.5F));
            if (config.hitboxEyeLine && target == selected) {
                double eyeY = smooth.y + target.getEyeY() - target.getY();
                outlines.add(new Outline(new AABB(box.minX, eyeY - 0.002, box.minZ,
                        box.maxX, eyeY + 0.002, box.maxZ), color, 1.0F));
            }
        }
        frame = new Frame(client.gameRenderer.getMainCamera().position(), List.copyOf(outlines));
    }

    private static void render(LevelRenderContext context) {
        Frame current = frame;
        if (current.outlines().isEmpty()) return;
        context.poseStack().pushPose();
        try {
            Vec3 camera = current.camera();
            context.poseStack().translate(-camera.x, -camera.y, -camera.z);
            var buffer = context.bufferSource().getBuffer(RenderTypes.lines());
            for (Outline outline : current.outlines()) {
                ShapeRenderer.renderShape(context.poseStack(), buffer, Shapes.create(outline.box()),
                        0, 0, 0, 0xBB0A1018, outline.width()+2);
            }
            for (Outline outline : current.outlines()) {
                ShapeRenderer.renderShape(context.poseStack(), buffer, Shapes.create(outline.box()),
                        0, 0, 0, outline.color(), outline.width());
            }
            context.bufferSource().endBatch(RenderTypes.lines());
        } finally {
            context.poseStack().popPose();
        }
    }

    private static boolean eligible(Entity entity, Minecraft client, Vec3 eye, double range) {
        return entity instanceof LivingEntity && entity != client.player && entity.isAlive()
                && !entity.isSpectator() && !entity.isInvisibleTo(client.player)
                && distanceSquared(eye, entity.getBoundingBox()) <= range * range
                && client.player.hasLineOfSight(entity);
    }

    /** Visual picking only: never modifies the vanilla hit result or attack packets. */
    static Entity selectedTarget(Minecraft client, double range) {
        if (client.player == null || client.level == null) return null;
        Vec3 eye = client.player.getEyePosition();
        Vec3 end = eye.add(client.player.getViewVector(1).scale(range));
        var block = client.level.clip(new net.minecraft.world.level.ClipContext(eye, end,
                net.minecraft.world.level.ClipContext.Block.OUTLINE,
                net.minecraft.world.level.ClipContext.Fluid.NONE, client.player));
        double obstruction = block.getType() == net.minecraft.world.phys.HitResult.Type.MISS
                ? range * range : eye.distanceToSqr(block.getLocation());
        Entity closest = null;
        double nearest = obstruction;
        for (Entity entity : client.level.getEntities(client.player,
                client.player.getBoundingBox().inflate(range), e -> eligible(e, client, eye, range))) {
            AABB box = entity.getBoundingBox();
            var point = box.clip(eye, end);
            if (!box.contains(eye) && point.isEmpty()) continue;
            double distance = box.contains(eye) ? 0 : eye.distanceToSqr(point.orElseThrow());
            if (distance <= nearest) { nearest = distance; closest = entity; }
        }
        return closest;
    }

    private static double distanceSquared(Vec3 point, AABB box) {
        double dx = point.x - Math.clamp(point.x, box.minX, box.maxX);
        double dy = point.y - Math.clamp(point.y, box.minY, box.maxY);
        double dz = point.z - Math.clamp(point.z, box.minZ, box.maxZ);
        return dx * dx + dy * dy + dz * dz;
    }
}
