package com.codex.pvphud;

import com.codex.pvphud.render.RenderBudget;
import java.util.Objects;
import net.minecraft.client.CloudStatus;
import net.minecraft.client.Minecraft;
import net.minecraft.server.level.ParticleStatus;

/** Explicit, persistent presets. Restore only fields still equal to the value we applied. */
final class PerformanceController {
    static final class Snapshot {
        int view, simulation;
        Integer biomeBlend, weather, blur;
        Boolean ao, transparency, leaves;
        Double chunkFade;
        Double entityDistance;
        Integer fpsCap;
        Boolean vsync;
        boolean shadows;
        CloudStatus clouds;
        ParticleStatus particles;
        static Snapshot capture(Minecraft mc) {
            var s = new Snapshot();
            s.view = mc.options.renderDistance().get(); s.simulation = mc.options.simulationDistance().get();
            s.shadows = mc.options.entityShadows().get(); s.clouds = mc.options.cloudStatus().get();
            s.particles = mc.options.particles().get();
            s.entityDistance = mc.options.entityDistanceScaling().get();
            s.biomeBlend = mc.options.biomeBlendRadius().get();
            s.ao=mc.options.ambientOcclusion().get();s.transparency=mc.options.improvedTransparency().get();s.leaves=mc.options.cutoutLeaves().get();
            s.weather=mc.options.weatherRadius().get();s.blur=mc.options.menuBackgroundBlurriness().get();s.chunkFade=mc.options.chunkSectionFadeInTime().get();
            s.fpsCap=mc.options.framerateLimit().get(); s.vsync=mc.options.enableVsync().get();
            return s;
        }
    }

    private final HudConfig config;
    private boolean initialized;
    private final AdaptiveDistance governor=new AdaptiveDistance();
    private int sampleTicks;
    private final MemoryPressure memory=new MemoryPressure();
    private Object lastWorld;
    PerformanceController(HudConfig config) { this.config = config; }

    void initialize(Minecraft mc) {
        if (initialized) return;
        initialized = true;
        // Default off once per PVPSE config; manual changes remain available afterwards.
        if (!config.vsyncDefaultApplied) {
            mc.options.enableVsync().set(false);
            if (config.performanceApplied != null) config.performanceApplied.vsync = false;
            config.vsyncDefaultApplied = true;
            mc.options.save(); config.save();
        }
        if (config.performanceMode != PerformanceMode.OFF
                && (config.performanceBefore == null || config.performanceApplied == null)) {
            apply(mc, config.performanceMode);
        }
        refreshBudget();
    }

    void setMode(Minecraft mc, PerformanceMode mode) {
        FrameMonitor.cancel(mc);
        initialize(mc);
        if (mode == config.performanceMode) return;
        governor.reset();memory.reset();sampleTicks=0;
        restoreManaged(mc);
        config.performanceMode = mode;
        if (mode != PerformanceMode.OFF) apply(mc, mode);
        refreshBudget(); mc.options.save(); config.save();
    }

    private void apply(Minecraft mc, PerformanceMode mode) {
        config.performanceBefore = Snapshot.capture(mc);
        applyLimits(mc, config.performanceBefore, mode);
        config.performanceApplied = Snapshot.capture(mc);
        mc.options.save(); config.save();
    }

