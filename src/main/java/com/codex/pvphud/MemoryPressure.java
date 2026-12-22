package com.codex.pvphud;
/** Samples once per second; sustained pressure limits adaptive chunk distance, never forces GC. */
public final class MemoryPressure {
    private int high,low;private boolean pressured;
    public boolean sample(long used,long max){
        if(max<=0||used<0)return pressured;
        double ratio=(double)used/max;
        if(ratio>=.88){high++;low=0;}else if(ratio<=.70){low++;high=0;}else{high=low=0;}
        if(high>=5){pressured=true;high=5;}
        if(low>=15){pressured=false;low=15;}
        return pressured;
    }
    public boolean pressured(){return pressured;}
    public void reset(){high=low=0;pressured=false;}
}