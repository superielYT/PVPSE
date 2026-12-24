package com.codex.pvphud.render;
/** Distance-limited cosmetic work only; nearby effects and gameplay entities are never budgeted here. */
public final class RenderWorkPolicy {
    private int ambientAccepted;
    public void beginTick(){ambientAccepted=0;}
    public static boolean skipDroppedItem(double distanceSquared,boolean aggressive,int adaptiveLevel){
        int radius=aggressive?(adaptiveLevel>=2?32:48):adaptiveLevel>=2?48:adaptiveLevel==1?64:0;
        return radius>0 && distanceSquared>radius*radius;
    }
    public boolean skipAmbient(double distanceSquared,boolean aggressive,int adaptiveLevel){
        int radius=aggressive||adaptiveLevel>=2?16:adaptiveLevel==1?24:0;
        if(radius==0 || distanceSquared<12*12)return false;
        if(distanceSquared>=radius*radius)return true;
        int budget=aggressive?8:adaptiveLevel>=2?12:24;
        if(ambientAccepted>=budget)return true;
        ambientAccepted++;
        return false;
    }
}