    static void applyLimits(Minecraft mc, Snapshot before, PerformanceMode mode) {
        if (mode == PerformanceMode.OFF) return;
        mc.options.enableVsync().set(false);
        mc.options.renderDistance().set(Math.min(before.view, mode.viewCap));
        mc.options.simulationDistance().set(Math.min(before.simulation, mode.simulationCap));
        if(mode.visual()){
            // Explicit high-quality visuals, while retaining the user's FPS cap and bounded distances.
            mc.options.entityShadows().set(true);
            mc.options.cloudStatus().set(CloudStatus.FANCY);
            mc.options.particles().set(ParticleStatus.ALL);
            mc.options.entityDistanceScaling().set(Math.max(before.entityDistance,1D));
            mc.options.biomeBlendRadius().set(Math.max(before.biomeBlend,3));
            mc.options.ambientOcclusion().set(true);
            mc.options.improvedTransparency().set(true);
            mc.options.cutoutLeaves().set(false);
            mc.options.weatherRadius().set(Math.max(before.weather,4));
            mc.options.menuBackgroundBlurriness().set(Math.max(before.blur,2));
            mc.options.chunkSectionFadeInTime().set(Math.max(before.chunkFade,0.1D));
            return;
        }
        mc.options.entityShadows().set(false);
        mc.options.cloudStatus().set(CloudStatus.OFF);
        mc.options.particles().set(mode.aggressive() ? ParticleStatus.MINIMAL
                : before.particles == ParticleStatus.ALL ? ParticleStatus.DECREASED : before.particles);
        mc.options.entityDistanceScaling().set(Math.min(before.entityDistance, mode.entityDistance));
        mc.options.biomeBlendRadius().set(Math.min(before.biomeBlend, mode.biomeBlend));
        if(mode.advanced()){
            mc.options.ambientOcclusion().set(false);mc.options.improvedTransparency().set(false);mc.options.cutoutLeaves().set(true);
            mc.options.weatherRadius().set(Math.min(before.weather,mode==PerformanceMode.TURBO?0:4));
            mc.options.menuBackgroundBlurriness().set(0);mc.options.chunkSectionFadeInTime().set(0D);
        }
    }
    static void restoreSnapshot(Minecraft mc, Snapshot before, Snapshot applied) {
        if(before==null || applied==null)return;
        if(Objects.equals(mc.options.renderDistance().get(),applied.view))mc.options.renderDistance().set(before.view);
        if(Objects.equals(mc.options.simulationDistance().get(),applied.simulation))mc.options.simulationDistance().set(before.simulation);
        if(Objects.equals(mc.options.entityShadows().get(),applied.shadows))mc.options.entityShadows().set(before.shadows);
        if(before.clouds!=null && mc.options.cloudStatus().get()==applied.clouds)mc.options.cloudStatus().set(before.clouds);
        if(before.particles!=null && mc.options.particles().get()==applied.particles)mc.options.particles().set(before.particles);
        if(before.entityDistance!=null && applied.entityDistance!=null && Objects.equals(mc.options.entityDistanceScaling().get(),applied.entityDistance))mc.options.entityDistanceScaling().set(before.entityDistance);
        if(before.ao!=null&&Objects.equals(mc.options.ambientOcclusion().get(),applied.ao))mc.options.ambientOcclusion().set(before.ao);
        if(before.transparency!=null&&Objects.equals(mc.options.improvedTransparency().get(),applied.transparency))mc.options.improvedTransparency().set(before.transparency);
        if(before.leaves!=null&&Objects.equals(mc.options.cutoutLeaves().get(),applied.leaves))mc.options.cutoutLeaves().set(before.leaves);
        if(before.weather!=null&&Objects.equals(mc.options.weatherRadius().get(),applied.weather))mc.options.weatherRadius().set(before.weather);
        if(before.blur!=null&&Objects.equals(mc.options.menuBackgroundBlurriness().get(),applied.blur))mc.options.menuBackgroundBlurriness().set(before.blur);
        if(before.chunkFade!=null&&Objects.equals(mc.options.chunkSectionFadeInTime().get(),applied.chunkFade))mc.options.chunkSectionFadeInTime().set(before.chunkFade);
        if(before.vsync!=null && applied.vsync!=null && Objects.equals(mc.options.enableVsync().get(),applied.vsync))mc.options.enableVsync().set(before.vsync);
        if(before.biomeBlend!=null && applied.biomeBlend!=null && Objects.equals(mc.options.biomeBlendRadius().get(),applied.biomeBlend))mc.options.biomeBlendRadius().set(before.biomeBlend);
    }
    static boolean sameSettings(Snapshot a, Snapshot b) {
        return a.view==b.view && a.simulation==b.simulation && a.shadows==b.shadows && a.clouds==b.clouds && a.particles==b.particles
                && Objects.equals(a.entityDistance,b.entityDistance) && Objects.equals(a.biomeBlend,b.biomeBlend)
                && Objects.equals(a.ao,b.ao)&&Objects.equals(a.transparency,b.transparency)&&Objects.equals(a.leaves,b.leaves)&&Objects.equals(a.weather,b.weather)&&Objects.equals(a.blur,b.blur)&&Objects.equals(a.chunkFade,b.chunkFade)
                && Objects.equals(a.fpsCap,b.fpsCap) && Objects.equals(a.vsync,b.vsync);
    }
    private void restoreManaged(Minecraft mc) {
        restoreSnapshot(mc,config.performanceBefore,config.performanceApplied);
        config.performanceBefore=null;config.performanceApplied=null;
    }

    void tick(Minecraft mc){
        if(lastWorld!=mc.level){lastWorld=mc.level;governor.reset();memory.reset();RenderBudget.memoryPressure(false);sampleTicks=0;}
        if(config.performanceMode!=PerformanceMode.ADAPTIVE||mc.level==null||mc.player==null||mc.screen!=null||!mc.isWindowActive()||FrameMonitor.active()||mc.options.framerateLimit().get()<60){governor.reset();memory.reset();RenderBudget.memoryPressure(false);sampleTicks=0;return;}
        if(++sampleTicks<20)return;
        sampleTicks=0;
        var before=config.performanceBefore;var applied=config.performanceApplied;
        if(before==null||applied==null||mc.options.renderDistance().get()!=applied.view){governor.reset();memory.reset();RenderBudget.memoryPressure(false);return;}
        var stats=FrameMonitor.stats();
        if(stats.count()<30)return;
        Runtime rt=Runtime.getRuntime(); boolean pressure=memory.sample(rt.totalMemory()-rt.freeMemory(),rt.maxMemory());
        RenderBudget.memoryPressure(pressure);
        int cap=Math.min(12,before.view),floor=Math.min(4,cap);
        int next=governor.sample(pressure?Math.min(40,stats.fps()):stats.fps(),applied.view,floor,cap);
        if(next!=applied.view){mc.options.renderDistance().set(next);applied.view=mc.options.renderDistance().get();mc.options.save();config.save();}
    }
    void refreshBudget() { RenderBudget.memoryPressure(false); RenderBudget.configure(config.performanceMode, config.performanceLightHud); RenderBudget.configureEffects(config.adaptiveEffects,config.cosmeticParticleLimit); }
}
