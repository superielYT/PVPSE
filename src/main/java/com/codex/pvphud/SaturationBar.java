package com.codex.pvphud;

/** Ten hunger-aligned segments; fractional saturation never fills a whole half icon. */
public final class SaturationBar {
    private SaturationBar() {}
    public static int pixels(float saturation,int icon){
        if(!Float.isFinite(saturation)||icon<0||icon>=10)return 0;
        float fraction=Math.clamp(saturation/2F-icon,0,1);
        return fraction<=0?0:Math.min(7,Math.max(1,Math.round(fraction*7)));
    }
}
