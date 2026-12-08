package com.codex.pvphud.theme;

/** Neutral layered glass: translucent surfaces, cool edge light and restrained contrast. */
public record GlassTheme() implements Theme {
    public String id() { return "glass"; }
    public String displayName() { return "Clear Glass"; }
    public int background() { return 0x9A07101A; }
    public int panel() { return 0x68101B28; }
    public int panelHeader() { return 0x78203346; }
    public int accent() { return 0xFF8FDCFF; }
    public int accentSecondary() { return 0xFFB8A7FF; }
    public int text() { return 0xFFF5F8FC; }
    public int mutedText() { return 0xFFBAC8D6; }
    public int danger() { return 0xFFFF7886; }
    public int glow() { return 0x248FDCFF; }
}
