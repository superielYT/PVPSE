package com.codex.pvphud;

/** Hysteresis over real frame intervals. Never changes game/video options. */
public final class CosmeticGovernor {
    private double elapsed;private int frames,bad,good;private volatile int level;
    public void sample(double milliseconds){
        if(!Double.isFinite(milliseconds)||milliseconds<=0||milliseconds>2000)return;
        elapsed+=milliseconds;frames++;
        if(elapsed<1000)return;
        double mean=elapsed/frames;elapsed=0;frames=0;
        if(mean>40){bad++;good=0;if(bad>=2){level=Math.min(2,level+1);bad=0;}}
        else if(mean<22){good++;bad=0;if(good>=5){level=Math.max(0,level-1);good=0;}}
        else {bad=0;good=0;}
    }
    public int level(){return level;}
    public void reset(){elapsed=0;frames=bad=good=level=0;}
}
