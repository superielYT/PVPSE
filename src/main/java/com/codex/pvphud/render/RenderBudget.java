package com.codex.pvphud.render;

import com.codex.pvphud.PerformanceMode;

/** Cosmetic budgets do not change HUD visibility, themes or combat information. */
public final class RenderBudget {
    private static volatile PerformanceMode mode = PerformanceMode.OFF;
    private static volatile boolean lightHud = true;
    private static final com.codex.pvphud.CosmeticGovernor governor=new com.codex.pvphud.CosmeticGovernor();
    private static volatile boolean adaptive;
    private static volatile int particleLimit=48;
    private static volatile boolean memoryPressure;
    public static void memoryPressure(boolean value){memoryPressure=value;}
    public static boolean memoryPressure(){return memoryPressure;}
    private static final RenderWorkPolicy work=new RenderWorkPolicy();
    public static void beginTick(){work.beginTick();}
    public static boolean skipDroppedItem(double distanceSquared){return RenderWorkPolicy.skipDroppedItem(distanceSquared,maximum(),adaptiveLevel());}
    public static boolean skipAmbient(double distanceSquared){return work.skipAmbient(distanceSquared,maximum(),adaptiveLevel());}
    private static long culledEntities,culledParticles;
    public static void countEntity(){culledEntities++;}
    public static void countParticle(){culledParticles++;}
    public static long culledEntities(){return culledEntities;}
    public static long culledParticles(){return culledParticles;}
    public static void resetCounts(){culledEntities=culledParticles=0;}
    public static void configureEffects(boolean enabled,int limit){adaptive=enabled;particleLimit=Math.clamp(limit,0,48);governor.reset();}
    public static void sample(double milliseconds){if(adaptive&&!mode.visual())governor.sample(milliseconds);}
    public static void resetAdaptive(){governor.reset();}
    public static int adaptiveLevel(){return adaptive&&!mode.visual()?governor.level():0;}
    public static boolean reducedAnimations(){return memoryPressure||maximum()||adaptiveLevel()>=2;}
    public static boolean suppressParticles(){return maximum()||adaptiveLevel()>=2;}
    public static String modeLabel(){return mode.label;}
    private RenderBudget() {}
    public static void configure(PerformanceMode next, boolean light) { mode = next; lightHud = light; governor.reset(); }
    public static boolean lightweight() { return lightHud && !mode.visual() && (mode.aggressive() || mode==PerformanceMode.ADAPTIVE || adaptiveLevel()>=2 || memoryPressure); }
    public static int menuQuality(){if(maximum()||memoryPressure||adaptiveLevel()>=2)return 0;return mode==PerformanceMode.BALANCED||mode==PerformanceMode.ADAPTIVE||adaptiveLevel()==1?1:2;}
    public static boolean maximum() { return mode.aggressive(); }
    public static int particles(int requested) {
        return suppressParticles()?0:Math.min(particleLimit,Math.min(mode==PerformanceMode.BALANCED||adaptiveLevel()>0?8:48,Math.max(0,requested)));
    }
}
