package com.codex.pvphud;
/** Slow, bounded adaptive render-distance controller, with cooldown to avoid chunk rebuild thrashing. */
final class AdaptiveDistance {
    private int bad,good,cooldown=10;
    int sample(double fps,int current,int floor,int ceiling){
        if(!Double.isFinite(fps)||fps<=0)return current;
        if(cooldown>0){cooldown--;return current;}
        if(fps<48){bad++;good=0;}else if(fps>75){good++;bad=0;}else{bad=good=0;}
        if(bad>=5&&current>floor){reset();return Math.max(floor,current-1);}
        if(good>=20&&current<ceiling){reset();return Math.min(ceiling,current+1);}
        return current;
    }
    void reset(){bad=good=0;cooldown=10;}
}
