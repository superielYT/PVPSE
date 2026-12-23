package com.codex.pvphud.waypoint;

/** Pure surface-color shading for a top-down terrain map, without hidden world data. */
public final class TerrainPalette {
    private TerrainPalette() {}
    public static int shade(int color, int height, int north, int west, boolean hasNorth, boolean hasWest) {
        if ((color >>> 24) == 0) return 0;
        double slope = (hasNorth ? height - north : 0) * .045 + (hasWest ? height - west : 0) * .035;
        double factor = Math.max(.72, Math.min(1.22, 1 + slope));
        int r = channel((color >>> 16) & 255, factor);
        int g = channel((color >>> 8) & 255, factor);
        int b = channel(color & 255, factor);
        return 0xff000000 | r << 16 | g << 8 | b;
    }
    private static int channel(int v, double f) {return Math.max(0, Math.min(255, (int)Math.round(v*f)));}
}
