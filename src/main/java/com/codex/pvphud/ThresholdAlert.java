package com.codex.pvphud;

/** Warn once per low-stock episode; an empty fresh inventory is not an alert. */
public final class ThresholdAlert {
    private boolean owned, warned;
    public boolean update(int count,int threshold){
        if(count>0)owned=true;
        if(count>threshold){warned=false;return false;}
        if(!owned||warned)return false;
        warned=true;return true;
    }
    public void reset(){owned=false;warned=false;}
}
